extends Node3D
const Stream=preload("res://core/world.gd")
const Lighting=preload("res://core/light.gd")
var stream
var light
var camera:Camera3D
var begin:=0
var locations=[
	["xing_cross",Vector3(5708.,2.422,-151.23),Vector3(5691.,4.216,-138.)],
	["xing_high",Vector3(5670.,29.8,-119.),Vector3(5706.,.15,-151.)],
	["xing_walk",Vector3(5685.,1.814,-138.661),Vector3(5675.,2.165,-137.)],
	["xing_v",Vector3(5732.,1.781,-167.),Vector3(5730.,2.434,-246.)],
	["xing_rail",Vector3(5651.,1.778,-167.),Vector3(5696.,1.965,-151.722)],
	["xing_tea",Vector3(5695.,1.8,-168.433),Vector3(5664.,3.72,-175.391)],
	["xing_east",Vector3(5747.,1.738,-132.4),Vector3(5800.,3.51,-120.82)],
	["courtline",Vector3(2064.,1.83,-1376.),Vector3(2071.3,1.727,-1392.)],
	["grove",Vector3(2410.,6.66,-1190.),Vector3(2380.,3.,-1158.)],
	["courtair",Vector3(2307.,202.,-1280.),Vector3(2306.,1.,-1279.4)],
	["arenaeast",Vector3(2360.,1.9,-1446.),Vector3(2234.,13.22,-1417.)],
	["terraces",Vector3(2294.13,1.89,-1435.),Vector3(2271.5,1.548,-1365.)],
	["flycourts",Vector3(2120.,52.,-1298.),Vector3(2179.,1.21,-1250.)],
	["rose",Vector3(2411.,379.,-1108.),Vector3(2411.2,0.,-1111.)],
	["sports",Vector3(2281.,283.,-1309.),Vector3(2280.,0.,-1313.)],
	["footarena",Vector3(2240.,1.72,-1498.7),Vector3(2235.,11.,-1411.)],
	["broad",Vector3(2243.,4.25,-1522.6),Vector3(2232.,10.,-1411.)],
	["lakepark",Vector3(-518.62,1.84,-365.3),Vector3(-523.6,1.044,-344.7)],
	["gatefront",Vector3(-2672.31,1.88,-892.92),Vector3(-2697.,8.01,-904.1)],
	["gatecross",Vector3(-2677.32,1.88,-893.43),Vector3(-2694.,1.58,-897.22)],
	["gateview",Vector3(-2667.16,2.41,-897.82),Vector3(-2697.,8.96,-904.08)],
	["gatewalk",Vector3(-2677.83,1.73,-894.86),Vector3(-2697.2,5.25,-899.27)],
	["gatearch",Vector3(-2691.63,2.75,-900.737),Vector3(-2708.,1.75,-904.261)],
	["gatehigh",Vector3(-2666.12,22.89,-876.6),Vector3(-2696.86,6.49,-903.)],
	["lakestep",Vector3(-515.67,1.72,-359.66),Vector3(-526.,1.06,-333.)],
	["laketown",Vector3(-565.,9.,-378.),Vector3(-502.,1.1,-347.)],
	["wenhua",Vector3(5690.,1.747,-137.),Vector3(5627.,4.56,-142.89)],
	["yongxing",Vector3(5690.,1.747,-137.),Vector3(5687.,6.1,-74.)],
	["eastgate",Vector3(-2644.,1.72,-891.),Vector3(-2708.,6.2,-907.)],
	["lowtown",Vector3(-3082.,34.1,-595.),Vector3(-3023.,4.9,-698.4)],
	["stads",Vector3(2220.,193.,-1414.),Vector3(2220.2,0.,-1417.)],
	["entrance",Vector3(-3068.52,1.73,-500.45),Vector3(-3059.,4.87,-536.)],
	["shops",Vector3(-3060.27,1.73,-532.03),Vector3(-3065.84,2.83,-540.53)],
	["nightmarket",Vector3(-3125.6,1.73,-518.89),Vector3(-3132.1,1.62,-524.46)],
	["stove",Vector3(-3132.12,1.674,-521.328),Vector3(-3131.52,1.421,-523.845)],
	["alley",Vector3(-3060.1,1.71,-568.43),Vector3(-3081.21,2.1,-574.94)],
	["alley2",Vector3(-3084.14,1.75,-570.78),Vector3(-3090.3,2.2,-546.99)],
	["moat",Vector3(-3025.95,1.78,-663.),Vector3(-3018.08,2.27,-686.)],
	["arch",Vector3(-3069.,1.74,-495.),Vector3(-3056.,3.65,-550.)],
	["street",Vector3(-3052.,1.74,-557.),Vector3(-3044.,2.3,-592.)],
	["market",Vector3(-3118.,1.8,-512.),Vector3(-3064.,2.35,-497.)],
	["tower",Vector3(-2994.,1.72,-1102.),Vector3(-2993.,13.4,-1140.)],
	["new",Vector3(4242.,2.3,36.),Vector3(4289.,3.5,17.)],
	["ouya",Vector3(2996.,2.55,-1497.),Vector3(3234.,5.5,-1465.)],
	["skyline",Vector3(4200.,127.,470.),Vector3(4100.,26.,-296.)],
	["span",Vector3(-404.,6.,-1441.),Vector3(-310.,4.5,-1546.)],
	["pavilion",Vector3(3696.61,1.872,1589.45),Vector3(3651.2,1.97,1581.)],
	["greenway",Vector3(3709.92,1.73,1577.385),Vector3(3718.2,.41,1612.56)],
	["onwater",Vector3(3692.1,.517,1617.6),Vector3(3702.2,.9,1580.88)],
	["garden",Vector3(4270.5,2.38,28.97),Vector3(4155.,3.94,-57.34)],
	["bank",Vector3(3700.,2.,1586.),Vector3(3735.,.15,1618.)],
	["arena",Vector3(2258.,7.,-1548.),Vector3(2234.,9.,-1414.)],
	["city",Vector3(-3296.,122.,-320.),Vector3(-2979.,17.,-810.)],
	["square",Vector3(4098.,1.8,49.),Vector3(4050.,6.,-80.)],
	["avenue",Vector3(4278.3,2.8,31.2),Vector3(4375.,3.,46.)],
	["read",Vector3(4268.7,1.82,32.9),Vector3(4285.11,5.84,54.79)],
	["mall",Vector3(4340.5,1.71,15.23),Vector3(4359.3,3.19,6.65)],
	["junction",Vector3(4212.26,37.11,58.78),Vector3(4264.72,0.,23.01)],
	["east_detail",Vector3(4304.,1.8,31.),Vector3(4293.,3.,45.)],
	["north",Vector3(-2943.,1.75,-965.),Vector3(-2959.,3.2,-912.)],
	["lake",Vector3(-1098.,4.,-378.),Vector3(-1041.,1.,-281.)]
]
func _ready():
	print("START ",RenderingServer.get_video_adapter_name())
	begin=Time.get_ticks_msec()
	light=Lighting.new()
	add_child(light)
	light.setup()
	stream=Stream.new()
	add_child(stream)
	stream.setup(light.materials)
	camera=Camera3D.new()
	camera.near=.079
	camera.far=2480.
	camera.fov=62.
	add_child(camera)
	camera.current=true
	var args:=OS.get_cmdline_user_args()
	var suffix: String=args[0] if args.size()>0 else "s0"
	var filter:String=args[1] if args.size()>1 else "arch,street,new"
	var env:float=float(args[2]) if args.size()>2 else 0.
	var output_path=ProjectSettings.globalize_path("res://../work/shots")
	DirAccess.make_dir_recursive_absolute(output_path)
	light.target=env
	light.set_time(env)
	var count:=0
	for point in locations:
		if filter!="all" and not point[0] in filter.split(","):continue
		var p:Vector3=point[1]
		camera.look_at_from_position(p,point[2],Vector3.UP)
		stream.request(Vector2(p.x,p.z),Vector2.ZERO,true)
		var last=Time.get_ticks_msec()
		var frames=0
		while not stream.all_ready() and frames<1200:
			stream.upload(18000)
			await get_tree().process_frame
			frames+=1
		print(point[0]," ready ",stream.placed.size()," / ",stream.wanted.size()," after ",Time.get_ticks_msec()-last," ms")
		for j in 16:await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im=get_viewport().get_texture().get_image()
		var path=output_path.path_join(suffix+"_"+str(point[0])+".jpg")
		print("SAVE ",path," ",im.save_jpg(path,.947)," draw=",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," prim=",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)," vram=",Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576.)
		count+=1
	print("DONE ",count," shots, total ms ",Time.get_ticks_msec()-begin)
	get_tree().quit()
