shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
#define SPRAY_ANIM
#include "res://shaders/shared.gdshaderinc"
uniform sampler2D tree:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D wood:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D cloth:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D denim:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D plaster:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D brick:source_color,filter_linear_mipmap,repeat_enable;
uniform float phase=0.0;
instance uniform float brake = 0.0;
instance uniform vec4 fabric:source_color=vec4(.0);
instance uniform vec4 lacquer : source_color = vec4(1.0);
// Screen-door dissolve preserves depth for overlapping wheels, limbs and bodywork.
instance uniform float dissolve : instance_index(6) = 0.0;
void fragment(){
    if(dissolve>.00001 && fract(52.982*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715)))) < dissolve)discard;
    vec3 base=linear_color(tint.rgb);
    int kind=int(code.x+.5);
    float rough=.82;
    float metal=0.;
    float spec=.25;
    float light=0.;
    vec3 glow=vec3(0.);
    vec3 n=normalize(wn);
    vec2 u=vec2(abs(n.x)>.78 ? wp.z:wp.x,abs(n.y)>.67?wp.z:-wp.y);
    if(kind==0){
        float tex=gray(texture(plaster,u*.35).rgb);
        base*=.902+tex*.37;
    } else if(kind==1){
        rough=.29;metal=.52;spec=.58;
    } else if(kind==2){
        vec3 dir=normalize(CAMERA_POSITION_WORLD-wp);
        vec3 sky=sky_glass(n,dir,.72);
        spec=.62;rough=.16;metal=.34;
        base=mix(base,sky,.40);
        glow=sky*.46;
    } else if(kind==3){
        light=(.04+1.64*dusk*dusk)*max(code.y,.68);
        rough=.42;
    } else if(kind==4){
        light=max(.2,code.y);
    } else if(kind==5){
        float g=gray(texture(tree,vec2(u.x*.93,-wp.y*.56)).rgb);
        base*=clamp(.29+2.8*g,.17,1.72);
    } else if(kind==6){
        float slot=fract(UV.y*max(code.y,14.));
        float fade=1.-smoothstep(.1,.5,fwidth(UV.y)*max(code.y,14.));
        base*=mix(.85,.56+.44*smoothstep(.03,.46,slot),fade);
        rough=.55;
    } else if(kind==7){
        base*=.47+3.66*gray(texture(wood,u*.49).rgb);
        rough=.64;
    } else if(kind==8){
        if(code.y>.5 && fabric.a>.5)base=fabric.rgb;
        float g=code.y>.5?gray(texture(denim,UV*1.17).rgb)*6.4:gray(texture(cloth,UV*2.).rgb)*1.5;
        base*=clamp(.68+g*.5,.57,1.24);
        rough=.94;
    } else if(kind==9||kind==10||kind==11){
        float t=mod(phase+code.y*13.,26.);
        bool on=kind==9?t<10.7:(kind==10?t>=10.7&&t<13.:t>=13.);
        light=on?2.2:0.;
        base*=on?1.:.075;
    } else if(kind==12){
        base*=lacquer.rgb;
        rough=.265;spec=.59;metal=.26;
        glow=sky_glass(n,normalize(CAMERA_POSITION_WORLD-wp),.32)*.34;
    } else if(kind==13){
        base*=.45+6.8*gray(texture(brick,u*vec2(.48,.61)).rgb);
    } else if(kind==14){
        light=.14+dusk*1.18+brake*2.;
        rough=.255;
    } else if(kind==15){
        float f=sin(UV.x*3.14159)*sin(UV.y*3.14159);
        base*=.65+.35*f;
        light=dusk*.58;
    }
    if(kind==16){
        base*=lacquer.rgb;
        base*=.81+gray(texture(cloth,UV*1.42).rgb)*.44;
        rough=.88;
    }
    if(kind==17){
        vec2 wall_uv=vec2(dot(wp.xz,vec2(n.z,-n.x)),wp.y);
        vec2 layout=wall_uv*vec2(3.52,11.55);
        layout.x+=.5*mod(floor(layout.y),2.);
        vec2 edge=abs(fract(layout)-.5);
        vec2 fwidths=min(fwidth(layout),vec2(.5));
        float mortar=max(smoothstep(.47-fwidths.x,.5,edge.x),smoothstep(.424-fwidths.y,.499,edge.y));
        float random=rand2(floor(layout));
        float local_ao=.62+.27*noise2(wall_uv*1.45);
        vec3 brick_noise=texture(brick,wall_uv*.51).rgb;
        base*=local_ao*mix(vec3(.76+.47*random),vec3(1.3),mortar)*clamp(.64+gray(brick_noise)*2.5,.68,1.49);
        float damp=(1.-smoothstep(.18,2.6,wp.y))*noise2(wall_uv*.8);
        float flecks=noise2(wall_uv*vec2(21.9,13.2));
        base*=mix(vec3(1.),vec3(.547,.555,.493),damp)*(.893+flecks*.195);
        if(code.y>.7) {
            float fall=smoothstep(.0,1.,dusk);
            float wash=mix(.37,.764,smoothstep(2.,8.,wp.y));
            float direction=clamp(.74+.23*n.y+.18*noise2(wall_uv*.55),.23,1.);
            glow+=base*vec3(1.049,.578,.245)*direction*wash*fall;
        }
        // Slightly bevel the mortar without altering the silhouette or UV scale.
        vec2 border=smoothstep(vec2(.404,.379)-fwidths*.34,vec2(.482,.456),edge);
        vec2 slope=border*(1.-border)*sign(fract(layout)-.5);
        float near_wall=(1.-smoothstep(.24,.64,abs(n.y)))*(1.-smoothstep(7.,23.,length(CAMERA_POSITION_WORLD-wp)));
        vec3 n1=normalize(n+near_wall*(slope.x*vec3(n.z,.0,-n.x)+slope.y*vec3(.0,1.,.0))*.77);
        NORMAL=normalize((VIEW_MATRIX*vec4(n1,0.)).xyz);
        rough=.91;
    }
    if(kind==18){
        float local_ao=.75+.18*noise2(u*1.24)+.18*noise2(u*11.);
        base*=local_ao*(.84+gray(texture(plaster,u*1.35).rgb)*.77);
        if(code.y>.7) {
            float aprons=smoothstep(2.,8.86,wp.y);
            float softness=.54+.46*smoothstep(.0,.86,abs(n.y));
            glow+=base*vec3(1.02,.662,.424)*smoothstep(.0,1.,dusk)*mix(.157,.924,aprons)*softness;
        }
        rough=.72;
    }
    if(kind==19){
        // Frosted enamel siding, with a grout line, an edge lip and runs of dust.
        vec2 st=vec2(dot(wp.xz,vec2(n.z,-n.x)),wp.y);
        vec2 tile=st*vec2(4.49,9.86);
        vec2 d=abs(fract(tile)-.5);
        vec2 pixel=min(.47*vec2(1.),fwidth(tile));
        vec2 grt=smoothstep(vec2(.462,.435)-pixel,vec2(.496,.49),d);
        float salt=gray(texture(plaster,u*vec2(.5,.19)).rgb);
        float wear=.05*noise2(st*vec2(11.4,.62))+.16*noise2(st*.65);
        base*=mix(.81+.34*salt+wear,.59,max(grt.x,grt.y)*.85)*(.95+.085*rand2(floor(tile)));
        rough=.47+.22*salt;
        spec=.49;
    }
    if(kind==20){
        // Warm rooms, different opening times in each pane.
        vec3 dir=normalize(CAMERA_POSITION_WORLD-wp);
        float fr=pow(1.-clamp(abs(dot(dir,n)),0.,1.),3.);
        float open=smoothstep(code.y*.84,.18+code.y*.84,dusk);
        float curtains=.88+.12*noise2(vec2(UV.x*26.,code.y*314.));
        vec3 sky=sky_glass(n,dir,1.);
        vec3 interior=code.y>.47?vec3(.93,.71,.425):vec3(.73,.81,.88);
        vec3 e=interior*curtains*open;
        base=mix(base,sky,.31+fr*.29);
        glow=sky*.34+e*(.64+.2*noise2(UV*3.))*(1.-.77*fr);
        rough=.185;
        metal=.38;
        spec=.53;
    }
    if(kind==23){
        // Unit UV is one pane of an office curtain wall, with a recessed
        // spandrel, a floating ceiling, mullions, blind and changing room light.
        vec3 dir=normalize(CAMERA_POSITION_WORLD-wp);
        float view=clamp(abs(dot(n,dir)),0.,1.);
        float fr=pow(1.-view,3.);
        vec2 pixel=min(vec2(.42),fwidth(UV));
        vec2 side=abs(UV-.5);
        float vbar=smoothstep(.479-pixel.x,.497,side.x);
        float crossbar=1.-smoothstep(.006,.016+pixel.y,abs(UV.y-.304));
        float band=smoothstep(.758-pixel.y,.783+pixel.y,UV.y);
        float grid=mix(1.,.17,smoothstep(.04,.32,max(pixel.x,pixel.y)));
        float frame=grid*max(vbar,crossbar*.84);
        float blind=smoothstep(.036,.19,UV.y)*(1.-band);
        float louvers=.85+.15*cos(86.*UV.y)*(1.-smoothstep(.008,.048,pixel.y));
        vec3 ref=reflect(-dir,n);
        vec3 sky=sky_glass(n,dir,.83);
        sky*=.72+.56*noise2(ref.xz*4.82+2.52*ref.y);
        float lower=1.-smoothstep(-.33,.045,ref.y);
        vec3 panel=base*(.98-.41*band);
        float on=step(.05,code.y)*smoothstep(code.y*.764,.206+code.y*.764,dusk);
        vec3 lamp=mix(vec3(.53,.68,.79),vec3(1.,.62,.32),smoothstep(.32,.61,code.y));
        float power=.21+.37*fract(code.y*31.1);
        vec3 room=lamp*(power*louvers*on*blind*(1.-.78*fr));
        room*=.52+.48*smoothstep(.02,.24,UV.x+.184*code.y);
        base=mix(panel,sky,.18+fr*.22);
        base=mix(base,vec3(.041,.067,.082),frame);
        glow=((.27-.075*lower)*sky+room)*(1.-frame*.77);
        spec=.52;rough=.203+frame*.14;metal=.306;
    }
    if(kind==21){
        rough=.46;
        glow=base*(.136+dusk*.51);
    }
    if(kind==22){
        vec3 v=normalize(CAMERA_POSITION_WORLD-wp);
        float edge=1.-abs(dot(v,n));
        float fleck=noise2(wp.xz*33.+wp.y*14.-TIME*4.);
        float foam=(code.y>=6. && code.y<7.)?.61:.0;
        float shine=pow(clamp(fleck*1.22,0.,1.),6.);
        vec3 hue=mix(vec3(.87,.98,1.),vec3(.37,.76,1.),dusk);
        base=mix(sky_glass(n,v,.99)*1.34,hue,clamp(.31+.48*edge+foam,0.,1.));
        glow=hue*(.064+.14*edge+dusk*(.29+.16*fleck)+shine*.25+foam*.27);
        spec=.62;rough=.14;metal=.045;
    }
    ALBEDO=base;
    ROUGHNESS=rough;
    METALLIC=metal;
    SPECULAR=spec;
    EMISSION=glow+base*light;
}
