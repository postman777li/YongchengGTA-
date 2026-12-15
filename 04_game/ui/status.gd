extends RefCounted
const Fleet=preload("res://core/fleet.gd")
const Guide=preload("res://core/guide.gd")
const Heavy:Font=preload("res://assets/fonts/title.ttf")
const WHITE:=Color("faf9f4")
const GOLD:=Color("ffd23e")
const SUB:=Color("d0d1d3")
const SIGNAL:=Color("ff5541")
const DARK:=Color("141517")
const CLEAR:=Color(.0,.0,.0,.0)
var ui
var g
var around:={}
var last:=""
var time_to_label:=.0
var spots:=[]
var current_id:=-1
var current_road:=""
var announcement:=.0
var nearby_dist:=INF
var fade:=GradientTexture2D.new()

func setup(canvas):
	ui=canvas
	g=ui.game
	var soft:=Gradient.new()
	soft.offsets=PackedFloat32Array([0.,.33,.65,1.])
	soft.colors=PackedColorArray([Color.BLACK,Color(0.,0.,0.,.81),Color(0.,0.,0.,.29),Color.TRANSPARENT])
	fade.width=384
	fade.height=192
	fade.gradient=soft
	fade.fill=GradientTexture2D.FILL_RADIAL
	fade.fill_from=Vector2(.5,.5)
	fade.fill_to=Vector2(1.,.5)

func shade(x:float,y:float,rx:float,ry:float,alpha:float):
	ui.draw_texture_rect(fade,Rect2(x-rx,y-ry,rx*2.,ry*2.),false,Color(1.,1.,1.,alpha))

func update_address():
	ui.dest.load_data()
	spots.clear()
	around={}
	nearby_dist=INF
	var hero=g.actor
	var q:Vector2=hero.p
	var tag0:=0.
	for place in ui.dest.entries:
		if place.cat in ["地标","见闻","街道"]:continue
		var pos:=Guide.loc(place.p)
		var sep:=pos.distance_to(q)
		var r:float=clampf(place.get("radius",65.),18.,140.)
		if sep>maxf(r*1.83,101.):continue
		if sep<r and sep<nearby_dist:
			nearby_dist=sep
			around=place
		if sep>10. and sep<143. and place.cat!="路口":
			spots.append([sep,place,pos,4.86,0])
	# Use the actual residential blocks, schools and malls along a road.
	# The closest public gate may be several hundred metres around a corner.
	var cell:=Vector2i((q/156.).floor())
	for dx in range(-2,3):
		for dy in range(-2,3):
			for block in ui.dest.face_cells.get(cell+Vector2i(dx,dy),[]):
				var centre:Vector2=block[0]
				var sep:float=q.distance_to(centre)
				if sep>218. or sep<6.:continue
				var place:Dictionary=block[1]
				if sep<nearby_dist and sep<53.:
					around=place
					nearby_dist=sep
				var attach:float=minf(sep*.37+2.7,clampf(block[3]*.66,4.6,28.))
				spots.append([sep,place,centre,attach,int(block[2])])
	if not spots.is_empty():
		spots.sort_custom(func(a,b):return a[0]<b[0])
	var label:String=around.get("name","")
	if label!="" and label!=last and ui.label_time<.1 and time_to_label<g.elapsed and g.outings.mode=="" and g.bank.stage!=3:
		ui.location(around.name,g.nav.active_road)
		time_to_label=g.elapsed+5.5
	if ui.label_time>.0 or label=="":last=label

func spot_labels():
	var w:float=ui.size.x
	var h:float=ui.size.y
	var count:=0
	var prev:=[]
	var seen:={}
	if g.outings.mode!="":
		prev.append(Rect2(40.,180. if ui.label_time>.0 else 34.,398.,132.))
	for item in spots:
		var pos:Vector2=item[2]
		var sep:float=item[0]
		var place:Dictionary=item[1]
		if seen.has(place.name):continue
		var point:=Vector3(pos.x,g.ground.height(pos)+float(item[3]),pos.y)
		if g.camera.is_position_behind(point):continue
		var at:Vector2=g.camera.unproject_position(point)
		if not Rect2(112.,h*.217,w-224.,h*.435).has_point(at):continue
		var label:String=place.get("short",place.name)
		var distance:="约%d层"%int(item[4]) if int(item[4])>0 else Guide.meters(sep)
		var tw:float=ui.text_width(label,17,ui.font_bold)+ui.text_width(distance,15)+39.
		var r:=Rect2(at.x-tw*.5,at.y-35.,tw,30.)
		var skip:=false
		for r0 in prev:
			if r0.intersects(r):
				skip=true
				break
		if skip:continue
		if r.position.x<19. or r.end.x>w-19.:continue
		prev.append(r.grow(9.))
		seen[place.name]=true
		var alpha:=1.-smoothstep(147.,220.,sep) if int(item[4])>0 else 1.-smoothstep(97.,145.,sep)
		ui.draw_rect(r,Color(.023,.024,.026,.68*alpha))
		ui.txt(label,r.position.x+10.,at.y-14.,17,Color(WHITE,alpha),-1.,0,ui.font_bold)
		ui.txt(distance,r.position.x,at.y-15.,15,Color(GOLD,alpha),tw-10.,2)
		var p:=at+Vector2(.0,2.)
		ui.draw_colored_polygon(PackedVector2Array([p+Vector2(-5.,-5.),p+Vector2(5.,-5.),p+Vector2(0.,1.)]),Color(GOLD,alpha))
		count+=1
		if count>=2:return

func tag(health:float):
	var height:float=ui.size.y
	var enabled:bool=g.store.config.map and g.nav.show_way
	var x:=52.
	var y:=height-37.
	if enabled:
		ui.minimap(Vector2(150.,height-165.),103.)
		shade(94.,height-41.,308.,81.,.75)
		ui.txt(ui._road,x,height-48.,19,WHITE,297.,0,Heavy,true)
	else:
		shade(111.,height-49.,284.,86.,.58)
		ui.txt(ui._road,x,height-49.,19,WHITE,282.,0,Heavy,true)
	ui.draw_rect(Rect2(x-2.,y-2.,202.,10.),Color(.04,.04,.04,.74))
	ui.draw_rect(Rect2(x,y,198.,6.),Color(.49,.5,.49,.39))
	ui.draw_rect(Rect2(x,y,198.*clampf(health/100.,.0,1.),6.),SIGNAL if health<26. else GOLD)
	for i in [1,2,3]:ui.draw_rect(Rect2(x+i*49.5,y,1.7,6.),DARK)
	if health<99.:
		ui.txt(str(roundi(health)),x+211.,y+8.,17,SIGNAL if health<26. else WHITE,-1.,0,Heavy,true)

func top_right():
	var w:float=ui.size.x
	var h:float=ui.size.y
	var a=g.actor
	var st=g.street
	var nav=g.nav
	var danger:bool=st.heat>.0
	shade(w-82.,76. if danger else 42.,326.,158. if danger else 109.,.62)
	ui.txt("￥ "+str(st.cash),0.,63.,28,WHITE,w-54.,2,Heavy,true)
	if danger:
		var x:=w-236.
		var ceil0:=ceili(st.heat)
		for i in 5:
			var p:=Vector2(x+i*38.,87.)
			var shape:=PackedVector2Array([p+Vector2(.0,8.),p+Vector2(6.,-8.),p+Vector2(32.,-8.),p+Vector2(26.,8.)])
			var color:=GOLD if st.watch<=0. else SIGNAL
			ui.draw_colored_polygon(shape,color if i<ceil0 else Color(.06,.07,.072,.65))
			if i<ceil0:ui.draw_line(p+Vector2(5.,5.),p+Vector2(9.,-5.),DARK,1.6,true)
		ui.txt("追捕    "+st.reason,0,121.,17,WHITE,w-53.,2,ui.FACE,true)
		if st.catches>0.:
			ui.draw_rect(Rect2(x,132.,184.,4.),Color(.035,.035,.04,.71))
			ui.draw_rect(Rect2(x,132.,184.*st.catches,4.),SIGNAL)
			ui.txt("即将被拦下",0.,161.,17,SIGNAL,w-54.,2,Heavy,true)
	if nav.target!=-1 and nav.show_way:
		var y:=192. if danger else 105.
		shade(w-145.,y+14.,418.,111.,.69)
		var p:=Vector2(w-333.,y+2.)
		ui.draw_marker(p,18.,GOLD,nav.bearing-a.view)
		ui.txt(nav.instruction+"    "+Guide.meters(nav.next_m),0,y+4,24,WHITE,w-55.,2,Heavy,true)
		ui.txt(nav.destination+"     "+Guide.meters(nav.remain),0,y+37,17,SUB,w-55.,2,ui.FACE,true)
		if g.pilot.active:
			ui.txt("等候绿灯      T 接管" if g.pilot.detected_red and a.current_speed<.4 else "辅助驾驶      T 接管",0,y+71.,18,GOLD,w-55.,2,ui.font_bold,true)

func speedometer():
	var w:float=ui.size.x
	var h:float=ui.size.y
	var a=g.actor
	var v=a.rides[a.active]
	var speed:=roundi(absf(v.velocity)*3.6)
	var gear:="R" if v.velocity<-.16 else ("P" if absf(v.velocity)<.05 else "D")
	if v.kind=="cycle":gear=""
	shade(w-92.,h-91.,364.,213.,.71)
	ui.txt(v.title(),0.,h-152.,19,WHITE,w-55.,2,ui.font_bold,true)
	ui.txt("%03d" % speed if speed>=100 else str(speed),.0,h-75.,72,WHITE,w-114.,2,Heavy,true)
	ui.txt(gear,0.,h-101.,26,GOLD,w-53.,2,Heavy,true)
	ui.txt("km/h",0,h-75.,17,SUB,w-53.,2,ui.font_bold,true)
	var t:=clampf(speed/(3.6*v.engine_limit),.0,1.)
	for j in 28:
		var p:=Vector2(w-278.+j*8.,h-43.)
		var paint:Color=(SIGNAL if v.braking else GOLD) if (j+.25)/28.<t else Color(1.,1.,1.,.321)
		ui.draw_line(p,p+Vector2(2.,-7. if j%7 else -11.),paint,4.,true)

func header():
	if ui.label_time<=.01:return
	var alpha:=clampf(minf(ui.label_time*1.36,(4.28-ui.label_time)*3.6),.0,1.)
	var x:=46.+12.*alpha
	shade(126.,82.,492.,142.,.64*alpha)
	ui.draw_rect(Rect2(x,41.,41.,3.),Color(GOLD,alpha))
	ui.txt(ui.label,x,92.,38 if ui.label.length()<13 else 29,Color(WHITE,alpha),565.,0,Heavy,true)
	if ui.label_sub!="":ui.txt(ui.label_sub,x+3.,126.,17,Color(SUB,alpha),-1.,0,ui.FACE,true)

func feedback():
	var a=g.actor
	var st=g.street
	var w:float=ui.size.x
	var h:float=ui.size.y
	if st.bleed>.0:
		var c:=Color(.51,.032,.014,st.bleed*.59)
		ui.wash(Rect2(.0,.0,188.,h),c,CLEAR)
		ui.wash(Rect2(w-188.,.0,188.,h),CLEAR,c)
		ui.wash(Rect2(.0,.0,w,125.),c,CLEAR,true)
		ui.wash(Rect2(.0,h-128.,w,128.),CLEAR,c,true)
	if st.recover>.0:
		ui.draw_rect(Rect2(.0,.0,w,h),Color(.016,.015,.015,.61))
		ui.txt("被拦下了" if st.arrest else "体力耗尽",69.,h*.67,63,WHITE,-1.,0,Heavy,true)
		ui.txt("正在重新出发",73.,h*.67+61.,23,GOLD,-1.,0,ui.font_bold,true)
		return
	if a.guard:ui.txt("防守",.0,h-122.,20,GOLD,w,1,ui.font_bold,true)
	if g.bank.stage==3:
		var b=g.bank
		var m:=ceili(maxf(0.,240.-b.entry.distance_to(a.p)))
		var y:=201. if ui.label_time>.0 else 83.
		shade(143.,y+7.,375.,104.,.75)
		ui.txt("夜航银行   /   "+str(ceili(b.timer))+" 秒",54,y,24,GOLD,-1.,0,Heavy,true)
		ui.txt("距撤离范围还有 "+str(m)+" 米" if m>0 else "摆脱追捕，保住奖金",54,y+35,19,WHITE,-1.,0,ui.font_bold,true)

func hints():
	var a=g.actor
	var h:float=ui.size.y
	var w:float=ui.size.x
	var nav=g.nav
	var c=g.store.config
	var st=g.street
	if st.recover>0. or ui.flash_time>.0:return
	if a.active>=0:
		if g.outings.mode=="lap" and not g.outings.running:ui.prompt("W","起步计时",h-76.)
		elif g.outings.mode=="shift" and g.outings.prompt!="":
			ui.prompt("X" if ui.front.last_pad else "Q",g.outings.prompt,h-78.)
		elif c.help and a.current_speed<1.29 and not g.pilot.active and g.outings.mode=="":
			if ui.front.last_pad:ui.prompt("Y","下车      RB 接单      X 鸣笛",h-79.)
			else:ui.prompt("F","下车     I 接单     T 辅助驾驶     L 换漆",h-79.)
	elif g.outings.mode=="breakfast":
		if g.outings.prompt!="":ui.prompt("Q",g.outings.prompt,h-78.)
	elif a.swimming or a.wet>.03:ui.prompt("R","回到岸边",h-79.)
	elif not st.closest.is_empty():
		var own:bool=st.closest.has("own")
		ui.prompt("F",("上车    " if own else "接管    ")+Fleet.named(st.closest.kind),h-80.)
	elif st.health<34.:ui.prompt("U","喝汤恢复体力    ￥35",h-79.)
	elif ui._place_near>=0:ui.prompt("Q",g.ground.guide.event[ui._place_near][3]+"   ·   查看",h-77.)
	elif not around.is_empty() and nearby_dist<46. and c.help and ui.label_time<2.7:
		ui.prompt("Q","了解"+str(around.get("short",around.name)),h-78.)
	elif c.help and g.elapsed<34.:
		var text:String=["WASD 移动     Shift 奔跑     空格 跳跃","M 地图与传送      F 接管车辆      B 街巷手记","左键 出拳     右键 防守     K 夜航银行","N 昼暮      Y 阵雨     F1 操作指南"][mini(3,floori(g.elapsed/8.5))]
		ui.txt(text,.0,h-49.,18,WHITE,w,1,ui.font_bold,true)

func draw():
	var a=g.actor
	var w:float=ui.size.x
	var h:float=ui.size.y
	if g.store.config.help and g.nav.show_way:spot_labels()
	if g.street.recover<=0.:
		tag(g.street.health)
		header()
		top_right()
		if g.outings.mode!="":ui.outing_display()
		if a.active>=0:speedometer()
		hints()
	feedback()
	if ui.saved_anim>.01:
		var p:=Vector2(w-66.,h-205. if a.active>=0 else h-58.)
		ui.draw_arc(p,10.7,ui.elapsed*5.,ui.elapsed*5.+4.8,21,Color(GOLD,minf(1.,ui.saved_anim)),2.34,true)
	if g.store.config.show_fps:
		var info:="%.0f FPS    %.1f ms    %d 区块"%[Engine.get_frames_per_second(),g.frame_ms,g.stream.placed.size()]
		ui.txt(info,21.,22.,15,WHITE,-1.,0,ui.FACE,true)

