extends RefCounted
const Nav=preload("res://core/guide.gd")
const Outing=preload("res://core/outings.gd")
const ORDERS=["arch_s","arch_n","wires","lane_n","alley","lane_exit","buns","second_stove","market","moat","tower","east_gate","ri_yue","lakeside","span","arena","greenring","ballgame","avenue","square","reading","xing","shore","shore2","cbd_column","cbd_bank","river_wheat","river_fan","river_circle"]
const MENU=["路上见闻","街头活动","永城相册"]
const WARM=Color("f4eddb")
const ASH=Color("6d7871")
const INK=Color("173637")
const PAPER=Color("fffcf2")
const LEAF=Color("18645e")
const RED=Color("b43e2c")
const CORAL=Color("d4573a")
const GOLD=Color("edcd98")
const CHALK=Color("c2cfbf")
const RULE=Color("c9c9b8")
const NIGHT=Color("123235")
const FP=Vector2(1438.,798.)
var g
var ui
var mode:=0
var events:=[]
var cards:={}
var pos:=0
var gallery:=PackedStringArray()
var at:=0
var shown:Texture2D
var last_location:=""
var enlarged:=false
var note:=""
var note_time:=.0

func setup(view,game):
	ui=view
	g=game

func open():
	if events.is_empty():
		for key in ORDERS:
			for item in g.ground.guide.event:
				if item[0]==key:events.append(item)
		for item in g.ground.guide.event:
			if item[0] not in ORDERS:events.append(item)
		if g.event_id>=0:pos=maxi(0,events.find(g.ground.guide.event[g.event_id]))
	mode=1 if g.outings.mode!="" else 0
	note=""
	enlarged=false
	pressed()

func pressed():
	ui.refresh()
	if mode==2:
		gallery=DirAccess.get_files_at(g.store.camera_folder())
		gallery=PackedStringArray(Array(gallery).filter(func(s):return s.begins_with("永城_") and s.ends_with(".png")))
		gallery.sort()
		gallery.reverse()
		at=clampi(at,0,maxi(0,gallery.size()-1))
		shown=null
		show_photo()
	else:
		shown=null
		last_location=""

func show_photo():
	if gallery.is_empty():return
	var path:String=g.store.camera_folder().path_join(gallery[at])
	if last_location==path and shown:return
	last_location=path
	var fd=FileAccess.open(path,FileAccess.READ)
	shown=null
	if not fd:return
	if fd.get_length()>79000000:return
	var img:=Image.new()
	if img.load_png_from_buffer(fd.get_buffer(fd.get_length()))==OK:
		if img.get_width()>4096:img.resize(4096,roundi(4096.*img.get_height()/img.get_width()),Image.INTERPOLATE_LANCZOS)
		shown=ImageTexture.create_from_image(img)

func move(n:int):
	if mode==0:pos=posmod(pos+n,events.size())
	elif mode==2 and not gallery.is_empty():
		at=posmod(at+n,gallery.size())
		show_photo()
	elif mode==1:ui.focus=posmod(ui.focus+n,maxi(ui.active_list.size(),1))
	ui.hovered=false
	ui.hot=""

func key(code:int)->bool:
	match code:
		KEY_TAB:
			if not enlarged:action("book"+str((mode+1)%3))
		KEY_DOWN,KEY_S:move(1)
		KEY_UP,KEY_W:move(-1)
		KEY_LEFT,KEY_A:move(-1 if mode!=0 else -8)
		KEY_RIGHT,KEY_D:move(1 if mode!=0 else 8)
		KEY_ENTER,KEY_SPACE,KEY_KP_ENTER:
			if mode==0:action("guide")
			elif mode==2:action("large")
			elif ui.active_list.size():action(ui.active_list[clampi(ui.focus,0,ui.active_list.size()-1)])
		_:return false
	return true

func action(cmd:String)->bool:
	if cmd=="back":
		if enlarged:
			enlarged=false
			return true
		shown=null
		return false
	if cmd.begins_with("book"):
		mode=clampi(int(cmd.trim_prefix("book")),0,2)
		if mode==2:at=0
		pressed()
		return true
	if cmd.begins_with("entry"):
		pos=clampi(int(cmd.trim_prefix("entry")),0,events.size()-1)
		return true
	match cmd:
		"next":move(8 if mode==0 else 1)
		"prev":move(-8 if mode==0 else -1)
		"guide":
			var it:Array=events[pos]
			g.outings.cancel()
			g.pilot.active=false
			var p:=Vector2(it[1],it[2])
			g.nav.attach_pin(p,g.actor.p,it[3],-1,g.actor.active>=0)
			g.nav.show_way=true
			ui.hidden_hud=false
			g.enter_state("play")
			ui.announce("已标出「"+str(it[3])+"」，走近后按 Q 记下见闻")
		"breakfast","ride_loop","drive_loop":
			g.outings.start(["breakfast","ride_loop","drive_loop"].find(cmd))
		"stop_event":
			g.outings.cancel(true)
			g.enter_state("play")
		"keep_event":g.enter_state("play")
		"large":
			if shown:enlarged=not enlarged
		"folder":
			if not g.qa_enabled:OS.shell_open(g.store.camera_folder())
		_:return false
	return true

func shot(id:String):
	if cards.has(id):return cards[id]
	var file:="res://assets/cards/"+id+".jpg"
	if ResourceLoader.exists(file):
		cards[id]=load(file)
		return cards[id]
	return null

func badge(p:Vector2,text:String,active:=true):
	var hue:=RED if active else ASH
	ui.draw_set_transform(p,deg_to_rad(-7.),Vector2.ONE)
	ui.rect(Rect2(-37.,-22.,74.,44.),Color(PAPER,.895),5,hue,2)
	ui.rect(Rect2(-33.,-18.,66.,36.),Color.TRANSPARENT,3,hue,1)
	ui.txt(text,-34.,8.,23,hue,68.,HORIZONTAL_ALIGNMENT_CENTER,ui.BRUSH)
	ui.draw_set_transform(Vector2.ZERO)

func draw():
	if mode==2 and enlarged and shown:
		ui.draw_rect(Rect2(Vector2.ZERO,ui.size),Color("081112"))
		photo_fit(Rect2(Vector2(24.,23.),ui.size-Vector2(48.,98.)))
		for j in 3:
			ui.button(["prev","large","next"][j],["上一张","返回相册","下一张"][j],Rect2(ui.size.x*.5-258.+j*178.,ui.size.y-61.,153.,42.),j==1,false,18)
		return
	var p:Vector2=((ui.size-FP)*.5).floor()
	ui.draw_rect(Rect2(Vector2.ZERO,ui.size),Color(.012,.037,.044,.761))
	ui.rect(Rect2(p+Vector2(1.,9.),FP),Color(.01,.035,.043,.47),14)
	ui.rect(Rect2(p,FP),WARM,11)
	ui.rect(Rect2(p,Vector2(FP.x,111.)),NIGHT,10)
	ui.draw_rect(Rect2(p+Vector2(.0,87.),Vector2(FP.x,24.)),NIGHT)
	ui.txt("街巷手记",p.x+47.,p.y+74.,50,PAPER,-1.,0,ui.BRUSH)
	ui.logo(p+Vector2(264.,25.),.817)
	for j in 3:
		var x:=p.x+450.+172.*j
		var over:bool=ui.track("book"+str(j),Rect2(x,p.y+17.,162.,91.),false)
		ui.bold(MENU[j],x,p.y+66.,22,GOLD if mode==j else (PAPER if over else CHALK),162.,HORIZONTAL_ALIGNMENT_CENTER)
		if mode==j:ui.draw_rect(Rect2(x+38.,p.y+106.,86.,5.),CORAL)
	ui.button("back","返回    B",Rect2(p.x+1245.,p.y+30.,143.,49.),false,false,19)
	if mode==0:notes(p)
	elif mode==1:outings(p)
	else:photos(p)
	var d=g.actor
	var travelled:float=d.travelled+d.ridden+d.driven+d.swum
	var data:="已到达  %02d / %02d      ·      街边见闻  %02d / %02d      ·      旅程  %s      ·      %d 张照片"%[g.nav.visits.size(),g.nav.points.size(),g.encounters.size(),events.size(),Nav.meters(travelled),g.photo_count]
	ui.draw_line(p+Vector2(50.,726.),p+Vector2(1388.,726.),RULE,1.3)
	ui.txt(data,p.x+52.,p.y+770.,17,INK)
	ui.txt("Tab  切换栏目       方向键  浏览       Enter  确认",p.x,p.y+770.,17,ASH,1385.,HORIZONTAL_ALIGNMENT_RIGHT)

func notes(p:Vector2):
	var start:=floori(pos/8.)*8
	var current:Array=events[pos]
	var x:=p.x+51.
	var y:=p.y+142.
	ui.draw_line(p+Vector2(491.,139.),p+Vector2(491.,697.),RULE,1.4)
	ui.bold("双城拾景",x,y+27.,24,INK)
	ui.txt("第 %d / %d 页"%[1+floori(pos/8.),ceili(events.size()/8.)],x,y+24.,17,ASH,377.,HORIZONTAL_ALIGNMENT_RIGHT)
	for j in 8:
		var i:=start+j
		if i>=events.size():break
		var it:Array=events[i]
		var r:=Rect2(x-7.,y+51.+j*54.,409.,47.)
		var over:bool=ui.track("entry"+str(i),r,false)
		var active:bool=it[0] in g.encounters
		if i==pos or over:ui.rect(r,LEAF if i==pos else Color("e5ddc8"),6)
		ui.txt("%02d"%(i+1),x+9.,r.position.y+30.,17,GOLD if i==pos else ASH)
		ui.bold(it[3],x+57.,r.position.y+31.,20,PAPER if i==pos else INK)
		var marker:=r.end-Vector2(26.,23.)
		ui.draw_circle(marker,6.347,GOLD if i==pos else CORAL if active else ASH,active,1.4,true)
	ui.button("prev","上一页",Rect2(x-5.,y+499.,188.,51.),false,false,18)
	ui.button("next","下一页",Rect2(x+206.,y+499.,190.,51.),false,false,18)
	x=p.x+548.
	var anchor:=Vector2(current[1],current[2])
	var photo=shot(current[0])
	var known:bool=current[0] in g.encounters
	var imagearea:=Rect2(x,y+3.,568.,319.)
	ui.rect(imagearea,Color("d3d6c6"),0)
	if photo:
		var sz:Vector2=photo.get_size()
		var height:float=sz.x*imagearea.size.y/imagearea.size.x
		ui.draw_texture_rect_region(photo,imagearea,Rect2(.0,(sz.y-height)*.46,sz.x,height))
	else:
		ui.draw_texture_rect_region(ui.CHART,imagearea,Rect2((anchor-ui.CHART_CORNER)*ui.RATIO-imagearea.size*.32,imagearea.size*.64))
	ui.wash(Rect2(x,y+218.,568.,104.),Color.TRANSPARENT,Color(.017,.046,.056,.72),true)
	# Keep the whole postcard and pair it with a nearby map at a fixed scale.
	var mapbox:=Rect2(x+580.,y+3.,258.,319.)
	var center:=mapbox.get_center()
	ui.draw_texture_rect_region(ui.CHART,mapbox,Rect2((anchor-ui.CHART_CORNER)*ui.RATIO-mapbox.size*.39,mapbox.size*.78))
	ui.draw_rect(mapbox,Color("e1d9bd36"))
	ui.rect(mapbox,Color.TRANSPARENT,0,RULE)
	ui.draw_circle(center,17.,Color(PAPER,.88))
	ui.draw_circle(center,13.,LEAF if known else CORAL)
	ui.draw_circle(center,5.,PAPER)
	ui.draw_arc(center,24.,.0,TAU,48,Color(LEAF,.55) if known else Color(CORAL,.63),1.8,true)
	ui.rect(Rect2(mapbox.position+Vector2(12.,265.),Vector2(97.,38.)),Color(PAPER,.828),3)
	ui.draw_line(mapbox.position+Vector2(24.,293.),mapbox.position+Vector2(97.24,293.),INK,2.)
	ui.txt("200 米",mapbox.position.x+24.,mapbox.position.y+286.,15,INK)
	ui.draw_marker(mapbox.end-Vector2(32.,47.),11.,LEAF,.0)
	ui.bold("北",mapbox.end.x-47.,mapbox.end.y-18.,14,INK,30.,HORIZONTAL_ALIGNMENT_CENTER)
	ui.txt(Nav.where(anchor)+"     /     "+Nav.meters(g.actor.p.distance_to(anchor)),x+28.,y+296.,19,PAPER,-1.,0,ui.FACE,true)
	badge(Vector2(x+773.,y+51.),"已记" if known else "寻访",known)
	ui.txt(current[3],x,y+386.,45,INK,-1.,0,ui.BRUSH)
	ui.lines(current[4],x+2.,y+429.,835.,21,INK,31.)
	ui.txt("已经收进手记，随时可以再去走走。" if known else "走近画面里的地点，按 Q 记下见闻。",x+2.,y+533.,17,ASH)
	ui.button("guide","带我过去   ↗",Rect2(x+611.,y+499.,227.,53.),true,false,21)

func outings(p:Vector2):
	var a=g.outings
	var info=[
		["buns","巷里送早饭","淮海路夜市    /    徒步","接过两份薛湖牛肉水煎包，穿过青石巷，把早饭送到巷口和牌坊旁。靠近时按 Q 交接。","breakfast","前往夜市取餐","deliveries","delivery_best"],
		["avenue","摩托绕新城","东方大道    /    3.62 公里","骑摩托沿文化路和永兴街绕回雪枫路。起步开始计时，依次经过 12 处标记，回到原地。","ride_loop","骑摩托出发","bike","bike_best"],
		["xing","开车兜一圈","东方大道    /    3.62 公里","坐进轿车，在同一条环线上手动驾驶。看清指引，靠右行驶，经过路口时留意红绿灯。","drive_loop","开轿车出发","car","car_best"]]
	for j in 3:
		var item:Array=info[j]
		var q:=p+Vector2(52.+452.*j,146.)
		ui.rect(Rect2(q,Vector2(429.,503.)),PAPER,6,RULE,1)
		var img=shot(item[0])
		if img:ui.draw_texture_rect(img,Rect2(q,Vector2(429.,195.)),false)
		ui.txt(item[1],q.x+23.,q.y+251.,36,INK,-1.,0,ui.BRUSH)
		ui.bold(item[2],q.x+24.,q.y+287.,17,LEAF)
		ui.lines(item[3],q.x+24.,q.y+326.,379.,18,INK,28.)
		var times:int=a.stats[item[6]]
		var rec:String="完成  %d 次      最佳  %s"%[times,Outing.format_time(a.stats[item[7]])] if times>0 else "还没有完成记录"
		ui.txt(rec,q.x+24.,q.y+420.,17,ASH)
		var r:=Rect2(q+Vector2(23.,438.),Vector2(383.,46.))
		var over:bool=ui.track(item[4],r)
		ui.rect(r,CORAL if over else INK,5)
		ui.bold(item[5],r.position.x,r.position.y+30.,19,PAPER,r.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	if a.mode!="":
		ui.bold("正在进行    "+a.row,p.x+55.,p.y+697.,21,LEAF)
		ui.button("keep_event","接着玩",Rect2(p.x+1059.,p.y+666.,147.,43.),false,true,18)
		ui.button("stop_event","结束活动",Rect2(p.x+1222.,p.y+666.,160.,43.),true,true,18)
	else:
		ui.txt("选择后直接到达起点。计时活动可以随时退出，完成后的记录会自动保存在本机。",p.x+54.,p.y+697.,18,ASH)

func photo_fit(frame:Rect2):
	if shown:
		var source:=shown.get_size()
		var sz:=source*minf(frame.size.x/source.x,frame.size.y/source.y)
		ui.draw_texture_rect(shown,Rect2(frame.get_center()-sz*.5,sz),false)

func photos(p:Vector2):
	var photo:=Rect2(p+Vector2(48.,142.),Vector2(925.,552.))
	ui.rect(photo,Color("162928"),5)
	if shown:
		photo_fit(photo.grow(-6.))
		ui.track("large",photo,false)
	elif gallery.is_empty():
		ui.txt("还没有照片",photo.position.x,p.y+390.,48,WARM,photo.size.x,HORIZONTAL_ALIGNMENT_CENTER,ui.BRUSH)
		ui.txt("漫游时按 P 取景，空格拍照",photo.position.x,p.y+445.,22,GOLD,photo.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	else:ui.txt("这张照片无法打开",photo.position.x,p.y+412.,23,WARM,photo.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	var x:=p.x+1024.
	ui.txt("我的镜头",x,p.y+207.,41,INK,-1.,0,ui.BRUSH)
	ui.salt(Vector2(x,p.y+240.),353.,ASH)
	if gallery.size()>0:
		ui.bold("第 %d / %d 张"%[at+1,gallery.size()],x,p.y+292.,21,LEAF)
		var msg:=gallery[at].trim_prefix("永城_").left(19)
		ui.txt(msg.left(10)+"    "+msg.substr(11,8).replace("-",":"),x,p.y+330.,18,ASH)
		ui.button("prev","上一张",Rect2(x,p.y+404.,169.,50.),false,false,18)
		ui.button("next","下一张",Rect2(x+184.,p.y+404.,169.,50.),false,false,18)
		ui.button("large","全屏欣赏",Rect2(x,p.y+470.,353.,52.),false,false,20)
	ui.button("folder","打开本机相册文件夹",Rect2(x,p.y+554.,353.,52.),true,false,19)
	ui.lines("照片以 PNG 格式留在本机。滚轮可切换，点击照片可放大。",x,p.y+654.,359.,17,ASH,25.)

