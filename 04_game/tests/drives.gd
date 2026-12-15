extends SceneTree
const Ground=preload("res://core/ground.gd")
const Ride=preload("res://core/ride.gd")
const Guide=preload("res://core/guide.gd")
const Driver=preload("res://core/pilot.gd")
var terr=Ground.new()
var nav=Guide.new()
var fails:=0
var runs:=[]
func _initialize():
	run.call_deferred()

func run():
	terr.setup()
	nav.build(terr)
	var args:=OS.get_cmdline_user_args()
	var loops:=int(args[0]) if args.size()>0 else 1
	for k in ["east","west","loop","swim","tower","sports","home","waterfront","twinride","southride"]:
		for i in 2:
			for j in (loops if k in ["east","west"] else 1):
				survey(k,i,j)
	if runs.size()!=16+4*loops:fails+=1
	var dst=ProjectSettings.globalize_path("res://../work/logs/route_tests.json")
	var out=FileAccess.open(dst,FileAccess.WRITE)
	out.store_string(JSON.stringify(runs,"\t"))
	out.close()
	print("DRIVES ",runs.size()," FAILED ",fails)
	quit(0 if fails==0 else 1)
func survey(k:String,i:int,run_index:int):
	var v=Ride.new()
	v.setup(terr,i==1,terr.guide.spawns[i])
	nav.cancel()
	nav.trail(k)
	var x:Vector2=nav.path[0]
	var dir:=x.direction_to(nav.path[1])
	v.place(x+Vector2(-dir.y,dir.x)*(.17*run_index),Ride.heading(dir))
	var d=Driver.new()
	d.cruise_speed=20.+run_index*2.42
	d.use_signals=run_index>0
	d.begin(nav,v)
	var elapsed:=0.
	var t:=1./60.
	var contact:=0
	var top:=.0
	var dy:=.0
	var med:=.0
	var off:=.0
	var count:=0
	var worst:=Vector2.ZERO
	var max_curve:=.0
	var setup0:=Time.get_ticks_msec()
	while d.active and elapsed<900.:
		var control:Vector2=d.input(nav,v,t,elapsed+run_index*2.6)
		var y:float=v.vertical
		v.move(t,control.y,control.x,d.target_speed<.07,false)
		var gap:=absf(y-v.vertical)
		if gap>dy:
			dy=gap
			worst=v.p
		top=maxf(top,v.velocity)
		med+=nav.cross_track
		count+=1
		if terr.terrain_code(v.p) not in [1,8]:off+=absf(v.velocity)*t
		if v.crashed:
			contact+=1
			if contact<2:print("contact ",v.p," on ",k," at ",nav.progress,"  cross ",nav.cross_track," dir ",v.forward())
		elapsed+=t
		if contact>2:break
	var ok:bool=contact==0 and d.stopped_at_end and d.last_mark>nav.total-4. and off<6.
	if not ok:fails+=1
	var row={"route":k,"vehicle":"轿车" if i==1 else "摩托","run":run_index+1,"passed":ok,"seconds":snappedf(elapsed,.01),"metres":snappedf(v.distance,.01),"complete":snappedf(d.last_mark,.01),"length":snappedf(nav.total,.01),"top_speed_kmh":snappedf(top*3.6,.1),"dy":snappedf(dy,.0001),"lateral_avg":snappedf(med/maxf(1.,count),.001),"lateral_peak":snappedf(d.deviation,.001),"offroad":snappedf(off,.01),"contact":contact,"signals":d.use_signals,"waiting":snappedf(d.waiting,.01)}
	runs.append(row)
	print("OK " if ok else "FAIL ",k," ",row.vehicle," ",run_index," ",row.seconds," s #",row.complete," d=",row.lateral_peak," off=",row.offroad," m y=",row.dy," at ",worst," end ",v.p," ms ",Time.get_ticks_msec()-setup0)

