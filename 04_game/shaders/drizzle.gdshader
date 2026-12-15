shader_type canvas_item;
render_mode unshaded;

uniform sampler2D scene:hint_screen_texture,repeat_disable,filter_linear_mipmap;
uniform float dose=1.;
float seed(vec2 p) {
    vec3 a=fract(vec3(p.xyx)*vec3(.1131,.1043,.0998));
    a+=dot(a,a.yzx+16.37);
    return fract((a.x+a.y)*a.z);
}
float curtain(vec2 u,float span,float s,float power,float width){
    vec2 p=vec2(u.x+u.y*.197,u.y-TIME*s)*vec2(span,span*.13);
    vec2 id=floor(p);
    vec2 f=fract(p);
    float a=seed(id);
    float wind=sin(TIME*.44+u.y*3.)*.014;
    float x=abs(f.x-.079-a*.802+wind);
    float l=fract(a*513.1);
    return smoothstep(.65,.95,fract(a*28.7))*(1.-smoothstep(.0,width,x))*(1.-smoothstep(.0,.11+l*.28,abs(f.y-.52)))*power;
}
void fragment(){
    vec2 uv=SCREEN_UV;
    vec2 res=1./SCREEN_PIXEL_SIZE;
    vec2 p=uv*res/res.y;
    float y=uv.y;
    float edge=clamp(length((uv-.5)*vec2(1.15,1.)),.0,1.);
    float flare=(1.-smoothstep(.03,.46,abs(y-.504)));
    vec3 raw=textureLod(scene,uv,0.).rgb;
    vec3 air=textureLod(scene,uv,2.75).rgb;
    vec3 color=mix(raw,air,.041+.167*(1.-smoothstep(.16,.65,y))+.056*edge);
    vec3 cold=vec3(.044,.064,.082);
    float luma=dot(color,vec3(.255,.668,.077));
    color=mix(vec3(luma),color,.78);
    color=color*vec3(.90,.99,1.022);
    color+=smoothstep(.39,.92,air)*vec3(.37,.25,.138);
    color+=flare*cold*.54;
    color*=1.02-.71*edge*edge;
    float drops=curtain(p,62.,.78,.063,.06)+curtain(p+vec2(3.,0.),119.,1.39,.046,.11)+curtain(p,36.,1.7,.11,.046);
    color+=vec3(.77,.868,.93)*drops;
    color+=(seed(floor(uv*res)+floor(TIME*19.))-.5)*.021;
    COLOR=vec4(mix(raw,color,dose),1.);
}
