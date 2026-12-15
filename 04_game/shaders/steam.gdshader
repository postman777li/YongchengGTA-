shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,shadows_disabled;
instance uniform float amount=1.;
instance uniform float delay=0.;
uniform float dusk=0.;
float random(vec2 c){
    vec3 h=fract(c.xyx*vec3(.103,.113,.092));
    h+=dot(h,h.zyx+37.313);
    return fract((h.x+h.z)*h.y);
}
float mist(vec2 p){
    vec2 cell=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(random(cell),random(cell+vec2(1.,0.)),f.x),mix(random(cell+vec2(0.,1.)),random(cell+1.),f.x),f.y);
}
void vertex(){
    vec3 up=vec3(0.,1.,0.);
    vec3 dir=normalize(CAMERA_POSITION_WORLD-MODEL_MATRIX[3].xyz);
    vec3 lateral=normalize(cross(up,dir));
    MODELVIEW_MATRIX=VIEW_MATRIX*mat4(vec4(lateral,0.),vec4(up,0.),vec4(cross(lateral,up),0.),MODEL_MATRIX[3]);
    VERTEX*=amount;
}
void fragment(){
    float t=TIME*.43+delay;
    vec2 p=vec2(UV.x-.5,1.-UV.y);
    p.x+=p.y*(sin(t*3.+p.y*4.8)*.092+.052);
    vec2 q=p*vec2(5.3,2.8)-vec2(.0,t*2.61);
    float curl=mist(q*.85+t*.17)+.28*mist(q*3.06);
    float cloud=mist(q+vec2(curl,.132*t))*.74+mist(q*2.43+curl)*.29;
    float edge=1.-smoothstep(.0,.145+.35*p.y,abs(p.x+.108*(curl-.5)));
    float opacity=(1.-smoothstep(.06,.96,p.y))*smoothstep(.0,.054,p.y);
    ALBEDO=mix(vec3(.83,.85,.94),vec3(.78,.549,.339),dusk);
    ALPHA=opacity*edge*smoothstep(.23,.69,cloud)*.51;
}
