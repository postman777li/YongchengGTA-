def stage(world,env):
    globals().update({k:v for k,v in env.items() if not k.startswith('__')})
    def lighting(c,title,p,rot=(0,0,0)):return spawn(c,p,rot,title,'Daylight')
    sun=lighting(u.DirectionalLight,'西南 · 日光',(128,-650,1850),(0,-42.6,42.9))
    light=sun.get_component_by_class(u.DirectionalLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    setv(light,intensity=74100.,use_temperature=True,temperature=6070.,light_source_angle=1.74,atmosphere_sun_light=True,indirect_lighting_intensity=1.12,cast_shadows=True)
    sk=lighting(u.SkyAtmosphere,'夏末 · 大气',(0,0,0))
    cloud=lighting(u.VolumetricCloud,'高云',(0,0,0))
    sky=lighting(u.SkyLight,'环境反射',(0,0,1300))
    comp=sky.get_component_by_class(u.SkyLightComponent)
    comp.set_mobility(u.ComponentMobility.MOVABLE)
    setv(comp,real_time_capture=True,intensity=1.836,lower_hemisphere_is_black=False,cast_shadows=True)
    fog=lighting(u.ExponentialHeightFog,'远景 · 空气透视',(0,0,266))
    fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
    setv(fc,fog_density=.052,fog_height_falloff=.197,start_distance=1555.,fog_max_opacity=.79)
    pp=lighting(u.PostProcessVolume,'日光 · 曝光与镜头',(105,235,195))
    setv(pp,unbound=True,priority=11.)
    settings=gv(pp,'settings')
    for k,v in dict(auto_exposure_min_brightness=12.81,auto_exposure_max_brightness=13.56,auto_exposure_bias=.12,
        bloom_intensity=.194,vignette_intensity=.234,motion_blur_amount=.174,film_grain_intensity=.025,
        scene_fringe_intensity=.041,color_saturation=u.Vector4(.975,.984,.975,.976),
        color_contrast=u.Vector4(1.003,1.012,1.006,1.027),white_temp=6500.,
        lumen_scene_lighting_quality=1.22,lumen_final_gather_quality=1.26).items():
        try:
            settings.set_editor_property('override_'+k,True);settings.set_editor_property(k,v)
        except Exception as e:log('Option',k,str(e)[:128])
    setv(pp,settings=settings)
    spawn(u.PlayerStart,(152331.,328987.,120.),(0,0,7.13),'一高 · 桥面','Player')
    if os.environ.get('YG_CAM','0')=='1':
        for idx,(x,y,z,pit,yaw,view) in enumerate([(.48,-44.1,7.35,-.952,-.45,73.4),(-7.48,-29.,1.682,4.75,10.86,75.),(.231,-51.74,8.9,-3.98,0.,56.),(3.,-14.,1.67,11.1,-19.56,75.)]):
            o=spawn(u.CameraActor,(y*100,x*100,z*100),(0,pit,yaw),f'审稿镜头 {idx+1:02}','Review')
            cc=o.get_component_by_class(u.CameraComponent)
            setv(cc,field_of_view=view,constrain_aspect_ratio=False)
            if idx==int(os.environ.get('YG_LENS','0')):
                setv(o,auto_activate_for_player=u.AutoReceiveInput.PLAYER0)
    log('Lighting ready')

