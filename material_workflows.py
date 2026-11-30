"""Separate material appearance sampling from original-dump structural guidance."""
import copy

VERSION = 'dual-input-material-v1'
MODEL_PROFILES = {'Installed Lightning': 'dreamshaperXL_lightningDPMSDE.safetensors',
                  'SDXL Quality (model required)': 'sd_xl_base_1.0.safetensors'}


def configure_refinement(graph, level):
    graph = copy.deepcopy(graph)
    model = str(graph['11']['inputs']['ckpt_name']).lower()
    lightning = 'lightning' in model
    steps = {'Subtle': 4, 'Balanced': 6, 'Rich': 8}[level] if lightning else 24
    graph['6']['inputs'].update(steps=steps, cfg=2.0 if lightning else 4.5,
        sampler_name='dpmpp_sde' if lightning else 'dpmpp_2m', scheduler='karras',
        denoise={'Subtle': 0.18, 'Balanced': 0.24, 'Rich': 0.30}[level])
    graph['13'] = {'class_type': 'LoadImage', 'inputs': {'image': '__original_structure_guide__.png'},
                   '_meta': {'title': 'ORIGINAL dump structural guide (upload separately)'}}
    graph['7']['inputs'].update(image=['13', 0], strength=0.95)
    for node in ('5', '12'):
        graph[node]['class_type'] = 'VAEEncodeTiled' if node == '5' else 'VAEDecodeTiled'
        graph[node]['inputs'].update(tile_size=512, overlap=64, temporal_size=64, temporal_overlap=8)
    return graph
