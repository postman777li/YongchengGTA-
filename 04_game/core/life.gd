class_name StreetLife
extends Node3D

# Street life shares the same metric coordinates, signal clock, height sampler
# and visibility ranges as the player's drive. Only populate nearby strips.
const Fleet=preload("res://core/fleet.gd")
const Terrain=preload("res://core/ground.gd")
const Walker=preload("res://core/walker.gd")
const Ride=preload("res://core/ride.gd")
const CAR=0
const BIKE=1
const FOOT=2
const MARKET=3
const COLOURS=["f5f7fa","d6d3ca","23435a","a0a09b","ffffff","bc3634","202631","9cb0bc","d4d7df","f5faf8","5a5049","cc9847","d3d6d5","536563","507b94","c6cbd1","648981","4d5869","36414b","b7b0a4","25232a","eae6df"]
const CLOTHES=["e7c89e","83afae","587b96","b85636","da8d46","eac995","a6c7c5","232e47","56463d","b4bf84","737b90","954f58","e8e4cf","439b92","8a7899","4b6164","ecedae","ac5160","f0e5d8","bea498","2b4044","f1eee9","507391"]
const RADIUS=[[169.,81.,72.,66.],[240.,115.,104.,91.],[314.,142.,133.,102.]]
const LIMITS=[[15,4,10,12],[27,7,21,18],[41,9,32,22]]
const LIMIT_AT_BOOT=[6,3,6,6]
const GAPS=[22.,11.3,4.47,1.11]
const SEPARATION=[3.9,1.91,1.05,1.]
var game
var lines:Array=[]
var cells:Dictionary={}
var decoded:Dictionary={}
var active:=[]
var pool:=[[],[],[],[]]
var pinned:Dictionary={}
var activity:=[0,0,0,0]
var steam:=[]
var steam_material:ShaderMaterial
var rng:=RandomNumberGenerator.new()
var level:=1
var crowd:=true
var traffic:=true
var initialized:=false
var centre:=Vector2.INF
var refresh:=-1.
var tick:=0
var age:=0.
var spawn_time:=0.
var warmup:=true
var spawn_serial:=0
var halt_events:=0
var contact_avoidance:=0
var metres:=.0
var born:=0
var recycled:=0
var touching:=0
var lod_time:=.0
var density:=.0
var steam_home:=Vector2.INF
var flow_sound:=.0
var tone:=.0

class Strip:
	var id:=0
	var kind:=0
	var speed:=.0
	var length:=.0
	var preference:=0
	var points:=PackedVector2Array()
	var at:=PackedFloat32Array()
	var lights:=[]
	func _init(n:int,r:Array):
		id=n
		kind=int(r[0])
		speed=float(r[1])
		lights=r[4]
		preference=int(r[5])
		var prev:=Vector2.ZERO
		for pair in r[3]:
			var p:=Vector2(pair[0],pair[1])
			if not at.is_empty():length+=p.distance_to(prev)
			at.append(length)
			points.append(p)
			prev=p
	func point(s:float)->Vector2:
		var i:=clampi(at.bsearch(s),1,at.size()-1)
		return points[i-1].lerp(points[i],clampf((s-at[i-1])/maxf(.001,at[i]-at[i-1]),0.,1.))
	func tangent(s:float,delta:=1.)->Vector2:
		return point(s-delta).direction_to(point(s+delta))

class Person:
	var kind:=0
	var line:Strip
	var root:Node3D
	var driver
	var body:MeshInstance3D
	var shade:=Color.WHITE
	var variant:=0
	var pos:=Vector2.ZERO
	var dir:=Vector2.UP
	var s:=.0
	var sign0:=1.
	var speed:=.0
	var goal:=.0
	var top:=.0
	var distance:=.0
	var phase:=.0
	var wait:=.0
	var gaze:=.0
	var local_age:=.0
	var skip:=.0
	var braking:=.0
	var target_brake:=false
	var amber:=-1
	var red:=false
	var vendor:=false
	var slot:=-1
	var y:=.0
	var spacing:=.0
	var length:=.0
	var lid:=.0
	var opacity:=1.
	var meshes:=[]
	var out:=false
	var idle:=.0
	var key:=0
	var time_react:=.0
	var wheels:=[]
	var radius:=.335
	var spin:=.0
	var mode:=""
	var paint:=Color.WHITE
	var home:=Vector2.ZERO
	var facing:=Vector2.UP
	var hp:=100.
	var hurt:=.0
	var knock:=.0
	var push:=Vector2.ZERO
	var drift:=Vector2.ZERO
	var brawl:=.0
	var strike:=.0
	var cooldown:=.0
	var freeze:=.0
	var flee:=.0
	var unseated:=false
	var stopped:=false
	var detached:=false
	var on_shift:=false
	var pursuing:=false
	var sidestep:=.0
	var offset:=.0
	var stalled:=.0
	var patrol:Node3D
	var patrol_light:OmniLight3D
	func alpha(value:float):
		value=clampf(value,.0,1.)
		if absf(value-opacity)<.014 and value>0. and value<1.:return
		if value==opacity:return
		opacity=value
		root.visible=value>.008
		for obj in meshes:obj.set_instance_shader_parameter("dissolve",1.-value)

func setup(g):
	game=g
	rng.seed=313710013
	var file:=FileAccess.get_file_as_string("res://world/life.yc")
	var graph=JSON.parse_string(file)
	if not graph or not "lines" in graph:
		push_warning("街头活动走线不可用")
		return
	lines=graph.lines
	cells=graph.cells
	steam_material=ShaderMaterial.new()
	steam_material.shader=load("res://shaders/steam.gdshader")
	var foam=QuadMesh.new()
	foam.size=Vector2(1.29,1.72)
	foam.material=steam_material
	for i in 8:
		var q:=MeshInstance3D.new()
		q.mesh=foam
		q.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		q.visible=false
		q.extra_cull_margin=1.8
		add_child(q)
		steam.append(q)
	initialized=true
	set_options(g.store.config)
	print("街道活动 | ",lines.size()," 条分段轨迹")

func set_options(c:Dictionary):
	var reset:bool=crowd!=c.crowd or traffic!=c.traffic or level!=c.quality
	crowd=c.crowd
	traffic=c.traffic
	level=int(c.quality)
	if initialized and reset:clear_area()

func clear_area():
	for p in active:_free_person(p)
	active.clear()
	activity=[0,0,0,0]
	pinned.clear()
	for puff in steam:puff.visible=false
	steam_home=Vector2.INF
	centre=Vector2.INF
	warmup=true
	spawn_time=0.
	refresh=-1.

func _free_person(p:Person):
	if p.slot>=0:pinned.erase(p.slot)
	activity[p.kind]-=1
	p.root.visible=false
	p.line=null
	pool[p.kind].append(p)
	recycled+=1

func _derive_person(kind:int,variant:int)->Person:
	var free_list:Array=pool[kind]
	if not free_list.is_empty():return free_list.pop_back()
	var p:=Person.new()
	p.kind=kind
	p.variant=variant
	p.root=Node3D.new()
	add_child(p.root)
	if kind==CAR:
		p.mode=Fleet.TRAFFIC[variant%Fleet.TRAFFIC.size()]
		p.body=game.stream.model(p.mode+"_shell",p.root)
		var spec:=Fleet.specs(p.mode)
		p.length=spec[0]+spec[1]
		p.radius=spec[3]
		var part:String=(p.mode if p.mode in Fleet.MAKES or p.mode in ["mini","wagon"] else "sedan")+"_axle"
		for z in [-spec[2],spec[2]]:
			p.wheels.append(game.stream.model(part,p.root,Vector3(0.,p.radius,z)))
	elif kind==BIKE:
		p.mode="cycle" if variant%5<3 else "moped"
		p.body=game.stream.model(p.mode+"_frame",p.root)
		var spec:=Fleet.specs(p.mode)
		p.length=spec[0]+spec[1]
		p.radius=spec[3]
		for z in [-spec[2],spec[2]]:
			p.wheels.append(game.stream.model(p.mode+"_wheel",p.root,Vector3(0.,p.radius,z)))
		if p.mode=="cycle":p.wheels.append(game.stream.model("crank",p.root,Vector3(0.,.306,-.079)))
	if kind!=CAR:
		p.driver=Walker.new()
		p.root.add_child(p.driver)
		p.shade=Color(CLOTHES[variant%CLOTHES.size()])
		p.driver.build(game.stream,false,variant,p.shade)
		if kind==MARKET:p.driver.scale.y*=1.031
		if kind==BIKE:p.driver.scale=Vector3.ONE
	for item in p.root.find_children("*","MeshInstance3D",true,false):
		p.meshes.append(item)
	return p

func _place(k:int,line0,s:float,forward:float,q:Vector2,dir:Vector2,slot:=-1):
	var style:=rng.randi_range(4,2035)
	var p:=_derive_person(k,style)
	p.home=q
	p.facing=dir
	p.hp=100.
	p.hurt=0.
	p.knock=0.
	p.push=Vector2.ZERO
	p.brawl=0.
	p.strike=0.
	p.cooldown=0.
	p.freeze=0.
	p.flee=0.
	p.unseated=false
	p.stopped=false
	p.detached=false
	p.on_shift=false
	p.pursuing=false
	p.sidestep=0.
	p.offset=0.
	p.stalled=0.
	p.drift=Vector2.ZERO
	if p.patrol:p.patrol.visible=false
	if p.patrol_light:p.patrol_light.visible=false
	if p.driver:
		p.driver.visible=true
		p.driver.greeting=.0
		p.driver.reaching=.0
		p.driver.carry(0)
		p.driver.rotation=Vector3.ZERO
		p.driver.position=Vector3.ZERO
	p.slot=slot
	p.red=false
	p.amber=-1
	p.line=line0
	p.s=s
	p.sign0=forward
	p.time_react=.0
	p.out=false
	p.idle=.0
	p.wait=.0
	p.pos=q
	p.dir=dir
	p.key=spawn_serial
	spawn_serial+=1
	p.y=game.ground.height(q)+.008
	p.phase=rng.randf_range(.0,6.28)
	p.distance=centre.distance_to(p.pos)
	p.local_age=.0
	p.gaze=.0
	p.skip=.0
	p.braking=.0
	p.target_brake=false
	p.vendor=false
	p.spacing=rng.randf_range(1.7,3.05)
	p.lid=rng.randf_range(.0,.83)
	if line0==null and k==FOOT:
		p.detached=true
		p.speed=.0
		p.top=1.42
		p.goal=.0
		p.flee=4.5
	elif k==MARKET:
		var item:Array=game.ground.guide.actors[slot]
		pinned[slot]=true
		p.y=float(item[2])
		p.vendor=item[5]=="vendor"
		p.driver.workwear(p.vendor)
		p.top=.0
		p.speed=.0
		p.goal=.0
	else:
		p.top=line0.speed*rng.randf_range(.818,1.149)
		if k==BIKE and p.mode=="moped":p.top*=1.46
		if k==FOOT and style%12==0:p.top*=1.64
		p.speed=p.top*(.86 if k==CAR else 1.)
		p.goal=p.top
		if k==CAR:
			for j in line0.lights.size():
				var light:Array=line0.lights[j]
				var delta:float=light[0]-s
				if delta>.0 and delta<36. and fposmod(game.light.signal_time+light[1]*13.,26.)>=10.7:
					p.speed=minf(p.speed,sqrt(maxf(.0,(delta-3.71)*6.)))
					p.goal=p.speed
	if p.body:
		var paint:=Color(COLOURS[style%COLOURS.size()])
		if k==CAR and p.mode=="mini":
			paint=Color(["b5d8c9","a8c4da","e7d6b2","e4d0d3","f7f7f5","7a8186","9ca9bf"][style%7])
		elif k==CAR and p.mode=="wagon":
			paint=Color(["a0a6a6","ced3d2","e7e7e4","dedcd3","355675","afb2a9"][style%6])
		p.paint=paint
		p.body.set_instance_shader_parameter("lacquer",paint)
		p.body.set_instance_shader_parameter("brake",.0)
	p.root.position=Vector3(p.pos.x,p.y,p.pos.y)
	p.root.rotation=Vector3(.0,atan2(dir.x,dir.y),.0)
	p.root.visible=true
	p.alpha(1. if warmup or k==MARKET or p.distance<42. else .01)
	if p.driver:
		if k==BIKE:p.driver.ride(.0,0.,p.speed,p.mode=="cycle",p.phase,p.mode=="moped")
		else:p.driver.stand(.0,p.speed,0.,false,0.,.0)
	activity[k]+=1
	active.append(p)
	born+=1

func _steam_around():
	for item in steam:item.visible=false
	steam_home=centre
	var n:=0
	var pivot:=Terrain.index(centre)
	for i in range(-1,2):
		for j in range(-1,2):
			var key:=Terrain.tag(pivot+Vector2i(i,j))
			for fx in game.ground.guide.effects.get(key,[]):
				if fx[3]!="steam" or n>=steam.size():continue
				var p:=Vector2(fx[0],fx[1])
				if p.distance_squared_to(centre)>4400.:continue
				var scale0:float=fx[4]*1.23
				var f:MeshInstance3D=steam[n]
				f.position=Vector3(p.x,fx[2]+.86*scale0,p.y)
				f.set_instance_shader_parameter("amount",scale0)
				f.set_instance_shader_parameter("delay",n*3.819)
				f.visible=true
				n+=1

func _pinned():
	if not crowd:return
	var list:Array=game.ground.guide.actors
	for i in list.size():
		if pinned.has(i):continue
		var k:Array=list[i]
		var q:=Vector2(k[0],k[1])
		if q.distance_to(centre)>RADIUS[level][MARKET] or activity[MARKET]>=LIMITS[level][MARKET]:continue
		_place(MARKET,null,0.,1.,q,Vector2(k[3],k[4]),i)

func _get_line(i:int)->Strip:
	if not decoded.has(i):decoded[i]=Strip.new(i,lines[i])
	return decoded[i]

func _free(p:Vector2,k:int)->bool:
	if game.title_shot and game.title_shot.active and p.distance_to(centre)<14.:return false
	if game.actor and game.actor.visible:
		if game.actor.p.distance_to(p)<([15.,4.3,2.7][k] if not warmup else [8.8,3.41,1.54][k]):return false
		for r in game.actor.rides:
			if r.near_dist(p)<[3.61,1.83,1.09][k]:return false
	for a:Person in active:
		if a.out:continue
		var limit:float=GAPS[k] if a.kind==k else maxf(SEPARATION[k],SEPARATION[a.kind])
		if p.distance_squared_to(a.pos)<limit*limit:return false
	return true

func _populate():
	if steam_home.distance_squared_to(centre)>121.:_steam_around()
	_pinned()
	if not traffic and not crowd:return
	var cap:Array=LIMITS[level]
	var radius:Array=RADIUS[level]
	var cell:=Terrain.index(centre,128.)
	var depth:=3 if level>1 else 2
	var choices:=[[],[],[]]
	var view:Vector3=-game.camera.global_basis.z
	var face:=Vector2(view.x,view.z).normalized()
	for z in range(-depth,depth+1):
		for x in range(-depth,depth+1):
			var key:=Terrain.tag(cell+Vector2i(x,z))
			for item in cells.get(key,[]):
				var j:=int(item[0])
				var k:=int(lines[j][0])
				if activity[k]>=cap[k]:continue
				if not traffic and k==CAR or not crowd and k!=CAR:continue
				var vec:=Vector2(item[3],item[4])-centre
				var r:=vec.length()
				if r>radius[k]+9.:continue
				var score:float=r*rng.randf_range(.46,1.32)
				if lines[j][5]>0.:score*=.52
				if vec.dot(face)>0.:score*=.67
				choices[k].append([score,item])
	for k in 3:
		if choices[k].is_empty():continue
		choices[k].sort_custom(func(a,b):return a[0]<b[0])
		var limit:int=mini(cap[k]-activity[k],int(LIMIT_AT_BOOT[k]) if warmup else 3)
		for v in choices[k]:
			if limit<=0:break
			var entry:Array=v[1]
			var strip:=_get_line(int(entry[0]))
			var s:float=entry[1]+rng.randf_range(-entry[2],entry[2])
			var end:float=strip.length-s
			if k==CAR and end<maxf(34.,strip.speed*3.63):continue
			if k==BIKE and end<13.:continue
			var q:=strip.point(s)
			var relative:=q-centre
			var dist:=relative.length()
			if dist>radius[k] or dist<2.05:continue
			var f:=1. if k!=FOOT or rng.randf()>.51 else -1.
			var d:=strip.tangent(s)*f
			if not warmup:
				var facing:bool=relative.dot(face)>-.19*dist
				var margin:float=[103.,39.,27.][k] if facing else [31.,15.,10.][k]
				if dist<margin:continue
				if k==CAR and d.dot(relative)>dist*.22 and s>37.:continue
			if not _free(q,k):continue
			var occupied:=false
			for p:Person in active:
				if p.line==strip and absf(p.s-s)<GAPS[k]*(1.85 if k==CAR else 1.08):
					occupied=true
					break
			if not occupied:
				_place(k,strip,s,f,q,d)
				limit-=1


func _react(a:Person):
	var aim:=a.top
	var desired_stop:=INF
	var hold:=false
	var k:=a.kind
	var lights:=a.line.lights
	a.sidestep=.0
	if game.title_shot and game.title_shot.active and k<=BIKE:
		var d:Vector2=game.title_shot.car.p-a.pos
		if d.dot(a.dir)>.0 and absf(d.cross(a.dir))<3.2:desired_stop=d.dot(a.dir)-a.length-3.85
	if k==CAR:
		for idx in lights.size():
			var entry:Array=lights[idx]
			var delta:float=entry[0]-a.s
			if delta<.0:continue
			if delta>79.:break
			var clock:float=fposmod(game.light.signal_time+entry[1]*13.,26.)
			if clock<10.7:
				if a.amber==idx:a.amber=-1
				continue
			if a.amber==idx:continue
			if clock<13. and delta<a.speed*a.speed/14.4+2.51 and a.speed>1.65:
				a.amber=idx
				continue
			desired_stop=delta-a.length-.68
			hold=true
			break
	if hold and not a.red:halt_events+=1
	a.red=hold
	if game.actor.visible:
		var to_player:Vector2=game.actor.p-a.pos
		var forward:=a.dir.dot(to_player)
		var side:=absf(a.dir.cross(to_player))
		if k==CAR or k==BIKE:
			var player_half:=.43
			var width:=.39
			var extra:=.0
			if game.actor.active>=0:
				var ride0=game.actor.rides[game.actor.active]
				var along:float=absf(a.dir.dot(ride0.forward()))
				var across:float=absf(a.dir.cross(ride0.forward()))
				var body0:float=ride0.half
				var radius:float=ride0.width
				player_half=body0*along+radius
				width=radius+body0*across
				extra=maxf(.0,game.actor.horizontal.dot(a.dir))
			if forward>.08 and forward<58. and side<width+(1.09 if k==CAR else .52):
				var room:=forward-player_half-a.length-(1.91 if k==CAR else .87)
				desired_stop=minf(desired_stop,room+extra*extra/10.15)
			if k==CAR:
				for r in game.actor.rides:
					if r.active:continue
					var gap:Vector2=r.p-a.pos
					var along:=a.dir.dot(gap)
					if along<.05 or along>47.:continue
					if absf(a.dir.cross(gap))>(2.02 if r.car else 1.455):continue
					desired_stop=minf(desired_stop,along-a.length-(3.26 if r.car else 2.23))
		elif k==FOOT and absf(side)<.72 and forward>-.13 and forward<1.83:
			aim=.0
			a.gaze=clampf(-a.dir.angle_to(to_player),-.7,.7)
	for b:Person in active:
		if a==b or b.out:continue
		if k<=BIKE and b.kind>=FOOT:
			# Anticipate a pedestrian crossing and decelerate in proportion to
			# the available stopping distance. Contacts themselves remain solid.
			var ahead:=b.pos-a.pos
			var gap0:=ahead.dot(a.dir)
			if gap0>.1 and gap0<32.:
				var future:=ahead+b.dir*b.speed*clampf((gap0-a.length)/maxf(a.speed,1.),0.,.98)
				var width0:float=float(Fleet.specs(a.mode)[0])+.39
				if absf(future.cross(a.dir))<width0 or absf(ahead.cross(a.dir))<width0:
					desired_stop=minf(desired_stop,gap0-a.length-.96)
			continue
		if k==FOOT and b.kind>=FOOT:
			var rel:=b.pos-a.pos
			if rel.length_squared()<7.84 and rel.dot(a.dir)>-.18 and absf(rel.cross(a.dir))<1.24 and b.dir.dot(a.dir)<.35:
				a.sidestep=.398
		if k==CAR:
			if b.kind==BIKE:
				var rel:=b.pos-a.pos
				var advance:=rel.dot(a.dir)
				if advance>.0 and advance<29. and absf(rel.cross(a.dir))<1.45:
					var ahead_speed:=maxf(0.,b.speed*b.dir.dot(a.dir))
					desired_stop=minf(desired_stop,advance-a.length-1.55+ahead_speed*ahead_speed/9.6)
			if b.kind!=CAR:continue
			var d:=b.pos-a.pos
			var gap:=b.s-a.s if a.line==b.line else d.dot(a.dir)
			if gap<=.04 or gap>79.:continue
			var other:=b.speed
			if a.line!=b.line:
				if absf(a.dir.cross(d))>2.01:continue
				var parallel:=b.dir.dot(a.dir)
				if parallel<.72:
					# At unmarked intersections, yield to cross traffic
					# already entering the junction.
					if parallel<-.5 or gap>10. or a.key<b.key or b.speed<.45:continue
					other=.0
				else:other*=parallel
			var free:=gap-a.length-b.length-a.spacing
			desired_stop=minf(desired_stop,free+other*other/10.15)
			aim=minf(aim,maxf(.0,other+(free-a.speed*.52)*.73))
		elif k==BIKE:
			if b.kind==CAR:
				var near:=b.pos-a.pos
				if near.dot(a.dir)>0. and absf(near.cross(a.dir))<1.57 and near.length_squared()<225.:
					desired_stop=minf(desired_stop,near.dot(a.dir)-b.length-1.591)
				continue
			var d:=b.pos-a.pos
			var gap:=d.dot(a.dir)
			if gap>.01 and gap<12. and absf(a.dir.cross(d))<.79:
				if b.kind==FOOT and b.dir.dot(a.dir)<.02:continue
				aim=minf(aim,maxf(.0,(gap-1.64)*.99))
		elif b.kind==FOOT and b.line==a.line and a.sign0==b.sign0:
			var gap:float=(b.s-a.s)*a.sign0
			if gap>.0 and gap<2.:aim=minf(aim,maxf(.0,b.speed+(gap-1.3)))
	if desired_stop<INF:
		aim=minf(aim,sqrt(maxf(.0,desired_stop*9.52)))
		if desired_stop<.18:aim=0.
	a.target_brake=aim<a.speed-.14 or aim<.64
	a.goal=aim

func _advance(dt:float):
	tick+=1
	age+=dt
	flow_sound=move_toward(flow_sound,.0,dt*1.73)
	for a:Person in active:
		if a.out:continue
		if game.state=="play" and game.street and game.street.advance_person(a,dt):continue
		if a.kind==MARKET or a.detached or a.stopped or a.unseated:continue
		a.time_react-=dt
		if a.time_react<=.0:
			_react(a)
			a.time_react+=.094+float(a.key%7)*.007
		var k:=a.kind
		if a.wait>.0:
			a.wait-=dt
			a.goal=.0
			if a.wait<=.0:
				a.sign0*=-1.
				a.dir*=-1.
		var acceleration:float=([3.61,2.16,2.04][k] if a.goal>a.speed else [7.7,4.25,3.15][k])
		a.speed=move_toward(a.speed,a.goal,dt*acceleration)
		a.idle=(a.idle+dt) if a.speed<.105 else .0
		if k==FOOT and a.wait<=.0 and a.idle>2.:
			a.sign0*=-1.
			a.dir*=-1.
			a.idle=.0
		if k==CAR:
			var loud:=minf(1.,a.speed/16.)*(1.-smoothstep(3.,36.,a.distance))
			if loud>flow_sound:
				flow_sound=loud
				tone=a.speed
		var m:=a.speed*dt
		a.s+=m*a.sign0
		metres+=m
		if a.s<.06 or a.s>a.line.length-.06:
			if k==FOOT:
				a.s=clampf(a.s,.066,a.line.length-.066)
				a.wait=rng.randf_range(.57,2.32)
				a.speed=.0
				a.goal=.0
			else:
				if a.distance<65. and game.state=="play":
					a.s=clampf(a.s,.066,a.line.length-.066)
					if not _continue_road(a):
						a.stopped=true
						a.speed=.0
						a.goal=.0
						a.target_brake=true
				else:a.out=true
				continue
		if m>.00001:
			var candidate:=a.line.point(a.s)
			var direction:=a.line.tangent(a.s,1.35 if k==CAR else .467)*a.sign0
			if k==CAR and not a.drift.is_zero_approx():
				var drift:Vector2=a.drift.move_toward(Vector2.ZERO,dt*minf(.942,.155+a.speed*.166))
				var spec:=Fleet.specs(a.mode)
				if not game.ground.vehicle_clear(candidate+drift,direction,true,spec[0],spec[1]):
					a.s-=m*a.sign0
					metres-=m
					a.speed=.0
					a.goal=.0
					a.target_brake=true
					continue
				candidate+=drift
			if k==FOOT:
				a.offset=move_toward(a.offset,a.sidestep,dt*.923)
				if a.offset>.0:
					var step_to:=candidate+Vector2(-direction.y,direction.x)*a.offset
					if game.ground.clear(step_to,.299):candidate=step_to
					else:a.offset=.0
			# On the visible part of a street a lane is an intended trajectory.
			# A vehicle, a rider or a person already occupying it has priority.
			if game.state=="play" and a.distance<68. and game.street.occupied(a,candidate,direction):
				a.s-=m*a.sign0
				metres-=m
				a.stalled+=dt
				a.goal=.0
				a.speed=.0
				a.target_brake=true
				if k==FOOT and a.stalled>.25:
					a.sign0*=-1.
					a.dir*=-1.
					a.stalled=.0
					a.offset=.0
				continue
			a.stalled=.0
			if k==CAR and not a.drift.is_zero_approx():a.drift=candidate-a.line.point(a.s)
			if k==BIKE:a.phase=wrapf(a.phase+m*1.186,.0,TAU)
			a.pos=candidate
			a.dir=direction

func physics(dt:float):
	if not initialized:return
	_advance(dt)

# Continue a visible car into a connected lane when a strip ends. If no
# lane exists the vehicle comes to a stop, remaining solid and available.
func _continue_road(a:Person)->bool:
	var cell:=Terrain.index(a.pos,128.)
	var best:=6.4
	var line2:Strip
	for x in range(-1,2):
		for z in range(-1,2):
			for row in cells.get(Terrain.tag(cell+Vector2i(x,z)),[]):
				if int(lines[row[0]][0])!=a.kind or int(row[0])==a.line.id:continue
				var alt:=_get_line(int(row[0]))
				var gap:=alt.points[0].distance_to(a.pos)
				if gap>2.3 or alt.length<4.:continue
				var alignment:=a.dir.dot(alt.tangent(0.))
				var score:=gap+(1.-alignment)*2.
				if alignment<-.16 or score>=best:continue
				best=score
				line2=alt
	if line2==null:return false
	if game.street.occupied(a,line2.point(.08),line2.tangent(.08)):return false
	a.line=line2
	a.s=.08
	a.drift=Vector2.ZERO
	a.amber=-1
	a.time_react=.0
	return true

func nearest_vehicle(q:Vector2,maximum:=3.4)->Dictionary:
	var item:={}
	for a:Person in active:
		if a.out or a.kind>BIKE or a.pos.distance_squared_to(q)>54.:continue
		var spec:=Fleet.specs(a.mode)
		var dist:=Fleet.capsule_distance(q,a.pos,a.dir,spec[1])-float(spec[0])
		if dist>=maximum:continue
		maximum=dist
		item={"kind":a.mode,"p":a.pos,"d":a.dir,"dist":dist,"paint":a.paint,"vehicle":a,"speed":a.speed,"spin":a.spin,"phase":a.phase}
	return item

func vacate(a:Person,leave_body:=false):
	if a.out:return
	if not a.unseated and crowd:
		var side:=Vector2(-a.dir.y,a.dir.x)
		var width:=float(Fleet.specs(a.mode)[0])+.61
		if side.dot(game.actor.previous_pos-a.pos)<0.:side=-side
		for offset in [side*width,-side*width,-a.dir*(a.length+1.)]:
			var dest:Vector2=a.pos+offset
			if not game.ground.clear(dest,.335):continue
			_place(FOOT,null,0.,1.,dest,-side)
			var walker:Person=active.back()
			walker.flee=3.5
			walker.freeze=.34
			if a.kind==BIKE:
				# The dismounted rider keeps their outfit and proportions.
				var old=walker.driver
				var bike=a.driver
				old.reparent(a.root,false)
				bike.reparent(walker.root,false)
				walker.driver=bike
				a.driver=old
				walker.meshes=walker.root.find_children("*","MeshInstance3D",true,false)
				a.meshes=a.root.find_children("*","MeshInstance3D",true,false)
				walker.driver.visible=true
				walker.alpha(1.)
			if leave_body:
				walker.knock=2.37
				walker.hurt=.51
			break
	a.unseated=true
	if a.driver:a.driver.visible=false
	a.speed=0.
	a.goal=0.
	a.stopped=true
	if not leave_body:
		a.out=true
		a.root.visible=false

func _pose(a:Person,dt:float):
	a.local_age+=dt
	var distance:=centre.distance_to(a.pos)
	a.distance=distance
	var k:=a.kind
	if distance>RADIUS[level][k]+24.:a.out=true
	var alpha:=1.-smoothstep(RADIUS[level][k]-9.,RADIUS[level][k]+23.,distance)
	if distance>56. and not warmup:alpha*=smoothstep(.0,.429,a.local_age)
	if a.out:alpha=0.
	a.alpha(alpha)
	if not a.root.visible:return
	var heading:=atan2(a.dir.x,a.dir.y)
	var curr:=a.root.rotation.y
	if k!=MARKET or a.pos.distance_squared_to(a.home)>.0001 or a.brawl>.0 or a.hurt>.0:
		var h:float=game.ground.height(a.pos)+.014
		a.y=lerpf(a.y,h,1.-exp(-dt*(31. if k<=BIKE else 18.)))
		a.root.position=Vector3(a.pos.x,a.y,a.pos.y)
		var pitch:=.0
		if k==CAR and absf(a.pos.x+355.6)<165.:
			var q:=a.dir*1.32
			pitch=atan2(Terrain.bridge(a.pos-q)-Terrain.bridge(a.pos+q),2.64)
		a.root.rotation=Vector3(pitch,lerp_angle(curr,heading,1.-exp(-dt*(21. if k==CAR else 7.1))),.0)
	if k==BIKE:
		a.spin=wrapf(a.spin+dt*a.speed/a.radius,-PI,PI)
		for j in a.wheels.size():a.wheels[j].rotation.x=a.phase if j==2 else a.spin
		if a.unseated:return
	if k==CAR:
		a.spin=wrapf(a.spin+dt*a.speed/a.radius,-PI,PI)
		for axle in a.wheels:
			axle.rotation.x=a.spin
		var brake:=move_toward(a.braking,1. if a.target_brake else .0,dt*9.)
		if a.braking!=brake:
			a.braking=brake
			a.body.set_instance_shader_parameter("brake",brake)
		return
	a.skip+=dt
	var step:=.0 if distance<22. else (.05 if distance<46. else .123)
	if a.skip<step and a.local_age>.05:return
	var delta:=minf(a.skip,.16)
	a.skip=0.
	if k==BIKE:
		a.driver.ride(delta,clampf(angle_difference(heading,curr),-.32,.32),a.speed,a.mode=="cycle",a.phase,a.mode=="moped")
	elif a.knock>.0 or a.hurt>.0 or a.strike>.0 or a.brawl>.0 or a.flee>.0 or a.driver.rotation.x!=.0:
		a.driver.stand(delta,0. if a.knock>.0 else a.speed,.0,false,.0,.0)
		var down:=smoothstep(.0,.35,a.knock)*smoothstep(.0,.28,3.6-a.knock)
		a.driver.rotation.x=-1.49*down
		a.driver.position.y=.23*down
		if a.hurt>.0:a.driver.stagger(a.hurt)
		elif a.strike>.0:a.driver.fight(a.strike,1. if a.key%2 else -1.)
	elif a.on_shift:
		var sep:float=game.actor.p.distance_to(a.pos)
		a.driver.greeting=move_toward(a.driver.greeting,1. if sep>4. and sep<32. else 0.,delta*3.08)
		a.driver.reaching=move_toward(a.driver.reaching,1. if sep<4. else 0.,delta*3.9)
		a.driver.stand(delta,a.speed,.0,false,.0,.0)
	elif k==MARKET and a.vendor:
		a.driver.tend(delta)
	else:
		a.gaze=move_toward(a.gaze,sin(a.local_age*.818+a.phase)*(.082 if a.speed>.1 else .419),delta*.68)
		a.driver.stand(delta,a.speed,a.gaze,false,.0,.0)

func render(dt:float):
	if not initialized:return
	var p:=Vector2(game.camera.position.x,game.camera.position.z)
	if centre.is_finite() and centre.distance_squared_to(p)>170.*170.:clear_area()
	centre=p
	if game.state=="photo" and steam_home.distance_squared_to(centre)>121.:_steam_around()
	if game.state=="title":_advance(dt)
	if game.state!="photo":
		refresh-=dt
		spawn_time+=dt
		if refresh<=.0:
			_populate()
			refresh=.055 if warmup else .354
		if spawn_time>.39 and game.state!="traveling":warmup=false
	for i in range(active.size()-1,-1,-1):
		var a:Person=active[i]
		_pose(a,dt if game.state!="photo" else .0)
		if a.out:
			_free_person(a)
			active.remove_at(i)
	steam_material.set_shader_parameter("dusk",game.light.dusk)
	var wet:float=game.actor.wet if game.actor.visible else .0
	var swim=game.light.materials[4]
	swim.set_shader_parameter("swimmer",Vector4(game.actor.p.x,game.actor.p.y,wet,game.actor.current_speed))
	swim.set_shader_parameter("stroke",Ride.bearing(game.actor.face))

# Same-direction, same-lane candidates only. A projected stopping distance
# accounts for the speed of the leading vehicle so the pilot can coast in.
func front_gap(ride)->float:
	var gap:=INF
	var d:Vector2=ride.forward()
	for a:Person in active:
		if a.kind!=CAR or a.out or a.opacity<.54:continue
		var dis:Vector2=a.pos-ride.p
		var s:=d.dot(dis)
		if s<.09 or s>86. or absf(d.cross(dis))>(1.97 if ride.car else 1.48):continue
		var along:=d.dot(a.dir)
		if along<.76:continue
		var other:=a.speed*along
		gap=minf(gap,s-a.length-(1.32 if ride.car else .26)+other*other/10.66)
	return gap

