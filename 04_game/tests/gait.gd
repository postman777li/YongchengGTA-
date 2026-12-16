extends SceneTree
# Repeatable contact and motion tests, no save files or game assets modified.
const Walker=preload("res://core/walker.gd")
var failed:=0
var count:=0

func _initialize():
	run.call_deferred()

func check(ok:bool,reason:String):
	count+=1
	if not ok:
		if failed<8:print("FAIL ",reason)
		failed+=1

func run():
	var actor:=Walker.new()
	root.add_child(actor)
	actor.build(null)
	var worst:=.0
	var worst_foot:=.0
	var worst_shift:=.0
	for fps in [30,60,120]:
		var dt:=1./float(fps)
		actor.position=Vector3.ZERO
		actor.rotation=Vector3.ZERO
		actor.reset_pose()
		var velocity:=.0
		var prev_foot:=[Vector3.INF,Vector3.INF]
		var was_ball:=[false,false]
		var travel:=.0
		var steps0:=actor.contact_sounds
		var rows:Dictionary={}
		var speed0:=-1.
		var old_height:=.0
		for n in range(fps*15):
			var time:=n*dt
			var speed:=.0
			if time>.7 and time<3.96:speed=1.86
			elif time>4.72 and time<8.15:speed=5.48
			elif time>9.1 and time<14.24:speed=1.79
			velocity=move_toward(velocity,speed,dt*(15. if speed>2. else 10.))
			var face:=.0
			if time>10.37:face=PI*.5
			if time>11.84:face=-PI*.496
			var arc:=angle_difference(actor.rotation.y,face)
			actor.rotation.y+=clampf(arc,-dt*9.,dt*9.)
			actor.motion.intent=speed
			actor.motion.desired_turn=arc
			actor.position+=actor.basis.z*velocity*dt
			travel+=velocity*dt
			var jump:=time>13. and time<13.724
			var flying:=clampf(time-13.,.0,.724)
			actor.position.y=maxf(.0,flying*(4.87-6.725*flying)) if jump else .0
			actor.stand(dt,velocity,.0,jump,4.87-13.45*flying,.0)
			var key:=actor.motion.source
			if not rows.has(key):rows[key]=[0,.0,0,.0,.0]
			var row:Array=rows[key]
			row[0]+=1
			check(actor.pos[0].is_finite(),key+" pelvis")
			for j in [6,7,11,12,14,15,19,20]:
				check(absf(actor.pos[j].distance_to(actor.pos[j+1])-actor.offsets[j+1].length())<.0003,key+" bone length")
			if n>0:
				worst_shift=maxf(worst_shift,absf(old_height-actor.pos[0].y))
				row[4]=maxf(row[4],absf(old_height-actor.pos[0].y))
			old_height=actor.pos[0].y
			for side in 2:
				if not jump:
					var bottom:=minf(actor._support(side,false).y,actor._support(side,true).y)
					row[3]=minf(row[3],bottom)
					worst_foot=minf(worst_foot,bottom)
				if not actor.hold[side] or actor.contact[side]<.62 or jump:
					prev_foot[side]=Vector3.INF
					continue
				var sole:Vector3=actor.soles[side]
				if was_ball[side]==actor.toes[side] and prev_foot[side].is_finite():
					var slip:=sole.distance_to(prev_foot[side])
					row[1]+=slip
					row[2]+=1
					worst=maxf(worst,slip)
				prev_foot[side]=sole
				was_ball[side]=actor.toes[side]
		print("CHECK ",fps," fps • distance ",snappedf(travel,.01),"m • steps ",actor.contact_sounds-steps0," • matches ",actor.motion.search_count)
		check(actor.motion.search_count>7,"transitions")
		check(actor.contact_sounds-steps0>13,"alternating contacts")
		for k in rows:
			var r:Array=rows[k]
			if fps==60:print("  ",k," ",r[0]," frames, contact ",r[2],", mean slip mm ",snappedf(1000.*r[1]/maxi(1,r[2]),.01),", min y mm ",snappedf(r[3]*1000.,.1),", hip delta mm ",snappedf(r[4]*1000.,.1))
	print("Worst frame delta | support ",worst," m | min y ",worst_foot," m | hips ",worst_shift," m")
	check(worst_foot>-.041,"floor")
	check(worst_shift<.139,"pelvis continuity")
	actor.queue_free()
	await process_frame
	print("GAIT ",count," checks, ",failed," failed")
	quit(1 if failed else 0)

