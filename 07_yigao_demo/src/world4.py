import sys,os,json,math,traceback,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from construct import *
import drive_setup as mobility
note=(W/'assemble4.txt').open('w',encoding='utf8')
def say(*a):
    print(*a,file=note,flush=True)
    u.log('METRO '+str(a))
def getdata(k):
    return json.loads((A/(k+'.json')).read_text('utf8'))
def forest(world,meshes,models,n):
    allpts=getdata(n)
    total=0
    for key,points in allpts.items():
        if not points:continue
        asset=meshes[key]
        spec=models[key]; dist=int(spec.get('cull_m',130)*100)
        if n=='forest':dist=int(min(dist*.91,37400))
        ft=load(path+'/Scenery/FT_'+key)
        if ft is None:ft=tools.create_asset('FT_'+key,path+'/Scenery',u.FoliageType_InstancedStaticMesh,u.FoliageType_InstancedStaticMeshFactory())
        assert ft,key
        distance=u.Int32Interval()
        setv(distance,min=int(dist*.82),max=dist)
        setv(ft,mesh=asset,cull_distance=distance,enable_density_scaling=False,enable_cull_distance_scaling=True,cast_shadow=dist>=9300 or n=='forest',mobility=u.ComponentMobility.STATIC)
        save(ft)
        transforms=[]
        for east,north,z,sx,sy,sz,yaw in points:
            tr=u.Transform()
            tr.translation=V(100*north,100*east,100*z)
            tr.scale3d=V(sy,sx,sz)
            tr.rotation=R(roll=0,pitch=0,yaw=-yaw).quaternion()
            transforms.append(tr)
        u.InstancedFoliageActor.add_instances(world,ft,transforms)
        total+=len(points)
        say('instances',key,len(points),dist)
    say('foliage',n,total)
def floor(world):
    cube=u.load_asset('/Engine/BasicShapes/Cube')
    o=place(cube,['SM_YongchengBase',690,330,-5.18,[18100,13800,1],0],True)
    cmp=gv(o,'static_mesh_component')
    cmp.set_material(0,load(path+'/Materials/M_Hedge'))
    setv(cmp,cast_shadow=False,affect_distance_field_lighting=False)
    o.set_actor_label('双城 · 远郊')
def go():
    models={};poses=[]
    for n in ['school','landmarks','v4Main','v4Front','v4Trim','flora','v4Prop']:
        data=getdata(n)
        poses.extend(data['instances'])
        models.update(data['models'])
    poses+=getdata('drivable')
    say('model types',len(models),'placements',len(poses))
    world=fresh()
    from daylight import stage
    stage(world,globals())
    floor(world)
    meshes={}
    for k in models:
        asset=load(path+'/Architecture/'+k)
        if asset is None:raise ValueError('Missing '+k)
        meshes[k]=asset
        if len(meshes)%25==0:say('loaded',len(meshes))
    mobility.prepare_vehicles(meshes)
    for i,inst in enumerate(poses):
        name=inst[0]
        asset=meshes[name]; md=models[name]
        o=place(asset,inst,md['block'])
        cmp=gv(o,'static_mesh_component')
        if name in mobility.VEHICLES:
            mobility.arm_vehicle(o)
            setv(cmp,ld_max_draw_distance=24400.)
        elif md.get('group'):
            dist={'Front':93300,'Trim':74400,'Main':228000}.get(md.get('group'),124000)
            setv(cmp,ld_max_draw_distance=float(dist))
        elif name.startswith('SM_LM_'):setv(cmp,ld_max_draw_distance=189000.)
        elif name=='SM_Crown':setv(cmp,ld_max_draw_distance=30800.)
        elif name.startswith('SM_'):setv(cmp,ld_max_draw_distance=110000.)
        if i%160==0:say('placed',i)
    mobility.spawn_driver()
    if os.environ.get('YC_SKIP_LIFE')!='1':
        from drive_life import spawn_life
        moving=spawn_life(meshes)
        say('life',str(moving)[:126])
    if os.environ.get('YC_SKIP_FOREST')!='1':
        for nm in ['forest','props']:forest(world,meshes,models,nm)
    say('ready to save',len(actors.get_all_level_actors()))
    assert u.EditorLoadingAndSavingUtils.save_map(world,path+'/Yigao')
    say('SAVED')
try:go()
except:
    say(traceback.format_exc())
    raise
finally:note.close()

