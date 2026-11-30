"""Experimental previews only; never install these as a live recovery profile."""
import copy
import json
from pathlib import Path

MODELS = ('4x-PBRify_UpscalerV4.safetensors', '4xTextureDAT2_otf.safetensors',
          '4xTextures_GTAV_rgt-s_dither.safetensors')
SEED = 531012038478315


def build_graph(model=MODELS[0], *, route='sr', scale=4):
    if model not in MODELS or route not in ('sr', 'rich', 'rich_balanced', 'supir') or scale not in (4, 8):
        raise ValueError('Unsupported preview configuration')
    if route == 'sr' and scale != 4:
        raise ValueError('These are native 4x models; 8x requires an explicit refinement route')
    from retro_recovery_workflow import build_graph as source_graph
    g = source_graph(model, opacity='continuous')
    rgb = ['3', 0]
    if scale == 8:
        g['11'] = dict(class_type='ImageScaleBy', inputs=dict(image=rgb, upscale_method='lanczos', scale_by=2.0))
        rgb = ['11', 0]
        g['7']['inputs']['scale_by'] = 8.0
    if route in ('rich', 'rich_balanced'):
        g['12'] = dict(class_type='CheckpointLoaderSimple', inputs=dict(ckpt_name='dreamshaperXL_lightningDPMSDE.safetensors'))
        g['13'] = dict(class_type='TiledDiffusion', inputs=dict(model=['12', 0], method='Mixture of Diffusers',
            tile_width=512, tile_height=512, tile_overlap=64, tile_batch_size=1))
        g['14'] = dict(class_type='CLIPTextEncode', inputs=dict(clip=['12', 1], text='game material texture, preserve original material, original colors and pattern layout, subtle surface detail, flat diffuse lighting'))
        g['15'] = dict(class_type='CLIPTextEncode', inputs=dict(clip=['12', 1], text='new objects, changed pattern, text, gloss, specular highlights, shadows, seams, blurry, oversharpened'))
        g['16'] = dict(class_type='ControlNetLoader', inputs=dict(control_net_name='xinsir_tile_sdxl.safetensors'))
        g['17'] = dict(class_type='ControlNetApplyAdvanced', inputs=dict(positive=['14', 0], negative=['15', 0],
            control_net=['16', 0], image=rgb, strength=1.0, start_percent=0.0, end_percent=1.0))
        g['18'] = dict(class_type='VAEEncodeTiled', inputs=dict(pixels=rgb, vae=['12', 2], tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8))
        g['19'] = dict(class_type='KSampler', inputs=dict(model=['13', 0], positive=['17', 0], negative=['17', 1],
            latent_image=['18', 0], seed=SEED, steps=8, cfg=2.0, sampler_name='dpmpp_sde', scheduler='karras', denoise=0.24))
        g['20'] = dict(class_type='VAEDecodeTiled', inputs=dict(samples=['19', 0], vae=['12', 2], tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8))
        if route == 'rich_balanced':
            g['19']['inputs']['denoise'] = 0.16
            g['21'] = dict(class_type='ImageBlend', inputs=dict(image1=rgb, image2=['20', 0],
                blend_factor=0.35, blend_mode='normal'),
                _meta=dict(title='Material influence: 35% refined / 65% native SR'))
            rgb = ['21', 0]
        else:
            rgb = ['20', 0]
    elif route == 'supir':
        # File loader bypasses the failed CLIP conversion in the wrapper's
        # v2 input loader on the tested installation.
        g['13'] = dict(class_type='SUPIR_model_loader', inputs=dict(sdxl_model='dreamshaperXL_lightningDPMSDE.safetensors',
            supir_model='SUPIR-v0F_fp16.safetensors', fp8_unet=False, diffusion_dtype='bf16'))
        g['14'] = dict(class_type='SUPIR_first_stage', inputs=dict(SUPIR_VAE=['13', 1], image=rgb, use_tiled_vae=True,
            encoder_tile_size=512, decoder_tile_size=512, encoder_dtype='fp32'))
        g['15'] = dict(class_type='SUPIR_encode', inputs=dict(SUPIR_VAE=['14', 0], image=['14', 1], use_tiled_vae=True,
            encoder_tile_size=512, encoder_dtype='fp32'))
        g['16'] = dict(class_type='SUPIR_conditioner', inputs=dict(SUPIR_model=['13', 0], latents=['14', 2],
            positive_prompt='game material texture, preserve original colors, material and pattern layout, subtle surface detail, flat diffuse lighting',
            negative_prompt='new objects, changed pattern, glossy, specular highlights, shadows, blurry, seams'))
        g['17'] = dict(class_type='SUPIR_sample', inputs=dict(SUPIR_model=['13', 0], latents=['15', 0], positive=['16', 0], negative=['16', 1],
            seed=SEED, steps=10, cfg_scale_start=3.0, cfg_scale_end=3.0, EDM_s_churn=1, s_noise=1.0, DPMPP_eta=1.0,
            control_scale_start=1.5, control_scale_end=1.0, restore_cfg=4.0, keep_model_loaded=False,
            sampler='TiledRestoreDPMPP2MSampler', sampler_tile_size=512, sampler_tile_stride=256))
        g['18'] = dict(class_type='SUPIR_decode', inputs=dict(SUPIR_VAE=['14', 0], latents=['17', 0], use_tiled_vae=True, decoder_tile_size=512, decoder_dtype='fp32'))
        rgb = ['18', 0]
    g['10']['inputs']['image'] = rgb
    g['4']['inputs']['filename_prefix'] = f'Faithful_PREVIEW_ONLY/{route}_{scale}x'
    return g


def export_ui(graph, schema):
    """Use the installed server schema for widget order, socket types and links."""
    graph = copy.deepcopy(graph)
    ids = {key: i+1 for i, key in enumerate(graph)}
    nodes, links = [], []
    for key, item in graph.items():
        kind = item['class_type']; spec = schema[kind]
        node = dict(id=ids[key], type=kind, title='PREVIEW ONLY / '+item.get('_meta',{}).get('title',kind), pos=[(ids[key]-1)%5*430, (ids[key]-1)//5*420],
            size=[400, 350], flags={}, order=ids[key]-1, mode=0, inputs=[], outputs=[],
            properties={'Node name for S&R':kind}, widgets_values=[])
        for group in ('required', 'optional'):
            for name, definition in spec['input'].get(group, {}).items():
                if name not in item['inputs']: continue
                value = item['inputs'][name]
                if isinstance(value, list):
                    origin, slot = value; output_type = schema[graph[origin]['class_type']]['output'][slot]
                    number = len(links)+1
                    links.append([number, ids[origin], slot, ids[key], len(node['inputs']), output_type])
                    node['inputs'].append(dict(name=name, type=output_type, link=number))
                else:
                    node['widgets_values'].append(value)
                    options = definition[1] if len(definition)>1 and isinstance(definition[1], dict) else {}
                    if name in ('seed', 'noise_seed') and options.get('control_after_generate', True):
                        node['widgets_values'].append('fixed')
        # Shader nodes add sockets dynamically; object_info cannot enumerate
        # them. Preserve those links too when embedding the Strong graph.
        known={value['name'] for value in node['inputs']}
        for name,value in item['inputs'].items():
            if name in known or not isinstance(value,list):continue
            origin,slot=value;output_type=schema[graph[origin]['class_type']]['output'][slot]
            number=len(links)+1
            links.append([number,ids[origin],slot,ids[key],len(node['inputs']),output_type])
            node['inputs'].append(dict(name=name,type=output_type,link=number))
        if kind == 'LoadImage': node['widgets_values'].append('image')
        for slot, output_type in enumerate(spec['output']):
            node['outputs'].append(dict(name=spec.get('output_name', spec['output'])[slot], type=output_type,
                links=[link[0] for link in links if link[1]==ids[key] and link[2]==slot], slot_index=slot))
        nodes.append(node)
    for node in nodes:
        for slot, output in enumerate(node['outputs']):
            output['links'] = [link[0] for link in links if link[1]==node['id'] and link[2]==slot]
    return dict(last_node_id=len(nodes), last_link_id=len(links), nodes=nodes, links=links, groups=[], config={}, extra={}, version=0.4)


def export_workflows(destination, schema):
    destination = Path(destination); destination.mkdir(parents=True, exist_ok=True)
    configs = [('PBRify_SR_4x', MODELS[0], 'sr', 4), ('TextureDAT2_SR_4x', MODELS[1], 'sr', 4),
               ('RGT_Dither_SR_4x', MODELS[2], 'sr', 4), ('PBRify_Rich_4x', MODELS[0], 'rich', 4),
               ('PBRify_Rich_8x', MODELS[0], 'rich', 8), ('PBRify_SUPIR_F_8x', MODELS[0], 'supir', 8),
               ('PBRify_Rich_Balanced_4x', MODELS[0], 'rich_balanced', 4),
               ('PBRify_Rich_Balanced_8x', MODELS[0], 'rich_balanced', 8)]
    for name, model, route, scale in configs:
        graph = build_graph(model, route=route, scale=scale)
        for suffix, data in (('API', graph), ('UI', export_ui(graph, schema))):
            (destination/(name+'_'+suffix+'.json')).write_text(json.dumps(data, indent=2), encoding='utf-8')
