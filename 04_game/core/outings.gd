class_name CityOutings
extends RefCounted

# Optional activities never change the game's free-travel routes.
const Nav=preload("res://core/guide.gd")
const Ride=preload("res://core/ride.gd")
const Walker=preload("res://core/walker.gd")
const STATS={"shifts":0,"earnings":0,"deliveries":0,"delivery_best":0.,"bike":0,"bike_best":0.,"car":0,"car_best":0.}
const BUNS:=Vector2(-3132.16,-522.811)
const ARCH:=Vector2(-3064.99,-513.91)
const FRONT:=Vector2(-3060.14,-568.33)
const TARGETS=[.087,.171,.264,.335,.406,.455,.54,.627,.724,.804,.901,.973]
var game
var stats:Dictionary=STATS.duplicate(true)
var mode:=""
var station:=0
var carried:=false
var seconds:=0.
var running:=false
var in_car:=-1
var last_road:=.0
var gates_done:=0
var last_hint:=.0
var prompt:=""
var target_point:=Vector2.ZERO
var record_label:=""
var row:=""
var course:=PackedVector2Array()
var marks:=PackedFloat32Array()
var total:=.0
var guide_rev:=0
var remaining:=.0
var hint_elapsed:=.0
var neighbours:=[]
var neighbours_home:=PackedVector2Array()
var handover:=.0
var show_thanks:=.0
var delivery_heading:=.0
var job=preload("res://core/errands.gd").new()

func prepare_neighbours():
	if neighbours.size()==2:
		for person in neighbours:
			person.visible=false
			person.carry(0)
		return
	var ground=game.ground
	for i in 2:
		var target:Vector2=FRONT if i==0 else ARCH
		var obj=Walker.new()
		game.add_child(obj)
		obj.build(game.stream,false,11 if i==0 else 34,Color("b4533a" if i==0 else "2f847c"))
		var options:=[Vector2(-.33,1.13),Vector2(.32,-1.105),Vector2(.695,-.758),Vector2(.067,1.55)] if i==0 else [Vector2(1.35,.238),Vector2(-1.349,-.451),Vector2(1.283,.667)]
		var p:=target+Vector2(.0,1.)
		for offset in options:
			if ground.clear(target+offset,.413,false):
				p=target+offset
				break
		neighbours_home.append(p)
		obj.position=Vector3(p.x,ground.height(p)+.013,p.y)
		obj.visible=false
		neighbours.append(obj)

func draw_neighbours(dt:float):
	if neighbours.is_empty():return
	var active:=mode=="breakfast"
	if not active and show_thanks<=.0:return
	if show_thanks>.0:show_thanks=maxf(.0,show_thanks-dt)
	handover=maxf(.0,handover-dt)
	for i in neighbours.size():
		var local:CityWalker=neighbours[i]
		var q:=neighbours_home[i]
		var delta:Vector2=game.actor.p-q
		var dist:=delta.length()
		var receiving:bool=active and station==i+1
		var done:bool=(active and station>i+1) or (not active and show_thanks>.0)
		var visible0:bool=(active or show_thanks>.0) and dist<52. and game.store.config.crowd and game.actor.visible
		var alpha:=1.-smoothstep(34.,52.,dist)
		if not active:alpha*=smoothstep(.0,.838,show_thanks)
		local.visible=visible0 and alpha>.009
		if not local.visible:continue
		var head_angle:=atan2(delta.x,delta.y)
		var offset:=wrapf(head_angle-local.rotation.y,-PI,PI)
		local.rotation.y=lerp_angle(local.rotation.y,head_angle,1.-exp(-dt*3.87))
		local.greeting=move_toward(local.greeting,1. if (receiving and dist>2.42 and dist<19.) or (done and handover>.0) else .0,dt*2.94)
		local.reaching=move_toward(local.reaching,1. if receiving and dist<2.42 else .0,dt*4.51)
		if done and local.load_count==0:local.carry(1)
		local.stand(dt,.0,offset*.35,false,.0,.0)
		if handover>.0 and done:local.nod(.163*sin((1.589-handover)*PI*2.))
		var prev:float=local.get_meta("alpha",-2.)
		if is_equal_approx(alpha,prev) and (prev>.999 or absf(prev-alpha)<.01):continue
		local.model.set_instance_shader_parameter("dissolve",1.-alpha)
		for item in local.get_children():
			if item is MeshInstance3D:item.set_instance_shader_parameter("dissolve",1.-alpha)
		local.set_meta("alpha",alpha)

func setup(g):
	game=g
	reset_stats({})

func reset_stats(data:Dictionary):
	stats=STATS.duplicate(true)
	for k in STATS:
		if data.has(k) and TownStorage.number(data[k]):
			stats[k]=maxf(.0,data[k]) if k.ends_with("_best") else maxi(0,int(data[k]))

static func format_time(t:float)->String:
	var value:=maxi(0,roundi(t*10.))
	return "%02d:%02d.%d"%[floori(value/600.),floori(value/10.)%60,value%10]

func cancel(notify:=false):
	if mode=="shift":job.dismiss(game)
	if mode.is_empty():
		if show_thanks>.0:
			show_thanks=.0
			for local in neighbours:local.visible=false
		return
	mode=""
	if game.actor.rider:game.actor.rider.carry(0)
	for local in neighbours:local.visible=false
	handover=.0
	show_thanks=.0
	prompt=""
	running=false
	carried=false
	row=""
	game.nav.cancel()
	game.pilot.active=false
	if notify:game.ui.announce("已结束活动，可以自由漫游")
	game._queue_save()

func start(n:int):
	cancel()
	var a=game.actor
	seconds=0.
	station=0
	gates_done=0
	last_hint=.0
	last_road=.0
	prompt=""
	running=false
	record_label=""
	game.begin_play(2 if n==0 else 7,false)
	game.nav.show_way=true
	game.ui.hidden_hud=false
	if n==0:
		mode="breakfast"
		carried=false
		handover=.0
		show_thanks=.0
		prepare_neighbours()
		game.setup_time(.0)
		set_delivery(0)
		return
	mode="lap"
	in_car=n-1
	var v=a.rides[in_car]
	var other=a.rides[1-in_car]
	var pts:Array=game.ground.guide.trails.loop
	var origin:=Nav.loc(pts[0])
	var dir:=origin.direction_to(Nav.loc(pts[2]))
	# Keep the complete racing line free, even after the other vehicle was
	# left at a bend or a checkpoint during an earlier session.
	if distance_from_lap(other.p,pts)<4.17:
		stow_vehicle(other)
	v.park()
	v.place(origin,Ride.heading(dir))
	v.safe_pos=origin
	v.safe_yaw=v.yaw
	a.lock_action=.0
	a.interact(in_car)
	a.cam_ready=false
	a.previous_pos=a.p
	game.nav.block_loop(a.p)
	game.nav.just_selected=false
	guide_rev=game.nav.route_changed
	course=game.nav.path.duplicate()
	marks=game.nav.distances.duplicate()
	total=game.nav.total
	target_point=game.nav.fetch(total*TARGETS[0])
	remaining=total
	row="汽车环游" if in_car==1 else "两轮环游"
	game.ui.announce("向东起步开始计时。途中按路线行驶，回到东方大道。")
	game._queue_save()

func distance_from_lap(p:Vector2,pts:Array)->float:
	var d2:=INF
	for i in range(1,pts.size()):
		var q:=Geometry2D.get_closest_point_to_segment(p,Nav.loc(pts[i-1]),Nav.loc(pts[i]))
		d2=minf(d2,p.distance_squared_to(q))
	return sqrt(d2)

func stow_vehicle(ride):
	# These are the empty stalls in the avenue's second parking bay. The
	# sidewalk drops at the cut-throughs and the bicycle lane stays open.
	var normal:=Vector2(.15880871,-.98730937)
	var saved:=false
	for pos in [Vector2(4363.801,58.718),Vector2(4372.328,60.09),Vector2(4375.17,60.547),Vector2(4380.86,61.46),Vector2(4333.073,9.708)]:
		var dir:=normal if pos.y>20. else -normal
		if not game.ground.vehicle_clear(pos,dir,ride.car):continue
		if not game.ground.vehicle_clear(pos+dir*2.,dir,ride.car):continue
		ride.park()
		ride.place(pos,Ride.heading(dir))
		saved=true
		break
	if not saved:
		# The avenue may have changed since a save was made. Never park a
		# second vehicle ahead of the start, behind it or on the return line.
		ride.park()
		var q:=Vector2(-3052.45,-498.75)
		if ride.car:q=Vector2(-3033.94,-494.08)
		ride.place(q,deg_to_rad(-74.82))
	ride.safe_pos=ride.p
	ride.safe_yaw=ride.yaw

func set_delivery(index:int):
	station=index
	var q:Vector2=[BUNS,FRONT,ARCH][index]
	var label:String=["取餐 · 煎包摊","送到青石巷口","送到牌坊街南口"][index]
	target_point=q
	game.nav.attach_pin(q,game.actor.p,label)
	if index==1:
		var pts:=PackedVector2Array([game.actor.p,Vector2(-3131.7,-520.32),Vector2(-3109.41,-514.76)])
		var lane:Array=game.ground.guide.lanes[0]
		for i in range(lane.size()-2,0,-1):pts.append(Nav.loc(lane[i]))
		game.nav.set_polyline(pts)
	elif index==2:
		game.nav.set_polyline(PackedVector2Array([game.actor.p,Vector2(-3052.82,-566.03),ARCH]))
	guide_rev=game.nav.route_changed
	row=["热锅出摊","送到巷口","送到牌坊"][index]
	prompt=""
	remaining=game.actor.p.distance_to(target_point)
	game._queue_save()

func close_enough()->bool:
	return mode=="breakfast" and game.actor.active<0 and game.actor.p.distance_to(target_point)<(5.45 if station==0 else 4.72)

func handle_q()->bool:
	if mode=="shift":return exchange()
	if not close_enough():return false
	var id:String=["buns","alley","arch_s"][station]
	if not id in game.encounters:game.encounters.append(id)
	if station==0:
		running=true
		carried=true
		game.actor.rider.carry(2)
		game._effect("ding")
		game.ui.announce("两份热煎包装好了。沿淮海路向东走，左转进青石巷。")
		set_delivery(1)
	elif station==1:
		game.actor.rider.carry(1)
		handover=1.589
		game._effect("ding")
		game.ui.announce("第一份送到。沿巷子出街，右转往南口走。")
		set_delivery(2)
	else:complete()
	return true

func complete():
	var breakfast:=mode=="breakfast"
	var times:="deliveries" if breakfast else ("car" if in_car==1 else "bike")
	var key:="delivery_best" if breakfast else times+"_best"
	stats[times]=int(stats[times])+1
	var personal:bool=stats[key]<=.0 or stats[key]>seconds
	if personal:stats[key]=maxf(.1,seconds)
	var msg:="两份煎包都送到了" if breakfast else (row+"一周")
	cancel()
	if breakfast:
		handover=1.589
		show_thanks=4.21
	game.ui.location(msg,"用时    "+format_time(seconds)+"      ·      "+("个人最佳" if personal else "已完成 "+str(stats[times])+" 次"))
	game.ui.announce("按 B 查看街巷手记与用时记录")
	game._effect("collect")
	game.manual_save(false)

func tick(dt:float):
	if mode=="":return
	var a=game.actor
	var nav=game.nav
	if mode=="shift":
		shift_step(dt)
		return
	if nav.route_changed!=guide_rev:
		cancel(true)
		return
	last_hint=maxf(.0,last_hint-dt)
	if mode=="breakfast":
		if a.active>=0:
			cancel()
			game.ui.announce("送早餐需要步行，已结束这次活动")
			return
		if running:seconds+=dt
		remaining=a.p.distance_to(target_point)
		prompt=["取两份水煎包","交给巷口街坊","交给牌坊旁的街坊"][station] if close_enough() else ""
		return
	if a.active!=in_car:
		cancel(true)
		return
	if not running:
		if a.current_speed<.68:return
		running=true
		game._effect("ding")
	seconds+=dt
	if nav.cross_track>58.:
		if last_hint<=.0:
			game.ui.announce("偏离环线，按地图上的路线返回")
			last_hint=5.
		return
	# Every gate is checked in order. Crossing an adjacent parallel carriageway
	# or a shared endpoint cannot finish the loop early.
	if gates_done<TARGETS.size():
		if a.p.distance_to(target_point)<23. and absf(nav.progress-total*TARGETS[gates_done])<58.:
			gates_done+=1
			if gates_done<TARGETS.size():target_point=nav.fetch(total*TARGETS[gates_done])
			else:target_point=course[-1]
			if gates_done%3==0:game._effect("ding")
	elif a.p.distance_to(course[-1])<10.25 and nav.progress>total-25.:
		complete()
		return
	remaining=maxf(.0,total-nav.progress)
	if gates_done>0 and gates_done<TARGETS.size() and nav.progress>total*TARGETS[gates_done]+81. and last_hint<=.0:
		game.ui.announce("漏过一个路段，回到前一个标记继续环游")
		last_hint=6.

func shift_key():
	if mode=="shift":
		cancel(true)
		return
	var a=game.actor
	if mode!="" or game.bank.stage!=0:
		game.ui.announce("请先结束当前活动")
		return
	if a.active<0 or a.current_speed>.7 or game.pilot.active:
		game.ui.announce("骑车或开车，停稳后按 I 接单")
		return
	if game.street.heat>=1.:
		game.ui.announce("先摆脱追捕，再接单")
		return
	cancel()
	in_car=a.active
	job.choose(a.rides[in_car],a.p)
	mode="shift"
	seconds=.0
	station=0
	running=true
	row=job.role
	game.nav.show_way=true
	game.ui.hidden_hud=false
	next_stop()
	game.ui.announce(row+"    到站停稳按 Q 交接    I 结束")

func next_stop():
	target_point=job.location(station)
	game.nav.attach_pin(target_point,game.actor.p,job.stops[station],-1,true)
	guide_rev=game.nav.route_changed
	prompt=""
	remaining=game.actor.p.distance_to(target_point)
	game._effect("ding")

func shift_step(dt:float):
	var a=game.actor
	if a.active!=in_car or a.rides[in_car].kind!=job.model or game.nav.target!=-2 or game.nav.pin.distance_to(target_point)>.51:
		cancel(true)
		return
	seconds+=dt
	remaining=a.p.distance_to(target_point)
	prompt=""
	job.curb(game,dt)
	if mode=="shift" and remaining<job.radius:
		prompt=job.action(station) if a.current_speed<.7 else "请先停稳"

func exchange()->bool:
	var a=game.actor
	if a.active!=in_car or game.nav.target!=-2 or a.p.distance_to(target_point)>=job.radius:return false
	if a.current_speed>=.7:
		game.ui.announce("停稳后再交接")
		return true
	if game.street.heat>=1.:
		game.ui.announce("追捕中，暂时无法交接")
		return true
	job.dismiss(game,true)
	station+=1
	if station<job.stops.size():
		next_stop()
		game.ui.announce("下一站    "+str(job.stops[station]))
	else:
		game.street.cash+=job.reward
		stats.shifts+=1
		stats.earnings+=job.reward
		cancel()
		game.ui.location(job.role+"完成","到站 %d 处     ·     用时 %s     ·     ＋￥%d"%[job.stops.size(),format_time(seconds),job.reward])
		game._effect("collect")
		game.manual_save(false)
	return true

