extends SceneTree
const Terrain=preload("res://core/ground.gd")
const Guide=preload("res://core/guide.gd")
var env=Terrain.new()
var errors:=0
func _initialize():
	run.call_deferred()
func run():
	env.setup()
	for s in env.guide.actors:
		var p:=Vector2(s[0],s[1])
		if not env.clear(p,.296):
			var x=env.project_out(p,.296)-p
			print("actor @",p," -> ",x," ",s[-2])
			errors+=1
	for r in env.guide.lanes:
		var g:=PackedVector2Array()
		for v in r:g.append(Guide.loc(v))
		walk("青石巷至夜市",g)
		g.reverse()
		walk("夜市至牌坊街",g)
	var main:=PackedVector2Array([Vector2(-3067.47,-503.68),Vector2(-3064.56,-515.55),Vector2(-3039.88,-610.07),Vector2(-3015.99,-700.17),Vector2(-2974.57,-852.41),Vector2(-2949.64,-941.4),Vector2(-2946.7,-952.8)])
	walk("主街",main)
	main.reverse()
	walk("南归",main)
	north_checks()
	arch_checks()
	plaza_checks()
	print("errors ",errors)
	quit(0 if errors==0 else 1)
func walk(title:String,points:PackedVector2Array):
	var p:Vector2=points[0]
	var length:=.0
	var highest_step:=.0
	var timer:=0.
	for i in range(1,points.size()):
		var goal:Vector2=points[i]
		var n=ceili(p.distance_to(goal)/.056)+3
		for j in n:
			if p.distance_squared_to(goal)<.003:break
			var y:float=env.height(p)
			var dest:Vector2=env.pedestrian(p,p.direction_to(goal)*.056,y)
			highest_step=maxf(highest_step,absf(env.height(dest)-y))
			length+=p.distance_to(dest)
			timer+=1./60.
			p=dest
		if goal.distance_to(p)>.127:
			errors+=1
			print("fail ",title," near ",p," target ",goal," gap ",p.distance_to(goal))
			return
	print("pass ",title," m=",snappedf(length,.01)," sec=",snappedf(timer,.01)," dh=",snappedf(highest_step,.002))


func north_checks():
	var points:=PackedVector2Array([Vector2(-2945.828,-955.142),Vector2(-2938.55,-975.24),Vector2(-2924.81,-1016.09),Vector2(-2866.28,-1215.84),Vector2(-2851.55,-1277.83)])
	for repeat in 2:
		walk("北口新街 "+str(repeat),points)
		for sedan in [true,false]:
			var gap:=false
			for i in range(1,points.size()):
				var start:=points[i-1]
				var d:=start.direction_to(points[i])
				var n:=Vector2(-d.y,d.x)
				var steps:=ceili(start.distance_to(points[i])/.245)
				for j in steps:
					var pos:=start.lerp(points[i],float(j)/steps)+n*1.72
					if not env.vehicle_clear(pos,d,sedan):
						print("fail 北口通行 ",pos,sedan)
						gap=true
						break
			if gap:errors+=1
			else:print("pass 北口新街 ",("car" if sedan else "bike")," dir ",repeat)
		points.reverse()
	var alley:=PackedVector2Array([Vector2(-2851.55,-1277.83),Vector2(-2850.08,-1296),Vector2(-2850.12,-1337),Vector2(-2849.74,-1366)])
	walk("北巷",alley)
	alley.reverse()
	walk("北巷返回",alley)

func arch_checks():
	if not env.guide.has("vaults") or env.guide.vaults.is_empty():
		errors+=1
		print("fail 未发现墙体通道")
		return
	for entry in env.guide.vaults:
		var base:=Vector2(entry[0],entry[1])
		var d:=Vector2(entry[2],entry[3])
		var side:=Vector2(d.y,-d.x)
		for barrel in entry[6]:
			var at:Vector2=base+side*float(barrel[0])
			var path:=PackedVector2Array()
			for dist in [-9.,-.5,5.,14.,19.]:
				path.append(at+dist*d)
			walk("东城门 "+str(barrel[0])+" 东行",path)
			path.reverse()
			walk("东城门 "+str(barrel[0])+" 西行",path)
			var eye:=Vector3(at.x,1.68,at.y)
			var lifted:Vector3=env.ray_camera(eye,eye+Vector3(d.x,10.,d.y))
			if lifted.y>barrel[1]+barrel[2]-.13 or lifted.y<barrel[1]+barrel[2]-.59:
				errors+=1
				print("fail camera ",barrel,lifted)
			else:
				print("pass 卷洞镜头 ",barrel," ceiling ",lifted.y)
		for direction in [1.,-1.]:
			for car in [true,false]:
				for i in range(-63,71):
					var pos:Vector2=base+(i*.376*d-side*1.87)*direction
					if not env.vehicle_clear(pos,d*direction,car):
						errors+=1
						print("fail 过东桥 ",car," dir ",direction," ",pos)
						break
				print("checked ",("car" if car else "bike")," @ gate dir ",direction)


func square_axis(u:float,v:float)->Vector2:
	var south:=Vector2(-.1567318578,.9876411923)
	return Vector2(4054.65,0.)+south*v+Vector2(south.y,-south.x)*u

func plaza_checks():
	var tests=[
		["广场北入口与两段喷泉",PackedVector2Array([square_axis(4.6,27.),square_axis(4.6,85.),square_axis(-5.1,85.),square_axis(-5.1,132.)])],
		["广场南侧弧形踏步",PackedVector2Array([square_axis(0.,147.51),square_axis(.0,159.07)])],
		["雪枫沟北廊桥",PackedVector2Array([Vector2(3884.,103.),Vector2(3917.,83.)])],
		["雪枫沟南廊桥",PackedVector2Array([Vector2(3988.,228.),Vector2(4011.,203.)])]
	]
	for entry in tests:
		walk(entry[0],entry[1])
		entry[1].reverse()
		walk(entry[0]+" · 回",entry[1])
	for idx in [2,3]:
		var pts:PackedVector2Array=tests[idx][1]
		var p:=pts[0].lerp(pts[1],.5)
		if env.terrain_code(p)!=9 or not env.allowed(p) or env.allowed(p,true):
			print("fail 人行廊桥出入 ",p)
			errors+=1
	for v in [65.2,106.1]:
		var p:=square_axis(-3.0,v)
		var dir:=p.direction_to(square_axis(3.,v))
		for i in range(81):
			p=env.pedestrian(p,dir*.065,env.height(p))
		if p.distance_to(square_axis(.0,v))<2.24 or p.distance_to(square_axis(.0,v))>2.52:
			print("fail 喷池防护边缘 ",p,v)
			errors+=1
		else:
			print("pass 喷池防护边缘 ",v)

