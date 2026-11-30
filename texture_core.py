"""Opacity contracts for source-preserving and explicitly processed-alpha routes."""
from pathlib import Path
import os
import uuid
import math
from PIL import Image, ImageChops, ImageFilter, ImageStat

VERSION = 'independent-rgb-and-processed-alpha-v8'
DETAIL_RECOVERY_PROFILES = frozenset(('fruitful_seed','strong_believer'))
RETIRED_SETTINGS = frozenset(('alpha_resize_method','alpha_source','alpha_feather_radius',
    'fix_alpha_edge_bleed','alpha_bleed_iterations','alpha_edge_threshold',
    'enable_separate_alpha_workflow','alpha_workflow_api_json','alpha_load_image_node_id',
    'alpha_save_image_node_id','alpha_workflow_invert_output','enable_alpha_workflow',
    'invert_alpha_output','alpha_backend_id','detail_recovery_style','small_texture_detail_boost',
    'preserve_material_structure','edge_guided_contours'))


def is_luminance_glow(image):
    """Narrow detector for smooth, neutral radial lights on a black background.

    It does not classify arbitrary grayscale textures as effects. Additive
    blending is not encoded in PNG metadata; never convert black to alpha.
    """
    sample = image.convert('RGB')
    sample.thumbnail((64, 64), Image.Resampling.BOX)
    w, h = sample.size
    if min(w, h) < 8:
        return False
    raw = sample.tobytes()
    pixels = [raw[i:i+3] for i in range(0, len(raw), 3)]
    # Emulator block compression can introduce up to eight levels of chroma
    # into an otherwise neutral light map; radial/smoothness tests still apply.
    if sum(max(p)-min(p) <= 8 for p in pixels)/len(pixels) < 0.995:
        return False
    gray = list(sample.convert('L').tobytes())
    border = [gray[y*w+x] for y in range(h) for x in range(w) if x in (0,w-1) or y in (0,h-1)]
    if sum(border)/len(border) > 3 or max(gray) < 32:
        return False
    coverage = sum(v > 10 for v in gray)/len(gray)
    if not 0.08 < coverage < 0.70:
        return False
    mass = sum(gray)
    cx = sum((i%w)*v for i,v in enumerate(gray))/mass
    cy = sum((i//w)*v for i,v in enumerate(gray))/mass
    if not (0.2*w < cx < 0.8*w and 0.2*h < cy < 0.8*h):
        return False
    radii = [int(math.hypot(i%w-cx, i//w-cy)) for i in range(len(gray))]
    sums, counts = {}, {}
    for radius, value in zip(radii,gray):
        sums[radius] = sums.get(radius,0)+value
        counts[radius] = counts.get(radius,0)+1
    curve = {r:sums[r]/counts[r] for r in sums}
    residual = sum(abs(value-curve[r]) for r,value in zip(radii,gray))/len(gray)
    if residual > 4:
        return False
    ordered = [curve[r] for r in sorted(curve)]
    if any(b > a+2 for a,b in zip(ordered,ordered[1:])):
        return False
    # Hard circles, UI glyphs and cutout symbols must not be called soft lights.
    gradient = max([abs(gray[y*w+x]-gray[y*w+x-1]) for y in range(h) for x in range(1,w)]
                 +[abs(gray[y*w+x]-gray[(y-1)*w+x]) for y in range(1,h) for x in range(w)])
    return gradient <= 32


def has_edge_alpha(alpha):
    """Conservative evidence for antialiasing around an opaque cutout.

    Ambiguous masks stay continuous; this only selects the opacity branch and
    must never decide whether Fruitful's RGB is allowed to run.
    """
    values = alpha.tobytes()
    core = alpha.point(lambda value: 255 if value >= 240 else 0)
    solid = core.histogram()[255]
    nonzero = len(values)-alpha.histogram()[0]
    if not nonzero or solid/max(1,nonzero) < 0.2:
        return False
    # One source texel around near-opaque interiors allows antialiased edges.
    adjacent = core.filter(ImageFilter.MaxFilter(3)).tobytes()
    outside_mass = sum(value for value,near in zip(values,adjacent) if not near)
    return outside_mass/max(1,sum(values)) <= 0.015


def transparency_info(path, material=None):
    with Image.open(path) as image:
        alpha = image.convert('RGBA').getchannel('A')
        hist = alpha.histogram()
        soft = sum(hist[1:255])
        glow = is_luminance_glow(image)
        protected = hist[0]==image.width*image.height or glow or material == 'Effect / Glow'
        edge_alpha = bool(soft) and has_edge_alpha(alpha)
        flat_visible_rgb = bool(soft) and all(hi-lo<=2 for lo,hi in ImageStat.Stat(image.convert('RGB'),alpha).extrema)
        return {'size': image.size, 'transparent': alpha.getextrema()[0] < 255,
                'soft': bool(soft), 'soft_fraction': soft/(image.width*image.height),
                'edge_alpha': edge_alpha, 'continuous_alpha': bool(soft) and not edge_alpha,
                'protected_effect': protected,
                'luminance_glow': glow,
                'flat_visible_rgb': flat_visible_rgb,
                'effect_safe': bool(soft) or protected,
                'kind': 'soft' if soft else 'cutout' if hist[0] else 'opaque'}


def surface_for_profile(profile, surface):
    result = dict(surface)
    if profile.get('id') in DETAIL_RECOVERY_PROFILES or profile.get('id')=='midway':
        # Soft opacity alone must not bypass RGB recovery. Preserve continuous
        # alpha independently; only explicit/detected effects bypass RGB too.
        result['effect_safe'] = surface['protected_effect'] or (
            profile.get('id')=='midway' and surface.get('continuous_alpha') and surface.get('flat_visible_rgb',False))
    return result


def original_alpha(path, size):
    with Image.open(path) as image:
        alpha = image.convert('RGBA').getchannel('A')
    # Continuous opacity (flames, smoke, lens effects) must not become a hard mask.
    # Binary cutouts keep exact coverage and palette values.
    method = Image.Resampling.BILINEAR if sum(alpha.histogram()[1:255]) else Image.Resampling.NEAREST
    return alpha.resize(size, method) if alpha.size != size else alpha


def _save(image, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        image.save(temporary, format='PNG')
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def restore_alpha(source, output):
    if Path(source).resolve() == Path(output).resolve():
        raise ValueError('The original dump cannot be a processing destination')
    with Image.open(output) as image:
        restored = image.convert('RGBA')
    restored.putalpha(original_alpha(source, restored.size))
    _save(restored, output)


def resize_effect(source, output, size):
    """Resize raw color and opacity independently; no diffusion or RGB bleed.

    Dump blend conventions (straight/premultiplied/additive) are not knowable
    from a PNG. Preserve the stored color values rather than guessing one.
    """
    if Path(source).resolve() == Path(output).resolve():
        raise ValueError('The original dump cannot be a processing destination')
    with Image.open(source) as image:
        color = image.convert('RGB').resize(size, Image.Resampling.BILINEAR)
    color.putalpha(original_alpha(source, size))
    _save(color, output)


def validate_alpha(source, output):
    with Image.open(output) as image:
        actual = image.convert('RGBA').getchannel('A')
        expected = original_alpha(source, image.size)
        if ImageChops.difference(actual, expected).getbbox():
            raise ValueError('Output opacity differs from the original dump contract')
    return True


def alpha_route(profile, surface):
    """Every production profile preserves source coverage and opacity."""
    processed = (profile.get('id') in ('midway','strong_believer','fruitful_seed') and profile.get('alpha_policy') == 'workflow'
                 and surface.get('transparent') and not surface.get('continuous_alpha')
                 and not surface['effect_safe'])
    route = {'policy':VERSION,'mode':'processed-workflow' if processed else 'source',
             'preserve_alpha':True,'effect_safe':surface['effect_safe']}
    if processed:
        import hashlib
        from separate_alpha_workflow import ALPHA_PATH
        route['alpha_workflow_sha256'] = hashlib.sha256(ALPHA_PATH.read_bytes()).hexdigest()
    return route


def validate_processed_alpha(source, output):
    """Reject missing, flat, inverted or unrelated masks without replacing them."""
    with Image.open(source) as src,Image.open(output) as candidate:
        if 'A' not in candidate.getbands():
            raise ValueError('Processed alpha is missing; workflow output must be RGBA')
        alpha=candidate.getchannel('A')
        reference=src.convert('RGBA').getchannel('A')
        if reference.getextrema()[0]!=reference.getextrema()[1] and alpha.getextrema()[0]==alpha.getextrema()[1]:
            raise ValueError('Processed alpha is flat; existing replacement was preserved')
        size=(min(128,reference.width),min(128,reference.height))
        a=list(reference.resize(size,Image.Resampling.BOX).tobytes())
        b=list(alpha.resize(size,Image.Resampling.BOX).tobytes())
        am,bm=sum(a)/len(a),sum(b)/len(b)
        mae=sum(abs(x-y) for x,y in zip(a,b))/(255*len(a))
        numerator=sum((x-am)*(y-bm) for x,y in zip(a,b))
        denominator=math.sqrt(sum((x-am)**2 for x in a)*sum((y-bm)**2 for y in b))
        correlation=numerator/denominator if denominator else 1.0
        if mae>0.18 or abs(am-bm)/255>0.12 or correlation<0.8:
            raise ValueError('Processed alpha differs too much from source coverage/shape; keeping existing output')
    return True


def validate_route_alpha(source, output, route):
    return validate_processed_alpha(source,output) if route['mode']=='processed-workflow' else validate_alpha(source,output)


def finalize_route_alpha(source, output, route):
    if route['mode']!='processed-workflow':
        restore_alpha(source,output)
    return validate_route_alpha(source,output,route)


def normalize_settings(settings):
    """Migrate unsafe legacy knobs at runtime; leave user's saved files alone."""
    cfg = dict(settings)
    cfg.update(preserve_alpha=True, enable_separate_alpha_workflow=False,
               alpha_workflow_invert_output=False, fix_alpha_edge_bleed=False,
               detail_recovery_style='Faithful', small_texture_detail_boost=False,
               preserve_material_structure=False, edge_guided_contours=False,
               alpha_resize_method='auto', alpha_source='original', alpha_feather_radius=0.0)
    if cfg.get('target_output_resolution', 'Auto') in ('Auto', 'Keep current (4x)', 'Workflow native (4x)'):
        cfg['target_output_resolution'] = 'Workflow native (4x)'
    return cfg


def persistable_settings(settings):
    return {key:value for key,value in normalize_settings(settings).items() if key not in RETIRED_SETTINGS}
