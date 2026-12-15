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
        rough=.208;spec=.67;metal=.39;
        vec3 eye=normalize(CAMERA_POSITION_WORLD-wp);
        vec3 envdir=reflect(-eye,n);
        float grazing=pow(1.-clamp(abs(dot(eye,n)),.0,1.),3.);
        float reflection=.12+.19*smoothstep(-.19,.34,envdir.y)+.07*noise2(envdir.xz*9.+wp.xz*.017);
        vec3 sparkle=sky_glass(n,eye,.68);
        float line=pow(clamp(1.-abs(envdir.y-.09)*8.,.0,1.),4.);
        base*=mix(.57,1.,smoothstep(-.36,.23,envdir.y))*(.93+.07*abs(n.y));
        glow=sparkle*(reflection+.63*grazing)+vec3(.038,.041,.046)*line;
        CLEARCOAT=.66;
        CLEARCOAT_ROUGHNESS=.21;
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
    if(kind==26){
        // Laminated glass, dark dashboard, seats and reflected skyline.
        vec3 dir=normalize(CAMERA_POSITION_WORLD-wp);
        float fr=pow(1.-clamp(abs(dot(dir,n)),.0,1.),2.2);
        vec3 ref=reflect(-dir,n);
        vec2 local=UV;
        local.x+=dot(dir,vec3(n.z,0.,-n.x))*.069;
        float u0=abs(local.x-.5);
        float seat=panel_mask(vec2(u0-.258,local.y-.136),vec2(.162,.299),vec2(.052));
        float head=panel_mask(vec2(u0-.258,local.y-.473),vec2(.079,.119),vec2(.029));
        float mirror=panel_mask(vec2(u0,local.y-.804),vec2(.078,.064),vec2(.021));
        float trim=1.-smoothstep(.015,.103,min(local.y,1.-local.y));
        float dash=1.-smoothstep(.062,.143,local.y);
        float interior=max(seat,max(head,max(mirror*step(.5,code.y),dash)));
        if(code.y>1.5)interior=.65+.32*max(seat,head);
        vec3 sky=sky_glass(n,dir,.83);
        float reflection=noise2(ref.xz*11.22+ref.y*3.8);
        float shade=mix(.37,.81,smoothstep(.043,.272,ref.y+.15*reflection-.11));
        float fleck=pow(clamp(1.-abs(ref.y+.19*ref.x-.52)*3.67,0.,1.),5.);
        glow=sky*((.31+fr*.73)*shade+.107*fleck)+vec3(.058,.066,.073)*(1.-interior)*(1.-.73*dusk);
        glow*=1.-trim*.47;
        base=mix(base,sky,.125+fr*.23);
        rough=.114;spec=.647;metal=.408;
    }
    if(kind==25){
        // Parallax through a shop window. Each pane has a display shelf,
        // rear stock, lit ceiling and a dark service plinth. Maintain their
        // direction in world space across neighbouring panes.
        vec3 view=normalize(CAMERA_POSITION_WORLD-wp);
        vec3 tang=vec3(n.z,0.,-n.x);
        float incidence=clamp(abs(dot(n,view)),.045,1.);
        vec2 slope=vec2(dot(view,tang),view.y)/incidence;
        vec2 at=vec2(dot(wp,tang),wp.y);
        float front=pow(incidence,.58);
        vec2 q=at-slope*2.31;
        vec2 s=q*vec2(2.26,2.88);
        float tone=rand2(floor(s)+code.y);
        vec3 warm=mix(vec3(.752,.439,.218),vec3(.43,.652,.735),step(.61,code.y));
        float light_level=.53+.4*fract(15.57*code.y);
        float shelf=1.-smoothstep(.373,.48,abs(fract(s.y)-.5));
        vec3 packet=mix(warm,vec3(.43,.195,.075),fract(tone*8.13))*(.25+.75*tone);
        vec3 rear=mix(vec3(.084,.057,.037),packet,.88*shelf*step(.105,fract(s.x)));
        rear*=smoothstep(.31,.69,q.y)*(1.-smoothstep(2.41,2.77,q.y));
        float ceiling=smoothstep(2.78,3.02,q.y);
        float lights=bands(fract(q.x*.67+.153)-.5,.248,.039)*bands(fract(q.y*.88)-.5,.053,.023);
        rear=mix(rear,warm*(.26+lights*2.3),ceiling);
        vec2 closeup=at-slope*.81;
        float ledge=1.-smoothstep(1.02,1.065,closeup.y);
        float stripe=bands(closeup.y-.956,.025,.014);
        vec3 counter=mix(vec3(.117,.088,.064),warm*.46,stripe);
        float jars=step(.253,fract(closeup.x*2.1))*step(1.02,closeup.y)*(1.-smoothstep(1.15,1.37,closeup.y));
        vec3 room=mix(rear,counter,ledge);
        room=mix(room,vec3(.44,.27,.14),jars*.84);
        float frame=max(bands(UV.y-.187,.011,.006),bands(UV.y-.708,.006,.004));
        float fade=(1.-smoothstep(22.,97.,length(wp-CAMERA_POSITION_WORLD)))*front;
        vec3 sky=sky_glass(n,view,.77);
        base=mix(base*.66,sky,.35+.33*(1.-front));
        glow=mix(warm*.054,room*light_level,fade)*(.44+.84*dusk)+sky*.31;
        glow*=1.-frame*.65;
        spec=.52;rough=.18;metal=.27;
    }
    if(kind==24){
        // In-world LED ribbon: the image is computed in UV space on the
        // facade mesh. Sharp dot rows fade out with distance to avoid moire.
        vec2 q=UV-vec2(.5);
        q.x*=1.93;
        float time=TIME*.237+code.y*1.17;
        float wave=sin(q.x*2.1+time)*.163+sin(q.x*.94-1.34*time)*.18;
        float line=abs(q.y+wave);
        float halo=exp(-line*7.2);
        float contour=pow(.5+.5*cos(61.*line+time),8.);
        vec3 left_color=mix(vec3(.025,.054,.115),vec3(.171,.045,.021),step(.5,fract(code.y*.36)));
        vec3 sky=mix(left_color,vec3(.16,.33,.389),smoothstep(-.36,.26,q.y+wave));
        float disc=1.-smoothstep(.215,.221,length(q-vec2(.443*sin(time),.012)));
        vec3 c=mix(sky,vec3(.817,.412,.143),disc*.87);
        c+=vec3(.76,.455,.18)*halo*(.54+.39*contour);
        c+=vec3(.093,.178,.251)*exp(-abs(q.y-wave*1.19-.066)*14.);
        float lit=1.-.37*(1.-smoothstep(.0004,.005,fwidth(UV.y)))*step(.678,fract(UV.y*123.));
        glow=c*lit*(1.13+dusk*.49);
        base=c*.18;
        rough=.38;
    }
    ALBEDO=base;
    ROUGHNESS=rough;
    METALLIC=metal;
    SPECULAR=spec;
    EMISSION=glow+base*light;
}
