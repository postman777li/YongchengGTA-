extends SceneTree
# Probe the exported city masks with the same vehicle and pedestrian shapes
# used at runtime. Runs in the editor only, with a generated road ledger.
const Ground=preload("res://core/ground.gd")
var terrain=Ground.new()
var checks:=0
var results:=[]
var collected:=[]
func _initialize():
	run.call_deferred()
func run():
	var root=ProjectSettings.globalize_path("res://../work/")
	if not terrain.setup():
		quit(2)
		return
	var data=JSON.parse_string(FileAccess.get_file_as_string(root+"bake/road_probes.json"))
	if not data is Array or data.size()<1:
		quit(1)
		return
	var started=Time.get_ticks_msec()
	for item in data:
		sample(item)
		if results.size()%250==0:print("road masks ",results.size()," / ",checks,"  ",Time.get_ticks_msec()-started," ms")
	var file=FileAccess.open(root+"logs/road_probes.json",FileAccess.WRITE)
	file.store_string(JSON.stringify({"segments":results,"obstructions":collected,"points":checks,"probe_step_m":.75}))
	file.close()
	print("Total ",results.size()," lines / ",checks," points / ",collected.size()," issue groups / ",Time.get_ticks_msec()-started," ms")
	quit(0)
func loc(pair:Array)->Vector2:
	return Vector2(pair[0],pair[1])
func sample(r:Array):
	var ident:String=r[0]
	var walk:bool=r[1]
	var coords:Array=r[2]
	var lane:float=r[3]
	var start:=loc(coords[0])
	var bad:=PackedInt32Array([0,0,0])
	var count:=0
	var sum_bad:=PackedFloat64Array([0.,0.,0.])
	var length:=.0
	var worst:=.0
	var last_height=terrain.height(start)
	var last_bad:=0
	var last_record:=[]
	for j in range(1,coords.size()):
		var finish:=loc(coords[j])
		var segment:=start.distance_to(finish)
		if segment<.0001:continue
		var direction:=start.direction_to(finish)
		var shift:=Vector2(-direction.y,direction.x)*lane
		var n:=ceili(segment/.75)
		var step:=segment/float(n)
		for k in n:
			var pos:=start.lerp(finish,(k+.5)/n)
			var code:=int(terrain.terrain_code(pos))
			var y:=float(terrain.height(pos,code))
			worst=maxf(worst,absf(y-last_height))
			last_height=y
			var fail:=0
			# For undivided roads use both carriageways. The centre itself
			# may be occupied by a continuous physical barrier.
			var axis:=pos+shift
			if not terrain.clear(axis,.321):fail|=1
			if not walk:
				if not terrain.vehicle_clear(axis,direction,false):fail|=2
				if not terrain.vehicle_clear(axis,direction,true):fail|=4
			if lane>.01:
				axis=pos-shift
				if not terrain.clear(axis,.321):fail|=8
				if not terrain.vehicle_clear(axis,-direction,false):fail|=16
				if not terrain.vehicle_clear(axis,-direction,true):fail|=32
			if fail>0:
				for index in 3:
					if fail&(9<<index):
						bad[index]+=1
						sum_bad[index]+=step
				if fail!=last_bad or last_record.is_empty():
					last_record=[ident,fail,code,pos.x,pos.y,length,0.]
					collected.append(last_record)
				last_record[6]+=step
			last_bad=fail
			length+=step
			count+=1
			checks+=1
		start=finish
	results.append([ident,count,length,worst,Array(bad),Array(sum_bad)])

