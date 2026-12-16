class_name TownUI
extends Control

# Runtime-drawn, vector interface. All positions use a 1600 × 900 design area,
# with the edges expanded on wider and taller displays.
const FACE:Font=preload("res://assets/fonts/text.ttf")
const BRUSH:Font=preload("res://assets/fonts/ink.ttf")
const CHART:Texture2D=preload("res://assets/chart.png")
const LocalMap=preload("res://ui/local_map.gd")
var detail_atlas=LocalMap.new()
var dest=preload("res://ui/destinations.gd").new()
const Book=preload("res://ui/book.gd")
var book=Book.new()
const Ground=preload("res://core/ground.gd")
const Route=preload("res://core/guide.gd")
const PAPER=Color("e9e9e7")
const GOLD=Color("ffd23e")
const IVORY=Color("faf9f6")
const WASH=Color("bcbdbd")
const RED=Color("de5038")
const DARK=Color("191a1b")
const LIGHT=Color("c4c5c5")
const WATER=Color("435669")
const TEAL=Color("404142")
const CLEAR=Color(0,0,0,0)
const INK=Color("111214")
var status=preload("res://ui/status.gd").new()
var front=preload("res://ui/front.gd").new()
const CHART_CORNER=Vector2(-6656.,-5888.)
const RATIO=4096./14336.
const MINI_SIZE=112.
const ZOOM_LEVELS:=[.067,.091,.139,.21,.32,.49,.73,1.08,1.62,2.43,3.67,5.41]
const COMMANDS=[
	["W A S D","步行 / 驾驶"],["鼠标 / 滚轮","环顾 / 视距"],["Shift","奔跑 / 加速"],["空格","跳跃 / 制动"],["F","上下车 / 接管车辆"],["1 / 2","调来两轮车 / 汽车"],["T","辅助驾驶"],["J","定速巡航"],["Tab","回看"],
	["M","地图 / 双击传送"],["/","地图搜索"],["B","手记 / 活动 / 相册"],["Q","查看地点 / 鸣笛"],["E / 左键","出拳"],["右键","按住防守"],["K","夜航银行 / 放弃"],["U","喝汤恢复体力"],["I / L","接单或结束 / 换漆"],
	["G","开关路线指引"],["C","切换视角"],["N / Y","昼夜 / 阵雨"],["R","脱困 / 回岸"],["P","拍照模式"],["H","隐藏界面"],["F5","保存进度"],["F11","全屏"],["Esc","暂停 / 返回"]]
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
	front.setup(self)
	status.setup(self)
	book.setup(self,root)
	dest.setup(self,root)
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
	var parts:=String(sub).split("/",false)
	if parts.size()>=2 and parts[-1].strip_edges()==title:
		label_sub=parts[0].strip_edges()
	elif sub==title or (String(sub).length()>1 and String(title).ends_with(sub)):
		label_sub=""
	label_time=4.2

func refresh():
	if game:front.scene(game.state)
	if game and game.state!="map":dest.hide_map()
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
	front.tick(dt)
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
			status.update_address()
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
	dest.show_map()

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
		front.last_pad=false
		move_pointer(e.position)
	if e is InputEventMouseButton:
		var pos:Vector2=e.position
		move_pointer(pos)
		if e.button_index==MOUSE_BUTTON_LEFT and game.state in ["title","pause","settings","help","about"]:
			if not e.pressed:return front.release(hot)
			if hot!="":front.press(hot)
			return ""
		if not e.pressed:
			if e.button_index==MOUSE_BUTTON_LEFT:
				if mapdrag and draglength<=5. and maprect.has_point(pos):dest.click(world_at(pos))
				mapdrag=false
			return ""
		if game.state=="journal" and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			book.move(-1 if e.button_index==MOUSE_BUTTON_WHEEL_UP else 1)
			return ""
		if game.state=="map" and pos.x<415. and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			dest.scroll(-3 if e.button_index==MOUSE_BUTTON_WHEEL_UP else 3)
			return ""
		if game.state=="map" and maprect.has_point(pos):
			if e.button_index==MOUSE_BUTTON_WHEEL_UP or e.button_index==MOUSE_BUTTON_WHEEL_DOWN:
				zoom_map(1 if e.button_index==MOUSE_BUTTON_WHEEL_UP else -1,pos)
				return ""
			if e.button_index==MOUSE_BUTTON_RIGHT:
				dest.click(world_at(pos),true)
				return ""
			if e.button_index==MOUSE_BUTTON_LEFT and e.double_click and (hot.is_empty() or hot.begins_with("poi_") or hot.begins_with("spot")):
				mapdrag=false
				if hot.is_empty():dest.click(world_at(pos))
				else:dest.action(hot)
				if not dest.selected.is_empty():return "travel"
				return ""
			if e.button_index==MOUSE_BUTTON_LEFT and hot=="":
				mapdrag=true
				draglength=0.
				dragpoint=pos
				return ""
		if e.button_index==MOUSE_BUTTON_LEFT:return hot
	if e is InputEventKey and e.pressed and not e.echo:
		var key:=int(e.keycode)
		if game.state=="title" and key in [KEY_LEFT,KEY_RIGHT]:
			game.title_shot.switch_view(-1 if key==KEY_LEFT else 1)
			return ""
		if game.state=="journal" and book.key(key):return ""
		if key in [KEY_DOWN,KEY_UP,KEY_S,KEY_W,KEY_TAB]:
			var n:=1 if key in [KEY_DOWN,KEY_S,KEY_TAB] else -1
			if game.state=="map":
				dest.step(n)
				return ""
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
				KEY_PAGEUP:return "map_prev"
				KEY_PAGEDOWN:return "map_next"
				KEY_Q:return "marks"
				KEY_BACKSPACE,KEY_DELETE:return "cancelnav"
		if (key==KEY_RIGHT or key==KEY_LEFT) and game.state=="settings" and active_list.size():
			return active_list[focus]+("_prev" if key==KEY_LEFT else "")
		if key in [KEY_ENTER,KEY_SPACE,KEY_KP_ENTER]:
			if active_list.size()>0:
				var selected:String=active_list[clampi(focus,0,active_list.size()-1)]
				if selected in front.disabled:
					game._effect("ui_error")
					return ""
				front.press_age=.124
				return selected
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
	if dest.action(key):return true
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
				game.nav.attach_pin(v.p,game.actor.p,v.title(),i,game.actor.active>=0)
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
		"bank":game.bank.draw(self)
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
	if flash_time>.0 and not game.shutter and not (game.state=="play" and hidden_hud or game.state=="photo" and game.photo_hide) and game.state in ["play","photo","map","settings","pause"]:
		toast()
	front.sweep()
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
	radius=mini(1,radius)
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
	if a.a==0.:a=Color(b,.0)
	if b.a==0.:b=Color(a,.0)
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
	var t:=front.lit(id)
	var push:bool=front.pressed==id
	var selected:=emphasis or over
	var fg:=INK if selected else IVORY
	var bg:=GOLD if emphasis else Color("252629")
	if over:bg=IVORY if not push else GOLD
	var base:=r.position+Vector2(t*3.,2. if push else .0)
	var ext:=r.size
	var corners:=PackedVector2Array([base,base+Vector2(ext.x,0.),base+ext-Vector2(6.,.0),base+Vector2(.0,ext.y)])
	draw_colored_polygon(corners,bg)
	if over:draw_rect(Rect2(base,Vector2(4.,ext.y)),GOLD)
	txt(title0,base.x+1.,base.y+ext.y*.5+sz*.355,sz,fg,r.size.x-3.,HORIZONTAL_ALIGNMENT_CENTER,font_bold)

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
	var alpha:=minf(1.,flash_time*3.)
	var max_width:=size.x-558.
	var width:=minf(text_width(flash,20)+68.,max_width)
	var y:=size.y-102.-alpha*8.
	if game.state=="settings" or game.state=="map":y=24.
	if game.state=="pause":y=size.y-185.
	var x:=(size.x-width)*.5
	var bg:=Color(.025,.026,.028,.851*alpha)
	wash(Rect2(x-59.,y,61.,49.),CLEAR,bg)
	draw_rect(Rect2(x+2.,y,width-4.,49.),bg)
	wash(Rect2(x+width-2.,y,61.,49.),bg,CLEAR)
	txt(flash,x,y+32.,20,Color(PAPER,alpha),width,HORIZONTAL_ALIGNMENT_CENTER,font_bold,true)

func loading():
	front.loading()

func title():
	front.title()

func pause():
	front.pause()

func frame(title0:String,sub:String,height:=690.,width:=965.)->Rect2:
	draw_rect(Rect2(Vector2.ZERO,size),Color(.017,.019,.022,.55))
	var area:=Rect2(Vector2(maxf(42.,size.x*.037),maxf(30.,(size.y-height)*.46)),Vector2(width,height))
	wash(Rect2(.0,.0,size.x*.944,size.y),Color(.025,.026,.032,.985),Color(.026,.026,.026,.22))
	var p:=area.position+Vector2(55.,.0)
	txt(title0,p.x,p.y+86.,48,IVORY,-1.,0,front.TITLE)
	txt(sub,p.x+2.,p.y+131.,18,WASH)
	draw_rect(Rect2(p.x,p.y+157.,67.,3.),GOLD)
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
		["live_time","自动流转昼暮",c.live_time],["time","当前光线",game.time_name()]]
	for i in items.size():
		var it:Array=items[i]
		var p:=Vector2(x+(i%2)*458.,y+floorf(i/2.)*58.5)
		var r:=Rect2(p,Vector2(438.,48.))
		var on:=track(it[0],r)
		var value:String=str(it[2])
		if typeof(it[2])==TYPE_BOOL:value="开启" if it[2] else "关闭"
		if on:
			wash(r,Color(.915,.914,.883,.18),Color(1.,1.,1.,.023))
			draw_rect(Rect2(p.x,p.y+10.,3.,28.),GOLD)
		draw_rect(Rect2(p.x,p.y+49.,r.size.x-24.,1.),Color(1.,1.,1.,.126))
		txt(it[1],p.x+14.+front.lit(it[0])*6.,p.y+32.,20,IVORY if on else PAPER)
		bold(value,p.x+208.,p.y+32.,20,GOLD,176.,HORIZONTAL_ALIGNMENT_CENTER)
		var left_box:=Rect2(p+Vector2(183.,4.),Vector2(37.,40.))
		var right_box:=Rect2(p+Vector2(382.,4.),Vector2(48.,40.))
		var prev:=track(it[0]+"_prev",left_box,false)
		var next:=track(it[0]+"_next",right_box,false)
		if prev:rect(left_box,Color("675730"),4)
		if next:rect(right_box,Color("675730"),4)
		txt("−",left_box.position.x,p.y+32.,23,LIGHT,left_box.size.x,HORIZONTAL_ALIGNMENT_CENTER)
		txt("+",right_box.position.x,p.y+31.,24,LIGHT,right_box.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	txt("方向键选择、调整    /    F11 切换全屏    /    N 昼夜    /    Shift + N 落日",x,y+450.,17,WASH)
	button("reset_settings","恢复默认",Rect2(x,y+481.,173.,54.))
	button("back","完成",Rect2(area.end.x-243.,y+481.,185.,54.),true)

func help_page():
	var area:=frame("操作指南","在地图上双击任意位置即可到达。输入路名、小区或学校，可查找具体地点。",785.,1286.)
	var p:=area.position+Vector2(56.,186.)
	for i in COMMANDS.size():
		var q:=p+Vector2(floorf(i/9.)*392.,(i%9)*44.)
		var pair:Array=COMMANDS[i]
		keycap(pair[0],q,121.,GOLD)
		txt(pair[1],q.x+133.,q.y+22.,18,IVORY)
	draw_rect(Rect2(p+Vector2(.0,416.),Vector2(1149.,1.)),Color(WASH,.4))
	lines("手柄用左摇杆移动，右摇杆环顾。Y 上下车，B 出拳，LB 防守，A 跳跃或制动，RT 加速，LT 减速，车上按 RB 接单，停稳按 X 交接。十字键上进入夜航银行。地图内按 Y 传送。",p.x,p.y+455.,1139.,18,WASH,31.)
	button("back","返回",Rect2(area.end.x-258.,area.end.y-74.,194.,52.),true)
	txt("Shift + N  落日光线。I 上车接单，停稳按 Q 交接。传送或下车将结束本单。",p.x,area.end.y-39.,18,GOLD)

func about():
	var a:=frame("永城 · 老城与新城","可在本机离线探索的永城街区与道路，画面均为实时生成。",730.,1058.)
	var x:=a.position.x+59.
	var y:=a.position.y+208.
	bold("街道与建筑",x,y,21,GOLD)
	lines("根据公开道路、建筑与水体资料搭建，用政府公开照片、地方报道和抖音航拍核对部分地标。普通楼高、背街入口和遮挡面多为估算，门头与行人均为虚构。游戏示意图仅供漫游。",x,y+41.,936.,19,IVORY,32.)
	bold("资料与工具",x,y+171.,21,GOLD)
	lines("© OpenStreetMap contributors  ·  Overture Maps Foundation  ·  ODbL 1.0\n东亚建筑  ·  Qian Shi 等       CNBH  ·  Wanben Wu       GBHM  ·  Chen X 等      /  CC BY 4.0\nPoly Haven  /  CC0       Noto Sans SC 与马善政毛笔楷书  /  OFL 1.1       Godot Engine  /  MIT",x,y+213.,933.,18,WASH,32.)
	lines("角色采用 MakeHuman / MPFB 素材，真人动捕来自 CMU。完整署名、资料与近似说明见随包文件。",x,y+352.,930.,18,WASH)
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
	draw_circle(p,r,Color("2b2d30") if i==1 else Color("60522b"))
	if big:
		txt("车" if i==1 else "骑",p.x-r,p.y+6.,16,IVORY,r*2.,HORIZONTAL_ALIGNMENT_CENTER,font_bold)
	else:txt("车" if i==1 else "骑",p.x-r,p.y+4.,12,IVORY,r*2.,HORIZONTAL_ALIGNMENT_CENTER)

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
	dest.map_labels()
	for i in nav.points.size():
		var value:Dictionary=nav.points[i]
		var p:=pin(Route.loc(value.p))
		if not maprect.grow(-19.).has_point(p):continue
		if zoom_level<=1 and i in [2,3,8,11] and i!=sel:continue
		var button_id:="spot"+str(i)
		var selected:bool=i==sel and dest.selected.has("id")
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
	if zoom_level>=5 and not game.from_title:
		for i in 2:
			var q:=pin(p0.rides[i].p)
			if p0.active!=i and maprect.grow(-17.).has_point(q):
				mark_vehicle(q,i)
				track("auto" if i==1 else "bike",Rect2(q-Vector2.ONE*14.,Vector2.ONE*28.),false)
	if marks_enabled and not game.from_title and zoom_level>=7:local_notes()
	var here:=pin(p0.p)
	if not game.from_title and maprect.grow(-16.).has_point(here):
		draw_circle(here,20.+sin(elapsed*3.)*3.,Color(.117,.32,.415,.21))
		draw_marker(here,14.,Color("182f4a"),p0.view)
	wash(Rect2(left_width,0.,w-left_width,120.),Color(.87,.85,.8,.85),CLEAR,true)
	rect(Rect2(left_width+28.,26.,302.,45.),Color(IVORY,.95),6)
	bold("永城     /     街区索引",left_width+48.,56.,20,TEAL)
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
	for i in (0 if game.from_title else 2):
		var r:=Rect2(left_width+28.+i*158.,h-113.,149.,48.)
		var hot0:=track("auto" if i==1 else "bike",r,false)
		rect(r,IVORY if not hot0 else GOLD,6)
		mark_vehicle(r.position+Vector2(26.,24.),i)
		txt("找汽车" if i==1 else "找两轮车",r.position.x+55.,r.position.y+31.,18,INK)
	if not game.from_title and nav.target!=-1:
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
	txt(("单击选点    双击到达    滚轮缩放    / 搜索" if game.from_title else "单击选点    双击到达    右键导航    滚轮缩放    / 搜索")+"    ·    © OpenStreetMap contributors   /   Overture Maps",left_width+30.,h-26.,15,Color("384f4e"))
	dest.panel()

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
	draw_circle(centre,r,Color(.046,.049,.058,.104))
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
			draw_line(centre+x0,centre+x1,Color("b2850c") if i>nav.mark else Color("737779"),4.6,true)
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
	draw_marker(centre,12.8,Color("151617"),actor.view)
	if game.citylife and game.street.heat>.0:
		for officer in game.citylife.active:
			if not officer.pursuing or officer.out:continue
			var u:Vector2=((officer.pos-origin0)*ratio).limit_length(r-6.)
			draw_circle(centre+u,6.3,INK)
			draw_circle(centre+u,4.6,RED if fmod(elapsed,.46)<.23 else IVORY)
	var north:=centre-Vector2(.0,r)
	draw_circle(north,12.,DARK)
	bold("北",north.x-13.,north.y+5.,13,IVORY,26.,HORIZONTAL_ALIGNMENT_CENTER)

func heads():
	status.draw()

func outing_display():
	var out=game.outings
	var b:bool=out.mode=="breakfast"
	var job:bool=out.mode=="shift"
	var p:=Vector2(55.,191. if label_time>.0 else 46.)
	rect(Rect2(p,Vector2(346.,108.)),Color("191a1bed"),8)
	draw_rect(Rect2(p+Vector2(0.,18.),Vector2(4.,72.)),RED)
	bold(out.row,p.x+21.,p.y+36.,22,IVORY)
	var time:="￥%d"%out.job.reward if job else str(out.format_time(out.seconds))
	bold(time,p.x+168.,p.y+36.,20,GOLD,153.,HORIZONTAL_ALIGNMENT_RIGHT)
	var line0:String="已送达   %d / 2      ·      按 B 管理"%maxi(0,out.station-1) if b else "途经标记   %02d / 12      ·      按 B 管理"%out.gates_done
	if job:line0="%02d / %02d      %s     ·     %s"%[out.station+1,out.job.stops.size(),out.job.stops[out.station],out.job.action(out.station)]
	txt(line0,p.x+22.,p.y+72.,17,WASH)
	var fraction:float=(out.station/3.) if b else (out.gates_done/12.)
	if job:fraction=float(out.station)/out.job.stops.size()
	rect(Rect2(p+Vector2(22.,88.),Vector2(302.,4.)),Color("484948"),2)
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
	draw_circle(mark,19.,Color("171819eb"),true,-1.,true)
	draw_arc(mark,17.,0.,TAU,48,GOLD,2.,true)
	draw_colored_polygon(PackedVector2Array([mark+Vector2(-7.,20.),mark+Vector2(7.,20.),mark+Vector2(.0,28.)]),GOLD)
	bold(["取","壹","贰"][out.station] if b else str(out.station+1 if job else mini(out.gates_done+1,12)),mark.x-21.,mark.y+6.,16,IVORY,42.,HORIZONTAL_ALIGNMENT_CENTER)

func prompt(key:String,s:String,yy:float):
	var width:=text_width(s,19)+89.
	var x:=(size.x-width)*.5
	wash(Rect2(x-41.,yy,56.,43.),CLEAR,Color(.024,.024,.025,.75))
	draw_rect(Rect2(x+15.,yy,width-26.,43.),Color(.024,.024,.025,.75))
	wash(Rect2(x+width-11.,yy,55.,43.),Color(.024,.024,.025,.75),CLEAR)
	draw_rect(Rect2(x+9.,yy+8.,33.,28.),GOLD)
	txt(key,x+9.,yy+28.,17,DARK,33.,1,font_bold)
	txt(s,x+57.,yy+29.,19,IVORY)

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
	txt("WASD 平移    Q / E 升降    滚轮 变焦    N 昼夜    Shift+N 落日    H 隐藏    空格 拍照    P 返回",.0,h-61.,20,PAPER,w,HORIZONTAL_ALIGNMENT_CENTER,FACE,true)

