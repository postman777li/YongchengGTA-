shader_type spatial;
render_mode unshaded,cull_disabled;
#include "res://shaders/shared.gdshaderinc"
uniform sampler2D reflection_tex:hint_screen_texture,filter_linear_mipmap,repeat_disable;
uniform sampler2D mirror_tex:source_color,filter_linear,repeat_disable;
uniform float planar=0.;
uniform vec4 swimmer=vec4(0.);
uniform vec2 stroke=vec2(1.,0.);
void fragment(){
    float t=TIME*.53;
    vec3 dir=normalize(CAMERA_POSITION_WORLD-wp);
    vec2 p=(wp.xz-vec2(3600.,1600.))*vec2(1.17,3.27);
    float a=noise2(p+vec2(1.3,t));
    float b=noise2(p*1.84+vec2(t*1.5,-t));
    float c=noise2(p*3.4+vec2(t*.68,a+t*.33));
    float far_factor=1.-.66*smoothstep(26.,156.,length(CAMERA_POSITION_WORLD-wp));
    float fine=noise2(p*vec2(4.15,4.85)-vec2(t*1.24,2.61*t));
    vec2 ripple=(vec2(a+b+.32*fine,c+a+.32*fine)-1.16)*far_factor;
    float foam=0.;
    vec2 dist=wp.xz-swimmer.xy;
    if(swimmer.z>.035 && dot(dist,dist)<40.){
        float travel=clamp(swimmer.w*.63,0.,1.);
        float behind=-dot(dist,stroke);
        vec2 cross_dir=vec2(-stroke.y,stroke.x);
        float across=dot(dist,cross_dir);
        float radius=length(dist+stroke*.03);
        float wave=radius*15.-TIME*4.+noise2(wp.xz*1.86+TIME*.45)*1.65;
        float wake=sin(wave)*swimmer.z*(1.-smoothstep(.11,2.8,radius));
        vec2 trail=vec2(across,max(0.,behind)*.33);
        float spray=1.-smoothstep(.11,.52,abs(abs(across)-max(0.,behind)*.35-.11));
        spray*=smoothstep(-.16,.63,behind)*(1.-smoothstep(1.01,4.76,behind));
        spray*=swimmer.z*travel;
        ripple+=normalize(dist+vec2(.001))*(wake*.79+spray*sin(length(trail)*23.-TIME*6.)*.845);
        foam=(smoothstep(.21,.92,wake)*.095+spray*.28)*smoothstep(.22,.69,a*.59+c*.57);
    }
    bool is_pool=abs(code.x-2.)<.1;
    float pool_light=.0;
    if(is_pool){
        vec2 delta=wp.xz-vec2(4054.65,.0);
        float along=dot(delta,vec2(-.15673186,.98764119));
        float across=dot(delta,vec2(.98764119,.15673186));
        vec2 span=along<85.?vec2(65.2,29./7.):vec2(106.1,31.6/7.);
        vec2 jet=vec2(across,mod(along-span.x+span.y*.5,span.y)-span.y*.5);
        float radius=length(jet);
        float surge=sin(radius*22.-TIME*9.+c*.89)*(1.-smoothstep(.04,1.67,radius));
        ripple+=normalize(jet+vec2(.0001))*surge*.748;
        foam+=smoothstep(.63,.84,a*.62+c*.61)*(1.-smoothstep(.16,1.22,radius))*.54;
        pool_light=exp(-radius*1.59)*(.65+.28*surge+.4*fine);
    }
    vec3 n=normalize(vec3(ripple.x*.127,1.,ripple.y*.121));
    float f=pow(1.-clamp(dot(n,dir),0.,1.),3.);
    vec3 sky=mix(vec3(.176,.284,.365),vec3(.033,.056,.137),dusk);
    vec3 bottom=mix(vec3(.028,.126,.115),vec3(.009,.035,.042),dusk);
    float sparkle=pow(smoothstep(.56,.95,a*b),3.);
    vec2 ruv=vec2(SCREEN_UV.x,1.-SCREEN_UV.y);
    vec2 distortion=vec2(.022,.034)*ripple;
    vec3 image=texture(mirror_tex,clamp(ruv+distortion,vec2(.003),vec2(.997))).rgb;
    vec3 reflection=mix(sky,image,planar*(is_pool?.12:.894));
    if(is_pool){
        bottom=mix(vec3(.097,.224,.236),vec3(.018,.061,.083),dusk);
        bottom+=vec3(.079,.223,.291)*pool_light*(.48+1.42*dusk);
    }
    float scatter=noise2(p*.142+vec2(t*.18,.0));
    vec3 color=mix(bottom*(.82+.26*scatter),reflection*(.76+.11*fine),f*.62+.17);
    color*=.89+.16*c+.061*fine;
    vec2 sample_uv=clamp(SCREEN_UV+vec2(ripple.x*.006,ripple.y*.004),vec2(.005),vec2(.995));
    vec3 lower=textureLod(reflection_tex,sample_uv,0.).rgb;
    vec2 beach=wp.xz-vec2(3616.703,1585.906);
    float sand=1.-smoothstep(.4,8.6,abs(dot(beach,vec2(-.220,.9755))));
    sand*=step(23.,beach.x)*step(beach.x,119.);
    float clear_view=swimmer.z*(1.-smoothstep(.39,2.02,length(dist)));
    color=mix(color,lower,.62*sand+.27*clear_view);
    vec3 sun=normalize(mix(normalize(vec3(.42,.76,.51)),normalize(vec3(-.84,.125,.36)),dusk));
    float glint=pow(max(.0,dot(sun,reflect(-dir,n))),410.);
    vec3 light_color=mix(vec3(1.,.86,.68),vec3(.76,.31,.089),dusk);
    ALBEDO=color+foam*vec3(.55,.72,.69)+light_color*(sparkle*.19+glint*1.21);
}
