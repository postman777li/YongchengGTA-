shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
uniform float dusk=0.;
uniform float downpour=0.;
uniform sampler2D leaf_tex:source_color,filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D stock:source_color,filter_linear_mipmap_anisotropic,repeat_disable;
varying vec4 tint;
varying vec3 wp;
varying flat float branch;
varying float air;
varying float shade;
void vertex(){
    wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    branch=UV2.x;
    vec2 base=MODEL_MATRIX[3].xz;
    float distance0=distance(MAIN_CAM_INV_VIEW_MATRIX[3].xyz,MODEL_MATRIX[3].xyz);
    float end=1.-fract(UV.y*3.);
    float h=clamp((VERTEX.y-.41)*.112,0.,1.);
    float t=TIME*(1.+downpour*.63);
    float phase=dot(base,vec2(.613,.274));
    float flutter=sin(t*3.42+wp.x*1.81+wp.y*1.88+wp.z*.957);
    float gust=sin(t*1.31+phase)+.42*sin(t*1.87+phase*1.14);
    float drag=(end*.024*flutter*(branch>4.5?.77:1.)+.081*gust*h*h)*(1.+.85*downpour);
    if(branch>3.5 && branch<4.5){
        // Additional interior sprays close the crown after the near detail
        // cell leaves the screen. Distant trees remain open to the sky.
        float f=smoothstep(73.,247.,distance0);
        VERTEX.xz*=f;
        VERTEX.y=mix(5.72,VERTEX.y,f);
    } else if(branch>2.5 && branch<3.5 && distance0>114.){
        VERTEX*=0.;
    }
    vec3 offset=vec3(drag,flutter*end*h*.009,drag*.43+.018*gust*h);
    VERTEX+=inverse(mat3(MODEL_MATRIX))*offset;
    air=distance0;
    tint=COLOR;
    if(INSTANCE_CUSTOM.a>.001){tint.rgb*=mix(vec3(1.),INSTANCE_CUSTOM.rgb,.57);}
    shade=clamp(.79+.27*h+.018*flutter,.64,1.14);
}
void fragment(){
    vec4 leaf;
    if(branch<1.5){
        leaf=texture(leaf_tex,UV);
    } else {
        leaf=texture(stock,UV);
    }
    float coverage=leaf.a;
    float limit=mix(.46,.295,smoothstep(29.,157.,air));
    if(branch<.5)coverage=1.;
    ALPHA=coverage;
    ALPHA_SCISSOR_THRESHOLD=limit;
    vec3 raw=leaf.rgb;
    float brightness=dot(raw,vec3(.26,.65,.09));
    vec3 scan=mix(vec3(brightness),raw,branch>4.5?.88:.87);
    vec3 c=pow(tint.rgb,vec3(2.11))*(branch<1.5?mix(leaf.rgb,vec3(.74,.8,.68),.25):scan);
    float light=.082*sin(2.3*wp.x+2.71*wp.y+.71*wp.z)+.068*cos(.67*wp.x+1.46*wp.y+2.67*wp.z);
    vec3 up=(VIEW_MATRIX*vec4(.0,1.,.0,0.)).xyz;
    vec3 n=NORMAL;
    if(!FRONT_FACING)n=-n;
    // Leaf cards face several directions but the normals of the cluster
    // mostly follow the outer crown and the sky hemisphere.
    NORMAL=normalize(n*.654+up*.814);
    c*=vec3(.97,.985,.82)*(.912+light)*shade;
    if(branch>3.5&&branch<4.5)c*=.76;
    ALBEDO=c*(1.-.217*downpour);
    ROUGHNESS=.88-.31*downpour;
    BACKLIGHT=c*vec3(.58,.55,.382);
    EMISSION=c*(.049-.035*dusk);
}