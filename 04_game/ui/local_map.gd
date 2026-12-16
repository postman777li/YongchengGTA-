extends Node2D
# The map is indexed separately from 3D streaming and collision, so dragging it
# around never moves the actual camera or loads an adjacent city into memory.
const Arc=preload("res://core/archive.gd")
const Terrain=preload("res://core/ground.gd")
const FONT=preload("res://assets/fonts/head.ttf")
const SHADER=preload("res://shaders/atlas.gdshader")
const EMPTY=Color("d5d4c7")
var src=Arc.new()
var prepared:=false
var frame:=0
var cells:Dictionary={}
var keys:=[]
var tags:=[]
var last_centre:=Vector2.INF
var layer:ShaderMaterial
var ui
var ring:=false
var position0:=Vector2.ZERO
var midpoint:=Vector2.ZERO
var half:=Vector2.ZERO
var scale0:=1.
var active:=false
var counter:=0
var used:=0
var to_read:=0
var size0:=Vector2.INF
var tile0:=Vector2i(-991,-999)
var tile1:=Vector2i(-991,-999)
func setup(parent0):
	ui=parent0
	show_behind_parent=true
	layer=ShaderMaterial.new()
	layer.shader=SHADER
	material=layer
	visible=false
	if FileAccess.file_exists("res://world/atlas_detail.yc"):prepared=src.open("res://world/atlas_detail.yc")

func _fill(key:String):
	if cells.has(key):
		cells[key][2]=frame
		return
	if not src.index.has(key):
		cells[key]=[null,[],frame]
		return
	var data:PackedByteArray=src.read(key)
	if data.size()<40:
		cells[key]=[null,[],frame]
		return
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	var at:=0
	for n in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_COLOR,Mesh.ARRAY_INDEX]:
		a[n]=data.decode_var(at,false)
		at+=data.decode_var_size(at,false)
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	var length:=data.decode_u32(at)
	var mark=[]
	if length>2:mark=JSON.parse_string(data.slice(at+4,at+4+length).get_string_from_utf8())
	cells[key]=[mesh,mark,frame]
	used+=1

func build_keys():
	var begin:=Terrain.index(position0-half/scale0)
	var end:=Terrain.index(position0+half/scale0)
	if begin==tile0 and end==tile1:return
	tile0=begin
	tile1=end
	keys=[]
	tags=[]
	for j in range(begin.y,end.y+1):
		for i in range(begin.x,end.x+1):
			var k:=str(i)+","+str(j)
			_fill(k)
			if cells[k][0]!=null:
				keys.append(k)
				tags.append_array(cells[k][1])
	if cells.size()>96:
		for k in cells.keys():
			if cells[k][2]<frame-1:cells.erase(k)

func step():
	var g=ui.game
	active=false
	if prepared and g.state=="play" and not ui.hidden_hud and g.store.config.map and g.nav.show_way:
		ring=true
		active=true
		position0=g.actor.p
		var r:float=127. if g.actor.active<0 else 198.+g.actor.current_speed*3.3
		if g.actor.swimming:r=77.
		scale0=103./r
		midpoint=Vector2(150.,ui.size.y-165.)
		half=Vector2(103.,103.)
	elif prepared and g.state=="map" and ui.zoom_level>=6:
		ring=false
		active=true
		var region:=Rect2(415.,0.,ui.size.x-415.,ui.size.y)
		position0=ui.origin
		midpoint=region.get_center()
		half=region.size*.5
		scale0=ui.ZOOM_LEVELS[ui.zoom_level]*minf(region.size.x/1150.,region.size.y/795.)
	if visible!=active and DisplayServer.get_name()!="headless":
		get_viewport().msaa_2d=Viewport.MSAA_4X if active else Viewport.MSAA_DISABLED
	visible=active
	if not active:return
	frame+=1
	layer.set_shader_parameter("design",ui.size)
	layer.set_shader_parameter("hub",midpoint)
	layer.set_shader_parameter("radius",103. if ring else .0)
	build_keys()
	queue_redraw()

func _draw():
	if not active:return
	draw_rect(Rect2(midpoint-half,half*2.),EMPTY)
	var inv:=midpoint-position0*scale0
	draw_set_transform(inv,.0,Vector2.ONE*scale0)
	for key in keys:draw_mesh(cells[key][0],null)
	draw_set_transform(Vector2.ZERO)
	if ring:return
	var painted:=[]
	for row in tags:
		var p:=Vector2(row[0],row[1])*scale0+inv
		if absf(p.x-midpoint.x)>half.x-41. or absf(p.y-midpoint.y)>half.y-86.:continue
		if row[4]<4. and scale0<1.44:continue
		var far:=true
		for loc in painted:
			if p.distance_squared_to(loc[0])< (45097. if loc[1]==row[2] else 5481.):
				far=false
				break
		if not far:continue
		painted.append([p,row[2]])
		var sz:=17 if row[4]>12. else 15
		var tone:=Color("817362") if row[4]<7. else Color("5d6868")
		draw_set_transform(p,row[3],Vector2.ONE)
		draw_string_outline(FONT,Vector2(-70.,5.),row[2],HORIZONTAL_ALIGNMENT_CENTER,140.,sz,5,Color("fcf9ef"))
		draw_string(FONT,Vector2(-70.,5.),row[2],HORIZONTAL_ALIGNMENT_CENTER,140.,sz,tone)
	draw_set_transform(Vector2.ZERO)

