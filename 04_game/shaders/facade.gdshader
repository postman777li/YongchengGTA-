shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
#include "res://shaders/shared.gdshaderinc"
#include "res://shaders/bounce.gdshaderinc"
uniform sampler2D plaster:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D clad:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D brick:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D concrete:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D greybrick:source_color,filter_linear_mipmap_anisotropic,repeat_enable;

uniform sampler2D plaster_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D plaster_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D brick_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D brick_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D clad_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D clad_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D concrete_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D concrete_rough:filter_linear_mipmap,repeat_enable;
uniform sampler2D greybrick_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform float downpour=0.;
// Trace a refracted ray through a recessed window into a room. Three
// depth planes keep curtains, furniture and wall corners moving separately.
vec3 room_box(vec2 p, vec2 ray, vec3 back, float seed, float cell, float glare){
    vec2 start=clamp(p,vec2(-.985),vec2(.985));
    vec2 d=-ray;
    vec2 hit=(sign(d)*1.12-start)/(d+vec2(.0001));
    float t=clamp(min(min(hit.x,hit.y),1.62),.0,1.62);
    vec2 pt=start+d*t;
    bool on_side=hit.x<hit.y && hit.x<1.62;
    bool on_slab=hit.y<hit.x && hit.y<1.62;
    float corner=1.-smoothstep(.0,.23,min(1.123-abs(pt.x),1.123-abs(pt.y)));
    vec3 room=mix(vec3(.038,.039,.041),vec3(.104,.071,.052),seed);
    if(on_side)room*=.61+.15*sign(pt.x);
    if(on_slab)room*=(pt.y>.0?1.13:.33);
    if(!on_slab&&!on_side){
        vec2 picture=abs(pt-vec2(.217+cell*.22,.121));
        float frame=1.-smoothstep(.27,.302,max(picture.x*.87,picture.y));
        float inside=1.-smoothstep(.236,.26,max(picture.x*.87,picture.y));
        room*=1.-.628*frame+.41*inside;
        room*=1.-.66*step(pt.x,-.384)*step(pt.y,.679);
        float opening=smoothstep(.73,.77,pt.x)*smoothstep(-.21,-.17,pt.y);
        room+=vec3(.071,.105,.142)*opening;
    }
    room*=1.-.227*corner;
    room*=.49+.32*t;
    vec2 middle=start+d*.79;
    float ledge=step(-.69,middle.x)*step(middle.x,.748)*step(middle.y,-.319);
    room=mix(room,vec3(.023,.018,.014),ledge*.87*step(.2,seed));
    vec2 curtain=start+d*.14;
    float open0=mix(.297,.968,fract(seed*47.22));
    float fabric=smoothstep(open0-.04,open0+.038,abs(curtain.x+.128*cell));
    float fold=.742+.095*sin(34.2*curtain.x)+.104*cos(19.4*curtain.x+.67);
    vec3 cloth=mix(vec3(.064,.054,.045),vec3(.265,.244,.186),seed)*fold;
    room=mix(room,cloth,fabric);
    float blind=step(.789,cell)*smoothstep(.229,.249,curtain.y);
    room=mix(room,vec3(.103,.104,.099)*(.8+.173*sin(curtain.y*69.)),blind);
    return mix(back,room,.826*glare);
}
void fragment(){
    vec3 n=normalize(wn);
    vec3 dir=normalize(CAMERA_POSITION_WORLD-wp);
    float distance_m=length(wp-CAMERA_POSITION_WORLD);
    float near_facade=1.-smoothstep(76.,410.,distance_m);
    float seed=code.y;
    int mode=int(code.x+.5);
    bool lake=mode==26;
    bool shop=mode>9 && mode<20;
    int style=mode%10;
    vec2 cell=floor(UV);
    vec2 f=fract(UV);
    vec2 aa=clamp(fwidth(UV)*.57,vec2(.0011),vec2(.24));
    vec2 at=f-.5;
    float lot=rand2(vec2(seed,seed+.134));
    float home=rand2(cell+vec2(seed,11.45));
    float col=rand2(vec2(cell.x+seed,4.14));
    float level=rand2(vec2(cell.y,seed*1.37));
    vec2 xy=vec2(wp.x*n.z-wp.z*n.x,-wp.y);
    float ground=1.-smoothstep(.27,1.72,wp.y);
    vec3 wall=linear_color(tint.rgb);
    float rough=.83;
    float spec=.19;
    vec3 glow=vec3(0.);
    bool red=style==0&&lot<.155;
    if (style==0){
        if(red){
            vec3 b=texture(brick,xy*.63).rgb;
            wall=mix(wall*.48,b*1.54,.73);
        }else if(lot<.47){
            float b=gray(texture(greybrick,xy*.66).rgb);
            wall*=clamp(.42+4.8*b,.35,1.38);
        }else{
            wall*=clamp(.71+gray(texture(plaster,xy*.30).rgb)*1.22,.66,1.26);
        }
    } else if(style==4){
        wall*=.82+.18*bands(fract(xy.x*2.8)-.5,.41,.06);
    } else if(style==3||style==2||style==5||style==7||style==8||style==9){
        float k=gray(texture(clad,xy*.58).rgb);
        wall*=clamp(.84+4.31*k,.69,1.14);
        if(style==2||style==7){
            float ribbon=abs(fract((UV.x+.27)/4.)-.5);
            if(ribbon>.432)wall*=.74;
            if(UV.y<2.5)wall*=vec3(.64,.61,.56);
        }
    } else {
        float p=gray(texture(plaster,xy*.29).rgb);
        wall*=clamp(.76+p*.93,.70,1.19);
    }
    vec2 mapped=vec2(.0);
    float physical=1.-smoothstep(38.,135.,distance_m);
    if(physical>.001){
        if(style==0 && lot<.47){
            mapped=red ? texture(brick_normal,xy*.63).xy-.5:texture(greybrick_normal,xy*.66).xy-.5;
            rough=mix(rough,.19+.69*texture(brick_rough,xy*.63).r,physical);
            mapped*=1.39;
        }else if(style==3||style==2||style==5||style==7||style==8||style==9){
            mapped=(texture(clad_normal,xy*.58).rg-.5)*.78;
            rough=mix(rough,.274+.717*texture(clad_rough,xy*.58).r,physical);
        }else if(style==4){
            mapped=(texture(concrete_normal,xy*.38).rg-.5)*.39;
            rough=mix(rough,.22+.608*texture(concrete_rough,xy*.38).r,physical);
        }else{
            mapped=(texture(plaster_normal,xy*.3).rg-.5)*1.46;
            rough=mix(rough,.238+.693*texture(plaster_rough,xy*.30).r,physical);
        }
        vec2 streak=texture(plaster,xy*vec2(.168,.042)+seed).rg;
        float grime=.87+.42*streak.y;
        wall*=mix(1.,grime,physical);
    }
    float stain=noise2(xy*vec2(1.7,.19)+seed);
    wall*=.77+.15*stain;
    wall*=1.-ground*(.16+.24*stain);
    // Lime streaks at sills, damp at the plinth and faded joints in old
    // brickwork. The metric coordinates keep weathering steady in motion.
    float age=(style==0?.678:style==1||style==6?.399:.202)*near_facade;
    if(age>.003){
        float cloud=noise2(xy*.647+vec2(1.13,seed));
        float run=noise2(xy*vec2(13.719,.397)+vec2(seed,1.04));
        float speck=gray(texture(concrete,xy*vec2(.861,.713)).rgb);
        float drip=smoothstep(.494,.835,run)*smoothstep(.0,.39,f.y)*(1.-smoothstep(.39,.57,f.y));
        float rising=1.-smoothstep(.19,.55+cloud*.84,wp.y);
        float salt=smoothstep(.571,.732,stain*.396+cloud*.508+run*.296);
        vec3 aged=wall*mix(vec3(1.),vec3(.618,.574,.465),drip*.8+salt*.47);
        aged*=mix(vec3(1.),vec3(.565,.573,.528),rising);
        aged*=clamp(.85+speck*.88,.78,1.219);
        if(style==0&&lot<.47){
            vec2 brick_cell=xy*vec2(3.645,9.15);
            brick_cell.x+=.5*mod(floor(brick_cell.y),2.);
            float grade=rand2(floor(brick_cell)+seed);
            aged*=mix(.78,1.139,grade);
        }
        aged+=vec3(.115,.104,.081)*salt*cloud;
        wall=mix(wall,aged,age);
    }
    float band=bands(at.y+.436,.022,aa.y);
    float dark_band=bands(at.y+.46,.018,aa.y);
    float stone=0.;
    if(style==2||style==3||style==5||style==7){
        stone=bands(at.y+.42,.055,aa.y);
        wall*=1.-stone*.16;
    } else {
        wall*=1.-band*.09-dark_band*.12;
    }
    float w=style==0?.24:style==2?.328:style==3?.467:style==4?.393:.292;
    float h=style==0?.252:style==2?.308:style==3?.319:style==4?.136:.267;
    if(style==1){w+=.04*(lot-.5);}
    if(style==5){w=.33;h=.286;}
    if(style==6){w=.412;h=.257;}
    if(style==7){
        w=.393;h=.324;
        if(col>.91){w=.258;h=.291;}
        float joint=bands(at.y+.422,.064,aa.y);
        float rib=bands(at.x-.456,.041,aa.x);
        float side=step(.88,abs(n.x));
        wall*=1.-.165*side;
        wall*=1.-.225*joint;
        wall=mix(wall,mix(wall*1.18,vec3(.71,.68,.63),.46),.83*rib);
    }
    if(style==8){w=.353;h=.278;}
    if(style==9){
        w=.208;h=.277;
        float set_back=step(.55,col)*bands(at.x,.325,aa.x);
        wall*=.988-.122*set_back;
        wall*=1.-.146*bands(at.y+.428,.016,aa.y);
        if(cell.y<2.)wall*=vec3(.59,.52,.49);
    }
    if(lake){
        w=.335; h=.292;
        vec2 stone_cell=xy*vec2(.987,1.837);
        vec2 gaps=smoothstep(vec2(.468,.475)-min(vec2(.43),fwidth(stone_cell)),vec2(.499),abs(fract(stone_cell)-.5));
        wall*=1.-.13*max(gaps.x,gaps.y)*near_facade;
        wall*=.96+.055*rand2(floor(stone_cell)+seed);
        wall*=1.-.08*bands(at.y+.41,.063,aa.y);
    }
    at.y-=style==4?.18:.039;
    bool entry=!lake&&cell.y==0.&&style!=4&&style!=3&&col<.18;
    if(entry){at.y+=.144;h=.37;w=.215;}
    if(shop&&UV.y<1.){w=.438;h=.386;at.y+=.067;}
    if(style==0&&col<.12&&cell.y>0.)w*=.4;
    bool blank=UV.y<0.||(style==4&&col<.16)||(style==0&&col>.94&&!entry);
    if(style==9&&!(shop&&UV.y<1.)&&!entry)blank=blank||mod(cell.x+floor(seed),3.)<1.5;
    if(lake && (cell.y==0. || mod(cell.x,4.)<.5)){
        at.y+=.083*smoothstep(.05,w+.044,abs(at.x))*smoothstep(.086,.224,at.y);
    }
    vec2 extent=vec2(w,h);
    float outer=blank?0.:panel_mask(at,extent+.026,aa);
    float pane=blank?0.:panel_mask(at,extent-.013,aa);
    float rim_ao=panel_mask(at-vec2(.003,-.024),extent+vec2(.028,.033),aa);
    float sill=blank?0.:panel_mask(at-vec2(0.,-h-.022),vec2(w+.050,.017),aa);
    wall*=1.-.34*rim_ao*(1.-outer)*near_facade;
    vec3 frame=mix(vec3(.065,.073,.075),vec3(.49,.49,.46),step(.49,lot));
    if(style==2||style==3)frame*=.53;
    if(style==7)frame=mix(vec3(.082,.089,.095),vec3(.432,.438,.425),step(.64,lot));
    if(style==6||style==8)frame=vec3(.716,.733,.734);
    if(lake)frame=vec3(.038,.036,.03);
    vec3 color=mix(wall,frame,outer);
    if(pane>.001){
        vec2 fp=at/max(extent,vec2(.07));
        float ss=abs(dot(n,dir));
        vec3 xaxis=vec3(n.z,0.,-n.x);
        vec2 shift=vec2(dot(dir,xaxis),dir.y)*(.19/max(.29,ss));
        vec2 room=fp-shift;
        float reflection=.19+.41*(1.-ss);
        vec3 sky=sky_glass(n,dir,.89);
        if(near_facade>.02){
            vec3 r=reflect(-dir,n);
            float blocks=dot(r,xaxis)*5.17;
            float cut=rand2(floor(vec2(blocks,seed)));
            float shadows=smoothstep(-.012,.024,.079+cut*.322-r.y);
            sky*=1.-near_facade*.46*shadows;
        }
        float curtains=smoothstep(.61,.69,abs(room.x+home*.21));
        float blind=step(.714,home)*smoothstep(((home-.714)*5.8-1.),((home-.714)*5.8-.954),room.y);
        vec3 shade=mix(vec3(.074,.062,.049),vec3(.225,.205,.189),home);
        vec3 back=mix(vec3(.024,.036,.041),shade,max(curtains,blind)*near_facade);
        float fold=.865+.135*sin(24.3*room.x+4.2*home);
        float weave=.914+.077*sin(38.*room.y);
        back*=.61+.35*max(0.,room.y);
        back*=mix(1.,mix(fold,weave,blind),max(curtains,blind)*near_facade);
        if(entry&&cell.y==0.)back*=mix(1.,.39,step(room.y,-.006));
        float interior=panel_mask(room,vec2(.92),aa*2.);
        vec3 window=mix(back*.56,back,.43+.57*interior);
        if(physical>.001)window=room_box(fp,shift/.19,window,home,col,physical);
        float lit=smoothstep(.701+.326*(1.-dusk)-.076*(lot-.5),.774+.326*(1.-dusk)-.076*(lot-.5),home)*(1.-step(.915,level));
        vec3 lamp=mix(vec3(.93,.51,.192),vec3(.88,.83,.65),step(.72,col));
        if(style==3)lamp=mix(lamp,vec3(.69,.83,.93),.78);
        window=mix(window,sky,reflection);
        window*=.74+.47*home;
        vec2 frm=aa/max(extent,vec2(.05));
        float mull=bands(fp.x,.029,frm.x);
        if(w>.265&&lot>.40)mull=bands(abs(fp.x)-.342,.028,frm.x);
        float transom=bands(fp.y-.439,.031,frm.y)*step(.22,h);
        if(lake){
            mull=bands(abs(fp.x)-.5,.026,frm.x);
            transom=max(bands(fp.y-.551,.031,frm.y),bands(fp.y+.61,.027,frm.y));
        }
        float bars=max(mull,transom)*near_facade;
        float shade_edge=panel_mask(fp-vec2(.04,-.044),vec2(.98,.95),frm);
        window*=1.-(1.-shade_edge)*.45*near_facade;
        float sash=clamp(.57+.43*ss,0.,1.)*near_facade;
        float handles=bands(abs(fp.x)-.074,.019,frm.x)*bands(fp.y+.089,.092,frm.y);
        if(w>.265&&lot>.40)handles=bands(abs(fp.x)-.273,.019,frm.x)*bands(fp.y+.089,.092,frm.y);
        bars=max(bars,handles*sash);
        color=mix(color,mix(window,frame,bars),pane);
        float sheen=.814+.263*noise2(xy*vec2(1.49,.19));
        float fabric_mask=1.-.44*max(blind,curtains);
        glow=(sky*.158+lamp*lit*dusk*(.35+.528*col)*(.241+.73*interior)*fabric_mask)*pane*(1.-bars)*sheen;
        rough=mix(rough,.17,pane*(1.-bars));
        spec=mix(spec,.51,pane*(1.-bars));
    }
    color=mix(color,wall*1.07,sill);
    vec3 field=ambient_at(wp+n*2.34);
    float shade=occluded(field,wp.y,cascade_fade(distance_m));
    color*=1.-shade*.367*max(dot(n.xz,vec2(.636,.771)),.115);
    color*=1.-field.g*.36*(1.-smoothstep(.46,15.,wp.y));
    glow+=field.b*dusk*dusk*color*vec3(.23,.131,.048)*(1.-smoothstep(.0,14.,wp.y));
    vec3 tangent=vec3(n.z,0.,-n.x);
    float wet=downpour*mix(1.,.44,smoothstep(.0,3.,wp.y));
    vec2 bump=mapped*(1.-outer)*physical;
    vec3 outside=normalize(n+tangent*bump.x+vec3(.0,bump.y,.0));
    NORMAL=normalize((VIEW_MATRIX*vec4(outside,0.)).xyz);
    rough*=1.-.286*wet;
    ALBEDO=color*(1.-.244*wet);
    EMISSION=glow;
    ROUGHNESS=rough;
    SPECULAR=spec;
}
