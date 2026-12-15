extends RefCounted

# Place catalogue and free travel are independent of the fourteen historic
# journey IDs. Old saves still refer to the same tours and discoveries.
const Guide=preload("res://core/guide.gd")
const CATEGORIES=["全部","住宅","学校","商业","街道","更多"]
var ui
var g
var search:LineEdit
var entries:=[]
var selected:={}
var matches0:=[]
var category:=0
var start:=0
var cursor:=0
var count:=10
var id0:=-1
var edited:=false
var open:=false
var blocks:=[]
var streets:=[]
var face_cells:={}
var polygons:={}
var selected_area:=Rect2()
var marked:=Vector2.INF

func setup(parent,game):
	ui=parent
	g=game
	search=LineEdit.new()
	search.name="地点检索"
	search.visible=false
	search.placeholder_text="搜地点、路名、简称"
	search.clear_button_enabled=true
	search.max_length=48
	search.position=Vector2(34,99)
	search.size=Vector2(346,47)
	search.add_theme_font_override("font",ui.FACE)
	search.add_theme_font_size_override("font_size",19)
	search.add_theme_color_override("font_color",ui.IVORY)
	search.add_theme_color_override("caret_color",ui.GOLD)
	search.add_theme_color_override("font_placeholder_color",ui.WASH)
	search.add_theme_color_override("selection_color",Color("646054"))
	for key in ["normal","focus","read_only"]:
		var box:=StyleBoxFlat.new()
		box.bg_color=Color("272829")
		box.border_width_bottom=2
		box.border_color=ui.GOLD if key=="focus" else Color("555553")
		box.content_margin_left=12
		box.content_margin_right=10
		search.add_theme_stylebox_override(key,box)
	search.text_changed.connect(_filter)
	search.text_submitted.connect(_submit)
	ui.add_child(search)

func load_data():
	if not entries.is_empty():return
	for i in g.nav.points.size():
		var v:Dictionary=g.nav.points[i].duplicate()
		v.id=i
		v.cat="地标"
		entries.append(v)
	var file:="res://world/addresses.yc"
	if FileAccess.file_exists(file):
		var more=JSON.parse_string(FileAccess.get_file_as_string(file))
		if more is Array:
			for a in more:entries.append(a)
	for row in g.ground.guide.event:
		var q:=Vector2(row[1],row[2])
		var duplicate:=false
		for s in entries:
			if s.name==row[3] and Guide.loc(s.p).distance_to(q)<80.:
				duplicate=true
				break
		if not duplicate:entries.append({"name":row[3],"p":[q.x,q.y],"cat":"见闻","desc":row[4]})
	# Use the same named centreline geometry as street navigation, so
	# street text follows the bend at every zoom level.
	var seen:={}
	for cell in g.ground.guide.segments.values():
		for section in cell:
			if int(section[4])==0:continue
			var p:=Vector2(section[0],section[1])
			var q:=Vector2(section[2],section[3])
			if seen.has([p,q]):continue
			seen[[p,q]]=true
			if p.distance_squared_to(q)<60.:continue
			var idn:=int(section[4])
			var name0:String=g.ground.guide.names[idn]
			var direction:=p.direction_to(q)
			if direction.x<0.:direction=-direction
			var n:=maxi(1,ceili(p.distance_to(q)/72.))
			for j in n:
				streets.append([name0,p.lerp(q,(j+.5)/n),direction,p.distance_to(q)])
	streets.sort_custom(func(a,b):return a[3]>b[3])
	for item in entries:
		var contours:=[]
		for shape in item.get("shapes",[]):
			var centre:=Guide.loc(shape[0])
			var key:=Vector2i((centre/156.).floor())
			if not face_cells.has(key):face_cells[key]=[]
			if item.name!="创本天玺与云玺":face_cells[key].append([centre,item,shape[1],shape[2]])
			var polygon:=PackedVector2Array()
			for corner in shape[3]:polygon.append(Guide.loc(corner))
			contours.append([polygon,centre,shape[1]])
		if not contours.is_empty():polygons[item.name]=contours
		item.lookup=norm(item.name+" "+str(item.get("keys",""))+" "+item.get("short","")+" "+item.get("area","")+" "+item.cat)
		item.forms=[norm(item.name).trim_prefix("永城"),norm(item.get("short","")).trim_prefix("永城")]

static func norm(t:String)->String:
	return t.to_lower().replace(" ","").replace("·","").replace("永城市","永城").replace("一号","壹号").replace("1号","壹号")

func show_map():
	load_data()
	search.visible=true
	search.clear()
	search.release_focus()
	category=0
	open=true
	_filter("")
	choose(ui.sel,false)
	if g.nav.target==-2 and g.nav.ride_pin<0 and not g.from_title:
		set_pin(g.nav.point,g.nav.destination)

func hide_map():
	if not search:return
	search.release_focus()
	search.visible=false
	open=false

func _filter(value:String):
	var key:=norm(value)
	matches0=[]
	var exact_alias:=[]
	var prefixes:=[]
	var partial:=[]
	var local:=key.trim_prefix("永城")
	for i in entries.size():
		var s:Dictionary=entries[i]
		if category==5:
			if s.cat in CATEGORIES:continue
		elif category>0 and s.cat!=CATEGORIES[category]:continue
		if key=="" or norm(s.name)==key:matches0.append(i)
		elif not local.is_empty() and local in s.forms:exact_alias.append(i)
		elif norm(s.name).begins_with(key) or (not local.is_empty() and s.forms[0].begins_with(local)):prefixes.append(i)
		elif key in s.lookup or (not local.is_empty() and local in s.lookup):partial.append(i)
	matches0.append_array(exact_alias)
	matches0.append_array(prefixes)
	matches0.append_array(partial)
	cursor=0
	start=0
	if not matches0.is_empty():choose(matches0[0],false)
	else:
		id0=-1
		selected={}
		marked=Vector2.INF

func _submit(_value:String):
	if matches0.is_empty():
		ui.announce("没有匹配的地点，也可以直接点击地图")
		return
	search.release_focus()
	choose(matches0[cursor],true)

func intercept(e:InputEvent)->bool:
	if not open:return false
	if e is InputEventMouseButton and e.pressed:
		if search.get_rect().has_point(e.position):return true
		if search.has_focus():search.release_focus()
	if e is InputEventKey and e.pressed:
		if search.has_focus():
			if e.keycode==KEY_ESCAPE:
				search.release_focus()
				ui.get_viewport().set_input_as_handled()
			return true
		if e.keycode==KEY_SLASH or (e.keycode==KEY_F and e.ctrl_pressed):
			search.grab_focus()
			search.select_all()
			ui.get_viewport().set_input_as_handled()
			return true
	return false

func choose(i:int,pan:=true):
	if i<0 or i>=entries.size():return
	id0=i
	selected=entries[i]
	marked=Guide.loc(selected.p)
	if selected.has("id"):
		ui.sel=selected.id
		g.nav.chosen=selected.id
		marked=Vector2.INF
	if pan:
		ui.origin=Guide.loc(selected.p)
		ui.zoom_level=maxi(ui.zoom_level,5)
	var j:=matches0.find(i)
	if j>=0:
		cursor=j
		start=clampi(start,maxi(0,cursor-count+1),cursor)

func step(by:int):
	if matches0.is_empty():return
	cursor=posmod(cursor+by,matches0.size())
	choose(matches0[cursor])

func scroll(by:int):
	start=clampi(start+by,0,maxi(0,matches0.size()-count))

func set_pin(p:Vector2,title:=""):
	selected={}
	marked=Vector2.INF
	if not p.is_finite():return
	var v:Vector2=g.nav.walking.landing(p,g.actor,g.nav)
	if not v.is_finite():
		ui.announce("已超出可探索范围，请点选城区或联络路")
		return
	id0=-1
	marked=v
	var name0:String=g.nav.road(v) if title=="" else title
	if name0=="":name0=Guide.where(v)+"自选位置"
	var gap:=v.distance_to(p)
	var note:="已避开水面或障碍，落点调整了 %d 米。"%roundi(gap) if gap>1.5 else "已选中地图位置。可以直接到达，也可以沿路线前往。"
	selected={"name":name0,"cat":"标记","p":[v.x,v.y],"desc":note,"yaw":rad_to_deg(g.actor.view)}
	if title!="":return
	# Preserve the player's exact request even when an object is recognised.
	# A pin lands on the nearest free patch, never at the default tour spawn.
	for name1 in polygons:
		for part in polygons[name1]:
			var centre:Vector2=part[1]
			if p.distance_squared_to(centre)>47000.:continue
			if not Geometry2D.is_point_in_polygon(p,part[0]):continue
			selected.name=name1
			selected.levels=str(int(part[2]))
			selected.desc="已选中楼体，按轮廓边缘寻找附近可站立的位置。"
			if gap>1.5:
				selected.desc="选中楼体，落在附近的空地。已调整 %d 米。"%roundi(gap)
				selected.yaw=rad_to_deg(atan2(p.x-v.x,v.y-p.y))
			return

func click(p:Vector2,nav_now:=false):
	set_pin(p)
	if nav_now and not g.from_title and not selected.is_empty() and marked.is_finite() and marked.distance_to(p)<1101.:
		navigate(false)
		ui.announce("路线已设置    M 返回街头    F 直接到达")

func navigate(close:=true):
	g.outings.cancel()
	g.pilot.active=false
	g.nav.attach_pin(marked,g.actor.p,selected.name,-1,g.actor.active>=0)
	g.nav.show_way=true
	if close:
		g.enter_state("play")
		ui.announce("前往   "+selected.name)

func action(key:String)->bool:
	if key.begins_with("cat_"):
		category=int(key.trim_prefix("cat_"))
		_filter(search.text)
		return true
	if key.begins_with("poi_"):
		choose(int(key.trim_prefix("poi_")))
		return true
	if key.begins_with("spot"):
		choose(int(key.trim_prefix("spot")))
		return true
	if key=="map_prev" or key=="map_next":
		scroll(count*(-1 if key=="map_prev" else 1))
		return true
	if key=="map_centre":
		click(ui.origin)
		return true
	if key not in ["travel","navigate"]:return false
	if selected.is_empty():
		ui.announce("请选择地点或点击地图")
		return true
	if selected.has("id"):return false
	if key=="navigate" and not g.from_title:
		navigate()
		return true
	var dest:Vector2=g.nav.walking.landing(marked,g.actor,g.nav)
	if dest.is_finite():
		var heading:=float(selected.get("yaw",0))
		var pitch:float={"住宅":-.096,"医疗":-.114,"学校":-.113,"商业":-.188,"地标":-.063,"路口":-.024}.get(selected.cat,.063)
		match selected.name:
			"观湖壹号","永城市第一高级中学","幸福里三期":
				# Keep the lower sign clear of the near shoulder on arrival.
				heading-=4.42*g.actor.shoulder_side
				pitch=-.057
			"城市之星":pitch=-.354
			"金博大购物广场":pitch=-.455
		g.begin_play(-1,false,dest,deg_to_rad(heading),selected.name)
		g.actor.tilt=float(selected.get("tilt",pitch))
	else:ui.announce("此处暂时无法落脚，请选择邻近街道")
	return true

func street_labels():
	if ui.zoom_level<4:return
	var inset:Rect2=ui.maprect.grow(-65.)
	var near:={}
	var running:=[]
	var sz:=16 if ui.zoom_level<7 else 18
	for piece in streets:
		var world:Vector2=piece[1]
		if absf(world.x-ui.origin.x)>inset.size.x*.54/ui.map_scale() or absf(world.y-ui.origin.y)>inset.size.y*.54/ui.map_scale():continue
		var p:Vector2=ui.pin(world)
		if not inset.has_point(p):continue
		var name0:String=piece[0]
		var positions:Array=near.get(name0,[])
		var close:=false
		for pt in positions:
			if p.distance_squared_to(pt)<119025.:
				close=true
				break
		if close:continue
		var u:Vector2=piece[2]
		var ext:=u.abs()*(name0.length()*sz+6.)+Vector2(22.,21.)
		var r:=Rect2(p-ext*.5,ext)
		var busy:=false
		for item in blocks:
			if item.intersects(r):
				busy=true
				break
		if busy:continue
		for item in running:
			if item.intersects(r):
				busy=true
				break
		if busy:continue
		running.append(r.grow(29.))
		positions.append(p)
		near[name0]=positions
		ui.draw_set_transform(p,u.angle(),Vector2.ONE)
		var at:=Vector2(-.5*ui.text_width(name0,sz,ui.font_bold),sz*.316)
		ui.draw_string_outline(ui.font_bold,at,name0,0,-1.,sz,4,Color("f7f5ef"))
		ui.draw_string(ui.font_bold,at,name0,0,-1.,sz,Color("655e55"))
		ui.draw_set_transform(Vector2.ZERO)

func highlight_buildings():
	if selected.is_empty() or ui.zoom_level<5 or not polygons.has(selected.name):return
	var scale:float=ui.map_scale()
	var mask:Rect2=ui.maprect.grow(-.5)
	var drawn:=[]
	var draw_floors:bool=ui.zoom_level>=8
	for row in polygons[selected.name]:
		var point:Vector2=ui.pin(row[1])
		if not mask.grow(150.*scale).has_point(point):continue
		var contour:=PackedVector2Array()
		var clip:=false
		for p in row[0]:
			var pt:Vector2=ui.pin(p)
			if not mask.has_point(pt):clip=true
			contour.append(pt)
		if clip:continue
		if Geometry2D.triangulate_polygon(contour).is_empty():continue
		ui.draw_colored_polygon(contour,Color(.89,.541,.124,.395))
		contour.append(contour[0])
		ui.draw_polyline(contour,Color("ac6b22"),1.44,true)
		if not draw_floors:continue
		var bounds:=Rect2(point-Vector2(16.,11.),Vector2(32.,22.))
		if not mask.encloses(bounds):continue
		var skip:=false
		for rect in drawn:
			if rect.intersects(bounds):
				skip=true
				break
		if skip:continue
		drawn.append(bounds)
		blocks.append(bounds.grow(2.))
		ui.txt("%d层"%int(row[2]),bounds.position.x,point.y+4.,13,Color("533615"),32.,1,ui.font_bold)

func map_labels():
	blocks=[]
	selected_area=Rect2()
	var corners:Rect2=ui.maprect
	highlight_buildings()
	blocks.append(Rect2(corners.position,Vector2(584.,89.)))
	blocks.append(Rect2(corners.end-Vector2(113.,corners.size.y),Vector2(113.,corners.size.y)))
	blocks.append(Rect2(corners.position.x,corners.end.y-52.,corners.size.x,52.))
	if not g.from_title:blocks.append(Rect2(corners.position.x,corners.end.y-121.,497.,71.))
	if marked.is_finite():
		var anchor:Vector2=ui.pin(marked)
		if corners.grow(-10.).has_point(anchor):
			var span:float=ui.text_width(selected.name,18)+38.
			selected_area=Rect2(clampf(anchor.x-span*.5,corners.position.x+10.,ui.size.x-span-10.),maxf(anchor.y-53.,6.),span,35.)
			blocks.append(selected_area.grow(5.))
			blocks.append(Rect2(anchor-Vector2(9.,27.),Vector2(18.,37.)))
	for item in g.nav.points:
		var p:Vector2=ui.pin(Guide.loc(item.p))
		if corners.has_point(p):blocks.append(Rect2(p-Vector2(15.,15.),Vector2(32.,32.)))
	var z:int=ui.zoom_level
	if z>=3:
		var limit:int=2 if z<4 else (1 if z<6 else 0)
		for level in [2,1,0]:
			if level<limit:break
			for i in range(g.nav.points.size(),entries.size()):
				var it:Dictionary=entries[i]
				if it.cat in ["街道","见闻"] or it.get("rank",0)!=level or id0==i:continue
				var p:Vector2=ui.pin(Guide.loc(it.p))
				if not ui.maprect.grow(-36.).has_point(p):continue
				var name0:String=it.get("short",it.name)
				var w:float=ui.text_width(name0,17,ui.font_bold)+29.
				var r:=Rect2(p.x-7.,p.y-15.,w,30.)
				if not ui.maprect.encloses(r):continue
				var ok:=true
				for prev in blocks:
					if prev.intersects(r):
						ok=false
						break
				if not ok:continue
				blocks.append(r.grow(6.))
				var active:bool=ui.track("poi_"+str(i),r,false)
				ui.rect(r,ui.GOLD if active else Color(1.,1.,.987,.87),2)
				var c:Color={"学校":Color("336986"),"商业":Color("aa4d2a"),"住宅":Color("46664d")}.get(it.cat,ui.INK)
				ui.draw_circle(p+Vector2(4.,0.),4.,c)
				ui.bold(name0,p.x+15.,p.y+6.,17,ui.INK)
	street_labels()
	if not selected_area.has_area():return
	var loc:Vector2=ui.pin(marked)
	if not ui.maprect.grow(-10.).has_point(loc):return
	var c:=Color("141517")
	ui.draw_line(loc,loc-Vector2(0,28),c,3.,true)
	ui.draw_circle(loc,6.,c)
	ui.draw_circle(loc,3.,ui.GOLD)
	ui.draw_rect(selected_area,c)
	ui.txt(selected.name,selected_area.position.x+18.,selected_area.position.y+24.,18,ui.GOLD)

func panel():
	var h:float=ui.size.y
	ui.draw_rect(Rect2(.0,.0,415.,h),ui.DARK)
	ui.wash(Rect2(415.,0.,35.,h),Color(0.,0.,0.,.25),ui.CLEAR)
	ui.bold("城市地图",32.,66.,34,ui.IVORY)
	ui.txt("足迹   %02d  /  %02d"%[g.nav.visits.size(),g.nav.points.size()],214.,64.,16,ui.GOLD,165.,HORIZONTAL_ALIGNMENT_RIGHT)
	for i in CATEGORIES.size():
		var r:=Rect2(31.+i*59.,157.,54.,36.)
		var hover:bool=ui.track("cat_"+str(i),r,false)
		var on:=category==i
		ui.txt(CATEGORIES[i],r.position.x,182.,17,ui.GOLD if on or hover else ui.WASH,54.,HORIZONTAL_ALIGNMENT_CENTER)
		if on:ui.draw_rect(Rect2(r.position.x+8.,193.,38.,2.),ui.GOLD)
	count=clampi(floori((h-478.)/43.),6,21)
	for j in range(start,mini(matches0.size(),start+count)):
		var i:int=matches0[j]
		var s:Dictionary=entries[i]
		var r:=Rect2(24.,211.+(j-start)*43.,367.,41.)
		var active:bool=ui.track("poi_"+str(i),r,false)
		var on:=i==id0
		var yy:=r.position.y+28.
		var cc:Color=ui.INK if on else ui.PAPER
		if on or active:ui.draw_rect(r,ui.IVORY if on else Color("38393c"))
		if on:ui.draw_rect(Rect2(r.position,Vector2(4.,41.)),ui.GOLD)
		ui.txt(s.cat,37.,yy-1.,15,Color("626260") if on else ui.WASH)
		ui.txt(s.name,88.,yy,18,cc,254.,HORIZONTAL_ALIGNMENT_LEFT,ui.font_bold if on else ui.FACE)
		if s.has("id") and s.id in g.nav.visits:ui.draw_circle(Vector2(369.,yy-7.),3.,ui.GOLD)
	if matches0.is_empty():ui.txt("没有匹配地点，可直接在地图上选点",35.,258.,17,ui.WASH)
	ui.txt("%d – %d   /   %d"%[mini(matches0.size(),start+1),mini(matches0.size(),start+count),matches0.size()],34.,h-239.,16,ui.WASH)
	for j in 2:
		var r:=Rect2(239.+j*76.,h-266.,69.,38.)
		var hover:bool=ui.track("map_prev" if j==0 else "map_next",r,false)
		ui.txt("上一页" if j==0 else "下一页",r.position.x+9.,h-239.,16,ui.GOLD if hover else ui.PAPER)
	ui.draw_line(Vector2(34.,h-216.),Vector2(380.,h-216.),Color(ui.WASH,.38))
	if not selected.is_empty():
		var floors:String=selected.get("levels","")
		var name_size:=20 if selected.name.length()>10 else 22
		ui.bold(selected.name,34.,h-176.,name_size,ui.GOLD,340.)
		if floors!="" and ui.text_width(selected.name,name_size,ui.font_bold)<238.:
			ui.txt("约 "+floors+" 层",259.,h-176.,16,ui.WASH,120.,2)
		var dist:=Guide.meters(g.actor.p.distance_to(Guide.loc(selected.p)))
		var text:String=selected.get("desc","")
		if text.length()>36:text=text.left(35)+"…"
		text=text.trim_suffix("。")
		ui.lines(("" if g.from_title else dist+"   ")+text,34.,h-142.,346.,16,ui.WASH,23.)
	if g.from_title:ui.button("travel","从这里出发     F",Rect2(32.,h-85.,348.,53.),true,false,20)
	else:
		ui.button("navigate","导航   回车",Rect2(32.,h-85.,163.,53.),false,false,19)
		ui.button("travel","直接到达   F",Rect2(208.,h-85.,172.,53.),true,false,19)
