class_name RoutePilot
extends RefCounted

# Optional lane-following assistance for the six survey itineraries. It only
# supplies pedal/steering inputs, never writes a position, speed or heading.
const Ride=preload("res://core/ride.gd")
var target_speed:=0.
var last_mark:=.0
var margin:=.0
var cruise_speed:=23.8
var slow_points:=PackedVector2Array()
var active:=false
var trail_id:=-1
var stopped_at_end:=false
var limit_since:=.0
var deviation:=.0
var use_signals:=true
var detected_red:=false
var waiting:=0.
var signals:=[]
var brake_dist:=10000.
var nearest_signal:=1000.
var phase_time:=.0

func begin(nav,v):
	active=true
	trail_id=nav.route_changed
	stopped_at_end=false
	limit_since=.0
	deviation=.0
	waiting=0.
	last_mark=nav.snap(v.p)
	nav.progress=last_mark
	slow_points.clear()
	for i in range(1,nav.path.size()-1):
		var dist:float=nav.distances[i]
		var diff:=.0
		var radius:=10000.
		for r in [3.5,8.,16.,29.]:
			var x:Vector2=nav.fetch(dist-r)
			var y:Vector2=nav.path[i]
			var z:Vector2=nav.fetch(dist+r)
			var u:=absf((y-x).angle_to(z-y))
			if u<.013:continue
			var curvature:=2.*sin(u)/maxf(.05,x.distance_to(z))
			if curvature<.001:continue
			radius=minf(radius,1./curvature)
			diff=maxf(diff,u)
		if radius<173.:
			var speed:=clampf(sqrt(radius*4.35),3.18,28.)
			if diff>.98:speed=minf(speed,5.55)
			slow_points.append(Vector2(dist,speed))
	signals=nav.env.guide.signals

func red_light(v,phase:float)->float:
	var result:=INF
	for signal0 in signals:
		var dx:float=float(signal0[0])-v.p.x
		var dz:float=float(signal0[1])-v.p.y
		if absf(dx)>100. or absf(dz)>100.:continue
		var delta:=Vector2(dx,dz)
		if fposmod(phase+13.*signal0[4],26.)<10.7:continue
		var tangent:=Vector2(signal0[2],signal0[3])
		if tangent.dot(v.forward())<.935:continue
		var side:=tangent.cross(-delta)
		if side< -5.5 or side>8.5:continue
		var r:=tangent.dot(delta)
		if r>1.05:result=minf(r,result)
	return result

func input(nav,v,dt:float,phase:float,obstacle:=INF)->Vector2:
	if nav.path.size()<2 or nav.route_changed!=trail_id:
		active=false
		return Vector2.ZERO
	var progress:float=nav.snap(v.p)
	nav.progress=progress
	deviation=maxf(deviation,nav.cross_track)
	var speed:=absf(float(v.velocity))
	if nav.cross_track>16.:
		active=false
		return Vector2.ZERO
	var remain:float=nav.total-progress
	var car:bool=v.car
	var forward:Vector2=v.forward()
	var preview:=2.42+speed*.42 if car else 1.88+speed*.36
	var aim:Vector2=nav.fetch(minf(nav.total,progress+preview))
	var delta:Vector2=aim-v.p
	var max_turn:float=clampf((8.0 if car else 8.45)/(speed*speed+5.),.008,.279 if car else .587)
	var angle_diff:=forward.angle_to(delta)
	var turn:=atan2(2.*v.wheelbase*sin(angle_diff),maxf(.4,delta.length()))/atan(v.wheelbase*max_turn)
	var vel:=cruise_speed
	var max_dec:float=6.45
	for entry in slow_points:
		var left:float=entry.x-progress
		if left< -5.4:continue
		if left>90.:break
		vel=minf(vel,sqrt(entry.y*entry.y+2.*max_dec*maxf(.0,left-4.2)))
	if absf(angle_diff)>.36:vel=minf(vel,6.0)
	elif absf(angle_diff)>.16:vel=minf(vel,11.)
	if nav.cross_track>4.:vel=minf(vel,4.4)
	var signal0:float=red_light(v,phase) if use_signals else INF
	nearest_signal=signal0
	detected_red=signal0<60.
	brake_dist=minf(minf(signal0-3.4,obstacle-2.3),remain-1.35)
	if detected_red and speed<.37:waiting+=dt
	vel=minf(vel,sqrt(2.*5.27*maxf(.0,brake_dist)))
	if brake_dist<1.15:vel=0.
	target_speed=vel
	if remain<2.9 and speed<.12:
		active=false
		stopped_at_end=true
	if speed<.09 and vel>2. and not detected_red:limit_since+=dt
	else:limit_since=.0
	if limit_since>2.:active=false
	last_mark=progress
	var pedal:=clampf((vel-speed)*1.5,-1.,1.)
	if vel<.2 and speed<.27:pedal=.0
	if vel-speed< -.09:pedal=-1.
	return Vector2(clampf(turn,-1.,1.),pedal)

