class_name CityWalker
extends Node3D

# Analytic two-bone IK. The hips, torso and feet are animated in local space,
# which is also used for motorcycle grips and bicycle pedals.
var hero:=false
var spine:MeshInstance3D
var head:MeshInstance3D
var waist:MeshInstance3D
var helmet:MeshInstance3D
var arms:=[]
var legs:=[]
var phase:=.0
var age:=.0
var amount:=.0
var rolling:=.0
var wading:=.0
var height_scale:=1.
var hide_head:=false
var last_step:=0
var land:=.0
var bob:=.0
var seated:=false
var body_variant:=0
var in_suit:=false
var street_top:Mesh
var street_head:Mesh
var swim_top:Mesh
var swim_head:Mesh
var maker
var packages:=[null,null]
var load_count:=0
var greeting:=.0
var reaching:=.0
func carry(n:int):
	load_count=clampi(n,0,2)
	for i in 2:
		if i<load_count and not packages[i] and maker.models.has("parcel"):
			packages[i]=maker.model("parcel",self)
		if packages[i]:packages[i].visible=i<load_count
const LEGS=["2c3943","35383e","202731","433e3d","75614c","736f63","273338","4d5555","c2b59e","242426","2b4364"]
func workwear(apron:bool):
	if hero:return
	if apron:spine.mesh=maker.models["apron"]
	else:spine.mesh=street_top

func outfit(swim_now:bool):
	if not hero or in_suit==swim_now:return
	in_suit=swim_now
	head.mesh=swim_head if in_suit else street_head
	spine.mesh=swim_top if in_suit else street_top
	spine.set_instance_shader_parameter("lacquer",Color("245961") if in_suit else Color.WHITE)

func build(stream,main_actor:=true,variant:=0,colour:=Color("a6633f")):
	hero=main_actor
	maker=stream
	body_variant=variant%8
	var shirt:String=["shirt","stripes","shirt","shirt","sportshirt","shirt"][posmod(variant/5,6)]
	spine=stream.model("jacket" if hero else shirt,self)
	street_top=spine.mesh
	if not hero:spine.set_instance_shader_parameter("lacquer",colour)
	head=stream.model("head" if hero else "localhead"+str(body_variant+1),self)
	waist=stream.model("waist",self)
	street_head=head.mesh
	if hero:
		swim_top=stream.models["swimtop"]
		swim_head=stream.models["swimhead"]
		helmet=stream.model("helmet",self)
		helmet.visible=false
	for i in 2:
		var upper=stream.model("upper_arm" if hero else "sleeve",self)
		if not hero:upper.set_instance_shader_parameter("lacquer",colour)
		arms.append([upper,stream.model("forearm" if hero else "localskin",self),stream.model("hand_r" if i==0 else "hand_l",self)])
		legs.append([stream.model("thigh",self),stream.model("shin",self),stream.model("trainer",self)])
	if not hero:
		var hue:=Color(LEGS[(variant/3)%LEGS.size()])
		for pair in legs:
			for j in [0,1]:
				pair[j].set_instance_shader_parameter("fabric",hue)
		waist.set_instance_shader_parameter("fabric",hue)
	age=fmod(variant*.836,TAU)
	phase=fmod(.1874*variant,1.)
	if not hero:
		height_scale=.91+.014*(variant%9)
		scale=Vector3(height_scale*(.91+.032*(variant%6)),height_scale,height_scale)
	stand(0.,0.,0.,false,0.,.0)

static func hinge(a:Vector3,c:Vector3,pole:Vector3,one:float,two:float)->Vector3:
	var delta:=c-a
	var length:=clampf(delta.length(),.018,one+two-.0001)
	var n:=delta.normalized()
	var d:=(length*length+one*one-two*two)/(2.*length)
	var y:=sqrt(maxf(0.,one*one-d*d))
	return a+n*d+(pole-n*pole.dot(n)).normalized()*y

static func segment(obj:Node3D,a:Vector3,b:Vector3,size0:float):
	var d:=b-a
	var orientation:=Basis(Quaternion(Vector3.DOWN,d.normalized()))
	orientation.y*=clampf(d.length()/size0,.78,1.17)
	obj.transform=Transform3D(orientation,a)

func leg(i:int,hip:Vector3,ankle:Vector3,pole:Vector3,toe:=0.,out:=.0):
	var nodes:Array=legs[i]
	var knee:=hinge(hip,ankle,pole,.424,.428)
	segment(nodes[0],hip,knee,.424)
	segment(nodes[1],knee,ankle,.428)
	nodes[2].position=ankle
	nodes[2].rotation=Vector3(toe,out,0.)

func arm(i:int,shoulder:Vector3,wrist:Vector3,pole:Vector3,hand_angle:float=0.,hand_twist:float=0.):
	var nodes:Array=arms[i]
	var elbow:=hinge(shoulder,wrist,pole,.305,.267)
	segment(nodes[0],shoulder,elbow,.305)
	segment(nodes[1],elbow,wrist,.267)
	nodes[2].position=wrist
	nodes[2].rotation=Vector3(hand_angle,hand_twist,0.)

func torso(centre:Vector3,pitch:float,twist:float,roll:float,face:float,helmet_on:=false,chin:=.0):
	waist.position=centre
	waist.rotation=Vector3(.0,-twist*.55,roll*.45)
	spine.position=centre
	spine.rotation=Vector3(pitch,twist,roll)
	head.position=centre+spine.basis*Vector3(0.,.59,.017)
	head.rotation=Vector3(pitch*.35+chin,twist*.44+face,roll*.51)
	head.visible=not helmet_on and not hide_head
	if hero:
		helmet.transform=head.transform
		helmet.visible=helmet_on and not hide_head

func stand(dt:float,speed:float,view_offset:float,jumping:bool,fall_speed:float,h2o:float)->bool:
	seated=false
	age+=dt
	var m:=minf(speed*1.36,1.)
	if jumping:m=maxf(m,.4)
	amount=lerpf(amount,m,1.-exp(-dt*14.))
	wading=lerpf(wading,h2o,1.-exp(-dt*9.))
	if hero:outfit(wading>.64)
	if wading>.886:
		swim(dt,speed)
		return false
	if jumping:
		land=minf(1.,land+dt*7.5)
	else:
		land=maxf(0.,land-dt*5.6)
	var run:=clampf((speed-1.96)*.29,.0,1.)
	var freq:=lerpf(.83,1.53,run)
	if speed<1.85:freq=maxf(.49,speed/2.08)
	elif speed<3.6:freq=speed/(2.19+.32*(speed-1.85))
	else:freq=minf(1.69,speed/3.74)
	if jumping:freq*=.24
	phase=fposmod(phase+dt*freq*amount,1.)
	var step_index:=floori(phase*2.)
	var stepped:=last_step!=step_index and amount>.6 and not jumping
	last_step=step_index
	var swing:=cos(phase*TAU)*amount
	var contact_t:=.535-.198*run
	var step_length:=clampf(speed/maxf(freq,.45)*contact_t,.12,1.25)
	var stride:=minf(.508,step_length*.47)*amount
	var bounce:=sin((phase-.045)*TAU*2.-.8)
	var rise:=lerpf(.016,.042,run)*amount
	var root_y:=.936-.056*amount-.069*run+bounce*rise+.004*sin(age*2.98)
	root_y-=land*.082
	root_y-=.066*wading
	bob=root_y-.935
	var centre:=Vector3(.019*sin(phase*TAU)*amount,root_y,-.008)
	var pitch:=.039+.169*run+.051*amount+.086*land
	var yaw:=swing*lerpf(.074,.185,run)
	torso(centre,pitch,yaw,-.038*sin(phase*TAU)*amount,clampf(view_offset,-.47,.47)+sin(age*.91)*.021,false,-.046)
	for i in 2:
		var s:=float(i*2-1)
		var t:=fposmod(phase+float(i)*.5,1.)
		var x_slide:=s*(.106-.04*amount)
		var forward:=0.
		var lift:=.0
		var tip:=.0
		if t<contact_t:
			var f:=t/contact_t
			forward=stride*(1.-2.*f)
			lift=amount*(.026*maxf(.0,1.-5.5*f)+maxf(0.,(f-.78)*.21))
			tip=lerpf(-.182,.26,f)*amount
		else:
			var f:=(t-contact_t)/(1.-contact_t)
			forward=stride*(-cos(f*PI)-.13*sin(f*TAU))
			lift=amount*pow(maxf(.0,sin(f*PI)),1.17)*(.126+.157*run)*(.99+.42*cos(f*PI))
			tip=(.62*sin(f*PI+.52)-.1)*amount*(1.+run*.85)
		var ankle:=Vector3(x_slide,.103+lift,forward)
		var hip:=centre+waist.basis*Vector3(s*.081,.0,.0)
		if land>.0:
			ankle=ankle.lerp(centre+Vector3(s*.099,-.637,s*.205-.105),land)
			tip=lerpf(tip,.58,land)
		leg(i,hip,ankle,Vector3(.13*s,.0,1.),tip,s*.086)
		var shoulder:=centre+spine.basis*Vector3(.198*s,.468,.016)
		var arm_swing:float=s*swing
		var fwd:=arm_swing*(.25+.125*run)
		var hand:=shoulder+Vector3(s*(.035+.016*amount),-.546+.069*amount+.155*run+.075*absf(swing)+.133*run*arm_swing,.055+fwd+run*.087)
		if land>.0:hand=hand.lerp(shoulder+Vector3(.26*s,-.191,s*.29),land)
		var pole:=Vector3(s*.34,-.24,-1.)
		var angle:float=-.176-fwd*.86-run*.55
		if i<load_count and packages[i] and not in_suit:
			# The wrist moves much less with a loaded hand. Let the parcel swing
			# behind each reversal and hang squarely under the strap at rest.
			var lead:=s*sin(phase*TAU-.75)*amount
			hand=shoulder+Vector3(s*(.131+.048*run),-.498+.036*run+.033*land,.136+fwd*.35)
			angle=-.309+lead*.13
			packages[i].position=hand+Vector3(.004*s,-.077,.022)
			packages[i].rotation=Vector3(lead*(.12+.149*run),.062*s,.105*s+.042*swing)
		elif i==1 and greeting>.01:
			var oscillation:=sin(age*8.18)
			hand=hand.lerp(shoulder+Vector3(.242+.107*oscillation,.228+.04*sin(age*2.76),.202),greeting)
			pole=pole.lerp(Vector3(.57,-.282,.034),greeting)
			angle=lerpf(angle,-2.94-.118*oscillation,greeting)
		elif i==0 and reaching>.01:
			hand=hand.lerp(shoulder+Vector3(-.03,-.185,.455),reaching)
			angle=lerpf(angle,-1.38,reaching)
		arm(i,shoulder,hand,pole,angle,s*.08)
	return stepped

func ride(dt:float,steering:float,speed:float,cycling:=false,pedals:=0.,scooter:=false):
	if hero:
		outfit(false)
		wading=.0
	seated=true
	age+=dt
	var centre:=Vector3(0.,.959 if cycling else .937,-.219 if cycling else -.171)
	if scooter:centre=Vector3(0.,.819,-.324)
	var t:=clampf(absf(speed)/18.,0.,1.)
	var pitch:=.254 if cycling else (.202 if scooter else .35+t*.098)
	torso(centre,pitch,-steering*.185,-steering*.052,-steering*.36,hero and not cycling,-.101)
	for i in 2:
		var s:=float(i*2-1)
		var hip:=centre+Vector3(s*.093,-.018,.003)
		var ankle:=Vector3(s*.227,.461,-.144)
		if cycling:
			ankle=Vector3(s*.132,.399+.145*s*cos(pedals),-.146+.145*s*sin(pedals))
		elif scooter:
			ankle=Vector3(s*.144,.369,.034)
		elif i==1:
			var prop:=1.-smoothstep(.28,2.1,absf(speed))
			ankle=ankle.lerp(Vector3(.332,.115,-.226),prop)
		leg(i,hip,ankle,Vector3(s*.265,.07,1.),.056,s*.05)
		var shoulder:=centre+spine.basis*Vector3(s*.198,.464,.0)
		var wrist:=Vector3(s*.282,1.084,.211+s*steering*.11)
		arm(i,shoulder,wrist,Vector3(s*.78,-.56,-.89),-1.06,s*1.37)

func swim(dt:float,speed:float):
	var a:=clampf(speed/1.67,.0,1.)
	phase=fposmod(phase+dt*(.33+.30*a),1.)
	var t:=phase*TAU
	var centre:=Vector3(.0,.924+.222*a+.017*sin(t*2.),-.187)
	var pitch:=.64+.534*a
	torso(centre,pitch,.035*sin(t),.201*cos(t)*a,.298*sin(t)*a,false,-.35)
	for i in 2:
		var s:=float(i*2-1)
		var swing:=t+i*PI
		var hip:=centre+Vector3(s*.085,-.01,.0)
		var ankle:=hip+Vector3(.06*s,-.592+.464*a+.123*sin(t*3.+s*PI*.5),-.455-.326*a)
		leg(i,hip,ankle,Vector3(s*.17,-.8,.61),1.27)
		var shoulder:=centre+spine.basis*Vector3(s*.206,.465,.0)
		var wrist:=shoulder+Vector3(s*(.081+.171*maxf(.0,sin(swing))),-.075+sin(swing)*(.105+.172*a),cos(swing)*(.264+.167*a)+.06)
		arm(i,shoulder,wrist,Vector3(s*.76,.38+.83*sin(swing),-.29),-1.02-.31*cos(swing),-s*.42)


# A gentle scoop and set-down over the hotplate, offset by vendor.
func tend(dt:float):
	age+=dt
	var cycle:=fposmod(age*.325,1.)
	var t:=cycle*TAU
	var x:=.059*sin(t)
	var pitch:=.135+.059*cos(t)
	var centre:=Vector3(x,.913+.013*sin(t),-.017)
	torso(centre,pitch,-x*1.73,.022*cos(t),.095*sin(t+.51),false,.167+.058*sin(t+.85))
	for i in 2:
		var s:=float(i*2-1)
		var ankle:=Vector3(.146*s,.104,.084*s)
		leg(i,centre+Vector3(.087*s,.0,.0),ankle,Vector3(s*.12,.0,1.),.0,.117*s)
		var shoulder:=centre+spine.basis*Vector3(.198*s,.468,.016)
		var wrist:=centre+Vector3(s*(.141+.069*sin(t+.65)),.252+.055*cos(t),.351+.056*sin(t))
		if i==0:wrist+=Vector3(.078*sin(t),.13*maxf(.0,sin(t-.22)),.103*cos(t))
		arm(i,shoulder,wrist,Vector3(.471*s,-.77,-.4),-1.13,-.32*s)

# Poses are evaluated after locomotion so contact motion keeps its footwork.
func fight(remaining:float,side0:float,guarding:=false):
	var t:=clampf((.494-remaining)/.494,.0,1.)
	var reach:=smoothstep(.08,.37,t)*(1.-smoothstep(.39,.85,t)) if not guarding else 0.
	var hip:=spine.position
	hip.y-=.065+.026*reach
	torso(hip,.12+.17*reach,-side0*(.14+.6*reach),.035*side0,.0,false,-.095)
	for i in 2:
		var s:=float(i*2-1)
		var a:=hip+spine.basis*Vector3(s*.195,.461,0.)
		var hand0:=hip+Vector3(s*(.121 if guarding else .195),.577 if guarding else .435,.297)
		if side0==s:hand0=hand0.lerp(a+Vector3(-s*.101,.038,.656),reach)
		arm(i,a,hand0,Vector3(s*.72,-.87,-.452),-.86,s*1.21)

func stagger(remaining:float):
	var t:=smoothstep(0.,.25,remaining)
	var hip:=spine.position-Vector3.UP*.157*t
	torso(hip,-.43*t,.19*t,.218*t,.172*t,false,.09)
	for i in 2:
		var s:=float(i*2-1)
		var a:=hip+spine.basis*Vector3(s*.186,.451,0.)
		arm(i,a,hip+Vector3(s*.47,.212,.286),Vector3(s*.81,-.4,-.78),-.4,s*.98)
