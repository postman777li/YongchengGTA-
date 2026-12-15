extends RefCounted

# Clipped half-metre collision tiles. Only the rectangle surrounding the local
# trip is expanded into a native AStarGrid2D. It is released after the search.
const Arc=preload("res://core/archive.gd")
const INVALID:=Vector2i(999999,999999)
const WIDTH:=512
const WALK_RANGE:=594.
var atlas=Arc.new()
var prepared:=false
var rides:=[]
var areas:Dictionary={}
var recent_grid:=Vector2i.ZERO
var last_msecs:=.0
var queries:=0
var used_tiles:=0

func build():
	if not FileAccess.file_exists("res://world/footways.yc"):return
	prepared=atlas.open("res://world/footways.yc")

func _spans(key:String)->PackedInt32Array:
	if areas.has(key):return areas[key]
	if areas.size()>36:areas.clear()
	var spans:=PackedInt32Array()
	if atlas.index.has(key):spans=atlas.read(key).to_int32_array()
	areas[key]=spans
	return spans

func _fill(grid:AStarGrid2D,rect:Rect2i):
	used_tiles=0
	for j in range(rect.position.y>>9,((rect.end.y-1)>>9)+1):
		for i in range(rect.position.x>>9,((rect.end.x-1)>>9)+1):
			var key:=str(i)+","+str(j)
			var base:=Vector2i(i*WIDTH,j*WIDTH)
			var spans:=_spans(key)
			used_tiles+=1
			if spans.size()<3:
				grid.fill_solid_region(Rect2i(base,Vector2i(WIDTH,WIDTH)).intersection(rect),true)
				continue
			var z0:=rect.position.y-base.y
			var z1:=rect.end.y-base.y
			var x0:=maxi(0,rect.position.x-base.x)
			var x1:=mini(WIDTH,rect.end.x-base.x)
			var start:=3
			for k in range(start,spans.size()):
				var code:int=spans[k]
				var row:=code>>18
				if row>=z1:break
				if row<z0:continue
				var leftedge:=(code>>9)&511
				var rightedge:=mini(x1,leftedge+(code&511)+1)
				leftedge=maxi(leftedge,x0)
				if leftedge<rightedge:grid.fill_solid_region(Rect2i(base.x+leftedge,base.y+row,rightedge-leftedge,1),true)

static func centre(p:Vector2i)->Vector2:
	return Vector2(p)*.5+Vector2(.25,.25)

static func cell(p:Vector2)->Vector2i:
	return Vector2i((p*2.).floor())

static func closest_free(grid:AStarGrid2D,p:Vector2i,towards:Vector2i,steps:int)->Vector2i:
	if grid.is_in_boundsv(p) and not grid.is_point_solid(p):return p
	var bestvec:=INVALID
	var best:=INF
	for ring in range(1,steps+1):
		for k in range(-ring,ring+1):
			for off in [Vector2i(k,-ring),Vector2i(k,ring),Vector2i(-ring,k),Vector2i(ring,k)]:
				var q:Vector2i=p+off
				if not grid.is_in_boundsv(q) or grid.is_point_solid(q):continue
				var gap:float=Vector2(off).length()+.15*Vector2(q-towards).length()
				if gap<best:
					best=gap
					bestvec=q
		if bestvec!=INVALID:break
	return bestvec

static func clear_segment(grid:AStarGrid2D,a:Vector2i,b:Vector2i)->bool:
	# Visit all cells crossed by this line, including the pair at shared corners.
	var delta:=b-a
	var counts:=delta.abs()
	var dir:=delta.sign()
	var k:=Vector2i.ZERO
	var q:=a
	while q!=b:
		var dx:=(k.x*2+1)*counts.y
		var dy:=(k.y*2+1)*counts.x
		if dx==dy:
			if grid.is_point_solid(q+Vector2i(dir.x,0)) or grid.is_point_solid(q+Vector2i(0,dir.y)):return false
			q+=dir
			k+=Vector2i.ONE
		elif dx<dy:
			k.x+=1
			q.x+=dir.x
		else:
			k.y+=1
			q.y+=dir.y
		if grid.is_point_solid(q):return false
	return true

static func simplify(grid:AStarGrid2D,ids:Array[Vector2i])->PackedVector2Array:
	var out:=PackedVector2Array()
	if ids.is_empty():return out
	var start:=0
	out.append(centre(ids[0]))
	while start<ids.size()-1:
		var far:=start+1
		var leap:=4
		while far<ids.size()-1:
			var end:=mini(start+leap,ids.size()-1)
			if clear_segment(grid,ids[start],ids[end]):
				far=end
				leap*=2
			else:
				while end>far+1:
					var mid:=(far+end)>>1
					if clear_segment(grid,ids[start],ids[mid]):far=mid
					else:end=mid
				break
		start=far
		out.append(centre(ids[start]))
	return out

func _solve(a:Vector2,b:Vector2,margin:int)->PackedVector2Array:
	var one:=cell(a)
	var two:=cell(b)
	var rect:=Rect2i(one.min(two),(two-one).abs()+Vector2i.ONE).grow(margin)
	recent_grid=rect.size
	if rect.get_area()>1410000:return PackedVector2Array()
	var grid:=AStarGrid2D.new()
	grid.region=rect
	grid.default_compute_heuristic=AStarGrid2D.HEURISTIC_OCTILE
	grid.default_estimate_heuristic=AStarGrid2D.HEURISTIC_OCTILE
	grid.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.jumping_enabled=false
	grid.update()
	_fill(grid,rect)
	# A summoned bike or parked car occupies space even after reloading.
	for ride in rides:
		if not rect.has_point(cell(ride.p)):continue
		var rad:float=1.485 if ride.car else .972
		var extent:float=1.326 if ride.car else .674
		for j in 5:
			var pos:Vector2=ride.p+ride.forward()*((j-2)*.5*extent)
			var v:=cell(pos)
			for dx in range(-4,5):
				for dy in range(-4,5):
					var u:=v+Vector2i(dx,dy)
					if not rect.has_point(u):continue
					if centre(u).distance_to(pos)<rad:grid.set_point_solid(u)
	var start:=closest_free(grid,one,two,7)
	var end:=closest_free(grid,two,one,17)
	if start==INVALID or end==INVALID:return PackedVector2Array()
	var out:=PackedVector2Array([a])
	if clear_segment(grid,start,end):
		out.append(centre(end))
	else:
		var ids:=grid.get_id_path(start,end)
		if ids.size()<2:return PackedVector2Array()
		var refined:=simplify(grid,ids)
		for item in refined:
			if item.distance_squared_to(out[-1])>.17:out.append(item)
	if out.size()<2:out.append(centre(end))
	if two==end:out[-1]=b
	return out

func route(a:Vector2,b:Vector2)->PackedVector2Array:
	var d:=a.distance_to(b)
	if not prepared or d>WALK_RANGE or d<1.84:return PackedVector2Array()
	var t:=Time.get_ticks_usec()
	queries+=1
	var span:=clampi(ceili(d*.238),22,146)
	var result:=_solve(a,b,span)
	if result.is_empty():result=_solve(a,b,span+133)
	last_msecs=snappedf((Time.get_ticks_usec()-t)*.001,.01)
	return result

# Keep the exact clicked position whenever it is walkable. A blocked pin
# searches outward on the same collision mask used for pedestrian routes.
func _arrival_ok(q:Vector2,actor)->bool:
	if not actor.valid_position(q) or actor.env.terrain_code(q) in [3,6]:return false
	if not actor.env.clear(q,.435):return false
	for r in rides:
		if r.near_dist(q)<(1.47 if r.car else .88):return false
	return true

func _arrival_in(q:Vector2,radius:int,actor)->Vector2:
	var base:=cell(q)
	var clip:=Rect2i(base,Vector2i.ONE).grow(radius+9)
	var grid:=AStarGrid2D.new()
	grid.region=clip
	grid.update()
	_fill(grid,clip)
	var best:=Vector2.INF
	var gap:=INF
	for n in range(0,radius+1):
		if (float(n)*.5-.48)>gap and n>1:break
		for j in range(-n,n+1):
			for side in (1 if n==0 else 4):
				var x:=j if side<2 else (n if side==2 else -n)
				var y:=(n if side==0 else -n) if side<2 else j
				var b:=base+Vector2i(x,y)
				if grid.is_point_solid(b):continue
				var pos:=q if n==0 else centre(b)
				var d:=pos.distance_to(q)
				if d>=gap:continue
				var paths:=0
				for v in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.UP]:
					if clear_segment(grid,b,b+v*6):paths+=1
				if paths==0 or (paths<2 and n>0):continue
				if _arrival_ok(pos,actor):
					best=pos
					gap=d
	return best

func landing(q:Vector2,actor,nav)->Vector2:
	if not q.is_finite() or absf(q.x)>7600. or absf(q.y)>5550.:return Vector2.INF
	if prepared:
		for r in [10,68,178]:
			var candidate:=_arrival_in(q,r,actor)
			if candidate.is_finite():return candidate
	elif _arrival_ok(q,actor):return q
	# Water, large roofs and reserve land can span several terrain pages.
	var k:int=nav.closest_node(q)
	if k<0 or q.distance_to(nav.nodes[k])>1100.:return Vector2.INF
	var near:Vector2=nav.nodes[k]
	if prepared:return _arrival_in(near,52,actor)
	return near if _arrival_ok(near,actor) else Vector2.INF
