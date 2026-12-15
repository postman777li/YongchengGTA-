extends SceneTree
const Ground=preload("res://core/ground.gd")
const Walk=preload("res://core/walk_route.gd")
var g=Ground.new()
var walk=Walk.new()
var failed:=0
var records:=[]
func _initialize():
	validate.call_deferred()
static func v(r:Array)->Vector2:
	return Vector2(r[0],r[1])
func ray(a:Vector2,b:Vector2)->Vector2:
	var n:=ceili(a.distance_to(b)*5.01)
	for j in range(n+1):
		var place:=a.lerp(b,float(j)/maxi(1,n))
		if not g.clear(place,.327) or absf(g.height(place)-g.height(a.lerp(b,maxf(.0,float(j-1)/maxi(1,n)))))>.381:return place
	return Vector2.INF

func one(a:Vector2,b:Vector2,id:String):
	var pts:PackedVector2Array=walk.route(a,b)
	var alt:=false
	if pts.size()<2 and a.distance_to(b)<1.84:
		pts=PackedVector2Array([a,b])
		alt=true
	var dist:=.0
	var hit:=Vector2.INF
	var maxgap:=.0
	for j in range(1,pts.size()):
		dist+=pts[j-1].distance_to(pts[j])
		var q:=ray(pts[j-1],pts[j])
		if q.is_finite() and not hit.is_finite():hit=q
	var gap:=b.distance_to(pts[-1]) if pts.size()>1 else 1000.
	var ok:=gap<6.22 and not hit.is_finite() and pts.size()>=2
	if not ok:failed+=1
	var rec:={"event":id,"valid":ok,"cost":walk.last_msecs if not alt else .0,"metres":snappedf(dist,.01),"clearance":gap,"legs":pts.size()-1,"collision":str(hit),"from":str(a),"to":str(b)}
	records.append(rec)
	print(id," ", "ok " if ok else "ERROR ",pts.size()," points ",rec.metres," m, ",rec.cost," ms, ",walk.recent_grid, " gap ",snappedf(gap,.01), " hit ",hit if not ok else "")
	if not ok:print("trace ",str(pts).substr(0,599))
func validate():
	g.setup()
	walk.build()
	for e in g.guide.event:
		var b:=Vector2(e[1],e[2])
		var a:=Vector2.INF
		for place in g.guide.places:
			var x:=v(place.spawn)
			if b.distance_squared_to(x)<b.distance_squared_to(a):a=x
		one(a,b,e[0])
	var origin:=v(g.guide.places[0].spawn)
	for e in g.guide.event:
		var b:=Vector2(e[1],e[2])
		if b.distance_to(origin)>130. and b.distance_to(origin)<=Walk.WALK_RANGE:one(origin,b,"arch-"+str(e[0]))
	one(Vector2(-2948.,-959.),Vector2(-2990.35,-1127.7),"to-park")
	for src in [Vector2(-2948.,-959.),Vector2(-2949.18,-943.03),Vector2(-3000.,-979.),Vector2(-2992.,-1100.)]:
		for dst in [Vector2(-2992.62,-1100.),Vector2(-2990.35,-1127.7)]:
			if src.distance_to(dst)>7.:one(src,dst,"check"+str(src)+" > "+str(dst))
	one(v(g.guide.places[7].spawn),Vector2(4054.5,113.3),"to-plaza")
	var body=FileAccess.open("res://../work/logs/walk_field.json",FileAccess.WRITE)
	body.store_string(JSON.stringify(records,"\t"))
	body.close()
	print("WALK ",records.size()," FAILED ",failed)
	quit(0 if failed==0 else 1)

