shader_type sky;
uniform sampler2D day:filter_linear_mipmap,repeat_enable;
uniform sampler2D dusk_tex:filter_linear_mipmap,repeat_enable;
uniform float blend=0.;
uniform float heading=.0;
uniform float exposure_day=.88;
uniform float exposure_night=.117;
uniform vec3 sun=vec3(.42,.76,.51);
void sky(){
    vec3 d=EYEDIR;
    float az=atan(d.x,d.z)*.159154943+.5+heading;
    float polar=acos(clamp(d.y,-1.,1.))*.318309886;
    vec3 noon=textureLod(day,vec2(fract(az-.01029),polar+.056*sin(6.283185*polar)),0.).rgb;
    vec3 evening=textureLod(dusk_tex,vec2(fract(az+.28229),polar-.011),0.).rgb;
    vec3 a=min(noon,vec3(3.3))*vec3(.86,.97,1.13)*exposure_day;
    float cosine=clamp(dot(d,sun),0.,1.);
    float west=pow(cosine,6.);
    float line=1.-smoothstep(.0,.29,abs(d.y-.037));
    vec3 warm=mix(vec3(.56,.74,1.24),vec3(1.59,.955,.78),line*(.245+.75*west));
    vec3 b=min(evening,vec3(8.))*warm*exposure_night;
    b+=vec3(.17,.054,.013)*line*west;
    vec3 c=mix(a,b,blend);
    vec3 lower=mix(vec3(.41,.556,.702),mix(vec3(.122,.168,.244),vec3(.384,.190,.118),west),blend);
    c=mix(lower,c,smoothstep(-.017,.135,d.y));
    c=mix(c,mix(vec3(.14,.164,.137),vec3(.026,.036,.063),blend),smoothstep(.02,.34,-d.y));
    float lobe=pow(cosine,254.)*.15+pow(cosine,4710.)*.796+smoothstep(.999947,.999980,cosine)*5.6;
    c+=mix(vec3(1.,.88,.67),vec3(.975,.29,.073),blend)*lobe*mix(1.,.51,blend);
    COLOR=c;
}
