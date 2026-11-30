"""Experimental source-grid consistency correction for opaque 4x/8x previews.

This restores measured low-resolution contrast. It cannot reconstruct unknown
high-resolution detail or establish better visual quality.
"""
from pathlib import Path
from PIL import Image,ImageMath


def recover(source,candidate,output,*,passes=4,strength=0.85,maximum_change=32):
    source=Path(source);candidate=Path(candidate);output=Path(output)
    if output.resolve() in (source.resolve(),candidate.resolve()):
        raise ValueError('Preserve source and baseline; use a separate preview output')
    if not isinstance(passes,int) or not 1<=passes<=8 or not 0<strength<=1 or not 0<maximum_change<=64:
        raise ValueError('Invalid bounded projection parameters')
    with Image.open(source) as im:original=im.convert('RGBA')
    with Image.open(candidate) as im:baseline=im.convert('RGBA')
    if original.getchannel('A').getextrema()!=(255,255):
        raise ValueError('Opaque source only; keep alpha-sensitive assets on existing routes')
    scale=baseline.width//original.width
    if scale not in (4,8) or baseline.size!=(original.width*scale,original.height*scale):
        raise ValueError('Candidate must be a uniform 4x or 8x upscale')
    if baseline.getchannel('A').getextrema()!=(255,255):
        raise ValueError('Opaque baseline required')
    channels=[]
    for reference,start in zip(original.convert('RGB').split(),baseline.convert('RGB').split()):
        low=reference.convert('F');anchor=start.convert('F');high=anchor.copy()
        for _ in range(passes):
            predicted=high.resize(low.size,Image.Resampling.BOX)
            residual=ImageMath.lambda_eval(lambda v:v['low']-v['predicted'],low=low,predicted=predicted)
            correction=residual.resize(high.size,Image.Resampling.BICUBIC)
            updated=ImageMath.lambda_eval(lambda v:v['high']+v['correction']*strength,high=high,correction=correction)
            high=ImageMath.lambda_eval(lambda v:v['min'](v['max'](v['updated'],v['anchor']-maximum_change),v['anchor']+maximum_change),
                                       updated=updated,anchor=anchor)
            high=ImageMath.lambda_eval(lambda v:v['min'](v['max'](v['high'],0),255),high=high)
        channels.append(ImageMath.lambda_eval(lambda v:v['high']+0.5,high=high).convert('L'))
    result=Image.merge('RGB',channels);result.putalpha(baseline.getchannel('A'))
    output.parent.mkdir(parents=True,exist_ok=True);result.save(output,format='PNG')
    return output
