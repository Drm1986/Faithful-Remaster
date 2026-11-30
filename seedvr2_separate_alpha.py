"""Unmodified SeedVR2 appearance plus the existing Separate Alpha workflow.

No contour filtering, rim compositing, alpha levels, reference transfer or
fallback mask is added. The processed opacity is attached after RGB generation.
"""
import copy
import json
from pathlib import Path


def build_separate_alpha_graph(alpha_path=None, *, postprocess=False, seed=42):
    alpha_path=Path(alpha_path or Path(__file__).parent/'workflows/Faithful_Alpha_Workflow_API.json')
    legacy=json.loads(alpha_path.read_text(encoding='utf-8-sig'))
    if legacy.get('1',{}).get('class_type')!='LoadImage' or legacy.get('5',{}).get('class_type')!='SaveImage':
        raise ValueError('Expected the existing Separate Alpha Load 1 / Save 5 workflow')
    if postprocess:
        graph={
            '1':{'class_type':'LoadImage','inputs':{'image':'original_dump.png'}},
            '2':{'class_type':'LoadImage','inputs':{'image':'unchanged_seedvr2_4x.png'}},
        }
        rgb=['2',0]
    else:
        from seedvr2_workflow import build_graph
        graph=build_graph(seed=seed,scale=4)
        # Preserve the native SeedVR2 template's existing RGBA conditioning.
        graph['15']={'class_type':'JoinImageWithAlpha','inputs':{'image':['1',0],'alpha':['1',1]}}
        graph['2']['inputs']['image']=['15',0]
        rgb=['11',0]
    mapping={key:'1' if key=='1' else str(100+int(key)) for key in legacy}
    for key,node in legacy.items():
        if key in ('1','5'):continue
        clone=copy.deepcopy(node)
        for name,value in clone['inputs'].items():
            if isinstance(value,list) and len(value)==2 and str(value[0]) in mapping:
                clone['inputs'][name]=[mapping[str(value[0])],value[1]]
        graph[mapping[key]]=clone
    output=legacy['5']['inputs']['images']
    alpha_image=[mapping[str(output[0])],output[1]]
    graph.update({
        '120':{'class_type':'ImageToMask','inputs':{'image':alpha_image,'channel':'red'}},
        '121':{'class_type':'InvertMask','inputs':{'mask':['120',0]}},
        '122':{'class_type':'JoinImageWithAlpha','inputs':{'image':rgb,'alpha':['121',0]}},
        '4':{'class_type':'SaveImage','inputs':{'images':['122',0],'filename_prefix':'SeedVR2_Separate_Alpha'}},
        '123':{'class_type':'SaveImage','inputs':{'images':alpha_image,'filename_prefix':'Separate_Alpha_Processed'}},
        '124':{'class_type':'SaveImage','inputs':{'images':rgb,'filename_prefix':'SeedVR2_Unchanged'}},
    })
    titles={'1':'ORIGINAL dump (RGB and alpha source)','2':'Unchanged SeedVR2 output (4x)' if postprocess else 'Native SeedVR2 appearance upscale',
        '110':'Existing Alpha Workflow model (unchanged)','120':'Processed opacity from existing Alpha workflow',
        '121':'Comfy inverse-mask adapter only','122':'SeedVR2 RGB + processed separate alpha',
        '4':'FINAL SeedVR2 + Separate Alpha','123':'Processed alpha evidence','124':'Unchanged SeedVR2 evidence'}
    for key,node in graph.items():
        node['_meta']={'title':titles.get(key,node.get('_meta',{}).get('title',node['class_type']))}
    return graph
