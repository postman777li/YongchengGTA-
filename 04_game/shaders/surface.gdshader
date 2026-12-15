shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
#include "res://shaders/shared.gdshaderinc"
#include "res://shaders/bounce.gdshaderinc"

uniform float downpour=0.;
uniform vec4 hero_pool=vec4(50000.,50000.,.0,1.);
uniform sampler2D street:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D aged:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D street_normal:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D paver:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D walk:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D stone:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D paver_normal:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D lawn:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D soil:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D cement:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D slate:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D tile:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D brick:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D concrete:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D wood:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D grass_n:hint_normal,filter_linear_mipmap,repeat_enable;
void fragment(){
    int ix=int(code.x+.5);
    vec3 color=linear_color(tint.rgb);
    float rough=.87;
    float spec=.21;
    vec2 nn=vec2(0.);
    float dist=length(wp-CAMERA_POSITION_WORLD);
    if(ix==0){
        float patches=noise2(wp.xz*.17);
        float long_wear=noise2(wp.xz*.048+4.);
        vec3 base=texture(street,UV).rgb;
        vec3 age=texture(aged,UV*.73).rgb;
        color*=mix(base*1.269,age*.837,smoothstep(.21,.88,patches)*.77)*(.815+.18*long_wear);
        float sc=noise2(wp.xz*.028+27.);
        color*=1.-.115*smoothstep(.39,.41,sc);
        nn=(texture(street_normal,UV).xy-.5)*.40;
        rough=.82+patches*.09;
    } else if(ix==1){
        vec3 a=texture(paver,UV).rgb;
        vec3 s=texture(stone,UV*1.21).rgb;
        float ramp=noise2(wp.xz*.24);
        color*=.63*mix(.46+gray(a)*2.04,clamp(.57+gray(s)*15.,.48,1.6),.43)*(.93+.16*ramp);
        nn=(texture(paver_normal,UV).xy-.5)*.65;
        rough=.76;
    } else if(ix==2){
        float grey=gray(texture(walk,UV*1.35).rgb);
        color*=.66*clamp(.29+3.28*grey,.28,1.42);
        color*=.91+.17*noise2(wp.xz*.4);
        rough=.86;
    } else if(ix==3){
        float n=noise2(wp.xz*.085);
        vec3 grass=texture(lawn,UV).rgb;
        vec3 bare=texture(soil,UV*.74).rgb;
        float value=clamp(.25+4.32*gray(grass),.18,1.6);
        color*=.64*value*mix(vec3(.84,.91,.86),vec3(1.07,.98,.90),n);
        color=mix(color,bare*.93,.37*smoothstep(.54,.91,n));
        color*=.78+.29*noise2(wp.xz*.029);
        nn=(texture(grass_n,UV).xy-.5)*.84;
        if(code.y>1.5){
            vec2 parcel=mat2(vec2(.989,-.152),vec2(.152,.989))*wp.xz;
            vec2 s=parcel*vec2(.047,.079);
            float w=rand2(floor(s));
            vec2 strips=fract(s);
            float edge=min(min(strips.x,1.-strips.x),min(strips.y,1.-strips.y));
            float tillage=bands(fract(parcel.x*.781)-.5,.116,clamp(fwidth(parcel.x),.04,.30));
            vec3 growing=mix(vec3(.075,.112,.028),vec3(.124,.208,.049),w);
            color=mix(color,growing*(.78+.348*n+.11*tillage),smoothstep(.05,.3,edge)*.37);
            color*=.73+.25*noise2(wp.xz*.196)+w*.10;
            if(code.y>2.5)color*=.78;
        }
        rough=.95;
    } else if(ix==4){
        vec3 a=texture(cement,UV).rgb;
        color*=.68*clamp(.29+3.4*gray(a),.26,1.16);
        color*=.89+.18*noise2(wp.xz*.082);
        if(code.y>1.5){
            vec2 street_axis=mat2(vec2(.988,-.153),vec2(.153,.988))*wp.xz;
            vec2 avg=street_axis/vec2(3.92,4.53);
            vec2 tiles=abs(fract(avg)-.5);
            float line=max(tiles.x,tiles.y);
            float fac=smoothstep(.49,.499,line)*(1.-smoothstep(18.,56.,dist));
            color*=.78+.09*rand2(floor(avg))+.17*noise2(wp.xz*.218);
            color*=1.-.265*fac;
        }
    } else if(ix==5){
        if(code.y>1.5){
            float rib=(.5+.5*cos(UV.x*6.283185*16.))*(1.-smoothstep(36.,119.,dist));
            color*=(.86+rib*.135)*(.91+noise2(wp.xz*.25)*.17);
            rough=.56;
            spec=.34;
        }else{
            float g=code.y>.5?gray(texture(tile,UV).rgb):gray(texture(slate,UV).rgb);
            color*=clamp(.258+3.179*g,.22,1.284);
            color*=.86+.21*noise2(wp.xz*.305);
        }
    } else if(ix==6){
        vec3 a=texture(concrete,UV*vec2(.38,.52)).rgb;
        color*=clamp(.42+2.27*gray(a),.35,1.5);
    } else if(ix==7){
        color*=clamp(.43+3.5*gray(texture(soil,UV).rgb),.25,1.44);
    } else if(ix==8){
        color*=clamp(.38+4.05*gray(texture(wood,UV).rgb),.35,1.52);
    } else if(ix==9){
        float grit=gray(texture(aged,wp.xz*.77).rgb);
        color*=clamp(.41+4.5*grit,.29,1.);
        rough=.73;
        spec=.35;
    } else if(ix==10){
        color*=texture(aged,UV).rgb;
    } else if(ix==11){
        color*=clamp(.22+7.*gray(texture(brick,UV).rgb),.26,1.46);
    }
    if(wn.y>.55){
        vec3 n=normalize(wn+vec3(nn.x,0.,-nn.y)*(1.-smoothstep(12.,69.,dist)));
        NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
    }
    vec3 field=ambient_at(wp);
    float far_dist=cascade_fade(dist);
    float occ=occluded(field,wp.y,far_dist);
    float ground=1.-smoothstep(.49,4.6,wp.y);
    color*=1.-.557*occ;
    color*=1.-ground*field.g*.416;
    float nocturne=smoothstep(.17,.94,dusk);
    float pooled=field.b*nocturne*ground;
    float pavement=ix==0||ix==9?1.:.82;
    vec3 reflected=mix(vec3(.469,.237,.096),vec3(.822,.468,.196),smoothstep(10.,47.,dist));
    EMISSION=pooled*reflected*(.076+.59*color)*pavement;
    if(downpour>.01 && wn.y>.62 && (ix==0 || ix==1 || ix==2 || ix==6 || ix==9 || ix==10)){
        vec3 view=normalize(CAMERA_POSITION_WORLD-wp);
        vec2 p=wp.xz;
        float ripple=noise2(p*vec2(5.,39.)+TIME*.61);
        float spread=noise2(p*.818)*.39+noise2(p*vec2(3.1,1.4))*.42+ripple*.09;
        float pool=smoothstep(.32,.64,spread)*downpour;
        float wet=downpour*(.57+.43*pool);
        float fr=pow(1.-abs(dot(wn,view)),2.);
        spec=mix(spec,.81,wet);
        rough=mix(rough,.127+.115*ripple,wet);
        color*=1.-wet*.595;
        vec3 n1=normalize(wn+vec3(nn.x*.28,.0,nn.y*.28)+vec3(ripple-.48,.0,spread-.4)*.052);
        NORMAL=normalize((VIEW_MATRIX*vec4(n1,0.)).xyz);
        vec3 blur=sky_glass(n1,view,.79);
        EMISSION+=blur*fr*(.19+.71*pool);
        vec2 delta=p-hero_pool.xy;
        if(dot(delta,delta)<120.) {
            vec2 axis=hero_pool.zw;
            vec2 lf=vec2(dot(delta,axis),dot(delta,vec2(axis.y,-axis.x)));
            float streak=exp(-pow(abs(abs(lf.y)-.63),2.)*8.)*(.42+.58*ripple);
            float head=streak*exp(-abs(lf.x-3.38)*.53)*smoothstep(2.36,2.7,lf.x);
            float tail=streak*exp(-abs(lf.x+2.82)*1.02)*smoothstep(2.34,2.71,-lf.x);
            EMISSION+=head*vec3(.42,.52,.59)+tail*vec3(.59,.041,.019);
            float shadow=(1.-smoothstep(.68,1.12,abs(lf.y)))*(1.-smoothstep(1.77,2.61,abs(lf.x)));
            color*=1.-shadow*.74;
            EMISSION*=1.-shadow*.91;
        }
    }
    ALBEDO=color;
    SPECULAR=spec;
    ROUGHNESS=rough;
}
