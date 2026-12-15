extends RefCounted
# Real road geometry, fictional jobs. Stops stay on the right-hand side
# of the carriageway, separate from pedestrian fast-travel destinations.
const STOPS:={
	"体育馆":Vector2(2259.28,-1626.32),
	"观湖壹号":Vector2(2566.39,-1579.37),
	"永城一高":Vector2(3283.38,-1468.22),
	"一高对面":Vector2(3280.55,-1451.03),
	"人民医院":Vector2(3930.62,-1352.78),
	"金博大":Vector2(4367.62,-1285.41),
	"金博大北":Vector2(4370.08,-1301.46),
	"医院北侧":Vector2(3933.,-1367.94),
	"雪枫客运站":Vector2(4454.,-1177.08),
	"上海风情街":Vector2(4508.86,-1527.9),
	"城市之星":Vector2(5346.04,-2792.28),
	"亿丰广场":Vector2(5293.24,-2447.78),
	"先帅新天地":Vector2(4390.8,1635.06),
	"中心汽车站":Vector2(3333.06,-707.61),
	"永城汽车站":Vector2(-3608.87,-637.05),
	"南关小学":Vector2(-3364.84,-571.99),
	"中心医院":Vector2(-3298.69,-555.17),
	"牌坊街":Vector2(-3092.09,-502.57),
	"淮海路东":Vector2(-2682.71,-391.25),
	"东方大道":Vector2(4356.82,32.31)
}
const TRIPS:=[
	["永城汽车站","南关小学","中心医院","牌坊街","淮海路东"],
	["牌坊街","中心医院","南关小学","永城汽车站"],
	["淮海路东","牌坊街","南关小学","永城汽车站"],
	["中心医院","南关小学","永城汽车站","牌坊街"],
	["体育馆","一高对面","人民医院","金博大","雪枫客运站"],
	["观湖壹号","体育馆","一高对面","人民医院","金博大"],
	["一高对面","人民医院","金博大","雪枫客运站","东方大道"],
	["永城一高","观湖壹号","体育馆","一高对面"],
	["人民医院","金博大","雪枫客运站","东方大道"],
	["医院北侧","永城一高","观湖壹号","体育馆"],
	["金博大北","医院北侧","永城一高","观湖壹号","体育馆"],
	["金博大","雪枫客运站","东方大道","先帅新天地"],
	["雪枫客运站","金博大北","医院北侧","永城一高","体育馆"],
	["中心汽车站","永城一高","观湖壹号","体育馆"],
	["上海风情街","金博大北","医院北侧","永城一高"],
	["城市之星","亿丰广场","金博大北","永城一高"],
	["亿丰广场","金博大北","医院北侧","永城一高"],
	["东方大道","雪枫客运站","上海风情街","城市之星"],
	["先帅新天地","东方大道","雪枫客运站","上海风情街"]
]
var stops:Array=[]
var role:=""
var reward:=0
var radius:=11.
var model:=""
var guest
var serial:=-1
var check_time:=.0

func choose(v,pos:Vector2):
	model=v.kind
	var shuttle:=model=="shuttle"
	var freight:bool=model in ["moped","cycle","runabout","roadster","wagon"]
	role="中巴接驳" if shuttle else ("沿街配送" if freight else "顺路载客")
	radius=13. if shuttle else (9. if freight else 11.)
	var score:=INF
	for trip in TRIPS:
		var a:Vector2=STOPS[trip[0]]
		var b:Vector2=STOPS[trip[1]]
		var cost:float=pos.distance_to(a)+(1.-v.forward().dot(a.direction_to(b)))*22.
		if cost<score:
			score=cost
			stops=trip.slice(0,4 if shuttle else 3)
	# Pay for a fixed route only, never for time spent idling or detours.
	var distance:=0.
	for j in range(1,stops.size()):
		var prev:Vector2=STOPS[stops[j-1]]
		distance+=prev.distance_to(STOPS[stops[j]])
	reward=(140 if shuttle else (90 if freight else 115))+5*roundi(distance*.014)
	if model=="cycle":reward+=65

func action(i:int)->String:
	if role=="沿街配送":return "取件" if i==0 else "送达包裹"
	if i==0:return "接上乘客"
	return "乘客下车" if i==stops.size()-1 else "停站交接"

func location(i:int)->Vector2:
	return STOPS[stops[i]]

# The customer uses the ordinary pedestrian pool and contact solver.
# A serial prevents a reused pool slot from inheriting an earlier delivery.
func waiting(g)->bool:
	return guest!=null and guest.key==serial and not guest.out and guest in g.citylife.active

func dismiss(g,exchanged:=false):
	if guest!=null and g.citylife and waiting(g):
		guest.on_shift=false
		guest.driver.greeting=.0
		guest.driver.reaching=.0
		guest.facing=guest.dir.rotated(1.54)
		if role=="沿街配送" and exchanged:guest.driver.carry(1 if g.outings.station>0 else 0)
		guest.freeze=.61 if exchanged else .0
	guest=null
	serial=-1
	check_time=.0

func curb(g,dt:float):
	var life=g.citylife
	if not life or not life.crowd:return
	var out=g.outings
	if waiting(g):
		if guest.hurt>0. or guest.knock>0. or guest.flee>0. or guest.brawl>0.:
			dismiss(g)
			out.cancel()
			g.ui.announce("交接中断，本单取消")
			return
		if out.remaining>45.:
			dismiss(g)
			return
		guest.dir=guest.pos.direction_to(g.actor.p)
		guest.freeze=.25
		return
	check_time-=dt
	if out.remaining>39. or check_time>0.:return
	check_time=.63
	var here:Vector2=out.target_point
	var kerb:=Vector2(-.15,.989)
	var current:String=stops[out.station]
	if current in ["永城一高","观湖壹号","体育馆","医院北侧","金博大北","先帅新天地"]:kerb=-kerb
	elif current in ["中心汽车站","亿丰广场","城市之星"]:kerb=Vector2(-.989,-.15)
	elif current in ["雪枫客运站","上海风情街"]:kerb=Vector2(.989,.15)
	elif here.x<.0:kerb=Vector2(-.26,.966)
	for depth in [3.84,4.23,4.87,5.48,6.28,7.4]:
		for lateral in [0.,1.81,-1.81,3.,-3.]:
			var place:Vector2=here+kerb*depth+kerb.orthogonal()*lateral
			if not g.ground.clear(place,.392) or g.ground.height(place)<.099:continue
			if place.distance_to(g.actor.p)<3.73 or not life._free(place,2):continue
			life._place(2,null,.0,1.,place,-kerb)
			guest=life.active.back()
			serial=guest.key
			guest.freeze=.26
			guest.flee=.0
			guest.on_shift=true
			if role=="沿街配送" and out.station==0:guest.driver.carry(1)
			return
