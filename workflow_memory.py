"""Preflight the direct SR-to-GLSL stages used by the bundled recovery graphs."""
import re
from PIL import Image


def validate_direct_sr_shader(workflow,load_id,image_path):
    with Image.open(image_path) as image:size=image.size
    for shader_id,shader in workflow.items():
        if shader.get('class_type')!='GLSLShader':continue
        for key,link in shader.get('inputs',{}).items():
            if not key.startswith('images.') or not isinstance(link,list) or len(link)!=2:continue
            sr=workflow.get(str(link[0]),{})
            if sr.get('class_type')!='ImageUpscaleWithModel':continue
            inputs=sr.get('inputs',{})
            if inputs.get('image')!=[str(load_id),0]:continue
            model_link=inputs.get('upscale_model',[])
            model=workflow.get(str(model_link[0]),{}) if model_link else {}
            name=str(model.get('inputs',{}).get('model_name',''))
            match=re.search(r'(?:^|[_\-])([1-8])x|[_\-]x([1-8])',name,re.I)
            if not match:continue  # Unknown model scale cannot be guessed safely.
            scale=int(next(value for value in match.groups() if value))
            w,h=size[0]*scale,size[1]*scale
            if max(w,h)>4096 or w*h>16777216:
                raise ValueError(f'GLSL memory preflight: input {size[0]}x{size[1]} would create {w}x{h} at shader {shader_id}. '
                    'Use the original low-resolution dump, not a previously enlarged replacement. '
                    'Direct shader stages are limited to 4096 per side / 16MP; existing output was not replaced.')
