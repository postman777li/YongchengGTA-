shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
uniform float dusk=0.;
uniform sampler2D leaf_tex:source_color,filter_linear_mipmap_anisotropic,repeat_disable;
varying vec4 tint;
varying vec3 wp;
varying flat float branch;
void vertex(){
    wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    if(UV2.x<.5){
        // This solid core is only needed past the leaf-card detail range.
        // Measure from the main camera even in the sun's depth pass.
        float r = distance(MAIN_CAM_INV_VIEW_MATRIX[3].xyz,MODEL_MATRIX[3].xyz);
        float blend = smoothstep(48.,183.,r);
        VERTEX.xz *= blend*(.84+.44*smoothstep(155.,476.,r));
        VERTEX.y = mix(5.7,VERTEX.y,blend);
        wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    }
    float top=clamp(VERTEX.y*.13,0.,1.);
    VERTEX.x+=sin(TIME*1.12+wp.z*.53+wp.x*.17)*top*.061;
    VERTEX.z+=cos(TIME*.8+wp.x*.52+wp.z*.28)*top*.046;
    branch=UV2.x;
    tint=COLOR;
    if(INSTANCE_CUSTOM.a>.001){tint.rgb*=INSTANCE_CUSTOM.rgb;}
}
void fragment(){
    vec4 leaf=texture(leaf_tex,UV);
    if(branch>.5){
        ALPHA=leaf.a;
        ALPHA_SCISSOR_THRESHOLD= .457;
    }else{
        ALPHA=1.;
        ALPHA_SCISSOR_THRESHOLD= .457;
    }
    vec3 base=pow(tint.rgb,vec3(2.06))*(branch>.5?mix(leaf.rgb,vec3(.74,.80,.68),.25):vec3(1.));
    // Slight variation within the crown. At a distance the clumps share the
    // broad value of the skeleton, so passing the last detail tile is gentle.
    float canopy=.081*sin(2.3*wp.x+2.71*wp.y+.71*wp.z)+.065*cos(.67*wp.x+1.46*wp.y+2.67*wp.z);
    base *= (.965+canopy);
    if(!FRONT_FACING){NORMAL=-NORMAL;}
    NORMAL=normalize(NORMAL+(VIEW_MATRIX*vec4(0.,1.18,0.,0.)).xyz);
    ALBEDO=base*.91;
    EMISSION=base*mix(.105,.024,dusk);
    ROUGHNESS=.94;
    BACKLIGHT=base*.43;
}
