class_name YArchive
extends RefCounted

# The file is a concatenation of independent gzip streams. Index values are
# byte offsets, compressed/uncompressed lengths and optional geometry counts.
var file: FileAccess
var index: Dictionary = {}
var filename: String

func open(path: String) -> bool:
	filename = path
	file = FileAccess.open(path, FileAccess.READ)
	if not file or file.get_length() < 9:
		push_error("无法打开街区数据 " + path)
		return false
	file.seek_end(-8)
	var length := file.get_32()
	if file.get_32() != 0x59433031 or length > file.get_length() - 8:
		push_error("街区索引校验失败 " + path)
		return false
	file.seek_end(-8-length)
	var parsed = JSON.parse_string(file.get_buffer(length).get_string_from_utf8())
	if not parsed is Dictionary:
		return false
	index = parsed
	return true

func read(key: String) -> PackedByteArray:
	if not index.has(key):
		return PackedByteArray()
	var info: Array = index[key]
	file.seek(int(info[0]))
	var bytes := file.get_buffer(int(info[1]))
	var out := bytes.decompress(int(info[2]), FileAccess.COMPRESSION_GZIP)
	if out.size() != int(info[2]):
		push_error("街区解压失败 " + filename + "  " + key)
	return out

static func decode_cell(data: PackedByteArray) -> Array:
	var batches := []
	var items := {}
	if data.size() < 8:
		return [batches,items]
	var offset := 4
	var surfaces := data.decode_u32(0)
	for i in surfaces:
		var material := data.decode_u32(offset)
		offset += 4
		var mesh_data := []
		mesh_data.resize(Mesh.ARRAY_MAX)
		for k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_COLOR,Mesh.ARRAY_INDEX]:
			var value = data.decode_var(offset, false)
			if value == null:
				push_error("无效的模型顶点 " + str(k))
				return [[],{}]
			mesh_data[k] = value
			# decode_var_size would deserialize the data a second time.
			match k:
				Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL: offset += 8 + value.size() * 12
				Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2: offset += 8 + value.size() * 8
				Mesh.ARRAY_COLOR: offset += 8 + value.size() * 16
				Mesh.ARRAY_INDEX: offset += 8 + value.size() * 4
		batches.append([material,mesh_data])
	var count := data.decode_u32(offset)
	offset += 4
	for j in count:
		var n := data.decode_u32(offset)
		offset += 4
		var name := data.slice(offset,offset+n).get_string_from_utf8()
		offset += n
		var item: PackedFloat32Array = data.decode_var(offset, false)
		items[name] = item
		offset += 8 + 4 * item.size()
	return [batches,items]

static func create_mesh(batches: Array, materials: Array) -> ArrayMesh:
	var out := ArrayMesh.new()
	for b in batches:
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,b[1])
		var mat_index := int(b[0])
		if mat_index >= 0 and mat_index < materials.size():
			out.surface_set_material(out.get_surface_count()-1,materials[mat_index])
	return out

static func multi_mesh(prefab: Mesh, transforms: PackedFloat32Array) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = prefab
	mm.instance_count = transforms.size() / 16
	mm.buffer = transforms
	return mm
