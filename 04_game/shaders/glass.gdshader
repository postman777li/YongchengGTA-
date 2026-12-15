shader_type spatial;
render_mode diffuse_burley,cull_disabled,depth_draw_never;
#include "res://shaders/shared.gdshaderinc"
void fragment(){
    vec3 dir=normalize(CAMERA_POSITION_WORLD-wp);
    vec3 n=normalize(wn);
    vec3 env=sky_glass(n,dir,.92);
    vec3 ref=reflect(-dir,n);
    float fr=pow(max(.0,1.-abs(dot(dir,n))),2.);
    vec2 pos=vec2(dot(wp.xz,n.zx*vec2(1.,-1.)),wp.y);
    float dirt=.66*noise2(pos*1.64)+.34*noise2(pos*13.);
    float lights=noise2(floor(ref.xy*vec2(20.,7.)+ref.zy*vec2(4.,3.)));
    vec3 tint0=linear_color(tint.rgb);
    ALBEDO=tint0*(.74+.18*dirt);
    SPECULAR=.67;
    ROUGHNESS=.093+.155*dirt;
    METALLIC=.23;
    EMISSION=env*(.49+.39*lights)+vec3(.36,.18,.077)*dusk*fr*smoothstep(.81,.84,lights);
    ALPHA=clamp(.145+fr*.46+.086*dirt+.16*code.y,.10,.76);
}
