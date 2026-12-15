shader_type spatial;
render_mode unshaded,cull_back,fog_disabled;
uniform float dusk=0.;
#include "res://shaders/horizon.gdshaderinc"
uniform sampler2D apron:source_color,filter_linear_mipmap_anisotropic,repeat_disable;
varying vec3 wp;
void vertex(){
    wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
    vec2 uv=(wp.xz+vec2(6144.,5632.))/vec2(14336.,10240.);
    float inside=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
    vec4 ao=texture(apron,uv);
    float meters=length((wp-CAMERA_POSITION_WORLD).xz);
    vec3 colour=ao.rgb*mix(vec3(.84,.91,.89),vec3(.135,.164,.217),dusk);
    colour+=max(.0,ao.a-.00784)*dusk*vec3(.195,.101,.052);
    float opacity=exp(-meters*mix(.000383,.000701,dusk));
    vec3 haze=mix(vec3(.247,.346,.409),vec3(.056,.082,.136),dusk);
    vec3 ground=mix(haze,colour,opacity);
    float extent=smoothstep(.0,.012,inside)*(1.-smoothstep(3190.,6590.,meters));
    ALBEDO=mix(distant_plain(wp,CAMERA_POSITION_WORLD,dusk),ground,extent);
}
