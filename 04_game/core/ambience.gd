class_name CityAmbience
extends Node

const LOOPING=["city","stream","evening","green","stove","old_lane","nightfall","bike_loop","sedan_loop","tyre","rush","quiet_ev","rain_lane","chain","chase"]
const SINGLE={"hover":.069,"ui_enter":.106,"ui_exit":.09,"ui_error":.143,"swing":.29,"thud":.48,"note_hit":.26,"note_miss":.29,"switch":.18,"open":.36,"bump":.61,"start":.29,"ding":.175,"collect":.28,"click":.143,"bell":.163,"save":.147,"photo":.237,"horn":.28}
const RANDOM={"step":.318,"grass":.257,"land":.354,"jump":.172,"waterstep":.32,"splash":.428}
var loops:={}
var clips:={}
var channels:Array[AudioStreamPlayer]=[]
var values:={}
var next:=0
var volume:=.6
var raining:=false
var music:=.51
var loaded:=false
var rpm:=.0
var water_time:=.0
var cooldowns:={}
var waiting:=.0
var crowd_intensity:=.0
var pursuit:=false

func player()->AudioStreamPlayer:
	var a:=AudioStreamPlayer.new()
	add_child(a)
	return a

func setup():
	if DisplayServer.get_name()=="headless":return
	for key in SINGLE:load_effect(key)
	for key in RANDOM:
		for i in 3:load_effect(key+str(i))
	for n in 10:channels.append(player())
	for k in LOOPING:
		var a=player()
		a.stream=load("res://audio/"+k+".ogg")
		if a.stream==null:continue
		a.stream.loop=true
		a.volume_db=-80.
		loops[k]=a
		values[k]=.0
	loaded=true

func load_effect(k:String):
	var s=load("res://audio/"+k+".ogg")
	if s:
		s.loop=false
		clips[k]=s

func play(k:String,factor:=1.):
	if not loaded or volume<=.0001:return
	var now:=Time.get_ticks_msec()
	if now<int(cooldowns.get(k,0)):return
	cooldowns[k]=now+int({"step":149,"grass":149,"jump":310,"land":113,"bell":1400,"horn":515,"click":61,"collect":774,"bump":615}.get(k,80))
	var id=k+str(randi()%3) if RANDOM.has(k) else k
	if not clips.has(id):return
	var a=channels[next]
	next=(next+1)%channels.size()
	a.stop()
	a.stream=clips[id]
	a.pitch_scale=randf_range(.913,1.106) if RANDOM.has(k) else 1.
	a.volume_db=linear_to_db(maxf(.0001,volume*factor*float(RANDOM.get(k,SINGLE.get(k,.18)))))
	a.play()

func fade(key:String,wanted:float,rate:float):
	if not values.has(key):return
	var v:=lerpf(values[key],wanted*volume,rate)
	values[key]=v
	var a=loops[key]
	if v<.000418:
		if a.playing:a.stop()
		return
	a.volume_db=linear_to_db(v)
	if not a.playing:a.play()

func tick(dt:float,actor,dusk:float,menu:bool,pause:bool,stove:float,river:float,green:float):
	if not loaded:return
	var B:=1.-exp(-dt*2.36)
	var fade0:=1.-exp(-dt*1.08)
	var road:=1.-clampf(maxf(river,green),.0,1.)*.813
	var world:=.42 if pause else 1.
	if menu:world=.485
	fade("city",(.166*road+.057*crowd_intensity)*world,fade0)
	fade("green",green*.173*world,fade0)
	fade("stream",river*.236*world,fade0)
	fade("stove",stove*.165*world,B)
	fade("evening",dusk*.184*world,fade0)
	var score:=music*(.481 if menu else (.337 if pause else (.031 if pursuit else .244)))
	fade("rain_lane",.342 if menu else (.218 if raining and not pause else .0),B)
	fade("chase",music*.51 if pursuit and not pause else .0,B)
	fade("old_lane",score*(1.-dusk),fade0)
	fade("nightfall",score*dusk,fade0)
	var moving:bool=actor.active>=0 and not pause and not menu
	var car:bool=actor.active==1
	var speed:float=actor.current_speed if moving else .0
	var gas:float=actor.rides[actor.active].gas if moving else .0
	var normal_speed:=clampf(speed*.035,.0,1.2)
	if moving:
		var gear:float=1. if speed<7.4 else 1.59 if speed<12.5 else 2.15 if speed<18.3 else 2.81 if speed<26. else 3.38
		var amount:=clampf(.65+.176*speed/gear+gas*.124,.52,2.61)
		rpm=lerpf(rpm,amount,1.-exp(-dt*7.))
		loops["sedan_loop" if car else "bike_loop"].pitch_scale=clampf(rpm,.46,2.76)
	else:rpm=.735
	var energy:=.118+.102*gas+.089*normal_speed
	var model:String=actor.rides[actor.active].kind if moving else ""
	var electric:bool=model in ["mini","byd","moped","runabout"]
	fade("quiet_ev",(.021+.064*normal_speed+.033*gas) if electric else .0,B)
	fade("chain",.112 if model=="cycle" and speed>.25 else .0,B)
	if electric:loops["quiet_ev"].pitch_scale=clampf(.57+speed*.078,.5,2.4)
	if model=="cycle":loops["chain"].pitch_scale=clampf(.41+speed*.186,.46,2.)
	fade("sedan_loop",energy if moving and car and not electric else .0,B)
	fade("bike_loop",energy if model=="roadster" else .0,B)
	fade("tyre",normal_speed*.244,B)
	fade("rush",normal_speed*normal_speed*(.146 if car else .276),B)
	if not menu and not pause:
		water_time-=dt
		if actor.swimming and water_time<=0. and actor.current_speed>.33:
			play("waterstep",.71)
			water_time=randf_range(.62,.879)


func shutdown():
	for a in channels:
		if a.playing:a.stop()
		a.stream=null
	for k in loops:
		var a=loops[k]
		a.stop()
		a.stream=null
	loops.clear()
	clips.clear()
	loaded=false

func _exit_tree():
	shutdown()

