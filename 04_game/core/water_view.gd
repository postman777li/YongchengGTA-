class_name WaterView
extends Node

# Downscaled mirrored camera, enabled only where a ray from the viewpoint
# crosses an open water tile. Layer 2 is the water surface itself.
const Ground=preload("res://core/ground.gd")
var ground
var lamp
var camera:Camera3D
var mirror:Camera3D
var surface:ShaderMaterial
var plane:SubViewport
var clock:=.0
var material_blend:=.0
var level:=0
var enabled:=false
var old_dusk:=-5.
var last_pos:=Vector2.INF
var quality_ready:=false

func setup(scene):
	ground=scene.ground
	lamp=scene.light
	camera=scene.camera
	surface=lamp.materials[4]
	plane=SubViewport.new()
	plane.name="水岸倒影"
	plane.size=Vector2i(672,378)
	plane.render_target_update_mode=SubViewport.UPDATE_DISABLED
	plane.gui_disable_input=true
	plane.msaa_3d=Viewport.MSAA_DISABLED
	plane.positional_shadow_atlas_size=0
	plane.own_world_3d=false
	plane.world_3d=get_viewport().world_3d
	add_child(plane)
	mirror=Camera3D.new()
	mirror.cull_mask=1
	mirror.current=true
	mirror.near=.08
	mirror.far=1210.
	mirror.environment=lamp.env.duplicate()
	mirror.environment.ssao_enabled=false
	mirror.environment.ssil_enabled=false
	mirror.environment.glow_enabled=false
	mirror.environment.adjustment_enabled=false
	plane.add_child(mirror)
	surface.set_shader_parameter("mirror_tex",plane.get_texture())

func _sees_water(p:Vector2)->bool:
	if camera.position.y>134.:return false
	var kind:int=ground.terrain_code(p)
	if kind in [3,7,8,9] or Ground.in_beach(p):return true
	var eye:Vector3=-camera.global_basis.z
	var dir:=Vector2(eye.x,eye.z).normalized()
	var side:=Vector2(-dir.y,dir.x)
	for dist in [5.,12.,23.,37.,65.,93.,145.]:
		if eye.y>.33 and dist>26.:continue
		for wave in [.0,-.52,.52,1.,-1.]:
			var test:Vector2=p+(dir+side*wave)*dist
			var hit:int=ground.terrain_code(test)
			if hit not in [3,7,8,9]:continue
			if dist<24. or camera.position.y>9.:return true
			# Looking along a road, a narrow canal behind a raised bank can
			# occupy a sample in plan while its surface is fully below the
			# sight line. Allow for the camera moving during this probe.
			var visible_water:=true
			for t in [.70,.81,.895]:
				var probe:=p.lerp(test,t)
				var level0:float=ground.height(probe)
				if level0>lerpf(camera.position.y,Ground.WATER,t)+.19:
					visible_water=false
					break
			if visible_water:return true
	return false

func refresh(dt:float):
	var p:=Vector2(camera.position.x,camera.position.z)
	if p.distance_squared_to(last_pos)>625. or not quality_ready or level!=lamp.level:
		clock=-1.
		material_blend=.0
		level=lamp.level
		quality_ready=true
	clock-=dt
	if clock<=0.:
		clock=.328
		enabled=level>0 and camera.position.y>Ground.WATER+.01 and _sees_water(p)
		var real_size:=get_viewport().get_visible_rect().size
		var aspect:=real_size.x/maxf(real_size.y,1.)
		var height:=544. if level==2 else 364.
		plane.size=Vector2i(roundi(aspect*height),int(height))
	if enabled:
		var f:Basis=camera.global_basis
		var c:=camera.global_position
		c.y=Ground.WATER*2.-c.y
		var v:=Vector3(1.,-1.,1.)
		mirror.global_transform=Transform3D(Basis(f.x*v,-f.y*v,f.z*v),c)
		mirror.fov=camera.fov
		mirror.near=camera.near
		if absf(old_dusk-lamp.dusk)>.014:
			old_dusk=lamp.dusk
			mirror.environment.fog_light_color=lamp.env.fog_light_color
			mirror.environment.fog_density=lamp.env.fog_density
			mirror.environment.ambient_light_color=lamp.env.ambient_light_color
			mirror.environment.ambient_light_energy=lamp.env.ambient_light_energy
			mirror.environment.background_energy_multiplier=lamp.env.background_energy_multiplier
			mirror.environment.tonemap_exposure=lamp.env.tonemap_exposure
	last_pos=p
	material_blend=move_toward(material_blend,1. if enabled else .0,dt*4.2)
	plane.render_target_update_mode=SubViewport.UPDATE_ALWAYS if enabled or material_blend>.01 else SubViewport.UPDATE_DISABLED
	surface.set_shader_parameter("planar",material_blend)

