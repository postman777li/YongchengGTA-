shader_type spatial;
render_mode diffuse_burley,cull_disabled;
#include "res://shaders/shared.gdshaderinc"
uniform sampler2D paper:source_color,filter_linear_mipmap_anisotropic,repeat_disable;
void fragment(){
    vec3 c=texture(paper,UV).rgb*linear_color(tint.rgb);
    float l=code.x;
    float luminous=clamp(.045+dusk*(.36+smoothstep(.03,.66,gray(c))),.0,1.65);
    ALBEDO=c;
    EMISSION=c*luminous*l;
    ROUGHNESS=.63;
    SPECULAR=.29;
}
