extends Node3D

const Ride=preload("res://core/ride.gd")
const Walker=preload("res://core/walker.gd")
# Camera, gaze, lens, vehicle distance, screen-right offset, chassis angle.
# The car and the walker stand on the same sampled pavement as in a save.
const VIEWS=[
	[Vector2(5336.8,-2697.7),-1.152,50.,6.6,2.96,-2.308],
	[Vector2(5342.6,-2731.3),-1.091,49.,6.4,2.95,-2.593],
	[Vector2(5359.8,-2698.6),-1.146,45.,7.4,3.1,-2.229],
	[Vector2(4337.49,-1288.22),1.002,50.,6.4,3.1,-.301],
	[Vector2(2244.,-1586.),1.57,46.,6.8,3.1,-.032],
	[Vector2(5340.22,-2700.68),-1.197,51.,6.7,3.17,-2.53],
	[Vector2(5343.45,-2707.21),-.434,47.,7.15,2.92,-1.839],
	[Vector2(-3068.52,-494.12),-.493,46.,7.1,2.8,-1.89],
	[Vector2(-3070.86,-491.04),-.251,49.,8.53,3.86,-1.87],
	[Vector2(5340.46,-2709.3),-.502,50.,8.43,3.9,-2.274],
	[Vector2(5339.52,-2707.03),-.519,50.,8.6,4.11,-2.35],
	[Vector2(-3070.81,-493.38),-.29,48.,8.46,3.86,-2.086],
	[Vector2(5334.85,-2699.61),-1.398,49.,8.79,4.09,-3.393],
]
const PICK=8
var g
var car
var man
var start:Vector3
var key:=0
var forward:=Vector2.ZERO
var side:=Vector2.ZERO
var focus:=Vector3.ZERO
var elapsed:=.0
var rain:ColorRect
var flash
var lights:=[]
var active:=false
var previous
var anchor:=Vector2.ZERO
var blur:CameraAttributesPractical
var weather:=false

func _light(p:Vector3,hue:String,power:float,reach:float):
	var l:=OmniLight3D.new()
	l.light_energy=power
	l.light_color=Color(hue)
	l.omni_range=reach
	l.shadow_enabled=false
	add_child(l)
	l.position=p
	lights.append(l)

func setup(game):
	g=game
	visible=false
	man=Walker.new()
	add_child(man)
	man.build(g.stream)
	man.model.set_instance_shader_parameter("dye",Color("364753"))
	man.model.set_instance_shader_parameter("tint_amount",.46)
	car=Ride.new()
	car.setup(g.ground,true,g.ground.guide.spawns[1])
	car.set_model("bmw",Color("16232e"))
	car.attach(g.stream,self)
	car.active=true
	car.brake_intensity=.73
	var front:=CanvasLayer.new()
	front.layer=5
	add_child(front)
	rain=ColorRect.new()
	rain.mouse_filter=Control.MOUSE_FILTER_IGNORE
	rain.visible=false
	rain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var mat:=ShaderMaterial.new()
	mat.shader=load("res://shaders/drizzle.gdshader")
	rain.material=mat
	front.add_child(rain)
	blur=CameraAttributesPractical.new()
	blur.dof_blur_far_enabled=true
	blur.dof_blur_far_distance=17.
	blur.dof_blur_far_transition=94.
	blur.dof_blur_amount=.026
	_light(Vector3.ZERO,"ffb570",3.34,6.5)
	_light(Vector3.ZERO,"adcfff",2.45,6.5)
	_light(Vector3.ZERO,"ffc886",4.42,14.)
	_light(Vector3.ZERO,"ffd6b3",2.7,5.1)

func vector(p:Vector2,h:float)->Vector3:
	return Vector3(p.x,g.ground.height(p)+h,p.y)

func weather_on(value:bool):
	weather=value
	var wet:=active or weather
	rain.visible=wet
	rain.material.set_shader_parameter("dose",1. if active else .62)
	g.light.precipitation(1. if active else (.86 if wet else .0))

func set_view(i:=PICK):
	key=i
	active=true
	visible=true
	var t=VIEWS[i]
	anchor=t[0]
	forward=Ride.bearing(t[1])
	side=Ride.side(t[1])
	start=vector(anchor,1.223 if i==8 else 1.356)
	var center:Vector2=anchor+forward*t[3]+side*t[4]
	if i==8:center+=side*1.02+forward*.61
	car.place(center,t[5]+(.218 if i==8 else .0))
	car.active=true
	car.brake_intensity=.83
	car.pose(.96)
	var spot:Vector2=anchor+forward*(t[3]-1.52)+side*(t[4]+.18)
	if i==8:spot=anchor+forward*4.67+side*1.91
	man.position=vector(spot,.009)
	man.rotation.y=PI-t[1]+(.77 if i==8 else .401)
	man.scale=Vector3.ONE*1.044
	focus=start+Vector3(forward.x,.092,forward.y)*27.+Vector3(side.x,.0,side.y)*(.463 if i==8 else .0)
	lights[0].position=vector(spot+forward*1.37+side*1.532,2.52)
	lights[1].position=vector(center-side*2.11-forward*.32,2.4)
	lights[2].position=vector(anchor+forward*19.-side*5.,4.5)
	lights[3].position=vector(spot-forward*1.84-side*1.226,2.42)
	g.stream.request(anchor,Vector2.ZERO,true)
	g.setup_time(.947)
	g.camera.fov=t[2]
	g.camera.near=.116
	g.camera.attributes=blur
	elapsed=.0
	weather_on(weather)
	g.light.materials[1].set_shader_parameter("hero_pool",Vector4(center.x,center.y,car.forward().x,car.forward().y))
	g.title_caption=["城市之星","城市之星","团结路","欧亚路","体育馆","城市之星","中原路","牌坊街","牌坊街","城市之星","城市之星","牌坊街","团结路"][i]
	if g.citylife:g.citylife.clear_area()
	step(.0)

func stop():
	if not active:return
	active=false
	visible=false
	g.camera.attributes=null
	g.light.env.adjustment_saturation=1.117
	g.light.env.adjustment_contrast=1.152
	g.light.materials[1].set_shader_parameter("hero_pool",Vector4(50000.,50000.,0.,1.))
	weather_on(weather)
	g.light.set_time(g.light.target)

func step(dt:float):
	elapsed+=dt
	man.stand(dt,.0,-.394+.126*sin(elapsed*.62),false,.0,.0)
	var e:Environment=g.light.env
	e.fog_density=.00353
	e.fog_light_color=Color("87949f")
	e.fog_light_energy=.83
	e.adjustment_saturation=1.023
	e.adjustment_contrast=1.162
	e.glow_intensity=.91
	e.tonemap_exposure=1.067
	var delta:=Vector3(side.x,.074,side.y)*.151*sin(elapsed*.157)
	g.camera.look_at_from_position(start+delta,focus+delta*.19,Vector3.UP)
	if g.stream.progress()>.84:g.black=move_toward(g.black,0.,dt*1.69)

func switch_view(n:int):
	var views:=[8,9,12,3]
	if not active:return
	if not g.stream.all_ready() and elapsed<.22:return
	g._effect("switch")
	g.black=.861
	set_view(views[posmod(views.find(key)+n,views.size())])
