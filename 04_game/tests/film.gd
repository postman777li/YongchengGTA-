extends RefCounted
# Exercise public game input in an isolated profile. For the replay the game
# runs at 60 fixed steps per second. Only the optional tracking camera is
# external to normal game play. The image and audio come from the game.
const Ride=preload("res://core/ride.gd")
var q
var g
var a
var c:Camera3D
var frame:=0
var active:=false
var kind:=""
var poses:=[]
var takes:=[]
var script_fps:=60.
var detail_frames:=false
var at:=.0
var ratio:=.0
var initial:=Vector3.ZERO
var yaw:=.0
var contact_total:=0
var sample_takes:={}
var unit:=1
var tracked:=Vector3.ZERO
var filtered:=Vector3.ZERO
var smooth_cam:=true
var folder:=""
var old_frame:=0
var series:=0
var trouble:=0
var peak:=.0

func tick():
	if not active:return
	var now:Vector3=a.pos3()
	var f:=Vector3(sin(yaw),0.,-cos(yaw))
	var side:=Vector3(cos(yaw),0.,sin(yaw))
	var focus:=Vector3.UP
	var shift:=Vector3.ZERO
	var lens:=36.
	var p:=ratio
	var custom:=true
	if kind=="old":
		shift=side*(1.195+.714*p)+f*(2.613-.21*p)+Vector3.UP*1.35
		focus=Vector3.UP*(1.139+.13*p)
		lens=38.
	elif kind=="walk":
		shift=side*(3.18+1.457*p)+f*(2.846-4.071*p)+Vector3.UP*1.04
		focus+=f*.337
		lens=33.
	elif kind=="sprint":
		shift=side*(-4.361-.567*p)-f*(.35+2.416*p)+Vector3.UP*(.95+.437*p)
		focus+=f*.8
		lens=35.6
	elif kind=="pedal":
		shift=side*(-3.39-.894*p)+f*(4.187-6.234*p)+Vector3.UP*1.157
		lens=32.
	elif kind=="enter":
		var car=a.rides[1]
		var b:Transform3D=car.root.transform*car.pivot.transform
		shift=b*Vector3(3.994-.641*p,1.5,-1.833-.42*p)-now
		focus=b*Vector3(.928-.34*p,.867,.0)-now
		lens=41.3
	elif kind=="paint":
		var car=a.rides[1]
		var b:Transform3D=car.root.transform*car.pivot.transform
		shift=b*Vector3(3.984+1.461*p,.82+.26*p,4.874-3.293*p)-now
		focus=b*Vector3(.0,.721,.182)-now
		lens=32.
	elif kind=="school":
		shift=-side*(.13+.467*p)-f*(3.651+.45*p)+Vector3.UP*(1.49+.4*p)
		focus=Vector3.UP*1.339+f*.053
		lens=45.
	elif kind=="star":
		shift=-side*(.941+p*.592)-f*(4.187+.668*p)+Vector3.UP*(.871+.44*p)
		focus=Vector3.UP*(1.795+p*.574)
		lens=56.
	else:custom=false
	if custom:
		if not smooth_cam:
			tracked=now
			filtered=now
			smooth_cam=true
		tracked=tracked.lerp(now,.456)
		filtered=filtered.lerp(tracked,.43)
		c.fov=lens
		c.look_at_from_position(filtered+shift,tracked+focus,Vector3.UP)
		c.near=.061

func snap(id:String):
	var im=g.get_viewport().get_texture().get_image()
	var path=folder.path_join(id+".jpg")
	var error=im.save_jpg(path,.974)
	if error!=OK:trouble+=1
	print("FRAME ",id," ",error," ",a.pos3()," ",a.rider.pose_mode," ",a.rider.motion.source," ",c.position)

func action(part:String,i:int):
	match part:
		"old","walk","school","sprint","jump","pedal":
			q.actions=Vector2(.0,1.)
			q.sport=part=="sprint" or part=="jump"
			if part=="jump" and i==21:q.press(KEY_SPACE)
		"turn":
			q.actions=Vector2(.0,-1.) if i<75 else Vector2.ZERO
			q.sport=false
		"enter":
			if i==19:
				a.lock_action=.0
				q.check(a.interact(1) and a.boarding!=null,"侧门上车")
		"paint","drive","cab","rain":
			q.actions=Vector2(.0,.596 if a.current_speed<11.4 else .142)
			q.sport=false
			if part=="rain" and i>125:q.brake=true
		"star":
			q.actions=Vector2(.0,.814)
		_:
			q.actions=Vector2.ZERO
			q.sport=false

func take(part:String,n:int,cameras:Array,keep:=true):
	kind=part
	initial=a.pos3()
	yaw=a.view
	var begin:=Engine.get_frames_drawn()
	var start_pos:Vector3=a.pos3()
	active=true
	smooth_cam=false
	var air:=false
	var tags:={}
	var last:=Vector3.INF
	var actions=[]
	for i in n:
		ratio=i/float(n)
		at=i/script_fps
		action(part,i)
		await RenderingServer.frame_post_draw
		if a.rider and g.state=="play":
			if not a.on_ground:air=true
			if not a.rider.pos[0].is_finite():trouble+=1
			var source:String=a.rider.motion.source if a.active<0 else a.rider.pose_mode
			if not tags.has(source):tags[source]=0
			tags[source]+=1
			if last.is_finite() and a.active<0:
				peak=maxf(peak,a.rider.pos[0].distance_to(last))
			last=a.rider.pos[0]
		if i in cameras: snap(part+"_%03d"%i)
		if detail_frames and keep and (i%12==0):snap(part+"_test_%03d"%i)
		frame+=1
	if keep:takes.append({"shot":part,"begin":begin,"end":begin+n,"actual_end":Engine.get_frames_drawn(),"metres":start_pos.distance_to(a.pos3()),"modes":tags})
	print("TAKE ",part," first ",begin," end ",Engine.get_frames_drawn()," metres ",start_pos.distance_to(a.pos3())," ",tags)
	if part=="jump":q.check(air and a.on_ground,"起跳并落地")
	if part=="enter":q.check(a.active==1 and a.boarding==null and a.rider.seated,"上车完成")
	if part=="cab":q.check(a.first_person and a.pov_active and a.mirror_plane.visible,"驾驶室实时后视镜")
	if part=="rain":q.check(g.light.rain>.0 and a.rides[1].other_wiper!=null,"双雨刷随天气启停")
	active=false
	q.actions=Vector2.ZERO
	q.sport=false
	q.brake=false

func settle():
	await q.wait_play()
	g.ui.hidden_hud=true
	g.black=.0
	a.cam_ready=false
	await q.hold(26)

func place(name:String,t:float):
	g.open_map(not g.can_save)
	g.ui.dest._filter(name)
	q.check(not g.ui.dest.selected.is_empty(),"定位 "+name)
	g.game_action("travel")
	g.setup_time(t)
	await settle()

func run(suite):
	q=suite
	folder=q.dir
	g=q.game
	a=g.actor
	c=g.camera
	detail_frames="--review" in q.args
	g.store.config.quality=q.quality_index
	g.apply_settings()
	if "--mall" in q.args:
		await q.hold(39)
		await take("title",8,[4])
		await place("城市之星",.966)
		q.press(KEY_Y)
		await q.hold(60)
		await take("star",178,[11,101,160])
		g.setup_time(.0)
		q.press(KEY_Y)
		await q.hold(28)
		await take("plaza",8,[6])
		a.arrive(Vector2(5317.,-2762.),-.79)
		await q.hold(32)
		await take("retail",10,[6])
		g.setup_time(1.)
		q.press(KEY_Y)
		a.arrive(Vector2(5315.,-2774.),-.481)
		await q.hold(26)
		await take("retail2",10,[6])
		q.check(not g.ground.clear(Vector2(5311.11,-2758.03),.396),"灯箱碰撞")
		q.save_report({"ok":q.passed,"errors":q.errors})
		g.get_tree().quit(0 if q.errors.is_empty() else 2)
		return
	await q.hold(61)
	g.black=.0
	await take("title",113,[26])
	if "--views" in q.args:
		for j in [9,12,3]:
			g.title_shot.set_view(j)
			await q.hold(47)
			g.black=.0
			await take("title"+str(j),6,[5],false)
	g.begin_play(0,false)
	g.setup_time(.12)
	await settle()
	g.ui.hidden_hud=false
	await take("arch",90,[42])
	g.ui.hidden_hud=true
	await take("old",117,[10,88])
	g.begin_play(6,false)
	g.setup_time(.19)
	await settle()
	await take("arena",107,[60])
	await place("永城一高",.0)
	a.tilt=.041
	await take("school",163,[28,140])
	await take("walk",172,[27,86,158])
	await take("sprint",153,[21,98,131])
	a.cam_ready=false
	await take("jump",114,[40,82])
	await take("turn",128,[12,37,108])
	q.check(a.rider.motion.search_count>3,"连续走跑、转向、制动")
	q.check(a.rider.contact_sounds>4,"脚步触地")
	var sun_key=InputEventKey.new()
	sun_key.keycode=KEY_N
	sun_key.pressed=true
	sun_key.shift_pressed=true
	g._input(sun_key)
	await q.hold(90)
	q.check(absf(g.light.dusk-.572)<.02,"键盘切换落日")
	await take("evening",85,[43])
	g.begin_play(0,false)
	g.setup_time(.546)
	await settle()
	var v=a.rides[0]
	a.arrive(v.exit_point() if v.exit_point().is_finite() else v.p+Ride.side(v.yaw)*1.32,v.yaw)
	a.lock_action=.0
	q.check(a.interact(0),"两轮车上车")
	await q.hold(14)
	await take("pedal",127,[9,76,119])
	g.begin_play(7,false)
	g.setup_time(.294)
	await settle()
	var car=a.rides[1]
	var xf:Transform3D=car.root.transform*car.pivot.transform
	var start:=xf*Vector3(1.526,.0,-.187)
	a.arrive(Vector2(start.x,start.z),car.yaw+1.26)
	a.tilt=.098
	await q.hold(24)
	await take("enter",112,[4,36,50,68,103])
	await take("paint",101,[24,84])
	a.view=car.yaw
	a.cam_ready=false
	a.tilt=.16
	g.ui.hidden_hud=false
	await take("drive",113,[30,100])
	g.ui.hidden_hud=true
	q.press(KEY_C)
	a.tilt=.142
	await take("cab",137,[61,116])
	q.press(KEY_Y)
	g.setup_time(.719)
	await q.hold(19)
	await take("rain",164,[34,95,160])
	q.press(KEY_C)
	await place("城市之星",.966)
	await take("star",178,[11,101,160])
	a.arrive(Vector2(5315.,-2774.),-.481)
	await q.hold(22)
	await take("retail2",96,[61])
	q.check(trouble==0,"骨骼坐标有效，实机画面已输出")
	q.save_report({"ok":q.passed,"errors":q.errors,"fps":script_fps,"take_log":takes,"peak_hip_delta":peak})
	g.can_save=false
	g.audio0.shutdown()
	await q.hold(5)
	g.get_tree().quit(0 if q.errors.is_empty() else 2)
