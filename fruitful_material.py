"""Use Fruitful's fine material cues over Strong geometry; opaque Lab only."""
from pathlib import Path
from PIL import Image,ImageFilter,ImageMath
import material_synthesis_v2 as v2


def synthesize(base_path,donor_path,source_path,destination,*,level='Balanced'):
    paths=list(map(Path,(base_path,donor_path,source_path,destination)))
    base_path,donor_path,source_path,destination=paths
    if destination.resolve() in {p.resolve() for p in paths[:3]}:raise ValueError('Use a separate hybrid preview file')
    if level not in v2.STRENGTH:raise ValueError('Invalid material strength')
    images=[]
    for path in paths[:3]:
        with Image.open(path) as im:
            if 'A' in im.getbands() and im.getchannel('A').getextrema()!=(255,255):
                raise ValueError('Hybrid Lab is limited to opaque materials; preserve existing alpha routes')
            images.append(im.convert('RGB'))
    base,donor,source=images
    if base.size!=donor.size:raise ValueError('Strong and Fruitful must use identical dimensions')
    if base.width%source.width or base.height%source.height or base.width//source.width!=base.height//source.height:
        raise ValueError('Hybrid must preserve original aspect and integer texture scale')
    mask=v2._weak_region_mask(base,source,level=level)
    lum=donor.convert('L');blur=lum.filter(ImageFilter.GaussianBlur(2.4))
    detail=ImageMath.lambda_eval(lambda a:a['min'](a['max'](a['d']-a['b'],-18),18),d=lum.convert('F'),b=blur.convert('F'))
    delta=ImageMath.lambda_eval(lambda a:a['detail']*a['mask']*(v2.STRENGTH[level]/255),detail=detail,mask=mask.convert('F'))
    channels=[ImageMath.lambda_eval(lambda a:a['base']+a['delta']+.5,base=c.convert('F'),delta=delta).convert('L') for c in base.split()]
    result=Image.merge('RGB',channels);destination.parent.mkdir(parents=True,exist_ok=True);result.save(destination)
    return mask


def assess(baseline_path,candidate_path,source_path,mask=None):
    from PIL import ImageChops
    with Image.open(baseline_path) as b,Image.open(candidate_path) as c,Image.open(source_path) as s:
        b=b.convert('RGB');c=c.convert('RGB');s=s.convert('RGB')
        if b.size!=c.size:raise ValueError('Comparison sizes must match')
        metrics=v2._metrics(b,c,c,mask if mask is not None else Image.new('L',b.size,255))
        worst=0.0
        for y in range(0,b.height,64):
            for x in range(0,b.width,64):
                box=(x,y,min(x+64,b.width),min(y+64,b.height));before=v2._hf_energy(b.crop(box));after=v2._hf_energy(c.crop(box))
                if before>.5 and after<before-max(.02,before*.01):worst=max(worst,before-after)
        metrics['worst_local_detail_loss']=round(worst,4)
        metrics['original_fidelity_delta']=round(v2._mean_diff(c.resize(s.size,Image.Resampling.BOX),s)-v2._mean_diff(b.resize(s.size,Image.Resampling.BOX),s),4)
        w,h=b.size;diff=ImageChops.difference(b,c)
        metrics['boundary_exact']=all(diff.crop(box).getbbox() is None for box in ((0,0,w,1),(0,h-1,w,h),(0,0,1,h),(w-1,0,w,h)))
        if worst:metrics['warnings'].append('Local fine-detail regression')
        if metrics['original_fidelity_delta']>.25:metrics['warnings'].append('Reduced fidelity to original dump')
        if not metrics['boundary_exact']:metrics['warnings'].append('Replacement boundary changed')
        if metrics['warnings']:metrics['recommendation']='Keep baseline'
        return metrics
