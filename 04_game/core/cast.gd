extends RefCounted
# One mesh, one bind pose per outfit. Per-person transforms and wardrobe
# parameters are separate. The animation data is shared by all citizens.
static var characters:={}
static var clips:={}
static var samples:=PackedFloat32Array()
static var stride:=107
const LAYERS=["skin","outfit","shoes","hair","brows","eyes"]
const SHADER=preload("res://shaders/resident.gdshader")

static func _points(f:FileAccess,n:int,d:int):
	var raw:=PackedByteArray()
	raw.resize(8)
	raw.encode_u32(0,TYPE_PACKED_COLOR_ARRAY if d==4 else (TYPE_PACKED_VECTOR3_ARRAY if d==3 else TYPE_PACKED_VECTOR2_ARRAY))
	raw.encode_u32(4,n)
	raw.append_array(f.get_buffer(n*d*4))
	return raw.decode_var(0,false)

static func actor(key:String)->Dictionary:
	if characters.has(key):return characters[key]
	var f:=FileAccess.open("res://world/walker_"+key+".yc",FileAccess.READ)
	assert(f!=null)
	var meta:Dictionary=JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	var model:=ArrayMesh.new()
	var skin:=Skin.new()
	var rest:=PackedVector3Array()
	var local:=PackedVector3Array()
	var parents:=PackedInt32Array(meta.parent)
	for j in meta.rest.size():
		var coord:Array=meta.rest[j]
		var pivot:=Vector3(coord[0],coord[1],coord[2])
		rest.append(pivot)
		local.append(pivot-rest[parents[j]] if parents[j]>=0 else pivot)
		skin.add_bind(j,Transform3D(Basis.IDENTITY,-pivot))
	for part in meta.parts:
		var n:=int(part.n)
		var arr:=[]
		arr.resize(Mesh.ARRAY_MAX)
		var pos:PackedVector3Array=_points(f,n,3)
		arr[Mesh.ARRAY_VERTEX]=pos
		arr[Mesh.ARRAY_NORMAL]=_points(f,n,3)
		arr[Mesh.ARRAY_TANGENT]=f.get_buffer(n*16).to_float32_array()
		arr[Mesh.ARRAY_COLOR]=_points(f,n,4)
		arr[Mesh.ARRAY_TEX_UV]=_points(f,n,2)
		arr[Mesh.ARRAY_BONES]=f.get_buffer(n*16).to_int32_array()
		arr[Mesh.ARRAY_WEIGHTS]=f.get_buffer(n*16).to_float32_array()
		arr[Mesh.ARRAY_INDEX]=f.get_buffer(int(part.count)*4).to_int32_array()
		var details:=PackedVector2Array()
		details.resize(n)
		if part.blink:
			var delta:PackedVector3Array=_points(f,n,3)
			for i in n:details[i]=Vector2(delta[i].x,delta[i].y)
		elif part.role=="outfit":
			for i in n:details[i]=Vector2(pos[i].y/rest[5].y,.0)
		arr[Mesh.ARRAY_TEX_UV2]=details
		var flags:=0
		if part.get("expression",false):
			for k in 3:
				arr[Mesh.ARRAY_CUSTOM0+k]=f.get_buffer(n*16).to_float32_array()
				flags|=Mesh.ARRAY_CUSTOM_RGBA_FLOAT<<(Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT+k*3)
		model.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr,[],{},flags)
		var mat:=ShaderMaterial.new()
		mat.shader=SHADER
		mat.set_shader_parameter("textile",load("res://assets/people/"+str(part.tex[0])))
		mat.set_shader_parameter("weave",load("res://assets/pbr/denim.jpg"))
		mat.set_shader_parameter("layer",LAYERS.find(part.role))
		if part.tex.size()>1:
			mat.set_shader_parameter("has_detail",true)
			mat.set_shader_parameter("detail",load("res://assets/people/"+str(part.tex[1])))
			mat.set_shader_parameter("baked",load("res://assets/people/"+str(part.tex[2])))
		model.surface_set_material(model.get_surface_count()-1,mat)
		model.surface_set_name(model.get_surface_count()-1,part.role)
	assert(f.get_position()==f.get_length())
	f.close()
	model.custom_aabb=AABB(Vector3(-1.1,-.48,-1.4),Vector3(2.2,3.03,2.8))
	var rig:={"names":meta.bones,"mesh":model,"bind":skin,"parents":parents,"joints":rest,"offsets":local}
	characters[key]=rig
	return rig

static func prepare():
	if not clips.is_empty():return
	var f:=FileAccess.open("res://world/performance.yc",FileAccess.READ)
	var meta:Dictionary=JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	var data:=f.get_buffer(f.get_length()-f.get_position()).to_float32_array()
	f.close()
	stride=int(meta.stride)
	# Parse the capture once. Quaternion arrays avoid interpreting binary
	# offsets or allocating new poses on every NPC frame.
	for k in meta.clips:
		var item:Dictionary=meta.clips[k]
		var count:=int(item.count)
		var tracks:Array[Quaternion]=[]
		var hips:=PackedVector3Array()
		var plant:=PackedVector2Array()
		var speed:=PackedFloat32Array()
		var turn:=PackedFloat32Array()
		var feet:=PackedVector3Array()
		var hands:=PackedVector3Array()
		tracks.resize(count*22)
		for j in count:
			var ix:=(int(item.offset)+j)*stride
			hips.append(Vector3(data[ix],data[ix+1],data[ix+2]))
			plant.append(Vector2(data[ix+3],data[ix+4]))
			speed.append(data[ix+5])
			turn.append(data[ix+6])
			for d in [7,10]:
				feet.append(Vector3(data[ix+d],data[ix+d+1],data[ix+d+2]))
				hands.append(Vector3(data[ix+d+6],data[ix+d+7],data[ix+d+8]))
			ix+=19
			for b in 22:
				tracks[j*22+b]=Quaternion(data[ix],data[ix+1],data[ix+2],data[ix+3]).normalized()
				ix+=4
		clips[k]={"n":count-1,"q":tracks,"root":hips,"plant":plant,"feet":feet,"hands":hands,"v":speed,"yaw":turn,"speed":item.speed,"span":float(count-1)/60.}
	print("街头人物 | ",clips.size()," 个动捕片段 · ",data.size()/stride," 帧")

static func attach(key:String,parent:Node3D)->Dictionary:
	prepare()
	var rig:=actor(key)
	var skeleton:=Skeleton3D.new()
	skeleton.name="CharacterRig"
	parent.add_child(skeleton)
	for j in rig.names.size():
		skeleton.add_bone(rig.names[j])
		skeleton.set_bone_parent(j,rig.parents[j])
		skeleton.set_bone_rest(j,Transform3D(Basis.IDENTITY,rig.offsets[j]))
	skeleton.reset_bone_poses()
	var model:=MeshInstance3D.new()
	skeleton.add_child(model)
	model.name="Resident"
	model.layers|=1<<9
	model.mesh=rig.mesh
	model.skin=rig.bind
	model.skeleton=NodePath("..")
	return {"model":model,"skeleton":skeleton,"joints":rig.joints,"parents":rig.parents,"offsets":rig.offsets}

# The BVH tracks end at the palm. Control finger curl on the fitted hand
# along the knuckle axis. Grip ranges from relaxed (0) to closed (1).
static func fingers(arm:Skeleton3D,side:int,grip:float):
	var s:=1.0 if side==0 else -1.0
	var across:=Vector3(.388,-.443*s,-.808*s).normalized()
	var inward:=Vector3(-.883*s,-.43,-.188).normalized()
	var joint:=22+15*side
	var amount:=clampf(grip,0.,1.)
	arm.set_bone_pose_rotation(joint,Quaternion(Vector3(.89,.19*s,.412*s).normalized(),.42+.59*amount))
	arm.set_bone_pose_rotation(joint+1,Quaternion(Vector3(.81,-.52*s,.18*s).normalized(),.16+.36*amount))
	arm.set_bone_pose_rotation(joint+2,Quaternion(Vector3(.61,-.74*s,.21*s).normalized(),.18+.36*amount))
	for k in 4:
		var idx:=joint+3+k*3
		var close:=.12+.041*float(k)+amount*.835
		var squeeze:=(1.5-float(k))*(.089+.042*amount)
		arm.set_bone_pose_rotation(idx,Quaternion(inward,squeeze*s)*Quaternion(across,close))
		arm.set_bone_pose_rotation(idx+1,Quaternion(across,close*.94+.14))
		arm.set_bone_pose_rotation(idx+2,Quaternion(across,close*.77))

