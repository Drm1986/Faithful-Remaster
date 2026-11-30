"""Recover white opacity-defined lettering without asking diffusion to redraw it."""
import json
from pathlib import Path
from PIL import Image
import texture_core

VERSION = 'white-opacity-stencil-processed-mask-v2'


def detect(path, profile, surface):
    if (profile.get('id') not in texture_core.DETAIL_RECOVERY_PROFILES or surface['effect_safe']
            or not surface['transparent'] or surface.get('continuous_alpha')):
        return None
    with Image.open(path) as image:
        raw=image.convert('RGBA').tobytes()
    pixels=[raw[i:i+4] for i in range(0,len(raw),4)]
    core=[p for p in pixels if p[3]>=250]
    if len(core)<8 or any(min(p[:3])<247 for p in core):
        return None
    visible=[p for p in pixels if p[3]>0]
    if sum(16<=p[3]<=239 for p in visible)<4:
        return None  # Binary opacity cannot establish the RGB/alpha convention.
    # Exact/rounding-tolerant contracts, not an OCR or semantic logo guess.
    premultiplied=all(max(abs(p[c]-p[3]) for c in range(3))<=2 for p in visible)
    straight=all(min(p[:3])>=253 for p in visible)
    if not premultiplied and not straight:
        return None
    return {'policy':VERSION,'encoding':'premultiplied' if premultiplied else 'straight'}


def alpha_only_workflow(profile):
    graph=json.loads(Path(profile['api_path']).read_text(encoding='utf-8-sig'))
    # Protected lettering uses the shared alpha route independently of the RGB
    # model. Fruitful no longer embeds the retired alpha subgraph in its graph.
    if profile.get('id') in ('strong_believer', 'fruitful_seed'):
        from seedvr2_separate_alpha import build_separate_alpha_graph
        graph=build_separate_alpha_graph()
    if graph.get('112',{}).get('class_type')!='MaskToImage':
        raise ValueError('White stencil recovery requires the existing Separate Alpha output node 112')
    save=str(profile.get('save_node') or '4')
    graph[save]['inputs']['images']=['112',0]
    needed=set()
    def visit(key):
        if key in needed:return
        needed.add(key)
        for value in graph[key].get('inputs',{}).values():
            if isinstance(value,list) and len(value)==2 and str(value[0]) in graph:
                visit(str(value[0]))
    visit(save)
    return {key:node for key,node in graph.items() if key in needed}


def compose(alpha_image, contract, *, source=None, use_source_alpha=False, from_rgba=False):
    with Image.open(alpha_image) as image:
        alpha=image.convert('RGBA').getchannel('A') if from_rgba else image.convert('RGB').getchannel('R')
    if use_source_alpha:
        if source is None:raise ValueError('Source is required for source-alpha composition')
        alpha=texture_core.original_alpha(source,alpha.size)
    color=alpha if contract['encoding']=='premultiplied' else Image.new('L',alpha.size,255)
    texture_core._save(Image.merge('RGBA',(color,color,color,alpha)),alpha_image)
    if source is not None:
        texture_core.validate_processed_alpha(source,alpha_image)


def validate(path, contract):
    with Image.open(path) as image:
        if 'A' not in image.getbands():
            raise ValueError('White stencil output has no opacity channel')
        raw=image.convert('RGBA').tobytes()
    for i in range(0,len(raw),4):
        alpha=raw[i+3]
        expected=alpha if contract['encoding']=='premultiplied' else 255
        if any(raw[i+c]!=expected for c in range(3)):
            raise ValueError('White stencil RGB no longer matches the source color/opacity contract')
    return True
