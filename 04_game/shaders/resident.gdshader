shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;
uniform sampler2D textile : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D detail : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D baked : hint_default_white, filter_linear_mipmap;
uniform sampler2D weave : source_color, filter_linear_mipmap, repeat_enable;
uniform int layer = 0;
uniform bool has_detail = false;
instance uniform vec4 dye : source_color, instance_index(0) = vec4(1.);
instance uniform float blink : instance_index(1) = 0.;
instance uniform float dissolve : instance_index(2) = 0.;
instance uniform float damp : instance_index(3) = 0.;
instance uniform float hair_tone : instance_index(4) = 1.;
instance uniform float weathering : instance_index(5) = 0.;
instance uniform float tint_amount : instance_index(6) = 0.;
instance uniform float driver_view : instance_index(7) = 0.;
instance uniform vec4 expression:instance_index(8)=vec4(0.);
instance uniform vec2 attention:instance_index(9)=vec2(0.);
varying float rel_y;
float micro(vec2 uv){
    vec3 a=fract(uv.xyx*vec3(.1031,.1030,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
void vertex() {
    if(layer==0 || layer==4 || layer==5){
        vec4 weights=layer==5?vec4(attention,0.,0.):vec4(blink,expression.xyz);
        VERTEX+=mat3(TANGENT,BINORMAL,NORMAL)*vec3(dot(CUSTOM0,weights),dot(CUSTOM1,weights),dot(CUSTOM2,weights));
    }
    rel_y=UV2.x;
}
void fragment() {
    if(dissolve>0. && fract(52.982*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715))))<dissolve) discard;
    if(driver_view>.5 && (length(VERTEX)<.249 || layer>=3))discard;
    vec4 base=texture(textile,UV);
    if ((layer==3 || layer==4) && base.a<(layer==4?.39:.30)) discard;
    if (!FRONT_FACING) NORMAL=-NORMAL;
    float nv=clamp(dot(NORMAL,VIEW),0.,1.);
    vec3 c=base.rgb;
    NORMAL_MAP=vec3(.5,.5,1.);
    NORMAL_MAP_DEPTH=0.;
    AO=COLOR.r; AO_LIGHT_AFFECT=.38;
    SSS_STRENGTH=0.;
    SSS_TRANSMITTANCE_COLOR=vec4(.88,.35,.24,1.);
    SSS_TRANSMITTANCE_DEPTH=.024;
    float rough=.72;
    float spec=.23;
    if (layer==0) {
        c*=vec3(.787,.704,.662)*mix(1.,.793,weathering);
        float face_detail=1.-smoothstep(.00039,.0017,max(fwidth(UV).x,fwidth(UV).y));
        float grain=micro(floor(UV*3187.));
        float freckle=step(.927,grain)*face_detail;
        c*=mix(vec3(1.),vec3(.609,.674,.736),COLOR.g);
        c*=1.-COLOR.g*freckle*.53;
        c*=1.-.083*freckle*COLOR.b;
        c*=1.-expression.y*COLOR.b*vec3(.012,.14,.168);
        vec2 skin0=vec2(grain,micro(floor(UV*3771.8)))-.5;
        NORMAL_MAP=vec3(.5+.23*skin0,1.);
        NORMAL_MAP_DEPTH=(.32+.15*COLOR.g)*face_detail;
        c*=mix(vec3(1.),vec3(1.045,.944,.924),COLOR.b);
        c*=mix(.37,1.,COLOR.r);
        float pores=texture(weave,UV*19.).g;
        c*=.966+.127*pores;
        float cheek=clamp((base.r-base.g)*4.,0.,1.);
        rough=.554-.105*cheek-.137*damp-.06*expression.y+.071*(grain-.5)*face_detail;
        spec=.31;
        SSS_STRENGTH=.157;
        SSS_TRANSMITTANCE_COLOR=vec4(.88,.35,.24,1.);
        SSS_TRANSMITTANCE_DEPTH=.024;
        c+=vec3(.034,.010,.005)*pow(1.-nv,3.);
    } else if (layer==1) {
        float hem=smoothstep(.510,.598,rel_y);
        float grey=dot(c,vec3(.25,.63,.12));
        vec3 shirt=mix(c,dye.rgb*(.09+2.21*grey),tint_amount);
        vec3 jeans=mix(c,c*.71+vec3(.25,.22,.2)*grey,.55);
        c=mix(jeans,shirt,hem);
        float thread=texture(weave,UV*14.).r;
        c*=(.926+thread*.29)*mix(.39,1.,COLOR.r);
        if(has_detail){
            NORMAL_MAP=texture(detail,UV).rgb;
            NORMAL_MAP_DEPTH=.84;
            AO*=mix(.27,1.,texture(baked,UV).r);
            AO_LIGHT_AFFECT=.36;
        }
        rough=.825-.13*thread;
        spec=.22;
        c+=vec3(.043,.043,.047)*pow(1.-nv,3.)*(.55+thread);
    } else if (layer==2) {
        rough=.59+.16*base.r;
        c*=.85;
    } else if (layer==3 || layer==4) {
        c=mix(c,dot(c,vec3(.27,.51,.22))*vec3(.97,.91,.87),.7)*hair_tone;
        c+=vec3(.015,.014,.012)*pow(1.-nv,2.);
        if(layer==4) c=mix(vec3(.155,.092,.055),c*.75+vec3(.023,.015,.011),smoothstep(.3,1.,base.a));
        spec=layer==3?.245:.08;
        rough=layer==3?.51:.85;
    } else {
        c*=vec3(.649,.604,.579);
        c=mix(c,c.ggg,.193);
        float glint=pow(max(dot(reflect(-VIEW,NORMAL),normalize(vec3(.32,.65,.85))),0.),230.);
        c+=vec3(.961,.916,.868)*glint;
        EMISSION=vec3(.63,.73,.76)*glint;
        spec=.45;rough=.26;
    }
    ALBEDO=c*(1.-.27*damp);
    ROUGHNESS=rough*(1.-.32*damp);
    SPECULAR=spec;
}
