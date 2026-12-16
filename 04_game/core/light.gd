class_name CityLight
extends Node3D

var sky_mat: ShaderMaterial
var env: Environment
var sun: DirectionalLight3D
var materials := []
var level:=1
var dusk:float=-1.
var target:float=0.
var signal_time:=0.0
var environment_node:WorldEnvironment
var rain:=.0
var local_probe:ReflectionProbe
var probe_clock:=.0
var probe_pos:=Vector3.INF
var probe_revision:=.0
var warmup:=.0
var mirror_wait:=.0
var golden:=.0
var spheres: Array[OmniLight3D] = []
const TEX={
	"solid":["tree","tree_normal","tree_rough","wood_normal","wood_rough","plaster_normal","plaster_rough","wood","cloth","denim","plaster","brick"],
	"surface":["aged_normal","aged_rough","street_rough","stone_normal","stone_rough","walk_normal","walk_rough","paver_rough","cement_normal","cement_rough","wood_normal","tile_normal","slate_normal","concrete_normal","street","street_normal","aged","paver","paver_normal","walk","stone","lawn","soil","cement","slate","tile","brick","concrete","wood"],
	"facade":["plaster_normal","plaster_rough","clad_normal","clad_rough","brick_normal","brick_rough","concrete_normal","concrete_rough","greybrick_normal","plaster","clad","brick","concrete","greybrick"]
}

func _material(name_:String)->ShaderMaterial:
	var mat=ShaderMaterial.new()
	mat.shader=load("res://shaders/"+name_+".gdshader")
	for tex in TEX.get(name_,[]):
		mat.set_shader_parameter(tex,load("res://assets/pbr/"+tex+".jpg"))
	if name_=="solid":mat.set_shader_parameter("cab_map",load("res://assets/chart.png"))
	if name_=="plain":mat.set_shader_parameter("apron",load("res://assets/horizon.png"))
	if name_=="paper":
		mat.set_shader_parameter("paper",load("res://assets/posters.png"))
	if name_=="sign":
		mat.set_shader_parameter("lettering",load("res://assets/lettering.png"))
		mat.set_shader_parameter("placenames",load("res://assets/facade_type.png"))
	if name_=="surface":
		mat.set_shader_parameter("grass_n",load("res://assets/pbr/lawn_normal.jpg"))
	if name_=="leaves":
		mat.set_shader_parameter("stock",load("res://assets/boughs.png"))
		mat.set_shader_parameter("leaf_tex",load("res://assets/leaves.png"))
	if name_=="surface" or name_=="facade":
		mat.set_shader_parameter("city",load("res://assets/city_light.png"))
	return mat

func setup():
	for k in ["solid","surface","facade","sign","river","leaves","paper","glass","distant","plain"]:
		materials.append(_material(k))
	sky_mat=_material("sky")
	sky_mat.set_shader_parameter("day",load("res://assets/pbr/day.hdr"))
	sky_mat.set_shader_parameter("dusk_tex",load("res://assets/pbr/dusk.hdr"))
	var sky:=Sky.new()
	sky.sky_material=sky_mat
	sky.radiance_size=Sky.RADIANCE_SIZE_256
	sky.process_mode=Sky.PROCESS_MODE_INCREMENTAL
	env=Environment.new()
	env.background_mode=Environment.BG_SKY
	env.sky=sky
	env.ambient_light_source=Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution=.42
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode=Environment.TONE_MAPPER_AGX
	env.tonemap_white=5.
	env.fog_enabled=true
	env.fog_aerial_perspective=.182
	env.fog_sky_affect=.076
	env.fog_depth_begin=70.
	env.fog_depth_end=1490.
	env.glow_normalized=true
	env.glow_intensity=.54
	env.glow_bloom=.04
	env.glow_hdr_threshold=1.15
	env.glow_strength=.92
	env.glow_blend_mode=Environment.GLOW_BLEND_MODE_SOFTLIGHT
	env.ssao_radius=.984
	env.ssao_intensity=3.01
	env.ssao_detail=1.36
	env.ssao_power=1.67
	env.ssao_light_affect=.47
	env.ssao_ao_channel_affect=.54
	env.ssil_radius=2.65
	env.ssil_intensity=.845
	env.ssil_sharpness=.773
	env.ssil_normal_rejection=1.132
	env.ssr_fade_in=.187
	env.ssr_fade_out=1.63
	env.ssr_depth_tolerance=.224
	env.fog_sun_scatter=.18
	env.adjustment_enabled=true
	env.adjustment_saturation=1.117
	env.adjustment_contrast=1.152
	environment_node=WorldEnvironment.new()
	environment_node.environment=env
	add_child(environment_node)
	sun=DirectionalLight3D.new()
	sun.name="Sun"
	add_child(sun)
	sun.shadow_enabled=true
	sun.shadow_bias=.029
	sun.shadow_normal_bias=.61
	sun.shadow_blur=1.17
	sun.directional_shadow_max_distance=144.
	sun.directional_shadow_blend_splits=true
	sun.directional_shadow_split_1=.068
	sun.directional_shadow_split_2=.206
	sun.directional_shadow_split_3=.53
	sun.light_angular_distance=.497
	if RenderingServer.get_current_rendering_method()=="forward_plus" and DisplayServer.get_name()!="headless":
		local_probe=ReflectionProbe.new()
		local_probe.name="StreetReflections"
		local_probe.update_mode=ReflectionProbe.UPDATE_ONCE
		local_probe.enable_shadows=false
		local_probe.interior=false
		local_probe.cull_mask=1
		local_probe.box_projection=true
		local_probe.size=Vector3(89.,42.,89.)
		local_probe.origin_offset=Vector3(.0,-5.,.0)
		local_probe.blend_distance=12.
		local_probe.max_distance=103.
		local_probe.intensity=.84
		local_probe.ambient_mode=ReflectionProbe.AMBIENT_DISABLED
		local_probe.visible=false
		add_child(local_probe)
	for i in 21:
		var l=OmniLight3D.new()
		l.visible=false
		l.shadow_enabled=false
		l.omni_range=10.
		l.omni_attenuation=1.4
		l.light_color=Color("ffc487")
		l.distance_fade_enabled=true
		l.distance_fade_begin=40.
		l.distance_fade_length=16.
		spheres.append(l)
		add_child(l)
	quality(1)
	precipitation(.0)

func quality(n:int):
	level=clampi(n,0,2)
	env.ssao_enabled=level>=1
	env.glow_enabled=level>=1
	env.ssil_enabled=level>=1
	env.ssr_enabled=(level==2 or level==1 and rain>.02) and RenderingServer.get_current_rendering_method()=="forward_plus"
	env.ssr_max_steps=[28,47,78][level]
	get_viewport().use_taa=level>0 and RenderingServer.get_current_rendering_method()=="forward_plus"
	if local_probe and level<1:
		local_probe.visible=false
		probe_pos=Vector3.INF
	for k in [1,2]:materials[k].set_shader_parameter("caster_limit",[83.,142.,205.][level])
	materials[8].set_shader_parameter("radius",[1008.,1400.,1778.][level])
	sun.directional_shadow_max_distance=[83.,142.,205.][level]
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if level>0 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	get_viewport().msaa_3d=Viewport.MSAA_DISABLED
	get_viewport().screen_space_aa=Viewport.SCREEN_SPACE_AA_FXAA if level==0 else Viewport.SCREEN_SPACE_AA_DISABLED
	get_viewport().scaling_3d_scale=[.76,1.,1.][level]

func set_time(value:float):
	dusk=clampf(value,0.,1.)
	var t:=dusk
	golden=sin(PI*t)
	var sunset:=smoothstep(.16,.577,t)*(1.-smoothstep(.61,.9,t))
	var elevation:=lerpf(.638,.12,t)-sunset*.155
	var dir:=Vector3(lerpf(-.718,-.93,t),elevation,lerpf(.524,.197,t)).normalized()
	sun.look_at_from_position(Vector3.ZERO,-dir,Vector3.UP)
	sun.light_energy=lerpf(2.49,.206,t)*(1.-.72*rain)+.278*golden+.637*sunset*(1.-rain)
	sun.light_color=Color("ffecd1").lerp(Color("ff9e55"),smoothstep(.066,.593,t)).lerp(Color("d7dee6"),rain*.817)
	sun.light_angular_distance=lerpf(.535,1.26,rain)
	env.ambient_light_color=Color("b3cce7").lerp(Color("8196c9"),t).lerp(Color("9ab5df"),sunset*.41)
	env.ambient_light_energy=lerpf(.609,.429,t)*(1.+.15*rain)
	env.background_energy_multiplier=lerpf(1.045,.924,t)
	env.tonemap_exposure=lerpf(1.055,1.241,t)+golden*.129
	env.fog_density=lerpf(.000721,.00104,t)+.000851*rain+.00023*sunset
	env.fog_light_color=Color("a5bbce").lerp(Color("6f81a6"),t).lerp(Color("afb8be").lerp(Color("899ab2"),t),rain*.703)
	env.fog_light_color=env.fog_light_color.lerp(Color("e2ad87"),sunset*.7*(1.-rain))
	env.fog_light_energy=lerpf(.864,.582,t)
	env.fog_sun_scatter=lerpf(.11,.418,sunset)
	env.adjustment_saturation=1.106+.07*sunset
	env.adjustment_contrast=1.153+.045*sunset
	env.glow_intensity=lerpf(.33,.842,t)
	sky_mat.set_shader_parameter("blend",t)
	sky_mat.set_shader_parameter("sun",dir)
	sky_mat.set_shader_parameter("storm",rain)
	for mat in materials:mat.set_shader_parameter("dusk",t)

func precipitation(amount:float):
	rain=clampf(amount,.0,1.)
	env.ssr_enabled=(level==2 or (rain>.0 and level>0)) and RenderingServer.get_current_rendering_method()=="forward_plus"
	env.ssr_max_steps=78 if level==2 else 51
	for i in [0,1,2,5,7]:materials[i].set_shader_parameter("downpour",rain)
	probe_pos=Vector3.INF
	set_time(maxf(dusk,.0))

func _reflection(delta:float,p:Vector3):
	if not local_probe or level==0:return
	warmup+=delta
	probe_clock-=delta
	var shift:=p.distance_to(probe_pos)
	if p.y>36.:
		local_probe.visible=false
		probe_pos=Vector3.INF
		return
	if shift>78. and warmup<.28:return
	if probe_clock>.0 and shift<69.:return
	if shift<20. and absf(dusk-probe_revision)<.17:return
	probe_clock=.57
	probe_revision=dusk
	probe_pos=p
	local_probe.position=Vector3(p.x,clampf(p.y+5.,6.5,30.),p.z)
	local_probe.visible=true

func update_height(elevation:float):
	var want:float=[83.,142.,205.][level]
	if elevation>17.0 and level>0:
		want=clampf(ceilf((want+elevation*3.75)/32.)*32.,want,890.)
	if absf(want-sun.directional_shadow_max_distance)>1.:
		sun.directional_shadow_max_distance=want
		for k in [1,2]:materials[k].set_shader_parameter("caster_limit",want)

func tick(delta:float):
	var view=get_viewport().get_camera_3d()
	if view!=null:
		update_height(view.global_position.y)
		_reflection(delta,view.global_position)
	signal_time=wrapf(signal_time+delta,0.,26.)
	materials[0].set_shader_parameter("phase",signal_time)
	if absf(target-dusk)>.0001:
		set_time(move_toward(dusk,target,delta*.46))
