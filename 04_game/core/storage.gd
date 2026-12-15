class_name TownStorage
extends RefCounted

const VERSION:=2
const VERSION_AREA:="yc-20261118-01"
const BASE={"quality":1,"volume":.79,"music":.45,"map":true,"help":true,"traffic":true,"crowd":true,"sensitivity":1.,"invert":false,"fullscreen":false,"limit":60,"live_time":false,"show_fps":false}
var directory:="user://"
var config:Dictionary=BASE.duplicate(true)
var snapshot:Dictionary={}
var sequence:=0
var stamp:=""
var fallback:=false
var recovered:=false
var root_path:=""
var result:=""

func setup(sandbox:=""):
	if not sandbox.is_empty():
		directory="user://"+sandbox.validate_filename()+"/"
	root_path=ProjectSettings.globalize_path(directory)
	DirAccess.make_dir_recursive_absolute(root_path)
	reload_data()

func _read(file:String)->Dictionary:
	if not FileAccess.file_exists(directory+file):return {}
	var fd=FileAccess.open(directory+file,FileAccess.READ)
	if not fd or fd.get_length()>2097152:return {}
	var raw:=fd.get_as_text()
	var decoder=JSON.new()
	if decoder.parse(raw)!=OK or not decoder.data is Dictionary:return {}
	var d:Dictionary=decoder.data
	if not d.has("sha256") or not d.has("json") or not d.json is String:return {}
	if d.json.sha256_text()!=d.sha256:return {}
	if decoder.parse(d.json)!=OK or not decoder.data is Dictionary:return {}
	return decoder.data

func _write(file:String,data:Dictionary)->bool:
	var payload:=JSON.stringify(data)
	var testdir:=directory+file+".writing"
	var fd=FileAccess.open(testdir,FileAccess.WRITE)
	if not fd:
		result="存档文件无法打开"
		return false
	fd.store_string(JSON.stringify({"json":payload,"sha256":payload.sha256_text()}))
	fd.flush()
	var error=fd.get_error()
	fd.close()
	if error!=OK or _read(file+".writing").is_empty():
		result="写入校验失败"
		return false
	if DirAccess.rename_absolute(testdir,directory+file)!=OK:
		result="无法替换存档"
		return false
	result=""
	return true

static func number(v:Variant)->bool:
	return (v is float or v is int) and is_finite(float(v))

static func point_value(arr:Variant,min_size:=2)->bool:
	if not arr is Array or arr.size()<min_size:return false
	for j in min_size:
		if not number(arr[j]):return false
	return true

func _valid_save(item:Dictionary)->bool:
	if not item.get("game") is Dictionary or not number(item.get("sequence")):return false
	var g:Dictionary=item.game
	if not point_value(g.get("point")):return false
	if not number(item.get("version",0)) or not number(item.get("time",0)):return false
	for k in ["face","view","tilt","active","district","zoom"]:
		if g.has(k) and not number(g[k]):return false
	if g.has("progress") and not point_value(g.progress,4):return false
	if g.has("rides") and not g.rides is Array:return false
	if not item.get("extra",{}) is Dictionary or not item.get("guide",{}) is Dictionary:return false
	var guide:Dictionary=item.get("guide",{})
	var extra:Dictionary=item.get("extra",{})
	for k in ["selected","target","ride","progress"]:
		if guide.has(k) and not number(guide[k]):return false
	if not guide.get("seen",[]) is Array or not extra.get("encounters",[]) is Array:return false
	for v in guide.get("seen",[]):
		if not number(v):return false
	if guide.has("pin") and (not guide.pin is Array or (guide.pin.size()>0 and not point_value(guide.pin))):return false
	for k in ["photos","seconds"]:
		if extra.has(k) and not number(extra[k]):return false
	return true

func reload_data():
	sequence=0
	snapshot={}
	fallback=false
	recovered=false
	stamp=""
	config=BASE.duplicate(true)
	var settings:=_read("settings.json")
	for k in BASE.keys():
		if settings.has(k) and (settings[k] is bool or number(settings[k])):
			match typeof(BASE[k]):
				TYPE_BOOL:config[k]=bool(settings[k])
				TYPE_INT:config[k]=int(settings[k])
				TYPE_FLOAT:config[k]=float(settings[k])
	config.volume=clampf(config.volume,.0,1.)
	config.music=clampf(config.music,.0,1.)
	config.sensitivity=clampf(config.sensitivity,.25,2.5)
	config.quality=clampi(config.quality,0,2)
	if not config.limit in [30,60,90,120]:config.limit=60
	var last:Dictionary={}
	for name0 in ["travel_a.json","travel_b.json"]:
		var item:=_read(name0)
		if not _valid_save(item):
			if FileAccess.file_exists(directory+name0):recovered=true
			continue
		if int(item.get("sequence",0))>int(last.get("sequence",0)):last=item
	if not last.is_empty():
		sequence=int(last.sequence)
		snapshot=last
		stamp=str(last.get("stamp",""))
		fallback=last.get("area","")!=VERSION_AREA or int(last.get("version",0))!=VERSION or not last.game.has("rides") or last.game.rides.size()<2

func save_settings()->bool:
	return _write("settings.json",config)

func save(game,guide,dusk:float,extra:Dictionary)->bool:
	var data:Dictionary={"game":game.save_pos(),"guide":guide.save_data(),"time":dusk,"version":VERSION,"area":VERSION_AREA,
		"sequence":sequence+1,"extra":extra,"stamp":Time.get_datetime_string_from_system(false,true)}
	var dest:="travel_b.json" if sequence%2 else "travel_a.json"
	if not _write(dest,data):return false
	sequence+=1
	snapshot=data
	stamp=data.stamp
	fallback=false
	recovered=false
	return true

func camera_folder()->String:
	var p:=root_path.path_join("相册")
	DirAccess.make_dir_recursive_absolute(p)
	return p

