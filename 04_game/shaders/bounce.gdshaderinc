// 2 m/cell. Geometry and visible lamps only, no basemap imagery.
// R stores a half-metre directional occluder, G contact, B lamp pools.
uniform sampler2D city:filter_linear,repeat_disable;
uniform float caster_limit=142.;
vec3 ambient_at(vec3 p){
    vec2 q=(p.xz+vec2(6144.,5632.))/vec2(14336.,10240.);
    return textureLod(city,q,0.).rgb;
}
float cascade_fade(float meters){
    return smoothstep(.74*caster_limit,1.185*caster_limit,meters);
}
float occluded(vec3 lightfield, float y, float t){
    float obstacle=lightfield.x*127.5;
    return (1.-smoothstep(.0,.61,dusk))*t*smoothstep(y+1.87,y+5.04,obstacle);
}
