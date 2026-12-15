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
var spheres: Array[OmniLight3D] = []
const TEX={
	"solid":["tree","wood","cloth","denim","plaster","brick"],
	"surface":["street","street_normal","aged","paver","paver_normal","walk","stone","lawn","soil","cement","slate","tile","brick","concrete","wood"],
	"facade":["plaster","clad","brick","concrete","greybrick"]
}

func _material(name_:String)->ShaderMaterial:
	var mat=ShaderMaterial.new()
	mat.shader=load("res://shaders/"+name_+".gdshader")
	for tex in TEX.get(name_,[]):
		mat.set_shader_parameter(tex,load("res://assets/pbr/"+tex+".jpg"))
	if name_=="plain":mat.set_shader_parameter("apron",load("res://assets/horizon.png"))
	if name_=="paper":
		mat.set_shader_parameter("paper",load("res://assets/posters.png"))
	if name_=="sign":
		mat.set_shader_parameter("lettering",load("res://assets/lettering.png"))
		mat.set_shader_parameter("placenames",load("res://assets/facade_type.png"))
	if name_=="surface":
		mat.set_shader_parameter("grass_n",load("res://assets/pbr/lawn_normal.jpg"))
	if name_=="leaves":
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
	sky.radiance_size=Sky.RADIANCE_SIZE_128
	sky.process_mode=Sky.PROCESS_MODE_INCREMENTAL
	env=Environment.new()
	env.background_mode=Environment.BG_SKY
	env.sky=sky
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_sky_contribution=.15
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode=Environment.TONE_MAPPER_ACES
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
	env.ssao_radius=1.42
	env.ssao_intensity=2.04
	env.ssao_detail=.72
	env.ssao_power=1.48
	env.ssao_light_affect=.27
	env.adjustment_enabled=true
	env.adjustment_saturation=1.005
	env.adjustment_contrast=1.062
	environment_node=WorldEnvironment.new()
	environment_node.environment=env
	add_child(environment_node)
	sun=DirectionalLight3D.new()
	sun.name="Sun"
	add_child(sun)
	sun.shadow_enabled=true
	sun.shadow_bias=.055
	sun.shadow_normal_bias=1.2
	sun.shadow_blur=1.1
	sun.directional_shadow_max_distance=144.
	sun.directional_shadow_blend_splits=true
	sun.directional_shadow_split_1=.094
	sun.directional_shadow_split_2=.256
	sun.directional_shadow_split_3=.53
	sun.light_angular_distance=.31
	for i in 14:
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
	set_time(0.)

func quality(n:int):
	level=clampi(n,0,2)
	env.ssao_enabled=level>=1
	env.glow_enabled=level>=1
	for k in [1,2]:materials[k].set_shader_parameter("caster_limit",[83.,142.,205.][level])
	materials[8].set_shader_parameter("radius",[1008.,1400.,1778.][level])
	sun.directional_shadow_max_distance=[83.,142.,205.][level]
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if level>0 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	get_viewport().msaa_3d=Viewport.MSAA_2X if level>1 else Viewport.MSAA_DISABLED
	get_viewport().screen_space_aa=Viewport.SCREEN_SPACE_AA_FXAA if level<2 else Viewport.SCREEN_SPACE_AA_DISABLED
	get_viewport().scaling_3d_scale=[.76,1.,1.][level]

func set_time(value:float):
	dusk=clampf(value,0.,1.)
	var t=dusk
	var dir=Vector3(.42,.76,.51).normalized().lerp(Vector3(-.84,.125,.36).normalized(),t).normalized()
	sun.look_at_from_position(Vector3.ZERO,-dir,Vector3.UP)
	sun.light_energy=lerpf(1.52,.201,t)
	sun.light_color=Color("fff1d5").lerp(Color("ffad76"),t*t)
	env.ambient_light_color=Color("c8dbef").lerp(Color("90aadc"),t)
	env.ambient_light_energy=lerpf(.492,.36,t)
	env.background_energy_multiplier=lerpf(1.,.84,t)
	env.tonemap_exposure=lerpf(.884,1.076,t)
	env.fog_density=lerpf(.000409,.000746,t)
	env.fog_light_color=Color("90aec5").lerp(Color("617493"),t)
	env.fog_light_energy=lerpf(.77,.54,t)
	env.glow_intensity=lerpf(.30,.67,t)
	sky_mat.set_shader_parameter("blend",t)
	sky_mat.set_shader_parameter("sun",dir)
	for mat in materials:mat.set_shader_parameter("dusk",t)

func update_height(elevation:float):
	var want:float=[83.,142.,205.][level]
	if elevation>17.0 and level>0:
		want=clampf(ceilf((want+elevation*3.75)/32.)*32.,want,890.)
	if absf(want-sun.directional_shadow_max_distance)>1.:
		sun.directional_shadow_max_distance=want
		for k in [1,2]:materials[k].set_shader_parameter("caster_limit",want)

func tick(delta:float):
	var view=get_viewport().get_camera_3d()
	if view!=null:update_height(view.global_position.y)
	signal_time=wrapf(signal_time+delta,0.,26.)
	materials[0].set_shader_parameter("phase",signal_time)
	if absf(target-dusk)>.0001:
		set_time(move_toward(dusk,target,delta*.46))
