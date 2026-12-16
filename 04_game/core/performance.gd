extends RefCounted
# YONGCHENG • 3.0 / Human motion selection
# Each take contains 60 Hz retargeted joint rotations, contacts, hand
# and foot positions, measured speed and the heading of its root path.
const Cast=preload("res://core/cast.gd")
const MIRROR=[0,1,2,3,4,5,14,15,16,17,18,19,20,21,6,7,8,9,10,11,12,13]
var q:Array[Quaternion]=[]
var root:=Vector3.ZERO
var contact:=Vector2.ONE
var running:=.0
var phase:=.0
var last_speed:=.0
var clock:=.0
var event:=""
var elapsed:=.0
var duration:=.0
var entry:=.0
var tail:=.0
var flip:=false
var stilting:=.0
var lockout:=.0
var air_time:=.0
var recovery:=.0
var intent:=-1.
var desired_turn:=.0
var variant:=0
var settled:=false
var was_moving:=false
var was_airborne:=false
var pose_bias:=.0
var source:="idle"
var first_step:=true
var search_count:=0
var last_cost:=.0
var near:=true
var step_wait:=.0
var last_foot:=-1
var impact:=.0
var now:=.0
var stride_factor:=1.

func setup(seed0:int,leg_ratio:float):
	variant=seed0
	q.resize(22)
	q.fill(Quaternion.IDENTITY)
	clock=fposmod(float(seed0)*.817,7.58)
	phase=fposmod(float(seed0)*.181,1.)
	stride_factor=leg_ratio

func reset():
	settled=false
	event=""
	lockout=.0
	recovery=.0
	air_time=.0
	was_moving=false
	was_airborne=false
	last_foot=-1
	step_wait=.0
	last_speed=.0
	pose_bias=.0
	impact=.0

func _sample(clip:String,frame:float,amount:float,mirror:=false):
	var c:Dictionary=Cast.clips[clip]
	var t:=clampf(frame,.0,float(c.n))
	var index:=mini(int(t),c.n-1)
	var frac:=t-index
	var offset:=index*22
	var track:Array[Quaternion]=c.q
	var hips:Vector3=c.root[index].lerp(c.root[index+1],frac)
	var feet:Vector2=c.plant[index].lerp(c.plant[index+1],frac)
	if mirror:
		hips.x=-hips.x
		feet=Vector2(feet.y,feet.x)
	if amount>.49:source=clip
	root=root.lerp(hips,amount)
	contact=contact.lerp(feet,amount)
	for j in 22:
		var k:int=offset+(MIRROR[j] if mirror else j)
		var r:=track[k].slerp(track[k+22],frac)
		if mirror:r=Quaternion(r.x,-r.y,-r.z,r.w)
		q[j]=r if amount>.999 else q[j].slerp(r,amount)

# Search a small set of clips only when the requested trajectory changes.
# The query is the last evaluated skeleton, including ground constraints.
func _search(keys:Array,from:float,to:float,points:PackedVector3Array,speed:float,turn:float,allow_mirror:=true):
	var score:=INF
	var winner:=""
	var at:=0
	var swapped:=false
	var a0:Vector3=points[8]-points[0]
	var a1:Vector3=points[16]-points[0]
	var h0:Vector3=points[13]-points[0]
	var h1:Vector3=points[21]-points[0]
	for key in keys:
		var c:Dictionary=Cast.clips[key]
		var facing:PackedFloat32Array=c.yaw
		var foot:PackedVector3Array=c.feet
		var hand:PackedVector3Array=c.hands
		var velocity:PackedFloat32Array=c.v
		var pad:PackedVector2Array=c.plant
		var n:int=c.n
		for j in range(int(n*from),maxi(int(n*from)+1,int(n*to)),2):
			var end:=mini(j+23,n)
			for mirror in (2 if allow_mirror else 1):
				var s:=-1. if mirror==1 else 1.
				var a:=j*2+mirror
				var b:=j*2+1-mirror
				var reflect:=Vector3(s,1.,1.)*stride_factor
				var feet:=a0.distance_squared_to(foot[a]*reflect)+a1.distance_squared_to(foot[b]*reflect)
				var hands:=h0.distance_squared_to(hand[a]*reflect)+h1.distance_squared_to(hand[b]*reflect)
				var lock:=contact.distance_squared_to(pad[j] if mirror==0 else Vector2(pad[j].y,pad[j].x))
				var heading:=angle_difference((facing[end]-facing[j])*s,turn*.63)
				var ds:=velocity[j]-speed
				var diff:=feet*5.6+hands*.73+lock*.036+heading*heading*.61+ds*ds*.044
				if diff<score:
					score=diff
					winner=key
					at=j
					swapped=mirror==1
	last_cost=score
	search_count+=1
	event=winner
	entry=at
	flip=swapped
	elapsed=.0

func _begin(keys:Array,lo:float,hi:float,d:float,points:PackedVector3Array,speed:float,turn:=.0,allow_flip:=true):
	_search(keys,lo,hi,points,speed,turn,allow_flip)
	duration=d
	tail=float(Cast.clips[event].n)
	lockout=d*.84
	pose_bias=.124

func _loops(pace:float,dt:float,dist:float):
	# Synchronous left / right contacts across all the speed layers. A
	# travelled metre advances the same phase even at a different frame rate.
	var base:="slow" if variant%3!=1 else "casual"
	var next:="walk" if variant%3!=2 else "amble"
	var v:=pace/stride_factor
	var mix0:=smoothstep(1.12,1.78,v)
	if v>=1.78:
		base="walk"
		next="jog"
		mix0=smoothstep(1.78,2.86,v)
	if v>=2.86:
		base="jog"
		next="run"
		mix0=smoothstep(2.86,4.16,v)
	if v>=4.16:
		base="run"
		next="dash"
		mix0=smoothstep(4.16,5.4,v)
	var c0:Dictionary=Cast.clips[base]
	var c1:Dictionary=Cast.clips[next]
	var stride:=lerpf(float(c0.speed)*float(c0.span),float(c1.speed)*float(c1.span),mix0)*stride_factor
	var delta:=clampf(dist/maxf(stride,.94),.0,dt*1.94)
	phase=fposmod(phase+delta,1.)
	_sample(base,phase*float(c0.n),1.)
	if mix0>.001:_sample(next,phase*float(c1.n),mix0)
	if v<1.08:
		var relaxed:=1.-smoothstep(.035,1.08,v)
		_sample("idle",fposmod(clock*60.,float(Cast.clips.idle.n)),relaxed*.69)

func _phase_for_exit(pts:PackedVector3Array,speed:float):
	# Select which foot to return to. Never rewind an in-progress loop.
	var prev:=event
	var saved_entry:=entry
	var saved_elapsed:=elapsed
	var mirror:=flip
	var clip:="walk" if speed<2.15 else ("run" if speed<4.35 else "dash")
	_search([clip],0.,1.,pts,speed,.0,false)
	phase=entry/float(Cast.clips[clip].n)
	event=prev
	entry=saved_entry
	elapsed=saved_elapsed
	flip=mirror

func evaluate(dt:float,speed:float,dist:float,turn:float,airborne:bool,vy:float,points:PackedVector3Array)->bool:
	speed=maxf(speed,0.)
	clock+=dt
	now+=dt
	running=smoothstep(1.62,4.63,speed)
	pose_bias=maxf(.0,pose_bias-dt)
	lockout=maxf(.0,lockout-dt)
	step_wait=maxf(.0,step_wait-dt)
	impact=move_toward(impact,.0,dt*3.1)
	var moving:=(speed>.19 if intent<.0 else intent>.05 and (speed>.075 or dist>.00001))
	var going:=maxf(speed,intent)
	var around:=desired_turn if absf(desired_turn)>.25 else turn
	var landed:=not airborne and was_airborne
	if landed:
		recovery=.278
		impact=1.
		pose_bias=.106
		event=""
		lockout=.21
	if airborne:
		if not was_airborne:
			event=""
			air_time=.0
			recovery=.0
			pose_bias=.087
		air_time+=dt
	elif settled and not landed and near and (lockout<.14 or moving!=was_moving) and not was_airborne:
		if moving!=was_moving:
			if moving:
				if going>3.1:
					_begin(["launch"],.0,.27,.44,points,speed)
					tail=minf(tail,entry+38.)
				else:
					_begin(["start","start_b"],.095,.43,.40,points,speed)
					tail=minf(tail,entry+43.)
			elif last_speed>.45:
				if last_speed>=2.85:_begin(["brake","brake_b"],.0,.46,.56,points,last_speed)
				else:_begin(["halt","halt_b"],.0,.57,.47,points,last_speed)
				tail=minf(tail,entry+47.)
			elif not moving and event!="":
				event=""
				pose_bias=.09
		elif absf(around)>1.60 and moving and speed>.70:
			_begin(["pivot","pivot_b"],.18,.52,.442,points,speed,around)
			tail=minf(tail,entry+53.)
		elif absf(around)>.88 and moving and speed>1.17:
			var take:=["cut_l","cut_r"] if speed>2.78 else ["left","right"]
			_begin(take,.19,.54,.402,points,speed,around,false)
			tail=minf(tail,entry+38.)
		elif absf(around)>.83 and speed<.28:
			_begin(["in_l","in_r"],.14,.47,.484,points,speed,around,false)
	if event!="" and not airborne:
		elapsed+=dt
		if elapsed>duration*.62 and elapsed-dt<=duration*.62 and moving:
			_phase_for_exit(points,speed)
		if elapsed>=duration:
			event=""
			pose_bias=.068
	elif moving and not was_moving and not airborne and not settled:
		phase=fposmod(.177*variant,.997)
	if (speed>.071 or moving) and not airborne:
		_loops(speed,dt,dist)
	else:_sample("idle",fposmod(clock*60.,float(Cast.clips.idle.n)),1.)
	if event!="":
		var t:=clampf(elapsed/duration,.0,1.)
		var strength:=smoothstep(.0,.17,t)*(1.-smoothstep(.59,1.,t))
		if event.begins_with("brake") or event.begins_with("halt"):
			strength*=1.-smoothstep(.04,.32,t)*(.47 if moving else .0)
		_sample(event,lerpf(entry,tail,t),strength,flip)
	if airborne:
		var t:=clampf((4.87-vy)/9.74,0.,1.)
		var moving_jump:=speed>1.15
		var wanted:="jump" if moving_jump else "hop"
		var sample0:=lerpf(21.,53.,t) if moving_jump else lerpf(24.,56.,t)
		_sample(wanted,sample0,1.)
		# The physical controller already moves the capsule through its arc.
		root.y=.899-.062*sin(t*PI)
		contact=Vector2.ZERO
	elif recovery>.0:
		var t:=1.-recovery/.278
		_sample("jump" if speed>1.1 else "hop",lerpf(54.,75.,t),1.-smoothstep(.07,.98,t))
		recovery=maxf(.0,recovery-dt)
		root.y=minf(root.y,.947)
	var struck:=false
	var foot:=0 if contact.x>contact.y else 1
	if speed>.48 and not airborne and step_wait<=0. and contact[foot]>.53 and foot!=last_foot:
		struck=true
		last_foot=foot
		step_wait=.154
	if speed<.12:last_foot=-1
	last_speed=speed
	was_airborne=airborne
	was_moving=moving
	settled=true
	desired_turn=.0
	return struck

