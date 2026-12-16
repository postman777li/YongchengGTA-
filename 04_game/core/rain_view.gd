extends Node
# Render only above-ground geometry. The independent reflection layer never
# contains a surface sampling this viewport. Portraits and passing cars are
# mirrored with the same pose and the same shutter time as the main frame.
const REFLECTED:=1<<9
var g
var buffer:SubViewport
var lens:Camera3D
var base:ShaderMaterial
var amount:=.0
var plane_y:=.048
var last:=Vector3.INF
var tone:=-2.
var frame:=0

func setup(scene):
	g=scene
	if RenderingServer.get_current_rendering_method()!="forward_plus":return
	base=g.light.materials[1]
	buffer=SubViewport.new()
	buffer.name="WetPavement"
	buffer.size=Vector2i(640,360)
	buffer.render_target_update_mode=SubViewport.UPDATE_DISABLED
	buffer.gui_disable_input=true
	buffer.msaa_3d=Viewport.MSAA_DISABLED
	buffer.positional_shadow_atlas_size=0
	buffer.use_debanding=false
	buffer.world_3d=get_viewport().world_3d
	add_child(buffer)
	lens=Camera3D.new()
	lens.cull_mask=REFLECTED
	lens.far=271.
	lens.current=true
	lens.environment=g.light.env.duplicate()
	lens.environment.ssao_enabled=false
	lens.environment.ssil_enabled=false
	lens.environment.glow_enabled=false
	lens.environment.ssr_enabled=false
	lens.environment.adjustment_enabled=false
	buffer.add_child(lens)
	base.set_shader_parameter("street_image",buffer.get_texture())

func refresh(dt:float):
	if not buffer:return
	var cam:Camera3D=g.camera
	var at:=cam.global_position
	var quality:int=g.light.level
	var wanted:bool=quality>0 and g.light.rain>.05 and at.y>-.04 and at.y<18. and g.state!="traveling"
	if not wanted and amount<=.0:return
	if at.distance_squared_to(last)>144.:
		amount=.0
		last=at
		plane_y=.041
	amount=move_toward(amount,1. if wanted else .0,dt*4.2)
	if amount>.0:
		var extent:=get_viewport().get_visible_rect().size
		var h:=432 if quality==2 else 292
		var size0:=Vector2i(roundi(extent.aspect()*h),h)
		if buffer.size!=size0:buffer.size=size0
		var height:=float(g.ground.height(Vector2(at.x,at.z)))
		plane_y=move_toward(plane_y,clampf(height,-.075,.163),dt*.56)
		var eye:=at
		eye.y=2.*plane_y-at.y
		var f:=cam.global_basis
		var inv:=Vector3(1.,-1.,1.)
		lens.global_transform=Transform3D(Basis(f.x*inv,-f.y*inv,f.z*inv),eye)
		lens.fov=cam.fov
		lens.near=maxf(.093,cam.near)
		if absf(tone-g.light.dusk)>.018 or frame%36==0:
			tone=g.light.dusk
			var e:Environment=g.light.env
			var r:=lens.environment
			r.fog_light_color=e.fog_light_color
			r.fog_density=e.fog_density*1.125
			r.ambient_light_color=e.ambient_light_color
			r.ambient_light_energy=e.ambient_light_energy
			r.background_energy_multiplier=e.background_energy_multiplier
			r.tonemap_exposure=e.tonemap_exposure
		frame+=1
		last=at
	buffer.render_target_update_mode=SubViewport.UPDATE_ALWAYS if amount>.0 else SubViewport.UPDATE_DISABLED
	base.set_shader_parameter("street_mix",amount)
	base.set_shader_parameter("puddle_y",plane_y)
