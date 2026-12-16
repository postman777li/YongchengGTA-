extends Node3D
const Stream = preload("res://core/world.gd")
const Lighting = preload("res://core/light.gd")
const Terrain = preload("res://core/ground.gd")
const Explorer = preload("res://core/explorer.gd")
const Navigation = preload("res://core/guide.gd")
const Pilot = preload("res://core/pilot.gd")
const Ride = preload("res://core/ride.gd")
const Storage = preload("res://core/storage.gd")
const Ambience = preload("res://core/ambience.gd")
const Outings=preload("res://core/outings.gd")
var outings
const ScreenUI = preload("res://ui/screen.gd")
var stream
var light
var ground
var actor
var nav
var pilot
var store
var audio0
var camera:Camera3D
var river_view
var ui
var citylife
var street=preload("res://core/street.gd").new()
var bank=preload("res://core/night_shift.gd").new()
var title_shot
var rain_view
var state:="startup"
var elapsed_pad:=.0
var screen_return:="title"
var from_title:=false
var percent:=.0
var black:=.0
var title_caption:="牌坊街  ·  淮海路"
var start_ms:=0
var elapsed:=.0
var playtime:=.0
var scene_age:=.0
var time_day:=.0
var last_save:=.0
var delayed_save:=-1.
var can_save:=false
var options_opened:=false
var event_id:=-1
var volume_interest:=.0
var light_queue:=.0
var nearest_sounds:=Vector3.ZERO
var encounters:=[]
var pending_jump:=false
var arrival_name:=""
var pos_hint:=0.
var photo_mode:=Transform3D.IDENTITY
var photo_angle:=Vector2.ZERO
var photo_yaw:=.0
var photo_tilt:=.0
var photo_hide:=false
var photo_origin:=Vector3.ZERO
var photo_count:=0
var shutter:=false
var frame_ms:=.0
var intro_index:=0
var intro_clock:=.0
var fixed_time:=-1.
var queued_launch:=""
var qa
var qa_enabled:=false
var qa_args:=PackedStringArray()
var load_frames:=0
var day_phase:=.0
var move_guide:=false
var stopping:=false
var live_ready:=false
var prewarm:=false
var photo_target:=0.
var reenter:=false
var saving:=false
var debug_title:=""
var tour_started:=false
var stage:=""
const HOTKEYS=[KEY_W,KEY_A,KEY_S,KEY_D,KEY_UP,KEY_LEFT,KEY_DOWN,KEY_RIGHT,KEY_SPACE]
const SLIDES=[
	[Vector3(-3070.4,2.09,-497.11),Vector3(-3073.1,4.23,-523.41),Vector3(2.5,.53,-1.25),"牌坊街  ·  淮海路",.0,55.],
	[Vector3(-2990.4,2.641,-1104.2),Vector3(-3006.68,13.5,-1140.23),Vector3(3.3,1.64,-3.33),"崇法寺塔  ·  老城",.75,59.],
	[Vector3(2246.3,5.95,-1547.),Vector3(2285.,12.4,-1414.),Vector3(-4.24,1.72,7.08),"永城体育馆  ·  欧亚路",.42,45.],
	[Vector3(-455.,28.4,-1465.),Vector3(-344.,9.16,-1566.),Vector3(9.3,4.23,13.1),"沱河桥  ·  连栾线",.93,49.],
	[Vector3(4240.5,3.1,35.5),Vector3(4291.,4.11,-12.4),Vector3(3.74,1.9,2.52),"东方大道  ·  雪枫路",1.,54.]]
func _ready():
	start_ms=Time.get_ticks_msec()
	get_tree().auto_accept_quit=false
	qa_args=OS.get_cmdline_user_args()
	qa_enabled="--verify" in qa_args or "--bench" in qa_args or "--screens" in qa_args
	DisplayServer.window_set_min_size(Vector2i(900,506))
	DisplayServer.window_set_title("永城 · 老城与新城")
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	print("永城 | 启动 ",ProjectSettings.get_setting("application/config/version"),"  ",RenderingServer.get_video_adapter_name(),"  ",RenderingServer.get_current_rendering_method())
	store=Storage.new()
	store.setup("QA_01" if qa_enabled else "")
	if qa_enabled:
		# QA fixtures never read or overwrite a player's own profile.
		if "--profile-case" in qa_args:
			store.setup("QA_01_restart")
		else:
			store.snapshot={}
			store.stamp=""
			store.config=Storage.BASE.duplicate(true)
			store.fallback=false
			store.recovered=false
	var canvas:=CanvasLayer.new()
	canvas.name="双城界面"
	canvas.layer=10
	add_child(canvas)
	ui=ScreenUI.new()
	canvas.add_child(ui)
	ui.setup(self)
	percent=.055
	_boot()

func _boot():
	await get_tree().process_frame
	ground=Terrain.new()
	if not ground.setup():
		enter_state("error")
		return
	percent=.17
	light=Lighting.new()
	add_child(light)
	light.setup()
	light.target=.0
	camera=Camera3D.new()
	camera.near=.072
	camera.far=7020.
	camera.fov=58.
	add_child(camera)
	camera.current=true
	await get_tree().process_frame
	stream=Stream.new()
	add_child(stream)
	stream.setup(light.materials)
	if stream.data_errors>0 or not FileAccess.file_exists("res://world/walker_lin.yc") or not FileAccess.file_exists("res://world/performance.yc") or not stream.models.has("sedan"):
		enter_state("error")
		return
	percent=.32
	await get_tree().process_frame
	nav=Navigation.new()
	nav.build(ground)
	pilot=Pilot.new()
	actor=Explorer.new()
	add_child(actor)
	actor.setup(ground,stream,camera)
	nav.walking.rides=actor.rides
	actor.visible=false
	outings=Outings.new()
	outings.setup(self)
	actor.hint.connect(ui.announce)
	actor.sound.connect(_effect)
	actor.changed.connect(_queue_save)
	nav.arrived.connect(_arrived)
	nav.discovery.connect(_found)
	nav.zone_change.connect(_area)
	audio0=Ambience.new()
	add_child(audio0)
	audio0.setup()
	apply_settings()
	if DisplayServer.get_name()!="headless":
		river_view=preload("res://core/water_view.gd").new()
		add_child(river_view)
		river_view.setup(self)
		rain_view=preload("res://core/rain_view.gd").new()
		add_child(rain_view)
		rain_view.setup(self)
	if ResourceLoader.exists("res://core/life.gd"):
		citylife=load("res://core/life.gd").new()
		add_child(citylife)
		citylife.setup(self)
	title_shot=preload("res://core/title_shot.gd").new()
	add_child(title_shot)
	title_shot.setup(self)
	street.setup(self)
	bank.g=self
	percent=.5
	change_slide(0)
	if qa_enabled and ResourceLoader.exists("res://tests/validation.gd"):
		qa=load("res://tests/validation.gd").new()
		add_child(qa)
		qa.setup(self)
	live_ready=true

func _notification(what):
	if what==NOTIFICATION_WM_CLOSE_REQUEST:
		finish()
	elif what==NOTIFICATION_APPLICATION_FOCUS_OUT and not qa_enabled:
		if state=="play":
			manual_save(false)
			enter_state("pause")

func enter_state(value:String):
	state=value
	if actor:actor.guard=false
	scene_age=.0
	pending_jump=false
	var captured:bool=value in ["play","photo"]
	Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if captured and not qa_enabled else Input.MOUSE_MODE_VISIBLE
	Input.set_default_cursor_shape(Input.CURSOR_ARROW)
	if ui:ui.refresh()

func apply_settings():
	var c:Dictionary=store.config
	Engine.max_fps=c.limit
	if qa_enabled:
		Engine.max_fps=0
	elif DisplayServer.get_name()!="headless":
		var full:bool=DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN,DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
		if full!=bool(c.fullscreen):
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if c.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)
	if not actor:return
	actor.sensitivity=c.sensitivity
	actor.invert=c.invert
	audio0.music=c.music
	audio0.volume=c.volume
	if light.level!=c.quality or not options_opened:
		light.quality(c.quality)
		stream.set_quality(c.quality)
	options_opened=true
	if citylife:citylife.set_options(c)

func setup_time(value:float):
	light.target=value
	light.set_time(value)
	day_phase=.412 if value>.28 and value<.79 else (.59 if value>.5 else .10)

func time_name()->String:
	return "落日" if light.target>.27 and light.target<.79 else ("夜幕" if light.target>=.79 else "日间")

func swap_time(sunset:=false,cycle:=0):
	var value:=.572 if sunset else (1. if light.target<.79 else .0)
	if cycle!=0:
		var old:=1 if light.target>.27 and light.target<.79 else (2 if light.target>=.79 else 0)
		value=[.0,.572,1.][posmod(old+cycle,3)]
	light.target=value
	day_phase=.412 if value==.572 else (.59 if value>.79 else .1)
	if state=="title" or state=="settings" and title_shot.active:fixed_time=light.target
	if state=="settings":light.set_time(value)
	ui.announce("落日    ·    夕阳下的永城" if value==.572 else ("夜幕    ·    街灯亮起" if value>.79 else "日间    ·    日光下的永城"))
	_queue_save()

func toggle_option(key:String):
	var reverse:bool=key.ends_with("_prev")
	var what:=key.trim_suffix("_prev").trim_suffix("_next")
	var c:Dictionary=store.config
	var n:float=-1. if reverse else 1.
	match what:
		"quality":c.quality=posmod(int(c.quality+n),3)
		"volume","music":
			var r:float=snappedf(c[what]+n*.1,.1)
			if r>1.01:r=.0
			if r<-.001:r=1.
			c[what]=r
		"limit":
			var options:=[30,60,90,120]
			c.limit=options[posmod(options.find(c.limit)+int(n),4)]
		"sensitivity":
			c.sensitivity=snappedf(c.sensitivity+n*.15,.05)
			if c.sensitivity<.25:c.sensitivity=2.5
			if c.sensitivity>2.5:c.sensitivity=.25
		"time":swap_time(false,int(n))
		"reset_settings":store.config=Storage.BASE.duplicate(true)
		_:
			if c.has(what) and c[what] is bool:c[what]=not c[what]
			else:return
	apply_settings()
	store.save_settings()

func _effect(k:String):
	if audio0:audio0.play(k)

func _queue_save():
	if can_save:delayed_save=.8

func manual_save(show:=true)->bool:
	if not can_save or saving or not live_ready:return false
	saving=true
	var extra:Dictionary={"street":street.stats(),"seconds":playtime,"encounters":encounters,"photos":photo_count,"outings":outings.stats.duplicate(true)}
	var ok:bool=store.save(actor,nav,light.target,extra)
	if ok:
		last_save=0.
		delayed_save=-1.
		ui.saved_anim=1.47
		if show:
			_effect("save")
			ui.announce("进度已保存在本机")
	else:ui.announce("保存失败，请检查磁盘空间")
	saving=false
	return ok

func finish():
	if stopping:return
	stopping=true
	if can_save:manual_save(false)
	if store and live_ready:store.save_settings()
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	if audio0:audio0.shutdown()
	await get_tree().process_frame
	await get_tree().process_frame
	get_tree().quit()

func _area(zone:String):
	if state=="play" and elapsed>3.:
		ui.location(zone,{"老城":"崇法寺街道","新城":"东城区","联络路":"日月湖  ·  沱河"}.get(zone,""))

func _found(i:int):
	actor.district=i
	_queue_save()
	if elapsed<1.5:return
	if state=="play":
		_effect("collect")
		ui.location(nav.points[i].name,"足迹    %02d / %d     ·     %s"%[nav.visits.size(),nav.points.size(),nav.points[i].area])
		if nav.visits.size()>=nav.points.size():ui.announce("走遍双城    ·    已收集所有地点足迹")

func _arrived(i:int):
	_effect("ding")
	ui.announce("已到达   "+nav.destination)
	if pilot.active:
		pilot.active=false
		if actor.active>=0:actor.rides[actor.active].cruise=false

func change_slide(id:int):
	if id==0 and title_shot:
		title_shot.set_view()
		light_queue=.0
		return
	if title_shot:title_shot.stop()
	intro_index=id
	intro_clock=.0
	var point:Vector3=SLIDES[id][0]
	stream.request(Vector2(point.x,point.z),Vector2.ZERO,true)
	title_caption=SLIDES[id][3]
	camera.fov=SLIDES[id][5]
	camera.near=.117
	setup_time(SLIDES[id][4] if fixed_time<.0 else fixed_time)
	camera.look_at_from_position(point,SLIDES[id][1],Vector3.UP)
	light_queue=0.

func showcase(dt:float):
	if title_shot and title_shot.active:
		title_shot.step(dt)
		return
	intro_clock+=dt
	var s:Array=SLIDES[intro_index]
	var phase:=clampf(intro_clock/18.,.0,1.)
	var offset:Vector3=s[2]*smoothstep(.0,1.,phase)
	camera.look_at_from_position(s[0]+offset,s[1]+offset*.35,Vector3.UP)
	if intro_clock>=17.21:black=clampf((intro_clock-17.21)*1.41,.0,1.)
	elif stream.progress()>.844:black=move_toward(black,0.,dt*1.8)
	if intro_clock>=18.:
		black=1.
		change_slide((intro_index+1)%SLIDES.size())

func begin_play(place:=-1,loadgame:=true,landing:=Vector2.INF,look:=.0,place_name:=""):
	arrival_name=place_name
	if title_shot:title_shot.stop()
	if bank.stage!=0:bank.fail()
	street.arrival()
	outings.cancel()
	ui.flash_time=0.
	enter_state("traveling")
	percent=.0
	black=.0
	actor.visible=true
	ui.hidden_hud=false
	nav.cancel()
	pilot.active=false
	if citylife:citylife.clear_area()
	if not can_save:
		actor.reset_fleet()
		nav.visits=[]
		nav.show_way=true
		elapsed=.0
		act_reset()
		if not store.snapshot.is_empty():
			var data:Dictionary=store.snapshot
			actor.restore(data.game,store.fallback)
			var progress:Dictionary=data.get("guide",{}).duplicate(true)
			if not loadgame or store.fallback:
				progress.target=-1
			nav.restore(progress,actor)
			if not loadgame:
				# Choosing a different starting street only changes where the
				# walker stands. Keep parked rides, history and discoveries.
				actor.teleport(maxi(0,place))
			if store.fallback:
				ui.announce("地图已更新，保留足迹并回到安全起点")
			elif store.recovered:
				ui.announce("一份存档未通过校验，已读取上一次的有效记录")
			setup_time(clampf(data.get("time",.0),.0,1.))
			var extra:Dictionary=data.get("extra",{})
			if extra.get("street") is Dictionary:street.restore(extra.street)
			encounters=extra.get("encounters",[]).duplicate()
			if extra.get("outings") is Dictionary:outings.reset_stats(extra.outings)
			photo_count=int(extra.get("photos",0))
			playtime=float(extra.get("seconds",0.))
		else:
			actor.teleport(maxi(0,place))
			setup_time(1. if place==2 else .0)
		if place<0:place=maxi(0,actor.district)
	else:
		if place>=0:actor.teleport(place)
	if fixed_time>=.0:
		setup_time(fixed_time)
		fixed_time=-1.
	if place>=0:
		ui.sel=place
		nav.chosen=place
		actor.district=place
	if landing.is_finite():
		nav.cancel()
		actor.arrive(landing,look)
	actor.animate(.0,light.dusk)
	can_save=true
	from_title=false
	stream.request(actor.p,Vector2.ZERO,true)
	load_frames=0
	light_queue=0.
	pos_hint=0.
	nav.name_time=-1.
	nav.update(0.,actor.p,actor.face,actor.active>=0)
	_event_scan()
	_select_lamps(Vector2(camera.position.x,camera.position.z))

func act_reset():
	street.restore({})
	outings.reset_stats({})
	actor.travelled=.0
	actor.driven=.0
	actor.ridden=.0
	actor.swum=.0
	actor.zoom=1.
	actor.first_person=false
	playtime=.0
	photo_count=0
	encounters=[]

func to_title():
	if bank.stage!=0:bank.fail(false)
	outings.cancel()
	manual_save(false)
	can_save=false
	actor.visible=false
	if citylife:citylife.clear_area()
	change_slide(0)
	black=.95
	enter_state("title")

func open_map(start:bool):
	from_title=start
	enter_state("map")
	ui.go_map()

func game_action(cmd:String):
	if cmd=="":return
	if audio0:_effect("ui_exit" if cmd=="back" else "click")
	if cmd=="quit":
		finish()
		return
	if state=="journal" and ui.book.action(cmd):return
	if state=="map" and cmd in ["cancelnav","bike","auto","navigate","loop"]:outings.cancel()
	if state=="map" and ui.map_action(cmd):return
	match cmd:
		"start":begin_play(-1,true)
		"resume":enter_state("play")
		"night":
			enter_state("play")
			bank.enter()
		"choose":open_map(true)
		"title":to_title()
		"map":open_map(false)
		"journal":
			screen_return=state
			enter_state("journal")
			ui.book.open()
		"about","settings","help":
			screen_return=state
			enter_state(cmd)
		"back":
			if state in ["help","settings","about","journal"]:enter_state(screen_return)
			elif state=="map":
				if from_title:enter_state("title")
				else:enter_state("play")
			elif state=="pause":enter_state("play")
			elif state=="photo":end_photo()
		"photo":start_photo()
		"travel":
			begin_play(ui.sel,false)
			if ui.sel==2:light.target=1.
		"navigate":
			if from_title:
				begin_play(ui.sel,false)
			else:
				nav.place_target(ui.sel,actor.p,actor.active>=0)
				nav.show_way=true
				pilot.active=false
				ui.announce("已选定   "+nav.destination+"    ·    按 G 可收起指引")
				enter_state("play")
		"loop":
			if from_title:return
			nav.block_loop(actor.p)
			nav.show_way=true
			pilot.active=false
			ui.announce("向东绕行文化路、永兴街，再沿雪枫路返回")
			enter_state("play")
		"save":manual_save()
		_:
			if state=="settings":toggle_option(cmd)


func _input(event):
	if not ui:return
	if input_pad(event):return
	if state=="bank":
		if event is InputEventKey and event.pressed and not event.echo:
			if event.keycode==KEY_ESCAPE:bank.fail()
			elif event.keycode in [KEY_SPACE,KEY_ENTER,KEY_E]:bank.action()
		elif event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT and event.pressed:bank.action()
		return
	if state=="map" and ui.dest.intercept(event):return
	if event is InputEventKey and event.pressed and not event.echo:
		var key:int=event.keycode
		if key==KEY_F11 and live_ready:
			toggle_option("fullscreen")
			return
		if key==KEY_ESCAPE:
			if state=="play":enter_state("pause")
			elif state=="error":finish()
			elif state!="title":game_action("back")
			return
		if state=="journal" and key==KEY_B:
			game_action("back")
			return
		if state=="map" and key==KEY_M:
			game_action("back")
			return
		if state in ["startup","traveling"]:return
		if state=="photo":
			match key:
				KEY_P:end_photo()
				KEY_H:photo_hide=not photo_hide
				KEY_N:swap_time(event.shift_pressed)
				KEY_SPACE,KEY_ENTER:snapshot()
			return
		if state=="play":
			if street.recover>0.:return
			match key:
				KEY_M:open_map(false)
				KEY_B:game_action("journal")
				KEY_P:start_photo()
				KEY_F:
					if street.use():pilot.active=false
				KEY_E:street.strike()
				KEY_K:bank.enter()
				KEY_Y:
					title_shot.weather_on(not title_shot.weather)
					ui.announce("阵雨" if title_shot.weather else "雨停了")
				KEY_U:street.buy()
				KEY_L:street.paintwork()
				KEY_I:outings.shift_key()
				KEY_V,KEY_C:
					actor.first_person=not actor.first_person
					actor.cam_ready=false
				KEY_G:
					nav.show_way=not nav.show_way
					ui.announce("已隐藏方向图与路线" if not nav.show_way else "已显示方向图与路线")
				KEY_H:ui.hidden_hud=not ui.hidden_hud
				KEY_Q:inspect_nearby()
				KEY_R:
					outings.cancel(true)
					pilot.active=false
					actor.recover()
				KEY_N:swap_time(event.shift_pressed)
				KEY_T:assist()
				KEY_SPACE:pending_jump=true
				KEY_1,KEY_2:
					if actor.active<0:outings.cancel()
					var n:=1 if key==KEY_2 else 0
					if actor.find_parking(n):nav.attach_pin(actor.rides[n].p,actor.p,actor.rides[n].title(),n)
					elif actor.active>=0:ui.announce("请先停车下车")
				KEY_F1:
					screen_return="play"
					enter_state("help")
				KEY_F5:manual_save()
				KEY_F9:toggle_option("show_fps")
				KEY_X:
					actor.shoulder_side*=-1.
				KEY_HOME:
					actor.view=actor.face
					actor.tilt=.148
				KEY_J:
					if actor.active>=0:
						var v=actor.rides[actor.active]
						v.cruise=not v.cruise
						ui.announce("定速巡航已开启，方向仍由你控制" if v.cruise else "定速巡航已关闭")
			return
	if state in ["play","photo"]:
		if event is InputEventMouseButton and state=="play":
			if event.button_index==MOUSE_BUTTON_LEFT and event.pressed:street.strike()
			if event.button_index==MOUSE_BUTTON_RIGHT:
				actor.guard=event.pressed and actor.active<0 and not actor.swimming
		if event is InputEventMouseMotion and not qa_enabled:
			if state=="play":
				actor.rotate_camera(event.relative)
			else:
				photo_yaw+=event.relative.x*.00215*actor.sensitivity
				photo_tilt=clampf(photo_tilt+event.relative.y*.00215*actor.sensitivity,-1.54,1.54)
		if event is InputEventMouseButton and event.pressed:
			var scroll:=1. if event.button_index==MOUSE_BUTTON_WHEEL_UP else (-1. if event.button_index==MOUSE_BUTTON_WHEEL_DOWN else .0)
			if state=="play":
				actor.zoom=clampf(actor.zoom-scroll*.11,.48,2.11)
			else:
				camera.fov=clampf(camera.fov-scroll*3.,19.,96.)
				if event.button_index==MOUSE_BUTTON_LEFT:snapshot()
		return
	if state not in ["startup","traveling"]:
		game_action(ui.receive(event))

func assist():
	if outings.mode=="lap":
		ui.announce("计时环线需要手动驾驶，按 B 可以退出活动")
		return
	if pilot.active:
		pilot.active=false
		ui.announce("已接管车辆")
		return
	if actor.active<0:
		ui.announce("请先骑上摩托或坐进轿车")
		return
	var v=actor.rides[actor.active]
	if nav.target==-1:
		if actor.p.distance_to(Navigation.loc(nav.points[0].p))<75.:nav.place_target(7,actor.p)
		elif actor.p.distance_to(Navigation.loc(nav.points[7].p))<72.:nav.place_target(0,actor.p)
	if nav.arc_key=="" or nav.path.size()<2:
		ui.announce("辅助驾驶支持两城往返、新城环线和从东方大道去水岸的推荐路线")
		return
	var initial:float=nav.snap(actor.p,nav.arc_key!="loop" or nav.progress>132.)
	if nav.arc_key=="loop" and nav.progress<132. and initial>nav.total-64.:
		initial=.0
		nav.mark=0
		nav.progress=.0
		nav.cross_track=actor.p.distance_to(nav.path[0])
	if nav.cross_track>12.:
		ui.announce("先开到地图上的推荐路线附近，再按 T")
		return
	var direction:Vector2=actor.p.direction_to(nav.fetch(initial+8.))
	if direction.dot(v.forward())<-.04:
		ui.announce("请先调头，朝着推荐路线再按 T")
		return
	pilot.begin(nav,v)
	nav.show_way=true
	v.cruise=false
	ui.announce("辅助驾驶中，按 T、方向键或制动接管")

func _event_scan():
	var g=ground.guide
	var nearby:float=8.4
	event_id=-1
	var stove:=.0
	var p:Vector2=actor.p
	for i in g.event.size():
		var item0:Array=g.event[i]
		var sep:=p.distance_to(Vector2(item0[1],item0[2]))
		if sep<nearby:
			nearby=sep
			event_id=i
		if item0[0]=="buns":stove=maxf(stove,1.-smoothstep(3.,32.,sep))
	var river:=1.-smoothstep(25.,131.,p.distance_to(Vector2(3699.,1612.)))
	river=maxf(river,1.-smoothstep(49.,148.,p.distance_to(Vector2(-517.44,-352.3))))
	var green:=maxf(1.-smoothstep(60.,228.,p.distance_to(Vector2(4033.,122.))),1.-smoothstep(59.,176.,p.distance_to(Vector2(-2985.,-1112.))))
	nearest_sounds=Vector3(stove,river,green)

func inspect_nearby():
	if outings.handle_q():return
	if actor.active>=0:
		_effect("horn")
		return
	if event_id<0:
		ui.status.update_address()
		if not ui.status.around.is_empty():
			var site:Dictionary=ui.status.around
			ui.location(site.name,nav.active_road)
			ui.announce(site.desc+("    ·    楼群约 "+str(site.levels)+" 层" if site.has("levels") else ""))
			ui.flash_time=5.82
			_effect("ding")
			return
		ui.announce("走近学校、小区、商场或地标，按 Q 查看地点信息")
		return
	var item0:Array=ground.guide.event[event_id]
	if not item0[0] in encounters:
		encounters.append(item0[0])
		_queue_save()
	ui.location(item0[3],"足迹   /   "+str(encounters.size())+" 处街边见闻")
	ui.announce(item0[4])
	ui.flash_time=6.85
	_effect("bell" if item0[0]=="tower" else "ding")

func _select_lamps(p:Vector2):
	if light.dusk<.12:
		for l in light.spheres:l.visible=false
		return
	var near:=[]
	var group:=Terrain.index(p)
	for i in range(-1,2):
		for j in range(-1,2):
			var k:=Terrain.tag(group+Vector2i(i,j))
			for v in ground.guide.lights.get(k,[]):
				var dd:=p.distance_squared_to(Vector2(v[0],v[1]))
				if dd<3900.:near.append([dd,v])
	near.sort_custom(func(a,b):return a[0]<b[0])
	var count:int=mini(near.size(),[6,15,21][light.level])
	for i in light.spheres.size():
		var l=light.spheres[i]
		if i>=count:
			l.visible=false
			continue
		var entry:Array=near[i][1]
		var t:=clampi(int(entry[3]),0,8)
		l.position=Vector3(entry[0],entry[2],entry[1])
		l.light_color=Color(["ffe6b6","ffcd8b","ffb068","ffd69b","ffc27b","fde9cb","ffb775","a2cef2","ffc597"][t])
		l.light_energy=[5.62,2.72,2.91,2.51,2.46,3.67,5.82,4.68,7.16][t]*smoothstep(.12,1.,light.dusk)
		l.omni_range=[18.2,10.95,8.48,8.01,8.84,13.2,13.42,12.7,17.24][t]
		if t==4 and entry[2]>1.42:
			l.light_energy*=.226
			l.omni_range=4.6
		l.visible=true

func start_photo():
	photo_mode=camera.transform
	photo_yaw=actor.view
	photo_tilt=actor.tilt
	photo_origin=camera.position
	photo_hide=false
	photo_target=light.target
	enter_state("photo")

func move_photo(dt:float):
	var forward:=Vector3(sin(photo_yaw)*cos(photo_tilt),-sin(photo_tilt),-cos(photo_yaw)*cos(photo_tilt))
	var right:=Vector3(cos(photo_yaw),0.,sin(photo_yaw))
	var v:=_controls() if not qa_enabled else Vector2.ZERO
	var vec:Vector3=forward*v.y+right*v.x+Vector3.UP*float(int(Input.is_key_pressed(KEY_E))-int(Input.is_key_pressed(KEY_Q)))
	if qa_enabled:vec=Vector3.ZERO
	var dp:Vector3=vec.limit_length(1.)*dt*(19. if Input.is_key_pressed(KEY_SHIFT) else 4.76)
	var p:=photo_origin+(camera.position+dp-photo_origin).limit_length(106.)
	var floor0:float=ground.height(Vector2(p.x,p.z))
	p.y=clampf(p.y,maxf(-.51,floor0+.29),98.)
	camera.position=p
	camera.look_at(p+forward,Vector3.UP)
	stream.request(Vector2(p.x,p.z))

func end_photo():
	camera.transform=photo_mode
	actor.cam_ready=false
	enter_state("play")
	stream.request(actor.p,actor.horizontal,true)

func snapshot():
	if shutter:return
	shutter=true
	ui.queue_redraw()
	await RenderingServer.frame_post_draw
	var img:=get_viewport().get_texture().get_image()
	var name0:="永城_"+Time.get_datetime_string_from_system(false,true).replace(":","-").replace(" ","_")+"_%04d.png"%(photo_count+1)
	var file:String=store.camera_folder().path_join(name0)
	var ok:=img.save_png(file)
	shutter=false
	if ok==OK:
		photo_count+=1
		_effect("photo")
		ui.announce("已存入本机相册    "+name0)
		_queue_save()
	else:ui.announce("照片保存失败，请检查磁盘空间")

func _controls()->Vector2:
	var left:=Input.is_physical_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)
	var right:=Input.is_physical_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)
	var up:=Input.is_physical_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)
	var down:=Input.is_physical_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN)
	var out:=Vector2(float(int(right)-int(left)),float(int(up)-int(down)))
	if not Input.get_connected_joypads().is_empty():
		var j:=Input.get_connected_joypads()[0]
		var pad:=Vector2(Input.get_joy_axis(j,JOY_AXIS_LEFT_X),-Input.get_joy_axis(j,JOY_AXIS_LEFT_Y))
		if pad.length()>.225:out=pad
	return out

func _physics_process(dt:float):
	if not live_ready or stopping:return
	if state=="bank":
		bank.step(dt,Vector2.ZERO if qa_enabled else _controls())
		return
	if state!="play":return
	var test_begin:=Time.get_ticks_usec() if qa else 0
	var controls:=_controls() if not qa_enabled else Vector2.ZERO
	var sport:=Input.is_key_pressed(KEY_SHIFT) if not qa_enabled else false
	var brake:=Input.is_key_pressed(KEY_SPACE) if not qa_enabled else false
	actor.look_back=Input.is_key_pressed(KEY_TAB) and not qa_enabled
	if not qa_enabled and not Input.get_connected_joypads().is_empty():
		var pad:=Input.get_connected_joypads()[0]
		var rt:=Input.get_joy_axis(pad,JOY_AXIS_TRIGGER_RIGHT)
		var lt:=Input.get_joy_axis(pad,JOY_AXIS_TRIGGER_LEFT)
		sport=sport or rt>.66
		if actor.active>=0:
			if absf(rt-lt)>.13:controls.y=rt-lt
			brake=brake or Input.is_joy_button_pressed(pad,JOY_BUTTON_A)
	if qa and qa.has_method("control"):
		var commands=qa.control(dt)
		controls=commands[0]
		brake=commands[1]
		sport=commands[2]
	if pilot.active and (controls.length()>.1 or brake or actor.active<0):
		pilot.active=false
		ui.announce("已接管车辆")
	if pilot.active:
		var gap:=INF
		if citylife:gap=citylife.front_gap(actor.rides[actor.active])
		controls=pilot.input(nav,actor.rides[actor.active],dt,light.signal_time,gap)
		brake=pilot.target_speed<.08
		if not pilot.active:
			if not pilot.stopped_at_end:ui.announce("已退出辅助驾驶，请接管车辆")
			elif actor.p.distance_to(nav.point)>33.:ui.announce("车辆已靠近目的地，按 F 下车步行")
	if citylife:citylife.physics(dt)
	actor.step(dt,controls,sport,brake,pending_jump)
	street.tick(dt)
	bank.street_step(dt)
	if state!="play":return
	pending_jump=false
	nav.keep_driving=pilot.active or not outings.mode.is_empty()
	nav.update(dt,actor.p,actor.face,actor.active>=0)
	outings.tick(dt)
	elapsed+=dt
	playtime+=dt
	last_save+=dt
	if delayed_save>.0:delayed_save=maxf(0.,delayed_save-dt)
	if last_save>42. or delayed_save==.0:manual_save(false)
	pos_hint-=dt
	if pos_hint<=.0:
		pos_hint=.31
		_event_scan()
	if qa:qa.cpu_physics_us+=Time.get_ticks_usec()-test_begin

func _process(delta:float):
	if stopping or not ui:return
	var test_begin:=Time.get_ticks_usec() if qa else 0
	var dt:=minf(.067,delta)
	frame_ms=lerpf(frame_ms,delta*1000.,.08)
	scene_age+=dt
	elapsed_pad=maxf(.0,elapsed_pad-dt)
	if live_ready:
		var loading:bool=state in ["startup","traveling"]
		stream.upload(17300 if loading else 2490)
		if loading:
			percent=(.5+.50*stream.progress()) if state=="startup" else stream.progress()
			load_frames+=1
			if stream.all_ready() and load_frames>3:
				if state=="startup":
					print("首屏就绪 ",Time.get_ticks_msec()-start_ms," ms   cells=",stream.placed.size(),"  ",DisplayServer.get_name())
					enter_state("title")
					black=.68
				else:
					enter_state("play")
					black=.57
					var heading:String=nav.points[ui.sel].name if actor.p.distance_to(Navigation.loc(nav.points[ui.sel].p))<100. else nav.region
					ui.location(arrival_name if not arrival_name.is_empty() else heading,nav.region+"    /    "+nav.active_road)
					_queue_save()
		elif state=="title":showcase(dt)
		else:black=move_toward(black,.0,dt*2.)
		if state=="play":
			if not qa_enabled:pad_look(dt)
			if store.config.live_time:
				day_phase=fposmod(day_phase+dt/960.,1.)
				light.target=smoothstep(.32,.49,day_phase)*(1.-smoothstep(.79,.97,day_phase))
			light.tick(dt)
			actor.animate(dt,light.dusk)
			outings.draw_neighbours(dt)
			stream.request(actor.p,actor.horizontal)
		elif state=="photo":
			light.tick(dt)
			if not qa_enabled or "--pairs" not in qa_args:move_photo(dt)
		elif state in ["title","settings"]:light.tick(dt)
		if state in ["title","play","photo","traveling"]:
			light_queue-=dt
			if light_queue<=0.:
				light_queue=.137
				_select_lamps(Vector2(camera.position.x,camera.position.z))
			if citylife:citylife.render(dt)
			if river_view:river_view.refresh(dt)
			if rain_view:rain_view.refresh(dt)
		audio0.raining=title_shot.weather
		audio0.pursuit=street.heat>=1.
		audio0.tick(dt,actor,light.dusk,state=="title",state!="play",nearest_sounds.x,nearest_sounds.y,nearest_sounds.z)
	ui.tick(dt)
	if qa:
		qa.cpu_game_us+=Time.get_ticks_usec()-test_begin
		qa.tick(dt)

func input_pad(e:InputEvent)->bool:
	if e is InputEventJoypadMotion and state!="play" and state!="bank":
		if e.axis not in [JOY_AXIS_LEFT_Y,JOY_AXIS_LEFT_X]:return false
		if absf(e.axis_value)>.71 and elapsed_pad<=0.:
			var k:=KEY_DOWN if e.axis_value>.0 else KEY_UP
			if e.axis==JOY_AXIS_LEFT_X:k=KEY_RIGHT if e.axis_value>.0 else KEY_LEFT
			send_key(k)
			elapsed_pad=.192
		return true
	if not e is InputEventJoypadButton:return false
	ui.front.last_pad=true
	var code:int=e.button_index
	var button:Dictionary
	if state=="play":
		button={JOY_BUTTON_A:KEY_SPACE,JOY_BUTTON_B:KEY_E,JOY_BUTTON_X:KEY_Q,JOY_BUTTON_Y:KEY_F,JOY_BUTTON_START:KEY_ESCAPE,JOY_BUTTON_BACK:KEY_M,JOY_BUTTON_LEFT_STICK:KEY_C,JOY_BUTTON_RIGHT_STICK:KEY_H,JOY_BUTTON_DPAD_UP:KEY_K,JOY_BUTTON_DPAD_LEFT:KEY_1,JOY_BUTTON_DPAD_RIGHT:KEY_2,JOY_BUTTON_DPAD_DOWN:KEY_B,JOY_BUTTON_RIGHT_SHOULDER:KEY_I if actor.active>=0 else KEY_E}
		if code==JOY_BUTTON_LEFT_SHOULDER:
			actor.guard=e.pressed and actor.active<0
			return true
	else:
		button={JOY_BUTTON_DPAD_UP:KEY_UP,JOY_BUTTON_DPAD_DOWN:KEY_DOWN,JOY_BUTTON_DPAD_LEFT:KEY_LEFT,JOY_BUTTON_DPAD_RIGHT:KEY_RIGHT,JOY_BUTTON_A:KEY_ENTER,JOY_BUTTON_B:KEY_ESCAPE,JOY_BUTTON_START:KEY_ESCAPE,JOY_BUTTON_Y:KEY_F,JOY_BUTTON_LEFT_SHOULDER:KEY_MINUS,JOY_BUTTON_RIGHT_SHOULDER:KEY_EQUAL}
	if e.pressed and button.has(code):send_key(button[code])
	return true

func send_key(k:int):
	var e:=InputEventKey.new()
	e.keycode=k
	e.physical_keycode=k
	e.pressed=true
	_input(e)

func pad_look(dt:float):
	var ids:=Input.get_connected_joypads()
	if ids.is_empty():return
	var v:=Vector2(Input.get_joy_axis(ids[0],JOY_AXIS_RIGHT_X),Input.get_joy_axis(ids[0],JOY_AXIS_RIGHT_Y))
	if v.length()>.16:actor.rotate_camera(v*dt*890.)
