shader_type spatial;
render_mode unshaded,cull_back,fog_disabled;
#include "res://shaders/shared.gdshaderinc"
#include "res://shaders/horizon.gdshaderinc"
uniform float radius=1400.;
void fragment(){
    float m=length((wp-CAMERA_POSITION_WORLD).xz);
    if(m<radius-167.)discard;
    vec3 wall=linear_color(tint.rgb);
    vec3 emission=vec3(0.);
    if(code.x<.5){
        vec2 index=floor(UV);
        vec2 filter_size=clamp(fwidth(UV)*.637,vec2(.0001),vec2(.465));
        float coarse=smoothstep(.34,1.23,max(fwidth(UV).x,fwidth(UV).y));
        bool end_wall=code.y>250.;
        float aperture=panel_mask(fract(UV)-.5,end_wall?vec2(.173,.269):vec2(.349,.284),filter_size);
        if(end_wall)aperture*=step(1.5,mod(index.x+code.y,3.));
        float variation=rand2(index+code.y);
        float window=mix(aperture,end_wall?.084:.389,coarse)*(1.-smoothstep(radius+1800.,radius+3950.,m));
        float lit=mix(smoothstep(.752,.816,variation),.137,coarse)*dusk;
        wall=mix(wall,vec3(.048,.066,.079),.66*window);
        emission=mix(vec3(.952,.448,.178),vec3(.778,.817,.833),step(.764,rand2(vec2(index.x,code.y))))*lit*window;
    }
    vec3 a=distant_plain(wp,CAMERA_POSITION_WORLD,dusk);
    vec3 sun=normalize(mix(vec3(.42,.76,.51), vec3(-.84,.125,.36),dusk));
    float warmth=max(.0,dot(normalize(wn),sun));
    vec3 illumination=mix(vec3(.47,.578,.63)+warmth*vec3(.57,.5,.44),vec3(.061,.098,.169)+warmth*vec3(.083,.038,.013),dusk);
    float edge=1.-smoothstep(2560.,6230.,m);
    float height_limit=mix(.65,1.,smoothstep(-3.,8.,wp.y));
    float attenuation=1.-exp(-m*mix(.000361,.000677,dusk));
    vec3 haze=mix(vec3(.246,.338,.416),vec3(.053,.074,.126),dusk);
    float clear=1.-smoothstep(radius-60.,radius+2620.,m);
    vec3 silhouette=mix(wall*illumination+emission*mix(.42,.73,clear),haze,attenuation);
    ALBEDO=mix(a,silhouette,edge*height_limit);
}
