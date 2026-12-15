extends SceneTree
const Terrain=preload("res://core/ground.gd")
const Vehicle=preload("res://core/ride.gd")
var env=Terrain.new()
var errors:=0

func initialize0():
	if not env.setup():
		quit(1)
		return
	print("checking ",env.guide.nodes.size())
	for k in env.guide.places:
		var p:=Vector2(k.spawn[0],k.spawn[1])
		print(k.id," @",p," elevation ",env.height(p)," type ",env.terrain_code(p)," clear ",env.clear(p,.34))
	for n in 2:
		var v=Vehicle.new()
		v.setup(env,n==1,env.guide.spawns[n])
		print("spawn ",n," ",v.p," free ",env.vehicle_clear(v.p,v.forward(),v.car)," exit ",v.exit_point())
		for k in ["east","west","loop","swim","sports","tower","home","waterfront","twinride","southride"]:
			test_drive(k,v)
	print("completed ",errors)
	quit(0 if errors==0 else 2)
func _initialize():
	call_deferred("initialize0")

func test_drive(key:String,v):
	var guide:Array=env.guide.trails[key]
	var last:=Vector2(guide[0][0],guide[0][1])
	var points:=PackedVector2Array()
	var bad:=0
	var total:=0.
	var severe:=0.
	var previous:=0.
	var last_bad:=Vector2.INF
	var samples:=[]
	for i in range(1,guide.size()):
		var point:=Vector2(guide[i][0],guide[i][1])
		var d:=last.direction_to(point)
		var n:=ceili(point.distance_to(last)/.245)
		total+=point.distance_to(last)
		for j in n:
			var q:=last.lerp(point,j/float(n))
			var y:float=env.height(q)
			severe=maxf(severe,absf(y-previous))
			previous=y
			if not env.vehicle_clear(q,d,v.car):
				bad+=1
				if last_bad.distance_to(q)>5.:
					samples.append([q,env.terrain_code(q),env.hit])
					last_bad=q
		last=point
	if bad>0:errors+=1
	print(key," ",snappedf(total,.01)," bad ",bad," height diff ",snappedf(severe,.001)," hit ",samples.slice(0,11))

