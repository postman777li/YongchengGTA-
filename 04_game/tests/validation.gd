extends Node
# Self-contained QA for an exported game. Always uses a separate user://QA_01
# profile. All motion during the timed run comes from the ordinary vehicle input.
const Ground=preload("res://core/ground.gd")
const Ride=preload("res://core/ride.gd")
const Storage=preload("res://core/storage.gd")
var game
var film
var fast:=false
var benchmark:=false
var waiting:=false
var frames:=0
var label:="verify"
var dir:=""
var errors:=[]
var passed:=[]
var actions:=Vector2.ZERO
var brake:=false
var sport:=false
var overhead:=0
var ticking:=false
var clock0:=0
var travel_deltas:=PackedFloat32Array()
var measured:=PackedFloat32Array()
var city_samples:=[]
var time_max:=[]
var record:=false
var duration:=900.
var highest_memory:=0.
var highest_video:=0.
var peak_draw:=0
var count_crash:=0
var near_goal:=false
var start_driver:=false
var speed_total:=.0
var transitions:=[]
var scenes=0
var headless:=false
var elapsed_real:=0.
var record_start:=0
var step0:=false
var press_at:=-1.
var auto_capture:=false
var capture_state:=0
var last_capture:=.0
var saved_count:=0
var args:=PackedStringArray()
var rolling:=false
var partial_time:=0.
var trace_headroom:=INF
var running_route:=""
var scenario:="east"
var quality_index:=1
var samples_fast:=[]
var cpu_game_us:=0
var cpu_physics_us:=0
var last_sample:=-1.
var max_steer:=.0
var max_observed_speed:=.0
var market_progress:=.0
var last_traffic:=0.
var diag:=false
var primary:="east"

func setup(root):
	game=root
	args=game.qa_args
	benchmark="--bench" in args
	auto_capture="--screens" in args
	headless=DisplayServer.get_name()=="headless"
	for a in args:
		if a.begins_with("id="):label=a.substr(3).validate_filename()
		if a.begins_with("seconds="):duration=clampf(float(a.substr(8)),15.,1900.)
		if a.begins_with("scenario="):scenario=a.substr(9)
		if a.begins_with("quality="):quality_index=clampi(int(a.substr(8)),0,2)
	diag="--trace" in args
	dir=game.store.root_path.path_join(label)
	DirAccess.make_dir_recursive_absolute(dir)
	print("验证独立目录 ",dir)
	clock0=Time.get_ticks_usec()

func check(ok:bool,description:String):
	if not ok:
		print("TEST FAILED  ",description)
		errors.append(description)
	else:
		print("TEST OK  ",description)
		passed.append(description)

func tick(dt:float):
	frames+=1
	var now:=Time.get_ticks_usec()
	var micro:=now-clock0
	clock0=now
	if benchmark and record:
		elapsed_real=float(now-record_start)*.000001
		travel_deltas.append(micro*.001)
		if diag and (elapsed_real-last_sample>.16 or micro>29000):
			last_sample=elapsed_real
			var a=game.actor
			var w=game.river_view
			samples_fast.append([elapsed_real,a.p.x,a.p.y,a.current_speed,micro*.001,cpu_game_us*.001,cpu_physics_us*.001,
				Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),
				w!=null and w.enabled,game.stream.placed.size(),game.citylife.active.size(),game.nav.progress,
				game.ground.obstacles_at(a.p).size()/8])
		cpu_game_us=0
		cpu_physics_us=0
		if micro>56000:
			var item=[snappedf(micro*.001,.01),game.actor.p.x,game.actor.p.y,elapsed_real]
			time_max.append(item)
		if frames%50==0:
			highest_memory=maxf(highest_memory,OS.get_static_memory_usage()/1048576.)
			highest_video=maxf(highest_video,Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576.)
			peak_draw=maxi(peak_draw,int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)))
			trace_headroom=minf(trace_headroom,game.stream.progress())
		if elapsed_real>=duration:
			record=false
			report_bench()
			return
		if elapsed_real>30.*(city_samples.size()+1):
			print("BENCH ",snappedf(elapsed_real,.1)," s ",game.actor.p," progress ",game.pilot.last_mark," speed ",game.actor.current_speed," fps ",Engine.get_frames_per_second())
			city_samples.append([elapsed_real,game.actor.p.x,game.actor.p.y,game.actor.active,game.actor.current_speed,Engine.get_frames_per_second(),game.stream.progress()])
	if film:film.tick()
	if not waiting and game.state=="title":
		waiting=true
		if "--profile-case" in args:profile_case()
		elif benchmark:run_bench()
		elif "--motion" in args and auto_capture and not headless:
			film=preload("res://tests/film.gd").new()
			film.run(self)
		elif "--finish2" in args:final_walk()
		elif "--avenue" in args:avenue_views()
		elif "--drive2" in args:street_tests()
		elif "--muse" in args:menu_views()
		elif "--night" in args:bank_round()
		elif "--sights" in args:visit_sights()
		elif "--outings" in args:outing_tests()
		elif "--course" in args:course()
		elif "--pairs" in args:pairs()
		elif auto_capture:stills()
		else:verify()

func control(dt:float)->Array:
	if record and game.actor.active>=0:
		var car=game.actor.rides[game.actor.active]
		if car.crashed:count_crash+=1
		speed_total+=absf(car.velocity)*dt
		max_steer=maxf(max_steer,absf(car.steer))
		max_observed_speed=maxf(max_observed_speed,absf(car.velocity))
		if scenario=="market":market_progress=game.nav.progress
		if (not game.pilot.active or game.pilot.stopped_at_end) and not near_goal:
			near_goal=true
			var prev=running_route
			if not game.pilot.stopped_at_end:
				errors.append("辅助驾驶未按计划抵达 "+prev+" "+str(game.actor.p))
				record=false
				report_bench()
				return [Vector2.ZERO,true,false]
			if scenario!="east":
				errors.append("专项路线长度不足，提前结束 "+scenario)
				record=false
				report_bench()
				return [Vector2.ZERO,true,false]
			stage_drive("home" if prev=="east" else "east")
			near_goal=false
	return [actions,brake,sport]

func hold(n:int):
	for j in n:await get_tree().process_frame

func sim(n:int):
	for j in n:await get_tree().physics_frame

func shot(name0:String):
	await hold(6)
	if not headless:
		await RenderingServer.frame_post_draw
		var image=get_viewport().get_texture().get_image()
		var result=image.save_jpg(dir.path_join(name0+".jpg"),.956)
		print("CAM ",name0," code ",result," at ",game.camera.position,"  fps ",Engine.get_frames_per_second(),"  draws ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		if result==OK:saved_count+=1

func wait_play():
	var n:=0
	while game.state!="play" and n<680:
		await get_tree().process_frame
		n+=1
	await hold(8)

func press(k:int):
	var e=InputEventKey.new()
	e.keycode=k
	e.physical_keycode=k
	e.pressed=true
	game._input(e)
	e.pressed=false
	game._input(e)

func check_spots():
	for i in game.nav.points.size():
		var item=game.nav.points[i]
		var p=Vector2(item.spawn[0],item.spawn[1])
		check(game.ground.clear(p,.34),"地点 "+item.name+" 行人出生空间")
	for v in game.actor.rides:
		check(game.ground.vehicle_clear(v.spawn,Ride.bearing(v.start_yaw),v.car),"车辆停放 "+str(v.spawn))

func verify():
	var ui=game.ui
	await hold(35)
	game.black=.0
	var a=game.actor
	var g=game.ground
	var n=game.nav
	await shot("01_title")
	check(game.ui.active_list.size()>2,"首页的键鼠菜单")
	check(game.stream.data_errors==0 and game.stream.warnings.is_empty(),"模型解压与实例资源")
	game.game_action("settings")
	await shot("02_options")
	game.game_action("quality_prev")
	game.game_action("volume_prev")
	game.game_action("volume_next")
	game.game_action("quality_next")
	game.game_action("back")
	game.game_action("choose")
	await shot("03_map")
	game.game_action("spot0")
	game.game_action("travel")
	await wait_play()
	await hold(13)
	game.black=.0
	check(game.state=="play","从地图开始")
	check_spots()
	await shot("04_start")
	actions=Vector2(0.,1.)
	var first:Vector2=a.p
	await sim(57)
	press(KEY_SPACE)
	await sim(18)
	check(a.y>g.height(a.p)+.27 and a.p.distance_to(first)>1.7,"步行和跳跃")
	await shot("05_air")
	await sim(47)
	actions=Vector2.ZERO
	check(a.on_ground,"落地")
	press(KEY_C)
	await hold(6)
	check(a.first_person,"第一人称")
	press(KEY_C)
	press(KEY_N)
	await sim(145)
	await shot("06_dusk")
	press(KEY_N)
	press(KEY_M)
	check(game.state=="map","按 M 打开方向图")
	game.game_action("spot7")
	game.game_action("navigate")
	check(n.path.size()>2,"跨区导航")
	await shot("07_guide")
	press(KEY_M)
	game.game_action("all")
	await shot("08_route")
	game.game_action("home")
	ui.zoom_level=8
	await shot("08_close")
	check(ui.detail_atlas.active and ui.detail_atlas.used>0,"近看街区轮廓")
	ui.zoom_level=11
	await shot("08_detail")
	var tested:=false
	for entry in ui.boxes:
		if not str(entry[1]).begins_with("note_"):continue
		ui.move_pointer(entry[0].get_center())
		await shot("08_note")
		game.game_action(str(entry[1]))
		tested=game.nav.target==-2 and game.state=="play" and game.nav.on_foot_path
		press(KEY_M)
		break
	check(tested,"点击地图上的见闻印章，生成步行路径")
	ui.zoom_level=4
	game.game_action("spot0")
	game.game_action("travel")
	await wait_play()
	a.p=a.free_point(a.rides[0].p+Vector2(.42,-1.25))
	a.y=g.height(a.p)
	a.face=deg_to_rad(-74.)
	a.view=a.face
	a.cam_ready=false
	await hold(12)
	check(a.closest()==0,"靠近摩托车可上车")
	press(KEY_F)
	await sim(23)
	check(a.active==0,"骑上摩托")
	await shot("09_moto")
	actions=Vector2(0.,1.)
	await sim(32)
	actions=Vector2(.7,1.)
	await sim(16)
	check(a.current_speed>2. and absf(a.rides[0].lean)>.015,"摩托加速转向与压弯")
	actions=Vector2.ZERO
	brake=true
	await sim(45)
	brake=false
	press(KEY_F)
	check(a.active==-1,"紧急停车后下车")
	press(KEY_M)
	game.game_action("spot7")
	game.game_action("travel")
	await wait_play()
	await shot("10_east")
	var car=a.rides[1]
	a.p=a.free_point(car.p+Vector2(.0,1.99))
	a.y=g.height(a.p)
	a.view=car.yaw
	a.face=a.view
	a.lock_action=.0
	press(KEY_F)
	await sim(30)
	check(a.active==1,"上轿车")
	actions=Vector2(.0,1.)
	await sim(112)
	actions=Vector2.ZERO
	check(a.current_speed>5.,"轿车驱动")
	await shot("11_drive")
	brake=true
	await sim(66)
	brake=false
	check(a.current_speed<.2,"轿车制动")
	actions=Vector2(.0,-1.)
	await sim(38)
	check(car.velocity<-.2,"倒车")
	actions=Vector2.ZERO
	brake=true
	await sim(32)
	brake=false
	press(KEY_F5)
	var memory=Storage.new()
	memory.setup("QA_01")
	check(not memory.snapshot.is_empty() and memory.snapshot.game.active==1,"保存当前载具")
	var last_position:Vector2=a.p
	press(KEY_ESCAPE)
	check(game.state=="pause","暂停菜单")
	await shot("12_pause")
	game.game_action("title")
	await hold(5)
	game.game_action("start")
	await wait_play()
	check(a.active==1 and a.p.distance_to(last_position)<.04,"退出到首页后读取存档")
	press(KEY_F)
	check(a.active<0,"靠边安全下车")
	press(KEY_M)
	game.game_action("spot10")
	game.game_action("travel")
	await wait_play()
	await shot("13_beach")
	for i in [39.,93.]:
		a.p=Ground.shore(i,-7.9)
		a.y=g.height(a.p)
		a.view=Ride.heading(Ground.NORMAL)
		a.cam_ready=false
		actions=Vector2(.0,1.)
		sport=true
		await sim(304)
		check(a.swimming,"走下沙滩进入游泳 "+str(i))
		if i==39.:await shot("14_swim")
		actions=Vector2(.0,-1.)
		await sim(396)
		check(not a.swimming and a.wet<.03 and a.on_ground,"上岸 "+str(i))
		sport=false
		actions=Vector2.ZERO
	a.p=Ground.shore(72.,10.)
	a.swimming=true
	a.recover()
	check(not a.swimming and a.y>-.2,"一键回岸")
	press(KEY_P)
	await hold(10)
	check(game.state=="photo","拍照模式")
	if not headless:
		var old:int=game.photo_count
		press(KEY_SPACE)
		await hold(10)
		check(game.photo_count==old+1,"写入相册")
	press(KEY_P)
	press(KEY_F1)
	await shot("15_help")
	game.game_action("back")
	await sim(4)
	check(game.stream.data_errors==0 and game.stream.warnings.is_empty(),"移动后的资源完整")
	check(absf(a.swum)>9.,"累计游泳距离")
	await book_tests()
	save_report({"passed":passed,"failures":errors,"camera_count":saved_count,"chunks":game.stream.loaded_cells,"gpu":RenderingServer.get_video_adapter_name(),"version":ProjectSettings.get_setting("application/config/version")})
	game.manual_save(false)
	print("验证结束  OK ",passed.size(),"  ERROR ",errors.size())
	game.audio0.shutdown()
	await hold(21)
	get_tree().quit(0 if errors.is_empty() else 2)

func save_report(data:Dictionary):
	var fd=FileAccess.open(dir.path_join("results.json"),FileAccess.WRITE)
	fd.store_string(JSON.stringify(data,"\t"))
	fd.close()

func stage_drive(key:String):
	var a=game.actor
	var v=a.rides[0]
	game.nav.cancel()
	game.nav.trail(key)
	var p:Vector2=game.nav.path[0]
	if key=="east":
		v.place(v.spawn,v.start_yaw)
		v.active=true
		a.p=p
		a.active=0
		a.y=v.vertical
		a.face=v.yaw
		a.view=v.yaw
		a.tilt=.157
		a.cam_ready=false
		a.first_person=false
	else:
		# After pulling up in Dongfang the motorcycle merges into its
		# return journey by the same continuous eastbound carriageway.
		var pts:PackedVector2Array=game.nav.path.duplicate()
		pts[0]=v.p
		pts[1]=v.p.lerp(pts[2],.46)
		game.nav.set_polyline(pts)
		p=v.p
	running_route=key
	game.nav.show_way=true
	game.nav.target=7 if key=="east" else 0
	game.nav.point=game.nav.path[game.nav.path.size()-1]
	game.nav.destination="联络路巡检"
	game.nav.just_selected=true
	game.nav.keep_driving=true
	game.pilot.begin(game.nav,v)
	game.pilot.use_signals=true
	game.pilot.cruise_speed=23.85
	transitions.append([key,elapsed_real,p.x,p.y])
	if key=="east":game.stream.request(a.p,Vector2.ZERO,true)
	print("起点 ",key,p)

func night_market_path()->PackedVector2Array:
	# Public roadway only. Repeated slow left U-turns remain inside the
	# 10.2 m carriageway, either side of the market stalls on the pavement.
	var mid:=Vector2(-3133.1,-515.71)
	var u:=Vector2(284.,72.354).normalized()
	var v:=Vector2(-u.y,u.x)
	var pts:=PackedVector2Array()
	for lap in 8:
		for s in [-1.,1.]:
			var turn:Vector2=mid+s*38.*u
			pts.append(mid+s*v*3.35)
			for j in 17:
				var angle:=PI*j/16.
				pts.append(turn+s*3.35*(v*cos(angle)+u*sin(angle)))
	pts.append(mid-v*3.35-u*26.)
	return pts

func test_window():
	var a=game.actor
	var v=a.rides[0]
	var nav=game.nav
	nav.cancel()
	var along:=.0
	var aim:=7
	primary="home" if "--west" in args else "east"
	if scenario=="market":
		aim=2
		primary="market"
		nav.arc_key="market"
		nav.path_vehicle=true
		nav.set_polyline(night_market_path())
	else:
		nav.trail(primary)
		if primary=="home":aim=0
		if scenario=="bridge":along=7300. if primary=="home" else 3510.
		if scenario=="newtown":along=3300. if primary=="home" else 7550.
	var p:Vector2=nav.fetch(along)
	var dir:Vector2=p.direction_to(nav.fetch(along+1.8))
	v.place(p,Ride.heading(dir))
	v.active=true
	a.p=p
	a.active=0
	a.y=v.vertical
	a.face=v.yaw
	a.view=v.yaw
	a.tilt=.157
	a.cam_ready=false
	a.first_person=false
	game.citylife.clear_area()
	game.ground.prefetch(p)
	game.stream.request(p,Vector2.ZERO,true)
	running_route=primary
	nav.show_way=true
	nav.target=-1
	nav.point=nav.path[-1]
	nav.destination="夜市路段" if primary=="market" else "行程测试"
	nav.just_selected=true
	nav.keep_driving=true
	nav.progress=nav.snap(v.p,true)
	transitions.append([primary,elapsed_real,p.x,p.y])
	while not game.stream.all_ready():await hold(1)
	await hold(25)
	nav.target=aim
	game.pilot.begin(nav,v)
	game.pilot.use_signals=false
	game.pilot.cruise_speed=7.1 if scenario=="market" else 23.85

func run_bench():
	game.store.config.quality=quality_index
	game.store.config.traffic=not "--quiet-road" in args
	game.store.config.crowd=not "--quiet-foot" in args
	game.store.config.show_fps=false
	game.apply_settings()
	Engine.max_fps=0 if "--uncapped" in args else 60
	game.begin_play({"market":2,"bridge":5,"newtown":6}.get(scenario,0),false)
	await wait_play()
	game.setup_time(1. if "--dusk" in args or scenario=="market" else .0)
	if "--no-mirror" in args:
		game.river_view.plane.render_target_update_mode=SubViewport.UPDATE_DISABLED
		game.river_view=null
	if "--no-ui" in args:game.ui.visible=false
	if scenario=="east":
		stage_drive("east")
		await hold(83)
	else:
		await test_window()
	ticking=true
	cpu_game_us=0
	cpu_physics_us=0
	record_start=Time.get_ticks_usec()
	record=true
	print("START BENCH duration ",duration)

func report_bench():
	var t:=travel_deltas
	t.sort()
	var n:=t.size()
	time_max.sort_custom(func(a,b):return a[0]>b[0])
	var data={"seconds":elapsed_real,"frames":n,"fps":n/elapsed_real,"resolution":[get_viewport().size.x,get_viewport().size.y],
		"frame_ms":{"p50":t[int(n*.5)],"p95":t[int(n*.95)],"p99":t[int(n*.99)],"p999":t[int(n*.999)],"max":t[n-1]},
		"above33ms":n-t.bsearch(33.334),"above50ms":n-t.bsearch(50.),"above100ms":n-t.bsearch(100.),"peaks":time_max.slice(0,18),
		"gpu":RenderingServer.get_video_adapter_name(),"vram_mib":highest_video,"engine_memory_mib":highest_memory,"peak_draws":peak_draw,
		"samples":city_samples,"metres":speed_total,"transitions":transitions,"collisions":count_crash,"min_loaded_fraction":trace_headroom,
		"max_upload_ms":game.stream.max_attach_ms,"cells":game.stream.loaded_cells,"injuries":errors,"traffic":game.store.config.traffic,"renderer":RenderingServer.get_current_rendering_method()}
	data.merge({"scenario":scenario,"direction":primary,"quality":quality_index,"lighting":"dusk" if game.light.dusk>.5 else "day",
		"max_steer":max_steer,"max_speed":max_observed_speed,"market_progress":market_progress,"final_pos":[game.actor.p.x,game.actor.p.y]})
	if diag:
		data["trace_columns"]=["s","x","z","speed","frame_ms","cpu_game_ms","cpu_physics_ms","draws","primitives","mirror","cells","life","progress","local_segments"]
		data["trace"]=samples_fast
	save_report(data)
	print("BENCH COMPLETE ",data.frame_ms," fps ",data.fps," errors ",errors," contacts ",count_crash," metres ",speed_total)
	game.audio0.shutdown()
	await hold(8)
	get_tree().quit()

func stills():
	await hold(100)
	await shot("title")
	for i in game.nav.points.size():
		game.begin_play(i,false)
		await wait_play()
		game.setup_time(1. if i==2 else .0)
		await hold(70)
		await shot("place"+str(i))
	print("STILLS ",saved_count)
	game.audio0.shutdown()
	await hold(5)
	get_tree().quit()


# Accelerated playthrough. The recording uses the ordinary save and movement
# code. Only the initial foot placement beside the parked vehicle is staged.
func course():
	var a=game.actor
	var g=game.ground
	var n=game.nav
	var l=game.citylife
	var roads:=[]
	game.store.config.quality=1
	game.store.config.traffic=true
	game.store.config.crowd=true
	game.apply_settings()
	game.begin_play(0,false)
	await wait_play()
	await sim(254)
	var before:int=l.active.size()
	check(l.activity[0]>0 and l.activity[2]>0 and l.metres>36.,"老城行人、车流和位移")
	check(l.activity[3]>0,"老城夜市摊主")
	game.toggle_option("crowd")
	await sim(49)
	check(l.activity[2]==0 and l.activity[3]==0 and l.activity[0]>0,"人群开关")
	game.toggle_option("crowd")
	game.toggle_option("traffic")
	await sim(49)
	check(l.activity[2]>0 and l.activity[0]==0,"交通开关")
	game.toggle_option("traffic")
	var start_at:int=0
	if "--east-town" in args:
		start_at=1
		game.begin_play(7,false)
		await wait_play()
	var initial:Vector2=a.rides[start_at].p+Vector2(.51,-1.25 if start_at==0 else 1.78)
	a.p=a.free_point(initial)
	a.y=g.height(a.p)
	a.view=a.rides[start_at].yaw
	a.face=a.view
	a.cam_ready=false
	await sim(35)
	press(KEY_F)
	await sim(26)
	check(a.active==start_at,"从默认停车位上车")
	var schedule=["east","loop","home"] if start_at==0 else ["loop","home"]
	if "--swim-trip" in args:schedule=["waterfront"]
	if "--twin-trip" in args:schedule=["twinride"]
	if "--south-trip" in args:schedule=["southride"]
	if "--tower-trip" in args:schedule=["tower"]
	for k in schedule:
		if k=="loop":game.game_action("loop")
		var route_goals={"tower":1,"waterfront":10,"home":0,"twinride":12,"southride":13}
		if k in route_goals:n.place_target(route_goals[k],a.p,true)
		press(KEY_T)
		check(game.pilot.active and n.arc_key==k,"从日常玩法启动辅助驾驶 "+k+" key="+n.arc_key)
		if not game.pilot.active:break
		var t0:float=game.elapsed
		var start_d:float=a.driven+a.ridden
		var longest:=.0
		var brake_time:=.0
		var stop_count:=0
		var too_close:=0
		var contacts:=0
		var checkpoint:=false
		var log_next:=50.
		var idle_at:=Vector2.ZERO
		var samples:=[]
		var ticks:=0
		var vmax:=.0
		var max_count:=0
		while game.pilot.active and game.elapsed-t0<1660.:
			await get_tree().physics_frame
			var v=a.rides[a.active]
			if v.crashed:contacts+=1
			if v.idle>longest:
				longest=v.idle
				idle_at=a.p
			if longest>50.:
				print("STALLED ",k," ",a.p," gap ",l.front_gap(v)," signal ",game.pilot.nearest_signal)
				for aa in l.active:
					if aa.pos.distance_to(a.p)<24.:print(" nearby ",aa.kind," at ",aa.pos," v ",aa.speed," idle ",aa.idle," goal ",aa.goal," red ",aa.red)
				break
			var s:float=game.elapsed-t0
			if game.pilot.detected_red and v.velocity<.2:brake_time+=1./60.
			vmax=maxf(vmax,a.current_speed)
			if ticks%6==0:
				max_count=maxi(max_count,l.active.size())
				for aa in l.active:
					if aa.kind!=0:continue
					if aa.opacity<.53 and aa.pos.distance_squared_to(a.p)<8.:too_close+=1
			if s>=log_next:
				var entry=[snappedf(s,.1),a.p.x,a.p.y,game.pilot.last_mark,v.velocity,longest,contacts,l.activity.duplicate()]
				print("COURSE ",k," ",entry)
				samples.append(entry)
				log_next+=50.
			if s>52. and not checkpoint:
				checkpoint=true
				press(KEY_F5)
				var saved=Storage.new()
				saved.setup("QA_01")
				var nav2=game.Navigation.new()
				nav2.build(g)
				nav2.restore(saved.snapshot.guide,a)
				check(nav2.arc_key==k and absf(nav2.progress-n.progress)<2.,"途中读取推荐路线与进度 "+k)
			ticks+=1
		var ok:bool=game.pilot.stopped_at_end and contacts==0 and not game.pilot.active
		check(ok,"连续行驶到停车点 "+k)
		var row={"name":k,"completed":ok,"seconds":game.elapsed-t0,"distance":a.driven+a.ridden-start_d,"top_speed":vmax,"idle":longest,"idle_at":[idle_at.x,idle_at.y],"nearby_yields":too_close,"signal_seconds":brake_time,"max_actors":max_count,"contacts":contacts,"samples":samples,"deviation":game.pilot.deviation}
		print("LEG END ",k," ",a.p," seconds ",row.seconds," m ",row.distance," idle ",longest," red ",brake_time," yields ",too_close)
		roads.append(row)
		if not ok:break
		await sim(14)
		if k in ["twinride","southride"]:
			press(KEY_F)
			await sim(30)
			check(a.active<0,"靠近新城广场时安全下车 "+k)
			var end_goal:int=route_goals[k]
			var entry_id:String=n.ENTRIES[end_goal]
			if not n.on_foot_path:
				n.place_target(end_goal,a.p,false)
				await sim(4)
			var reached_walk:bool=n.on_foot_path
			var feet:PackedVector2Array=n.path.duplicate()
			row["walk_m"]=n.total
			print("WALK ARRIVAL ",entry_id," ",a.p," ",n.on_foot_path," ",n.total,"m ",feet.size())
			var reached_event:=false
			if reached_walk and await walk_path(feet,.359):
				await sim(28)
				if game.event_id>=0 and g.guide.event[game.event_id][0]==entry_id:
					press(KEY_Q)
					await sim(17)
					reached_event=game.encounters.has(entry_id)
			row["walk_success"]=reached_event
			check(reached_event,"下车按步行引导抵达广场并收录见闻 "+k)
		if k=="east":
			press(KEY_F)
			await sim(29)
			check(a.active<0 and a.p.distance_to(a.rides[1].p)<12.,"东城换乘距离")
			# Walk to the passenger side by normal input.
			a.view=Ride.heading(a.rides[1].p-a.p)
			actions=Vector2(.0,1.)
			var steps:=0
			while a.closest()!=1 and steps<410:
				await get_tree().physics_frame
				steps+=1
			actions=Vector2.ZERO
			press(KEY_F)
			await sim(36)
			check(a.active==1,"走到轿车旁上车")
			if a.active!=1:break
	check(l.halt_events>0 and l.recycled>0,"信号停车与分区回收")
	check(l.activity[0]<=27 and l.activity[2]<=21,"中档活动人数上限")
	save_report({"passed":passed,"failures":errors,"roads":roads,"born":l.born,"red":l.halt_events,"recycled":l.recycled,"metres":l.metres})
	game.audio0.shutdown()
	print("COURSE OVER ",errors)
	await hold(3)
	get_tree().quit(0 if errors.is_empty() else 2)


# Fixed review cameras in the cooked executable. The only source of camera
# position/FOV is also consumed by the Blender publisher. UI and vehicles
# stay out of the comparison; the live city is tested separately.
func pairs():
	var cards:bool="--cards" in args
	var survey:bool="--survey-sites" in args
	var raw:=FileAccess.get_file_as_string("res://world/audit.yc" if survey else ("res://world/postcards.yc" if cards else "res://world/cameras.yc"))
	var table=JSON.parse_string(raw)
	if table==null or table.size()<14:
		print("相机表不可用")
		get_tree().quit(3)
		return
	await hold(25)
	game.actor.visible=false
	game.store.config.traffic=false
	game.store.config.crowd=false
	game.store.config.quality=2
	game.apply_settings()
	game.enter_state("photo")
	game.photo_hide=true
	game.black=.0
	game.ui.visible=false
	game.citylife.clear_area()
	var rows:=[]
	var selection:=PackedStringArray()
	for flag in args:
		if flag.begins_with("view="):selection=flag.trim_prefix("view=").split(",")
	var total:=0
	for item in table:
		var name0:String=item.id
		if selection.size()>0 and not name0 in selection:continue
		var pos:=Vector3(item.position[0],item.position[1],item.position[2])
		var aim:=Vector3(item.look[0],item.look[1],item.look[2])
		var flat:=Vector2(pos.x,pos.z)
		var target:Vector3=(aim-pos).normalized()
		game.camera.near=.074
		game.camera.fov=float(item.fov)
		game.photo_yaw=atan2(target.x,-target.z)
		game.photo_tilt=asin(-target.y)
		game.photo_origin=pos
		game.camera.look_at_from_position(pos,aim,Vector3.UP)
		game.stream.request(flat,Vector2.ZERO,true)
		game.ground.prefetch(flat)
		var ticks:=0
		while not game.stream.all_ready() and ticks<3900:
			ticks+=1
			await get_tree().process_frame
		check(game.stream.all_ready(),"机位 "+name0+" 资源到齐")
		for light0 in ([item.environment] if cards or survey else [0.,1.]):
			var tag0:="day" if light0==0. else "dusk"
			game.setup_time(light0)
			game.light.signal_time=1.35
			game._select_lamps(flat)
			await hold(38 if survey else 65)
			await RenderingServer.frame_post_draw
			var img=get_viewport().get_texture().get_image()
			var result=OK
			if cards:
				img.resize(880,495,Image.INTERPOLATE_LANCZOS)
				result=img.save_jpg(dir.path_join(name0+".jpg"),.928)
			else:result=img.save_png(dir.path_join(name0+"_"+tag0+".png"))
			check(result==OK,"相机输出 "+name0+" / "+tag0)
			var cam:Camera3D=game.camera
			var err:float=cam.position.distance_to(pos)
			var bearing:float=cam.global_basis.z.angle_to(-target)
			check(err<.002 and bearing<.0016 and absf(cam.fov-float(item.fov))<.015,"相机位置、视角及目标 "+name0)
			rows.append({"id":name0,"light":tag0,"eye":[cam.position.x,cam.position.y,cam.position.z],"dir":[-cam.basis.z.x,-cam.basis.z.y,-cam.basis.z.z],"fov":cam.fov,"eye_error_m":err,"angle_error_rad":bearing,"loaded":game.stream.placed.size(),"w":img.get_width(),"h":img.get_height()})
			total+=1
			print("PAIR ",name0," ",tag0," eye ",cam.position," err ",err," angle ",bearing," FOV ",cam.fov)
	save_report({"rows":rows,"failures":errors,"shot_count":total,"gpu":RenderingServer.get_video_adapter_name(),"version":ProjectSettings.get_setting("application/config/version")})
	game.audio0.shutdown()
	print("PAIRS END ",total," ERRORS ",errors)
	await hold(4)
	get_tree().quit(0 if errors.is_empty() else 2)


func profile_case():
	await hold(6)
	var a=game.actor
	var data=game.store
	var g=game.ground
	var step:=""
	for arg in args:
		if arg.begins_with("step="):step=arg.trim_prefix("step=")
	if data.directory!="user://QA_01_restart/":
		check(false,"未进入独立测试目录")
		get_tree().quit(2)
		return
	match step:
		"seed":
			data.snapshot={}
			game.begin_play(7,false)
			await wait_play()
			var car=a.rides[1]
			a.p=a.free_point(car.p+Vector2(.0,1.99))
			a.y=g.height(a.p)
			a.lock_action=.0
			press(KEY_F)
			check(a.active==1,"测试存档使用街口轿车")
			game.nav.visits=[0,3,7]
			game.encounters=["arch_s","buns"]
			game.photo_count=37
			a.swum=154.8
			a.travelled=1438.17
			game.setup_time(1.)
			data.config.volume=.3
			data.config.sensitivity=1.37
			check(data.save_settings(),"保存音量与灵敏度")
			check(game.manual_save(false),"第一份记录")
			game.photo_count=38
			check(game.manual_save(false),"第二份记录")
		"continue":
			game.game_action("start")
			await wait_play()
			check(a.active==1 and a.p.distance_to(a.rides[1].spawn)<.05,"跨进程恢复轿车和位置")
			check(game.photo_count==38 and game.light.dusk>.98 and 3 in game.nav.visits,"最新记录及时间足迹")
			check(is_equal_approx(float(data.config.volume),.3) and is_equal_approx(float(data.config.sensitivity),1.37),"跨进程读取设置")
			game.photo_count=39
			check(game.manual_save(false),"先保存一份有效副本")
			game.photo_count=40
			check(game.manual_save(false),"生成新槽后模拟断电")
			var latest:="travel_a.json" if data.sequence%2 else "travel_b.json"
			var fd=FileAccess.open(data.directory+latest,FileAccess.WRITE)
			fd.store_string("{\"sha256\":\"truncated")
			fd.close()
		"recover":
			check(data.recovered and not data.snapshot.is_empty(),"新槽校验失败时选用旧槽")
			game.game_action("choose")
			game.game_action("spot1")
			game.game_action("travel")
			await wait_play()
			check(a.active<0 and a.p.distance_to(Vector2(-2992.62,-1100.))<.5,"换起点成功")
			check(game.photo_count==39 and "buns" in game.encounters and game.nav.visits.has(7) and game.nav.visits.has(3),"换起点保留足迹、见闻和相片计数")
			check(a.swum>154. and a.travelled>1438. and a.rides[1].p.distance_to(a.rides[1].spawn)<.04,"换起点保留里程和车辆")
			check(game.manual_save(false),"写入修复槽")
			var old:Dictionary=data.snapshot.duplicate(true)
			old.sequence+=1
			old.version=1
			old.area="yc-legacy-test"
			old.game.erase("rides")
			old.game.district=4
			old.game.point=[101313.,101313.]
			old.guide.target=7
			old.guide.arc="east"
			old.guide.seen=[3,7,516]
			var next:="travel_b.json" if data.sequence%2 else "travel_a.json"
			check(data._write(next,old),"模拟旧地图与缺车字段")
		"migrate":
			check(data.fallback,"识别旧地图")
			game.game_action("start")
			await wait_play()
			var goal=game.nav.points[4].spawn
			check(a.active<0 and a.p.distance_to(Vector2(goal[0],goal[1]))<.45,"旧版本返回该区最近起点")
			check(game.nav.target==-1 and not game.nav.visits.has(516) and 3 in game.nav.visits,"去掉旧路线与越界足迹")
			check(game.photo_count==39 and a.swum>154. and "arch_s" in game.encounters,"升级保留旅行进度")
			check(game.manual_save(false) and not data.fallback,"写入当前版本")
		"reload":
			game.game_action("start")
			await wait_play()
			check(not data.fallback and not data.recovered,"迁移后再次重启")
			check(game.photo_count==39 and a.district==4 and a.active<0,"迁移后保留正确地点")
		_:
			check(false,"未定义测试步骤")
	save_report({"step":step,"passed":passed,"failures":errors})
	print("PROFILE ",step," checks ",passed.size()," errors ",errors.size())
	game.can_save=false
	game.audio0.shutdown()
	await hold(2)
	get_tree().quit(0 if errors.is_empty() else 2)

func book_tests():
	press(KEY_B)
	await hold(3)
	var ui=game.ui
	var record0=ui.book
	check(game.state=="journal" and record0.events.size()==game.ground.guide.event.size(),"B 打开见闻册")
	ui.book.action("entry"+str(record0.events.size()-1))
	await hold(5)
	await shot("16_last_page")
	check(record0.pos==record0.events.size()-1 and record0.pos>=24,"见闻册末页显示新增卡片")
	ui.book.action("entry10")
	await shot("16_tower_card")
	press(KEY_DOWN)
	check(ui.book.pos==11,"逐条翻阅见闻")
	press(KEY_TAB)
	await shot("17_activities")
	check(record0.mode==1,"切换到街头活动")
	press(KEY_TAB)
	await hold(4)
	if not headless:
		check(record0.mode==2 and record0.shown!=null,"相册解码本地拍摄文件")
		await shot("18_album")
		press(KEY_ENTER)
		check(record0.enlarged,"相片全屏")
		press(KEY_ESCAPE)
		check(not record0.enlarged and game.state=="journal","相册全屏返回")
	press(KEY_TAB)
	ui.book.action("entry10")
	press(KEY_ENTER)
	check(game.state=="play" and game.nav.target==-2 and game.nav.destination=="崇法寺塔","见闻册导航")
	game.nav.cancel()
	press(KEY_ESCAPE)
	game.game_action("journal")
	await hold(3)
	press(KEY_ESCAPE)
	check(game.state=="pause","暂停页和手记来回")
	press(KEY_ESCAPE)

func walk_path(points:PackedVector2Array,stop:=.48):
	var a=game.actor
	sport=true
	for q in points:
		var target:Vector2=q
		var count:=0
		var limit:=800+ceili(a.p.distance_to(target)*13.26)
		while a.p.distance_to(target)>stop:
			var d:Vector2=a.p.direction_to(target)
			a.view=Ride.heading(d)
			a.last_look=.0
			actions=Vector2(.0,1.)
			await sim(2)
			count+=2
			if count>=limit:
				print("COURIER BLOCK ",a.p," heading ",target," gap ",a.p.distance_to(target))
				actions=Vector2.ZERO
				sport=false
				return false
	actions=Vector2.ZERO
	sport=false
	await sim(17)
	return true

func outing_tests():
	await hold(6)
	game.game_action("start")
	await wait_play()
	var a=game.actor
	var nav=game.nav
	var b=game.outings
	var ui=game.ui
	press(KEY_B)
	ui.book.action("book1")
	ui.book.action("breakfast")
	await wait_play()
	game.black=.0
	check(b.mode=="breakfast" and b.close_enough(),"到达煎包摊并交互")
	await shot("19_bakery")
	press(KEY_Q)
	check(b.station==1 and b.carried and a.rider.load_count==2,"取餐，两只提袋")
	for i in b.neighbours_home.size():
		var p:Vector2=b.neighbours_home[i]
		print("CUSTOMER ",i," ",p," ",b.neighbours[i].position.y)
		check(game.ground.clear(p,.36,false),"街坊站位可通行 "+str(i))
	await shot("20_delivery")
	var ok0:bool=await walk_path(nav.path.duplicate())
	check(ok0 and b.close_enough(),"从夜市走青石巷前往巷口")
	await shot("21_porch")
	press(KEY_Q)
	if b.station==2:
		check(a.rider.load_count==1,"交出第一份")
		ok0=await walk_path(nav.path.duplicate())
		press(KEY_Q)
		check(ok0 and b.mode=="" and b.stats.deliveries>0,"步行到牌坊南口完成第二份早餐")
		await shot("22_arrived")
		check(a.rider.load_count==0,"交出第二份")
	else:check(false,"第一份交餐")
	var metrics:=[]
	for i in 2:
		if "--walk-only" in args:break
		press(KEY_B)
		ui.book.action("book1")
		ui.book.action("ride_loop" if i==0 else "drive_loop")
		await wait_play()
		var v=a.rides[i]
		press(KEY_T)
		check(a.active==i and b.mode=="lap" and not game.pilot.active,"手动环游起步 "+str(i))
		var spare=a.rides[1-i]
		var clearance:float=b.distance_from_lap(spare.p,game.ground.guide.trails.loop)
		print("SIDE STALL ",spare.p," along ",spare.forward()," clearance ",clearance," height ",spare.vertical)
		check(clearance>4.17 and game.ground.vehicle_clear(spare.p,spare.forward(),spare.car),"另一辆车停在环线外 "+str(i))
		check(spare.p.distance_to(v.p)<136. and spare.p.y>45. and spare.p.y<65.,"使用东方大道划线空位 "+str(i))
		await shot("23_trial"+str(i))
		# This separate driver only generates throttle and steering here.
		# The normal, user-facing T mode remains disabled during a timed lap.
		var driver=preload("res://core/pilot.gd").new()
		driver.begin(nav,v)
		for j in 45000:
			if b.mode!="lap":break
			var gap:=INF
			if game.citylife:gap=game.citylife.front_gap(v)
			var inputs=driver.input(nav,v,1./60.,game.light.signal_time,gap)
			actions=inputs
			brake=driver.target_speed<.08
			sport=false
			if j%2400==0:print("LAP ",j," ",b.gates_done," ",nav.progress," ",a.p," velocity ",a.current_speed)
			await get_tree().physics_frame
		actions=Vector2.ZERO
		brake=true
		await sim(100)
		brake=false
		sport=false
		check(b.mode=="" and b.gates_done==12 and b.stats["bike" if i==0 else "car"]>0,"环游各标记到达 "+str(i))
		metrics.append({"car":i,"time":b.seconds,"gates":b.gates_done})
		await shot("24_stop"+str(i))
		b.cancel()
	game.manual_save(false)
	game.to_title()
	await hold(7)
	game.game_action("start")
	await wait_play()
	check(b.stats.deliveries>0 and "alley" in game.encounters,"完成记录保存在本地")
	save_report({"passed":passed,"failures":errors,"metrics":metrics,"stats":b.stats})
	print("OUTINGS END ",passed.size()," ERRORS ",errors)
	game.audio0.shutdown()
	await hold(6)
	get_tree().quit(0 if errors.is_empty() else 2)

# Start from a normal neighbourhood entrance, navigate from the actual journal
# and use the usual movement and Q key. No camera or player coordinate writes.
func visit_sights():
	var nav=game.nav
	var a=game.actor
	var b=game.ui.book
	var g=game.ground.guide
	var rows:=[]
	var choose:=[]
	var left:=0.
	var longest:=.0
	var selected:=[]
	for flag in args:
		if flag.begins_with("view="):selected=Array(flag.substr(5).split(","))
	for e in g.event:
		var target0:=Vector2(e[1],e[2])
		var source:=-1
		var m:=INF
		for j in g.places.size():
			var p0:Array=g.places[j].spawn
			var d:=target0.distance_to(Vector2(p0[0],p0[1]))
			if d<m:
				source=j
				m=d
		if selected.size()>0 and e[0] not in selected:continue
		choose.append([source,e])
	choose.sort_custom(func(first,second):return first[0]<second[0])
	for pair in choose:
		var source:int=pair[0]
		var e:Array=pair[1]
		var id:String=e[0]
		game.begin_play(source,false)
		await wait_play()
		var target0:=Vector2(e[1],e[2])
		press(KEY_B)
		var found:bool=b.events.has(e)
		if not found:
			check(false,"手记中缺少 "+id)
			break
		b.action("entry"+str(b.events.find(e)))
		var now:=Time.get_ticks_usec()
		b.action("guide")
		var ms:=snappedf((Time.get_ticks_usec()-now)*.001,.01)
		var path0:PackedVector2Array=nav.path.duplicate()
		var total0:float=nav.total
		var walk_ok:bool=nav.on_foot_path
		var ok:bool=walk_ok and nav.target==-2 and nav.destination==e[3] and await walk_path(path0,.357)
		await sim(29)
		var gap:float=target0.distance_to(a.p)
		var k:String=g.event[game.event_id][0] if game.event_id>=0 else "-"
		press(KEY_Q)
		var opened:bool=id in game.encounters and k==id
		check(opened and ok and gap<6.42,"从"+str(g.places[source].name)+"到"+str(e[3])+"并按 Q")
		left+=total0
		longest=maxf(ms,longest)
		print("SIGHT ",id," ",k," ",a.p," dist ",total0," m gap ",gap," query ",ms," walk ",walk_ok," move ",ok)
		var entry:={"id":id,"name":e[3],"start":g.places[source].name,"walked":ok,"opened":opened,"nearest":k,"route_m":snappedf(total0,.01),"gap_m":snappedf(gap,.01),"query_ms":ms,"points":path0.size()}
		if not (ok and opened):
			print("PATH ",id," ",path0)
			entry["trace"]=str(path0)
		rows.append(entry)
		if not headless:await shot("sight_"+id)
	if selected.is_empty():check(game.encounters.size()==g.event.size() and rows.size()==g.event.size(),"%d 处街头见闻全部记入手记"%g.event.size())
	game.manual_save(false)
	save_report({"passed":passed,"failures":errors,"data":rows,"walked_m":left,"ms_max":longest,"encounters":game.encounters.size()})
	print("SIGHTS END ",passed.size()," ",rows.size()," ",left," m ERRORS ",errors)
	game.audio0.shutdown()
	await hold(6)
	get_tree().quit(0 if errors.is_empty() else 2)

func avenue_views():
	var ui=game.ui
	var dest=ui.dest
	var views:Array=[
		["school","永城一高",-.13],["front","观湖壹号",-.12],["west","观湖壹号西门",-.105],
		["arena","欧亚路入口",-.04],["signal","欧亚路与牡丹路",-.07],["mall","金博大",-.21],
		["star","城市之星",-.37],["retail","星悦荟",-.18],["flat","第一公馆",-.12],
		["phase6","中央名邸六期",-.166],["west_shop","交通路西沿街",-.158],["cheng","程楼",-.145],["opposite","体育馆对面",-.092],
		["xf","幸福里三期",-.09],["mall2","先帅新天地",-.18],["star_n","城市之星",-.3,1.]]
	if "--yards" in args:
		views=[
			["front","观湖壹号",-.04],["west","观湖壹号西门",-.11],["garden","观湖壹号庭园",-.056],
			["school","永城一高",-.14],["yard","一高环形花坛",-.03],["field","一高运动场",-.012],
			["front_n","观湖壹号",-.057,1.],["xf","幸福里三期",-.09]]
	if "--neighbours" in args:
		views=[
			["phoenix","凤凰国际花园",-.104],["seven","七小",-.07],["third","三小",-.079],
			["five","五中",-.145],["tian","天润城",-.098],["clinic","永城市人民医院",-.092],
			["mingzhu","明珠花园",-.03],["huafu","东方华府",-.127],["vocation","永城职业学院",-.11],
			["market","先帅永兴店",-.077],["garden","观湖壹号庭园",-.054],["field","一高运动场",-.084],
			["yard","一高环形花坛",-.038]]
	if "--civic" in args:
		views=[["plaza","凤舞广场",-.076],["hilton","欢朋酒店",-.17],["yifeng","亿丰广场",-.16],
			["bus","永城客运站",-.09],["street","上海风情街",-.09],["college","永城职业学院",-.096],
			["oubei","欧蓓莎国际商城",-.135],["tianrun","信友天润府",-.093],["school2","永城二小",-.083],
			["westbus","永城汽车站",-.177],["nanguan","南关小学",-.11],["oldschool","初中西校区",-.096],
			["oldquay","老城汽车站发车场",-.077],["row","亿丰不夜城",-.116,1.],["four","永城四小",-.117],
			["agri","农业嘉苑",-.133],["jinhouse","金博大公馆",-.13],["central","中心汽车站",-.126],["centre_bus","中心汽车站发车场",-.074]]
	for row in views:
		game.open_map(not game.can_save)
		dest._filter(row[1])
		check(not dest.selected.is_empty(),"检索 "+row[1])
		if dest.selected.is_empty():continue
		if row[0]=="seven":check(dest.selected.name=="永城市第七小学","七小本校优先")
		print("AREA ",row[0]," ",dest.selected.name," ",dest.selected.p)
		var target=game.Navigation.loc(dest.selected.p)
		game.game_action("travel")
		if game.state!="traveling":
			check(false,"切换 "+row[0])
			continue
		game.setup_time(row[3] if row.size()>3 else .0)
		await wait_play()
		check(game.state=="play" and target.distance_to(game.actor.p)<39.,"抵达 "+row[0]+" "+str(game.actor.p))
		if "--pitch" in args:game.actor.tilt=row[2]
		game.actor.cam_ready=false
		ui.hidden_hud=true
		game.black=0.
		await hold(13)
		await shot(row[0])
		if row[0]=="front":
			ui.hidden_hud=false
			ui.label_time=.0
			ui.flash_time=.0
			ui.status.update_address()
			check(ui.status.spots.any(func(item):return item[1].name=="观湖壹号" and item[4]>0),"沿街住宅近旁识别")
			await hold(6)
			await shot("residence_hud")
			ui.hidden_hud=true
	game.open_map(false)
	dest.set_pin(Vector2(2766.2,-1559.6))
	game.game_action("travel")
	if game.state=="traveling":await wait_play()
	check(game.state=="play" and game.actor.p.distance_to(Vector2(2766.2,-1559.6))<25.,"任意地点")
	save_report({"ok":passed,"errors":errors})
	get_tree().quit(0 if errors.is_empty() else 2)

func street_tests():
	var a=game.actor
	var street=game.street
	var life=game.citylife
	game.store.snapshot={}
	game.begin_play(-1,false,Vector2(2342.,-1621.),.0,"街头")
	game.setup_time(.0)
	await wait_play()
	life.traffic=false
	life.crowd=false
	life.clear_area()
	var parked:=[["moped",2343.30,-1622.18],["cycle",2459.71,-1733.99],["mini",2357.21,-1620.52],["wagon",2308.12,-1777.97],["runabout",2457.49,-1910.59],["saloon",2225.96,-1780.21],["shuttle",4515.,-1172.]]
	for unit in parked:
		var q:=Vector2(unit[1],unit[2])
		game.begin_play(-1,false,q+Vector2(1.,1.),.0,"停车")
		await wait_play()
		# Parking is rebuilt around new entrances. Find the nearest space of
		# this type in the actual lot, then independently probe interaction,
		# physics, movement and the save key at its precise new coordinates.
		var expected:Vector2=Vector2.INF
		var sq:=65.*65.
		for lots in game.stream.parking_groups.values():
			for lot in lots:
				var kind0:String=lot[2]
				if unit[0]=="saloon":
					if kind0 not in ["benz","bmw","royce","audi","byd"]:continue
				elif kind0!=unit[0]:continue
				var rows:PackedFloat32Array=lot[5]
				for j in range(0,rows.size(),16):
					var pos:=Vector2(rows[j+3],rows[j+11])
					if pos.distance_squared_to(q)<sq:
						expected=pos
						sq=pos.distance_squared_to(q)
		check(expected.is_finite(),"当前车位 "+unit[0])
		if not expected.is_finite():continue
		q=expected
		var item:Dictionary=game.stream.nearest_vehicle(q)
		if item.is_empty():
			check(false,"定位停车 "+unit[0])
			continue
		check(item.p.distance_to(q)<.018 and (unit[0]=="saloon" or item.kind==unit[0]),"查找 "+unit[0]+" "+str(item.p))
		var found:=false
		for r in [1.17,1.57,2.,2.44,2.94,3.33]:
			for i in 20:
				var p:Vector2=q+Vector2.from_angle(i*TAU/20.)*r
				if not a.env.clear(p,.324):continue
				a.p=p
				a.y=a.env.height(p)
				var near0:Dictionary=street.nearby()
				if near0.is_empty() or near0.p.distance_to(q)>.033:continue
				found=true
				break
			if found:break
		check(found,"步行可接近 "+unit[0])
		if not found:continue
		a.lock_action=.0
		press(KEY_F)
		check(a.active>=0,"按 F "+unit[0])
		if a.active<0:continue
		var v=a.rides[a.active]
		check(v.kind==item.kind and v.paint.is_equal_approx(item.paint) and game.ground.taken.has(item.key),"车身与车漆 "+v.kind)
		check(game.ground.clear(q,.108),"移除原碰撞 "+unit[0])
		game.black=.0
		a.cam_ready=false
		game.ui.hidden_hud=true
		await hold(8)
		if unit[0] in ["cycle","moped","saloon","shuttle"]:await shot(unit[0])
		if unit[0] in ["cycle","saloon","shuttle"]:
			var job=game.outings
			var pay_before:int=street.cash
			var old_heat:float=street.heat
			street.heat=.0
			a.current_speed=.0
			press(KEY_I)
			var kind_job:String={"cycle":"沿街配送","saloon":"顺路载客","shuttle":"中巴接驳"}[unit[0]]
			check(job.mode=="shift" and job.row==kind_job and game.nav.target==-2 and game.nav.path.size()>=2,"车上接单 "+kind_job)
			if unit[0]=="shuttle" and job.mode=="shift":
				game.ui.hidden_hud=false
				game.ui.flash_time=.0
				await hold(6)
				await shot("routebus")
			if job.mode=="shift":
				var pos0:Vector2=a.p
				var fee:int=job.job.reward
				life.crowd=unit[0]=="shuttle"
				for index in job.job.stops.size():
					a.p=job.target_point
					a.current_speed=5.
					job.tick(.1)
					if life.crowd and index==0:
						check(job.job.waiting(game) and job.job.guest.on_shift,"路边交接乘客 "+str(a.p))
					press(KEY_Q)
					check(job.station==index and street.cash==pay_before,"移动中不结算 "+str(index))
					a.current_speed=.0
					job.tick(.1)
					press(KEY_Q)
				check(job.mode=="" and street.cash==pay_before+fee and game.nav.target==-1,"按站交接与结算 "+kind_job)
				a.p=pos0
				press(KEY_I)
				press(KEY_I)
				check(job.mode=="" and street.cash==pay_before+fee,"取消不发放报酬")
				if life.crowd:
					life.clear_area()
					press(KEY_I)
					a.p=job.target_point
					job.tick(.1)
					if job.job.waiting(game):
						var customer=job.job.guest
						street._hurt(customer,15.,Vector2.RIGHT)
						job.tick(.05)
						check(job.mode=="" and street.cash==pay_before+fee and not customer.on_shift and customer.freeze==0.,"受伤取消交接")
					else:check(false,"再次接单未出现乘客")
					a.p=pos0
					life.crowd=false
					life.clear_area()
			game.ui.hidden_hud=true
			street.heat=old_heat
		var start0:Vector2=v.p
		for j in 28:a.step(1./60.,Vector2(0.,1.),false,false,false)
		check(v.p.distance_to(start0)>.013,"驱动 "+unit[0]+" 前进 "+str(v.p.distance_to(start0)))
		v.velocity=.0
		a.lock_action=.0
		press(KEY_F)
		check(a.active==-1,"下车 "+unit[0])
	var data=a.save_pos()
	var n:int=a.rides.size()
	var keys:int=game.ground.taken.size()
	a.reset_fleet()
	a.restore(data)
	check(game.ground.taken.size()==keys and a.rides.size()==n,"车辆读档 "+str([keys,n,a.rides.size(),game.ground.taken.size()]))
	var base:=Vector2(3284.,-1510.)
	game.begin_play(-1,false,base,0.,"街头")
	await wait_play()
	life.clear_area()
	life.crowd=true
	life.activity=[0,0,0,0]
	life.refresh=300.
	game.black=.0
	a.arrive(base,.0)
	# Staged approaches on an open paved forecourt use the real interaction keys.
	var strip=life._get_line(0)
	life._place(0,strip,1.,1.,base+Vector2.UP*3.41,Vector2.DOWN)
	var npc=life.active.back()
	npc.speed=10.
	npc.pos=base+Vector2.UP*(npc.length+.23)
	npc.y=a.y
	street.shield=0.
	var before:float=street.health
	street.contacts()
	check(street.health<before and npc.speed==0. and npc.root.visible and npc.opacity==1.,"行车撞击与制动 "+str(street.health))
	a.stun=.0
	a.shove=Vector2.ZERO
	a.lock_action=.0
	var kind:String=npc.mode
	press(KEY_F)
	check(a.active==1 and a.rides[1].kind==kind and npc.out,"接管现有路上车辆 "+kind)
	check(life.active.back().kind==2,"原驾驶者下车")
	life.clear_area()
	life.refresh=300.
	a.arrive(base+Vector2.RIGHT*9.,.0)
	street.arrival()
	street.heat=.0
	life._place(2,null,.0,1.,a.p+Vector2.UP*1.15,Vector2.DOWN)
	var adult=life.active.back()
	adult.flee=.0
	adult.freeze=.05
	adult.facing=Vector2.DOWN
	street.shield=.0
	before=street.health
	press(KEY_E)
	await sim(16)
	check(adult.hp<100. and adult.root.visible and adult.opacity==1.,"出拳与受击 "+str(adult.hp))
	await sim(74)
	check(street.health<before,"路人还手 "+str(street.health))
	life.clear_area()
	life.refresh=300.
	street.heat=0.
	street.arrival()
	a.visible=true
	var v=a.rides[1]
	a.arrive(base+Vector2.DOWN*8.,PI)
	if not headless:
		for make in ["benz","bmw","audi","royce","byd"]:
			v.set_model(make,Color("9eabbc") if make!="byd" else Color("a8121b"))
			v.place(base,PI)
			v.pose(.0)
			game.enter_state("pause")
			game.ui.visible=false
			game.camera.position=Vector3(base.x+3.3,1.36,base.y+5.37)
			game.camera.look_at(Vector3(base.x,.66,base.y+.33))
			game.camera.fov=46.
			await shot(make)
			game.ui.visible=true
	game.can_save=false
	save_report({"ok":passed,"errors":errors})
	get_tree().quit(0 if errors.is_empty() else 2)

func menu_views():
	var scene=game.title_shot
	var shots=range(8,scene.VIEWS.size()) if "--views" in args else [scene.PICK]
	var ui=game.ui
	if "--clean" in args:ui.visible=false
	for k in shots:
		scene.set_view(k)
		await hold(42)
		var i:=0
		while not game.stream.all_ready() and i<390:
			await hold(5)
			i+=5
		game.black=.0
		await shot("title"+str(k))
	game.can_save=false
	get_tree().quit()

func bank_round():
	game.store.snapshot={}
	var drive:bool="--getaway" in args
	game.begin_play(-1,false,Vector2(2081.,-1636.29) if drive else Vector2(3284.,-1510.),.0,"街头")
	await wait_play()
	var b=game.bank
	var st=game.street
	if drive:
		game.actor.rides[1].place(Vector2(2081.,-1638.55),Ride.heading(Vector2(1.,.1537)))
	game.black=.0
	press(KEY_K)
	check(game.state=="bank" and b.stage==1,"进入虚构银行大厅")
	await shot("room")
	var j:=0
	while b.stage==1 and j<210:
		b.step(.016,Vector2.UP*-1.)
		j+=1
	check(b.stage==2,"到达游戏互动点")
	await shot("clock")
	for i in 3:
		j=0
		while b.stage==2 and (absf(angle_difference(b.angle,b.aim))>.095 or b.kick>.0) and j<900:
			b.step(.016,Vector2.ZERO)
			j+=1
		press(KEY_SPACE)
		check(b.index==i+1,"节拍 "+str(i+1))
	for i in 80:
		if b.stage==4:b.step(.02,Vector2.ZERO)
	check(b.stage==3 and st.heat>3. and game.state=="play","追捕阶段")
	game.black=0.
	await sim(116)
	await shot("alert")
	var cash:int=st.cash
	if drive:
		press(KEY_F)
		check(game.actor.active==1,"从街边驾驶车辆出发")
		var distance:=0.
		sport=true
		for frame in 1040:
			if b.stage!=3:break
			var car=game.actor.rides[1]
			var p:Vector2=game.actor.p
			var goal:=Vector2(p.x+25.,-1638.55+(p.x+25.-2081.)*.1535)
			var steer:=clampf(angle_difference(car.yaw,Ride.heading(goal-p))*2.16,-.42,.42)
			actions=Vector2(steer,clampf((31.2-car.velocity)*.67,.0,1.))
			await sim(6)
			distance+=p.distance_to(game.actor.p)
		actions=Vector2.ZERO
		sport=false
		check(distance>=240. and b.entry.distance_to(game.actor.p)>=240. and st.heat<=0.,"行驶脱离与热度归零 "+str(distance))
	else:
		game.actor.arrive(b.entry+Vector2.RIGHT*265.,.0)
		st.heat=.0
		b.street_step(.1)
	check(b.stage==0 and st.cash>cash,"结算奖金 "+str(st.cash))
	game.can_save=false
	save_report({"ok":passed,"errors":errors})
	get_tree().quit(0 if errors.is_empty() else 2)

func hit_name(command:String)->Vector2:
	for b in game.ui.boxes:
		if b[1]==command:return b[0].get_center()
	return Vector2.INF

func mouse_test(p:Vector2,down:bool,double:=false):
	var e:=InputEventMouseButton.new()
	e.position=p
	e.button_index=MOUSE_BUTTON_LEFT
	e.pressed=down
	e.double_click=double
	game._input(e)

func pad_test(code:int):
	var e:=InputEventJoypadButton.new()
	e.button_index=code
	e.pressed=true
	game._input(e)
	e.pressed=false
	game._input(e)

func final_walk():
	var ui=game.ui
	var dest=ui.dest
	var a=game.actor
	game.store.snapshot={}
	await hold(56)
	game.black=0.
	check(ui.active_list.size()==6 and ui.active_list[0]=="start","无存档首页")
	await shot("title")
	pad_test(JOY_BUTTON_DPAD_DOWN)
	await hold(9)
	check(ui.focus==1 and ui.active_list[ui.focus]=="choose","手柄选择地点")
	var pointer:=hit_name("help")
	if pointer.is_finite():
		mouse_test(pointer,true)
		await hold(2)
		check(ui.front.pressed=="help","鼠标按下")
		mouse_test(pointer,false)
		await hold(18)
		check(game.state=="help","抬起鼠标进入帮助")
		await shot("help")
		pad_test(JOY_BUTTON_B)
		await hold(12)
		check(game.state=="title","手柄返回标题")
	else:check(false,"操作指南按钮")
	for command in ["settings","choose"]:
		var q:=hit_name(command)
		if not q.is_finite():
			check(false,command)
			break
		mouse_test(q,true)
		mouse_test(q,false)
		await hold(18)
		if command=="settings":
			check(game.state=="settings","进入设置")
			await shot("settings")
			press(KEY_ESCAPE)
			await hold(16)
	if game.state!="map":game.open_map(true)
	await hold(14)
	press(KEY_SLASH)
	check(dest.search.has_focus(),"搜索框获得键盘焦点")
	dest.search.text="永城一高"
	dest.search.text_changed.emit(dest.search.text)
	dest.search.text_submitted.emit(dest.search.text)
	check(dest.selected.get("name","")=="永城市第一高级中学","简称精确定位")
	await hold(12)
	await shot("map")
	check(dest.selected.get("shapes",[]).size()>=16 and dest.selected.get("levels","")=="4–6","一高校区楼群与常见层数")
	ui.zoom_level=8
	ui.origin=Vector2(3298.,-1650.)
	await hold(5)
	await shot("school_map")
	var campus_id:int=dest.id0
	var building:Vector2=dest.polygons[dest.selected.name][0][1]
	dest.set_pin(building)
	check(dest.selected.get("levels","")!="" and dest.selected.get("cat","")=="标记","点选楼体查看层数并调整落点")
	dest.choose(campus_id)
	press(KEY_F)
	await wait_play()
	check(game.state=="play" and a.p.distance_to(Vector2(3283.,-1491.))<18.,"从搜索结果出发")
	await sim(34)
	game.black=.0
	await shot("school")
	press(KEY_B)
	await hold(15)
	check(game.state=="journal","手记")
	await shot("journal")
	press(KEY_TAB)
	await hold(13)
	check(ui.book.mode==1,"街头活动")
	await shot("outings")
	press(KEY_TAB)
	await hold(13)
	await shot("gallery")
	press(KEY_B)
	await hold(9)
	press(KEY_M)
	await hold(9)
	# Query a point on the pavement away from every label, using the same
	# map-to-world conversion as mouse input. No canned tour ID is involved.
	ui.origin=Vector2(2767.,-1562.)
	ui.zoom_level=8
	await hold(14)
	var pt:Vector2=ui.maprect.get_center()
	for k in range(8):
		if ui.find_action(pt)=="":break
		pt+=Vector2(-36.,9.)
	var aim:Vector2=ui.world_at(pt)
	check(ui.find_action(pt)=="","任意地图位置可点击")
	mouse_test(pt,true,true)
	mouse_test(pt,false)
	await wait_play()
	check(game.state=="play" and a.p.distance_to(aim)<21.,"双击自由传送")
	press(KEY_ESCAPE)
	await hold(22)
	check(game.state=="pause","暂停")
	await shot("pause")
	press(KEY_ESCAPE)
	await sim(10)
	press(KEY_2)
	await sim(12)
	if a.active<0:
		var v=a.rides[1]
		var point:Vector2=v.exit_point()
		if point.is_finite():
			a.arrive(point,v.yaw)
			a.lock_action=.0
			a.interact(1)
	if a.active>=0:
		press(KEY_ESCAPE)
		await hold(12)
		var disabled:=hit_name("night")
		check("night" in ui.front.disabled,"车内活动禁用")
		if disabled.is_finite():
			mouse_test(disabled,true)
			mouse_test(disabled,false)
			check(game.state=="pause" and game.bank.stage==0,"点击禁用项不触发")
		press(KEY_ESCAPE)
		await sim(18)
		await shot("driver")
	else:check(false,"车内状态")
	game.can_save=false
	save_report({"ok":passed,"errors":errors})
	get_tree().quit(0 if errors.is_empty() else 2)

