"""Opt-in material refinement over Strong Believer, with explicit painted areas."""
import copy
import json
from pathlib import Path
from rich_material_preview import SEED,build_graph as rich_graph,export_ui

ROOT=Path(__file__).resolve().parent


def build_graph(scale=8):
    if scale not in (4,8):raise ValueError('Use 4x or 8x preview')
    graph=json.loads((ROOT/'workflows/Faithful_RGB_Workflow_API_Strong_Believer.json').read_text(encoding='utf-8'))
    base=graph['4']['inputs']['images'][:]
    graph['6']['inputs']['seed']=SEED
    if scale==8:
        graph['material_base']=dict(class_type='ImageScaleBy',inputs=dict(image=base,upscale_method='lanczos',scale_by=2.0))
        base=['material_base',0]
    # Strong's GLSL output is RGBA; the Tile ControlNet expects three RGB
    # channels. Keep the untouched RGBA baseline for final compositing.
    graph['material_base_rgb']=dict(class_type='SplitImageWithAlpha',inputs=dict(image=base))
    rgb=['material_base_rgb',0]
    reference=rich_graph(route='rich',scale=scale)
    target='11' if scale==8 else '3'
    for key in map(str,range(13,21)):
        node=copy.deepcopy(reference[key])
        for name,value in node['inputs'].items():
            if not isinstance(value,list):continue
            if value[0]==target:node['inputs'][name]=rgb[:]
            elif value[0]=='12':node['inputs'][name]=['11',value[1]]
            else:node['inputs'][name]=['material_'+value[0],value[1]]
        graph['material_'+key]=node
    graph['material_19']['inputs']['denoise']=0.20
    graph['material_blend']=dict(class_type='ImageBlend',inputs=dict(image1=rgb,image2=['material_20',0],blend_factor=0.5,blend_mode='normal'),
        _meta=dict(title='Material influence (inside painted area only)'))
    graph['material_mask']=dict(class_type='LoadImage',inputs=dict(image='original_dump.png'),
        _meta=dict(title='2. Load SAME source; right-click > Open in MaskEditor; paint ONLY material'))
    graph['material_mask_image']=dict(class_type='MaskToImage',inputs=dict(mask=['material_mask',1]))
    graph['material_mask_resize']=dict(class_type='ImageScaleBy',inputs=dict(image=['material_mask_image',0],upscale_method='nearest-exact',scale_by=float(scale)))
    graph['material_mask_target']=dict(class_type='ImageToMask',inputs=dict(image=['material_mask_resize',0],channel='red'))
    graph['material_composite']=dict(class_type='ImageCompositeMasked',inputs=dict(destination=base,source=['material_blend',0],
        x=0,y=0,resize_source=False,mask=['material_mask_target',0]),_meta=dict(title='Protected outside paint: Strong baseline'))
    graph['material_alpha_invert']=dict(class_type='InvertMask',inputs=dict(mask=['1',1]))
    graph['material_alpha_image']=dict(class_type='MaskToImage',inputs=dict(mask=['material_alpha_invert',0]))
    graph['material_alpha_resize']=dict(class_type='ImageScaleBy',inputs=dict(image=['material_alpha_image',0],upscale_method='bilinear',scale_by=float(scale)))
    graph['material_alpha_channel']=dict(class_type='ImageToMask',inputs=dict(image=['material_alpha_resize',0],channel='red'))
    graph['material_alpha_joinmask']=dict(class_type='InvertMask',inputs=dict(mask=['material_alpha_channel',0]))
    graph['material_rgba']=dict(class_type='JoinImageWithAlpha',inputs=dict(image=['material_composite',0],alpha=['material_alpha_joinmask',0]))
    graph['material_preview']=dict(class_type='PreviewImage',inputs=dict(images=base),_meta=dict(title='Baseline at SAME target size'))
    graph['4']['inputs'].update(images=['material_rgba',0],filename_prefix=f'Faithful_PREVIEW_ONLY/Strong_Material_Masked_{scale}x')
    graph['1']['_meta']=dict(title='1. Original texture dump')
    return graph


def export_workflows(destination,schema):
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=True)
    for scale in (4,8):
        graph=build_graph(scale);ui=export_ui(graph,schema)
        by_type={node['type']:[] for node in ui['nodes']}
        for node in ui['nodes']:
            node['pos'][1]+=1000
            by_type[node['type']].append(node)
            if node['title'].endswith('1. Original texture dump'):node['pos']=[0,0]
            if node['type']=='LoadImage' and 'MaskEditor' in node['title']:node['pos']=[0,430]
            if node['type']=='SaveImage':node['pos']=[1300,0]
            if node['type']=='PreviewImage':node['pos']=[870,430]
        ui['last_node_id']+=1
        ui['nodes'].append(dict(id=ui['last_node_id'],type='Note',pos=[440,0],size=[800,310],flags={},order=0,mode=0,
            properties={},widgets_values=['PREVIEW ONLY — Strong Material\nOPAQUE materials/atlases only. Load the original in BOTH image nodes.\nOn image 2: right-click > Open in MaskEditor. Paint only fabric/stone/wood; leave faces, text, jewelry and atlas boundaries unpainted. Save the mask, then Run.\nNo paint = baseline unchanged. Outside the painted area remains baseline.\n8x baseline = Strong 4x + Lanczos 2x. Material detail is synthesized, not recovered ground truth.\nKeep results out of emulator Load folders until reviewed.']))
        for suffix,data in (('API',graph),('UI',ui)):
            (destination/f'Strong_Material_Masked_{scale}x_{suffix}.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
