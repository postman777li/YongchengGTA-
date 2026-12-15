// Ground and skyline share the same aerial perspective. Buildings approach
// the colour of the ground immediately beneath them well before the far clip.
vec3 distant_plain(vec3 pos, vec3 eye, float dusk0){
    vec2 v=pos.xz-eye.xz;
    float m=length(v);
    vec2 ray=v/max(m,.01);
    vec2 dir=vec2(-.919,.394);
    float west=pow(max(.0,dot(dir,ray)),6.);
    vec3 horizon=mix(vec3(.389,.524,.651),mix(vec3(.096,.128,.196),vec3(.289,.157,.101),west),dusk0);
    vec3 ground=mix(vec3(.161,.217,.261),vec3(.053,.073,.119),dusk0);
    float ramp=smoothstep(1240.,5510.,m);
    return mix(ground,horizon,ramp);
}

