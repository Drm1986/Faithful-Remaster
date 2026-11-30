"""Source-defined silhouette recovery for binary-alpha UI/sprites.

Preserves the generated RGB interior. This is not a material/alpha generator and
must not be applied to continuous-opacity flames, smoke or additive light maps.
"""
import copy
from PIL import Image, ImageFilter, ImageChops, ImageStat


def inspect_pair(original, generated):
    with Image.open(original) as src,Image.open(generated) as out:
        alpha=src.convert('RGBA').getchannel('A')
        levels={i for i,v in enumerate(alpha.histogram()) if v}
        if levels != {0,255}:
            raise ValueError('Contour recovery requires a binary source alpha silhouette; protect soft effects separately')
        if out.width % src.width or out.height % src.height or out.width//src.width != out.height//src.height:
            raise ValueError('Original and generated sizes must have matching aspect and integer scale')
        return out.width//src.width,src.size,out.size


def clean_ui_contour(original,generated,destination,mask_destination=None):
    """Conservative contour-only Gaussian cleanup; deep generated RGB is exact."""
    from pathlib import Path
    from texture_core import _save
    if Path(destination).resolve() in (Path(original).resolve(),Path(generated).resolve()):
        raise ValueError('Save UI contour candidates separately')
    scale,source_size,target=inspect_pair(original,generated)
    with Image.open(original) as src,Image.open(generated) as gen:
        bilinear=src.convert('RGBA').getchannel('A').resize(target,Image.Resampling.BILINEAR)
        seed=gen.convert('RGB')
    core=bilinear.point(lambda v:255 if v>0.96*255 else 0).filter(ImageFilter.MinFilter(3))
    editable=ImageChops.invert(core)
    color=Image.composite(seed.filter(ImageFilter.GaussianBlur(0.7)),seed,editable)
    alpha=bilinear.filter(ImageFilter.GaussianBlur(1.5)).point(
        lambda v:max(0,min(255,round((v-60)*255/135))))
    color.putalpha(alpha)
    _save(color,destination)
    if mask_destination:_save(editable,mask_destination)
    return {'scale':scale,'source_size':source_size,'target_size':target,
            'color_sigma_output_pixels':0.7,'alpha_sigma_output_pixels':1.5}


def add_contour_block(graph, *, original='1',candidate=('2',0),scale=4):
    """Native-only block: alpha reconstructed separately, RGB blur masked to rim."""
    if not isinstance(scale,int) or not 1<=scale<=8:
        raise ValueError('Invalid contour scale')
    g=copy.deepcopy(graph)
    g.update({
        '20':{'class_type':'InvertMask','inputs':{'mask':[original,1]}},
        '21':{'class_type':'MaskToImage','inputs':{'mask':['20',0]}},
        '22':{'class_type':'ImageScaleBy','inputs':{'image':['21',0],'upscale_method':'bilinear','scale_by':scale}},
        '23':{'class_type':'ImageToMask','inputs':{'image':['22',0],'channel':'red'}},
        '24':{'class_type':'ThresholdMask','inputs':{'mask':['23',0],'value':0.96}},
        '25':{'class_type':'GrowMask','inputs':{'mask':['24',0],'expand':-1,'tapered_corners':False}},
        '26':{'class_type':'InvertMask','inputs':{'mask':['25',0]}},
        # ComfyUI's kernel coordinates are normalized to [-1,1]: sigma is
        # pixel_sigma / blur_radius, unlike Pillow's pixel-based sigma.
        '27':{'class_type':'ImageBlur','inputs':{'image':list(candidate),'blur_radius':2,'sigma':0.35}},
        '28':{'class_type':'ImageCompositeMasked','inputs':{'destination':list(candidate),
            'source':['27',0],'x':0,'y':0,'resize_source':False,'mask':['26',0]}},
        '29':{'class_type':'ImageBlur','inputs':{'image':['22',0],'blur_radius':5,'sigma':0.3}},
        '30':{'class_type':'ImageToMask','inputs':{'image':['29',0],'channel':'red'}},
        '31':{'class_type':'GetImageSize','inputs':{'image':list(candidate)}},
        '32':{'class_type':'SolidMask','inputs':{'value':60/255,'width':['31',0],'height':['31',1]}},
        '33':{'class_type':'MaskComposite','inputs':{'destination':['30',0],'source':['32',0],'x':0,'y':0,'operation':'subtract'}},
        '34':{'class_type':'SolidMask','inputs':{'value':255/135-1,'width':['31',0],'height':['31',1]}},
        '35':{'class_type':'MaskComposite','inputs':{'destination':['33',0],'source':['34',0],'x':0,'y':0,'operation':'multiply'}},
        '36':{'class_type':'MaskComposite','inputs':{'destination':['33',0],'source':['35',0],'x':0,'y':0,'operation':'add'}},
        '37':{'class_type':'InvertMask','inputs':{'mask':['36',0]}},
        '38':{'class_type':'JoinImageWithAlpha','inputs':{'image':['28',0],'alpha':['37',0]}},
        '4':{'class_type':'SaveImage','inputs':{'images':['38',0],'filename_prefix':'faithful_ui_contour'}},
        '39':{'class_type':'SaveImage','inputs':{'images':list(candidate),'filename_prefix':'faithful_ui_raw'}},
        '40':{'class_type':'MaskToImage','inputs':{'mask':['26',0]}},
        '41':{'class_type':'SaveImage','inputs':{'images':['40',0],'filename_prefix':'faithful_ui_contour_mask'}},
    })
    titles={'1':'Original binary-alpha UI texture','2':'Existing SeedVR2 output (4x)',
        '20':'Original opacity / no AI mask','22':'Opacity bilinear upscale / no Lanczos halo',
        '25':'Keep generated interior beyond one-pixel rim','26':'Only silhouette rim is editable',
        '27':'Mild contour color cleanup (masked)','28':'SeedVR2 interior remains exact',
        '29':'Smooth original silhouette, not generated geometry','36':'Restore crisp alpha coverage transition',
        '38':'Original-driven alpha + protected SeedVR2 material','4':'FINAL UI contour preview',
        '39':'Unchanged SeedVR2 input','41':'White = editable rim / black = exact interior'}
    for key,node in g.items():
        node['_meta']={'title':titles.get(key,node.get('_meta',{}).get('title',node['class_type']))}
    return g


def postprocess_graph(scale=4):
    return add_contour_block({
        '1':{'class_type':'LoadImage','inputs':{'image':'original_ui.png'}},
        '2':{'class_type':'LoadImage','inputs':{'image':'seedvr2_ui_4x.png'}},
    },scale=scale)


def full_seedvr2_graph(scale=4,seed=42):
    from seedvr2_workflow import build_graph
    graph=build_graph(seed=seed,scale=scale)
    graph['15']={'class_type':'JoinImageWithAlpha','inputs':{'image':['1',0],'alpha':['1',1]}}
    graph['2']['inputs']['image']=['15',0]
    graph=add_contour_block(graph,original='1',candidate=('11',0),scale=scale)
    graph['2']['_meta']['title']='SeedVR2 appearance upscale (final alpha is separate)'
    return graph


def contour_report(original,generated,candidate,editable_mask,identity_roi=None):
    scale,source_size,target=inspect_pair(original,generated)
    with Image.open(original) as s,Image.open(generated) as g,Image.open(candidate) as c,Image.open(editable_mask) as mask:
        if c.size!=target or mask.size!=target:
            raise ValueError('Contour candidate / mask dimensions changed')
        old,new=g.convert('RGB'),c.convert('RGB')
        protected=mask.convert('L').point(lambda v:255 if v==0 else 0)
        diff=ImageChops.difference(old,new)
        protected_diff=ImageChops.multiply(diff,protected.convert('RGB'))
        original_alpha=s.convert('RGBA').getchannel('A').resize(target,Image.Resampling.NEAREST).tobytes()
        candidate_alpha=c.convert('RGBA').getchannel('A')
        after=candidate_alpha.tobytes()
        union=sum(a>=128 or b>=128 for a,b in zip(original_alpha,after))
        intersection=sum(a>=128 and b>=128 for a,b in zip(original_alpha,after))
        original_mass=sum(original_alpha)/255;new_mass=sum(after)/255
        generated_alpha=g.convert('RGBA').getchannel('A')
        report={'source_size':source_size,'target_size':target,'scale':scale,
            'interior_rgb_exact':protected_diff.getbbox() is None,
            'max_interior_rgb_delta':max(v[1] for v in protected_diff.getextrema()),
            'source_silhouette_iou_at_half_opacity':round(intersection/union,6) if union else 1.0,
            'source_opacity_mass_pixels':round(original_mass,4),'candidate_opacity_mass_pixels':round(new_mass,4),
            'opacity_mass_relative_change':round((new_mass-original_mass)/original_mass,6),
            'original_seed_faint_alpha_pixels':sum(generated_alpha.histogram()[1:8]),
            'candidate_faint_alpha_pixels':sum(candidate_alpha.histogram()[1:8]),
            'applied':False}
        if identity_roi:
            report['identity_roi']=identity_roi
            report['identity_roi_rgb_exact']=ImageChops.difference(old.crop(identity_roi),new.crop(identity_roi)).getbbox() is None
    report['diagnostic_contract_passed']=(report['interior_rgb_exact'] and
        report['source_silhouette_iou_at_half_opacity']>=0.98 and abs(report['opacity_mass_relative_change'])<0.01
        and report.get('identity_roi_rgb_exact',True))
    return report


