shader_type spatial;
render_mode diffuse_burley,cull_disabled,depth_draw_never;
#include "res://shaders/shared.gdshaderinc"
uniform float downpour=0.;
instance uniform float wiping:instance_index(8)=0.;
void fragment(){
    vec3 dir=normalize(CAMERA_POSITION_WORLD-wp);
    vec3 n=normalize(wn);
    vec3 env=sky_glass(n,dir,.92);
    vec3 ref=reflect(-dir,n);
    float fr=pow(max(.0,1.-abs(dot(dir,n))),2.);
    vec2 pos=vec2(dot(wp.xz,n.zx*vec2(1.,-1.)),wp.y);
    float dirt=.66*noise2(pos*1.64)+.34*noise2(pos*13.);
    float lights=noise2(floor(ref.xy*vec2(20.,7.)+ref.zy*vec2(4.,3.)));
    vec3 tint0=linear_color(tint.rgb);
    ALBEDO=tint0*(.74+.18*dirt);
    SPECULAR=.67;
    ROUGHNESS=.093+.155*dirt;
    METALLIC=.23;
    EMISSION=env*(.49+.39*lights)+vec3(.36,.18,.077)*dusk*fr*smoothstep(.81,.84,lights);
    ALPHA=clamp(.145+fr*.46+.086*dirt+.16*code.y,.10,.76);
    if(code.x>2.5){
        ALBEDO=vec3(.014,.034,.044);
        METALLIC=.31;
        SPECULAR=.724;
        ROUGHNESS=.086+.029*dirt;
        EMISSION=env*(.22+.63*fr);
        ALPHA=clamp(.164+.61*fr+code.y*.37+.016*dirt,.19,.874);
        if(downpour>.03){
            vec2 g=code.x>3.5?UV:pos;
            float wet=downpour;
            if(code.x>3.5){
                // Two swept zones with a narrow bead of water at the blade.
                float dry=0.;
                for(int j=0;j<2;j++){
                    vec2 d=vec2(g.x+(j==0?.671:-.039),g.y*.76);
                    float ang=atan(d.y,d.x);
                    float blade=wiping*(j==0?1.015:1.132)+.114;
                    float arc=step(.065,length(d))*(1.-smoothstep(.581,.613,length(d)))*step(ang,1.22);
                    dry=max(dry,arc*(.792+.206*(1.-smoothstep(blade,blade+.025,ang))));
                    EMISSION+=vec3(.185,.221,.243)*arc*bands(ang-blade,.007,.009)*wet;
                }
                wet*=1.-dry;
            }
            vec2 drop_uv=g*vec2(75.,59.);
            vec2 id=floor(drop_uv);
            float rand0=rand2(id);
            vec2 drops=fract(drop_uv)-.5;
            drops+=.17*(vec2(rand0,rand2(id+3.))-.5);
            drops.y+=.09*sin(TIME*1.6+rand0*6.28);
            float bead=(1.-smoothstep(.045,.173+.07*rand0,length(drops)))*step(.68,rand0);
            float film=step(.938,rand2(vec2(id.x,.27)))*(1.-smoothstep(.014,.144,abs(drops.x)))*pow(.5+.5*sin(g.y*19.+TIME*5.2+id.x),9.);
            EMISSION+=vec3(.274,.296,.357)*wet*(bead+.6*film);
            ROUGHNESS+=bead*.19*wet;
            ALPHA+=wet*(bead+.43*film)*.294;
        }
        if (!FRONT_FACING){
            NORMAL=-NORMAL;
            ALPHA*=.235;
            EMISSION*=.168;
        }
    }
}
