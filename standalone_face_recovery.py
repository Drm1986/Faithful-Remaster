"""Standalone Comfy A/B: native RealESRGAN vs bounded SDXL Tile refinement."""
import json
from pathlib import Path


def build_graph(opacity='continuous'):
    from retro_recovery_workflow import build_graph as sr
    graph=sr('RealESRGAN_x4plus.safetensors',opacity=opacity)
    graph['1']['inputs']['image']='original_dump.png'
    graph['4']['inputs']['filename_prefix']='Faithful_Test/RealESRGAN_only_4x'
    graph.update({
        '11':dict(class_type='CheckpointLoaderSimple',inputs=dict(ckpt_name='dreamshaperXL_lightningDPMSDE.safetensors')),
        '12':dict(class_type='CLIPTextEncode',inputs=dict(text='faithful restoration of the provided game texture, preserve the exact painted style, original eye shape and reflections, original colors and facial features',clip=['11',1])),
        '13':dict(class_type='CLIPTextEncode',inputs=dict(text='redrawn eyes, changed face, photorealistic skin, pores, new lines, changed highlights, extra details, invented objects, text, blur, oversharpening',clip=['11',1])),
        '14':dict(class_type='ControlNetLoader',inputs=dict(control_net_name='controlnet-tile-sdxl-1.0.safetensors')),
        '15':dict(class_type='ImageScaleBy',inputs=dict(image=['3',0],upscale_method='lanczos',scale_by=4.0)),
        '16':dict(class_type='ControlNetApplyAdvanced',inputs=dict(positive=['12',0],negative=['13',0],control_net=['14',0],image=['24',0],strength=1.0,start_percent=0.0,end_percent=1.0)),
        '17':dict(class_type='VAEEncode',inputs=dict(pixels=['15',0],vae=['11',2])),
        '18':dict(class_type='KSampler',inputs=dict(model=['11',0],positive=['16',0],negative=['16',1],latent_image=['17',0],seed=42,steps=1,cfg=4.0,sampler_name='euler',scheduler='karras',denoise=.08)),
        '19':dict(class_type='VAEDecode',inputs=dict(samples=['18',0],vae=['11',2])),
        '20':dict(class_type='ImageScaleBy',inputs=dict(image=['19',0],upscale_method='area',scale_by=.25)),
        '21':dict(class_type='ImageBlend',inputs=dict(image1=['3',0],image2=['20',0],blend_factor=.15,blend_mode='normal')),
        '22':dict(class_type='JoinImageWithAlpha',inputs=dict(image=['21',0],alpha=['9',0])),
        '23':dict(class_type='ImageScaleBy',inputs=dict(image=['1',0],upscale_method='lanczos',scale_by=4.0)),
        '24':dict(class_type='ImageScaleBy',inputs=dict(image=['23',0],upscale_method='lanczos',scale_by=4.0)),
        '30':dict(class_type='SaveImage',inputs=dict(images=['22',0],filename_prefix='Faithful_Test/RealESRGAN_ControlNet_guarded_4x')),
    })
    titles={'1':'1. ORIGINAL dump — choose low-res source, never a replacement',
        '2':'RealESRGAN x4plus — shared RGB base','4':'A — RealESRGAN ONLY (baseline)',
        '7':'Original alpha only — '+('bilinear soft opacity' if opacity=='continuous' else 'nearest binary opacity'),
        '11':'Existing SDXL Lightning checkpoint','15':'SDXL working view (16x source) — final output stays 4x',
        '16':'Tile structure guidance — not an identity guarantee',
        '18':'Fixed seed 42 / denoise 0.08 — experimental refinement',
        '21':'Only 15% refined RGB over 85% RealESRGAN',
        '23':'ControlNet guide from ORIGINAL — deterministic resize, no AI',
        '24':'Original structure guide matches the SDXL working dimensions',
        '30':'B — GUARDED CONTROLNET (compare before using)'}
    for key,title in titles.items():graph[key]['_meta']=dict(title=title)
    return graph


def export_ui(graph):
    # UI node types and widgets are explicit to keep files editable without plugins.
    outputs={'LoadImage':['IMAGE','MASK'],'UpscaleModelLoader':['UPSCALE_MODEL'],
        'ImageUpscaleWithModel':['IMAGE'],'SaveImage':[],'InvertMask':['MASK'],
        'MaskToImage':['IMAGE'],'ImageScaleBy':['IMAGE'],'ImageToMask':['MASK'],
        'JoinImageWithAlpha':['IMAGE'],'CheckpointLoaderSimple':['MODEL','CLIP','VAE'],
        'CLIPTextEncode':['CONDITIONING'],'ControlNetLoader':['CONTROL_NET'],
        'ControlNetApplyAdvanced':['CONDITIONING','CONDITIONING'],'VAEEncode':['LATENT'],
        'KSampler':['LATENT'],'VAEDecode':['IMAGE'],'ImageBlend':['IMAGE']}
    positions={'1':(0,100),'2':(400,0),'3':(800,0),'4':(1200,0),
        '5':(400,450),'6':(800,450),'7':(1200,450),'8':(1600,450),'9':(2000,450),'10':(1600,0),
        '11':(0,900),'12':(400,800),'13':(400,1100),'14':(400,1400),
        '15':(800,800),'16':(1200,900),'17':(1200,1300),'18':(1600,900),
        '19':(2000,900),'20':(2400,900),'21':(2800,900),'22':(3200,900),'23':(400,1700),'24':(800,1700),'30':(3600,900)}
    nodes=[];links=[];by_id={}
    for order,(key,node) in enumerate(graph.items()):
        kind=node['class_type'];widgets=[v for v in node['inputs'].values() if not isinstance(v,list)]
        if kind=='KSampler':widgets.insert(1,'fixed')
        if kind=='LoadImage':widgets.append('image')
        ui=dict(id=int(key),type=kind,pos=list(positions[key]),size=[350,240],flags={},order=order,mode=0,
            inputs=[],outputs=[dict(name=t,type=t,links=[]) for t in outputs[kind]],
            properties={'Node name for S&R':kind},widgets_values=widgets,
            title=node.get('_meta',{}).get('title',kind))
        for name,value in node['inputs'].items():
            if not isinstance(value,list):continue
            origin,slot=str(value[0]),value[1];dtype=outputs[graph[origin]['class_type']][slot]
            link=len(links)+1;links.append([link,int(origin),slot,int(key),len(ui['inputs']),dtype])
            ui['inputs'].append(dict(name=name,type=dtype,link=link))
        nodes.append(ui);by_id[key]=ui
    for link,origin,slot,_,_,_ in links:by_id[str(origin)]['outputs'][slot]['links'].append(link)
    return dict(last_node_id=30,last_link_id=len(links),nodes=nodes,links=links,groups=[],config={},
        extra={'ds':{'scale':.28,'offset':[35,80]}},version=.4)


def export(destination,image='original_dump.png'):
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=True)
    for opacity in ('continuous','cutout'):
        graph=build_graph(opacity);graph['1']['inputs']['image']=image
        for suffix,data in (('API',graph),('UI',export_ui(graph))):
            (destination/f'RealESRGAN_ControlNet_AB_{opacity}_{suffix}.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    pure={key:node for key,node in build_graph('continuous').items() if int(key)<=10}
    pure['1']['inputs']['image']=image
    for suffix,data in (('API',pure),('UI',export_ui(pure))):
        (destination/f'RealESRGAN_Only_4x_{suffix}.json').write_text(json.dumps(data,indent=2),encoding='utf-8')


if __name__=='__main__':export(Path(__file__).parent/'dist/Standalone_RealESRGAN_ControlNet_Test')
