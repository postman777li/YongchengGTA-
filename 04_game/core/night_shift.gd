extends RefCounted

# A separate theatrical level. Its room, clock, currency, timing rules and
# name are all fictional. No mapped bank or real world address is used.
const Walker=preload("res://core/walker.gd")
const Fleet=preload("res://core/fleet.gd")
const CENTRE:=Vector3(.0,1630.,.0)
const CLOCK:=Vector3(0.,2.94,-6.67)
const GOLD:=Color("ffcc39")
const SILVER:=Color("fff9f0")
var g
var room:Node3D
var model
var door:Node3D
var phase:=.0
var stage:=0
var pos:=Vector2.ZERO
var entry:=Vector2.ZERO
var timer:=.0
var streak:=0
var index:=0
var misses:=0
var first_try:=true
var feedback:=.0
var angle:=.0
var aim:=.0
var radius:=.0
var kick:=.0
var elapsed:=.0
var velocity:=Vector2.ZERO
var pocket:=0
var previous_camera:=Transform3D.IDENTITY
var previous_fov:=.0
var light:=.0
var delay:=.0
var fade:=.0
var selected:=false
var taken:=false
var sign_text
var materials:={}
var target_dot
var need_prompt:=true

func _mat(tint:String,metal:=.0,glow:=.0)->StandardMaterial3D:
	var k:=tint+str(metal)+str(glow)
	if materials.has(k):return materials[k]
	var m:=StandardMaterial3D.new()
	m.albedo_color=Color(tint)
	m.metallic=metal
	m.roughness=.24 if metal>.1 else .51
	if glow>.0:
		m.emission_enabled=true
		m.emission=Color(tint)
		m.emission_energy_multiplier=glow
	materials[k]=m
	return m

func _put(mesh:Mesh,p:Vector3,c:String,metal:=.0,glow:=.0,parent:Node3D=null)->MeshInstance3D:
	var obj:=MeshInstance3D.new()
	obj.mesh=mesh
	obj.material_override=_mat(c,metal,glow)
	obj.position=p
	if parent:parent.add_child(obj)
	else:room.add_child(obj)
	return obj

func _box(p:Vector3,d:Vector3,c:String,metal:=.0,glow:=.0,parent:Node3D=null)->MeshInstance3D:
	var mesh:=BoxMesh.new()
	mesh.size=d
	return _put(mesh,p,c,metal,glow,parent)

func _disc(p:Vector3,r:float,w:float,c:String,metal:=.0,glow:=.0,parent:Node3D=null)->MeshInstance3D:
	var mesh:=CylinderMesh.new()
	mesh.top_radius=r
	mesh.bottom_radius=r
	mesh.radial_segments=64
	mesh.height=w
	var result:=_put(mesh,p,c,metal,glow,parent)
	result.rotation.x=PI*.5
	return result

func _light(p:Vector3,c:String,power:float,size:float):
	var node:=OmniLight3D.new()
	node.light_energy=power
	node.light_color=Color(c)
	node.omni_range=size
	node.position=p
	node.shadow_enabled=false
	room.add_child(node)

func _label(s:String,p:Vector3,scale0:float,c:String):
	var label:=Label3D.new()
	label.text=s
	label.font=g.ui.font_bold
	label.font_size=92
	label.pixel_size=scale0
	label.outline_size=0
	label.modulate=Color(c)
	label.position=p
	label.shaded=false
	label.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	room.add_child(label)
	return label

func build():
	room=Node3D.new()
	g.add_child(room)
	room.position=CENTRE
	room.name="NightShift"
	_box(Vector3(0.,-.23,0.),Vector3(24.,.412,31.),"141519")
	for j in range(-6,9):
		for i in range(-4,4):
			_box(Vector3((i+.5)*2.,-.066,2.*j),Vector3(1.986,.13,1.988),"393936" if (i+j)%4 else "373532",.36)
	_box(Vector3(0.,4.54,-7.45),Vector3(24.,9.48,.7),"201f20",.32)
	_box(Vector3(0.,8.71,0.),Vector3(24.,.38,31.),"181815")
	_box(Vector3(0.,-.006,3.15),Vector3(3.93,.04,14.57),"591e23")
	for s in [-1.,1.]:
		_box(Vector3(s*1.899,.016,3.11),Vector3(.038,.011,14.29),"d29c50",.51)
		_box(Vector3(s*1.832,.018,3.11),Vector3(.011,.011,14.29),"e3b15d",.51)
		_box(Vector3(s*7.72,4.08,2.),Vector3(.567,9.21,25.),"27292e")
		_box(Vector3(s*5.54,1.84,-6.95),Vector3(3.86,3.68,.4),"372824",.13)
		for j in 12:
			_box(Vector3(s*(3.61+j*.319),4.14,-6.854),Vector3(.092,8.45,.25),"684834",.36)
		for z in [-4.87,1.63,8.04]:
			_box(Vector3(s*6.83,4.18,z),Vector3(.937,8.44,1.05),"373433",.27)
			for h in [.41,.49,7.47,7.61]:
				_box(Vector3(s*6.83,h,z),Vector3(1.05,.066,1.13),"b58a52",.53)
			_box(Vector3(s*6.334,4.43,z),Vector3(.122,3.36,.148),"ffcd7b",.0,2.3)
			for j in range(2):
				_box(Vector3(s*7.357,4.8,z-1.98-j*1.95),Vector3(.05,6.66,1.86),"233244",.48,.6)
				for k in 4:_box(Vector3(s*7.28,2.17+k*1.632,z-1.98-j*1.95),Vector3(.088,.053,1.89),"957343",.51)
		# Teller desks, ledgers, lamps and queue rails on both sides.
		_box(Vector3(s*4.82,.63,-.27),Vector3(2.72,1.27,8.26),"352d28",.15)
		_box(Vector3(s*4.82,1.284,-.27),Vector3(2.91,.117,8.39),"d2b781",.37)
		for h in [.116,.27,1.042]:
			_box(Vector3(s*3.441,h,-.27),Vector3(.071,.052,8.25),"af8145",.52)
		for j in 4:
			var z:float=j*1.88-3.1
			_box(Vector3(s*4.43,1.64,z),Vector3(.169,.644,.838),"1b2227")
			_box(Vector3(s*4.326,1.659,z),Vector3(.037,.527,.716),"5a7882",.0,.6)
			_box(Vector3(s*3.77,1.363,z-.482),Vector3(.43,.061,.39),"ede8d6")
			_box(Vector3(s*3.741,1.571,z+.56),Vector3(.037,.53,.037),"d7ae68",.59)
			_box(Vector3(s*3.741,1.86,z+.56),Vector3(.331,.164,.483),"205049",.26)
			_box(Vector3(s*3.741,1.777,z+.56),Vector3(.25,.025,.431),"ffbd63",.0,2.)
			_box(Vector3(s*2.55,.55,z),Vector3(.078,1.08,.078),"d8b774",.59)
			_box(Vector3(s*2.55,.052,z),Vector3(.328,.097,.328),"67533b",.4)
			if j<3:_box(Vector3(s*2.55,.964,z+.94),Vector3(.074,.095,1.887),"702021")
		for i in range(5):
			_box(Vector3(s*(1.32+i*1.33),8.438,.0),Vector3(.075,.055,19.),"ecc380",.21,.83)
		_light(Vector3(s*3.1,3.52,-3.6),"ffb35a",2.23,9.)
		_light(Vector3(s*3.12,3.97,4.8),"88bcf5",1.15,9.)
	_box(Vector3(.0,5.76,-6.833),Vector3(14.2,.082,.199),"ebba67",.48,.38)
	_label("夜   航   银   行",Vector3(0.,7.03,-6.924),.0088,"ffd496")
	_label("N I G H T     F E R R Y      /      1 9 8 7",Vector3(0.,6.29,-6.921),.0027,"d5be94")
	_disc(CLOCK,2.573,.651,"49341e",.68)
	_disc(CLOCK+Vector3.BACK*.356,2.433,.11,"bea365",.68)
	_disc(CLOCK+Vector3.BACK*.427,2.307,.094,"171c21",.37)
	door=Node3D.new()
	room.add_child(door)
	door.position=CLOCK+Vector3.BACK*.482
	for i in range(60):
		var a:=TAU*float(i)/60.
		var b:=_box(Vector3(sin(a),cos(a),.0)*2.126,Vector3(.04,.203 if i%5==0 else .097,.087),"f9d489",.5,.38 if i%5==0 else .0,door)
		b.rotation.z=-a
	for j in range(8):
		var a:=TAU*float(j)/8.
		var f:=_box(Vector3(sin(a),cos(a),.0)*1.193,Vector3(.077,1.187,.109),"916934",.44,.0,door)
		f.rotation.z=-a
		_disc(Vector3(sin(a)*1.766,cos(a)*1.766,.068),.081,.152,"fee5ae",.45,.0,door)
	_disc(Vector3(.0,.0,.133),.707,.289,"ba8e52",.64,.0,door)
	_disc(Vector3(.0,.0,.317),.542,.129,"222632",.49,.0,door)
	_disc(Vector3(.0,.0,.469),.24,.191,"ffbd59",.28,1.36,door)
	_light(Vector3(.0,6.52,-3.85),"ffdd9d",3.7,10.77)
	target_dot=Node3D.new()
	room.add_child(target_dot)
	target_dot.position=Vector3(.0,.045,-3.41)
	for i in 28:
		var a:=TAU*i/28.
		var bit:=_box(Vector3(sin(a),.0,cos(a))*1.12,Vector3(.185,.009,.036),"ffca55",.01,2.3,target_dot)
		bit.rotation.y=a
	model=Walker.new()
	room.add_child(model)
	model.build(g.stream,true)
	room.visible=false

func enter():
	if stage==3:
		fail()
		return
	if g.actor.active>=0:
		g.ui.announce("停车下车后按 K 进入夜航银行")
		return
	if g.actor.swimming or g.street.recover>.0:
		g.ui.announce("回到地面后可进入夜航银行")
		return
	if delay>.0:
		g.ui.announce("下一场还需 "+str(ceili(delay))+" 秒")
		return
	if not room:build()
	g.outings.cancel()
	g.pilot.active=false
	g.nav.cancel()
	g.street.punch_active=false
	g.actor.action_time=.0
	previous_camera=g.camera.transform
	previous_fov=g.camera.fov
	light=g.light.dusk
	g.light.set_time(.884)
	entry=g.actor.p
	selected=false
	taken=false
	stage=1
	room.visible=true
	target_dot.visible=true
	pos=Vector2(0.,5.84)
	velocity=Vector2.ZERO
	model.rotation.y=PI
	elapsed=.0
	index=0
	misses=0
	feedback=.0
	pocket=0
	streak=0
	g.enter_state("bank")
	step(.0,Vector2.ZERO)
	g._effect("open")

func _round():
	phase=.0
	radius=[.576,.481,.389][index]
	aim=[.922,3.67,5.33][index]
	angle=aim-PI

func action():
	if stage==1 and pos.distance_to(Vector2(.0,-3.41))<=1.55:
		stage=2
		target_dot.visible=false
		timer=16.
		feedback=.0
		kick=.0
		_round()
		g._effect("ding")
	elif stage==2 and kick<=.0:
		kick=.17
		if absf(angle_difference(angle,aim))<radius:
			g._effect("note_hit")
			feedback=.28
			index+=1
			streak+=1
			pocket+=330+streak*80
			if index>=3:
				stage=4
				taken=true
				phase=.0
				g._effect("collect")
				return
			_round()
		else:
			misses+=1
			streak=0
			timer=maxf(.0,timer-1.2)
			feedback=-.4
			g._effect("note_miss")

func leave():
	if room:room.visible=false
	g.camera.transform=previous_camera
	g.camera.fov=previous_fov
	g.actor.cam_ready=false
	g.light.set_time(light)
	g.enter_state("play")
	g.black=.38
	g.street.shield=1.
	if taken:
		stage=3
		timer=105.
		g.street.alert(3.34,"夜航银行")
		g._effect("open")
		g.ui.announce("携款撤离     离开起点 240 米并甩开追捕")
	else:
		stage=0
		g.ui.announce("本次行动已结束")
	taken=false

func fail(show:=true):
	if stage==0:return
	taken=false
	if stage!=3:leave()
	stage=0
	delay=8.
	pocket=0
	if show:g.ui.announce("行动中断    本轮未结算")

func step(dt:float,input:Vector2):
	elapsed+=dt
	kick=maxf(.0,kick-dt)
	feedback=move_toward(feedback,.0,dt)
	if stage==1:
		var move:=Vector2(input.x,-input.y).limit_length(1.)*4.47
		velocity=velocity.move_toward(move,dt*22.)
		pos+=velocity*dt
		pos=pos.clamp(Vector2(-2.12,-4.52),Vector2(2.12,7.11))
		if velocity.length()>.08:model.rotation.y=lerp_angle(model.rotation.y,atan2(velocity.x,velocity.y),1.-exp(-dt*13.))
		model.position=Vector3(pos.x,.016,pos.y)
		if model.stand(dt,velocity.length(),.0,false,.0,.0):g._effect("step")
		model.visible=true
		target_dot.rotation.y=elapsed*.36
		if input.y>.1 and pos.distance_to(Vector2(.0,-3.41))<.92:action()
		g.camera.position=CENTRE+Vector3(pos.x*.74+.49,2.16,pos.y+3.87)
		g.camera.look_at(CENTRE+Vector3(pos.x*.6,1.61,pos.y-3.44))
		g.camera.fov=63.
		door.rotation.z=sin(elapsed*.8)*.091
	elif stage in [2,4]:
		model.visible=false
		phase+=dt
		timer-=dt
		g.camera.position=CENTRE+Vector3(.0,2.96,-.53)
		g.camera.look_at(CENTRE+CLOCK)
		g.camera.fov=61.-smoothstep(0.,.57,phase)*1.5
		if stage==2:
			angle=wrapf(angle+dt*[2.32,-2.96,3.54][index],.0,TAU)
			door.rotation.z=cos(elapsed)*.04
			if timer<=.0:
				taken=false
				leave()
		else:
			door.rotation.z+=dt*3.1
			if phase>1.03:leave()

func street_step(dt:float):
	delay=maxf(.0,delay-dt)
	if stage!=3:return
	timer-=dt
	if timer<=0.:
		fail()
		return
	if entry.distance_to(g.actor.p)>=240. and g.street.heat<=.0:
		var reward:=pocket+maxi(0,ceili(timer)*4)
		g.street.cash+=reward
		g.street.escapes+=1
		g.ui.announce("夜航银行    脱身成功    ＋￥"+str(reward))
		g._effect("collect")
		g._queue_save()
		pocket=0
		stage=0
		delay=36.

func draw(ui):
	var w:float=ui.size.x
	var h:float=ui.size.y
	var mid:=Vector2(w*.5,h*.5)
	ui.wash(Rect2(0,0,w,197),Color(0.,0.,0.,.9),Color.TRANSPARENT,true)
	ui.wash(Rect2(0,h-215,w,215),Color.TRANSPARENT,Color(0.,0.,0.,.94),true)
	ui.bold("夜航银行",65,79,38,SILVER)
	ui.txt("银行劫案    /    虚构任务",66,113,17,GOLD)
	ui.txt("Esc  放弃行动",0,73,18,SILVER,w-62,2)
	if stage==1:
		var d:=pos.distance_to(Vector2(0.,-3.41))
		ui.bold("向前走，进入金色圆圈" if d>1.55 else "按空格开始",0,h-88,26,SILVER,w,1)
		ui.txt("W A S D  移动",0,h-47,17,GOLD,w,1)
	elif stage==2:
		var r:=h*.302
		ui.draw_circle(mid,r+9.,Color(.025,.028,.032,.42))
		ui.draw_arc(mid,r,.0,TAU,104,Color(1.,1.,1.,.48),3.,true)
		ui.draw_arc(mid,r,aim-radius,aim+radius,32,GOLD,17.,true)
		var pointer:=Vector2.from_angle(angle)
		ui.draw_line(mid+pointer*(r-36.),mid+pointer*(r+28.),SILVER,7.,true)
		ui.draw_circle(mid+pointer*r,9.,Color.WHITE,true,-1.,true)
		ui.bold("%02d" % ceili(maxf(.0,timer)),0,76,42,GOLD,w,1)
		for i in 3:ui.draw_rect(Rect2(mid.x-74.+i*51.,95.,45.,5.),GOLD if i<index else Color(1.,1.,1.,.39))
		ui.bold("白针经过金色区间时按空格",0,h-76,26,SILVER,w,1)
		ui.txt("三次命中带走奖金    /    失误扣除 1.2 秒",0,h-38,17,SILVER,w,1)
		if feedback!=.0:
			ui.bold("命中" if feedback>0. else "错过",0,mid.y+11,33,GOLD if feedback>0. else Color("ff7357"),w,1)
	else:
		ui.bold("取得奖金   ￥"+str(pocket),0,h-85,37,GOLD,w,1)

