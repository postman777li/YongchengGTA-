extends RefCounted
const Nav=preload("res://core/guide.gd")
const Outing=preload("res://core/outings.gd")
const ORDERS=["arch_s","arch_n","wires","lane_n","alley","lane_exit","buns","second_stove","market","moat","tower","east_gate","ri_yue","lakeside","span","arena","greenring","ballgame","avenue","square","reading","xing","shore","shore2","cbd_column","cbd_bank","river_wheat","river_fan","river_circle"]
const MENU=["路上见闻","街头活动","永城相册"]
const WARM=Color("151617")
const ASH=Color("b4b4b2")
const INK=Color("f2f0ee")
const PAPER=Color("191a1c")
const LEAF=Color("ffd23e")
const RED=Color("d94433")
const CORAL=Color("ffd23e")
const GOLD=Color("ffd23e")
const CHALK=Color("b6b7ba")
const RULE=Color("ffffff29")
const NIGHT=Color("161719")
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
	mode=1 if g.outings.mode!="" or g.bank.stage==3 else 0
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
		"night":
			g.enter_state("play")
			g.bank.enter()
		"breakfast","ride_loop","drive_loop":
			if g.bank.stage!=0:
				g.ui.announce("请先完成夜航银行，或按 K 放弃本轮")
				return true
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
	var hue:=GOLD if active else INK
	ui.draw_rect(Rect2(p-Vector2(41.,19.),Vector2(82.,37.)),Color(PAPER,.94))
	ui.bold(text,p.x-38.,p.y+6.,17,hue,76.,HORIZONTAL_ALIGNMENT_CENTER)

func draw():
	if mode==2 and enlarged and shown:
		ui.draw_rect(Rect2(Vector2.ZERO,ui.size),Color("081112"))
		photo_fit(Rect2(Vector2(24.,23.),ui.size-Vector2(48.,98.)))
		for j in 3:
			ui.button(["prev","large","next"][j],["上一张","返回相册","下一张"][j],Rect2(ui.size.x*.5-258.+j*178.,ui.size.y-61.,153.,42.),j==1,false,18)
		return
	var p:Vector2=((ui.size-FP)*.5).floor()
	ui.draw_rect(Rect2(Vector2.ZERO,ui.size),Color(.037,.038,.043,.812))
	ui.wash(Rect2(Vector2.ZERO,ui.size),Color(.036,.037,.039,.96),Color(.052,.053,.054,.19))
	ui.draw_line(Vector2(.0,p.y+112.),Vector2(ui.size.x,p.y+112.),RULE,1.)
	ui.front.chevrons(p+Vector2(10.,57.),1.,.8)
	ui.txt("街巷手记",p.x+49.,p.y+77.,55,INK,-1.,0,ui.front.TITLE)
	for j in 3:
		var x:=p.x+450.+172.*j
		var over:bool=ui.track("book"+str(j),Rect2(x,p.y+17.,162.,91.),false)
		ui.bold(MENU[j],x,p.y+66.,22,GOLD if mode==j else (INK if over else CHALK),162.,HORIZONTAL_ALIGNMENT_CENTER)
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
		if i==pos or over:ui.draw_rect(r,INK if i==pos else Color("3b3c3e"))
		if i==pos:ui.draw_rect(Rect2(r.position,Vector2(4.,r.size.y)),GOLD)
		ui.txt("%02d"%(i+1),x+9.,r.position.y+30.,17,Color('565656') if i==pos else ASH)
		ui.bold(it[3],x+57.,r.position.y+31.,20,PAPER if i==pos else INK)
		var marker:=r.end-Vector2(26.,23.)
		ui.draw_circle(marker,4.97,PAPER if i==pos else GOLD if active else ASH,active,1.4,true)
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
	ui.draw_rect(mapbox,Color("18191b16"))
	ui.rect(mapbox,Color.TRANSPARENT,0,RULE)
	ui.draw_circle(center,17.,Color(PAPER,.88))
	ui.draw_circle(center,13.,LEAF if known else CORAL)
	ui.draw_circle(center,5.,PAPER)
	ui.draw_arc(center,24.,.0,TAU,48,Color('543928') if known else Color('332e23'),1.8,true)
	ui.rect(Rect2(mapbox.position+Vector2(12.,265.),Vector2(97.,38.)),Color(PAPER,.828),3)
	ui.draw_line(mapbox.position+Vector2(24.,293.),mapbox.position+Vector2(97.24,293.),INK,2.)
	ui.txt("200 米",mapbox.position.x+24.,mapbox.position.y+286.,15,INK)
	ui.draw_marker(mapbox.end-Vector2(32.,47.),11.,PAPER,.0)
	ui.bold("北",mapbox.end.x-47.,mapbox.end.y-18.,14,PAPER,30.,HORIZONTAL_ALIGNMENT_CENTER)
	ui.txt(Nav.where(anchor)+"     /     "+Nav.meters(g.actor.p.distance_to(anchor)),x+28.,y+296.,19,INK,-1.,0,ui.FACE,true)
	badge(Vector2(x+773.,y+51.),"已记" if known else "寻访",known)
	ui.txt(current[3],x,y+386.,42,INK,-1.,0,ui.front.TITLE)
	ui.lines(current[4],x+2.,y+429.,835.,21,INK,31.)
	ui.txt("已经收进手记，随时可以再去走走。" if known else "走近画面里的地点，按 Q 记下见闻。",x+2.,y+533.,17,ASH)
	ui.button("guide","导航前往   ↗",Rect2(x+611.,y+499.,227.,53.),true,false,21)

func dial(r:Rect2):
	var c:=r.get_center()
	ui.draw_rect(r,Color("1c1a16"))
	ui.wash(r,Color("674725"),Color("1f1c21"))
	for i in range(11):
		var a:=TAU*(i+.2)/11.
		ui.draw_arc(c,83.,a,a+.241,15,Color("b4914e"),1.71,true)
	for i in 60:
		var d:=Vector2.from_angle(TAU*i/60.)
		var selected:=i%5==0
		ui.draw_line(c+d*(67. if selected else 73.),c+d*77.,GOLD if selected else ASH,2.2 if selected else 1.,true)
	ui.draw_arc(c,62.,1.56,5.38,105,Color("ab8f54"),1.75,true)
	ui.draw_arc(c,62.,5.08,5.819,21,GOLD,5.1,true)
	ui.draw_circle(c+Vector2.from_angle(5.35)*62.,5.,INK)
	ui.draw_line(c,c+Vector2(-.2,-.98)*54.,INK,2.1,true)
	ui.draw_line(c,c+Vector2(.66,.63)*35.,INK,4.6,true)
	ui.draw_circle(c,4.7,GOLD)
	for side in [-1.,1.]:
		ui.draw_line(c+Vector2(97.*side,0.),c+Vector2(147.*side,0.),Color("bd9852"),1.5,true)
		ui.draw_circle(c+Vector2(98.*side,0.),2.9,GOLD)

func outings(p:Vector2):
	var a=g.outings
	var info=[
		["buns","巷里送早饭","淮海路夜市    /    徒步","接过两份水煎包，沿青石巷去牌坊。走近等候的人，按 Q 交接。","breakfast","前往夜市取餐","deliveries","delivery_best"],
		["avenue","两轮绕新城","东方大道    /    3.62 公里","骑上最近使用的两轮车，沿文化路和永兴街绕回雪枫路。经过 12 个路标，回到起点。","ride_loop","骑车出发","bike","bike_best"],
		["xing","开车兜一圈","东方大道    /    3.62 公里","坐进最近使用的汽车，手动开过同一条环线。起步计时，留意路口的信号灯。","drive_loop","开车出发","car","car_best"],
		["","夜航银行","虚构关卡    /    节奏与追逐","指针进入亮区时按空格。命中三次后带着奖金回到街头，甩开追捕。","night","放弃本轮" if g.bank.stage==3 else "进入大厅"]]
	for j in 4:
		var item:Array=info[j]
		var q:=p+Vector2(51.+340.*j,146.)
		var head:=Rect2(q,Vector2(317.,183.))
		var img=shot(item[0]) if j<3 else null
		if img:ui.draw_texture_rect(img,head,false)
		else:dial(head)
		ui.wash(Rect2(q+Vector2(0.,130.),Vector2(317.,53.)),Color.TRANSPARENT,Color(.037,.037,.04,.61),true)
		ui.txt("0"+str(j+1),q.x+14.,q.y+167.,18,INK,-1.,0,ui.font_bold,true)
		ui.txt(item[1],q.x,q.y+239.,31,INK,-1.,0,ui.front.TITLE)
		ui.bold(item[2],q.x+1.,q.y+276.,17,GOLD)
		ui.lines(item[3],q.x+1.,q.y+311.,306.,18,INK,27.)
		var rec:="需要下车后进入" if g.actor.active>=0 else "街头按 K 也可进入"
		if j<3:
			var times:int=a.stats[item[6]]
			rec="完成  %d 次     最佳  %s"%[times,Outing.format_time(a.stats[item[7]])] if times>0 else "等待首次完成"
		elif g.bank.stage==3:rec="奖金待结算   ￥%d"%g.bank.pocket
		ui.txt(rec,q.x+1.,q.y+427.,17,ASH)
		ui.button(item[4],item[5],Rect2(q+Vector2(.0,445.),Vector2(317.,48.)),false,true,19)
	if a.mode!="":
		ui.bold("正在进行    "+a.row,p.x+55.,p.y+697.,21,LEAF)
		ui.button("keep_event","接着玩",Rect2(p.x+1059.,p.y+666.,147.,43.),false,true,18)
		ui.button("stop_event","结束活动",Rect2(p.x+1222.,p.y+666.,160.,43.),true,true,18)
	else:
		ui.txt("自由漫游时，停车按 I 接单，按 Q 交接。中巴接驳、顺路载客、沿街配送     /     已完成 %d 单    ￥%d"%[a.stats.shifts,a.stats.earnings],p.x+54.,p.y+697.,18,ASH)

func photo_fit(frame:Rect2):
	if shown:
		var source:=shown.get_size()
		var sz:=source*minf(frame.size.x/source.x,frame.size.y/source.y)
		ui.draw_texture_rect(shown,Rect2(frame.get_center()-sz*.5,sz),false)

func photos(p:Vector2):
	var photo:=Rect2(p+Vector2(48.,142.),Vector2(925.,552.))
	ui.draw_rect(photo,Color("141519"))
	if shown:
		photo_fit(photo.grow(-6.))
		ui.track("large",photo,false)
	elif gallery.is_empty():
		ui.txt("还没有照片",photo.position.x,p.y+390.,48,INK,photo.size.x,HORIZONTAL_ALIGNMENT_CENTER,ui.front.TITLE)
		ui.txt("漫游时按 P 取景，空格拍照",photo.position.x,p.y+445.,22,GOLD,photo.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	else:ui.txt("这张照片无法打开",photo.position.x,p.y+412.,23,INK,photo.size.x,HORIZONTAL_ALIGNMENT_CENTER)
	var x:=p.x+1024.
	ui.txt("我的镜头",x,p.y+207.,41,INK,-1.,0,ui.front.TITLE)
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

