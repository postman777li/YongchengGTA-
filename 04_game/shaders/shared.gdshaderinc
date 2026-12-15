uniform float dusk : hint_range(0.0,1.0) = 0.0;
varying vec3 wp;
varying vec3 wn;
varying vec4 tint;
varying flat vec2 code;

float rand2(vec2 p){
    vec3 a=fract(p.xyx*vec3(.1031,.1030,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float noise2(vec2 p){
    vec2 i=floor(p);
    vec2 f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(rand2(i),rand2(i+vec2(1.,0.)),f.x),mix(rand2(i+vec2(0.,1.)),rand2(i+1.),f.x),f.y);
}
vec3 linear_color(vec3 col){
    return pow(max(col*.947867+.052133,vec3(0.)),vec3(2.35));
}
float gray(vec3 c){return dot(c,vec3(.26,.62,.12));}
float bands(float d,float half_width,float aa){
    return 1.-smoothstep(half_width-aa,half_width+aa,abs(d));
}
float panel_mask(vec2 df,vec2 extent,vec2 aa){
    vec2 a=1.-smoothstep(extent-aa,extent+aa,abs(df));
    return a.x*a.y;
}
vec3 sky_glass(vec3 n,vec3 dir,float wet){
    vec3 ref=reflect(-dir,n);
    float fr=clamp(1.-abs(dot(n,dir)),0.,1.);
    float cloud=noise2(ref.xz*6.+ref.y*3.);
    vec3 low=mix(vec3(.105,.155,.186),vec3(.028,.050,.093),dusk);
    vec3 high=mix(vec3(.23,.365,.51),vec3(.063,.111,.22),dusk);
    vec3 c=mix(low,high,smoothstep(-.42,.55,ref.y));
    c*=mix(.36,.84+.35*cloud,smoothstep(-.13,.09,ref.y+.11*cloud));
    return c*wet*(.44+.82*fr*fr);
}
void vertex(){
#ifdef SPRAY_ANIM
    // Time of flight varies by nozzle height. The same offset is applied
    // to every vertex in one drop, preserving its shape along the arc.
    if(abs(UV2.x-22.)<.1){
        float tag=UV2.y;
        float local_t=TIME+fract(dot(MODEL_MATRIX[3].xz,vec2(.18635,.12365)))*3.5;
        if(tag>=10.){
            float k=floor(tag-10.);
            float phase0=fract(tag);
            float h=(k<.5)?.851:((k<1.5)?1.366:((k<2.5)?1.925:2.699));
            float p=fract(local_t*inversesqrt(8.*h/9.81)+phase0);
            float a=TAU*phase0*29.7+k;
            VERTEX.xz+=vec2(cos(a),sin(a))*.61*(p-phase0);
            VERTEX.y+=4.*h*(p*(1.-p)-phase0*(1.-phase0));
            VERTEX.x+=.041*p*sin(3.88*local_t+a);
        } else if(tag>5.){
            VERTEX.y+=.022*sin(local_t*13.1+tag*TAU*3.);
        } else {
            float h=VERTEX.y-.209;
            VERTEX.xz+=vec2(.0082*sin(h*6.99-9.6*local_t),.0088*sin(h*10.2-8.3*local_t))*h;
            VERTEX.y+=.023*h*sin(4.51*local_t+h*3.);
        }
    }
#endif
    wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
    code=UV2;
    tint=COLOR;
    if (INSTANCE_CUSTOM.a>.001 && (abs(INSTANCE_CUSTOM.a-.42)>.005 || abs(code.x-12.)<.1)){tint.rgb*=INSTANCE_CUSTOM.rgb;}
}
