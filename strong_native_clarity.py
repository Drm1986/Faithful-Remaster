"""Standalone A/B/C for Strong's native small-texture path; not a live change."""
import json
from pathlib import Path

DEPTH_SHADER=r'''#version 300 es
precision highp float;
uniform sampler2D u_image0;
uniform sampler2D u_image1; // learned 8x donor; high-frequency luma only
uniform float u_float0; // fine luma contrast
uniform float u_float1; // middle-scale shading contrast
uniform float u_float2; // maximum luma change
in vec2 v_texCoord;
layout(location = 0) out vec4 fragColor0;
float lum(vec3 c){return dot(c,vec3(0.2126,0.7152,0.0722));}
void main(){
    vec2 dims=vec2(textureSize(u_image0,0));vec2 stepUV=1.0/dims;
    vec4 base=texture(u_image0,v_texCoord);
    vec3 low=base.rgb,high=base.rgb,nearBlur=vec3(0.0),middleBlur=vec3(0.0),donorBlur=vec3(0.0);
    float nearWeight=0.0,middleWeight=0.0;
    for(int y=-3;y<=3;y++)for(int x=-3;x<=3;x++){
        vec2 uv=clamp(v_texCoord+vec2(float(x),float(y))*stepUV,stepUV*.5,vec2(1.0)-stepUV*.5);
        vec3 c=texture(u_image0,uv).rgb;
        float w=float((4-abs(x))*(4-abs(y)));
        middleBlur+=c*w;donorBlur+=texture(u_image1,uv).rgb*w;middleWeight+=w;
        if(abs(x)<=1&&abs(y)<=1){
            float n=float((2-abs(x))*(2-abs(y)));
            nearBlur+=c*n;nearWeight+=n;low=min(low,c);high=max(high,c);
        }
    }
    nearBlur/=nearWeight;middleBlur/=middleWeight;donorBlur/=middleWeight;
    float detail=lum(base.rgb-nearBlur)*u_float0+lum(nearBlur-middleBlur)*u_float1;
    float edge=max(lum(high)-lum(low),0.0);
    float donorFine=lum(texture(u_image1,v_texCoord).rgb-donorBlur)-lum(base.rgb-middleBlur);
    detail+=clamp(donorFine,-3.0/255.0,3.0/255.0)*.5*(1.0-smoothstep(.02,.12,edge));
    float y=lum(base.rgb);
    float protect=smoothstep(.015,.10,y)*(1.0-smoothstep(.88,.99,y));
    float delta=clamp(detail,-u_float2,u_float2)*protect;
    vec3 result=clamp(base.rgb+vec3(delta),low,high);
    vec2 pixel=v_texCoord*dims;
    if(pixel.x<1.0||pixel.y<1.0||pixel.x>dims.x-1.0||pixel.y>dims.y-1.0)result=base.rgb;
    fragColor0=vec4(result,base.a);
}
'''


def build_graph(opacity='continuous'):
    from retro_recovery_workflow import build_graph as native
    graph=native('4x-UltraSharpV2.safetensors',opacity=opacity)
    graph['4']['inputs']['filename_prefix']='Faithful_Strong_Test/A_Current_native_4x'
    graph.update({
        '11':dict(class_type='ImageUpscaleWithModel',inputs=dict(upscale_model=['2',0],image=['3',0])),
        '12':dict(class_type='ImageScaleBy',inputs=dict(image=['11',0],upscale_method='lanczos',scale_by=.5)),
        '13':dict(class_type='ImageScaleBy',inputs=dict(image=['6',0],upscale_method='bilinear' if opacity=='continuous' else 'nearest-exact',scale_by=8.0)),
        '14':dict(class_type='ImageToMask',inputs=dict(image=['13',0],channel='red')),
        '15':dict(class_type='InvertMask',inputs=dict(mask=['14',0])),
        '16':dict(class_type='JoinImageWithAlpha',inputs=dict(image=['12',0],alpha=['15',0])),
        '17':dict(class_type='SaveImage',inputs=dict(images=['16',0],filename_prefix='Faithful_Strong_Test/B_UltraSharp_cascade_8x')),
        '18':dict(class_type='GLSLShader',inputs={'fragment_shader':DEPTH_SHADER,'size_mode':'from_input',
            'images.image0':['24',0],'images.image1':['12',0],
            'floats.u_float0':['19',0],'floats.u_float1':['20',0],'floats.u_float2':['21',0]}),
        '19':dict(class_type='PrimitiveFloat',inputs=dict(value=.22)),
        '20':dict(class_type='PrimitiveFloat',inputs=dict(value=.25)),
        '21':dict(class_type='PrimitiveFloat',inputs=dict(value=.025)),
        '22':dict(class_type='JoinImageWithAlpha',inputs=dict(image=['18',0],alpha=['15',0])),
        '23':dict(class_type='SaveImage',inputs=dict(images=['22',0],filename_prefix='Faithful_Strong_Test/C_Clarity_preview_8x')),
        '24':dict(class_type='ImageScaleBy',inputs=dict(image=['3',0],upscale_method='lanczos',scale_by=2.0)),
    })
    for key,title in {'1':'ORIGINAL low-res dump — small-texture Strong path',
        '2':'UltraSharpV2 — unchanged Strong native model','4':'A — current small-texture Strong 4x',
        '11':'Additional learned SR (16x intermediate)','12':'Final 8x — Lanczos downsize from learned 16x',
        '17':'B — cascaded Strong-native 8x (experimental)','18':'Pinned Strong structure + bounded luma/detail transfer',
        '19':'Fine detail gain: 0.22','20':'Shading contrast gain: 0.25','21':'Maximum RGB/luma change: 0.025',
        '23':'C — Strong 8x clarity preview (review before use)',
        '24':'Fixed Strong 4x geometry at 8x canvas — deterministic reference'}.items():graph[key]['_meta']=dict(title=title)
    return graph


def export(destination,schema,image='original_dump.png'):
    from rich_material_preview import export_ui
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=True)
    for opacity in ('continuous','cutout'):
        graph=build_graph(opacity);graph['1']['inputs']['image']=image
        for suffix,data in (('API',graph),('UI',export_ui(graph,schema))):
            (destination/f'Strong_Native_Clarity_{opacity}_{suffix}.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
