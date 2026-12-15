shader_type spatial;
render_mode diffuse_burley, cull_disabled;
#include "res://shaders/shared.gdshaderinc"
uniform sampler2D lettering:source_color,filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D placenames:filter_linear_mipmap_anisotropic,repeat_disable;
// Screen-door dissolve preserves depth for overlapping wheels, limbs and bodywork.
instance uniform float dissolve : instance_index(6) = 0.0;
void fragment(){
    if(dissolve>.00001 && fract(52.982*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715)))) < dissolve)discard;
    vec3 c=linear_color(tint.rgb);
    if(code.y>.5){
        float mask=texture(placenames,UV).r;
        if(mask<.365)discard;
        c*=.69+.31*mask;
    } else {
        c*=texture(lettering,UV).rgb;
    }
    float f=code.x>.5?.055+dusk*(.26+.97*smoothstep(.13,.6,gray(c))):.0;
    ALBEDO=c;
    EMISSION=c*f;
    ROUGHNESS=.58;
    SPECULAR=.31;
}
