extends Node3D
const Stream=preload("res://core/world.gd")
const Lighting=preload("res://core/light.gd")
const Ground=preload("res://core/ground.gd")
const Actor=preload("res://core/explorer.gd")
var stream
var light
var camera:Camera3D
var ground
var a
var suffix:="a0"

func look(label:String,at:Vector3,target:Vector3,normal:=false):
	if not normal:
		camera.look_at_from_position(at,target,Vector3.UP)
		camera.fov=42.
	for j in 5:await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im=get_viewport().get_texture().get_image()
	var path=ProjectSettings.globalize_path("res://../work/shots/"+suffix+"_"+label+".jpg")
	print("snapshot ",label," ",im.save_jpg(path,.95)," ",camera.position)

func load_area():
	stream.request(a.p,Vector2.ZERO,true)
	var n=0
	while not stream.all_ready() and n<545:
		stream.upload(16000)
		await get_tree().process_frame
		n+=1

func _ready():
	print("ready")
	light=Lighting.new()
	add_child(light)
	light.setup()
	stream=Stream.new()
	add_child(stream)
	stream.setup(light.materials)
	ground=Ground.new()
	ground.setup()
	camera=Camera3D.new()
	camera.near=.06
	camera.far=2360.
	add_child(camera)
	camera.current=true
	var args:=OS.get_cmdline_user_args()
	if args.size():suffix=args[0]
	a=Actor.new()
	add_child(a)
	a.setup(ground,stream,camera)
	await load_area()
	a.animate(.016,0.)
	var p:Vector3=a.pos3()
	await look("back",p,Vector3.ZERO,true)
	await look("face",p+Vector3(1.66,1.366,-2.43),p+Vector3.UP*.948)
	await look("bag",p+Vector3(-1.96,1.208,1.72),p+Vector3.UP*1.02)
	var b=a.rides[0]
	p=Vector3(b.p.x,.0,b.p.y)
	await look("bike",p+Vector3(-1.49,1.12,2.53),p+Vector3.UP*.687)
	a.interact(0)
	a.animate(.016,0.)
	await look("moto",p,Vector3.ZERO,true)
	await look("rider",p+Vector3(-1.56,1.11,3.37),p+Vector3.UP*.861)
	a.teleport(7)
	await load_area()
	a.animate(.016,0.)
	b=a.rides[1]
	p=Vector3(b.p.x,.0,b.p.y)
	await look("car",p+Vector3(3.52,1.29,3.29),p+Vector3.UP*.702)
	await look("rear",p+Vector3(-3.,1.46,3.566),p+Vector3.UP*.634)
	var local:Transform3D=b.root.transform*b.pivot.transform
	var on_foot:=local*Vector3(1.52,.01,-.24)
	a.p=Vector2(on_foot.x,on_foot.z)
	a.y=on_foot.y
	a.lock_action=.0
	a.interact(1)
	for k in 69:
		a.step(1./60.,Vector2.ZERO,false,false,false)
		a.animate(1./60.,.0)
		if k in [5,18,29,37,47,61]:
			await look("board"+str(k),local*Vector3(3.61,1.42,-1.88),local*Vector3(.31,.931,.0))
	a.first_person=true
	a.animate(.016,.0)
	await look("cab",p,Vector3.ZERO,true)
	a.first_person=false
	a.animate(.016,.0)
	await look("driver",local*Vector3(1.64,1.72,3.679),local*Vector3(.23,.977,.28))
	a.animate(.016,.0)
	await look("wheel",p,Vector3.ZERO,true)
	a.teleport(10)
	await load_area()
	a.p=Ground.shore(83.,8.)
	a.y=Ground.WATER-1.343
	for j in 47:
		a.step(.016,Vector2(.0,1.),false,false,false)
		a.animate(.016,0.)
	await look("swim",p,Vector3.ZERO,true)
	await look("float",a.pos3()+Vector3(-2.,2.76,1.62),a.pos3()+Vector3.UP*1.22)
	get_tree().quit()

