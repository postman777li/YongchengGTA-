extends RefCounted
# Local street simulation. The player, traffic and pedestrians use the same
# capsule dimensions for interaction, front clearance and physical contact.
const Fleet=preload("res://core/fleet.gd")
const Ride=preload("res://core/ride.gd")
const CAR=0
const BIKE=1
const FOOT=2
const MARKET=3
var g
var life
var hero
var health:=100.
var cash:=350
var heat:=.0
var rest:=.0
var bleed:=.0
var recover:=.0
var pulse:=.0
var shield:=.0
var cooldown:=.0
var contact_delay:=.0
var check_delay:=.0
var catches:=.0
var watch:=.0
var thefts:=0
var knocks:=0
var evaded:=0
var escapes:=0
var strikes:=0
var collisions:=0
var target
var punch_active:=false
var hand:=1.
var closest:={}
var response:=.0
var reason:=""
var arrest:=false
var nearest_patrol:=INF
var intro:=""

func setup(game):
	g=game
	life=g.citylife
	hero=g.actor

func stats()->Dictionary:
	return {"cash":cash,"health":maxf(12.,health),"thefts":thefts,"knocks":knocks,"evaded":evaded,"escapes":escapes,"strikes":strikes,"heat":heat,"reason":reason}

func restore(data:Dictionary):
	cash=clampi(int(data.get("cash",350)),0,99999999)
	health=clampf(float(data.get("health",100)),12.,100.)
	thefts=maxi(0,int(data.get("thefts",0)))
	knocks=maxi(0,int(data.get("knocks",0)))
	evaded=maxi(0,int(data.get("evaded",0)))
	escapes=maxi(0,int(data.get("escapes",0)))
	strikes=maxi(0,int(data.get("strikes",0)))
	heat=clampf(float(data.get("heat",0)),0.,5.)
	reason=str(data.get("reason","")).left(22)
	watch=1.5

func arrival():
	hero.shove=Vector2.ZERO
	hero.action_time=.0
	hero.stun=.0
	hero.shake=.0
	hero.guard=false
	target=null
	closest={}
	nearest_patrol=INF
	cooldown=.0
	recover=.0
	catches=.0
	check_delay=.0
	bleed=.0
	contact_delay=.0
	shield=1.
	punch_active=false
	response=1.1
	arrest=false

func nearby()->Dictionary:
	if hero.active>=0 or hero.swimming:return {}
	var best:={}
	var distance:=3.11
	var own:int=hero.closest()
	if own>=0:
		var v=hero.rides[own]
		var d:float=v.near_dist(hero.p)-v.width
		if d<distance:
			distance=d
			best={"own":own,"kind":v.kind,"p":v.p,"d":v.forward(),"dist":d,"paint":v.paint}
	# A live moving car should remain selectable a little longer than a bay
	# behind it. The surface distance, not the vehicle centre, chooses it.
	if life:
		var a:Dictionary=life.nearest_vehicle(hero.p,distance)
		if not a.is_empty():
			best=a
			distance=a.dist
	if g.stream:
		var b:Dictionary=g.stream.nearest_vehicle(hero.p,distance-.025)
		if not b.is_empty():best=b
	if not best.is_empty() and best.dist>.38:
		var near0:Vector2=best.p
		var forward:Vector2=best.d
		var half0:float=Fleet.specs(best.kind)[1]
		near0+=forward*clampf((hero.p-near0).dot(forward),-half0,half0)
		g.ground.skip_parked=true
		for t in [.24,.48,.72]:
			if not g.ground.clear(hero.p.lerp(near0,t),.098):
				best={}
				break
		g.ground.skip_parked=false
	return best

func use()->bool:
	if recover>0. or hero.stun>0. or hero.lock_action>0.:return false
	if hero.active>=0:return hero.interact()
	var pick:=nearby()
	if pick.is_empty():
		g.ui.announce("靠近街上的汽车、摩托或自行车，按 F 上车")
		return false
	if pick.has("own"):return hero.interact(pick.own)
	if not hero.acquire(pick):return false
	if pick.has("vehicle"):
		var occupied:bool=not pick.vehicle.unseated
		life.vacate(pick.vehicle)
		if occupied:alert(1.46 if pick.vehicle.kind==CAR else .85,"接管行驶车辆")
	elif pick.kind=="shuttle":
		# A station coach is a work vehicle. It can leave the lot on a
		# service run without immediately triggering a pursuit.
		closest={}
		g.ui.announce("城际中巴    停稳按 I 接驳    F 下车")
		g._queue_save()
		return true
	else:
		alert(.83 if not Fleet.foot(pick.kind) else .42,"接管路边车辆")
	thefts+=1
	closest={}
	g.ui.announce(Fleet.named(pick.kind)+"     已接管     F 下车")
	g._queue_save()
	return true

func alert(amount:float,label:String):
	if heat==.0:response=1.4
	heat=minf(5.,heat+amount)
	reason=label
	watch=4.8 if amount<1. else 6.8
	catches=.0

func can_reach(a,b,r:=.14)->bool:
	var distance:float=a.distance_to(b)
	if distance<.39:return true
	var n:=ceili(distance/.38)
	for j in range(1,n):
		if not g.ground.clear(a.lerp(b,j/float(n)),r):return false
	return true

func strike():
	if not life or hero.active>=0 or not hero.on_ground or hero.swimming or hero.stun>0. or hero.guard or recover>0. or cooldown>0.:return
	var side:=Ride.bearing(hero.view)
	var score:=2.98
	target=null
	for a in life.active:
		if a.kind<FOOT or a.out or a.knock>.0:continue
		var delta:Vector2=a.pos-hero.p
		var dist:=delta.length()
		if dist>2.22 or absf(a.y-hero.y)>1.23:continue
		var align:=side.dot(delta.normalized())
		if align<.065 and dist>.82:continue
		var w:=dist+(1.-align)*.78
		if w<score and can_reach(hero.p,a.pos):
			target=a
			score=w
	hero.face=Ride.heading(hero.p.direction_to(target.pos)) if target else hero.view
	hand=-hand
	hero.swing_side=hand
	hero.action_time=.494
	cooldown=.381
	punch_active=true
	g._effect("swing")

func _connect_strike():
	punch_active=false
	if not target or target.out or target.knock>.0:return
	var d:Vector2=target.pos-hero.p
	if d.length()>1.97 or not can_reach(hero.p,target.pos):return
	strikes+=1
	_hurt(target,36.,d.normalized()*2.04)
	hero.shake=.35
	alert(.52,"街头冲突")
	g._effect("thud")
	for by in life.active:
		if by.kind==FOOT and by!=target and by.brawl<=.0 and not by.pursuing and by.pos.distance_squared_to(hero.p)<22.:
			by.flee=2.1+float(by.key%4)*.43

func _hurt(a,points:float,push0:Vector2):
	a.hp-=points
	a.hurt=.34
	a.push=push0
	a.cooldown=maxf(.56,a.cooldown)
	a.brawl=11.
	a.flee=.0
	a.strike=.0
	a.freeze=.0
	a.speed=.0
	if a.hp<=0.:
		a.hp=.0
		a.knock=3.58
		a.brawl=0.
		knocks+=1

func damage(amount:float,from_dir:Vector2,impact:=false):
	if shield>0. or recover>0.:return
	var blocked:bool=not impact and hero.guard and Ride.bearing(hero.view).dot(from_dir)<-.24
	health=maxf(0.,health-amount*(.16 if blocked else 1.))
	bleed=.67 if impact else (.14 if blocked else .37)
	rest=7.1
	shield=.56 if impact else .38
	hero.shake=1. if impact else .42
	if hero.active<0:
		hero.stun=.63 if impact else (.036 if blocked else .19)
		hero.shove=from_dir*(5.49 if impact else (.61 if blocked else 1.96))
		if not blocked:
			punch_active=false
			hero.action_time=.0
	g._effect("bump" if impact else "thud")
	if health<=0.:_down(false)

func _down(caught:bool):
	if recover>0.:return
	arrest=caught
	recover=2.74
	hero.stun=3.
	punch_active=false
	hero.guard=false
	if hero.active>=0:hero.rides[hero.active].park()
	g.pilot.active=false
	g.outings.cancel()
	if g.bank:g.bank.fail(false)
	g.ui.announce("被拦下了" if caught else "体力耗尽")

func _revive():
	var fine:=mini(cash,150 if arrest else 90)
	cash-=fine
	health=100.
	heat=0.
	reason=""
	catches=.0
	watch=.0
	var dest:=Vector2(3749.15,-1399.25)
	if arrest:dest=Vector2(4051.93,-78.61)
	g.begin_play(-1,false,dest,.15,"市民广场" if arrest else "永城市人民医院")
	g.ui.announce(("扣除罚金" if arrest else "休整花费")+"  ￥"+str(fine))
	g._queue_save()

func _walk_person(a,goal:Vector2,speed:float,dt:float)->bool:
	var delta:Vector2=goal-a.pos
	if delta.length_squared()<.0049:
		a.speed=.0
		return true
	var heading:=delta.normalized()
	var next:Vector2=g.ground.pedestrian(a.pos,delta.limit_length(dt*speed),a.y,.268)
	if next.distance_to(a.pos)<.003:
		var t:=heading.rotated(.98 if a.key%2 else -.98)
		next=g.ground.pedestrian(a.pos,t*dt*speed,a.y,.268)
	if occupied(a,next,heading):
		var side:=Vector2(-heading.y,heading.x)
		var alternate:Vector2=g.ground.pedestrian(a.pos,side*speed*dt,a.y,.28)
		next=a.pos if occupied(a,alternate,side) else alternate
	a.speed=minf(speed,next.distance_to(a.pos)/maxf(dt,.0001))
	a.dir=heading
	a.pos=next
	return next.distance_squared_to(goal)<.011

func advance_person(a,dt:float)->bool:
	if a.kind==CAR and not a.push.is_zero_approx():
		if _displace_car(a,a.push*dt).is_zero_approx():a.push=Vector2.ZERO
		else:a.push=a.push.move_toward(Vector2.ZERO,dt*14.45)
	if a.freeze>0.:
		a.freeze=maxf(0.,a.freeze-dt)
		a.speed=0.
		a.goal=0.
		a.target_brake=true
		return true
	if a.kind<FOOT:
		if a.pursuing:_drive_patrol(a,dt)
		return a.pursuing
	a.cooldown=maxf(.0,a.cooldown-dt)
	a.hurt=maxf(.0,a.hurt-dt)
	if a.knock>.0:
		a.knock=maxf(.0,a.knock-dt)
		if a.knock<=0.:
			a.hp=100.
			a.flee=2.14
	if not a.push.is_zero_approx():
		a.pos=g.ground.pedestrian(a.pos,a.push*dt,a.y,.286)
		a.push=a.push.move_toward(Vector2.ZERO,dt*14.)
	if a.knock>.0 or a.hurt>.0:
		a.speed=.0
		return true
	if a.strike>0.:
		var last:float=a.strike
		a.strike=maxf(.0,a.strike-dt)
		if last>.319 and a.strike<=.319 and hero.active<0 and a.pos.distance_to(hero.p)<1.87 and can_reach(a.pos,hero.p):
			damage(8.+a.key%5,a.pos.direction_to(hero.p))
	if a.brawl>.0:
		a.brawl=maxf(.0,a.brawl-dt)
		var dist:float=a.pos.distance_to(hero.p)
		if dist>13. or hero.active>=0 or hero.swimming or recover>.0:
			a.brawl=.0
			a.flee=2.64
		else:
			a.dir=a.pos.direction_to(hero.p)
			a.speed=.0
			if dist>1.21:_walk_person(a,hero.p,2.95,dt)
			elif a.cooldown<=0. and can_reach(a.pos,hero.p):
				a.strike=.494
				a.cooldown=1.18+float(a.key%4)*.143
			return true
	if a.flee>.0:
		a.flee=maxf(.0,a.flee-dt)
		var away:Vector2=hero.p.direction_to(a.pos)
		if away.is_zero_approx():away=a.facing
		_walk_person(a,a.pos+away*2.,3.72,dt)
		return true
	if a.detached:
		if a.distance>49.:a.out=true
		else:
			if a.speed<.001:a.facing=a.facing.rotated(1.27)
			_walk_person(a,a.pos+a.facing,1.32,dt)
		return true
	var was:Vector2=a.home if a.kind==MARKET else a.line.point(a.s)
	if a.pos.distance_squared_to(was)>.014:
		_walk_person(a,was,1.56,dt)
		return true
	if a.kind==MARKET:
		a.dir=a.facing
		a.pos=a.home
		a.root.position=Vector3(a.pos.x,a.y,a.pos.y)
		a.root.rotation.y=atan2(a.dir.x,a.dir.y)
	return false

static func contact(p:Vector2,u:Vector2,l:float,r:float,q:Vector2,v:Vector2,m:float,s:float)->Vector2:
	var delta:=p-q
	if delta.length_squared()>(l+r+m+s)*(l+r+m+s):return Vector2.ZERO
	var gap:=delta
	if l<.001 and m>.001:gap=delta-v*clampf(delta.dot(v),-m,m)
	elif m<.001 and l>.001:gap=delta-u*clampf(delta.dot(u),-l,l)
	elif l>.001 and m>.001:
		var pair:=Geometry2D.get_closest_points_between_segments(p-u*l,p+u*l,q-v*m,q+v*m)
		gap=pair[0]-pair[1]
	var length:=gap.length()
	if length>=r+s:return Vector2.ZERO
	var n:=gap/length if length>.0001 else delta.normalized()
	if n.is_zero_approx():n=Vector2.RIGHT
	return n*(r+s-length+.0012)

# Broad phase rejects distant pairs. Check the rounded ends as well as the
# side panels. When two bodies start in contact they may separate freely.
func occupied(a,q:Vector2,d:Vector2)->bool:
	if not life:return false
	var l:=.0
	var r:=.289
	if a.kind<FOOT:
		var spec:=Fleet.specs(a.mode)
		l=spec[1]
		r=spec[0]
	for b in life.active:
		if a==b or b.out or q.distance_squared_to(b.pos)>31. or absf(a.y-b.y)>1.85:continue
		var m:=.0
		var s:=.291
		if b.kind<FOOT:
			var spec:=Fleet.specs(b.mode)
			m=spec[1]
			s=spec[0]
		elif b.knock>0.:
			m=.487
			s=.325
		var hit:=contact(q,d,l,r,b.pos,b.dir,m,s)
		if hit.is_zero_approx():continue
		var old:=contact(a.pos,a.dir,l,r,b.pos,b.dir,m,s)
		if hit.length_squared()>old.length_squared()+.0000001:return true
	for v in hero.rides:
		if v.active or q.distance_squared_to(v.p)>38.:continue
		var hit:=contact(q,d,l,r,v.p,v.forward(),v.half,v.width)
		if hit.is_zero_approx():continue
		if hit.length_squared()>contact(a.pos,a.dir,l,r,v.p,v.forward(),v.half,v.width).length_squared()+.0000001:return true
	return false

func _displace_car(a,shift:Vector2)->Vector2:
	var spec:=Fleet.specs(a.mode)
	var dest:Vector2=a.pos+shift
	if not g.ground.vehicle_clear(dest,a.dir,true,spec[0],spec[1]) or occupied(a,dest,a.dir):return Vector2.ZERO
	a.pos=dest
	if not a.pursuing and not a.stopped and a.line:
		# Follow longitudinal impacts along the lane, retain only lateral
		# deflection (and any distance beyond a lane end) for recentering.
		var tangent:Vector2=a.line.tangent(a.s)
		a.s=clampf(a.s+shift.dot(tangent),.066,a.line.length-.066)
		a.drift=dest-a.line.point(a.s)
	return shift

func _stop_vehicle(v,n:Vector2,impulse:float,prev:Vector2,moving_body:=false):
	var new_p:Vector2=v.p+n
	if v.passable(new_p,v.forward()):v.p=new_p
	elif v.passable(prev,v.forward()):v.p=prev
	if v.fwd_speed().dot(n)<-.00001 or impulse>1.3:
		# Brake the velocity *normal* to an impact. A glancing blow must not
		# clamp the entire speed to zero and glue two cars together.
		var normal:=n.normalized()
		var hit:=absf(v.forward().dot(normal))
		var loss:=clampf(impulse*hit*(.56 if moving_body else 1.06),.0,absf(v.velocity))
		v.velocity=move_toward(v.velocity,.0,loss+(.0 if moving_body else .028))
		if absf(v.velocity)<.204 and not moving_body:v.velocity=.0
		v.braking=true
		v.cruise=false
		v.steer*=.64
		v.contact=.38
	hero.p=v.p
	hero.horizontal=v.fwd_speed()
	hero.current_speed=absf(v.velocity)
	if impulse>2.05 and contact_delay<=.0:
		contact_delay=.52
		collisions+=1
		v.crashed=true
		hero.shake=minf(1.,impulse*.095)
		g._effect("bump")
		if impulse>7.4:damage(minf(48.,impulse*(1.8 if not v.car else .69)),n.normalized(),true)

func contacts():
	if not life or recover>.0 or hero.swimming:return
	var ride=hero.rides[hero.active] if hero.active>=0 else null
	var radius:float=ride.width if ride else .32
	var len0:float=ride.half if ride else .0
	var axis:Vector2=ride.forward() if ride else Vector2.UP
	var own:Vector2=hero.previous_pos
	if ride:
		for parked in hero.rides:
			if parked==ride or parked.p.distance_squared_to(hero.p)>43.:continue
			var fix:=contact(hero.p,axis,len0,radius,parked.p,parked.forward(),parked.half,parked.width)
			if fix.is_zero_approx():continue
			_stop_vehicle(ride,fix,maxf(.0,-hero.horizontal.dot(fix.normalized())),own)
	# The two handover characters remain solid while they are waiting.
	# Their hand and bag animations are independent of the traffic pool.
	if g.outings.mode=="breakfast" or g.outings.show_thanks>0.:
		for i in g.outings.neighbours.size():
			if not g.outings.neighbours[i].visible:continue
			var seat:Vector2=g.outings.neighbours_home[i]
			var block:=contact(hero.p,axis,len0,radius,seat,Vector2.UP,.0,.32)
			if block.is_zero_approx():continue
			if ride:_stop_vehicle(ride,block,hero.current_speed,own)
			else:
				hero.p=g.ground.pedestrian(hero.p,block,hero.y)
				if hero.horizontal.dot(block)<.0:hero.horizontal=hero.horizontal.slide(block.normalized())
	var count:int=life.active.size()
	for j in count:
		var a=life.active[j]
		if a.out or a.pos.distance_squared_to(hero.p)>38.:continue
		if hero.y>a.y+(1.4 if a.kind==CAR else 1.66) or hero.y<a.y-1.79:continue
		var person:bool=a.kind>=FOOT
		var width:float=.302 if person else Fleet.specs(a.mode)[0]
		var half:float=.0 if person else Fleet.specs(a.mode)[1]
		if a.knock>.0:
			width=.381
			half=.53
		var n:=contact(hero.p,axis,len0,radius,a.pos,a.dir,half,width)
		if n.is_zero_approx():continue
		var normal:=n.normalized()
		var speed:float=a.speed
		var incoming:float=speed*a.dir.dot(normal)
		var closing:float=maxf(0.,incoming-hero.horizontal.dot(normal))
		life.touching+=1
		var pair:bool=ride!=null and a.kind==CAR and ride.car
		if not person and not pair:
			a.freeze=maxf(a.freeze,.55 if closing>2. else .17)
			a.speed=.0
			a.goal=.0
			a.target_brake=true
		if ride:
			if person or a.kind==BIKE and not a.unseated:
				if closing>2.79 and a.knock<=.0 and a.hurt<=.0 and contact_delay<=.0:
					if person:_hurt(a,clampf((closing-2.07)*14.5,9.,100.),-normal*minf(7.,closing*.571))
					else:life.vacate(a,true)
					if not g.pilot.active and closing>4.08:alert(minf(.93,closing*.109),"车辆碰撞")
				elif person:
					a.pos=g.ground.pedestrian(a.pos,-n*.55,a.y,.283)
					a.freeze=.19
			var solid_car:=false
			if pair:
				# Separate both hulls, then transfer part of the normal impulse.
				var delta:=_displace_car(a,-n*.487)
				n+=delta
				solid_car=not delta.is_zero_approx()
				if solid_car:
					var recoil:Vector2=-normal*minf(13.5,closing*.492)
					if not a.stopped and not a.unseated and a.freeze<=.0:
						# A slow rear contact should not engage either parking brake.
						var change:float=maxf(-a.speed,recoil.dot(a.dir))
						a.speed+=change
						recoil-=a.dir*change
						a.time_react=.0
					if recoil.length_squared()>.15:a.push=(a.push+recoil).limit_length(9.)
				elif closing>.1:
					a.speed=.0
					a.goal=.0
					a.target_brake=true
			_stop_vehicle(ride,n,closing,own,solid_car)
		else:
			var qp:Vector2=g.ground.pedestrian(hero.p,n,hero.y)
			if not hero.blocked_by_ride(qp) and qp.distance_to(hero.p)<n.length()+.16:hero.p=qp
			else:hero.p=own
			if hero.horizontal.dot(normal)<.0:hero.horizontal=hero.horizontal.slide(normal)
			if person:
				if a.brawl<=.0 and a.knock<=.0:a.freeze=.16
				if a.kind==FOOT and a.knock<=0. and a.brawl<=0.:
					a.pos=g.ground.pedestrian(a.pos,-n*.25,a.y,.28)
			elif incoming>1.39 and closing>2.5:
				collisions+=1
				damage(clampf(incoming*(3.95 if a.kind==CAR else 1.47),5.,72.),normal,true)
				if a.kind==BIKE and incoming>3.7 and not a.unseated:life.vacate(a,true)

func _assign():
	if not life or not life.traffic or heat<.96:return
	var chosen
	var score:=INF
	var now:=0
	for a in life.active:
		if a.kind!=CAR or a.out or a.unseated:continue
		if a.pursuing:
			now+=1
			continue
		if a.distance<36. or a.distance>122. or a.stopped:continue
		var to_hero:Vector2=a.pos.direction_to(hero.p)
		# Reinforcements join from behind moving traffic. Converting the
		# first oncoming car into a head-on obstacle gives no reaction time.
		if hero.active>=0 and hero.current_speed>3.:
			if to_hero.dot(hero.horizontal.normalized())<.06:continue
		var cost:float=absf(a.distance-58.)-11.*a.dir.dot(to_hero)
		if cost<score:
			chosen=a
			score=cost
	if now>=mini(3,ceili(heat*.69)) or not chosen:return
	chosen.pursuing=true
	chosen.target_brake=false
	chosen.freeze=.0
	if not chosen.patrol:
		chosen.patrol=Node3D.new()
		chosen.root.add_child(chosen.patrol)
		chosen.patrol.position=Vector3(0.,1.54 if chosen.mode!="wagon" else 1.92,-.23)
		for ix in [-1,1]:
			var m:=MeshInstance3D.new()
			var mesh:=BoxMesh.new()
			mesh.size=Vector3(.432,.104,.21)
			var mat:=StandardMaterial3D.new()
			mat.albedo_color=Color("1579fe" if ix==1 else "fa4430")
			mat.emission_enabled=true
			mat.emission=mat.albedo_color
			mat.emission_energy_multiplier=2.
			mesh.material=mat
			m.mesh=mesh
			m.position.x=ix*.221
			chosen.patrol.add_child(m)
		var light:=OmniLight3D.new()
		chosen.patrol.add_child(light)
		light.omni_range=6.
		light.light_energy=3.2
		light.shadow_enabled=false
		chosen.patrol_light=light
	chosen.patrol.visible=true
	chosen.patrol_light.visible=true

func _drive_patrol(a,dt:float):
	var to:Vector2=hero.p-a.pos
	var dist:=to.length()
	a.patrol_light.light_color=Color("1c74ff" if fmod(hero.stamp,.45)<.22 else "ff2d32")
	if heat<.01 or recover>.0:
		a.pursuing=false
		a.stopped=true
		a.patrol.visible=false
		a.speed=.0
		return
	if dist>132.:
		a.out=true
		return
	var spec:=Fleet.specs(a.mode)
	var desired:Vector2=(to+hero.horizontal*.28).normalized()
	if hero.active>=0 and hero.current_speed>4.:
		var follow:Vector2=hero.horizontal.normalized()
		desired=(to+hero.horizontal*.18-follow*5.58).normalized()
	var angle:float=a.dir.angle_to(desired)
	var speed:=minf(24.5,5.+heat*2.18+hero.current_speed*.59)
	if hero.active>=0 and hero.current_speed>4. and dist<15.:
		speed=minf(speed,maxf(.0,hero.current_speed+(dist-6.23)*1.07))
	elif dist<6.:speed=minf(speed,maxf(0.,(dist-2.9)*1.68))
	if absf(angle)>1.13:speed=minf(speed,4.2)
	a.speed=move_toward(a.speed,speed,dt*(4.13 if a.speed<speed else 10.3))
	a.target_brake=a.speed>speed+.05
	if a.speed<.018:return
	var limit:=dt*minf(1.11,.24+a.speed*.14)
	var d:Vector2=a.dir.rotated(clampf(angle,-limit,limit))
	var dest:Vector2=a.pos+d*a.speed*dt
	if g.ground.vehicle_clear(dest,d,true,spec[0],spec[1]) and not occupied(a,dest,d):
		a.dir=d
		a.pos=dest
		a.idle=.0
	else:
		a.speed=.0
		a.idle+=dt
		if a.idle>2.1:
			a.pursuing=false
			a.stopped=true
			a.patrol.visible=false

func _pursuit(dt:float):
	if heat<=.0:return
	nearest_patrol=INF
	response-=dt
	if response<=0.:
		_assign()
		response=1.44
	for a in life.active:
		if not a.pursuing or a.out:continue
		nearest_patrol=minf(nearest_patrol,a.pos.distance_to(hero.p))
	var detained:bool=nearest_patrol<6.4 and hero.current_speed<1.7 and watch<4.7
	catches=move_toward(catches,1. if detained else .0,dt*(.223 if detained else .71))
	if catches>=1.:
		_down(true)
		return
	watch=maxf(0.,watch-dt)
	if watch<=0.:
		heat=move_toward(heat,0.,dt*(.118 if nearest_patrol>42. else (.062 if nearest_patrol>10. else .017)))
		if heat<=0.:
			evaded+=1
			reason=""
			if not g.bank or g.bank.stage==0:g.ui.announce("街道恢复平静")
			g._queue_save()

func tick(dt:float):
	pulse+=dt
	bleed=maxf(.0,bleed-dt)
	rest=maxf(0.,rest-dt)
	shield=maxf(0.,shield-dt)
	cooldown=maxf(0.,cooldown-dt)
	contact_delay=maxf(.0,contact_delay-dt)
	if recover>.0:
		recover=maxf(0.,recover-dt)
		if recover<=.0:_revive()
		return
	if punch_active and hero.action_time<.319:_connect_strike()
	if health>0. and rest<=.0:health=move_toward(health,100.,dt*3.12)
	contacts()
	_pursuit(dt)
	check_delay-=dt
	if check_delay<=0.:
		check_delay=.126
		closest=nearby()

func pay(n:int)->bool:
	if cash<n:
		g.ui.announce("余额不足    需要 ￥"+str(n))
		return false
	cash-=n
	g._effect("ding")
	g._queue_save()
	return true

func buy():
	if health>99.5:
		g.ui.announce("体力已满")
		return
	if pay(35):
		health=minf(100.,health+42.)
		g.ui.announce("喝了碗牛肉汤    体力恢复    −￥35")

func paintwork():
	if hero.active<0:
		g.ui.announce("上车并停稳后按 L 换漆    ￥80")
		return
	var v=hero.rides[hero.active]
	if absf(v.velocity)>.16:
		g.ui.announce("请停稳后再换漆")
		return
	if v.kind=="roadster":
		g.ui.announce("这辆摩托保留原厂配色")
		return
	if not pay(80):return
	var new_paint:=["162138","941c28","f6f2e6","545963","184c45","e2ae5c","14151b"]
	var i:int=new_paint.find(v.paint.to_html(false))
	v.paint=Color(new_paint[(i+1)%new_paint.size()])
	v.body.set_instance_shader_parameter("lacquer",v.paint)
	g.ui.announce(v.title()+"    换漆完毕    −￥80")
