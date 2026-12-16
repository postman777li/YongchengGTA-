class_name CityExplorer
extends Node3D

const Ride=preload("res://core/ride.gd")
const Walker=preload("res://core/walker.gd")
const Terrain=preload("res://core/ground.gd")
signal hint(message:String)
signal sound(key:String)
signal changed
const Fleet=preload("res://core/fleet.gd")
const LIMIT_CARS:=16
var stream0
var env
var action_time:=.0
var swing_side:=1.
var stun:=.0
var shove:=Vector2.ZERO
var guard:=false
var shake:=.0
var rides:=[]
var active:=-1
var p:=Vector2.ZERO
var horizontal:=Vector2.ZERO
var y:=0.
var safe:=Vector2.ZERO
var safe_move:=0.
var safe_time:=0.
var local_floor:=0.
var v_y:=0.
var face:=0.
var view:=0.
var tilt:=.145
var distance:=4.32
var zoom:=1.
var last_look:=0.
var swimming:=false
var jumping:=false
var wet:=.0
var stamp:=.0
var on_ground:=true
var allow_jump:=0.
var jump_buffer:=.0
var last_step:=.0
var step_timer:=0.
var pressed_back:=.0
var travelled:=.0
var ridden:=.0
var driven:=.0
var swum:=.0
var previous_pos:=Vector2.ZERO
var first_person:=false
var lock_action:=.0
var crowd_contact:=.0
var notice_timer:=.0
var rider:CityWalker
var camera:Camera3D
var cam_distance:=4.3
var cam_aim:=Vector3.ZERO
var cam_fov:=61.
var cam_ready:=false
var district:=-1
var invert:=false
var sensitivity:=1.
var look_back:=false
var current_speed:=0.
var recent_swim:=.0
var movement:=.0
var onboard:=.0
var mirror:SubViewport
var mirror_camera:Camera3D
var mirror_plane:MeshInstance3D
var mirror_gap:=.0
var windshield_clock:=.0
var boarding:CityRide
var boarding_time:=.0
var boarding_span:=.0
var boarding_enter:=false
var onfoot_world:=Vector3.ZERO
var board_from:=Vector3.ZERO
var pov_active:=false
var shoulder_side:=1.
var drive_camera:=0.
var free_motion:=false
var light_level:=0.
var last_surface:=0

func setup(g,stream,cam:Camera3D):
	env=g
	stream0=stream
	if stream:stream.taken=env.taken
	camera=cam
	for i in 2:
		var v=Ride.new()
		v.setup(g,i==1,g.guide.spawns[i])
		rides.append(v)
		if stream:v.attach(stream,self)
	if stream:
		rider=Walker.new()
		add_child(rider)
		rider.build(stream)
		rider.ground=env
	teleport(0)

func pos3()->Vector3:
	return Vector3(p.x,y,p.y)

func mode()->String:
	if active==1:return "驾驶"
	if active==0:return "骑行"
	if swimming:return "游泳"
	if wet>.045:return "涉水"
	if not on_ground:return "跳跃"
	return "跑步" if current_speed>3. else "步行"

func teleport(i:int):
	var entry:Dictionary=env.guide.places[clampi(i,0,env.guide.places.size()-1)]
	var dest:=Vector2(entry.spawn[0],entry.spawn[1])
	arrive(dest,deg_to_rad(entry.yaw))
	tilt={0:-.039,1:-.221,4:.108,6:-.138,11:-.201}.get(i,.116)

func arrive(dest:Vector2,bearing:float):
	_skip_boarding()
	if rider:rider.reset_pose()
	if active>=0:
		rides[active].park()
		active=-1
	p=free_point(dest)
	safe=p
	previous_pos=p
	local_floor=env.height(p)
	y=local_floor
	swimming=false
	jumping=false
	on_ground=true
	horizontal=Vector2.ZERO
	v_y=0.
	wet=0.
	movement=0.
	face=bearing
	view=face
	tilt=.063
	last_look=0.
	cam_ready=false
	current_speed=0.
	env.prefetch(p)
	changed.emit()

func free_point(dest:Vector2)->Vector2:
	for dist in [.0,.55,1.1,1.75,2.3,3.,5.,7.,12.,17.]:
		for j in (1 if dist==.0 else 12):
			var q:Vector2=dest+Ride.bearing(j*TAU/12.)*dist
			if not env.clear(q,.38) or env.terrain_code(q)==3:continue
			if blocked_by_ride(q):continue
			return q
	return dest

func blocked_by_ride(point:Vector2)->bool:
	for i in rides.size():
		if i==active:continue
		var d:=point.distance_squared_to(rides[i].p)
		if d>13.:continue
		var gap:float=rides[i].width+.302
		if rides[i].near_dist(point)<gap:return true
	return false

func reset_fleet():
	_skip_boarding()
	active=-1
	while rides.size()>2:
		var v=rides.pop_back()
		if v.root:v.root.queue_free()
	for i in 2:
		var v=rides[i]
		v.park()
		v.place(v.spawn,v.start_yaw)
		var default0:="byd" if i==1 else "roadster"
		if v.kind!=default0 or v.origin_key!=Fleet.NONE or (i==1 and v.paint!=Color("315566")):
			v.set_model(default0,Color("315566") if i==1 else Color.WHITE)
	if not env.taken.is_empty():
		env.taken.clear()
		if stream0:stream0.sync_parking()

func extra_ride(car:bool):
	var v=Ride.new()
	v.setup(env,car,env.guide.spawns[1 if car else 0])
	if stream0:v.attach(stream0,self)
	rides.append(v)
	return v

func release_oldest():
	if rides.size()<LIMIT_CARS:return
	var ix:=-1
	var far:=0.
	# Retain vehicles parked close to the player, including the original two.
	for i in range(2,rides.size()):
		var q=rides[i]
		var d:=p.distance_squared_to(q.p)
		if d>far:
			ix=i
			far=d
	if ix<0:return
	var v=rides.pop_at(ix)
	if v.root:v.root.queue_free()
	if v.origin_key!=Fleet.NONE:
		env.taken.erase(v.origin_key)
		if stream0:stream0.sync_parking(Vector2(v.origin_key)*.01)

func acquire(item:Dictionary)->bool:
	if active>=0 or swimming or lock_action>.0 or stun>.0 or item.is_empty():return false
	var slot:=0 if Fleet.foot(item.kind) else 1
	var key:Vector2i=item.get("key",Fleet.NONE)
	if key!=Fleet.NONE:
		if env.taken.has(key):return false
		env.taken[key]=true
	var fp:Vector2=item.p
	var d:Vector2=item.d
	var spec:=Fleet.specs(item.kind)
	# A large replacement car in a very tight parking space may need a small
	# nudge to clear a kerb. Prefer the exact position, then its own bay.
	var dest:=Vector2.INF
	for offset in [.0,.14,-.14,.32,-.32,.61,-.61,.91,-.91,1.26,-1.26,1.81,-1.81,2.36,-2.36,3.26,-3.26,4.02,-4.02,5.3,-5.3]:
		for lateral in ([.0] if offset==.0 else [.0,.175,-.175,.39,-.39]):
			var q:Vector2=fp+d*offset+Vector2(-d.y,d.x)*lateral
			if not env.vehicle_clear(q,d,slot==1,spec[0]-.027,spec[1]*.958):continue
			var crowded:=false
			for v in rides:
				if v.near_dist(q)<v.width+float(spec[0])+.04:crowded=true
			if crowded:continue
			dest=q
			break
		if dest.is_finite():break
	if not dest.is_finite():
		# If the bay opens sideways, look along the street instead.
		for radius in [1.,2.,3.,4.,5.,6.7,8.1,10.2,12.8,16.]:
			for j in 20:
				var a:=TAU*float(j)/20.
				var q:Vector2=fp+Ride.bearing(a)*radius
				if q.distance_to(p)<.4 or blocked_by_ride(q):continue
				if not env.vehicle_clear(q,d,slot==1,spec[0]-.027,spec[1]*.958):continue
				dest=q
				break
			if dest.is_finite():break
	if not dest.is_finite():
		if key!=Fleet.NONE:env.taken.erase(key)
		hint.emit("此处没有可驶出的空间")
		return false
	release_oldest()
	var v=extra_ride(slot==1)
	v.set_model(item.kind,item.paint,key)
	v.place(dest,Ride.heading(d))
	v.safe_pos=dest
	v.safe_yaw=v.yaw
	v.spawn=dest
	v.start_yaw=v.yaw
	if key!=Fleet.NONE and stream0:stream0.sync_parking(fp)
	var ok:=interact(rides.size()-1)
	if ok:
		v.velocity=clampf(float(item.get("speed",0.)),0.,v.engine_limit)
		if v.velocity>1.52:_skip_boarding()
		v.wheel_spin=float(item.get("spin",0.))
		v.pedals=float(item.get("phase",0.))
		horizontal=v.fwd_speed()
		current_speed=absf(v.velocity)
	return ok

func closest()->int:
	if active>=0:return active
	var result:=-1
	var nearest:=3.95
	for i in rides.size():
		var d:float=rides[i].near_dist(p)
		if d>nearest:continue
		var test:=p.lerp(rides[i].p,.5)
		if not env.clear(test,.10):continue
		nearest=d
		result=i
	return result

func _mirror_setup():
	mirror=SubViewport.new()
	mirror.name="RearView"
	mirror.size=Vector2i(472,153)
	mirror.render_target_update_mode=SubViewport.UPDATE_DISABLED
	mirror.screen_space_aa=Viewport.SCREEN_SPACE_AA_FXAA
	mirror.positional_shadow_atlas_size=0
	mirror.use_debanding=false
	mirror.disable_3d=false
	mirror.gui_disable_input=true
	add_child(mirror)
	mirror_camera=Camera3D.new()
	mirror.add_child(mirror_camera)
	mirror_camera.cull_mask=1|2|4
	mirror_camera.fov=31.
	mirror_camera.near=.175
	mirror_camera.far=232.
	mirror_camera.current=true
	mirror_plane=MeshInstance3D.new()
	mirror_plane.name="InteriorReflection"
	mirror_plane.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mirror_plane.layers=1<<19
	var pane:=QuadMesh.new()
	pane.size=Vector2(.23,.069)
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://shaders/rearview.gdshader")
	mat.set_shader_parameter("rear_camera",mirror.get_texture())
	pane.material=mat
	mirror_plane.mesh=pane
	add_child(mirror_plane)

func _cockpit(dt:float,enable:bool):
	if enable and active==1 and rides[1].column and is_inside_tree() and camera and DisplayServer.get_name()!="headless":
		if not mirror:_mirror_setup()
		var car=rides[1]
		var basis0:Transform3D=car.root.transform*car.pivot.transform
		mirror_plane.visible=true
		mirror_plane.transform=basis0*Transform3D(Basis.IDENTITY,Vector3(.0,car.windshield.z-.226,.412))
		mirror_gap-=dt
		if mirror_gap<=.0:
			mirror_camera.transform=basis0*Transform3D(Basis(Vector3.RIGHT,-.074),Vector3(.24,1.16,-2.888))
			mirror.render_target_update_mode=SubViewport.UPDATE_ONCE
			mirror_gap=.028
	elif mirror:
		mirror_plane.visible=false
		mirror_gap=.0
	if stream0 and active==1 and rides[1].wipers:
		var dose=stream0.material_list[1].get_shader_parameter("downpour")
		var weather:=float(dose) if dose!=null else .0
		if weather>.05 or windshield_clock>.0:
			var last:=windshield_clock
			windshield_clock=fposmod(windshield_clock+dt*(.624+weather*.23),1.)
			if last>windshield_clock and weather<=.05:windshield_clock=.0
			var wave:=sin(PI*smoothstep(.0,.92,windshield_clock))
			rides[1].wipe(wave)

func _skip_boarding():
	if is_instance_valid(boarding):
		boarding.aperture=.0
		if boarding.root:boarding.pose(light_level)
	boarding=null
	boarding_time=.0
	boarding_span=.0

func _begin_boarding(car,entering:bool,point:Vector3):
	_skip_boarding()
	if not rider or not car.root or not car.column or first_person:return
	var xf:Transform3D=car.root.transform*car.pivot.transform
	onfoot_world=point
	board_from=xf.affine_inverse()*point
	if absf(board_from.z)>1.94 or absf(board_from.x)>2.82 or absf(board_from.x)<.755:return
	boarding=car
	boarding_enter=entering
	boarding_time=.0
	boarding_span=1.048 if entering else .89
	boarding.access_side=1 if board_from.x>=.0 else -1
	boarding.aperture=.0

func _board_tick(dt:float):
	if not is_instance_valid(boarding):return
	boarding_time+=dt
	if boarding_time>=boarding_span or first_person or absf(boarding.velocity)>1.52:
		_skip_boarding()
		return
	var f:=clampf(boarding_time/boarding_span,.0,1.)
	var t:=f if boarding_enter else 1.-f
	boarding.aperture=smoothstep(.09,.38,t)*(1.-smoothstep(.713,.981,t))

func interact(force_id:=-1)->bool:
	if lock_action>0.:return false
	if active<0:
		var which:=closest() if force_id<0 else force_id
		if which<0:
			hint.emit("靠近车辆、自行车或电动车后按 F")
			return false
		if swimming:return false
		if which>1:
			var slot:=1 if rides[which].car else 0
			var last=rides[slot]
			rides[slot]=rides[which]
			rides[which]=last
			which=slot
		active=which
		var v=rides[which]
		v.active=true
		v.velocity=0.
		v.idle=0.
		_begin_boarding(v,true,pos3())
		p=v.p
		y=v.vertical
		view=v.yaw
		face=view
		tilt=.197 if v.car else .152
		drive_camera=tilt
		horizontal=Vector2.ZERO
		on_ground=true
		swimming=false
		jumping=false
		v_y=0.
		last_look=.0
		sound.emit("bell" if v.kind=="cycle" else ("open" if v.car else "start"))
		hint.emit(v.title()+"     W 加速    S 减速    空格 制动    F 下车")
	else:
		var v=rides[active]
		if absf(v.velocity)>1.89:
			hint.emit("请先按住空格停车，再按 F 下车")
			return false
		var location:Vector2=v.exit_point()
		if not location.is_finite():
			hint.emit("两侧空间不足，向前挪一点再下车")
			return false
		v.park()
		active=-1
		p=location
		y=env.height(p)
		_begin_boarding(v,false,pos3())
		safe=p
		face=v.yaw
		view=face
		tilt=.149
		horizontal=Vector2.ZERO
		v_y=0.
		sound.emit("open" if v.car else "switch")
	current_speed=0.
	previous_pos=p
	cam_ready=false
	lock_action=boarding_span if boarding else .35
	changed.emit()
	return true

func recover():
	if active>=0:
		rides[active].reset()
		p=rides[active].p
		y=rides[active].vertical
		face=rides[active].yaw
		view=face
		hint.emit("已回到上一次经过的安全路面")
	else:
		var shore:bool=swimming or wet>.0
		if shore:
			var uv:=Terrain.beach_uv(p)
			p=free_point(Terrain.shore(clampf(uv.x,32.,115.),-7.9))
			safe=p
		else:p=free_point(safe)
		swimming=false
		on_ground=true
		wet=.0
		y=env.height(p)
		v_y=0.
		hint.emit("已回到岸边" if shore else "已回到附近的落脚点")
	horizontal=Vector2.ZERO
	previous_pos=p
	cam_ready=false
	changed.emit()

func find_parking(n:int)->bool:
	if active>=0 or swimming:return false
	var v=rides[n]
	var nearest:=INF
	var point:=Vector2.INF
	var dest_heading:=.0
	var coords:Array=env.guide.nodes
	for ix in coords.size():
		var q:=Vector2(coords[ix][0],coords[ix][1])
		var d:=q.distance_squared_to(p)
		if d>=nearest or d>3240000.:continue
		# Candidate on the closest through-road. A valid local direction is
		# chosen from the endpoint bearings by testing the full wheelbase.
		if env.terrain_code(q)!=1:continue
		var best:=-1.
		for k in 12:
			var a:=view+float(k)*PI/6.
			var dir:=Ride.bearing(a)
			if env.terrain_code(q+dir*5.)!=1 or env.terrain_code(q-dir*5.)!=1:continue
			var test:=q+Ride.side(a)*1.33
			if test.distance_squared_to(p)<7. or test.distance_squared_to(rides[1-n].p)<18.:continue
			if env.terrain_code(test)!=1 or not env.vehicle_clear(test,dir,n==1):continue
			var score:=1.2+dir.dot(Ride.bearing(view))
			if score>best:
				nearest=d
				best=score
				point=test
				dest_heading=a
	if not point.is_finite():
		hint.emit("附近没有合适的停车位")
		return false
	v.place(point,dest_heading)
	v.safe_pos=point
	v.safe_yaw=dest_heading
	hint.emit(v.title()+"已停在附近道路，距离 "+str(roundi(p.distance_to(point)))+" 米")
	changed.emit()
	return true

func rotate_camera(amount:Vector2):
	view=wrapf(view+amount.x*.00246*sensitivity,-PI,PI)
	tilt=clampf(tilt+amount.y*.00213*sensitivity*(-1. if invert else 1.),-1.27,1.19)
	last_look=2.42

func step(dt:float,input_dir:Vector2,boost:bool,brake:bool,jump:bool):
	_board_tick(dt)
	lock_action=maxf(.0,lock_action-dt)
	notice_timer=maxf(.0,notice_timer-dt)
	last_look=maxf(.0,last_look-dt)
	recent_swim=maxf(.0,recent_swim-dt)
	crowd_contact=maxf(.0,crowd_contact-dt)
	stamp+=dt
	action_time=maxf(0.,action_time-dt)
	stun=maxf(0.,stun-dt)
	shake=maxf(.0,shake-dt*2.7)
	if stun>.0:
		input_dir=Vector2.ZERO
		jump=false
	elif guard or action_time>.13:input_dir*=.38
	if boarding:
		input_dir=Vector2.ZERO
		jump=false
		boost=false
	previous_pos=p
	if active>=0:
		var v=rides[active]
		v.move(dt,input_dir.y,input_dir.x,brake,boost)
		p=v.p
		horizontal=v.fwd_speed()
		current_speed=absf(v.velocity)
		y=v.vertical
		face=v.yaw
		if active==1:driven+=p.distance_to(previous_pos)
		else:ridden+=p.distance_to(previous_pos)
		if v.crashed:sound.emit("bump")
		if last_look<=0. and absf(v.velocity)>.36:
			var follow:=1.-exp(-dt*(3.7+clampf(absf(v.velocity)*.235,.0,3.)))
			view=lerp_angle(view,v.yaw,follow)
			tilt=lerpf(tilt,drive_camera+clampf(v.pitch,-.07,.07),1.-exp(-dt*1.31))
		if env.boundary and notice_timer<=0.:
			notice_timer=4.
			hint.emit("已到漫游范围边缘，请沿路返回")
	else:
		_walk(dt,input_dir,boost,jump)
		if not shove.is_zero_approx():
			var forced:Vector2=env.pedestrian(p,shove*dt,y)
			if not blocked_by_ride(forced):p=forced
			shove=shove.move_toward(Vector2.ZERO,dt*15.)
	env.prefetch(p)

func _walk(dt:float,control:Vector2,boost:bool,jump:bool):
	if on_ground:allow_jump=.107
	else:allow_jump=maxf(.0,allow_jump-dt)
	if jump and not swimming:jump_buffer=.127
	if jump_buffer>0. and allow_jump>0. and not swimming:
		v_y=4.87
		jumping=true
		on_ground=false
		jump_buffer=0.
		allow_jump=0.
		sound.emit("jump")
	jump_buffer=maxf(.0,jump_buffer-dt)
	var d:=Ride.bearing(view)*control.y+Ride.side(view)*control.x
	d=d.limit_length(1.)
	var pace:=5.48 if boost else 1.86
	if swimming:pace=2.63 if boost else 1.573
	elif wet>.015:pace*=maxf(.43,1.-wet*.39)
	var acceleration:=(14.8 if boost else 8.6) if on_ground else 7.3
	if d==Vector2.ZERO:acceleration=11.4 if horizontal.length()>2. else 6.8
	elif horizontal.dot(d)<-.25:acceleration=18.4
	if rider:
		rider.motion.intent=d.length()*pace
		rider.motion.desired_turn=-angle_difference(face,Ride.heading(d)) if d.length()>.12 else .0
	if swimming:acceleration=5.23
	horizontal=horizontal.move_toward(d*pace,dt*acceleration)
	var q:Vector2=env.pedestrian(p,horizontal*dt,y)
	if blocked_by_ride(q):
		var a:=Vector2(p.x,q.y)
		var b:=Vector2(q.x,p.y)
		q=a if not blocked_by_ride(a) else (b if not blocked_by_ride(b) else p)
	if env.boundary and notice_timer<=0.:
		notice_timer=4.
		hint.emit("已到漫游范围边缘，请沿路返回")
	elif env.stopped and notice_timer<=0. and env.terrain_code(p+d*.7)==3 and not swimming:
		notice_timer=6.
		hint.emit("这段水岸无法下水。按 M 前往「沱滨水岸」体验区")
	var actual:=p.distance_to(q)
	p=q
	current_speed=lerpf(current_speed,actual/dt,1.-exp(-dt*16.))
	travelled+=actual
	if swimming:swum+=actual
	if d.length()>.08 and not first_person:
		var wanted:=Ride.heading(d)
		var turn:=angle_difference(face,wanted)
		var limit:=6.4 if swimming else (10.8 if absf(turn)>1.6 else 8.54)
		face=wrapf(face+clampf(turn*(1.-exp(-dt*(7.2 if swimming else 15.0))),-dt*limit,dt*limit),-PI,PI)
	elif first_person:face=view
	last_surface=env.terrain_code(p)
	local_floor=env.height(p,last_surface)
	var oldwet:=wet
	wet=clampf((Terrain.WATER-local_floor)/1.37,.0,1.) if Terrain.in_beach(p) else .0
	if oldwet<.01 and wet>=.01:sound.emit("splash")
	var was_swimming:=swimming
	swimming=wet>.87 if was_swimming else wet>.946
	if swimming:
		y=lerpf(y,Terrain.WATER-1.254+.035*sin(stamp*3.3),1.-exp(-dt*10.6))
		v_y=.0
		jumping=false
		on_ground=false
		recent_swim=2.2
		if not was_swimming:sound.emit("splash")
	else:
		if was_swimming:
			on_ground=true
			sound.emit("splash")
		if not on_ground or local_floor<y-.34:
			v_y-=13.45*dt
			y+=v_y*dt
			on_ground=false
			if y<=local_floor:
				if v_y< -1.98:sound.emit("land" if wet==.0 else "splash")
				y=local_floor
				v_y=0.
				on_ground=true
				jumping=false
		else:
			y=move_toward(y,local_floor,dt*3.25)
			v_y=0.
		if wet<.012 and on_ground and env.clear(p,.37):
			safe_time+=dt
			if safe_time>1.2 and safe.distance_to(p)>5.:
				safe=p
				safe_time=0.

func animate(dt:float,dusk:float):
	light_level=dusk
	for v in rides:
		v.root.visible=p.distance_squared_to(v.p)<62500.
		if v.root.visible:v.pose(dusk)
	if not rider:return
	for i in 2:
		if rider.packages[i]:rider.packages[i].visible=i<rider.load_count and active<0 and wet<.32
	var inside:bool=active==1 and rides[1].column!=null
	var is_pov:=inside and first_person
	_cockpit(dt,is_pov)
	if is_pov!=pov_active:
		pov_active=is_pov
		rider.model.set_instance_shader_parameter("driver_view",1. if is_pov else .0)
	rider.visible=(inside or (active!=1 and not first_person)) and not (active==1 and first_person and not inside)
	if boarding:
		var f:=clampf(boarding_time/boarding_span,.0,1.)
		var t:=f if boarding_enter else 1.-f
		rider.transform=boarding.root.transform*boarding.pivot.transform
		var door:MeshInstance3D=boarding.doors[0 if boarding.access_side==1 else 1]
		var handle:=door.transform*Vector3(boarding.access_side*.023,.81,-1.051)
		rider.visible=true
		rider.board(dt,t,boarding.access_side,board_from,handle)
	elif inside:
		var car=rides[1]
		rider.transform=car.root.transform*car.pivot.transform
		rider.drive(dt,car.wheel_angle,car.gas,car.brake_intensity,angle_difference(view,car.yaw))
	elif active==0:
		rider.transform=rides[0].root.transform*rides[0].pivot.transform
		rider.ride(dt,rides[0].steer,current_speed,rides[0].kind=="cycle",rides[0].pedals,rides[0].kind=="moped")
	elif active<0:
		rider.position=pos3()
		rider.eye_pitch=clampf((tilt-.165)*.35,-.278,.32)
		rider.rotation=Vector3(0.,PI-face,0.)
		if rider.stand(dt,current_speed,wrapf(face-view,-PI,PI),not on_ground and not swimming,v_y,wet):
			sound.emit("waterstep" if wet>.012 else ("grass" if last_surface in [0,11] else "step"))
		if wet<.1 and on_ground:
			if stun>.0:rider.stagger(stun)
			elif action_time>.0 or guard:rider.fight(action_time,swing_side,guard)
	if camera:
		follow(dt)
		if shake>.0:
			camera.position+=camera.basis.x*(sin(stamp*79.)*.071*shake)+camera.basis.y*(cos(stamp*53.)*.05*shake)

func follow(dt:float):
	var riding:=active>=0
	var speed:=clampf(current_speed/28.,.0,1.)
	var a:=view+(PI if look_back else .0)
	var front:=Vector3(sin(a)*cos(tilt),-sin(tilt),-cos(a)*cos(tilt))
	var side:=Vector3(cos(a),0.,sin(a))
	var eyes:=1.42 if not riding else (1.26 if active==1 else 1.51)
	var coach:bool=active==1 and rides[1].kind=="shuttle"
	if coach:eyes=2.51
	if swimming:eyes=1.443
	var point:=pos3()+Vector3.UP*eyes
	if not riding and not swimming and rider:point.y+=clampf(rider.bob*.18,-.029,.018)
	var wanted:float=(3.77 if not riding else (6.17 if active==0 else 7.49))*zoom
	if swimming:
		wanted=2.89*zoom
		var swimming_view:=minf(1.46,tilt+.287)
		front=Vector3(sin(a)*cos(swimming_view),-sin(swimming_view),-cos(a)*cos(swimming_view))
	if coach:wanted+=2.115*zoom
	if riding:wanted+=.83*speed
	if boarding:
		var f:=smoothstep(.0,1.,boarding_time/boarding_span)
		var t:=f if boarding_enter else 1.-f
		var target_p:Vector3=boarding.root.position+Vector3.UP*1.142
		point=(onfoot_world+Vector3.UP*1.294).lerp(target_p,t)
		wanted=lerpf(3.77,7.49,t)*zoom
	if first_person:
		eyes=1.627 if not swimming else 1.492
		if swimming:front=Vector3(sin(a)*cos(tilt),-sin(tilt),-cos(a)*cos(tilt))
		if active==1:
			var fwd:=Vector3(sin(face),.0,-cos(face))
			
			if coach:point=pos3()+Vector3.UP*1.963+fwd*3.248
			elif rides[1].column:
				point=rides[1].root.transform*rides[1].pivot.transform*Vector3(.384,1.237,-.082)
			else:point=pos3()+Vector3.UP*1.104+fwd*(1.74 if rides[1].kind=="wagon" else 1.46)
		else:
			point=pos3()+Vector3.UP*(1.69 if active==0 else eyes)
			if active==0:point+=Vector3(sin(face),.0,-cos(face))*.21
		camera.position=point
		camera.look_at(point+front,Vector3.UP)
		camera.fov=74.
		camera.near=.049
		cam_ready=false
		return
	var response:=1.-exp(-dt*13.7)
	cam_aim=point if not cam_ready else cam_aim.lerp(point,response)
	var offset:=side*(0.465*shoulder_side if not riding and not swimming else 0.)
	var target:=cam_aim+offset
	var dest:=target-front*wanted
	var allowed:Vector3=env.ray_camera(point,dest)
	var actual:=point.distance_to(allowed)
	var arm:float=actual if not cam_ready else minf(actual,lerpf(cam_distance,actual,1.-exp(-dt*6.72)))
	cam_distance=arm
	camera.position=point.lerp(allowed,clampf(arm/maxf(actual,.001),.0,1.))
	var focus:=target.lerp(point,clampf(1.-arm*.69,.0,1.))
	if camera.position.distance_squared_to(focus)>.0005:
		camera.look_at(focus+front*.062,Vector3.UP)
	camera.near=.072
	var fov:=57.4+speed*7.5 if riding else 53.8+smoothstep(1.48,5.54,current_speed)*5.1
	cam_fov=lerpf(cam_fov,fov,response) if cam_ready else fov
	camera.fov=cam_fov
	if arm<.851 and rider.visible:rider.visible=false
	cam_ready=true

func save_pos()->Dictionary:
	var list:=[]
	for v in rides:
		list.append([v.p.x,v.p.y,v.yaw,v.kind,v.paint.to_html(false),v.origin_key.x,v.origin_key.y])
	return {"point":[p.x,p.y],"face":face,"view":view,"tilt":tilt,"active":active,"rides":list,
		"district":district,"progress":[travelled,ridden,driven,swum],"zoom":zoom,"fpp":first_person}

func restore(data:Dictionary,safe_only:=false):
	_skip_boarding()
	var poi:=clampi(int(data.get("district",0)),0,env.guide.places.size()-1)
	teleport(poi)
	district=poi
	var acc=data.get("progress",[])
	if TownStorage.point_value(acc,4):
		travelled=maxf(.0,acc[0])
		ridden=maxf(.0,acc[1])
		driven=maxf(.0,acc[2])
		swum=maxf(.0,acc[3])
	if safe_only or not TownStorage.point_value(data.get("point")):return
	var slots=data.get("rides",[])
	var restored:=[false,false]
	if not slots is Array:return
	for i in mini(slots.size(),LIMIT_CARS):
		if not slots is Array or i>=slots.size() or not TownStorage.point_value(slots[i],3):continue
		var item:Array=slots[i]
		var q:=Vector2(item[0],item[1])
		if not valid_position(q):continue
		var kind:String=("byd" if i==1 else "roadster")
		var shade:=Color("315566") if i==1 else Color.WHITE
		var source:=Fleet.NONE
		if item.size()>=7 and item[3] is String and Fleet.TITLES.has(item[3]) and item[4] is String:
			kind=item[3]
			shade=Color.from_string(item[4],Color.WHITE)
			if TownStorage.number(item[5]) and TownStorage.number(item[6]):
				source=Vector2i(int(item[5]),int(item[6]))
		elif i>1:continue
		if (i==0 and not Fleet.foot(kind)) or (i==1 and Fleet.foot(kind)):continue
		if source!=Fleet.NONE and not env.taken.has(source):env.taken[source]=true
		elif source!=Fleet.NONE and i>1:continue
		var v=rides[i] if i<2 else extra_ride(not Fleet.foot(kind))
		v.set_model(kind,shade,source)
		if v.passable(q,Ride.bearing(item[2])):
			v.place(q,item[2])
			v.safe_pos=q
			v.safe_yaw=v.yaw
			if i<2:restored[i]=true
			else:
				v.spawn=q
				v.start_yaw=v.yaw
		else:
			if source!=Fleet.NONE:env.taken.erase(source)
			if i>=2:
				if v.root:v.root.queue_free()
				rides.pop_back()
			else:v.set_model("byd" if i==1 else "roadster",Color("315566") if i==1 else Color.WHITE)
	if stream0:stream0.sync_parking()
	var dst:=Vector2(data.point[0],data.point[1])
	if valid_position(dst):
		var which:=int(data.get("active",-1))
		if which in [0,1] and restored[which]:
			active=which
			p=rides[active].p
			rides[active].active=true
		elif env.allowed(dst) and env.clear(dst,.276):
			p=dst
			if blocked_by_ride(p):p=free_point(p)
		face=float(data.get("face",.0))
		view=float(data.get("view",face))
		tilt=clampf(data.get("tilt",.146),-1.27,1.19)
		y=env.height(p)
		if Terrain.in_beach(p) and y<Terrain.WATER-1.27:
			swimming=true
			y=Terrain.WATER-1.254
			safe=Terrain.shore(92.,-9.)
		else:safe=p
		district=poi
		previous_pos=p
	zoom=clampf(data.get("zoom",1.),.48,2.11)
	first_person=data.get("fpp",false)
	cam_ready=false

func valid_position(q:Vector2)->bool:
	if not q.is_finite() or absf(q.x)>7430. or absf(q.y)>5540.:return false
	var index=Terrain.tag(Terrain.index(q))
	if not env.terrain.index.has(index) and not env.collision.index.has(index):return false
	return true

