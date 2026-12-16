class_name CityWalker
extends Node3D

# Motion capture is sampled in metric space. Keep the pose before applying
# IK separate from the constrained result, so that a contact cannot feed
# back into itself or make a limb grow.
const Cast=preload("res://core/cast.gd")
const MotionLibrary=preload("res://core/performance.gd")
const WARDROBE=["he","jiang","chen","yu","li","office","jiang","chen","he","li","merchant"]
var motion:=MotionLibrary.new()
var model:MeshInstance3D
var skeleton:Skeleton3D
var helmet:MeshInstance3D
var maker
var ground
var hero:=false
var body_variant:=0
var height_scale:=1.
var costume:=""
var packages:=[null,null]
var load_count:=0
var greeting:=.0
var gesture_clock:=.0
var down_span:=.0
var down_last:=.0
var down_clock:=.0
var reaching:=.0
var age:=.0
var wading:=.0
var seated:=false
var bob:=.0
var detail:=true
var eye_pitch:=.0
var eye_yaw:=.0
var lean:=.0
var last_heading:=.0
var previous:=Vector3.INF
var pose_mode:=""
var last_mode:=""
var eye_cycle:=.0
var blink_delay:=.0
var salt:=.0
var hand_curl:=Vector2(-2.,-2.)
var active_q:Array[Quaternion]=[]
var blended:Array[Quaternion]=[]
var rot:Array[Quaternion]=[]
var pos:=PackedVector3Array()
var joints:=PackedVector3Array()
var offsets:=PackedVector3Array()
var parents:=PackedInt32Array()
var hips:=Vector3.ZERO
var contact:=Vector2.ZERO
var hold:=[false,false]
var toes:=[false,false]
var pins:=[Vector3.ZERO,Vector3.ZERO]
var foot_offsets:=[Vector3.ZERO,Vector3.ZERO]
var lifted:=[false,false]
var floor_y:=Vector2.ZERO
var goals:=[Vector3.ZERO,Vector3.ZERO]
var soles:=[Vector3.ZERO,Vector3.ZERO]
var reach_drop:=.0
var counterbalance:=Vector3.ZERO
var body_scale:=1.
var wet_old:=.0
var colour0:=Color.WHITE
var angular:=.0
var eye_end:=.0
var face_effort:=.0
var focus_clock:=.0
var eye_goal:=Vector2.ZERO
var eye_at:=Vector2.ZERO
var mood:=Vector4.ZERO
var was_near:=false
var impact_state:=.0
var acting:=.0
var act_pair:=1.
var block:=false
var reactive:=.0
var contact_sounds:=0
var hidden:=false
var placed:=false

func carry(n:int):
	load_count=clampi(n,0,2)
	for i in 2:
		if i<load_count and not packages[i] and maker and maker.models.has("parcel"):
			packages[i]=maker.model("parcel",self)
		if packages[i]:packages[i].visible=i<load_count

func workwear(apron:bool):
	if hero:return
	model.set_instance_shader_parameter("dye",Color("334454") if apron else colour0)
	model.set_instance_shader_parameter("tint_amount",.85 if apron else .65)

func build(stream,main_actor:=true,variant:=0,colour:=Color("a6633f")):
	hero=main_actor
	maker=stream
	body_variant=variant
	colour0=colour
	salt=fposmod(.731*variant,5.879)
	age=fposmod(variant*.836,TAU)
	blink_delay=1.82+salt*.44
	costume="lin" if hero else WARDROBE[posmod(variant,WARDROBE.size())]
	var rig:=Cast.attach(costume,self)
	model=rig.model
	skeleton=rig.skeleton
	joints=rig.joints
	offsets=rig.offsets
	parents=rig.parents
	body_scale=joints[0].y/.9697
	hips=joints[0]
	pos=joints.slice(0,22)
	rot.resize(22)
	rot.fill(Quaternion.IDENTITY)
	active_q=rot.duplicate()
	blended=active_q.duplicate()
	if not hero:
		height_scale=.958+.011*(variant%8)
		scale=Vector3(height_scale*(.945+.028*(variant%6)),height_scale,height_scale)
		model.set_instance_shader_parameter("weathering",fmod(salt,.94))
		model.set_instance_shader_parameter("dye",colour)
		model.set_instance_shader_parameter("tint_amount",.34+.112*(variant%5))
		var tone:=.61+.056*(variant%11)
		if costume=="yu":tone=.079 if variant%3!=0 else .33
		if costume=="li":tone=2.24
		model.set_instance_shader_parameter("hair_tone",tone)
	elif maker and maker.models.has("helmet"):
		helmet=maker.model("helmet",self)
		helmet.visible=false
	motion.setup(variant,body_scale)
	stand(.0,.0,.0,false,.0,.0)

func _limb(i:int):
	var parent:=parents[i]
	pos[i]=pos[parent]+rot[parent]*offsets[i]
	rot[i]=(rot[parent]*active_q[i]).normalized()

func _evaluate():
	pos[0]=hips
	rot[0]=active_q[0]
	for i in range(1,22):_limb(i)

func _set_rotation(j:int,value:Quaternion):
	rot[j]=value.normalized()
	active_q[j]=(rot[parents[j]].inverse()*rot[j]).normalized() if j else rot[j]

func _aim(j:int,direction:Vector3):
	var from:Vector3=(rot[j]*offsets[j+1]).normalized()
	var swing:=Quaternion(from,direction.normalized())
	_set_rotation(j,swing*rot[j])
	_limb(j+1)

func _chain(j:int,target:Vector3,hint:Vector3,finish:Quaternion):
	var a:=pos[j]
	var l1:=offsets[j+1].length()
	var l2:=offsets[j+2].length()
	var mid:=hinge(a,target,hint,l1,l2)
	_aim(j,mid-a)
	_aim(j+1,target-mid)
	_set_rotation(j+2,finish)
	if j==6 or j==14:_limb(j+3)

func _update_grip(side:int,amount:float):
	if absf(amount-hand_curl[side])<.038:return
	hand_curl[side]=amount
	Cast.fingers(skeleton,side,amount)

func _expression(dt:float):
	if not hero and not detail:
		if was_near:
			model.set_instance_shader_parameter("expression",Vector4.ZERO)
			model.set_instance_shader_parameter("attention",Vector2.ZERO)
			was_near=false
		return
	was_near=true
	focus_clock-=dt
	if focus_clock<=.0:
		focus_clock=.31+1.54*(.5+.5*sin(4.953*age+salt))
		eye_goal=Vector2(.128*sin(age*3.61+salt),.042*sin(age*.914+salt))
	var look:=Vector2(clampf(eye_yaw*.157,-.221,.221),eye_pitch*.15)
	if seated:look=Vector2(.0,.0)
	var work:=float(motion.running) if pose_mode=="walk" else (.746 if pose_mode=="swim" else .0)
	face_effort=lerpf(face_effort,work,1.-exp(-dt*(1.272 if work>face_effort else .337)))
	var breathing:=sin(age*(3.8+2.*face_effort)+salt)*.5+.5
	var effort:=.105+.37*face_effort+.226*motion.impact
	if pose_mode=="down":effort=.85
	if pose_mode=="drive":effort=.212
	var joy:=.076+.056*sin(.973*age+salt)+.591*greeting+.24*reaching
	var breath0:=.08*breathing+face_effort*(.314+.56*breathing)
	if pose_mode=="tend":breath0+=.45*maxf(.0,sin(age*9.314))
	var expression0:=Vector4(joy,effort,breath0,.0)
	mood=mood.lerp(expression0,1. if dt<=.0 else 1.-exp(-dt*9.))
	eye_at=eye_at.lerp(look+eye_goal*(1.-.73*work),1.-exp(-dt*42.))
	model.set_instance_shader_parameter("expression",mood)
	model.set_instance_shader_parameter("attention",eye_at)

func _finish(dt:float):
	# Quaternions are local to each joint. The root has no animated scale.
	skeleton.set_bone_pose_position(0,pos[0])
	for i in 22:skeleton.set_bone_pose_rotation(i,active_q[i])
	eye_cycle+=dt
	if eye_cycle>blink_delay+.207:
		eye_cycle=.0
		blink_delay=2.12+1.53*(sin(age*2.91+salt)*.5+.5)+salt*.17
	var blink:=eye_cycle-blink_delay
	if blink>-.06 or eye_end>0.:
		eye_end=smoothstep(.0,.066,blink)*(1.-smoothstep(.074,.173,blink))
		model.set_instance_shader_parameter("blink",eye_end)
	if absf(wet_old-wading)>.022:
		wet_old=wading
		model.set_instance_shader_parameter("damp",wading)
	_expression(dt)
	last_mode=pose_mode

func _release():
	hold[0]=false
	hold[1]=false
	for i in 2:
		foot_offsets[i]=Vector3.ZERO
		lifted[i]=false
	reach_drop=.0
	counterbalance=Vector3.ZERO
	contact=Vector2.ZERO
	floor_y=Vector2.ZERO

func reset_pose():
	motion.reset()
	previous=Vector3.INF
	_release()
	placed=false

func _support(i:int,ball:bool)->Vector3:
	var a:=8+i*8
	if ball:return pos[a+1]+rot[a+1]*Vector3(.0,-joints[a+1].y+.003,.057*body_scale)
	return pos[a]+rot[a]*Vector3(.0,-joints[a].y+.001,-.052*body_scale)

func _grounding(dt:float,xf:Transform3D,speed:float):
	var inv:=xf.affine_inverse()
	var lower:=.0
	var tilt:=absf(angular)
	var balance:=Vector3.ZERO
	var support_weight:=.0
	for i in 2:
		var h:=6+i*8
		var heel:=_support(i,false)
		var toe:=_support(i,true)
		var fwd:=toe.y<heel.y-.003 if not toes[i] else toe.y<heel.y+.006
		var point:=toe if fwd else heel
		var bottom:=minf(heel.y,toe.y)
		var actual:=xf*point
		var surface:=.0
		if hero and ground and wading<.6:
			surface=clampf(float(ground.height(Vector2(actual.x,actual.z)))-xf.origin.y,-.165,.165)
		floor_y[i]=move_toward(floor_y[i],surface,dt*2.64) if dt>0. else surface
		var weight:=contact[i]
		var locked:bool=hold[i]
		if weight<.35:lifted[i]=false
		if locked and (weight<.263 or tilt>10.5 or speed>7.):
			hold[i]=false
		elif not locked and not lifted[i] and weight>.573 and bottom<.089 and tilt<9.:
			hold[i]=true
			pins[i]=actual+xf.basis*foot_offsets[i]
		if hold[i] and locked and toes[i]!=fwd:
			var prev_point:=heel if fwd else toe
			pins[i]+=xf.basis*(point-prev_point)
		toes[i]=fwd
		# Fade the constraint over the swing instead of immediately moving
		# back to the unconstrained pose on the first airborne frame.
		var delta:Vector3=foot_offsets[i]
		if hold[i]:
			var d0:Vector3=inv*pins[i]-point
			d0.y=.0
			var margin:=lerpf(.238,.319,smoothstep(1.1,4.4,speed))
			if d0.length()>margin+.039 or (speed<.055 and d0.length()>.167):
				hold[i]=false
				lifted[i]=true
			else:
				delta=d0.limit_length(margin)*smoothstep(.227,.543,weight)
		if not hold[i]:
			delta=delta.lerp(Vector3.ZERO,1.-exp(-dt*(16.+speed*1.45)))
		foot_offsets[i]=delta
		# Keep the last few millimetres of heel and toe roll. The sole
		# cannot travel through a kerb even while the leg is in swing.
		var dy:=floor_y[i]+.001-bottom
		var stance:=smoothstep(.12,.71,weight)
		delta.y=clampf(dy if dy>.0 else dy*stance,-.139,.196)
		goals[i]=pos[h+2]+delta
		var support:=smoothstep(.16,.72,weight) if hold[i] else .0
		balance+=Vector3(delta.x,.0,delta.z)*support
		support_weight+=support
	# Let the centre of mass follow the planted foot during a hard brake.
	# This redistributes reach between pelvis, thigh and toe roll.
	balance=(balance*(.48/maxf(1.,support_weight))).limit_length(.112)
	counterbalance=counterbalance.lerp(balance,1.-exp(-dt*31.))
	for i in 2:
		var h:=6+i*8
		var stance:=smoothstep(.12,.71,contact[i])
		var d:Vector3=goals[i]-pos[h]-counterbalance
		var fully:=offsets[h+1].length()+offsets[h+2].length()-.0014
		var limit:=sqrt(maxf(.02,fully*fully-d.x*d.x-d.z*d.z))
		lower=maxf(lower,clampf(-d.y-limit,.0,.109)*stance)
	reach_drop=move_toward(reach_drop,lower,dt*(2.6 if lower>reach_drop else .51))
	var correction:=counterbalance-Vector3.UP*reach_drop
	for j in 22:pos[j]+=correction
	for i in 2:
		var h:=6+8*i
		var n:Vector3=(pos[h+2]-pos[h]).normalized()
		var hint:Vector3=(pos[h+1]-pos[h]).slide(n)
		var front:=Vector3(.132 if i==0 else -.132,.0,1.)
		hint=hint+front*.047
		_chain(h,goals[i],hint,rot[h+2])
		soles[i]=xf*_support(i,toes[i])
static func hinge(a:Vector3,c:Vector3,pole:Vector3,one:float,two:float)->Vector3:
	var delta:=c-a
	var length:=clampf(delta.length(),.018,one+two-.0001)
	var n:=delta.normalized()
	var d:=(length*length+one*one-two*two)/(2.*length)
	var y:=sqrt(maxf(0.,one*one-d*d))
	return a+n*d+(pole-n*pole.dot(n)).normalized()*y

func _hand(side:int,goal:Vector3,hint:Vector3,grip:float,weight:=1.,pitch:=.0,roll:=.0):
	var arm:=11+side*8
	var sign0:=1. if side==0 else -1.
	var point:=pos[arm+2].lerp(goal,weight)
	var orient:=(Quaternion(Vector3.RIGHT,pitch)*Quaternion(Vector3.BACK,roll*sign0)
		*Quaternion((joints[28+side*15]-joints[arm+2]).normalized(),Vector3.DOWN))
	_chain(arm,point,hint,rot[arm+2].slerp(orient,weight))
	_update_grip(side,grip)

func _props():
	for i in 2:
		var side:=1. if i==0 else -1.
		var shoulder:=pos[11+8*i]
		var wave:=sin(age*7.2+salt)
		if i<load_count and packages[i] and packages[i].visible:
			var swing:=side*sin(motion.phase*TAU-.76)*clampf(motion.last_speed*.57,.0,1.)
			var goal:=shoulder+Vector3(side*(.119+.052*motion.running),-.479+.021*motion.running,.108+.091*swing)*body_scale
			_hand(i,goal,Vector3(side*.48,-.38,-1.),.85,1.,-.32,.14)
			packages[i].position=pos[13+i*8]+Vector3(side*.0,-.079,.023)
			packages[i].rotation=Vector3(swing*(.12+.162*motion.running),.083*side,side*.106+.035*wave)
		elif i==1 and greeting>.01:
			_update_grip(i,.035)
		elif i==0 and reaching>.01:
			_hand(i,shoulder+Vector3(-.05,-.198,.428),Vector3(.35,-.67,-.9),.14,reaching,-1.19,.16)
		else:_update_grip(i,.083+.613*motion.running+.041*sin(age*2.32+side))

func _wave(dt:float):
	# Keep the gait and shoulder pivot. The captured wave supplies a single
	# spontaneously timed gesture, with a quiet gap before the next one.
	if greeting<.01:
		gesture_clock=.0
		return
	gesture_clock=fmod(gesture_clock+dt,4.8+salt*.27)
	var clip:Dictionary=Cast.clips.wave
	var time:=clampf(gesture_clock*61.,.0,float(clip.n))
	var w:=greeting*smoothstep(.0,13.,time)*(1.-smoothstep(103.,125.,time))
	if w<=.0 or load_count>1:return
	var frame:=mini(int(time),clip.n-1)
	var k:=frame*22
	for j in [2,3,4,5,18,19,20,21]:
		var target:Quaternion=clip.q[k+j].slerp(clip.q[k+j+22],time-frame)
		active_q[j]=active_q[j].slerp(target,w*(.385 if j<18 else 1.))
	_evaluate()
	# Wrist extension opens the palm towards the player.
	var dir:=(joints[43]-joints[21]).normalized()
	var wanted:=Vector3(sin((time-18.)*.31)*.295,1.,.083).normalized()
	var wrist:=Quaternion(rot[21]*dir,wanted)*rot[21]
	_set_rotation(21,rot[21].slerp(wrist,w*.84*smoothstep(14.,23.,time)*(1.-smoothstep(88.,98.,time))))

func down(dt:float,remaining:float):
	if last_mode!="down" or remaining>down_last+.06:
		down_span=maxf(.42,remaining)
		down_clock=.0
		_release()
	if helmet:helmet.visible=false
	pose_mode="down"
	age+=dt
	seated=false
	down_clock+=dt
	down_last=remaining
	var fall_time:=minf(.84,.30*down_span)
	var stand_time:=minf(2.21,.65*down_span)
	var t:=clampf(down_clock/fall_time,.0,1.)
	var u:=clampf(1.-remaining/stand_time,.0,1.)
	var lift:="rise_b" if body_variant%3==1 else "rise"
	var mirrored:=body_variant%2==1
	motion._sample("fall",t*float(Cast.clips.fall.n),1.,mirrored)
	if u>.0:
		motion._sample(lift,u*float(Cast.clips[lift].n),smoothstep(.0,.254,u),mirrored)
		motion._sample("idle",fposmod(motion.clock*60.,float(Cast.clips.idle.n)),smoothstep(.837,1.,u))
	var mix0:=smoothstep(.0,.19,t)
	hips=hips.lerp(motion.root*body_scale,mix0)
	for j in 22:active_q[j]=active_q[j].slerp(motion.q[j],mix0)
	_evaluate()
	for i in 2:_update_grip(i,.064+.09*sin(down_clock*3.11)*sin(down_clock*3.11))
	_finish(dt)

func stand(dt:float,speed:float,view_offset:float,jumping:bool,fall_speed:float,h2o:float)->bool:
	seated=false
	pose_mode="walk"
	age+=dt
	wading=lerpf(wading,h2o,1.-exp(-dt*9.))
	if wading>.886:
		swim(dt,speed)
		return false
	if helmet:helmet.visible=false
	var xf:=global_transform if is_inside_tree() else transform
	var heading:=atan2(xf.basis.z.x,xf.basis.z.z)
	var dist:=previous.distance_to(xf.origin)
	var changed:=last_mode!=pose_mode or not placed or dist>maxf(1.,dt*12.) or dt<=.0
	var delta_yaw:=.0
	if changed:
		_release()
		motion.reset()
		dist=maxf(speed*dt,.0)
		lean=.0
		angular=.0
	else:
		delta_yaw=angle_difference(last_heading,heading)
		dist=Vector2(xf.origin.x-previous.x,xf.origin.z-previous.z).length()
		if dist<.0001 and not hero:dist=speed*dt
		angular=lerpf(angular,clampf(delta_yaw/maxf(dt,.001),-12.,12.),1.-exp(-dt*24.))
	last_heading=heading
	previous=xf.origin
	motion.near=hero or detail
	var stepped:bool=motion.evaluate(dt,speed,dist,delta_yaw,jumping,fall_speed,pos)
	var fast:=float(motion.running)
	var run_effort:=smoothstep(1.38,5.5,speed)
	var gaze:=clampf(view_offset,-.78,.78)+sin(age*.87+salt)*(.042-.032*fast)
	if hero:gaze+=clampf(angular*.055,-.31,.31)
	eye_yaw=lerpf(eye_yaw,gaze,1. if changed else 1.-exp(-dt*8.7))
	lean=lerpf(lean,clampf(angular*speed*.0096,-.286,.286),1.-exp(-dt*9.2))
	var breath:=sin(age*(2.17+run_effort*1.84)+salt)
	var desired:Vector3=motion.root*body_scale
	desired.y+=breath*.0026-.041*wading
	var rate:=lerpf(48.,15.,smoothstep(.0,.09,motion.pose_bias))
	var blend:=1. if changed else 1.-exp(-dt*rate)
	hips=hips.lerp(desired,blend)
	var head_tilt:=clampf(eye_pitch,-.38,.37)+.013*breath
	for j in 22:
		var target:Quaternion=motion.q[j]
		match j:
			0:target=Quaternion(Vector3.BACK,-lean*.18)*target
			2:target=Quaternion.from_euler(Vector3(breath*.007+motion.impact*.067,eye_yaw*.104,-lean*.42))*target
			3:target=Quaternion.from_euler(Vector3(-.008*breath,eye_yaw*.097,-lean*.40))*target
			4:target=target*Quaternion.from_euler(Vector3(head_tilt*.39,eye_yaw*.275,lean*.27))
			5:target=target*Quaternion.from_euler(Vector3(head_tilt*.61,eye_yaw*.56,lean*.394))
		blended[j]=blended[j].slerp(target,blend).normalized()
		active_q[j]=blended[j]
	if greeting>.0 or gesture_clock>.0:_wave(dt)
	contact=contact.lerp(motion.contact,1. if changed else 1.-exp(-dt*66.))
	_evaluate()
	if jumping:_release()
	elif hero or detail:_grounding(dt,xf,speed)
	if load_count or greeting>.01 or reaching>.01 or hero or detail:_props()
	elif hand_curl.x<.0:
		for i in 2:_update_grip(i,.22)
	bob=pos[0].y-joints[0].y
	placed=true
	_finish(dt)
	if stepped:contact_sounds+=1
	return stepped

func nod(angle:float):
	skeleton.set_bone_pose_rotation(5,active_q[5]*Quaternion(Vector3.RIGHT,angle))

func _torso(mode:String,centre:Vector3,pitch:float,twist:float,roll:float,look:float,chin:float):
	pose_mode=mode
	if last_mode!=mode:_release()
	hips=centre
	active_q.fill(Quaternion.IDENTITY)
	active_q[0]=Quaternion.from_euler(Vector3(pitch*.34,-twist*.25,roll*.27))
	active_q[1]=Quaternion.from_euler(Vector3(pitch*.21,twist*.37,roll*.16))
	active_q[2]=Quaternion.from_euler(Vector3(pitch*.25,twist*.47,roll*.25))
	active_q[3]=Quaternion.from_euler(Vector3(pitch*.2,twist*.41,roll*.32))
	active_q[4]=Quaternion.from_euler(Vector3(chin*.48-pitch*.29,look*.38,-roll*.15))
	active_q[5]=Quaternion.from_euler(Vector3(chin*.52-pitch*.31,look*.62,-roll*.36))
	_evaluate()

func _supporting_leg(i:int,ankle:Vector3,hint:Vector3,pitch:float,yaw:=.0):
	var j:=6+i*8
	_chain(j,ankle,hint,Quaternion.from_euler(Vector3(pitch,yaw,0.)))

func ride(dt:float,steering:float,speed:float,cycling:=false,pedals:=0.,scooter:=false):
	age+=dt
	wading=.0
	seated=true
	var centre:=Vector3(.0,.946 if cycling else .912,-.205 if cycling else -.163)
	if scooter:centre=Vector3(.0,.813,-.322)
	var effort:=clampf(absf(speed)/18.,.0,1.)
	var t:=pedals if cycling else age*2.04
	var rock:=sin(t)*(.021*effort if cycling else .003)
	centre.x+=rock
	centre.y+=.006*sin(2.*t)*(.31+effort)
	var pitch:=.336 if cycling else (.262 if scooter else .352+effort*.094)
	_torso("ride",centre,pitch+sin(t*2.)*.009,-steering*.185,-steering*.082-rock,-steering*.51,-.12)
	for i in 2:
		var s:=1. if i==0 else -1.
		var ankle:=Vector3(s*.214,.456,-.149)
		var sole_angle:=.061
		if cycling:
			ankle=Vector3(s*.135,.392+.145*s*cos(pedals),-.141+.145*s*sin(pedals))
			sole_angle+=s*.096*sin(t)
		elif scooter:ankle=Vector3(s*.149,.349,.034)
		elif i==0:
			var prop:=1.-smoothstep(.28,2.1,absf(speed))
			ankle=ankle.lerp(Vector3(.321,.111,-.231),prop)
		_supporting_leg(i,ankle,Vector3(s*.283,.067,1.),sole_angle,s*.048)
		var wrist:=Vector3(s*.272,1.076,.219+s*steering*.11)
		_hand(i,wrist,Vector3(s*.77,-.52,-.83),.94,1.,-1.21,.057)
	if helmet:
		helmet.visible=not cycling
		helmet.transform=Transform3D(Basis(rot[5]),pos[5]+rot[5]*Vector3(.0,-.057,-.02))
	_finish(dt)

func swim(dt:float,speed:float):
	if helmet:helmet.visible=false
	var drive:=clampf(speed/1.67,.0,1.)
	motion.phase=fposmod(motion.phase+dt*(.33+.30*drive),1.)
	var t:float=motion.phase*TAU
	var centre:=Vector3(.0,.924+.222*drive+.017*sin(t*2.),-.187)
	_torso("swim",centre,.64+.534*drive,.056*sin(t),.214*cos(t)*drive,.317*sin(t)*drive,-.35)
	for i in 2:
		var s:=1. if i==0 else -1.
		var swing:=t+i*PI
		var ankle:=pos[6+8*i]+Vector3(.06*s,-.592+.464*drive+.123*sin(t*3.+s*PI*.5),-.455-.326*drive)
		_supporting_leg(i,ankle,Vector3(s*.17,-.8,.61),1.27)
		var wrist:=pos[11+8*i]+Vector3(s*(.081+.171*maxf(.0,sin(swing))),-.075+sin(swing)*(.105+.172*drive),cos(swing)*(.264+.167*drive)+.06)
		_hand(i,wrist,Vector3(s*.76,.38+.83*sin(swing),-.29),.025,1.,-1.02-.31*cos(swing),-.417)
	_finish(dt)

func tend(dt:float):
	age+=dt
	var t:=age*.325*TAU
	var x:=.059*sin(t)
	var centre:=Vector3(x,.918+.013*sin(t),-.017)*body_scale
	_torso("tend",centre,.137+.051*cos(t),-x*1.73,.022*cos(t),.095*sin(t+.51),.167+.058*sin(t+.85))
	for i in 2:
		var s:=1. if i==0 else -1.
		_supporting_leg(i,Vector3(.151*s,joints[8].y,.071*s),Vector3(.12*s,.0,1.),.0,.117*s)
		var wrist:=centre+Vector3(s*(.141+.069*sin(t+.65)),.239+.055*cos(t),.347+.054*sin(t))
		if i==1:wrist+=Vector3(.078*sin(t),.115*maxf(.0,sin(t-.22)),.091*cos(t))
		_hand(i,wrist,Vector3(.471*s,-.77,-.4),.313,1.,-1.13,-.32)
	_finish(dt)

func fight(remaining:float,side0:float,guarding:=false):
	var time:=clampf((.494-remaining)/.494,.0,1.)
	var clip:Dictionary=Cast.clips["punch" if side0<.0 else "jab"]
	var index:=mini(clip.n,roundi(time*float(clip.n)))
	var mix0:=smoothstep(.0,.125,time)*(1.-smoothstep(.642,1.,time)) if not guarding else .0
	if guarding:
		active_q[2]=active_q[2]*Quaternion(Vector3.RIGHT,.145)
		_evaluate()
		for i in 2:
			var s:=1. if i==0 else -1.
			_hand(i,pos[0]+Vector3(s*.123,.56,.295),Vector3(s*.73,-.87,-.42),.96)
	else:
		for j in [1,2,3,4,5,10,11,12,13,18,19,20,21]:
			active_q[j]=active_q[j].slerp(clip.q[index*22+j],mix0)
		_evaluate()
		for i in 2:_update_grip(i,.16+.82*mix0)
	_finish(.0)

func stagger(remaining:float):
	var weight:=smoothstep(.0,.27,remaining)
	active_q[1]=active_q[1]*Quaternion.from_euler(Vector3(-.24,.065,.09)*weight)
	active_q[2]=active_q[2]*Quaternion.from_euler(Vector3(-.264,.127,.142)*weight)
	active_q[4]=active_q[4]*Quaternion(Vector3.RIGHT,.154*weight)
	_evaluate()
	for i in 2:
		var s:=1. if i==0 else -1.
		_hand(i,pos[0]+Vector3(s*.485,.212,.271),Vector3(s*.81,-.4,-.78),.063,weight,-.4,.958)
	_finish(.0)

# Evaluate the seating pose in vehicle-local space. The vehicle and the
# driver share the suspension transform and the steering wheel angle.
func drive(dt:float,wheel:float,gas:float,brake:float,view_offset:float,seat_height:=.531):
	age+=dt
	wading=move_toward(wading,.0,dt*.17)
	seated=true
	if helmet:helmet.visible=false
	var reach:=.009*sin(2.2*age)
	eye_yaw=lerpf(eye_yaw,clampf(view_offset,-.89,.89),1.-exp(-dt*6.3))
	var centre:=Vector3(.384,seat_height+.003*cos(age*2.27),-.037)
	_torso("drive",centre,-.087+reach+.126*brake-.035*gas,-.039*wheel+eye_yaw*.133,wheel*.039,eye_yaw*.84-.112*wheel,.021)
	for i in 2:
		var s:=1. if i==0 else -1.
		var pedal:=clampf(gas-brake,-1.,1.) if i==1 else .0
		var shoe:=Vector3(.384+s*.122,.213-.028*pedal,.639+.057*pedal)
		_supporting_leg(i,shoe,Vector3(s*.137,1.,.227),-.34+.24*pedal,s*.084)
		var angle0:=wheel+(.176 if i==0 else PI-.176)
		var handle:=Vector3(.384,.795,.392)+Basis(Vector3.RIGHT,.257)*Vector3(.173*cos(angle0),.173*sin(angle0),.0)
		var wrist:=handle+Vector3(s*.016,-.048,-.061)
		_hand(i,wrist,Vector3(s*.465,-.957,-.48),.84,1.,-1.672,sin(angle0)*.48)
	_finish(dt)

# Entry and exit share the door arc with the vehicle. The inside foot leads,
# followed by the hips. Keep the head low under the roof rail until seated.
func board(dt:float,t:float,side0:int,from_local:Vector3,handle:Vector3):
	if t>=.999:
		drive(dt,.0,.0,.0,.0)
		return
	if helmet:helmet.visible=false
	seated=true
	age+=dt
	var s:=float(side0)
	var start:=Vector3(s*1.475,.938,-.143)
	var step:=smoothstep(.0,.243,t)
	var bend:=smoothstep(.19,.503,t)*(1.-smoothstep(.569,.835,t))
	var sit:=smoothstep(.329,.708,t)
	var under:=smoothstep(.219,.479,t)*(1.-smoothstep(.66,.859,t))
	var twist:=s*(1.-smoothstep(.294,.748,t))
	var settle:=smoothstep(.694,.98,t)
	var centre:=(from_local+Vector3.UP*.932).lerp(start,step).lerp(Vector3(s*.461,.538,-.042),sit)
	centre.x=lerpf(centre.x,.384,settle)
	centre.y-=.094*bend
	var rot0:=Quaternion(Vector3.UP,-twist*.815)
	_torso("board",centre,.47*under-.087*sit,-.23*twist,.197*s*under,-.53*twist,.168*under)
	active_q[0]=rot0*active_q[0]
	_evaluate()
	for i in 2:
		var dir:=1. if i==0 else -1.
		var inside:=dir!=s
		var leg_t:=smoothstep(.192,.584,t) if inside else smoothstep(.47,.82,t)
		var ankle:=Vector3(centre.x+dir*.148,.093,centre.z+dir*.04)
		ankle.x=lerpf(from_local.x+dir*.144,start.x+dir*.129,step)
		ankle=ankle.lerp(Vector3(s*.448+dir*.116,.208,.638),leg_t)
		ankle.y+=sin(leg_t*PI)*.249
		ankle.z+=sin(leg_t*PI)*.148
		ankle.x=lerpf(ankle.x,.384+dir*.123,settle)
		var knee:=rot0*Vector3(dir*.26,.28+.74*leg_t,1.-.47*leg_t)
		_supporting_leg(i,ankle,knee,-.294*leg_t,-twist*.41)
		var target:=pos[11+8*i]+Vector3(dir*.063,-.442,.16)
		if not inside:
			var grab:=smoothstep(.0,.176,t)*(1.-smoothstep(.423,.618,t))
			target=target.lerp(handle,grab)
			target=target.lerp(centre+Vector3(s*.35,.137,.25),bend)
		else:
			target=target.lerp(Vector3(.384+dir*.151,.834,.318),smoothstep(.241,.598,t))
		target=target.lerp(Vector3(.384+dir*.177,.78,.334),settle)
		_hand(i,target,Vector3(dir*.622,-.642,-.544),.153+.681*settle,1.,-.311-1.36*smoothstep(.23,.72,t),.116)
	_finish(dt)

