"""Experimental Strong merge: donor supplies bounded low-frequency tone only."""
import copy,json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
TONE_SHADER=r'''#version 300 es
precision highp float;
uniform sampler2D u_image0; // native UltraSharp detail
uniform sampler2D u_image1; // cleanup donor
uniform sampler2D u_image2; // original Strong merge for the boundary
uniform float u_float0; // existing cleanup amount
uniform float u_float1; // existing shadow cleanup strength
uniform float u_float2; // existing dark-area strength
in vec2 v_texCoord;
layout(location = 0) out vec4 fragColor0;
float lum(vec3 c) { return dot(c,vec3(0.2126,0.7152,0.0722)); }
void main() {
    vec2 dimensions=vec2(textureSize(u_image0,0));
    vec2 pixel=v_texCoord*dimensions;
    if(pixel.x<4.0||pixel.y<4.0||pixel.x>dimensions.x-4.0||pixel.y>dimensions.y-4.0) {
        fragColor0=texture(u_image2,v_texCoord);return;
    }
    vec2 stepUV=1.0/dimensions;
    vec4 native=texture(u_image0,v_texCoord);
    vec3 nativeBlur=vec3(0.0), donorBlur=vec3(0.0);
    float total=0.0;
    for(int y=-4;y<=4;y++) for(int x=-4;x<=4;x++) {
        float w=float((5-abs(x))*(5-abs(y)));
        vec2 uv=clamp(v_texCoord+vec2(float(x),float(y))*stepUV,stepUV*0.5,vec2(1.0)-stepUV*0.5);
        nativeBlur+=texture(u_image0,uv).rgb*w;
        donorBlur+=texture(u_image1,uv).rgb*w;
        total+=w;
    }
    nativeBlur/=total;donorBlur/=total;
    float shade=smoothstep(0.02,0.14,max(lum(donorBlur)-lum(nativeBlur),0.0))*u_float1;
    float dark=(1.0-smoothstep(0.08,0.38,lum(nativeBlur)))*u_float2;
    float influence=clamp(max(u_float0,max(shade,dark)),0.0,0.85);
    // Never substitute donor edges or donor texture. Change tone at most 6/255
    // before influence, retaining native detail rather than source-grid noise.
    vec3 shift=clamp(donorBlur-nativeBlur,vec3(-6.0/255.0),vec3(6.0/255.0))*influence;
    fragColor0=vec4(clamp(native.rgb+shift,0.0,1.0),native.a);
}
'''


def build_graph(mode='tone_only', *, base_graph=None):
    if mode not in ('tone_only','native_only'):raise ValueError('Unsupported merge preview')
    graph=(copy.deepcopy(base_graph) if base_graph is not None else
        json.loads((ROOT/'workflows/Faithful_RGB_Workflow_API_Strong_Believer.json').read_text(encoding='utf-8')))
    if mode=='tone_only':
        graph['detail_tone_merge']=dict(class_type='GLSLShader',inputs=dict(fragment_shader=TONE_SHADER,size_mode='from_input',
            **{'images.image0':['2',0],'images.image1':['14',0],'images.image2':['15:26',0],
               'floats.u_float0':['15:27',0],'floats.u_float1':['15:29',0],'floats.u_float2':['15:30',0]}),
            _meta=dict(title='Native detail + bounded donor tone; legacy boundary'))
        native=['detail_tone_merge',0]
    else:native=['2',0]
    graph['5']['inputs']['pixels']=native[:]
    graph['30:26']['inputs']['images.image1']=native[:]
    graph['4']['inputs']['filename_prefix']='Faithful_PREVIEW_ONLY/Strong_'+mode
    return graph


def export_workflows(destination,schema):
    from rich_material_preview import export_ui
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=True)
    graph=build_graph();graph['1']['inputs']['image']='original_dump.png'
    ui=export_ui(graph,schema)
    for node in ui['nodes']:
        node['pos'][1]+=1000
        if node['type']=='LoadImage':node['pos']=[0,0]
        if node['type']=='SaveImage':node['pos']=[1300,0]
    ui['last_node_id']+=1
    ui['nodes'].append(dict(id=ui['last_node_id'],type='Note',pos=[440,0],size=[800,280],flags={},order=0,mode=0,properties={},
        widgets_values=['STRONG TONE-ONLY MERGE / EXPERIMENTAL PREVIEW\nChoose an ORIGINAL OPAQUE texture in Load Image, then Run.\nSame models, sampler and 4x scale as Strong. Cleanup changes low-frequency tone; native SR supplies the fine detail.\nTested outermost pixel boundary matches the current Strong baseline. This does not prove seamless tiling or VR stability.\nStone still fails the strict local source-detail floor. Keep this out of emulator Load folders until reviewed.\nTransparent/UI/effect assets remain on their existing recovery/alpha routes. No stable profile is changed.']))
    ui['extra']={'ds':{'scale':0.7,'offset':[40,40]}}
    (destination/'Strong_Tone_Only_Preview_API.json').write_text(json.dumps(graph,indent=2),encoding='utf-8')
    (destination/'Strong_Tone_Only_Preview_UI.json').write_text(json.dumps(ui,indent=2),encoding='utf-8')
    return ui
