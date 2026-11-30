"""Detect severe source-detail loss before a live recovery replacement is saved.

This is a source consistency floor, not evidence of improved aesthetics.
Only visible, near-opaque source texel pairs contribute; transparent RGB must
not produce false measurements. Compare at source resolution, never high-res
sharpness alone (invented detail could otherwise win).
"""
from PIL import Image
import texture_core

VERSION = 'source-detail-floor-v1'


def thin_recovery(profile, surface):
    width,height = surface['size']
    return (profile.get('id') in texture_core.DETAIL_RECOVERY_PROFILES and not surface['effect_safe']
            and min(width,height)<16 and max(width,height)/min(width,height)>=2)


def small_native_recovery(profile, surface):
    return (profile.get('id')=='strong_believer' and not surface['effect_safe']
            and 8<=min(surface['size'])<32)


def _pixels(image):
    raw=image.convert('RGB').tobytes()
    return list(zip(raw[0::3],raw[1::3],raw[2::3]))


def assess(source, candidate, *, strict=False):
    with Image.open(source) as image:
        image=image.convert('RGBA')
        image.thumbnail((128,128),Image.Resampling.BOX)
        size=image.size
        original=_pixels(image)
        alpha=list(image.getchannel('A').tobytes())
    with Image.open(candidate) as image:
        actual=_pixels(image.convert('RGB').resize(size,Image.Resampling.BOX))
    width,height=size
    regions=[(0,0,width,height)]
    if strict and max(size)>8:
        regions += [(x,y,min(x+8,width),min(y+8,height))
                    for y in range(0,height,8) for x in range(0,width,8)]
    evidence=[]
    for x0,y0,x1,y1 in regions:
        source_delta=[];candidate_delta=[]
        for y in range(y0,y1):
            for x in range(x0,x1):
                i=y*width+x
                for j in ((i+1 if x+1<x1 else -1),(i+width if y+1<y1 else -1)):
                    if j<0 or min(alpha[i],alpha[j])<224:
                        continue
                    source_delta.extend(original[j][c]-original[i][c] for c in range(3))
                    candidate_delta.extend(actual[j][c]-actual[i][c] for c in range(3))
        if len(source_delta)<36:
            continue
        energy=sum(abs(v) for v in source_delta)/len(source_delta)
        if energy<3.0:  # Do not invent a requirement for detail on flat colors.
            continue
        ratio=sum(abs(v) for v in candidate_delta)/max(1,sum(abs(v) for v in source_delta))
        denominator=(sum(v*v for v in source_delta)*sum(v*v for v in candidate_delta))**0.5
        correlation=sum(a*b for a,b in zip(source_delta,candidate_delta))/denominator if denominator else 0.0
        evidence.append(dict(region=[x0,y0,x1,y1],source_energy=round(energy,4),
                             detail_ratio=round(ratio,4),correlation=round(correlation,4),
                             passed=ratio>=(0.60 if strict else 0.35) and correlation>=(0.15 if strict else 0.10)))
    return dict(policy=VERSION,strict=strict,passed=all(row['passed'] for row in evidence),regions=evidence)


def validate(source, candidate, *, strict=False):
    report=assess(source,candidate,strict=strict)
    if not report['passed']:
        worst=next(row for row in report['regions'] if not row['passed'])
        raise ValueError('Source-detail regression: detail ratio '+str(worst['detail_ratio'])+
                         ', correlation '+str(worst['correlation'])+'; existing output preserved')
    return report


def enforce(source, candidate, *, allow_source_recovery=False, log=None, preserve_candidate_alpha=False):
    report=assess(source,candidate,strict=allow_source_recovery)
    if report['passed']:
        return 'passed'
    if not allow_source_recovery:
        validate(source,candidate)
    # For tiny strips, model SR may erase the source texels too. Fall back to
    # exact source color texels at 4x, not a blurred/diffused approximation.
    with Image.open(candidate) as image:
        size=image.size
        candidate_alpha=image.convert('RGBA').getchannel('A') if preserve_candidate_alpha else None
    with Image.open(source) as image:
        recovered=image.convert('RGB').resize(size,Image.Resampling.NEAREST)
    recovered.putalpha(candidate_alpha if candidate_alpha is not None else texture_core.original_alpha(source,size))
    texture_core._save(recovered,candidate)
    validate(source,candidate,strict=True)
    if log:
        log('Detail guard: model SR lost source detail; exact source-texel recovery used (no generated detail)')
    return 'source-texel-recovery'
