shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
uniform sampler2D rear_camera:source_color,filter_linear,repeat_disable;
void fragment(){
    vec2 q=UV-.5;
    vec2 uv=q*(.966+.125*dot(q,q))+.5;
    vec3 behind=texture(rear_camera,uv).rgb;
    ALBEDO=behind*vec3(.782,.89,.935)*(.97-.25*dot(q,q));
}
