"""Non-diffusion native 4x preview with independently resized source opacity."""


def build_graph(model='4x-UltraSharpV2.safetensors', *, opacity='cutout'):
    if opacity not in ('cutout','continuous'):
        raise ValueError('Choose cutout or continuous source opacity explicitly')
    method='nearest-exact' if opacity=='cutout' else 'bilinear'
    return {
        '1':{'class_type':'LoadImage','inputs':{'image':'original_dump.png'}},
        '2':{'class_type':'UpscaleModelLoader','inputs':{'model_name':model}},
        '3':{'class_type':'ImageUpscaleWithModel','inputs':{'upscale_model':['2',0],'image':['1',0]}},
        '4':{'class_type':'SaveImage','inputs':{'images':['10',0],'filename_prefix':'Retro_Recovery_4x_'+opacity}},
        '5':{'class_type':'InvertMask','inputs':{'mask':['1',1]}},
        '6':{'class_type':'MaskToImage','inputs':{'mask':['5',0]}},
        '7':{'class_type':'ImageScaleBy','inputs':{'image':['6',0],'upscale_method':method,'scale_by':4.0}},
        '8':{'class_type':'ImageToMask','inputs':{'image':['7',0],'channel':'red'}},
        '9':{'class_type':'InvertMask','inputs':{'mask':['8',0]}},
        '10':{'class_type':'JoinImageWithAlpha','inputs':{'image':['3',0],'alpha':['9',0]}},
    }


def export_workflows(destination):
    import json
    from pathlib import Path
    from texture_edge_guard import export_ui
    destination=Path(destination)
    for name,model in (('Faithful','4x-UltraSharpV2.safetensors'),('Clean','RealESRGAN_x4plus.safetensors')):
        for opacity in ('cutout','continuous'):
            graph=build_graph(model,opacity=opacity)
            for suffix,data in (('API',graph),('UI',export_ui(graph))):
                path=destination/f'Retro_Recovery_{name}_{opacity}_{suffix}.json'
                path.write_text(json.dumps(data,indent=2),encoding='utf-8')


if __name__=='__main__':
    from pathlib import Path
    export_workflows(Path(__file__).parent/'workflows')
