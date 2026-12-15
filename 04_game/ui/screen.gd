class_name TownUI
extends Control

# Runtime-drawn, vector interface. All positions use a 1600 × 900 design area,
# with the edges expanded on wider and taller displays.
const FACE:Font=preload("res://assets/fonts/text.ttf")
const BRUSH:Font=preload("res://assets/fonts/ink.ttf")
const CHART:Texture2D=preload("res://assets/chart.png")
const LocalMap=preload("res://ui/local_map.gd")
var detail_atlas=LocalMap.new()
const Book=preload("res://ui/book.gd")
var book=Book.new()
const Ground=preload("res://core/ground.gd")
const Route=preload("res://core/guide.gd")
const PAPER=Color("f5efd9")
const GOLD=Color("ecc98e")
const IVORY=Color("fffaf0")
const WASH=Color("b7c5ba")
const RED=Color("d45034")
const DARK=Color("14272a")
const LIGHT=Color("abc7b1")
const WATER=Color("247777")
const TEAL=Color("275655")
const CLEAR=Color(0,0,0,0)
const INK=Color("0c2022")
const CHART_CORNER=Vector2(-6656.,-5888.)
const RATIO=4096./14336.
const MINI_SIZE=112.
const ZOOM_LEVELS:=[.067,.091,.139,.21,.32,.49,.73,1.08,1.62,2.43,3.67,5.41]
const COMMANDS=[
	["W A S D","移动 / 驾驶"],["鼠标 / 滚轮","环顾 / 视距"],["Shift","奔跑 / 车辆加速"],["空格","跳跃 / 制动"],["F","上下车"],["C","切换视角"],
	["M","地图与快速到达"],["G","隐藏或显示指引"],["N","白天 / 傍晚"],["R","脱困 / 回岸"],["P","自由拍照"],["F5","保存进度"],
	["1 / 2","调来摩托 / 轿车"],["Q","鸣笛 / 查看介绍"],["Tab","按住回看"],["T","推荐路线辅助驾驶"],["H","界面开关"],["Esc","暂停 / 返回"],["B","手记 / 活动 / 相册"],["J","车辆定速巡航"],["F11","切换全屏"]]
var game
var boxes:=[]
var focus:=0
var hot:=""
var active_list:=[]
var elapsed:=.0
var hovered:=false
var pointer:=Vector2.INF
var flash:=""
var flash_time:=.0
var label:=""
var label_sub:=""
var label_time:=.0
var title_clock:=.0
var state_clock:=.0
var origin:=Vector2.ZERO
var zoom_level:=0
var sel:=0
var mapdrag:=false
var marks_enabled:=true
var tag_line:=""
var tag_pos:=Vector2.ZERO
var dragpoint:=Vector2.ZERO
var draglength:=.0
var maprect:=Rect2()
var minigeom:=Rect2()
var detail_line:=""
var text_scale:=1.
var hidden_hud:=false
var resize_timer:=.0
var _cache:={}
var _keybind:={}
var _tiny_style:StyleBoxFlat
var _hint_index:=0
var _loc_update:=.0
var _landmark:=""
var _zone:=""
var _nearby:=""
var _car_near:=-1
var _place_near:=-1
var _header:=""
var _road:=""
var _help=""
var _card_label:=""
var show_stamp:=false
var quick_map:=false
var panel_fade:=.0
var font_regular:Font=FACE
var font_bold:Font=preload("res://assets/fonts/head.ttf")
var show_about:=false
var saved_anim:=.0

func setup(root):
	game=root
	book.setup(self,root)
	add_child(detail_atlas)
	detail_atlas.setup(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

	resized.connect(refresh)
	refresh()

func announce(text:String):
	flash=text
	flash_time=3.41

func location(title:String,sub:=""):
	label=title
	label_sub=sub
	label_time=4.2

func refresh():
	hot=""
	focus=0
	active_list=[]
	boxes=[]
	state_clock=.0
	hovered=false
	mapdrag=false
	show_about=false
	queue_redraw()

func tick(dt:float):
	detail_atlas.step()
	elapsed+=dt
	state_clock+=dt
	if game.state=="title":title_clock+=dt
	flash_time=maxf(.0,flash_time-dt)
	saved_anim=maxf(.0,saved_anim-dt)
	if game.state=="play":
		label_time=maxf(.0,label_time-dt)
		_loc_update-=dt
		if _loc_update<=.0:
			_loc_update=.116
			var actor=game.actor
			var nav=game.nav
			_place_near=game.event_id
			_car_near=actor.closest()
			_road=nav.active_road
			_nearby=nav.points[nav.near].name if nav.near>=0 else ""
			if _road.is_empty():_road=_nearby
			if _road.is_empty():_road="街巷" if nav.region!="联络路" else "湖畔"
	queue_redraw()

func go_map():
	var nav=game.nav
	sel=nav.chosen
	if nav.target>=0:sel=nav.target
	elif nav.near>=0:sel=nav.near
	origin=Vector2(730.,-612.)
	zoom_level=0
	draglength=.0
	quick_map=false

func find_action(point:Vector2)->String:
	for i in range(boxes.size()-1,-1,-1):
		if boxes[i][0].has_point(point):return boxes[i][1]
	return ""

func move_pointer(pos:Vector2):
	pointer=pos
	hovered=true
	if mapdrag:
		var delta:=pos-dragpoint
		draglength+=delta.length()
		origin-=delta/map_scale()
		origin=origin.clamp(Vector2(-6010.,-5540.),Vector2(7592.,4150.))
		dragpoint=pos
		hot=""
		return
	hot=find_action(pos)
	var index:=active_list.find(hot)
	if index>=0:focus=index
	Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if hot!="" else (Input.CURSOR_CROSS if game.state=="map" and maprect.has_point(pos) else Input.CURSOR_ARROW))

func receive(e:InputEvent)->String:
	if e is InputEventMouseMotion:
		move_pointer(e.position)
	if e is InputEventMouseButton:
		var pos:Vector2=e.position
		move_pointer(pos)
		if not e.pressed:
			if e.button_index==MOUSE_BUTTON_LEFT:mapdrag=false
			return ""
		if game.state=="journal" and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			book.move(-1 if e.button_index==MOUSE_BUTTON_WHEEL_UP else 1)
			return ""
		if game.state=="map" and maprect.has_point(pos):
			if e.button_index==MOUSE_BUTTON_WHEEL_UP or e.button_index==MOUSE_BUTTON_WHEEL_DOWN:
				zoom_map(1 if e.button_index==MOUSE_BUTTON_WHEEL_UP else -1,pos)
				return ""
			if e.button_index==MOUSE_BUTTON_RIGHT:
				var p:=world_at(pos)
				if not game.actor.valid_position(p) or game.ground.terrain_code(p)==6:
					announce("请在已建城区或联络路内设置标记")
				else:
					game.outings.cancel()
					game.pilot.active=false
					game.nav.attach_pin(p,game.actor.p,"自选位置",-1,game.actor.active>=0)
					game.nav.show_way=true
					announce("已标记目的地，按 M 返回")
				return ""
			if e.button_index==MOUSE_BUTTON_LEFT and hot=="":
				mapdrag=true
				draglength=0.
				dragpoint=pos
				return ""
		if e.button_index==MOUSE_BUTTON_LEFT:return hot
	if e is InputEventKey and e.pressed and not e.echo:
		var key:=int(e.keycode)
		if game.state=="journal" and book.key(key):return ""
		if key in [KEY_DOWN,KEY_UP,KEY_S,KEY_W,KEY_TAB]:
			var n:=1 if key in [KEY_DOWN,KEY_S,KEY_TAB] else -1
			if game.state=="map":
				sel=posmod(sel+n,game.nav.points.size())
				return "spot"+str(sel)
			if active_list.size():
				focus=posmod(focus+n,active_list.size())
				hot=active_list[focus]
				hovered=false
			return ""
		if game.state=="map":
			match key:
				KEY_EQUAL,KEY_PLUS,KEY_KP_ADD:return "map_zoom_in"
				KEY_MINUS,KEY_KP_SUBTRACT:return "map_zoom_out"
				KEY_F:return "travel"
				KEY_ENTER,KEY_SPACE,KEY_KP_ENTER:return "navigate"
				KEY_HOME:return "all"
				KEY_Q:return "marks"
				KEY_BACKSPACE,KEY_DELETE:return "cancelnav"
		if (key==KEY_RIGHT or key==KEY_LEFT) and game.state=="settings" and active_list.size():
			return active_list[focus]+("_prev" if key==KEY_LEFT else "")
		if key in [KEY_ENTER,KEY_SPACE,KEY_KP_ENTER]:
			if active_list.size()>0:return active_list[clampi(focus,0,active_list.size()-1)]
	return ""

func map_scale()->float:
	return ZOOM_LEVELS[zoom_level]*minf(maprect.size.x/1150.,maprect.size.y/795.)

func world_at(v:Vector2)->Vector2:
	return origin+(v-maprect.get_center())/map_scale()

func zoom_map(step:int,pos:Vector2):
	var q:=world_at(pos)
	zoom_level=clampi(zoom_level+step,0,ZOOM_LEVELS.size()-1)
	origin+=q-world_at(pos)
	origin=origin.clamp(Vector2(-6010.,-5540.),Vector2(7592.,4150.))

func pin(q:Vector2)->Vector2:
	return maprect.get_center()+(q-origin)*map_scale()

func map_action(key:String)->bool:
	if key.begins_with("note_") and not game.from_title:
		var index:=clampi(int(key.trim_prefix("note_")),0,game.ground.guide.event.size()-1)
		var it:Array=game.ground.guide.event[index]
		game.outings.cancel()
		game.pilot.active=false
		game.nav.show_way=true
		game.nav.attach_pin(Vector2(it[1],it[2]),game.actor.p,it[3],-1,game.actor.active>=0)
		hidden_hud=false
		game.enter_state("play")
		announce("已标出「"+str(it[3])+"」，走近后按 Q 记下见闻")
		return true
	if key=="marks":
		if game.from_title:return true
		if zoom_level<7:
			if zoom_level<4:origin=game.actor.p
			zoom_level=8
			marks_enabled=true
		else:marks_enabled=not marks_enabled
		return true
	if key.begins_with("spot"):
		sel=clampi(int(key.trim_prefix("spot")),0,game.nav.points.size()-1)
		game.nav.chosen=sel
		origin=Route.loc(game.nav.points[sel].p)
		if zoom_level<4:zoom_level=4
		return true
	match key:
		"map_zoom_in":zoom_map(1,maprect.get_center())
		"map_zoom_out":zoom_map(-1,maprect.get_center())
		"home":
			origin=game.actor.p
			zoom_level=6
		"all":
			origin=Vector2(730.,-612.)
			zoom_level=0
		"cancelnav":game.nav.cancel()
		"bike","auto":
			var i:=1 if key=="auto" else 0
			if game.actor.active==i:announce("已经在车上")
			else:
				var v=game.actor.rides[i]
				origin=v.p
				zoom_level=6
				game.pilot.active=false
				game.nav.show_way=true
				game.nav.attach_pin(v.p,game.actor.p,"轿车" if i==1 else "摩托",i,game.actor.active>=0)
				announce("停车位置已标在地图上")
		_:return false
	return true

func _draw():
	if not game:return
	boxes=[]
	active_list=[]
	match game.state:
		"startup","traveling":loading()
		"title":title()
		"play":
			if not hidden_hud:heads()
		"pause":pause()
		"settings":settings()
		"map":atlas()
		"photo":
			if not game.shutter:photograph()
		"help":help_page()
		"about":about()
		"journal":book.draw()
		"error":
			draw_rect(Rect2(Vector2.ZERO,size),DARK)
			txt("未找到完整的城区资源",100,212,44,IVORY)
			txt("请重新解压整个文件夹，保留 EXE 和同名 PCK 文件。",102,296,26,WASH)
			button("quit","退出",Rect2(105,364,230,56),true)
	if flash_time>.0 and not game.shutter and game.state in ["play","photo","map","settings","pause"]:
		toast()
	if game.black>.001:draw_rect(Rect2(Vector2.ZERO,size),Color(.021,.043,.047,game.black))

func txt(s:String,x:float,y:float,sz:=21,col:=PAPER,w:float=-1.,align:=HORIZONTAL_ALIGNMENT_LEFT,font:Font=FACE,shade:=false):
	if font==FACE:font=font_regular
	var at:=Vector2(roundf(x),roundf(y))
	if shade:draw_string_outline(font,at,s,align,w,sz,4,Color(0.,.055,.051,.57))
	draw_string(font,at,s,align,w,sz,col)

func bold(s:String,x:float,y:float,sz:=21,col:=PAPER,w:float=-1.,align:=HORIZONTAL_ALIGNMENT_LEFT):
	txt(s,x,y,sz,col,w,align,font_bold)

func text_width(s:String,sz:=20,font:Font=FACE)->float:
	if font==FACE:font=font_regular
	return font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1.,sz).x

func lines(s:String,x:float,y:float,width:float,sz:=20,col:=WASH,spacing:=30.)->float:
	var current:=""
	for c in s:
		if c=="\n" or text_width(current+c,sz)>width:
			txt(current,x,y,sz,col)
			y+=spacing
			current=""
		if c!="\n":current+=c
	if current!="":txt(current,x,y,sz,col)
	return y

func rect(r:Rect2,col:Color,radius:=4,border:=CLEAR,width:=1):
	if radius<1 and border==CLEAR:
		draw_rect(r,col)
		return
	var key:=col.to_html()+"_"+str(radius)+"_"+border.to_html()+"_"+str(width)
	if not _cache.has(key):
		var s:=StyleBoxFlat.new()
		s.bg_color=col
		s.set_corner_radius_all(radius)
		s.anti_aliasing=true
		if border!=CLEAR:
			s.set_border_width_all(width)
			s.border_color=border
		_cache[key]=s
	draw_style_box(_cache[key],r)

func wash(r:Rect2,a:Color,b:Color,vertical:=false):
	var p:=r.position
	var e:=r.end
	draw_polygon(PackedVector2Array([p,Vector2(e.x,p.y),e,Vector2(p.x,e.y)]),PackedColorArray([a,a if vertical else b,b,b if vertical else a]))

func track(id:String,r:Rect2,key:=true)->bool:
	boxes.append([r,id])
	if key:active_list.append(id)
	if hovered and hot!="":return hot==id
	return key and active_list.size()-1==focus

func button(id:String,title0:String,r:Rect2,emphasis:=false,key:=true,sz:=21):
	var over:=track(id,r,key)
	var bg:=RED if emphasis else Color("264144")
	var fg:=IVORY
	if over:
		bg=PAPER
		fg=INK
	rect(r,bg,5)
	txt(title0,r.position.x,r.get_center().y+sz*.355,sz,fg,r.size.x,HORIZONTAL_ALIGNMENT_CENTER,font_bold)

func keycap(s:String,p:Vector2,width:=36.,tone:=PAPER):
	rect(Rect2(p,Vector2(width,29.)),Color(1.,1.,1.,.082),5,Color(tone,.52))
	txt(s,p.x,p.y+21,17,tone,width,HORIZONTAL_ALIGNMENT_CENTER,font_bold)

func logo(p:Vector2,k:=1.,alpha:=1.):
	# A signet cut into two vertical cells.
	var r:=Rect2(p,Vector2(39.,74.)*k)
	rect(r,Color(RED,alpha),5)
	draw_rect(r.grow(-3.6*k),Color(IVORY,alpha*.72),false,1.12*k)
	for j in 2:txt("双" if j==0 else "城",p.x,p.y+(31.+j*30.)*k,roundi(26*k),Color(IVORY,alpha),r.size.x,HORIZONTAL_ALIGNMENT_CENTER,BRUSH)

func salt(p:Vector2,w:float,col:Color=GOLD):
	draw_line(p,p+Vector2(w,.0),Color(col,.48),1.3)
	draw_colored_polygon(PackedVector2Array([p+Vector2(-4.,.0),p+Vector2(.0,-4.),p+Vector2(4.,.0),p+Vector2(.0,4.)]),col)

func toast():
	var a:=minf(1.,flash_time*3.)
	var w:=text_width(flash,20)+65.
	var y:=size.y-149.-a*8.
	if game.state=="play" and game.actor.active>=0:y=size.y-220.-a*8.
	if game.state=="settings":y=14.-a*8.
	if game.state=="map":y=107.-a*8.
	rect(Rect2((size.x-w)*.5,y,w,48.),Color(.037,.086,.096,.91*a),8)
	txt(flash,0.,y+31.,20,Color(PAPER,a),size.x,HORIZONTAL_ALIGNMENT_CENTER)

func loading():
	draw_rect(Rect2(Vector2.ZERO,size),INK)
	var mid:=size*.5
	txt("永城",mid.x-113.,mid.y-21.,97,PAPER,190.,HORIZONTAL_ALIGNMENT_CENTER,BRUSH)
	logo(mid+Vector2(87.,-83.),.79)
	var loading_text:="沿着沱河，回到熟悉的街口"
	if game.state=="traveling":
		loading_text="正在前往  "+game.nav.points[sel].name
	var p:=clampf(game.percent,.0,1.)
	rect(Rect2(mid+Vector2(-189.,67.),Vector2(378.,3.)),Color("35494a"),1)
	rect(Rect2(mid+Vector2(-189.,67.),Vector2(maxf(p*378.,1.),3.)),GOLD,1)
	txt(loading_text,0,mid.y+31.,19,WASH,size.x,HORIZONTAL_ALIGNMENT_CENTER)
	txt("%02d   /   100"%roundi(100.*p),0.,mid.y+109.,16,GOLD,size.x,HORIZONTAL_ALIGNMENT_CENTER)
	txt("河南  ·  永城       /       离线漫游",0.,size.y-62.,17,WASH,size.x,HORIZONTAL_ALIGNMENT_CENTER)

func title():
	var w:=size.x
	var h:=size.y
	var x:=maxf(95.,size.x*.069)
	var y:=h*.5-287.
	var saved:bool=not game.store.snapshot.is_empty()
	wash(Rect2(.0,.0,w*.74,h),Color(.017,.056,.058,.936),Color(.012,.05,.043,.0))
	wash(Rect2(.0,h*.652,w,h*.348),CLEAR,Color(.0,.019,.022,.7),true)
	txt("河 南     /     豫 东",x+7,y+1.,19,GOLD)
	salt(Vector2(x+177.,y-6.),123.)
	txt("永城",x-10.,y+151.,158,IVORY,-1.,0,BRUSH)
	logo(Vector2(x+315.,y+48.),.89)
	bold("老 城    与    新 城",x+6,y+216.,33,PAPER)
	txt("Y O N G C H E N G     /     T W I N   T O W N S",x+8,y+253.,15,Color("c7c8b2"))
	var list=[["start","继续漫游" if saved else "开始漫游",""],["choose","选择起点",""],["settings","游戏设置",""],["about","制作与资料",""],["quit","退出游戏",""]]
	var base_y:=y+314.
	for i in list.size():
		var it:Array=list[i]
		var row:=Rect2(x+3.,base_y+i*58.,353.,49.)
		var is_hot:=track(it[0],row)
		if is_hot or i==0:
			wash(row,Color(.88,.83,.71,.94) if is_hot else Color(.064,.144,.139,.61),Color(.88,.83,.71,.0) if is_hot else CLEAR)
			draw_rect(Rect2(row.position,Vector2(4.,49.)),RED if is_hot else GOLD)
		var c:=DARK if is_hot else (PAPER if i<2 else Color("c3cabe"))
		bold(it[1],x+(29. if is_hot else 20.),row.position.y+34,24 if i==0 else 21,c)
		if is_hot:
			var mid:=Vector2(x+205.+3.*sin(elapsed*2.),row.position.y+25.)
			draw_line(mid-Vector2(17.,0.),mid,c,1.6,true)
			draw_line(mid-Vector2(6.,6.),mid,c,1.6,true)
			draw_line(mid+Vector2(-6.,6.),mid,c,1.6,true)
	if saved:txt("上次漫游    "+game.store.stamp,x+6.,base_y+329.,17,Color("d0c6ac"))
	txt("单机漫游        "+str(ProjectSettings.get_setting("application/config/version")),x+6.,h-52.,16,Color("b8bda9"))
	txt(game.title_caption,0.,h-76.,24,PAPER,w-93.,HORIZONTAL_ALIGNMENT_RIGHT,BRUSH,true)
	txt("游戏内实景     /     部分街景为估算复原",0.,h-45.,15,Color("d1d1c3"),w-93.,HORIZONTAL_ALIGNMENT_RIGHT,FACE,true)

func pause():
	var x:=maxf(103.,size.x*.075)
	var y:=size.y*.5-299.
	draw_rect(Rect2(Vector2.ZERO,size),Color(.02,.052,.061,.42))
	wash(Rect2(0.,0.,size.x*.61,size.y),Color(.02,.067,.077,.94),CLEAR)
	txt("稍作停留",x-4.,y+64.,66,PAPER,-1.,0,BRUSH)
	txt(game.nav.region+"     /     "+_road,x+2.,y+112.,23,GOLD)
	salt(Vector2(x+3.,y+141.),355.,Color(WASH,.55))
	var entries=[["resume","继续漫游"],["map","双城地图"],["journal","街巷手记     B"],["photo","进入拍照"],["settings","游戏设置"],["help","操作说明"],["save","保存进度"],["title","保存并回到标题"],["quit","保存并退出"]]
	for i in entries.size():
		var r:=Rect2(x,y+168.+i*51.5,336.,47.)
		var on:=track(entries[i][0],r)
		if on:
			rect(r,PAPER,4)
			draw_rect(Rect2(r.position,Vector2(4.,48.)),RED)
		bold(entries[i][1],x+19.,r.position.y+32.,22,DARK if on else PAPER)
	var delta:float=game.actor.travelled+game.actor.driven+game.actor.ridden
	txt("沿途足迹    "+str(game.nav.visits.size())+" / "+str(game.nav.points.size())+"      ·      "+Route.meters(delta),x+3.,y+673.,18,WASH)
	keycap("Esc",Vector2(size.x-177.,59.),53.)
	txt("返回",size.x-112.,81.,18,PAPER)


func frame(title0:String,sub:String,height:=690.,width:=965.)->Rect2:
	draw_rect(Rect2(Vector2.ZERO,size),Color(.013,.041,.049,.68))
	var area:=Rect2((size-Vector2(width,height))*.5,Vector2(width,height))
	rect(area,Color("12282bef"),11,Color("496264"))
	draw_rect(Rect2(area.position+Vector2(3.,54.),Vector2(4.,56.)),RED)
	txt(title0,area.position.x+54.,area.position.y+91.,48,IVORY,-1.,0,BRUSH)
	txt(sub,area.position.x+56.,area.position.y+133.,18,WASH)
	salt(area.position+Vector2(57.,161.),width-114.,WASH)
	return area

func settings():
	var area:=frame("游戏设置","更改后立即生效，设置和进度保存在这台电脑上。",766.,1016.)
	var x:=area.position.x+57.
	var y:=area.position.y+187.
	var c:Dictionary=game.store.config
	var items=[
		["quality","画面品质",["流畅","均衡","精细"][c.quality]],["limit","帧率上限",str(c.limit)+"  FPS"],
		["fullscreen","全屏显示",c.fullscreen],["show_fps","显示帧率",c.show_fps],
		["volume","主音量",str(roundi(c.volume*100.))+" %"],["music","配乐音量",str(roundi(c.music*100.))+" %"],
		["sensitivity","鼠标灵敏度","%.2f"%c.sensitivity],["invert","反转上下视角",c.invert],
		["map","小地图",c.map],["help","操作提示",c.help],
		["traffic","道路车辆",c.traffic],["crowd","行人与单车",c.crowd],
		["live_time","自动流转昼暮",c.live_time],["time","当前光线","傍晚" if game.light.target>.5 else "白天"]]
	for i in items.size():
		var it:Array=items[i]
		var p:=Vector2(x+(i%2)*458.,y+floorf(i/2.)*58.5)
		var r:=Rect2(p,Vector2(438.,48.))
		var on:=track(it[0],r)
		var value:String=str(it[2])
		if typeof(it[2])==TYPE_BOOL:value="开启" if it[2] else "关闭"
		rect(r,Color("385558") if on else Color("1e393b"),5)
		txt(it[1],p.x+14.,p.y+32.,20,IVORY)
		bold(value,p.x+208.,p.y+32.,20,GOLD,176.,HORIZONTAL_ALIGNMENT_CENTER)
		var left_box:=Rect2(p+Vector2(183.,4.),Vector2(37.,40.))
		var right_box:=Rect2(p+Vector2(382.,4.),Vector2(48.,40.))
		var prev:=track(it[0]+"_prev",left_box,false)
		var next:=track(it[0]+"_next",right_box,false)
		if prev:rect(left_box,Color("4c6963"),4)
		if next:rect(right_box,Color("4c6963"),4)
		txt("−",left_box.position.x,p.y+32.,23,LIGHT,left_box.size.x,HORIZONTAL_ALIGNMENT_CENTER)
		txt("+",right_box.position.x,p.y+31.,24,LIGHT,right_box.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	txt("方向键选择、调整    /    F11 切换全屏    /    N 切换昼暮",x,y+450.,17,WASH)
	button("reset_settings","恢复默认",Rect2(x,y+481.,173.,54.))
	button("back","完成",Rect2(area.end.x-243.,y+481.,185.,54.),true)

func help_page():
	var area:=frame("漫游手册","在牌坊街南口往右后方走十几米，靠近红色摩托按 F 上车，再按 T 试乘到新城。",751.,1117.)
	var p:=area.position+Vector2(56.,194.)
	for i in COMMANDS.size():
		var q:=p+Vector2(floorf(i/7.)*346.,(i%7)*47.)
		var pair:Array=COMMANDS[i]
		keycap(pair[0],q,120.,GOLD)
		txt(pair[1],q.x+134.,q.y+22.,18,IVORY)
	salt(p+Vector2(.0,340.),1002.,WASH)
	lines("打开地图后可以逐站前往，也能直接选择起点。老城到新城建议经过连栾线和沱河桥。车辆靠右行驶，停车后再按 F。想下水时，请在地图中找「沱滨水岸」。岸边体验区由游戏虚构。",p.x,p.y+385.,986.,19,WASH,33.)
	button("back","知道了",Rect2(area.end.x-264.,area.end.y-96.,207.,54.),true)
	txt("按 B 送早餐、计时环游，或查看曾经拍下的风景。",p.x,area.end.y-63.,17,GOLD)

func about():
	var a:=frame("永城 · 老城与新城","可在本机离线探索的永城街区与道路，画面均为实时生成。",730.,1058.)
	var x:=a.position.x+59.
	var y:=a.position.y+208.
	bold("街道与建筑",x,y,21,GOLD)
	lines("根据公开道路、建筑与水体资料搭建，用政府公开照片、地方报道和抖音航拍核对部分地标。普通楼高、背街入口和遮挡面多为估算，门头与行人均为虚构。游戏示意图仅供漫游。",x,y+41.,936.,19,IVORY,32.)
	bold("资料与工具",x,y+171.,21,GOLD)
	lines("© OpenStreetMap contributors  ·  Overture Maps Foundation  ·  ODbL 1.0\n东亚建筑  ·  Qian Shi 等       CNBH  ·  Wanben Wu       GBHM  ·  Chen X 等      /  CC BY 4.0\nPoly Haven  /  CC0       Noto Sans SC 与马善政毛笔楷书  /  OFL 1.1       Godot Engine  /  MIT",x,y+213.,933.,18,WASH,32.)
	lines("随包说明收录数据来源、许可全文、近似处理和已知缺口。按键和存档只在本机生效。",x,y+352.,930.,18,WASH)
	button("back","返回",Rect2(a.end.x-260.,a.end.y-100.,205.,54.),true)

func draw_marker(p:Vector2,s:float,fill:Color,heading:float):
	var pts=PackedVector2Array()
	for v in [Vector2(0.,-1.11),Vector2(.72,.864),Vector2(.0,.523),Vector2(-.72,.864)]:
		pts.append(p+v.rotated(heading)*s)
	draw_colored_polygon(pts,fill)
	pts.append(pts[0])
	draw_polyline(pts,Color("fff4dc"),1.8,true)

static func lineclip(rectangle:Rect2,a:Vector2,b:Vector2)->PackedVector2Array:
	var delta:=b-a
	var u0:=0.
	var u1:=1.
	for i in 2:
		if absf(delta[i])<.00001:
			if a[i]<rectangle.position[i] or a[i]>rectangle.end[i]:return PackedVector2Array()
		else:
			var f:float=(rectangle.position[i]-a[i])/delta[i]
			var g:float=(rectangle.end[i]-a[i])/delta[i]
			u0=maxf(u0,minf(f,g))
			u1=minf(u1,maxf(f,g))
	if u1<=u0:return PackedVector2Array()
	return PackedVector2Array([a+delta*u0,a+delta*u1])

func map_line(a:Vector2,b:Vector2,c:Color,width:float):
	var pts:=lineclip(maprect.grow(-2.),a,b)
	if pts.size()==2:draw_line(pts[0],pts[1],c,width,true)

func route_marks():
	var nav=game.nav
	if nav.target==-1 or nav.path.size()<2:return
	var pts:=PackedVector2Array()
	for i in range(nav.path.size()):
		var p0:=pin(nav.path[i])
		if i>0:
			var section:=lineclip(maprect.grow(-3.),pts[i-1],p0)
			if section.size()==2:
				draw_line(section[0],section[1],Color("faf3dc"),7.,true)
				draw_line(section[0],section[1],Color("317672") if i>nav.mark else Color("798d83"),4.,true)
		pts.append(p0)
	var p:=pin(nav.point)
	map_line(pts[pts.size()-1],p,RED,2.5)
	if maprect.grow(-15.).has_point(p):
		draw_arc(p,13.,0.,TAU,36,RED,3.,true)
		draw_circle(p,5.,RED)

func mark_vehicle(p:Vector2,i:int,big:=true):
	var r:=15. if big else 10.
	draw_circle(p+Vector2(.0,1.),r+1.5,Color("fffbf1"))
	draw_circle(p,r,Color("346586") if i==1 else Color("ae5834"))
	if big:
		txt("车" if i==1 else "摩",p.x-r,p.y+6.,16,IVORY,r*2.,HORIZONTAL_ALIGNMENT_CENTER,font_bold)
	else:txt("车" if i==1 else "摩",p.x-r,p.y+4.,12,IVORY,r*2.,HORIZONTAL_ALIGNMENT_CENTER)

func local_notes():
	var placed:=[]
	tag_line=""
	for hit in boxes:
		var id:String=hit[1]
		if id.begins_with("spot") or id in ["auto","bike"]:
			placed.append(hit[0].grow(2.))
	placed.append(Rect2(pin(game.actor.p)-Vector2.ONE*15.,Vector2.ONE*30.))
	var avail:=maprect.grow_individual(-22.,-95.,-64.,-89.)
	for i in game.ground.guide.event.size():
		var data:Array=game.ground.guide.event[i]
		var home:=pin(Vector2(data[1],data[2]))
		if not avail.has_point(home):continue
		var key:="note_"+str(i)
		var owned:bool=data[0] in game.encounters
		var tone:=Color("216b61") if owned else Color("b64933")
		var where:=Vector2.INF
		for radius in [.0,31.,49.]:
			for j in (1 if radius==.0 else 8):
				var q:Vector2=home+Vector2.from_angle(-PI*.5+j*TAU/8.)*radius
				if not avail.has_point(q):continue
				var r:=Rect2(q-Vector2.ONE*13.,Vector2.ONE*26.)
				var taken:=false
				for area in placed:
					if r.intersects(area):
						taken=true
						break
				if taken:continue
				placed.append(r)
				where=q
				break
			if where.is_finite():break
		if not where.is_finite():continue
		if home!=where:
			draw_line(home,where,Color(tone,.75),1.15,true)
			draw_circle(home,2.7,tone)
		var over:=track(key,Rect2(where-Vector2.ONE*13.,Vector2.ONE*26.),false)
		if over:
			tag_line=str(data[3])+("    已记录" if owned else "    前往")
			tag_pos=where
		var side:=13. if over else 10.8
		rect(Rect2(where-Vector2.ONE*side,Vector2.ONE*side*2.),tone,4,Color("fff5e6"))
		if owned:
			draw_polyline(PackedVector2Array([where+Vector2(-5.,0.),where+Vector2(-2.,3.),where+Vector2(5.,-4.)]),IVORY,2.,true)
		else:
			bold("记",where.x-14.,where.y+5.,14,IVORY,28.,HORIZONTAL_ALIGNMENT_CENTER)
	if not tag_line.is_empty():
		var w:=text_width(tag_line,17)+28.
		var pos:=Vector2(clampf(tag_pos.x-.5*w,maprect.position.x+4.,maprect.end.x-w-12.),tag_pos.y-58.)
		if pos.y<84.:pos.y=tag_pos.y+19.
		rect(Rect2(pos,Vector2(w,36.)),DARK,5)
		txt(tag_line,pos.x+13.,pos.y+24.,17,PAPER,w-20.)

func atlas():
	var nav=game.nav
	var p0=game.actor
	var left_width:=415.
	var h:=size.y
	var w:=size.x
	if not detail_atlas.active:draw_rect(Rect2(Vector2.ZERO,size),DARK)
	maprect=Rect2(left_width,.0,w-left_width,h)
	if not detail_atlas.active:draw_rect(maprect,Color("d5d3c7"))
	var source:=Rect2((world_at(maprect.position)-CHART_CORNER)*RATIO,maprect.size*(RATIO/map_scale()))
	var sect:=source.intersection(Rect2(Vector2.ZERO,CHART.get_size()))
	if sect.has_area() and not detail_atlas.active:
		var distrect:=Rect2(maprect.position+(sect.position-source.position)/RATIO*map_scale(),sect.size/RATIO*map_scale())
		draw_texture_rect_region(CHART,distrect,sect)
	for i in range(-6,9):
		var z:=pin(Vector2(float(i)*1000.,0.)).x
		if z>left_width:
			draw_line(Vector2(z,0.),Vector2(z,h),Color(.11,.21,.19,.055),1.)
	for i in range(-5,5):
		var z:=pin(Vector2(0.,float(i)*1000.)).y
		draw_line(Vector2(left_width,z),Vector2(w,z),Color(.11,.21,.19,.055),1.)
	if zoom_level<4:
		for item in [[Vector2(-3633.,-1572.),"老 城"],[Vector2(4034.,-2486.),"新 城"],[Vector2(-560.,-721.),"日月湖"]]:
			var t:=pin(item[0])
			if maprect.grow(-38.).has_point(t):txt(item[1],t.x-85.,t.y+8.,30,Color("507970"),170.,HORIZONTAL_ALIGNMENT_CENTER,BRUSH)
	route_marks()
	for i in nav.points.size():
		var value:Dictionary=nav.points[i]
		var p:=pin(Route.loc(value.p))
		if not maprect.grow(-19.).has_point(p):continue
		if zoom_level<=1 and i in [2,3,8,11] and i!=sel:continue
		var button_id:="spot"+str(i)
		var selected:bool=i==sel
		var tone:Color=RED if selected else (TEAL if i in nav.visits else Color("465751"))
		var over:=track(button_id,Rect2(p-Vector2.ONE*16.,Vector2.ONE*32.),false)
		draw_circle(p,18. if selected else 15.,Color(IVORY,.84))
		draw_circle(p,15. if selected else 12.,tone)
		txt("%02d"%(i+1),p.x-16.,p.y+5.,14,IVORY,32.,HORIZONTAL_ALIGNMENT_CENTER,font_bold)
		if (zoom_level>=4 or selected or over) and ((i!=2 and i!=3) or selected or zoom_level>5):
			var s:String=value.name
			var tw:=text_width(s,16)+22.
			var offset:=Vector2(17.,-14.)
			if i in [0,1,7,8]:offset=Vector2(-tw-17.,-14.)
			var r:=Rect2(p+offset,Vector2(tw,28.))
			if maprect.encloses(r):
				rect(r,Color(IVORY,.92) if not selected else tone,5)
				txt(s,r.position.x+11.,r.position.y+20.,16,INK if not selected else IVORY)
				track(button_id,r,false)
	if zoom_level>=5:
		for i in 2:
			var q:=pin(p0.rides[i].p)
			if p0.active!=i and maprect.grow(-17.).has_point(q):
				mark_vehicle(q,i)
				track("auto" if i==1 else "bike",Rect2(q-Vector2.ONE*14.,Vector2.ONE*28.),false)
	if marks_enabled and not game.from_title and zoom_level>=7:local_notes()
	var here:=pin(p0.p)
	if maprect.grow(-16.).has_point(here):
		draw_circle(here,20.+sin(elapsed*3.)*3.,Color(.117,.32,.415,.21))
		draw_marker(here,14.,Color("182f4a"),p0.view)
	wash(Rect2(left_width,0.,w-left_width,120.),Color(.87,.85,.8,.85),CLEAR,true)
	rect(Rect2(left_width+28.,26.,302.,45.),Color(IVORY,.95),6)
	bold("永城     /     游览示意图",left_width+48.,56.,20,TEAL)
	if not game.from_title:
		var visible_marks:=marks_enabled and zoom_level>=7
		var mlabel:="见闻  %02d / %02d     Q"%[game.encounters.size(),game.ground.guide.event.size()]
		button("marks",mlabel,Rect2(left_width+352.,26.,202.,45.),visible_marks,false,17)
	button("back","返回  M",Rect2(w-153.,25.,124.,47.),false,false,18)
	for i in 4:
		button(["map_zoom_in","map_zoom_out","home","all"][i],["+","−","我","全"][i],Rect2(w-87.,h*.5-119.+i*57.,49.,48.),false,false,22)
	draw_circle(Vector2(w-62.,149.),27.,Color(IVORY,.95))
	draw_marker(Vector2(w-62.,154.),13.,RED,0.)
	bold("北",w-79.,137.,14,DARK,34.,HORIZONTAL_ALIGNMENT_CENTER)
	for i in 2:
		var r:=Rect2(left_width+28.+i*158.,h-113.,149.,48.)
		var hot0:=track("auto" if i==1 else "bike",r,false)
		rect(r,IVORY if not hot0 else GOLD,6)
		mark_vehicle(r.position+Vector2(26.,24.),i)
		txt("找轿车" if i==1 else "找摩托",r.position.x+55.,r.position.y+31.,18,INK)
	if nav.target!=-1:
		button("cancelnav","取消路线",Rect2(left_width+346.,h-113.,139.,48.),false,false,18)
	if not game.from_title and p0.p.distance_to(Route.loc(nav.points[7].p))<86.:
		button("loop","绕行新城一圈",Rect2(w-255.,h-113.,217.,48.),false,false,18)
	var step:=1000.
	if zoom_level>=4:step=200.
	if zoom_level>=7:step=50.
	if zoom_level>=10:step=20.
	var len0:=step*map_scale()
	var end0:=Vector2(w-51.,h-26.)
	var start0:=end0-Vector2(len0,0.)
	draw_polyline(PackedVector2Array([start0-Vector2(0.,7.),start0,end0,end0-Vector2(0.,7.)]),TEAL,2.,true)
	bold(str(int(step))+" 米",w-192.,h-41.,15,TEAL,141.,HORIZONTAL_ALIGNMENT_RIGHT)
	txt("拖动平移    滚轮缩放    右键标记     ·     © OpenStreetMap contributors   /   Overture Maps",left_width+30.,h-26.,15,Color("384f4e"))
	draw_rect(Rect2(.0,.0,left_width,h),DARK)
	wash(Rect2(left_width,.0,32.,h),Color(.0,.0,.0,.14),CLEAR)
	txt("双城地图",35.,73.,46,PAPER,-1.,0,BRUSH)
	txt("已到访  "+str(nav.visits.size())+" / "+str(nav.points.size()),233.,70.,17,GOLD,148.,HORIZONTAL_ALIGNMENT_RIGHT)
	salt(Vector2(38.,98.),337.,LIGHT)
	var cell:=minf(49.,(h-393.)/float(nav.points.size()))
	for i in nav.points.size():
		var pt:Dictionary=nav.points[i]
		var r:=Rect2(25.,113.+cell*i,365.,cell-3.)
		var chosen:bool=i==sel
		var over:=track("spot"+str(i),r,false)
		if chosen or over:rect(r,Color("efdcb6") if chosen else Color("315253"),5)
		var color:=INK if chosen else PAPER
		var tint:=TEAL if chosen else WASH
		var yy:=r.get_center().y+6.8
		txt("%02d"%(i+1),39.,yy,16,tint)
		txt(pt.name,81.,yy,19,color,210.,HORIZONTAL_ALIGNMENT_LEFT,font_bold if chosen else FACE)
		txt(pt.area,284.,yy,16,tint,65.,HORIZONTAL_ALIGNMENT_RIGHT)
		if i in nav.visits:draw_circle(Vector2(369.,yy-6.),3.8,RED if chosen else GOLD)
	var text0:Dictionary=nav.points[sel]
	draw_line(Vector2(38.,h-261.),Vector2(374.,h-261.),Color(WASH,.38))
	bold(text0.name,38.,h-219.,23,GOLD)
	var dist:=Route.meters(p0.p.distance_to(Route.loc(text0.p)))
	txt(dist,215.,h-218.,16,WASH,160.,HORIZONTAL_ALIGNMENT_RIGHT)
	lines(text0.desc,38.,h-181.,339.,17,Color("d5dfd6"),26.)
	if game.from_title:
		button("travel","从这里出发     F",Rect2(36.,h-93.,343.,57.),true,false,20)
	else:
		button("navigate","设为目的地",Rect2(36.,h-93.,162.,57.),false,false,20)
		button("travel","直接到达  F",Rect2(210.,h-93.,169.,57.),true,false,20)


func minimap(centre:Vector2,r:float):
	var actor=game.actor
	var nav=game.nav
	var origin0:Vector2=actor.p
	var radius:float=127. if actor.active<0 else 198.+actor.current_speed*3.3
	if actor.swimming:radius=77.
	var ratio:=r/radius
	draw_arc(centre,r+3.,0.,TAU,80,Color(.019,.065,.074,.58),6.,true)
	var geo:=PackedVector2Array()
	var uv:=PackedVector2Array()
	for i in 80:
		var q:=Vector2.from_angle(i/80.*TAU)
		geo.append(centre+r*q)
		uv.append((origin0+q*radius-CHART_CORNER)*RATIO/CHART.get_size())
	if not detail_atlas.active:draw_polygon(geo,PackedColorArray([Color("eeeee9")]),uv,CHART)
	draw_arc(centre,r,.0,TAU,80,Color(PAPER,.97),2.,true)
	draw_circle(centre,r,Color(.04,.16,.155,.078))
	if nav.target!=-1 and nav.show_way and nav.path.size()>1:
		for i in range(maxi(nav.mark-6,1),mini(nav.mark+80,nav.path.size())):
			var x0:Vector2=(nav.path[i-1]-origin0)*ratio
			var x1:Vector2=(nav.path[i]-origin0)*ratio
			if Geometry2D.get_closest_point_to_segment(Vector2.ZERO,x0,x1).length()>r:continue
			if x0.length()>r:
				var u:=Geometry2D.segment_intersects_circle(x0,x1,Vector2.ZERO,r-3.)
				if u<0.:continue
				x0=x0.lerp(x1,u)
			if x1.length()>r:
				var u:=Geometry2D.segment_intersects_circle(x1,x0,Vector2.ZERO,r-3.)
				if u<0.:continue
				x1=x1.lerp(x0,u)
			draw_line(centre+x0,centre+x1,Color("167570") if i>nav.mark else Color("7b8e8a"),4.6,true)
		var loc:Vector2=centre+((nav.point-origin0)*ratio).limit_length(r-9.)
		draw_circle(loc,8.8,IVORY)
		draw_circle(loc,6.8,RED)
	for i in nav.points.size():
		var o:Vector2=(Route.loc(nav.points[i].p)-origin0)*ratio
		if o.length()<r-11. and o.length()>11. and i!=nav.target:
			draw_circle(centre+o,8.,Color(IVORY,.91))
			draw_circle(centre+o,6.,TEAL)
			draw_circle(centre+o,2.37,IVORY)
	for i in 2:
		var v:Vector2=(actor.rides[i].p-origin0)*ratio
		if i!=actor.active and v.length()<r-10.:
			if v.length()<24.:v=v.normalized()*24.
			mark_vehicle(centre+v,i,false)
	draw_colored_polygon(PackedVector2Array([centre,centre+Vector2(.0,-62.).rotated(actor.view-.38),centre+Vector2(.0,-62.).rotated(actor.view+.38)]),Color(.07,.19,.27,.13))
	draw_marker(centre,12.8,Color("1b3943"),actor.view)
	var north:=centre-Vector2(.0,r)
	draw_circle(north,12.,DARK)
	bold("北",north.x-13.,north.y+5.,13,IVORY,26.,HORIZONTAL_ALIGNMENT_CENTER)

func heads():
	var a=game.actor
	var nav=game.nav
	var c=game.store.config
	var w:=size.x
	var h:=size.y
	var show:bool=c.map and nav.show_way
	if show:
		var centre:=Vector2(150.,h-165.)
		minimap(centre,103.)
		var tw:=maxf(166.,text_width(_road,19)+106.)
		var r:=Rect2(maxf(22.,centre.x-tw*.5),h-64.,tw,39.)
		rect(r,Color(.03,.093,.097,.88),7)
		bold("M",r.position.x+12.,h-38.,17,GOLD,32.,HORIZONTAL_ALIGNMENT_CENTER)
		draw_line(Vector2(r.position.x+49.,h-55.),Vector2(r.position.x+49.,h-34.),Color(WASH,.6),1.)
		txt(_road,r.position.x+58.,h-38.,18,IVORY,r.size.x-71.,HORIZONTAL_ALIGNMENT_CENTER)
	if label_time>.01:
		var alpha:=clampf(minf(label_time*1.55,(4.2-label_time)*4.68+.42),.0,1.)
		var x:=62.+18.*alpha
		wash(Rect2(.0,18.,562.,160.),Color(.022,.056,.06,.57*alpha),CLEAR)
		txt(label,x,97.,47,Color(IVORY,alpha),-1.,0,BRUSH,true)
		if label_sub!="":txt(label_sub,x+3.,139.,18,Color(PAPER,alpha),-1.,0,FACE,true)
	if nav.target!=-1 and nav.show_way:
		var rr:=Rect2(w-409.,43.,363.,104.)
		rect(rr,Color(.024,.081,.083,.89),9)
		var angle:float=nav.bearing-a.view
		var pt:=rr.position+Vector2(49.,49.)
		draw_circle(pt,31.,Color("285454"))
		draw_marker(pt,16.,GOLD,angle)
		bold(nav.instruction+"   "+Route.meters(nav.next_m),w-317.,85.,23,IVORY)
		txt(nav.destination+"    "+Route.meters(nav.remain),w-317.,121.,16,WASH,263.)
		if game.pilot.active:
			rect(Rect2(w-263.,155.,216.,34.),Color(.05,.24,.22,.92),5)
			txt("等候绿灯    T  接管" if game.pilot.detected_red and a.current_speed<.4 else "辅助驾驶    T  接管",w-263.,178.,17,PAPER,216.,HORIZONTAL_ALIGNMENT_CENTER)
	elif c.help:
		var at:=Vector2(w-412.,43.)
		wash(Rect2(w-538.,15.,538.,91.),CLEAR,Color(.021,.073,.09,.63))
		keycap("M",at)
		txt("地图",at.x+47.,at.y+22.,17,IVORY,-1.,0,FACE,true)
		keycap("N",at+Vector2(96.,.0))
		txt("昼暮",at.x+143.,at.y+22.,17,IVORY,-1.,0,FACE,true)
		keycap("B",at+Vector2(191.,.0))
		txt("手记",at.x+238.,at.y+22.,17,IVORY,-1.,0,FACE,true)
		keycap("Esc",at+Vector2(287.,.0),46.)
		txt("暂停",at.x+343.,at.y+22.,17,IVORY,-1.,0,FACE,true)
	if game.outings.mode!="":outing_display()
	if a.active>=0:
		var v=a.rides[a.active]
		var speed:=roundi(absf(v.velocity)*3.6)
		wash(Rect2(w-365.,h-197.,365.,180.),CLEAR,Color(.013,.063,.079,.68))
		txt(str(speed),w-239.,h-76.,66,IVORY,124.,HORIZONTAL_ALIGNMENT_RIGHT,font_bold,true)
		bold("km/h",w-104.,h-77.,19,WASH)
		bold("R" if v.velocity<-.16 else ("P" if absf(v.velocity)<.05 else "D"),w-261.,h-78.,25,GOLD)
		rect(Rect2(w-258.,h-55.,202.,4.),Color(IVORY,.28),2)
		rect(Rect2(w-258.,h-55.,clampf(speed/130.,.01,1.)*202.,4.),RED if v.braking else GOLD,2)
		if game.outings.mode=="lap" and not game.outings.running:
			prompt("W","起步计时    ·    手动驾驶",h-99.)
		elif c.help and a.current_speed<1.68 and not game.pilot.active and game.outings.mode=="":
			if nav.arc_key!="" or a.p.distance_to(Route.loc(nav.points[0].p))<63. or a.p.distance_to(Route.loc(nav.points[7].p))<67.:
				prompt("T","辅助驾驶    ·    F 下车",h-99.)
			else:prompt("F","下车",h-99.)
	elif game.outings.mode=="breakfast":
		if game.outings.prompt!="":prompt("Q",game.outings.prompt,h-85.)
	elif a.swimming or a.wet>.03:
		prompt("R","回到岸边    ·    仅限游戏体验区",h-83.)
	elif _car_near>=0:
		prompt("F","驾驶轿车" if _car_near==1 else "骑上摩托",h-87.)
	elif _place_near>=0:
		prompt("Q",game.ground.guide.event[_place_near][3]+"   ·   看一看",h-85.)
	elif c.help and game.elapsed<22.:
		var text1:="WASD 移动     Shift 跑步     空格 跳跃     鼠标转向" if game.elapsed<9. else "往右后方找红色摩托    ·    F 上车    T 试乘到新城"
		if game.elapsed>9. and a.p.distance_to(Route.loc(nav.points[0].p))>52.:text1="M 查看地图     P 拍照     C 切换视角"
		var tw:=text_width(text1,18)+49.
		rect(Rect2((w-tw)*.5,h-84.,tw,43.),Color(.024,.074,.079,.84),6)
		txt(text1,.0,h-56.,18,IVORY,w,HORIZONTAL_ALIGNMENT_CENTER)
	if saved_anim>.01:
		var p:=Vector2(w-92.,h-205. if a.active>=0 else h-65.)
		draw_arc(p,12.,elapsed*4.,elapsed*4.+5.3,21,Color(GOLD,minf(1.,saved_anim)),2.34,true)
	if c.show_fps:
		var info:="%.0f FPS    %.1f ms    %d 区块"%[Engine.get_frames_per_second(),game.frame_ms,game.stream.placed.size()]
		txt(info,21.,22.,15,PAPER,-1.,0,FACE,true)

func outing_display():
	var out=game.outings
	var b:bool=out.mode=="breakfast"
	var p:=Vector2(55.,191. if label_time>.0 else 46.)
	rect(Rect2(p,Vector2(346.,108.)),Color("0d292bef"),8)
	draw_rect(Rect2(p+Vector2(0.,18.),Vector2(4.,72.)),RED)
	bold(out.row,p.x+21.,p.y+36.,22,IVORY)
	var time:=str(out.format_time(out.seconds))
	bold(time,p.x+168.,p.y+36.,20,GOLD,153.,HORIZONTAL_ALIGNMENT_RIGHT)
	var line0:String="已送达   %d / 2      ·      按 B 管理"%maxi(0,out.station-1) if b else "途经标记   %02d / 12      ·      按 B 管理"%out.gates_done
	txt(line0,p.x+22.,p.y+72.,17,WASH)
	var fraction:float=(out.station/3.) if b else (out.gates_done/12.)
	rect(Rect2(p+Vector2(22.,88.),Vector2(302.,4.)),Color("405959"),2)
	if fraction>.0:rect(Rect2(p+Vector2(22.,88.),Vector2(302.*fraction,4.)),GOLD,2)
	if not game.nav.show_way:return
	var q:Vector2=out.target_point
	var dist:float=q.distance_to(game.actor.p)
	var ref:=Vector3(q.x,game.ground.height(q)+2.55,q.y)
	if dist<2.3 or dist>128. or game.camera.is_position_behind(ref):return
	var mark:Vector2=game.camera.unproject_position(ref)
	if not Rect2(32.,112.,size.x-64.,size.y-225.).has_point(mark):return
	if mark.x>size.x-456. and mark.y<182.:return
	if mark.x<425. and mark.y<p.y+155.:return
	mark.y+=3.*sin(elapsed*3.)
	draw_circle(mark,19.,Color("143c40e8"),true,-1.,true)
	draw_arc(mark,17.,0.,TAU,48,GOLD,2.,true)
	draw_colored_polygon(PackedVector2Array([mark+Vector2(-7.,20.),mark+Vector2(7.,20.),mark+Vector2(.0,28.)]),GOLD)
	bold(["取","壹","贰"][out.station] if b else str(mini(out.gates_done+1,12)),mark.x-21.,mark.y+6.,16,IVORY,42.,HORIZONTAL_ALIGNMENT_CENTER)

func prompt(key:String,s:String,yy:float):
	var width:=text_width(s,20)+108.
	var x:=(size.x-width)*.5
	rect(Rect2(x,yy,width,50.),Color(.04,.099,.109,.89),7)
	keycap(key,Vector2(x+15.,yy+11.),39.,GOLD)
	txt(s,x+70.,yy+33.,20,IVORY)

func photograph():
	if game.photo_hide:return
	var w:=size.x
	var h:=size.y
	for signx in [-1.,1.]:
		for signy in [-1.,1.]:
			var p:=Vector2(w*.5+signx*(w*.5-54.),h*.5+signy*(h*.5-52.))
			draw_line(p,p-Vector2(34.*signx,0.),PAPER,1.45)
			draw_line(p,p-Vector2(0.,34.*signy),PAPER,1.45)
	wash(Rect2(0.,h-151.,w,151.),CLEAR,Color(.01,.038,.041,.8),true)
	txt("永城相册",79.,97.,33,IVORY,-1.,0,BRUSH,true)
	txt("视角  "+str(roundi(game.camera.fov))+"°",0.,94.,20,PAPER,w-85.,HORIZONTAL_ALIGNMENT_RIGHT,FACE,true)
	txt("WASD 平移    Q / E 升降    滚轮 变焦    N 昼暮    H 隐藏    空格 拍照    P 返回",.0,h-61.,20,PAPER,w,HORIZONTAL_ALIGNMENT_CENTER,FACE,true)

