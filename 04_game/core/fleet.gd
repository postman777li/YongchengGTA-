class_name RoadCatalog
extends RefCounted

# Positions in these tables use metres. Vehicles face +Z in model space.
const NONE:=Vector2i(-2000000,-2000000)
const MAKES:=["benz","bmw","audi","royce","byd"]
const TRAFFIC:=["byd","mini","audi","benz","bmw","byd","wagon","audi","benz","estate","bmw","byd","royce","byd","mini","audi","commuter","benz"]
const PARKED:=["commuter","estate","mini","wagon","moped","cycle","runabout","shuttle"]
const TITLES:={"benz":"奔驰 E 级","bmw":"宝马 5 系","audi":"奥迪 A6L","royce":"劳斯莱斯 古思特","byd":"比亚迪 汉","commuter":"四门轿车","estate":"旅行车","mini":"微型电车","wagon":"面包车","cycle":"自行车","moped":"电动两轮车","roadster":"摩托车","runabout":"电动三轮车","shuttle":"城际中巴"}
const CYCLE:=["cycle","moped","roadster"]
# body half-width, half of collision centre segment, axle offset, wheel radius, speed limit, traction multiplier
const PROFILES:={
	"benz":[.924,1.494,1.49,.348,40.,1.1],
	"bmw":[.93,1.50,1.50,.351,42.,1.15],
	"audi":[.931,1.505,1.51,.347,41.,1.13],
	"byd":[.934,1.48,1.46,.345,39.,1.27],
	"royce":[.973,1.68,1.64,.373,38.,1.05],
	"mini":[.77,.821,.964,.268,25.,.75],
	"wagon":[.883,1.32,1.347,.313,28.,.72],
	"shuttle":[1.07,2.10,1.838,.397,25.,.58],
	"runabout":[.51,.46,.658,.222,10.4,.41],
	"moped":[.317,.519,.564,.235,13.4,.61],
	"cycle":[.313,.509,.541,.322,8.6,.35],
	"roadster":[.38,.675,.703,.31,30.5,1.],
}
const STANDARD:=[.923,1.365,1.365,.335,35.5,1.]

static func specs(kind:String)->Array:
	return PROFILES.get(kind,STANDARD)

static func key(p:Vector2)->Vector2i:
	return Vector2i(roundi(p.x*100.),roundi(p.y*100.))

static func named(kind:String)->String:
	return TITLES.get(kind,"车辆")

static func real_model(kind:String,p:Vector2)->String:
	if kind not in ["commuter","estate"]:return kind
	# Resolve once per parked car, independently of streaming order.
	var k:=posmod(key(p).x*19+key(p).y*283,17)
	if kind=="estate" and k<7:return kind
	return TRAFFIC[[0,2,3,4,5,7,8,10,11,13,15,17,4,0,2,3,12][k]]

static func foot(kind:String)->bool:
	return kind in CYCLE

static func capsule_distance(q:Vector2,p:Vector2,d:Vector2,half:float)->float:
	var v:=q-p
	return (v-d*clampf(d.dot(v),-half,half)).length()

