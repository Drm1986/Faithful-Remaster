"""Strong Believer ablations and native-detail-preserving refinement graph."""
import copy
import json
from pathlib import Path

VERSION='strong-native-detail-v1'

DETAIL_SHADER=r'''#version 300 es
precision highp float;
uniform sampler2D u_image0; // SDXL decoded appearance
uniform sampler2D u_image1; // native Strong Believer hybrid detail
uniform float u_float0; // bounded local detail gain
uniform float u_float1; // low-frequency refinement influence
uniform float u_float2; // maximum tone correction before influence
in vec2 v_texCoord;
layout(location = 0) out vec4 fragColor0;
float lum(vec3 value) { return dot(value,vec3(0.2126,0.7152,0.0722)); }
void main() {
    vec2 stepUV=1.0/vec2(textureSize(u_image1,0));
    vec4 native=texture(u_image1,v_texCoord);
    vec3 nativeBlur=vec3(0.0), refinedBlur=vec3(0.0);
    vec3 lower=native.rgb, upper=native.rgb;
    float weights=0.0;
    for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) {
        float w=(x==0?2.0:1.0)*(y==0?2.0:1.0);
        vec2 uv=clamp(v_texCoord+vec2(float(x),float(y))*stepUV,stepUV*0.5,vec2(1.0)-stepUV*0.5);
        vec3 reference=texture(u_image1,uv).rgb;
        nativeBlur+=reference*w;
        refinedBlur+=texture(u_image0,uv).rgb*w;
        lower=min(lower,reference);upper=max(upper,reference);
        weights+=w;
    }
    nativeBlur/=weights;refinedBlur/=weights;
    // SDXL contributes bounded low-frequency appearance, not replacement edges.
    vec3 shift=clamp(refinedBlur-nativeBlur,vec3(-u_float2),vec3(u_float2))*u_float1;
    float detail=lum(native.rgb-nativeBlur)*u_float0;
    vec3 result=clamp(native.rgb+shift+vec3(detail),lower,upper);
    // Keep the exact native outer band. No implicit wrap/UV assumptions.
    vec2 pixel=v_texCoord/stepUV;
    vec2 dimensions=vec2(textureSize(u_image1,0));
    if(pixel.x<1.0||pixel.y<1.0||pixel.x>dimensions.x-1.0||pixel.y>dimensions.y-1.0)
        result=native.rgb;
    fragColor0=vec4(clamp(result,0.0,1.0),native.a);
}
'''


def build_graph(source=None,variant='detail_crisp_high'):
    if source is None:
        path=Path(__file__).parent/'workflows/baselines/Strong_Believer_11.10.87_API.json'
        source=json.loads(path.read_text(encoding='utf-8'))
    graph=copy.deepcopy(source)
    if variant=='baseline':return graph
    if variant=='native_hybrid':
        graph['4']['inputs']['images']=['15:26',0]
    elif variant=='vae_roundtrip':
        graph['12']['inputs']['samples']=['5',0]
        graph['4']['inputs']['images']=['12',0]
    elif variant in ('detail_restore','detail_crisp','detail_crisp_high'):
        graph['30:26']['inputs']['fragment_shader']=DETAIL_SHADER
        graph['30:26']['inputs']['images.image1']=['15:26',0]
        graph['30:27']['inputs']['value']={'detail_restore':0.18,'detail_crisp':0.7,'detail_crisp_high':1.1}[variant]
        graph['30:28']['inputs']['value']=0.12
        graph['30:29']['inputs']['value']=0.025
        graph['30:26']['_meta']={'title':'Strong Believer: preserved native detail + bounded refinement'}
    else:raise ValueError('Unknown Strong Believer ablation: '+variant)
    return graph


def export_ui(graph):
    """Flatten to native UI nodes; do not reuse the old shared subgraph IDs.

    The historic UI shared one subgraph definition for the distinct merge and
    final shader instances. Separate native nodes keep UI and API unambiguous.
    """
    path=Path(__file__).parent/'workflows/baselines/Strong_Believer_11.10.87_UI.json'
    baseline=json.loads(path.read_text(encoding='utf-8'))
    templates={node['type']:node for node in baseline['nodes']}
    for subgraph in baseline.get('definitions',{}).get('subgraphs',[]):
        templates.update({node['type']:node for node in subgraph['nodes']})
    ids={key:index+1 for index,key in enumerate(graph)}
    nodes=[];links=[];by_key={};depths={};level_rows={}
    def depth(key):
        if key not in depths:
            dependencies=[str(v[0]) for v in graph[key]['inputs'].values() if isinstance(v,list)]
            depths[key]=1+max((depth(v) for v in dependencies),default=-1)
        return depths[key]
    for order,(key,item) in enumerate(graph.items()):
        kind=item['class_type'];node=copy.deepcopy(templates[kind]);level=depth(key)
        row=level_rows.get(level,0);level_rows[level]=row+1
        node.update(id=ids[key],type=kind,pos=[level*440,row*430],size=[390,360],order=order,mode=0)
        node['title']=item.get('_meta',{}).get('title',kind)
        node['inputs']=[]
        for slot in node.get('outputs',[]):slot['links']=[]
        values=[v for v in item['inputs'].values() if not isinstance(v,list)]
        if kind=='KSampler':values.insert(1,'fixed')
        if kind=='LoadImage':values.append('image')
        node['widgets_values']=values
        if kind=='PrimitiveFloat':
            node['properties'].update(min=0,max=1.5,precision=3,step=0.01)
        for name,value in item['inputs'].items():
            if not isinstance(value,list):continue
            origin,slot=str(value[0]),int(value[1]);out_type=templates[graph[origin]['class_type']]['outputs'][slot]['type']
            link=len(links)+1
            node['inputs'].append(dict(name=name,type=out_type,link=link))
            links.append([link,ids[origin],slot,ids[key],len(node['inputs'])-1,out_type])
        nodes.append(node);by_key[key]=node
    for link,origin,slot,_,_,_ in links:
        by_key[next(key for key,value in ids.items() if value==origin)]['outputs'][slot]['links'].append(link)
    return dict(last_node_id=max(ids.values()),last_link_id=len(links),nodes=nodes,links=links,
                groups=[],config={},extra={'ds':{'scale':0.25,'offset':[20,20]}},version=0.4)
