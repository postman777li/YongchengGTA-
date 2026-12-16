shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
#include "res://shaders/shared.gdshaderinc"
#include "res://shaders/bounce.gdshaderinc"

uniform float downpour=0.;
uniform float street_mix=0.;
uniform float puddle_y=.037;
uniform sampler2D street_image:source_color,filter_linear,repeat_disable;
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
uniform sampler2D aged_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D aged_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D street_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D stone_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D stone_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D walk_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D walk_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D paver_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D cement_normal:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D cement_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D wood_normal:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D tile_normal:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D slate_normal:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D concrete_normal:hint_normal,filter_linear_mipmap,repeat_enable;
void fragment(){
    int ix=int(code.x+.5);
    vec3 color=linear_color(tint.rgb);
    float rough=.87;
    float spec=.21;
    vec2 nn=vec2(0.);
    float dist=length(wp-CAMERA_POSITION_WORLD);
    float road_grain=.0;
    float track_damp=.0;
    if(ix==0 || ix==9 || ix==12){
        // All paint layers inherit the mineral and repair pattern at the same
        // world point, regardless of which street / paint batch owns them.
        vec2 p=wp.xz;
        vec2 uv0=p*.3812;
        vec2 uv1=mat2(vec2(.783,-.622),vec2(.622,.783))*p*.317;
        float broad=noise2(p*.059+8.);
        float coarse=noise2(p*.213+.17*broad);
        float near0=1.-smoothstep(18.,85.,dist);
        float patches=clamp(.43*broad+.67*coarse-.06,.0,1.);
        vec3 a=texture(street,uv0).rgb;
        vec3 b=texture(aged,uv1).rgb;
        float ra=texture(street_rough,uv0).r;
        float rb=texture(aged_rough,uv1).r;
        vec2 fine=texture(street_normal,uv0).rg-.5;
        vec2 normal_age=texture(aged_normal,uv1).rg-.5;
        float vary=smoothstep(.172,.776,patches);
        vec3 asphalt=mix(a*1.21,b*vec3(.719,.736,.765),.89*vary)*(.83+.281*broad);
        float grit=gray(texture(aged,uv0*2.148).rgb);
        float haze=.84+.26*noise2(p*.57)+.099*coarse;
        float pebbles=clamp(.648+3.58*grit,.476,1.51);
        asphalt*=mix(1.,pebbles,near0*.39)*haze;
        // Small, irregular resurfacing rectangles with a darker perimeter.
        vec2 town=mat2(vec2(.988,-.154),vec2(.154,.988))*p;
        vec2 cells=town/vec2(5.45,9.63);
        float cell=rand2(floor(cells));
        vec2 patch=abs(fract(cells)-.5);
        float join=max(patch.x*.87,patch.y*1.315)+.024*grit+.009*coarse;
        float band=1.-smoothstep(.277-.02*clamp(dist*.08,.0,1.),.281,join);
        float seam=(1.-smoothstep(.003,.009+clamp(fwidth(join),.0,.1),abs(join-.282)));
        asphalt*=1.-step(.903,cell)*(.149*band+.24*seam);
        nn=(fine*1.64+mat2(vec2(.783,.622),vec2(-.622,.783))*normal_age*.935);
        rough=clamp(mix(ra,rb,vary)+.054-.074*broad,.452,.937);
        spec=.351;
        road_grain=grit;
        if(ix==9){
            float damage=noise2(p*2.14)+.284*coarse;
            float loss=clamp((rb-.596)*.91+(.128-grit)*2.2+.135*near0,.08,.73);
            float chips=smoothstep(.528,.719,damage)*smoothstep(.23,.37,loss)*near0;
            float crack=1.-smoothstep(.048,.085,gray(b));
            float fragments=smoothstep(.044,.094,grit)*.47+.51;
            float paint=clamp((.904-.267*loss-.158*damage-.449*chips-.415*crack)*fragments,.036,.916);
            paint*=1.-.51*near0*(1.-smoothstep(.0,.012,min(UV.x,abs(dFdx(UV.x))+min(.5,UV.x))));
            color=mix(asphalt,color*vec3(.88,.876,.854)*(.83+.166*pebbles),paint);
            nn*=.795;
            rough=mix(rough,.592+.17*rb,paint);
            spec=.341;
        }else if(ix==12){
            // Lane-local distances from the centre of the actual carriageway.
            float half_width=code.y;
            float len=UV.y;
            float lateral=abs(UV.x);
            float lanes=max(1.,round(half_width/3.58));
            float centre=abs(fract((lateral+.026*coarse)/half_width*lanes)-.5)*half_width/lanes;
            float strip=exp(-pow(abs(centre-.757)*3.77,2.));
            float dust=1.-smoothstep(.041,.793,half_width-lateral);
            float trough=strip*(.45+.55*coarse);
            asphalt*=1.-.144*trough-.085*dust;
            asphalt=mix(asphalt,vec3(.21,.177,.139)*(.45+.81*grit),dust*(.134+.35*coarse));
            rough-=.093*trough;
            track_damp=trough*.112+dust*.21;
            color=asphalt;
        }else color=asphalt;
    } else if(ix==1){
        vec3 a=texture(paver,UV).rgb;
        vec3 s=texture(stone,UV*1.21).rgb;
        float ramp=noise2(wp.xz*.24);
        float course=gray(texture(stone,UV*1.21).rgb);
        color*=.615*mix(.317+gray(a)*2.43,clamp(.39+course*22.,.32,1.53),.48)*(.79+.29*ramp);
        color*=mix(vec3(.89,.925,.98),vec3(1.025,.981,.893),noise2(wp.xz*.088));
        vec2 p=mat2(vec2(.988,-.154),vec2(.154,.988))*wp.xz;
        vec2 tile_id=p*vec2(1.187,1.96);
        vec2 pad=abs(fract(tile_id)-.5);
        float grout=smoothstep(.484,.499,max(pad.x,pad.y));
        color*=.928+.134*rand2(floor(tile_id))-.164*grout*(1.-smoothstep(5.,22.,dist));
        nn=(texture(paver_normal,UV).xy-.5)*1.23+(texture(stone_normal,UV*1.21).rg-.5)*.891;
        rough=.392+texture(paver_rough,UV).r*.373+texture(stone_rough,UV*1.21).r*.128;
        spec=.32;
    } else if(ix==2){
        float grey=gray(texture(walk,UV*1.35).rgb);
        color*=.689*clamp(.18+3.92*grey,.171,1.347);
        color*=.91+.17*noise2(wp.xz*.4);
        nn=(texture(walk_normal,UV*1.35).rg-.5)*1.46;
        rough=.19+.64*texture(walk_rough,UV*1.35).r;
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
        nn=(texture(cement_normal,UV).rg-.5)*1.47;
        rough=.21+texture(cement_rough,UV).r*.68;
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
            nn=((code.y>.5?texture(tile_normal,UV).rg:texture(slate_normal,UV).rg)-.5)*.92;
            color*=clamp(.258+3.179*g,.22,1.284);
            color*=.86+.21*noise2(wp.xz*.305);
        }
    } else if(ix==6){
        vec3 a=texture(concrete,UV*vec2(.38,.52)).rgb;
        color*=clamp(.42+2.27*gray(a),.35,1.5);
        nn=(texture(concrete_normal,UV*vec2(.38,.52)).rg-.5)*1.21;
    } else if(ix==7){
        color*=clamp(.43+3.5*gray(texture(soil,UV).rgb),.25,1.44);
    } else if(ix==8){
        color*=clamp(.38+4.05*gray(texture(wood,UV).rgb),.35,1.52);
        nn=(texture(wood_normal,UV).rg-.5)*1.57;
    } else if(ix==10){
        color*=texture(aged,UV).rgb;
    } else if(ix==11){
        color*=clamp(.22+7.*gray(texture(brick,UV).rgb),.26,1.46);
    } else if(ix==15){
        vec2 tileUV=mat2(vec2(.988,-.154),vec2(.154,.988))*wp.xz;
        vec2 boxes=tileUV*vec2(.987,1.768);
        vec2 id=floor(boxes);
        vec2 q=abs(fract(boxes)-.5);
        float edge=max(q.x,q.y);
        float distAA=clamp(fwidth(edge),.002,.10);
        float joint=smoothstep(.496-distAA,.5,edge)*(1.-smoothstep(.013,.058,distAA));
        float stain=noise2(tileUV*.83)*.125+noise2(tileUV*4.3)*.054;
        float texture0=gray(texture(stone,UV).rgb);
        float salt=rand2(id)*.154;
        color*=clamp(.15+texture0*6.53+salt+stain,.256,1.529)*(.83-.47*joint);
        nn=(texture(stone_normal,UV).rg-.5)*.812;
        nn+=.105*joint*sign(fract(boxes)-.5);
        rough=.19+.62*texture(stone_rough,UV).r;
        spec=.417;
    } else if(ix==13){
        float edge_coord=code.y>.5?UV.x:UV.y;
        float along=fract(edge_coord*.972);
        float grout=1.-smoothstep(.002,.006+min(fwidth(edge_coord)*.65,.057),min(along,1.-along));
        float side0=code.y>.5?UV.y:.0;
        float g=gray(texture(cement,wp.xz*1.121+wp.y*vec2(.39,1.77)).rgb);
        float grime=noise2(wp.xz*vec2(.79,.87)+wp.y*.8);
        float joint=rand2(vec2(floor(edge_coord*.972),2.646));
        color*=.367+2.77*g+.119*joint;
        color*=.84+.246*grime;
        color*=1.-.55*grout*(1.-smoothstep(16.,59.,dist));
        if(code.y>.5)color*=1.-.44*smoothstep(.038,.158,side0);
        else color+=vec3(.037,.034,.026)*(1.-smoothstep(.0,.014,UV.x));
        rough=.74;
        nn=(texture(cement_normal,wp.xz).rg-.5)*1.51;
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
    float pavement=ix==0||ix==9||ix==12?1.:.82;
    vec3 reflected=mix(vec3(.469,.237,.096),vec3(.822,.468,.196),smoothstep(10.,47.,dist));
    EMISSION=pooled*reflected*(.076+.59*color)*pavement;
    if(downpour>.01 && wn.y>.62 && (ix==0 || ix==1 || ix==2 || ix==4 || ix==6 || ix==9 || ix==10 || ix==12 || ix==15)){
        vec3 view=normalize(CAMERA_POSITION_WORLD-wp);
        vec2 p=wp.xz;
        float ripple=noise2(p*vec2(5.,39.)+TIME*.61);
        float spread=noise2(p*.818)*.39+noise2(p*vec2(3.1,1.4))*.42+ripple*.09+track_damp+.252*(road_grain-.074);
        float pool=smoothstep(.291,.528,spread)*downpour;
        float wet=downpour*(.57+.43*pool);
        float fr=pow(1.-abs(dot(wn,view)),2.);
        spec=mix(spec,.81,wet);
        rough=mix(rough,.219+.103*ripple,wet);
        rough=mix(rough,.065+.046*ripple,pool);
        color*=1.-wet*.595;
        vec2 drops=wp.xz*3.18;
        vec2 circle=fract(drops)-.5;
        float ring_time=fract(TIME*1.31+rand2(floor(drops)));
        float ring=sin(63.*(length(circle)-ring_time*.5))*(1.-smoothstep(.0,.113,abs(length(circle)-ring_time*.5)))*(1.-ring_time);
        vec2 rings=ring*circle*.214*(1.-smoothstep(3.,19.,dist));
        vec3 n1=normalize(wn+vec3(nn.x*.279+rings.x,.0,nn.y*.279+rings.y)+vec3(ripple-.48,.0,spread-.4)*.052);
        NORMAL=normalize((VIEW_MATRIX*vec4(n1,0.)).xyz);
        vec3 blur=sky_glass(n1,view,.79);
        EMISSION+=blur*fr*(.06+.164*pool);
        // Project the reflected scene onto puddles, then break up the
        // highlight with the scanned asphalt and expanding droplet normals.
        if(street_mix>.001){
            vec2 look=vec2(SCREEN_UV.x,1.-SCREEN_UV.y);
            vec2 flow=vec2(ripple-.47,noise2(p*vec2(2.3,7.1)+.17*TIME)-.52);
            vec2 warp=vec2(nn.x,nn.y)*vec2(.046,.133)+flow*vec2(.006,.023)+rings*vec2(.27,.45);
            warp*=1.-.5*pool;
            vec2 at=look+warp;
            float blur0=.003+.011*(1.-pool)+.017*abs(nn.y);
            vec2 offset=vec2(.0004,blur0);
            vec3 image=texture(street_image,at).rgb*.46;
            image+=.27*(texture(street_image,at+offset).rgb+texture(street_image,at-offset).rgb);
            float edge=smoothstep(.0,.13,min(look.y,1.-look.y));
            edge*=1.-smoothstep(.27,.89,abs(wp.y-puddle_y));
            float amount=street_mix*edge*wet*(.153+.755*fr)*(.366+.506*pool);
            if(ix==15 || ix==4)amount*=.649;
            color*=1.-.61*amount;
            EMISSION+=image*amount*(.879+1.225*nocturne)*(.826+.243*ripple);
            spec*=1.-.46*amount;
        }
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
