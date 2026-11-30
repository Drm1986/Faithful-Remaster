"""Production Fruitful Seed: official SeedVR2 3B, zero extra noise, automatic 4x.

Cutout opacity comes from the existing Separate Alpha graph. Protected effects
and continuous opacity keep their original-alpha contract in the application.
"""

VERSION = 'seedvr2-official-zero-noise-auto4x-v1'


def build_graph(seed=42):
    graph = {
        '1': {'class_type': 'LoadImage', 'inputs': {'image': 'original_dump.png'}},
        '20': {'class_type': 'SeedVR2LoadDiTModel', 'inputs': {
            'model': 'seedvr2_ema_3b_fp8_e4m3fn.safetensors', 'device': 'cuda:0',
            'offload_device': 'cpu', 'blocks_to_swap': 24, 'swap_io_components': True,
            'cache_model': False, 'attention_mode': 'sdpa'}},
        '21': {'class_type': 'SeedVR2LoadVAEModel', 'inputs': {
            'model': 'ema_vae_fp16.safetensors', 'device': 'cuda:0',
            'encode_tiled': True, 'decode_tiled': True,
            'encode_tile_size': 512, 'decode_tile_size': 512,
            'encode_tile_overlap': 128, 'decode_tile_overlap': 128,
            'offload_device': 'cpu', 'cache_model': False}},
        '40': {'class_type': 'GetImageSize', 'inputs': {'image': ['1', 0]}},
        '41': {'class_type': 'ComfyMathExpression', 'inputs': {
            'expression': 'min(a,b)*4', 'values.a': ['40', 0], 'values.b': ['40', 1]}},
        '11': {'class_type': 'SeedVR2VideoUpscaler', 'inputs': {
            'image': ['1', 0], 'dit': ['20', 0], 'vae': ['21', 0],
            'seed': seed, 'resolution': ['41', 1], 'max_resolution': 0,
            'batch_size': 1, 'uniform_batch_size': False, 'color_correction': 'none',
            'input_noise_scale': 0.0, 'latent_noise_scale': 0.0,
            'temporal_overlap': 0, 'prepend_frames': 0, 'offload_device': 'cpu'}},
        '30': {'class_type': 'MaskToImage', 'inputs': {'mask': ['1', 1]}},
        '31': {'class_type': 'ImageScaleBy', 'inputs': {
            'image': ['30', 0], 'upscale_method': 'lanczos', 'scale_by': 4}},
        '33': {'class_type': 'ImageToMask', 'inputs': {'image': ['31', 0], 'channel': 'red'}},
        '32': {'class_type': 'JoinImageWithAlpha', 'inputs': {'image': ['11', 0], 'alpha': ['33', 0]}},
        '4': {'class_type': 'SaveImage', 'inputs': {
            'images': ['32', 0], 'filename_prefix': 'faithful_fruitful_seed_zero_noise'}},
    }
    # Reuse the existing Separate Alpha nodes/settings verbatim, not a new mask
    # generator. Comfy masks are inverse opacity, hence the final inversion.
    import json
    from pathlib import Path
    import copy
    alpha = json.loads((Path(__file__).parent/'workflows/Faithful_Alpha_Workflow_API.json').read_text())
    remap = {key: '1' if key == '1' else str(100+int(key)) for key in alpha}
    for key, node in alpha.items():
        if key in ('1', '5'):
            continue
        node = copy.deepcopy(node)
        for field, value in node['inputs'].items():
            if isinstance(value, list) and len(value) == 2 and str(value[0]) in remap:
                node['inputs'][field] = [remap[str(value[0])], value[1]]
        graph[remap[key]] = node
    for key in ('30', '31', '33'):
        del graph[key]
    graph['120'] = {'class_type':'ImageToMask','inputs':{'image':['112',0],'channel':'red'}}
    graph['121'] = {'class_type':'InvertMask','inputs':{'mask':['120',0]}}
    graph['32']['inputs']['alpha'] = ['121',0]
    titles = {'11': 'Fruitful Seed - ZERO noise - automatic 4x',
              '41': 'Shortest source edge x4 (automatic)',
              '32': 'SeedVR2 RGB + existing Separate Alpha workflow'}
    for key, node in graph.items():
        node['_meta'] = {'title': titles.get(key, node['class_type'])}
    return graph
