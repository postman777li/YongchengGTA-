class_name CityGuide
extends RefCounted

const Terrain=preload("res://core/ground.gd")
const Ride=preload("res://core/ride.gd")
const Foot=preload("res://core/walk_route.gd")
const ENTRIES=["arch_s","tower","market","moat","ri_yue","span","arena","avenue","square","xing","shore","east_gate","cbd_column","river_fan"]
var walking=Foot.new()
var on_foot_path:=false
var path_vehicle:=false
var local_attempt:=false
const SCRIPTS={0:"arch",1:"tower",2:"market",3:"moat",4:"lake",5:"bridge",6:"arena",7:"avenue",8:"square",9:"loop",10:"river"}
signal arrived(i:int)
signal discovery(i:int)
signal zone_change(zone:String)
var env
var streets:=AStar2D.new()
var nodes:=PackedVector2Array()
var node_grid:Dictionary={}
var lane_width:Dictionary={}
var target:=-1
var chosen:=0
var pin:=Vector2.INF
var destination:=""
var point:=Vector2.ZERO
var path:=PackedVector2Array()
var distances:=PackedFloat32Array()
var progress:=.0
var total:=.0
var remain:=.0
var cross_track:=.0
var mark:=0
var instruction:=""
var next_m:=.0
var bearing:=.0
var show_way:=true
var last_update:=-1.
var last_replan:=-1.
var name_time:=-1.
var active_road:=""
var region:=""
var near:=-1
var visits:=[]
var arc_key:=""
var custom_range:=.0
var just_selected:=false
var max_node_gap:=0.
var ride_pin:=-1
var known_direction:=0.
var via_end:=-1
var points:=[]
var route_changed:=0
var reached:=false
var keep_driving:=false

static func loc(arr:Array)->Vector2:
	return Vector2(arr[0],arr[1])

static func meters(m:float)->String:
	return ("%.2f 公里"%(m*.001)) if m>=1000. else (str(ceili(maxf(.0,m)))+" 米")

static func where(p:Vector2)->String:
	if p.x< -1610. or (p.x< -760. and p.y< -1090.):return "老城"
	if p.x>1490. or (p.x>835. and p.y< -2010.):return "新城"
	return "联络路"

func build(g):
	env=g
	points=g.guide.places
	walking.build()
	streets.reserve_space(g.guide.nodes.size())
	for pt in g.guide.nodes:
		var v:=loc(pt)
		var id:=nodes.size()
		streets.add_point(id,v)
		nodes.append(v)
		var key:=Terrain.index(v)
		if not node_grid.has(key):node_grid[key]=[]
		node_grid[key].append(id)
	for edge in g.guide.edges:
		streets.connect_points(int(edge[0]),int(edge[1]),false)
		if edge.size()>=5 and float(edge[4])>0.:
			lane_width[Vector2i(int(edge[0]),int(edge[1]))]=float(edge[4])

func road(p:Vector2)->String:
	var key:=Terrain.tag(Terrain.index(p))
	var m:=70.*70.
	var best:=""
	for s in env.guide.segments.get(key,[]):
		var point0:=Geometry2D.get_closest_point_to_segment(p,Vector2(s[0],s[1]),Vector2(s[2],s[3]))
		var r:=point0.distance_squared_to(p)
		if r<m:
			m=r
			best=env.guide.names[int(s[4])]
	if p.distance_squared_to(Vector2(-353.,-1500.))<22500.:return "沱河桥"
	if p.distance_squared_to(Vector2(3705.,1606.))<2704.:return "沱滨水岸"
	if p.distance_squared_to(Vector2(4055.,108.))<7200.:return "人民广场"
	if p.distance_squared_to(Vector2(5077.,-3204.))<18769.:return "商务中心区"
	if p.distance_squared_to(Vector2(5259.,-2910.))<9801.:return "城市之星"
	if p.distance_squared_to(Vector2(4245.,2512.))<12100.:return "沱滨南路 · 临水广场"
	if p.distance_squared_to(Vector2(-2992.,-1140.))<4489.:return "崇法寺公园"
	return best

func closest_node(p:Vector2,heading:Vector2=Vector2.ZERO)->int:
	var best:=-1
	var min_dist:=INF
	var k:=Terrain.index(p)
	for j in range(-1,2):
		for l in range(-1,2):
			var key:=k+Vector2i(j,l)
			for id in node_grid.get(key,[]):
				var d:=p.distance_squared_to(nodes[id])
				if d>min_dist:continue
				if heading!=Vector2.ZERO and d<784.:
					var match_dir:=-1.
					for target0 in streets.get_point_connections(id):
						match_dir=maxf(match_dir,heading.dot(nodes[id].direction_to(nodes[target0])))
					d+=clampf(.4-match_dir,.0,1.4)*65.
				if d<min_dist:
					min_dist=d
					best=id
	if best==-1:best=streets.get_closest_point(p)
	return best

func cancel():
	target=-1
	on_foot_path=false
	local_attempt=false
	path_vehicle=false
	pin=Vector2.INF
	destination=""
	arc_key=""
	ride_pin=-1
	path.clear()
	distances.clear()
	progress=0.
	total=0.
	remain=0.
	mark=0
	via_end=-1
	route_changed+=1

func place_target(i:int,from:Vector2,for_vehicle:=true):
	cancel()
	chosen=clampi(i,0,points.size()-1)
	target=chosen
	point=loc(points[chosen].p)
	destination=points[chosen].name
	reached=false
	var key:=""
	if point.distance_to(from)>350.:
		if from.distance_to(loc(points[0].p))<106.:
			if i==7:key="east"
			if i==1:key="tower"
		if from.distance_to(loc(points[6].p))<255. and i==7:key="sports"
		if from.distance_to(loc(points[7].p))<101.:
			if i==0:key="home" if from.x>4265. else "west"
			elif i==10:key="waterfront" if from.x>4265. else "swim"
			elif i==12 and from.x>4265.:key="twinride"
			elif i==13 and from.x>4265.:key="southride"
	if key!="":trail(key)
	else:plan(from,for_vehicle)
	just_selected=true

func attach_pin(q:Vector2,from:Vector2,title:="自选位置",vehicle:=-1,driving:=false):
	cancel()
	pin=q
	point=q
	target=-2
	ride_pin=vehicle
	destination=title
	reached=false
	plan(from,driving)
	just_selected=true

func trail(key:String):
	arc_key=key
	on_foot_path=false
	path_vehicle=true
	local_attempt=false
	var pts:=PackedVector2Array()
	for item in env.guide.trails[key]:pts.append(loc(item))
	set_polyline(pts)

func block_loop(from:Vector2):
	place_target(7,from)
	destination="东方大道环线"
	trail("loop")
	via_end=1

# Wayfinding lines are shifted away from physical centre fences. Ramp
# curvature over a few metres rather than a lateral jump at a junction.
func lane_path(start:int,finish:int)->PackedVector2Array:
	var ids:=streets.get_id_path(start,finish)
	var line:=PackedVector2Array()
	if ids.size()<2:return streets.get_point_path(start,finish)
	var previous:=Vector2.ZERO
	var approach:=Vector2.ZERO
	for i in range(1,ids.size()):
		var a:=nodes[ids[i-1]]
		var b:=nodes[ids[i]]
		var d:=a.direction_to(b)
		var off:float=lane_width.get(Vector2i(ids[i-1],ids[i]),0.)
		var side:=Vector2(-d.y,d.x)*off
		var reach:=minf(5.18,a.distance_to(b)*.317)
		if i==1:line.append(a+side)
		else:
			var turn:=absf(approach.angle_to(d))
			if turn>.26 or previous.distance_to(side)>.35:
				var p:=line[line.size()-1]
				var q:=a+(previous+side)*.49
				var r:=a+side+d*reach
				for k in range(1,6):
					var t:=float(k)*.2
					line.append(p.lerp(q,t).lerp(q.lerp(r,t),t))
			else:line.append(a+side)
		if i==ids.size()-1:line.append(b+side)
		else:line.append(b+side-d*reach)
		previous=side
		approach=d
	return line

func plan(from:Vector2,for_vehicle:bool):
	on_foot_path=false
	local_attempt=false
	path_vehicle=for_vehicle
	if target>=0:point=loc(points[target].p)
	var dest:=point
	if target>=0:dest=loc(points[target].drive)
	if not for_vehicle and point.distance_to(from)<=Foot.WALK_RANGE:
		local_attempt=true
		var entry:=point
		if target>=0 and target<ENTRIES.size():
			for it in env.guide.event:
				if it[0]==ENTRIES[target]:
					entry=Vector2(it[1],it[2])
					break
		var local:PackedVector2Array=walking.route(from,entry)
		if local.size()>=2 or entry.distance_to(from)<1.84:
			on_foot_path=true
			point=entry
			if local.size()<2:local=PackedVector2Array([from,point])
			set_polyline(local)
			return
	var start:=closest_node(from,Ride.bearing(known_direction) if for_vehicle else Vector2.ZERO)
	var end:=closest_node(dest)
	var pts:=lane_path(start,end) if for_vehicle else streets.get_point_path(start,end)
	var final_distance:=point.distance_to(from)
	if not for_vehicle and final_distance<290.:
		if minf(from.x,point.x)< -2890. and maxf(from.x,point.x)< -2840. and maxf(from.y,point.y)< -485.:
			pts=PackedVector2Array([from,point])
		elif final_distance<92.:pts=PackedVector2Array([from,point])
	if pts.size()<2:pts=PackedVector2Array([from,point])
	set_polyline(pts)

func set_polyline(pts:PackedVector2Array):
	path=pts
	distances.resize(pts.size())
	var m:=.0
	for i in pts.size():
		if i:m+=pts[i-1].distance_to(pts[i])
		distances[i]=m
	total=m
	remain=m
	progress=.0
	mark=0
	last_update=-1.
	last_replan=1.5
	route_changed+=1

func fetch(s:float)->Vector2:
	if path.size()<=1:return point
	var k:=clampi(distances.bsearch(s),1,path.size()-1)
	var width:=maxf(.001,distances[k]-distances[k-1])
	return path[k-1].lerp(path[k],clampf((s-distances[k-1])/width,.0,1.))

func snap(p:Vector2,anywhere:=false)->float:
	if path.size()<2:return 0.
	var low:=0 if anywhere else maxi(0,mark-13)
	var high:=path.size()-1 if anywhere else mini(path.size()-1,mark+28)
	var best_m:=INF
	var dist:=.0
	var selected:=0
	for i in range(low,high):
		if not anywhere and absf(distances[i]-progress)>260. and abs(i-mark)>2:continue
		var q:=Geometry2D.get_closest_point_to_segment(p,path[i],path[i+1])
		var gap:=q.distance_squared_to(p)
		if gap<best_m:
			selected=i
			best_m=gap
			dist=distances[i]+q.distance_to(path[i])
	cross_track=sqrt(best_m)
	if not anywhere and cross_track>70. and arc_key!="loop":return snap(p,true)
	mark=selected
	return dist

func update(t:float,p:Vector2,dir:float,vehicle:bool):
	last_update-=t
	name_time-=t
	last_replan-=t
	known_direction=dir
	if name_time<=0.:
		name_time=.38
		active_road=road(p)
		var area:=where(p)
		if area!=region:
			region=area
			zone_change.emit(area)
		var low:=INF
		near=-1
		for i in points.size():
			var dist:=p.distance_to(loc(points[i].p))
			if dist<maxf(11.,points[i].rad) and dist<low:
				near=i
				low=dist
				if not visits.has(i):
					visits.append(i)
					discovery.emit(i)
	if target==-1 or last_update>0.:return
	last_update=.105
	var straight:=p.distance_to(point)
	if arc_key=="" and not keep_driving and ((vehicle!=path_vehicle and target!=-1) or (not vehicle and not local_attempt and straight<236. and straight>12.)):
		plan(p,vehicle)
		straight=p.distance_to(point)
	var radius:float=12. if target>=0 else (3.8 if ride_pin>=0 else 4.94)
	if target>=0:radius=6.45 if on_foot_path else maxf(radius,points[target].rad*.65)
	if not keep_driving and straight<radius and (arc_key!="loop" or progress>total*.9):
		var id:=target
		if not just_selected:
			reached=true
			arrived.emit(id)
			cancel()
			return
	just_selected=false
	progress=snap(p)
	if on_foot_path and not keep_driving and not vehicle and cross_track>10. and last_replan<=.0 and straight>13.:
		plan(p,false)
		progress=snap(p,true)
		last_replan=2.32
	if cross_track>68. and last_replan<=0. and path.size()>2 and arc_key!="loop" and straight>185.:
		arc_key=""
		plan(p,vehicle)
		progress=snap(p,true)
		last_replan=3.
	var off_road:=path.size()<=2 or cross_track>58.
	var left:=maxf(.0,total-progress)
	var gap:=point.distance_to(path[path.size()-1]) if path.size()>1 else 0.
	remain=left+gap+cross_track
	instruction="直行"
	next_m=left
	var walk:bool=not vehicle and (on_foot_path or (keep_driving and arc_key==""))
	var focus:=fetch(progress+(5.6 if walk else 33.))
	if cross_track>46.:focus=fetch(progress+9.)
	if off_road and straight<175. or left<(7.8 if walk else 23.) and arc_key!="loop":
		instruction="靠近目的地" if straight<40. else ("下车步行" if vehicle and gap>31. else "前往目的地")
		focus=point
		remain=straight
		next_m=straight
	elif cross_track>39.:
		instruction="回到路线"
		next_m=cross_track
	elif path.size()>2:
		# Inspect the accumulated heading on both sides of each junction.
		for i in range(mark+1,path.size()-1):
			var delta:=distances[i]-progress
			if delta< -1.:continue
			if delta>800.:break
			var reach:=5.61 if walk else 14.
			var d0:=fetch(distances[i]-reach).direction_to(path[i])
			var d1:=path[i].direction_to(fetch(distances[i]+reach))
			var turn:=d0.angle_to(d1)
			if absf(turn)<.405:continue
			if absf(turn)>2.47:instruction="掉头"
			else:instruction="右转" if turn>.0 else "左转"
			next_m=maxf(.0,delta)
			break
	else:instruction="朝标记前进"
	bearing=Ride.heading(focus-p)

func save_data()->Dictionary:
	return {"seen":visits.duplicate(),"target":target,"pin":[pin.x,pin.y] if pin.is_finite() else [],"ride":ride_pin,"name":destination,"selected":chosen,"show":show_way,"arc":arc_key,"progress":progress}

func restore(data:Dictionary,actor):
	visits=[]
	for i in data.get("seen",[]):
		if int(i)>=0 and int(i)<points.size() and not int(i) in visits:visits.append(int(i))
	show_way=bool(data.get("show",true))
	chosen=clampi(int(data.get("selected",0)),0,points.size()-1)
	var k:=int(data.get("target",-1))
	if k>=0 and k<points.size():
		place_target(k,actor.p,actor.active>=0)
		var arc:=str(data.get("arc",""))
		if arc!="" and env.guide.trails.has(arc):
			if arc=="loop":block_loop(actor.p)
			else:trail(arc)
			progress=clampf(float(data.get("progress",.0)),.0,total)
			mark=clampi(distances.bsearch(progress)-1,0,path.size()-2)
	elif k==-2 and data.get("pin",[]).size()>=2:
		attach_pin(loc(data.pin),actor.p,str(data.get("name","标记")),int(data.get("ride",-1)),actor.active>=0)

