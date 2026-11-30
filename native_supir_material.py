"""Native ComfyUI SUPIR experiment for a selected region in the local cloth atlas."""
from strong_material_workflow import build_graph as strong_material_graph


def build_graph(scale=8, *, roi=(0,0,512,1024), material_kind='fabric'):
    if material_kind not in ('generic','fabric','stone'):raise ValueError('Unsupported material recipe')
    if roi is not None and (len(roi)!=4 or min(roi[:2])<0 or min(roi[2:])<64 or any(v%8 for v in roi)):
        raise ValueError('ROI uses nonnegative x/y and 8-pixel-aligned width/height >=64')
    graph=strong_material_graph(scale)
    for key in ('material_13','material_16','material_17'):
        del graph[key]
    if material_kind=='fabric':
        graph['material_14']['inputs']['text']=('ivory woven linen fabric, fine interlaced warp and weft threads, subtle cloth fibers, '
            'preserve existing folds and stains, preserve original ivory color, game diffuse albedo texture, flat diffuse lighting')
        graph['material_15']['inputs']['text']=('new objects, changed folds, embroidery, buttons, text, holes, torn cloth, glossy, '
            'specular highlights, new shadows, plastic, skin, large bumps, oversharpening, noisy')
    elif material_kind=='stone':
        graph['material_14']['inputs']['text']=('weathered stone game texture, fine natural mineral grain, preserve original stone shapes, '
            'preserve existing cracks and colors, subtle surface pores, flat diffuse albedo lighting')
        graph['material_15']['inputs']['text']=('new cracks, changed stone shapes, new objects, cloth, fibers, text, glossy, '
            'specular highlights, new shadows, large bumps, oversharpening, noisy')
    context=['material_base_rgb',0];mask=['material_mask_target',0];x=y=0
    if roi is not None:
        x,y,width,height=roi
        graph['material_context']=dict(class_type='ImageCrop',inputs=dict(image=context,width=width,height=height,x=x,y=y))
        graph['material_context_mask']=dict(class_type='CropMask',inputs=dict(mask=mask,width=width,height=height,x=x,y=y))
        context=['material_context',0];mask=['material_context_mask',0]
    graph['native_supir_load']=dict(class_type='ModelPatchLoader',inputs=dict(name='SUPIR-v0F_fp16.safetensors'))
    graph['native_supir_apply']=dict(class_type='SUPIRApply',inputs=dict(model=['11',0],model_patch=['native_supir_load',0],
        vae=['11',2],image=context,strength_start=1.0,strength_end=1.0,restore_cfg=4.0,restore_cfg_s_tmin=0.05))
    graph['material_18']['inputs']['pixels']=context
    graph['material_19']['inputs'].update(model=['native_supir_apply',0],positive=['material_14',0],negative=['material_15',0],denoise=0.45)
    graph['material_blend']['inputs'].update(image1=context,blend_factor=0.75)
    graph['material_composite']['inputs'].update(mask=mask,x=x,y=y)
    graph['native_candidate_preview']=dict(class_type='PreviewImage',inputs=dict(images=['material_20',0]))
    graph['4']['inputs']['filename_prefix']=f'Faithful_PREVIEW_ONLY/Native_SUPIR_{material_kind}_{scale}x'
    return graph
