"""Attach the existing Separate Alpha graph to an independent RGB route."""
import copy
import json
from pathlib import Path

ALPHA_PATH = Path(__file__).parent/'workflows/Faithful_Alpha_Workflow_API.json'


def attach(graph, load_node='1', save_node='4'):
    graph = copy.deepcopy(graph)
    alpha = json.loads(ALPHA_PATH.read_text(encoding='utf-8-sig'))
    remap = {key: str(load_node) if key == '1' else 'separate_alpha_'+key for key in alpha}
    rgb = graph[str(save_node)]['inputs']['images']
    for key, node in alpha.items():
        if key in ('1', '5'):
            continue
        node = copy.deepcopy(node)
        for field, value in node['inputs'].items():
            if isinstance(value, list) and len(value) == 2 and str(value[0]) in remap:
                node['inputs'][field] = [remap[str(value[0])], value[1]]
        if remap[key] in graph:
            raise ValueError('Separate Alpha node collision')
        graph[remap[key]] = node
    output = alpha['5']['inputs']['images']
    opacity = [remap[str(output[0])], output[1]]
    graph.update({
        'separate_alpha_mask': {'class_type':'ImageToMask','inputs':{'image':opacity,'channel':'red'}},
        'separate_alpha_inverse': {'class_type':'InvertMask','inputs':{'mask':['separate_alpha_mask',0]}},
        'separate_alpha_join': {'class_type':'JoinImageWithAlpha','inputs':{'image':rgb,'alpha':['separate_alpha_inverse',0]}},
    })
    graph[str(save_node)]['inputs']['images'] = ['separate_alpha_join',0]
    return graph
