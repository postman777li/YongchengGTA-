class_name CityRide
extends RefCounted

# Metres, seconds and radians. Heading is clockwise from north. The artwork
# faces local +Z so its heading is pi - yaw, with positive local X to the left.
const Fleet=preload("res://core/fleet.gd")
var stream0
var kind:="roadster"
var paint:=Color.WHITE
var origin_key:=Fleet.NONE
var width:=.38
var half:=.675
var tire:=.31
var engine_limit:=30.5
var power:=1.
var pedals:=0.
var ground
var car:=false
var p:=Vector2.ZERO
var spawn:=Vector2.ZERO
var start_yaw:=0.
var yaw:=0.
var velocity:=0.
var vertical:=0.
var y_speed:=0.
var angle:=0.
var wheel_spin:=0.
var lean:=0.
var pitch:=0.
var dynamics:=0.
var steer:=0.
var wheelbase:=1.407
var braking:=false
var brake_intensity:=0.
var crashed:=false
var contact:=0.
var gas:=0.
var idle:=0.
var reverse_wait:=0.
var cruise:=false
var distance:=0.
var safe_pos:=Vector2.ZERO
var safe_yaw:=0.
var last_road:=Vector2.ZERO
var root:Node3D
var pivot:Node3D
var body:MeshInstance3D
var wheels:Array[MeshInstance3D]=[]
var doors:Array[MeshInstance3D]=[]
var column:MeshInstance3D
var wipers:MeshInstance3D
var other_wiper:MeshInstance3D
var wiper_slope:=.72
var windshield:=Vector3.ZERO
const GLASS_TOP={"benz":Vector3(.88,.977,1.49),"bmw":Vector3(.941,1.0,1.49),"audi":Vector3(1.014,.959,1.47),"byd":Vector3(1.152,.985,1.49),"royce":Vector3(.71,1.10,1.576)}
const PILLAR={"benz":.38,"bmw":.351,"audi":.43,"byd":.472,"royce":.167}
var wheel_angle:=.0
var aperture:=.0
var access_side:=1
const TRACK={"benz":.928,"bmw":.94,"audi":.942,"byd":.952,"royce":.989}
var beams:Array[SpotLight3D]=[]
var rear:OmniLight3D
var repair_count:=0
var suspension:=0.
var active:=false
var locked_direction:=0.
var scrape_cooldown:=0.

static func bearing(a:float)->Vector2:
	return Vector2(sin(a),-cos(a))

static func side(a:float)->Vector2:
	return Vector2(cos(a),sin(a))

static func heading(v:Vector2)->float:
	return atan2(v.x,-v.y)

func setup(g,as_car:bool,data:Array):
	ground=g
	car=as_car
	set_model("byd" if car else "roadster",Color("315566") if car else Color.WHITE)
	spawn=Vector2(data[0],data[1])
	start_yaw=deg_to_rad(data[2])
	place(spawn,start_yaw)
	safe_pos=spawn
	safe_yaw=yaw

func place(point:Vector2,direction:float):
	p=point
	yaw=direction
	vertical=ground.height(p)
	angle=0.
	velocity=0.
	steer=0.
	lean=0.
	pitch=0.
	y_speed=0.
	dynamics=0.
	suspension=0.
	braking=false
	brake_intensity=0.
	gas=0.
	crashed=false
	idle=0.
	reverse_wait=0.
	cruise=false
	locked_direction=0.
	last_road=p

func set_model(value:String,colour:Color,source:=Fleet.NONE):
	if not Fleet.TITLES.has(value):return
	kind=value
	paint=colour
	origin_key=source
	car=not Fleet.foot(kind)
	var spec:=Fleet.specs(kind)
	width=spec[0]
	half=spec[1]
	wheelbase=spec[2]*2.
	tire=spec[3]
	engine_limit=spec[4]
	power=spec[5]
	pedals=.0
	if not pivot:return
	if body:body.queue_free()
	for door in doors:door.queue_free()
	doors.clear()
	if column:column.queue_free()
	column=null
	if wipers:wipers.queue_free()
	wipers=null
	if other_wiper:other_wiper.queue_free()
	other_wiper=null
	aperture=.0
	for w in wheels:w.queue_free()
	wheels.clear()
	make_body()
	pose(.0)

func title()->String:
	return Fleet.named(kind)

func passable(point:Vector2,dir:Vector2)->bool:
	# Rounded door corners, matching the contact hulls in the street simulation.
	return ground.vehicle_clear(point,dir,car,width-.027,half*.958)

func make_body():
	var mesh:=kind
	var axle0:=wheelbase*.5
	if kind in Fleet.MAKES:mesh+="_body"
	elif kind in ["mini","wagon","estate","commuter","shuttle"]:mesh+="_shell"
	body=stream0.model(mesh,pivot)
	body.set_instance_shader_parameter("lacquer",paint)
	if kind in Fleet.MAKES:
		for s in [1,-1]:
			var suffix:="_door_l" if s==1 else "_door_r"
			var panel:MeshInstance3D=stream0.model(kind+suffix,pivot,Vector3(s*(TRACK[kind]-.033),.0,.919))
			panel.set_instance_shader_parameter("lacquer",paint)
			doors.append(panel)
		column=stream0.model(kind+"_steering",pivot,Vector3(.384,.795,.392))
		column.rotation.x=.257
		windshield=GLASS_TOP[kind]
		wiper_slope=atan2((windshield.z-windshield.y)*1.122,windshield.x-float(PILLAR[kind]))
		wipers=stream0.model(kind+"_wipers",pivot,Vector3(-.671,windshield.y+.002,windshield.x+.014))
		other_wiper=stream0.model(kind+"_wipers",pivot,Vector3(.039,windshield.y+.003,windshield.x+.012))
		wipe(.0)
	if kind in Fleet.MAKES or kind=="commuter" or kind=="estate":
		var style:=kind+"_wheel" if kind in Fleet.MAKES else "sedan_wheel"
		for z in [-axle0,axle0]:
			for x in [-1.,1.]:
				wheels.append(stream0.model(style,pivot,Vector3(x*(width-.113),tire,z)))
	elif kind in ["mini","wagon","shuttle"]:
		for z in [-axle0,axle0]:
			wheels.append(stream0.model(kind+"_axle",pivot,Vector3(0.,tire,z)))
	elif kind=="roadster":
		wheels.append(stream0.model("moto_front",pivot,Vector3(0.,.307,.703)))
		wheels.append(stream0.model("moto_rear",pivot,Vector3(0.,.313,-.704)))
	elif kind in ["moped","cycle"] and stream0.models.has(kind+"_frame"):
		body.mesh=stream0.models[kind+"_frame"]
		for z in [axle0,-axle0]:
			wheels.append(stream0.model(kind+"_wheel",pivot,Vector3(0.,tire,z)))
		if kind=="cycle":wheels.append(stream0.model("crank",pivot,Vector3(0.,.306,-.079)))
	for b in beams:b.position.z=(width+half)-.026
	if rear:rear.position.z=-(width+half)-.091

func attach(stream,parent:Node3D):
	root=Node3D.new()
	root.name="Sedan" if car else "Motorcycle"
	parent.add_child(root)
	pivot=Node3D.new()
	root.add_child(pivot)
	stream0=stream
	make_body()
	for x in ([-.54,.54] if car else [.0]):
		var beam:=SpotLight3D.new()
		pivot.add_child(beam)
		beam.position=Vector3(x,.714 if car else .875,width+half-.009 if car else .66)
		beam.rotation=Vector3(-.094,PI,0)
		beam.light_color=Color("ffedc7")
		beam.spot_range=42. if car else 31.
		beam.spot_angle=26. if car else 30.
		beam.spot_attenuation=1.42
		beam.spot_angle_attenuation=1.73
		beam.shadow_enabled=false
		beam.visible=false
		beams.append(beam)
	rear=OmniLight3D.new()
	pivot.add_child(rear)
	rear.position=Vector3(0.,.54 if car else .8,-(width+half)-.091)
	rear.light_color=Color("ff3013")
	rear.omni_range=3.2 if car else 1.9
	rear.visible=false
	pose(0.)

func forward()->Vector2:
	return bearing(yaw)

func fwd_speed()->Vector2:
	return forward()*velocity

func speed_limit()->float:
	var t:int=ground.terrain_code(p)
	if t in [1,8]:return engine_limit
	if t in [5,7]:return 5. if car else 6.
	return 10.8 if car else 12.4

func exit_point()->Vector2:
	var d:=forward()
	var s:=side(yaw)
	for offset in ([1.47,1.94,2.63] if car else [1.00,1.4,1.94]):
		for sign_ in [-1.,1.]:
			for z in ([.35,-.83,.87] if car else [.0,-.48]):
				var q:Vector2=p+s*sign_*offset+d*z
				if not ground.clear(q,.415) or ground.terrain_code(q)==3 or absf(ground.height(q)-vertical)>.64:continue
				if not ground.clear(p.lerp(q,.66),.25):continue
				return q
	for z in [-1.,1.]:
		var q:Vector2=p+d*z*(2.92 if car else 1.59)
		if ground.clear(q,.37) and ground.terrain_code(q)!=3 and absf(ground.height(q)-vertical)<.64:return q
	return Vector2.INF

func near_dist(at:Vector2)->float:
	var delta:=at-p
	var ax:=half
	return (delta-forward()*clampf(delta.dot(forward()),-ax,ax)).length()

func move(dt:float,throttle:float,turn:float,brake:bool,sport:bool):
	active=true
	contact=maxf(0.,contact-dt)
	scrape_cooldown=maxf(0.,scrape_cooldown-dt)
	crashed=false
	ground.boundary=false
	var before:=velocity
	var v:=absf(velocity)
	var limit:=speed_limit()
	var max_speed:float=minf(limit,engine_limit*(1. if sport else .77))
	var intended:=throttle
	if cruise and throttle>=-.1 and not brake:
		intended=maxf(throttle,clampf((19.15-v)*.4,.0,1.))
	elif brake or throttle<-.1:cruise=false
	braking=brake or (velocity*intended<-.11)
	var traction:float=(6.9 if car else 8.75) if sport else (5.32 if car else 6.55)
	traction*=power
	if brake:
		velocity=move_toward(velocity,0.,dt*(13.8 if car else 12.4))
		reverse_wait=.15
	elif intended*velocity<-.11:
		velocity=move_toward(velocity,0.,dt*10.6)
		reverse_wait=.19 if velocity>=-.01 and intended<0. else 0.
	elif intended<-.1:
		reverse_wait=maxf(0.,reverse_wait-dt)
		if reverse_wait<=0.:velocity=maxf(-minf(engine_limit*.16,6.2 if car else 4.31),velocity+intended*dt*3.98*power)
	elif intended>.01:
		reverse_wait=0.
		if velocity<max_speed:
			velocity=minf(velocity+traction*dt*intended*(1.-.52*pow(v/37.,1.5)),max_speed)
	else:
		reverse_wait=0.
		velocity=move_toward(velocity,0.,dt*(.92+.0037*v*v if car else 1.19+.0036*v*v))
	if v>max_speed+.02 and velocity>0.:
		velocity=move_toward(velocity,max_speed,dt*(10.6 if limit<14. else 3.1))
	var accel:=clampf((velocity-before)/dt,-14.,9.)
	gas=move_toward(gas,absf(throttle) if not braking else .0,dt*3.05)
	# Reduced lock at speed prevents instant spins and keeps curves controllable
	# with a digital keyboard. The low-speed limit comes from the wheelbase.
	var max_curvature:float=clampf((8.0 if car else 8.45)/(v*v+5.),.008,.279 if car else .587)
	var full_lock:=atan(wheelbase*max_curvature)
	var response:=3.35 if car else 3.88
	if absf(turn)<.02 or signf(turn)!=signf(steer):response*=1.83
	steer=move_toward(steer,turn,response*dt*(1.18 if v<5. else .95))
	angle=steer*full_lock
	var curvature:=tan(angle)/wheelbase
	var dy:=curvature*velocity*dt
	var travel:=velocity*dt
	var iters:=ceili(maxf(absf(travel)+absf(dy)*(2.32 if car else 1.03),.01)/(.32 if car else .213))
	var covered:=0.
	if absf(travel)>.000001:
		for k in iters:
			var a:=yaw+dy/iters
			var h:=bearing(a)
			var q:=p+bearing((yaw+a)*.5)*travel/iters
			if not passable(q,h):
				# Preserve tangential motion against walls. Head-on contact stops
				# at the last valid pose and permits immediately reversing away.
				var n:Vector2=ground.hit
				var displacement:=q-p
				var sliding:=displacement.slide(n)
				var glide:=p+sliding+n*.012
				if sliding.length_squared()>displacement.length_squared()*.68 and passable(glide,forward()):
					p=glide
					covered+=sliding.length()
					velocity*=.959
					yaw=lerp_angle(yaw,heading(sliding*signf(velocity)),.19)
					contact=.26
				else:
					crashed=v>1.3 and scrape_cooldown<=0.
					if crashed:scrape_cooldown=.68
					contact=.45
					velocity=0.
					braking=true
					cruise=false
					reverse_wait=0.
					break
			else:
				yaw=wrapf(a,-PI,PI)
				p=q
				covered+=absf(travel)/iters
	wheel_spin=wrapf(wheel_spin+covered*signf(before+velocity)/tire,-PI,PI)
	if kind=="cycle":pedals=wrapf(pedals+covered*signf(before+velocity)*1.186,-PI,PI)
	distance+=covered
	idle=idle+dt if absf(velocity)<.1 else 0.
	var slope:=forward()*wheelbase*.5
	var low:float=ground.height(p-slope)
	var high:float=ground.height(p+slope)
	var centre:float=ground.height(p)
	var middle:=lerpf(centre,(low+high)*.5,.64)
	vertical=lerpf(vertical,middle,1.-exp(-dt*29.))
	pitch=lerpf(pitch,clampf(atan2(low-high,wheelbase),-.105,.105),1.-exp(-dt*13.))
	dynamics=lerpf(dynamics,-clampf(accel*.0026,-.037,.025),1.-exp(-dt*10.1))
	var bank:=clampf(atan(curvature*v*v/9.81),-.658,.658)
	lean=lerpf(lean,(-.058 if car else .83)*bank,1.-exp(-dt*(7.21 if car else 6.6)))
	brake_intensity=move_toward(brake_intensity,1. if braking else 0.,dt*12.)
	if ground.terrain_code(p) in [1,8] and p.distance_squared_to(last_road)>144. and contact<=0.:
		safe_pos=last_road
		safe_yaw=yaw
		last_road=p

func park():
	active=false
	velocity=0.
	lean=0.
	steer=0.
	gas=0.
	cruise=false
	angle=0.
	dynamics=0.
	braking=false
	brake_intensity=.0

func reset():
	if passable(safe_pos,bearing(safe_yaw)):place(safe_pos,safe_yaw)
	else:place(spawn,start_yaw)
	repair_count+=1

func wipe(phase:float):
	var hinge:=Basis(Vector3.RIGHT,wiper_slope)
	wipers.basis=hinge*Basis(Vector3.UP,phase*1.015)
	other_wiper.basis=hinge*Basis(Vector3.UP,phase*1.132)
	body.set_instance_shader_parameter("wiping",phase)

func pose(dusk:float):
	if not root:return
	root.position=Vector3(p.x,vertical+.01,p.y)
	root.rotation.y=PI-yaw
	pivot.rotation=Vector3(pitch+dynamics,.0,lean)
	body.set_instance_shader_parameter("brake",brake_intensity)
	body.set_instance_shader_parameter("instruments",Vector4(p.x,p.y,yaw,absf(velocity)))
	wheel_angle=-angle*2.017
	if column:
		column.basis=Basis(Vector3.RIGHT,.257)*Basis(Vector3.BACK,wheel_angle)
		for k in doors.size():
			var s:=1 if k==0 else -1
			doors[k].rotation.y=-float(s)*aperture*1.096 if s==access_side else .0
	for i in wheels.size():
		var wh=wheels[i]
		if kind=="cycle" and i==2:
			wh.rotation.x=pedals
			continue
		var front:bool=i>=(wheels.size()>>1) if car else i==0
		wh.basis=Basis(Vector3.UP,-angle if front else 0.)*Basis(Vector3.RIGHT,wheel_spin)
	for b in beams:
		b.visible=dusk>.36 and active and kind!="cycle"
		b.light_energy=lerpf(.0,4.3,smoothstep(.36,.91,dusk))
	rear.visible=dusk>.41 and active and kind!="cycle" and brake_intensity>.08
	rear.light_energy=dusk*brake_intensity*1.04

