"""Install seated poses in BP_DriveSystem without changing the level or Tick entry.
Run rider_export.py in Blender, then Invoke-YigaoEditor rider_build Rider.
The structural change is saved only after a successful Blueprint compile.
"""
from pathlib import Path
import sys,math,traceback,shutil,json,os
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unreal as u
import construct as c
import drive_build as g
from drive_setup import DRIVER
from drive_build import output,check,cmd,call,wire,val,branch,get,choose
lib=u.BlueprintEditorLibrary
ed=u.EditorAssetLibrary
DIR=c.W/'rider'
DIR.mkdir(parents=True,exist_ok=True)
marker='Yongcheng two-wheel rider v1'
def log(*v):g.log(*v)
def materials():
    report=json.loads((DIR/'poses.json').read_text('utf8'))
    result={}
    for style in ('Step','Scooter','Cycle'):
        name='SM_YCRider_'+style
        asset='/Game/Yigao/Mobility/'+name
        mesh=c.load(asset)
        if not mesh or os.getenv('YC_RIDER_FORCE'):
            task=c.task(DIR/(name+'.fbx'),'Mobility',name,True)
            opts=c.gv(c.gv(task,'options'),'static_mesh_import_data')
            c.setv(opts,distance_field_resolution_scale=.035)
            mesh=c.run([task])[0]
        assert isinstance(mesh,u.StaticMesh) and mesh.get_name()==name
        slots=list(c.gv(mesh,'static_materials'))
        refs=[]
        for i,s in enumerate(slots):
            key=str(c.gv(s,'material_slot_name')).split('.')[0]
            if key not in report[style]['slots']:key=report[style]['slots'][i]
            m=c.load('/Game/Yigao/Materials/M_'+key)
            assert m,(key,i)
            mesh.set_material(i,m)
            refs.append(key)
        assert 'YC_Skin' in refs and 'YC_Coat' in refs and 'YC_Denim' in refs
        assert 46.<mesh.get_bounds().box_extent.z<100.,mesh.get_bounds()
        assert c.save(mesh)
        result[style]=mesh
        log('Prepared',style,len(slots),mesh.get_bounds())
    return result
def component(bp,mesh):
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    f=u.SubobjectDataBlueprintFunctionLibrary
    def items():
        for h in sub.k2_gather_subobject_data_for_blueprint(bp):
            d=f.get_data(h)
            yield h,d,f.get_object_for_blueprint(d,bp)
    def locate():
        for h,d,o in items():
            if isinstance(o,u.StaticMeshComponent):
                return str(f.get_variable_name(d)),o
        return None
    current=locate()
    if current is None:
        allitems=list(items())
        parent=next((h for h,d,o in allitems if f.is_root_component(d)),allitems[0][0])
        args=u.AddNewSubobjectParams(parent_handle=parent,new_class=u.StaticMeshComponent,blueprint_context=bp)
        handle,reason=sub.add_new_subobject(args)
        log('Create component',reason)
        assert f.is_valid(f.get_data(handle)),reason
        try:sub.rename_subobject(handle,'YCRiderMesh')
        except Exception as err:log('Using generated component name',err)
        assert lib.compile_blueprint(bp)
        current=locate()
    assert current,'Rider template not found'
    member,template=current
    assert member and member!='None'
    template.modify()
    template.set_mobility(u.ComponentMobility.MOVABLE)
    template.set_static_mesh(mesh)
    template.set_collision_profile_name('NoCollision')
    template.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    template.set_visibility(False,False)
    c.setv(template,generate_overlap_events=False,cast_shadow=True)
    log('Template',member,template.get_path_name(),c.gv(template,'visible'))
    bp.modify()
    assert lib.compile_blueprint(bp)
    return member
def hidden_nodes():
    found={}
    for n in g.g.list_all_nodes():
        if n.get_class().get_name()!='K2Node_CallFunction':continue
        p=n.find_input_pin('bNewHidden')
        if not p or not p.is_valid():continue
        key=str(p.get_pin_value()).lower() in ('1','true')
        assert key not in found,'Ambiguous player visibility paths'
        found[key]=n
    assert len(found)==2,'Expected the original character visibility commands'
    return found[True],found[False]
def splice(n):
    src=check(n,'then',True)
    links=src.list_connected_pins()
    assert len(links)==1,(n,len(links))
    old=links[0]
    src.break_single_pin_link(old)
    return output(n,'then'),old
def resume(execs,old):
    for e in execs:
        out=check(*e,True)
        assert out.try_create_connection(old),out.can_create_connection(old)
def model_name(car):
    cls=u.StaticMeshComponent.static_class().get_path_name()
    cmp=val('Actor:GetComponentByClass',self=car,ComponentClass=cls)
    mesh=get('StaticMesh','/Script/Engine.StaticMeshComponent',cmp)
    return val('KismetSystemLibrary:GetObjectName',Object=mesh)
def attach(e,parent,rider):
    return cmd(e,'SceneComponent:K2_AttachToComponent',self=rider,Parent=parent,LocationRule='SnapToTarget',RotationRule='SnapToTarget',ScaleRule='SnapToTarget',bWeldSimulatedBodies=False)
def install(bp,member,meshes):
    g.g=g.graph()
    g.row=8
    g.section('Attach the posed rider at the bike root')
    enter,leave=hidden_nodes()
    rider=get(member)
    car=get('DrivenVehicle')
    bike=val('Actor:ActorHasTag',self=car,Tag='YCBike')
    parent=val('Actor:K2_GetRootComponent',self=car)
    e,after=splice(enter)
    yes,no=branch(e,bike)
    yes[0].set_node_comment(marker)
    e=attach(yes,parent,rider)
    # There is no runtime label lookup. Read the cooked vehicle mesh asset name.
    # The fallback uses the commuter saddle and works even if type promotion
    # of GetComponentByClass is unavailable in an older editor.
    n=None
    if not os.environ.get('YC_RIDER_SIMPLE'):
        before=list(g.g.list_all_nodes())
        try:n=model_name(car)
        except Exception as err:
            log('Mesh lookup unavailable, using the common pose',err)
            added=[a for a in g.g.list_all_nodes() if a not in before]
            if added:g.g.remove_nodes(added)
    if n:
        def has(word):return val('KismetStringLibrary:Contains',SearchIn=n,Substring=word)
        def setpose(flow,name):
            mesh=meshes[name]
            node=call('StaticMeshComponent:SetStaticMesh',execute=flow,self=rider,NewMesh=mesh.get_path_name())
            assert check(node,'NewMesh',False).get_pin_value()
            return output(node,'then')
        cycle,remain=branch(e,has('CityPedal'))
        scooter,step=branch(remain,has('Scooter'))
        paths=[setpose(cycle,'Cycle'),setpose(scooter,'Scooter'),setpose(step,'Step')]
        # Match the baked parking lean in traffic_bikes.py. Snap-to-target inherits
        # scale as well as yaw, keeping the rider in register on smaller bikes.
        roll=0.
        for label,r in [('CityPedal',-.034),('EbikeIvory',.032),('EbikeMint',-.046),('EbikeCherry',.043),('ScooterNavy',-.031),('ScooterPearl',.023),('ScooterOnyx',-.030)]:
            roll=choose(has(label),math.degrees(r),roll)
        e=cmd(paths,'SceneComponent:K2_SetRelativeRotation',self=rider,NewRotation=val('MakeRotator',Roll=roll),bTeleport=True)
    e=cmd(e,'SceneComponent:SetVisibility',self=rider,bNewVisibility=True)
    resume([no,e],after)
    g.section('Return the invisible rider component to the camera actor')
    e,after=splice(leave)
    e=cmd(e,'SceneComponent:SetVisibility',self=rider,bNewVisibility=False)
    e=attach(e,val('Actor:K2_GetRootComponent'),rider)
    resume([e],after)
    ok=lib.compile_blueprint(bp)
    log('Compiled',ok,'nodes',len(g.g.list_all_nodes()),'errors',g.g.list_nodes_with_errors(),'warnings',g.g.list_nodes_with_warnings())
    assert ok and not g.g.list_nodes_with_errors()
def main():
    file=c.D/'Yigao/Content/Yigao/Mobility/BP_DriveSystem.uasset'
    backup=DIR/'BP_DriveSystem.original.uasset'
    assert file.is_file(),file
    if not backup.exists():shutil.copy2(file,backup)
    g.bp=bp=ed.load_asset(DRIVER)
    assert bp
    g.g=g.graph()
    if any(str(a.get_node_comment())==marker for a in g.g.list_all_nodes()):
        log('Rider already installed')
        return
    meshes=materials()
    bp.modify()
    member=component(bp,meshes['Step'])
    install(bp,member,meshes)
    assert c.save(bp)
    log('READY',DRIVER,'backup',backup)
if __name__!='rider_build':
    g.logfile=(DIR/'rider_build.txt').open('w',encoding='utf8')
    try:main()
    except:
        log(traceback.format_exc())
        raise
    finally:g.logfile.close()

