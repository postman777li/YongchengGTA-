extends SceneTree
const Pack=preload("res://core/archive.gd")
func _initialize():
	grow.call_deferred()

func grow():
	var stage:=SubViewport.new()
	stage.size=Vector2i(3072,3072)
	stage.transparent_bg=true
	stage.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	stage.own_world_3d=true
	stage.msaa_3d=Viewport.MSAA_4X
	root.add_child(stage)
	var cam:=Camera3D.new()
	stage.add_child(cam)
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.size=3.
	cam.position=Vector3(1.5,1.5,3.)
	cam.current=true
	var src:=ProjectSettings.globalize_path("res://../work/v3/")
	var archive:=Pack.new()
	if not archive.open(src+"nursery.yc"):quit(2);return
	var mat:=ShaderMaterial.new()
	var s:=Shader.new()
	s.code="""shader_type spatial;
	render_mode cull_disabled,unshaded;
	uniform sampler2D blade1:source_color,filter_linear;
	uniform sampler2D blade2:source_color,filter_linear;
	uniform sampler2D blade3:source_color,filter_linear;
	uniform sampler2D blade4:source_color,filter_linear;
	uniform sampler2D a1:filter_linear;
	uniform sampler2D a2:filter_linear;
	uniform sampler2D a3:filter_linear;
	uniform sampler2D a4:filter_linear;
	void fragment(){
		int k=int(UV2.x+.5);
		vec3 dye=pow(COLOR.rgb,vec3(2.18));
		vec3 c=vec3(1.);
		float a=1.;
		if(k==1){c=texture(blade1,UV).rgb; a=texture(a1,UV).r;}
		if(k==2){c=texture(blade2,UV).rgb; a=texture(a2,UV).r;}
		if(k==3){c=texture(blade3,UV).rgb; a=texture(a3,UV).r;}
		if(k==4){c=texture(blade4,UV).rgb; a=texture(a4,UV).r;}
		if (a<.48)discard;
		float f=dot(c,vec3(.26,.62,.12));
		if(k==1)dye*=clamp(.34+f*2.28,.20,1.44);
		if(k==2)dye*=clamp(.26+f*5.55,.23,1.23);
		if(k==3)dye*=clamp(.29+f*4.2,.26,1.62);
		if(k==4)dye*=.6*c+1.83*f;
		ALBEDO=dye;
	}"""
	mat.shader=s
	var k:=0
	for slug in ["shrub_03","shrub_02","grass_bermuda_01","flower_gazania"]:
		k+=1
		for role in ["diff","alpha"]:
			var p:String=src+"dl/"+slug+"_"+role+"_1k.jpg"
			var tex:=ImageTexture.create_from_image(Image.load_from_file(p))
			mat.set_shader_parameter(("a" if role=="alpha" else "blade")+str(k),tex)
	for name in archive.index:
		var obj:=MeshInstance3D.new()
		stage.add_child(obj)
		obj.mesh=Pack.create_mesh(Pack.decode_cell(archive.read(name))[0],[mat])
	for j in 5:await process_frame
	await RenderingServer.frame_post_draw
	var output:=stage.get_texture().get_image()
	var path:="res://assets/boughs.png"
	print("Boughs | ",output.get_size()," • ",output.save_png(path))
	quit()

