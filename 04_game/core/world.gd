class_name CityStream
extends Node3D
const Pack = preload("res://core/archive.gd")
const TILE := 256.0
const SHARED := "res://world/"
const LEVELS := [1400.0,1400.0,362.0,126.0,73.0,1820.0,530.0]
var archives := []
var directory := {}
var material_list := []
var models := {}
var placed := {}
var parking_groups := {}
const Fleet=preload("res://core/fleet.gd")
const PARKED=Fleet.PARKED
var taken:={}
var in_flight := {}
var wanted := {}
var texture_level := 1.
var high_shadow := false
var _job_mutex := Mutex.new()
var _finished_mutex := Mutex.new()
var _semaphore := Semaphore.new()
var _worker := Thread.new()
var _queue := []
var _ready_cells := []
var _stopping := false
var _last_centre := Vector2.INF
var _tick := 0.
var _last_heading := Vector2.ZERO
var _total_time := 0
var loaded_cells: int = 0
var max_attach_ms: float = 0.0
var data_errors := 0
var warnings := {}
var centre := Vector2.ZERO
var interest := Vector2.ZERO

const STREET_REFLECTION:=1<<9
var reflectable:Dictionary={}

func setup(mats: Array):
	material_list = mats
	if FileAccess.file_exists(SHARED+"props.yc"):
		var assets = Pack.new()
		assets.open(SHARED+"props.yc")
		for key in assets.index:
			var decoded := Pack.decode_cell(assets.read(key))
			models[key] = Pack.create_mesh(decoded[0],material_list)
			reflectable[key]=not decoded[0].any(func(d):return int(d[0]) in [1,4])
	for base in ["land","houses","streets","roadskin","promenade","trees","alleys","district","landmarks","extras","quarter","northhomes","southhomes"]:
		var path:String = SHARED+base+".yc"
		if not FileAccess.file_exists(path):
			continue
		var arc = Pack.new()
		if not arc.open(path):
			data_errors+=1
			continue
		var n := archives.size()
		archives.append(arc)
		for key in arc.index:
			if not directory.has(key):
				directory[key]=[]
			directory[key].append(n)
	print("双城 | ",directory.size()," 个细节分区 · ",models.size()," 种模块")
	if material_list.size()>9:_add_backdrop()
	_worker.start(_stream_thread,Thread.PRIORITY_NORMAL)

func _add_backdrop():
	var horizon:=PlaneMesh.new()
	horizon.size=Vector2(32200.,30800.)
	horizon.material=material_list[9]
	var lower:=MeshInstance3D.new()
	lower.name="地平线"
	lower.mesh=horizon
	lower.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	lower.position=Vector3(580.,-3.94,-560.)
	add_child(lower)
	if not FileAccess.file_exists(SHARED+"backdrop.yc"):
		return
	var silhouettes=Pack.new()
	if not silhouettes.open(SHARED+"backdrop.yc"):return
	var skyline:=Node3D.new()
	skyline.name="远景体量"
	add_child(skyline)
	for id in silhouettes.index:
		var proxy:=MeshInstance3D.new()
		var decoded=Pack.decode_cell(silhouettes.read(id))
		proxy.mesh=Pack.create_mesh(decoded[0],[material_list[8]])
		proxy.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		skyline.add_child(proxy)

func _exit_tree():
	if _worker.is_started():
		_job_mutex.lock()
		_stopping=true
		_job_mutex.unlock()
		_semaphore.post()
		_worker.wait_to_finish()

func set_quality(level: int):
	texture_level = [.72,1.,1.27][clampi(level,0,2)]
	high_shadow=level>=2
	_last_centre = Vector2.INF

func _stream_thread():
	while true:
		_semaphore.wait()
		while true:
			_job_mutex.lock()
			if _stopping:
				_job_mutex.unlock()
				return
			var key = _queue.pop_back()
			_job_mutex.unlock()
			if key==null:
				break
			var result = _prepare(key)
			_finished_mutex.lock()
			_ready_cells.append([key,result])
			_finished_mutex.unlock()

func _prepare(key: String) -> Array:
	var all_batches := []
	var all_items := {}
	for i in directory.get(key,[]):
		var data: PackedByteArray=archives[i].read(key)
		var content:=Pack.decode_cell(data)
		all_batches.append_array(content[0])
		for name_ in content[1]:
			if all_items.has(name_):
				var values: PackedFloat32Array = all_items[name_]
				values.append_array(content[1][name_])
				all_items[name_]=values
			else:
				all_items[name_]=content[1][name_]
	# Group parked vehicles into smaller lots on the worker. The two distance
	# models use exactly the same transforms, axle positions, and paint data.
	var parking:=[]
	for kind in PARKED:
		if not all_items.has(kind):continue
		var data:PackedFloat32Array=all_items[kind]
		all_items.erase(kind)
		var groups:={}
		for i in range(0,data.size(),16):
			var centre0:=Vector2i(floori(data[i+3]/64.),floori(data[i+11]/64.))
			var brand:=Fleet.real_model(kind,Vector2(data[i+3],data[i+11]))
			if not groups.has(brand):groups[brand]={}
			var group:Dictionary=groups[brand]
			var buf:PackedFloat32Array=group.get(centre0,PackedFloat32Array())
			buf.append_array(data.slice(i,i+16))
			group[centre0]=buf
		for brand in groups:
			for centre0 in groups[brand]:
				parking.append([brand,groups[brand][centre0],Vector2(centre0)*64.+Vector2(32.,32.)])
	return [all_batches,all_items,parking]

func model(name_: String, parent: Node3D, at:=Vector3.ZERO) -> MeshInstance3D:
	var node:=MeshInstance3D.new()
	node.name=name_
	node.mesh=models.get(name_)
	if reflectable.get(name_,false):node.layers|=STREET_REFLECTION
	parent.add_child(node)
	node.position=at
	return node

func instance_set(parent: Node3D, name_: String, data: PackedFloat32Array, shadow_condition:=true) -> MultiMeshInstance3D:
	if not models.has(name_) or data.size()==0:
		if not warnings.has(name_):
			warnings[name_]=true
			push_warning("缺少模型 "+name_)
		return null
	var node=MultiMeshInstance3D.new()
	node.multimesh=Pack.multi_mesh(models[name_],data)
	if reflectable.get(name_,false):node.layers|=STREET_REFLECTION
	node.name=name_
	if not shadow_condition:
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)
	return node

func _attach(key: String,payload: Array):
	var lv:=int(key.get_slice(",",2))
	var chunk:=Node3D.new()
	chunk.name="block_"+key.replace(",","_")
	var batches:Array=payload[0]
	# A dedicated visibility layer keeps the river out of its own reflection.
	if lv==1 or lv==6:
		for j in range(batches.size()-1,-1,-1):
			if int(batches[j][0])!=4:continue
			var water:=MeshInstance3D.new()
			water.mesh=Pack.create_mesh([batches.pop_at(j)],material_list)
			water.layers=2
			water.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			chunk.add_child(water)
	var pavement:=[]
	for j in range(batches.size()-1,-1,-1):
		if int(batches[j][0]) in [1,4]:pavement.append(batches.pop_at(j))
	if not pavement.is_empty():
		pavement.reverse()
		var paving:=MeshInstance3D.new()
		paving.mesh=Pack.create_mesh(pavement,material_list)
		paving.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if lv==3 or lv==4:paving.layers=4
		chunk.add_child(paving)
	if not batches.is_empty():
		var geometry:=MeshInstance3D.new()
		# 4.8 allows many surfaces, yet keeping work split controls the largest per-frame upload.
		geometry.mesh=Pack.create_mesh(batches,material_list)
		if lv==1 or lv==4:
			geometry.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if lv==3 or lv==4:geometry.layers=4
		if lv!=4:geometry.layers|=STREET_REFLECTION
		chunk.add_child(geometry)
	for k in payload[1]:
		var shadows:bool = (high_shadow or not (k.begins_with("far_") or k=="aircon" or k=="balcony" or k=="blind")) and lv!=4
		var obj:=instance_set(chunk,k,payload[1][k],shadows)
		if obj and (lv==3 or lv==4 or k in ["heatpump","aircon","blind","security","solar","windowsill","balcony","balcony_glazed3"]):
			obj.layers=4|(obj.layers&STREET_REFLECTION)
	if not payload[2].is_empty():
		var parking:=[]
		for info in payload[2]:
			var kind:String=info[0]
			var low:String="parked_lod_"+kind
			if not models.has(low):low="parked_lod_commuter" if kind in Fleet.MAKES else kind
			var near:bool=centre.distance_to(info[2])<125.*texture_level
			var node:=instance_set(chunk,kind if near else low,info[1],true)
			if node:
				# Detail is smaller than one pixel in nearly all distant
				# planar reflections. The roadside body remains visible.
				node.layers=(4 if near else 1)|(node.layers&STREET_REFLECTION)
				var row:=[info[2],node,kind,low,near,info[1]]
				parking.append(row)
				if not taken.is_empty():_update_lot(row)
		parking_groups[key]=parking
	placed[key]=chunk
	add_child(chunk)
	loaded_cells+=1

func request(pos: Vector2,vel:=Vector2.ZERO,force:=false):
	centre=pos
	var fwd:Vector2=vel.limit_length(36.0)
	if not force and pos.distance_squared_to(_last_centre)<225.0 and fwd.distance_squared_to(_last_heading)<144.:
		return
	_last_centre=pos
	_last_heading=fwd
	interest=pos+fwd*2.4
	var base_cell:=Vector2i(int(floor(pos.x/TILE)),int(floor(pos.y/TILE)))
	var needs:={}
	var to_add:=[]
	var max_radius:=int(ceil(1830.*texture_level/TILE))+1
	for x in range(base_cell.x-max_radius,base_cell.x+max_radius+1):
		for z in range(base_cell.y-max_radius,base_cell.y+max_radius+1):
			var prefix:=str(x)+","+str(z)+","
			var mid:=Vector2(x+.5,z+.5)*TILE
			var delta0:Vector2=(mid-pos).abs()-Vector2.ONE*128.
			var delta1:Vector2=(mid-interest).abs()-Vector2.ONE*128.
			var dist:=minf(delta0.max(Vector2.ZERO).length(),delta1.max(Vector2.ZERO).length())
			for level in LEVELS.size():
				var radius:float = LEVELS[level]*texture_level
				if dist>radius+98.:
					continue
				var key:=prefix+str(level)
				if not directory.has(key):
					continue
				if dist>radius and not placed.has(key) and not in_flight.has(key):
					continue
				needs[key]=true
				if not placed.has(key) and not in_flight.has(key):
					var score:float=dist+[38.,0.,59.,78.,96.,16.,29.][level]+.084*mid.distance_to(pos)
					to_add.append([score,key])
	wanted=needs
	for k in placed.keys():
		if not wanted.has(k):
			placed[k].queue_free()
			placed.erase(k)
			parking_groups.erase(k)
	# Separate switch distances prevent toggling while turning near a lot.
	# Swap just the mesh reference. No extra buffer or transform re-upload.
	for lot in parking_groups.values():
		for row in lot:
			var threshold:float=(144. if row[4] else 125.)*texture_level
			var near:bool=pos.distance_squared_to(row[0])<threshold*threshold
			if near==row[4]:continue
			row[4]=near
			row[1].multimesh.mesh=models[row[2] if near else row[3]]
			row[1].layers=4 if near else 1
	to_add.sort_custom(func(a,b):return a[0]>b[0])
	_job_mutex.lock()
	for entry in to_add:
		in_flight[entry[1]]=true
		_queue.append(entry[1])
	_job_mutex.unlock()
	if not to_add.is_empty():
		_semaphore.post()

func progress() -> float:
	if wanted.is_empty():return 0.
	return minf(1.,float(placed.size())/float(wanted.size()))

func all_ready() -> bool:
	return not wanted.is_empty() and placed.size()>=wanted.size()

func upload(budget_usec:=2850):
	var start:=Time.get_ticks_usec()
	while true:
		_finished_mutex.lock()
		var cell = _ready_cells.pop_front()
		_finished_mutex.unlock()
		if cell==null:break
		var k:String=cell[0]
		in_flight.erase(k)
		if wanted.has(k) and not placed.has(k):
			var a:=Time.get_ticks_usec()
			_attach(k,cell[1])
			max_attach_ms=max(max_attach_ms,float(Time.get_ticks_usec()-a)*.001)
		if Time.get_ticks_usec()-start>budget_usec:break

func _update_lot(row:Array):
	var data:PackedFloat32Array=row[5]
	var m:MultiMesh=row[1].multimesh
	m.buffer=data
	for i in range(0,data.size(),16):
		if taken.has(Fleet.key(Vector2(data[i+3],data[i+11]))):
			m.set_instance_transform(i>>4,Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO),Vector3(0.,-350.,0.)))

func sync_parking(where:=Vector2.INF):
	for lots in parking_groups.values():
		for row in lots:
			if where.is_finite() and where.distance_squared_to(row[0])>2210.:continue
			_update_lot(row)

func nearest_vehicle(point:Vector2,maximum:=3.65)->Dictionary:
	var best:={}
	for lots in parking_groups.values():
		for row in lots:
			if point.distance_squared_to(row[0])>2850.:continue
			var model:String=row[2]
			var data:PackedFloat32Array=row[5]
			var spec:=Fleet.specs(model)
			for i in range(0,data.size(),16):
				var pos:=Vector2(data[i+3],data[i+11])
				if pos.distance_squared_to(point)>45.:continue
				var key:=Fleet.key(pos)
				if taken.has(key):continue
				var fwd:=Vector2(data[i+2],data[i+10]).normalized()
				var distance:=Fleet.capsule_distance(point,pos,fwd,spec[1])-float(spec[0])
				if distance>=maximum:continue
				var paint:=Color(data[i+12],data[i+13],data[i+14])
				maximum=distance
				best={"kind":model,"p":pos,"d":fwd,"dist":distance,"paint":paint,"key":key,"speed":0.}
	return best
