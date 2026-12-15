shader_type canvas_item;
render_mode unshaded;
uniform vec2 design=vec2(1600.,900.);
uniform vec2 hub=vec2(150.,735.);
uniform float radius=0.;
uniform float left_edge=415.;
void fragment(){
    vec2 p=SCREEN_UV*design;
    if(radius>.0){
        float r=distance(p,hub);
        if(r>radius+.36)discard;
        COLOR.a*=1.-smoothstep(radius-.7,radius+.36,r);
    }else if(p.x<left_edge){
        discard;
    }
}
