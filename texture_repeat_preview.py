"""Display-only tiling and opaque RGB seam diagnostics; never modify assets."""
from PIL import Image,ImageChops,ImageStat

MAX_NATIVE_REPEAT_PIXELS=16*1024*1024


def repeat_image(image, count=2):
    if count not in (1,2):raise ValueError('Preview repetition must be 1 or 2')
    tile=image.copy()
    if tile.mode not in ('RGB','RGBA'):tile=tile.convert('RGBA' if 'transparency' in tile.info else 'RGB')
    result=Image.new(tile.mode,(tile.width*count,tile.height*count))
    for y in range(count):
        for x in range(count):result.paste(tile,(x*tile.width,y*tile.height))
    return result


def display_image(image, bounds, *, actual=False, repeated=False):
    count=2 if repeated else 1
    if actual and repeated and image.width*image.height*4>MAX_NATIVE_REPEAT_PIXELS:
        raise ValueError('100% repeated view is too large. Use fit view or generate a comparison first.')
    tile=image.convert('RGB')
    if not actual:
        tile.thumbnail((max(1,int(bounds[0])//count),max(1,int(bounds[1])//count)),Image.Resampling.LANCZOS)
    return repeat_image(tile,count)


def seam_profile(image):
    """Opposite-edge RGB mismatch at native/2/4 BOX reduction, not a VR test.

    Higher absolute mismatch is not necessarily wrong: an atlas or a texture
    never intended to repeat should not be judged as a seamless material.
    """
    if 'A' in image.getbands() and image.getchannel('A').getextrema()!=(255,255):
        raise ValueError('RGB seam diagnostics require opaque materials')
    original=image.convert('RGB');rows=[]
    for factor in (1,2,4):
        w,h=max(1,original.width//factor),max(1,original.height//factor)
        im=original if factor==1 else original.resize((w,h),Image.Resampling.BOX)
        left=im.crop((0,0,1,h));right=im.crop((w-1,0,w,h))
        top=im.crop((0,0,w,1));bottom=im.crop((0,h-1,w,h))
        mean=lambda a,b:round(sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)/3,6)
        rows.append(dict(reduction=factor,size=[w,h],horizontal_edge_mae=mean(left,right),vertical_edge_mae=mean(top,bottom)))
    return rows
