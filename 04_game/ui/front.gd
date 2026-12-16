extends RefCounted

# Draw all text at the game's native UI resolution. The broken brush is a
# seeded stack of individual bristle marks, never a rasterized menu.
const TITLE:Font=preload("res://assets/fonts/title.ttf")
var ui
var g
var paper:=Color("f8f7f4")
var ash:=Color("bebfbe")
var accent:=Color("ffd23e")
var twigs:=[]
var particles:=[]
var wet:={}
var last:=""
var pressed:=""
var press_age:=.0
var intro:=.0
var active_state:=""
var disabled:={}
var timing:=.0
var recent:={}
var last_pad:=false
var last_anchor:=Vector2.ZERO
var transition:=.0
var previous:=""
var visible_selection:=""
var chose:=""
var turn:=-1.

func setup(parent):
	ui=parent
	g=ui.game
	var rng:=RandomNumberGenerator.new()
	rng.seed=189491
	for i in 126:
		var f:=rng.randfn(.0,.325)
		var alpha:=rng.randf_range(.24,.9)
		var length:=rng.randf_range(.48,1.)-.27*absf(f)
		var x:=rng.randf_range(-.021,.107)+absf(f)*.033
		if i%6==0:
			length=rng.randf_range(.12,.6)
			x=rng.randf_range(.0,.48)
		var path:=PackedVector2Array()
		for j in 13:
			var t:=x+length*j/12.
			var y:=6.-8.4*t+3.3*t*t+f*(6.7-4.3*t)+rng.randf_range(-.42,.42)
			path.append(Vector2(306.*t,y))
		twigs.append([path,alpha,rng.randf_range(.34,2.6)*(1.-minf(.79,absf(f)))])
	for i in 135:
		var a:=rng.randf_range(-.02,.72)
		particles.append([Vector2(a*309.,6.6-8.*a+a*a*2.7+rng.randfn(.0,4.61-a*2.7)),rng.randf_range(.28,1.48),rng.randf_range(.14,.57)])

func scene(state:String):
	if state==active_state:return
	previous=active_state
	active_state=state
	pressed=""
	wet.clear()
	last=""
	chose=""
	disabled.clear()
	intro=.0
	transition=.287 if state in ["pause","settings","help","about","map","journal","title","bank"] else .0
	if previous not in ["startup","traveling",""] and state not in ["traveling","startup","play","photo"]:
		g._effect("ui_exit" if state=="pause" and previous!="play" else "ui_enter")

func tick(dt:float):
	timing+=dt
	intro+=dt
	transition=maxf(.0,transition-dt)
	press_age=maxf(.0,press_age-dt)
	var current:String=ui.hot if ui.hovered and ui.hot!="" else ""
	if current=="" and ui.focus<ui.active_list.size():current=ui.active_list[ui.focus]
	if current!=last:
		if last!="" and current!="" and intro>.122 and current not in disabled:g._effect("hover")
		last=current
	if current!="":wet[current]=move_toward(float(wet.get(current,0.)),1.,dt/.103)
	for k in wet.keys():
		if k!=current:
			wet[k]=move_toward(float(wet[k]),0.,dt/.083)
			if wet[k]<=0.:wet.erase(k)

func lit(id:String)->float:
	var t:=float(wet.get(id,.0))
	return 1.-pow(1.-t,3.)

func press(id:String):
	pressed=id
	press_age=.108
	if id in disabled:
		g._effect("ui_error")
	else:g._effect("click")

func release(id:String)->String:
	var value:=pressed
	pressed=""
	if id==value and not value in disabled:return value
	return ""

func sweep():
	if transition<=.0:return
	var x:=transition/.287
	ui.draw_rect(Rect2(Vector2.ZERO,ui.size),Color(.021,.021,.023,x*x*.56))
	var edge:float=(1.-x*x)*ui.size.x
	ui.wash(Rect2(edge-146.,.0,149.,ui.size.y),Color.TRANSPARENT,Color(.063,.063,.062,.11*x))

func marks(p:Vector2,amt:float,factor:=1.):
	if amt<.006:return
	var opacity:=amt*amt
	ui.draw_set_transform(p,.0,Vector2(factor*(.4+.6*amt),factor))
	for line in twigs:
		ui.draw_polyline(line[0],Color(accent,line[1]*opacity*.644),line[2],true)
	for point in particles:ui.draw_circle(point[0],point[1],Color(accent,point[2]*opacity))
	ui.draw_set_transform(Vector2.ZERO)

func chevrons(p:Vector2,amt:float,sz:=1.):
	ui.draw_set_transform(p,.0,Vector2.ONE*sz)
	for i in 2:
		var d:=Vector2((1.-amt)*13.+i*10.,.0)
		ui.draw_colored_polygon(PackedVector2Array([d+Vector2(0.,.0),d+Vector2(13.,-17.),d+Vector2(21.,-17.),d+Vector2(8.,.0),d+Vector2(21.,17.),d+Vector2(13.,17.)]),Color(accent,amt*(1. if i==0 else .58)))
	ui.draw_set_transform(Vector2.ZERO)

func rows(entries:Array,x:float,y:float,gap:float,small:=false):
	var total:=entries.size()
	for j in total:
		var v:Array=entries[j]
		var id:String=v[0]
		var title:String=v[1]
		var reason:String=v[2] if v.size()>2 else ""
		var off:=reason!=""
		var top:=y+gap*j
		var area:=Rect2(x-32.,top-gap*.469,403.,gap*.982)
		var active:bool=ui.track(id,area,not off)
		if off:disabled[id]=reason
		else:disabled.erase(id)
		var t:=lit(id)
		if active and intro<.112:t=1.
		if off:t=.0
		var push:=pressed==id
		var ready:=smoothstep(.018+j*.015,.244+j*.015,intro)
		var start:=x+8.*t-(1.-ready)*18.-(3. if push else .0)
		var size0:=roundi((25.+t*8. if small else 33.+t*19.)-(1. if push else .0))
		var color:=Color("c4c4c1").lerp(paper,t)
		if push:color=accent
		if off:color=Color("787979")
		color.a=ready
		if j<total-1:
			ui.wash(Rect2(x,top+gap*.491,313. if not small else 279.,1.03),Color(1.,1.,1.,.191*ready),Color(1.,1.,1.,.0))
		if t>.02:
			var s:=.62 if small else 1.
			marks(Vector2(x-1.*s,top+(21. if small else 32.)),t*ready,s)
			chevrons(Vector2(x-39.*s,top+2.),t*ready,.68 if small else .91)
		var at:=Vector2(roundf(start),roundf(top+size0*.36))
		var face:Font=TITLE if t>.4 else ui.font_regular
		if t>.05:
			ui.draw_string_outline(face,at+Vector2(1.,2.),title,0,-1.,size0,7,Color(.015,.015,.014,t*ready*.73))
		ui.draw_string(face,at,title,0,-1.,size0,color)
		if off:
			ui.txt(reason,x+166.,top+7.,16,accent if ui.hot==id else Color("989a99"))
		elif id=="night" and t>.16:
			ui.txt("K",x+195.,top+7.,16,Color(accent,t))

func title():
	var w:float=ui.size.x
	var h:float=ui.size.y
	var x:=maxf(91.,minf(149.,w*.067))
	var y:=clampf(h*.295,218.,h-612.)
	var available:bool=not g.store.snapshot.is_empty()
	var left:=Color(.018,.022,.027,.915)
	ui.wash(Rect2(.0,.0,w*.602,h),left,Color.TRANSPARENT)
	ui.wash(Rect2(.0,.0,w,h*.245),Color(.012,.016,.021,.47),Color.TRANSPARENT,true)
	ui.wash(Rect2(.0,h*.78,w,h*.22),Color.TRANSPARENT,Color(.011,.013,.016,.781),true)
	ui.txt("永 城 双 城",x-24.,69.,24,Color("e9e9e4"))
	ui.txt("Y O N G C H E N G",x+118.,68.,18,Color("c4c5c7"))
	var list:=[["start","继续游戏" if available else "开始游戏"],["choose","选择地点"],["settings","游戏设置"],["help","操作指南"],["about","制作信息"],["quit","退出游戏"]]
	rows(list,x,y,clampf(h*.098,81.,101.))
	var footer:String="自动存档     "+g.store.stamp+"        /        " if available else ""
	var keys:="方向键 选择      A 确认      B 返回" if last_pad else "W / S  选择       Enter  确认       ← / →  切换街景"
	ui.txt(footer+keys,x-25.,h-39.,16,Color("c6c8c8"))
	ui.txt(g.title_caption+"     /     v"+str(ProjectSettings.get_setting("application/config/version")),.0,h-39.,16,ash,w-57.,2)

func pause():
	var w:float=ui.size.x
	var h:float=ui.size.y
	var x:=maxf(86.,w*.062)
	ui.draw_rect(Rect2(.0,.0,w,h),Color(.017,.018,.021,.43))
	ui.wash(Rect2(0.,0.,w*.64,h),Color(.018,.019,.021,.963),Color.TRANSPARENT)
	ui.txt("永 城 双 城",x,64.,22,paper)
	ui.txt("暂  停",x+149.,64.,17,accent)
	var why:=""
	if g.actor.active>=0:why="请先下车"
	if g.actor.swimming:why="请先上岸"
	if g.bank.delay>.0:why=str(ceili(g.bank.delay))+" 秒后可用"
	if g.street.recover>.0:why="正在恢复"
	var entries:=[["resume","继续游戏"],["map","双城地图"],["journal","街巷手记"],["night","夜航银行" if g.bank.stage!=3 else "放弃劫案",why if g.bank.stage!=3 else ""],["photo","自由拍照"],["settings","游戏设置"],["help","操作指南"],["save","保存进度"],["title","返回主菜单"],["quit","保存并退出"]]
	rows(entries,x,h*.186,clampf(h*.071,59.,82.),true)
	ui.wash(Rect2(w-635.,.0,635.,239.),Color.TRANSPARENT,Color(0.,0.,0.,.35))
	ui.txt(ui._road,.0,76.,36,paper,w-62.,2,TITLE,true)
	ui.txt(g.nav.region+"    /    "+("夜间" if g.light.dusk>.5 else "白天"),.0,115.,19,paper,w-62.,2,ui.FACE,true)
	var label0:String="里程  "+ui.Route.meters(g.actor.travelled+g.actor.driven+g.actor.ridden)+"      地标  "+str(g.nav.visits.size())+" / "+str(g.nav.points.size())+"      脱身  "+str(g.street.escapes)
	ui.txt(label0,x,h-38.,16,ash)
	ui.txt("Esc    返回",0,h-38.,18,paper,w-65.,2,ui.FACE,true)
	if last=="night":
		ui.bold("限时行动",.0,h-185.,22,accent,w-66.,2)
		ui.txt("前往虚构的夜航银行，击中三次节拍，带走奖金。",.0,h-142.,20,paper,w-66.,2,ui.FACE,true)
		ui.txt("撤离过程中请勿传送。",.0,h-108.,18,paper,w-66.,2,ui.FACE,true)

func loading():
	var w:float=ui.size.x
	var h:float=ui.size.y
	var p:=clampf(g.percent,.0,1.)
	var loc:="永城双城"
	if g.state=="traveling":
		loc=g.arrival_name
		if loc=="" and ui.sel>=0 and ui.sel<g.nav.points.size():loc=g.nav.points[ui.sel].name
	ui.draw_rect(Rect2(Vector2.ZERO,ui.size),Color("101113"))
	var x:float=w*.067
	ui.txt(loc,x,h-166.,54,paper,-1.,0,TITLE)
	ui.txt("河 南    /    永 城",x+2.,h-120.,19,ash)
	ui.draw_rect(Rect2(x,h-82.,w-2.*x,2.),Color("404244"))
	ui.draw_rect(Rect2(x,h-82.,(w-2.*x)*p,3.),accent)
	ui.txt("%02d" % roundi(p*100.)+" %",0.,h-122.,23,accent,w-x,2,TITLE)

