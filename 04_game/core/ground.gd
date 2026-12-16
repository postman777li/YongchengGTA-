class_name CityGround
extends RefCounted

# The collision index is independent of the render thread. Each requested 256 m
# page brings in 64 local lists. Entries overlap their lists by at least 2.12 m.
const Archive=preload("res://core/archive.gd")
const SURFACE := [-.071,.027,.155,-.728,-.06,.047,-.071,.15,.026,.175,-.021,.218]
const WATER := -.728
const BEACH := Vector2(3616.7033051,1585.9058377)
const TANGENT := Vector2(.9755788042,.2196497138)
const NORMAL := Vector2(-.2196497138,.9755788042)
var terrain=Archive.new()
var collision=Archive.new()
var masks:Dictionary={}
var obstacles:Dictionary={}
var street_edges:Dictionary={}
var visited:Dictionary={}
var empty:=PackedFloat32Array()
var steps:Dictionary={}
var last_point:=Vector2.INF
var stopped:=false
var boundary:=false
var hit:=Vector2.ZERO
var guide:Dictionary={}
var missing:=0
var taken:={}
var skip_parked:=false
var vaults:Array=[]

func setup()->bool:
	if not terrain.open("res://world/terrain.yc") or not collision.open("res://world/collisions.yc"):
		return false
	var parsed=JSON.parse_string(FileAccess.get_file_as_string("res://world/guide.yc"))
	if not parsed is Dictionary or not parsed.has("nodes"):
		return false
	guide=parsed
	var file:="res://world/promenade_index.yc"
	if FileAccess.file_exists(file):
		var extra:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(file))
		for lamp in extra.get("light",[]):
			var key:=tag(index(Vector2(lamp[0],lamp[1])))
			if not guide.lights.has(key):guide.lights[key]=[]
			guide.lights[key].append(lamp)
		guide.steps.append_array(extra.get("steps",[]))
		for row in extra.get("walls",[]):
			var a:=Vector2(row[0],row[1])
			var b:=Vector2(row[2],row[3])
			var d:=b-a
			var mi:=index(a.min(b)-Vector2.ONE*2.18,32.)
			var ma:=index(a.max(b)+Vector2.ONE*2.18,32.)
			var line:=PackedFloat32Array([a.x,a.y,d.x,d.y,1./maxf(.00001,d.length_squared()),row[4],.018,.0])
			for x in range(mi.x,ma.x+1):
				for z in range(mi.y,ma.y+1):
					var id:=Vector2i(x,z)
					if not street_edges.has(id):street_edges[id]=PackedFloat32Array()
					street_edges[id].append_array(line)
	for arch in guide.get("vaults",[]):
		var position:=Vector2(arch[0],arch[1])
		var forward:=Vector2(arch[2],arch[3])
		vaults.append([position,forward,arch[4],arch[5],arch[6]])
	for s in guide.steps:
		# x, z, normal x/z, half width, half depth, surface y
		var centre:=Vector2(s[0],s[1])
		var margin:float=s[4]+s[5]
		var mi:=index((centre-Vector2.ONE*margin),32.)
		var ma:=index((centre+Vector2.ONE*margin),32.)
		for x in range(mi.x,ma.x+1):
			for z in range(mi.y,ma.y+1):
				var k:=Vector2i(x,z)
				if not steps.has(k):steps[k]=[]
				steps[k].append([centre,Vector2(s[2],s[3]),s[4],s[5],s[6]])
	return true

static func index(p:Vector2,s:=256.0)->Vector2i:
	return Vector2i(floori(p.x/s),floori(p.y/s))

static func tag(k:Vector2i)->String:
	return str(k.x)+","+str(k.y)

func obstacles_at(p:Vector2)->PackedFloat32Array:
	var cell:=index(p,32.)
	var group:=Vector2i(cell.x>>3,cell.y>>3)
	if not visited.has(group):
		_load_page(group)
	return obstacles.get(cell,empty)

func _load_page(g:Vector2i):
	visited[g]=true
	var key:=tag(g)
	if collision.index.has(key):
		var data:PackedByteArray=collision.read(key)
		if data.size()>4:
			var n:=data.decode_u32(0)
			var off:=4
			for j in n:
				var id:=Vector2i(data.decode_s32(off),data.decode_s32(off+4))
				var group:PackedFloat32Array=data.decode_var(off+8,false)
				obstacles[id]=group
				off+=16+group.size()*4
	if not street_edges.is_empty():
		for x in range(g.x*8,g.x*8+8):
			for z in range(g.y*8,g.y*8+8):
				var id:=Vector2i(x,z)
				if street_edges.has(id):
					if not obstacles.has(id):obstacles[id]=PackedFloat32Array()
					obstacles[id].append_array(street_edges[id])

func terrain_code(p:Vector2)->int:
	var ix:=floori(p.x*2.)
	var iz:=floori(p.y*2.)
	var id:=Vector2i(ix>>9,iz>>9)
	if not masks.has(id):
		masks[id]=terrain.read(tag(id))
	var bytes:PackedByteArray=masks[id]
	if bytes.is_empty():
		return 0
	return bytes[(iz&511)*512+(ix&511)]

func prefetch(p:Vector2):
	if p.distance_squared_to(last_point)<14000.:return
	last_point=p
	var base:=index(p)
	for i in range(-1,2):
		for j in range(-1,2):
			var g:=base+Vector2i(i,j)
			if not visited.has(g):_load_page(g)
			if not masks.has(g):masks[g]=terrain.read(tag(g))
	if masks.size()>64:
		for g in masks.keys():
			if g.distance_squared_to(base)>32:masks.erase(g)
	if visited.size()>82:
		for g in visited.keys():
			if g.distance_squared_to(base)<36:continue
			for x in range(g.x*8,g.x*8+8):
				for z in range(g.y*8,g.y*8+8):
					obstacles.erase(Vector2i(x,z))
			visited.erase(g)

static func bridge(p:Vector2)->float:
	var dx:=p.x+355.6
	var dz:=p.y+1513.6
	if absf(dx)>170. or absf(dz)>181.:return 0.
	var t:=dx*.6703-dz*.7421
	var s:=dx*.7421+dz*.6703
	if absf(s)>31. or absf(t)>200.:return 0.
	var u:=clampf((183.-absf(t))/123.,0.,1.)
	var v:=clampf((31.-absf(s))/8.,0.,1.)
	return (3.1*u*u*(3.-2.*u)+.46*maxf(0.,1.-(t/172.)**2))*v

static func beach_uv(p:Vector2)->Vector2:
	return Vector2((p-BEACH).dot(TANGENT),(p-BEACH).dot(NORMAL))

static func shore(u:float,v:float)->Vector2:
	return BEACH+u*TANGENT+v*NORMAL

static func in_beach(p:Vector2)->bool:
	if absf(p.x-3690.)>86. or absf(p.y-1605.)>60.:return false
	var uv:=beach_uv(p)
	return uv.x>24.8 and uv.x<121.3 and uv.y>=-5.7 and uv.y<29.0

func height(p:Vector2,code:=-1)->float:
	if code<0:code=terrain_code(p)
	var y:float=SURFACE[code]+bridge(p)
	if in_beach(p):
		var v:=beach_uv(p).y
		y=-.065-.675*(v+5.7)/5.7 if v<0. else -.74-minf(1.95,v*.20625)
	var idx:=index(p,32.)
	if steps.has(idx):
		for slot in steps[idx]:
			var off:Vector2=p-slot[0]
			if absf(off.dot(slot[1]))<=slot[3] and absf(off.cross(slot[1]))<=slot[2]:
				y=maxf(y,slot[4])
	return y

func allowed(p:Vector2,vehicle:=false,margin:=.0)->bool:
	var t:=terrain_code(p)
	if t==6:
		boundary=true
		return false
	if vehicle:
		if t in [3,9,10] or in_beach(p) and beach_uv(p).y>-.25:return false
		# The paved street through the arch is reserved for walkers.
		if p.x>-3090. and p.x< -2920. and p.y< -506. and p.y> -949.:
			var offset:=p.x+3068.79+(p.y+499.32)*.2693
			if absf(offset)<6.+margin:return false
	elif t==3 and not in_beach(p) and height(p,t)<-.1:return false
	return true

func project_out(p:Vector2,r:float,car:=false,foot_y:=-1e4,cam:=false)->Vector2:
	var list:=obstacles_at(p)
	var q:=p
	var hh:=bridge(p) if foot_y> -9000. else 0.
	var i:=0
	while i<list.size():
		var kind:=int(list[i+7])
		if (kind==3 and not car) or (kind==5 and not cam) or (kind==6 and car) or foot_y>list[i+5]+hh+.035:
			i+=8
			continue
		if kind==7 and (skip_parked or not taken.is_empty()):
			var key:=Vector2i(roundi((list[i]+list[i+2]*.5)*100.),roundi((list[i+1]+list[i+3]*.5)*100.))
			if skip_parked or taken.has(key):
				i+=8
				continue
		var dif:=q-Vector2(list[i],list[i+1])
		var delta:=Vector2(list[i+2],list[i+3])
		var normal:=dif-delta*clampf(dif.dot(delta)*list[i+4],0.,1.)
		var norm2:=normal.length_squared()
		var total:=r+list[i+6]
		if norm2<total*total:
			if norm2<.0000001:normal=Vector2.RIGHT
			else:normal/=sqrt(norm2)
			q+=normal*(total-sqrt(norm2)+.0005)
			hit=normal
		i+=8
	return q

func clear(p:Vector2,r:float,car:=false)->bool:
	return allowed(p,car,r) and project_out(p,r,car).distance_squared_to(p)<.000004

func pedestrian(p:Vector2,disp:Vector2,bottom:float,r:=.321)->Vector2:
	stopped=false
	boundary=false
	var count:=maxi(1,ceili(disp.length()/.207))
	var step:=disp/float(count)
	for j in count:
		var dest:=p+step
		for i in 3:
			var next:=project_out(dest,r,false,bottom)
			if next==dest:break
			stopped=true
			dest=next
		if not allowed(dest) or height(dest)>bottom+.423:
			stopped=true
			var a:=Vector2(dest.x,p.y)
			var b:=Vector2(p.x,dest.y)
			if allowed(a) and clear(a,r) and height(a)<bottom+.423:p=a
			elif allowed(b) and clear(b,r) and height(b)<bottom+.423:p=b
		else:p=dest
	return p

# A chain of discs sweeps the vehicle's oriented rectangle. All movement is
# substepped, so a motorcycle cannot tunnel through a lamp at 100 km/h.
func vehicle_clear(p:Vector2,d:Vector2,car:bool,width:=.0,length0:=.0)->bool:
	var r:=width if width>0. else (.94 if car else .385)
	var axle:=length0 if length0>0. else (1.33 if car else .675)
	var N:=5 if car else 4
	for j in N:
		var x:=p+d*lerpf(-axle,axle,float(j)/float(N-1))
		if not clear(x,r,true):return false
		if terrain_code(x) in [7,8]:continue
		var side:=Vector2(-d.y,d.x)*r*.87
		if not allowed(x+side,true) or not allowed(x-side,true):return false
	return true

# A cylinder cut through a wall cannot be described by a flat collision
# height. Only test the short length of ray in the vicinity of the portals.
func vault_clear(a:Vector3,b:Vector3)->Vector3:
	if maxf(a.y,b.y)<2.53:return b
	var from:=Vector2(a.x,a.z)
	var to:=Vector2(b.x,b.z)
	for arch in vaults:
		var centre:Vector2=arch[0]
		if from.distance_squared_to(centre)>1089. or minf(a.y,b.y)>arch[3]+.215:continue
		var front:Vector2=arch[1]
		var len:=a.distance_to(b)
		var checks:=maxi(1,ceili(len/.087))
		for j in range(1,checks+1):
			var t:=float(j)/checks
			var r:=from.lerp(to,t)-centre
			if absf(r.dot(front))>arch[2]+.23:continue
			var u:=r.cross(front)
			if absf(u)>12.:continue
			var y0:=lerpf(a.y,b.y,t)+.213
			if y0<2.832:continue
			var inside:=false
			for cylinder in arch[4]:
				var x0:=absf(u-cylinder[0])+.18
				var rise:=maxf(0.,y0-cylinder[2])
				if x0*x0+rise*rise<cylinder[1]*cylinder[1]:
					inside=true
					break
			if not inside:return a.lerp(b,float(j-1)/checks)
	return b

func ray_camera(a:Vector3,b:Vector3)->Vector3:
	b=vault_clear(a,b)
	# Ray/capsule intersection against the actual wall segments. The expanded
	# radius protects the near clip plane even at an oblique angle.
	var start:=Vector2(a.x,a.z)
	var offset:=Vector2(b.x-a.x,b.z-a.z)
	var length:=offset.length()
	if length<.005:return b
	var dir:=offset/length
	var side:=Vector2(-dir.y,dir.x)
	var nearest:=length
	var past:=Vector2i(65535,65535)
	var checks:=ceili(length/1.62)
	for k in range(0,checks+1):
		var p:=start+offset*(float(k)/checks)
		var current:=index(p,32.)
		if current==past:continue
		past=current
		var list:=obstacles_at(p)
		for i in range(0,list.size(),8):
			if int(list[i+7])==3:continue
			var s:=Vector2(list[i],list[i+1])-start
			var v:=Vector2(list[i+2],list[i+3])
			var r:=list[i+6]+.186
			var near:=s.dot(dir)
			var far:=near+v.dot(dir)
			if minf(near,far)>nearest+r or maxf(near,far)<-r:continue
			var w0:=s.dot(side)
			var w1:=w0+v.dot(side)
			if maxf(w0,w1)<-r or minf(w0,w1)>r:continue
			var t:=nearest+2.
			if absf(w0)<r:t=near-sqrt(maxf(.0,r*r-w0*w0))
			if absf(w1)<r:t=minf(t,far-sqrt(maxf(.0,r*r-w1*w1)))
			if absf(w0-w1)>.0001:
				var u:float=clampf((w0-signf(w0)*r)/(w0-w1),0.,1.)
				var test:=lerpf(near,far,u)
				if test>0.:t=minf(t,test)
			if t<.0 or t>=nearest:continue
			var h:=lerpf(a.y,b.y,t/length)
			if h>list[i+5]+bridge(start+dir*t)+.12:continue
			nearest=maxf(.02,t-.025)
	var c:=a.lerp(b,nearest/length)
	var q:=Vector2(c.x,c.z)
	var floor_y:=maxf(WATER,height(q))
	c.y=maxf(c.y,floor_y+.23)
	return c

