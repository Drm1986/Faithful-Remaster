"""Conservative, opt-in V2 quality gate and localized texture refinement.

Composites a ComfyUI proposal into weak/low-detail *material* regions of the
current texture, rather than replacing already-good geometry or ornamentation.
All scores are heuristics, NOT proof of visual improvement; the user approves.
Pillow only: no additional model/package dependencies.
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageChops, ImageFilter, ImageOps, ImageStat

STRENGTH = {"Subtle": 0.42, "Balanced": 0.65, "Rich": 0.82}


def _mean_diff(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a.convert('RGB'), b.convert('RGB'))).mean) / 3.0


def _hf_energy(im):
    gray = im.convert('L')
    blur = gray.filter(ImageFilter.GaussianBlur(1.6))
    return ImageStat.Stat(ImageChops.difference(gray, blur)).mean[0]


def _weak_region_mask(baseline, original=None, *, level="Balanced"):
    """Find low-detail surfaces while protecting strong borders, UI-like areas and UV seams."""
    from PIL import ImageDraw
    if level not in STRENGTH:
        raise ValueError('Invalid Lab level')
    gray = baseline.convert('L')
    # Spatially averaged high frequency, not individual grain pixel values.
    hf = ImageChops.difference(gray, gray.filter(ImageFilter.GaussianBlur(1.8)))
    texture_strength = hf.filter(ImageFilter.BoxBlur(6))
    # 255 for relatively flat material, taper to 0 on strong existing texture.
    threshold = {"Subtle": 6, "Balanced": 9, "Rich": 12}[level]
    weak = texture_strength.point(lambda x: max(0, min(255, int((threshold + 6 - x) * 255 / 12))))

    structure = gray.filter(ImageFilter.GaussianBlur(1.4)).filter(ImageFilter.FIND_EDGES)
    structure = structure.point(lambda x: max(0, min(255, (x-13)*5)))
    if original is not None:
        # Source edges are a reliable guard against altering actual UV geometry.
        src = original.convert('L').resize(gray.size, Image.Resampling.LANCZOS)
        src_edges = src.filter(ImageFilter.GaussianBlur(1.4)).filter(ImageFilter.FIND_EDGES)
        src_edges = src_edges.point(lambda x: max(0, min(255, (x-10)*5)))
        structure = ImageChops.lighter(structure, src_edges)
    structure = structure.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.2))
    weak = ImageChops.multiply(weak, ImageOps.invert(structure))

    # Preserve pure-white cutout regions as well as black matte/holes.
    content = gray.point(lambda x: 0 if x < 16 or x > 246 else
                         int((x-16)*255/20) if x < 36 else
                         int((246-x)*255/14) if x > 232 else 255)
    content = content.filter(ImageFilter.GaussianBlur(2))
    weak = ImageChops.multiply(weak, content)

    # Matte edges / tile seams remain unmodified.
    border = max(6, min(22, min(gray.size)//35))
    rim = Image.new('L', gray.size, 255)
    draw = ImageDraw.Draw(rim)
    for idx in range(border):
        draw.rectangle((idx, idx, gray.width-1-idx, gray.height-1-idx),
                       outline=int(idx * 255 / border))
    weak = ImageChops.multiply(weak, rim)
    return weak


def synthesize_selective_preview(baseline_path, proposal_path, destination, *,
                                 original_path=None, level="Balanced"):
    """Non-destructively keep good base pixels and mix AI output only in weak regions.

    Throws on source/output size mismatch and meaningful alpha to avoid atlas
    replacement errors. Does not modify either source file.
    """
    if level not in STRENGTH:
        raise ValueError(level)
    with Image.open(baseline_path) as b, Image.open(proposal_path) as p:
        b.load(); p.load()
        if b.size != p.size:
            raise ValueError('V2 baseline / candidate dimensions must match')
        if 'A' in b.getbands() and b.getchannel('A').getextrema() != (255, 255):
            raise ValueError('V2 does not alter images with meaningful alpha')
        if 'A' in p.getbands() and p.getchannel('A').getextrema() != (255, 255):
            raise ValueError('V2 candidate unexpectedly introduced alpha')
        base = b.convert('RGB'); proposed = p.convert('RGB')
        if original_path:
            with Image.open(original_path) as src:
                if 'A' in src.getbands() and src.getchannel('A').getextrema() != (255, 255):
                    raise ValueError('V2 source has meaningful alpha')
                source = src.convert('RGB')
        else:
            source = None
        mask = _weak_region_mask(base, source, level=level)
        # Bounded compositing: even Rich never substitutes the entire region.
        mask = mask.point(lambda v: int(v*STRENGTH[level]))
        selective = Image.composite(proposed, base, mask)
        if 'A' in b.getbands():
            selective.putalpha(b.getchannel('A'))
        dest = Path(destination)
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.stem + '.v2-tmp.png')
        try:
            selective.save(tmp)
            tmp.replace(dest)
        finally:
            tmp.unlink(missing_ok=True)
        metrics = _metrics(base, proposed, selective, mask)
        # An aggregate gain can hide smoothing of a carving in another region.
        # Compare fixed corresponding tiles at the actual replacement resolution.
        worst = 0.0
        for y in range(0, base.height, 64):
            for x in range(0, base.width, 64):
                box = (x, y, min(x+64, base.width), min(y+64, base.height))
                before = _hf_energy(base.crop(box))
                after = _hf_energy(selective.crop(box))
                if before > 0.5 and after < before - max(0.02, before * 0.01):
                    worst = max(worst, before-after)
        metrics['worst_local_detail_loss'] = round(worst, 4)
        if worst:
            metrics['warnings'].append('Local fine-detail regression')
        if source is not None:
            base_error = _mean_diff(base.resize(source.size, Image.Resampling.BOX), source)
            next_error = _mean_diff(selective.resize(source.size, Image.Resampling.BOX), source)
            metrics['original_fidelity_delta'] = round(next_error-base_error, 4)
            if next_error > base_error + 0.25:
                metrics['warnings'].append('Reduced fidelity to original dump')
        if metrics['warnings']:
            metrics['recommendation'] = 'Keep baseline'
        return metrics


def _metrics(base, proposed, selective, mask):
    """Conservative diagnostics, not objective perceptual-quality judgement."""
    coverage = ImageStat.Stat(mask).mean[0]/255.0
    shift = _mean_diff(base, selective)
    raw_shift = _mean_diff(base, proposed)
    smooth_shift = _mean_diff(base.filter(ImageFilter.GaussianBlur(5)),
                             selective.filter(ImageFilter.GaussianBlur(5)))
    base_freq, v2_freq = _hf_energy(base), _hf_energy(selective)
    gain = v2_freq-base_freq
    # A candidate need not improve. Recommend baseline unless the texture
    # became measurably richer and its large-scale appearance was retained.
    reasons = []
    if gain < 0.15:
        reasons.append('No measurable fine-detail gain')
    if shift < 0.45:
        reasons.append('Change too small to justify replacement')
    if smooth_shift > 3.2:
        reasons.append('Large-scale structure/color shift')
    if base_freq > 0.5 and v2_freq > base_freq*1.65:
        reasons.append('Possible overprocessed grain/noise')
    if coverage < 0.035:
        reasons.append('Almost no safe low-detail material regions')
    return {
        'recommendation': 'Keep baseline' if reasons else 'Review visually',
        'warnings': reasons,
        'changed_rgb_mean': round(shift, 3),
        'raw_candidate_change': round(raw_shift, 3),
        'low_frequency_shift': round(smooth_shift, 3),
        'fine_detail_gain': round(gain, 3),
        'base_fine_detail': round(base_freq, 3),
        'safe_region_coverage_percent': round(coverage*100, 1),
    }
