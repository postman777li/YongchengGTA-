"""Build an independent cooked UE driving actor. No modifications to the map or player BP."""
import sys,os,traceback
from pathlib import Path
import unreal as u
D=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert D.name=='Yigao' and D.parent.name=='07_yigao_demo'
sys.path.insert(0,str(D.parent/'src'))
from drive_setup import DRIVER,vehicle_collision,arm_vehicle,spawn_driver
logfile=None
def log(*a):
    print(*a,file=logfile,flush=True)
    u.log('Drive '+' '.join(str(x) for x in a))
ed=u.EditorAssetLibrary
lib=u.BlueprintEditorLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def graph():
    return u.BlueprintGraphEditor.get_graph_editor_by_name(bp,'EventGraph')
def output(n,k='ReturnValue'):
    return n,k
def check(n,k,out):
    p=n.find_output_pin(k) if out else n.find_input_pin(k)
    if not p or not p.is_valid():raise RuntimeError('missing '+k+' on '+n.get_name()+' '+str([str(z.get_pin_name()) for z in n.list_all_pins()]))
    return p
def wire(n,k,v):
    p=check(n,k,False)
    if type(v)==tuple:
        q=check(*v,True)
        assert q.try_create_connection(p),(v[0].get_name(),v[1],n.get_name(),k,q.can_create_connection(p))
    elif isinstance(v,list):
        for item in v:wire(n,k,item)
    else:
        assert p.set_pin_value(str(v).lower() if type(v)==bool else str(v)),(n.get_name(),k,v)
def section(title):
    global index,row
    index=0;row+=1
    log('Stage',title)
def tile(n,title):
    global index
    if n is None:raise RuntimeError('Unavailable '+title)
    n.set_node_pos(u.IntPoint(600+(index%10)*495,row*3300+(index//10)*520))
    index+=1
    return n
def call(fn,**kw):
    if ':' not in fn:fn='KismetMathLibrary:'+fn
    n=tile(g.add_call_function_node('/Script/Engine.'+fn),fn)
    for k,v in kw.items():
        if type(v) in (tuple,list):wire(n,k,v)
    for k,v in kw.items():
        if type(v) not in (tuple,list):wire(n,k,v)
    return n
def val(fn,**kw):return output(call(fn,**kw))
def cmd(e,fn,**kw):return output(call(fn,execute=e,**kw),'then')
def branch(e,test):
    n=tile(g.add_branch_node(),'branch')
    wire(n,'execute',e);wire(n,'Condition',test)
    return output(n,'then'),output(n,'else')
def get(k,cl='',obj=None):
    n=tile(g.add_get_member_variable_node(k,cl),k)
    if obj:wire(n,'self',obj)
    return output(n,k)
def put(e,k,v):
    n=tile(g.add_set_member_variable_node(k),k)
    wire(n,'execute',e);wire(n,k,v)
    return output(n,'then')
def key(k,held=False):
    return val('PlayerController:'+('IsInputKeyDown' if held else 'WasInputKeyJustPressed'),self=pc,Key=k)
def anyof(*values):
    x=values[0]
    for v in values[1:]:x=val('BooleanOR',A=x,B=v)
    return x
def choose(test,a,b):return val('SelectFloat',A=a,B=b,bPickA=test)
def mul(a,b):return val('Lerp',A=0.,B=a,Alpha=b)
def sub(a,b):return val('Subtract_DoubleDouble',A=a,B=b)
def vec(x=0.,y=0.,z=0.):return val('MakeVector',X=x,Y=y,Z=z)
def offset(p,axis,m,h):
    delta=val('VLerp',A=vec(),B=axis,Alpha=m)
    return val('Add_VectorVector',A=val('Add_VectorVector',A=p,B=delta),B=vec(z=h))
def clamp(x,a,b):return val('FClamp',Value=x,Min=a,Max=b)
def motion(e,enable):
    for name in ['Move','Look']:
        e=cmd(e,'Controller:SetIgnore'+name+'Input',self=pc,**{'bNew'+name+'Input':not enable})
    move=get('CharacterMovement','/Script/Engine.Character',player)
    if enable:e=cmd(e,'CharacterMovementComponent:SetMovementMode',self=move,NewMovementMode='MOVE_Walking')
    else:e=cmd(e,'CharacterMovementComponent:DisableMovement',self=move)
    e=cmd(e,'Actor:SetActorHiddenInGame',self=player,bNewHidden=not enable)
    return cmd(e,'Actor:SetActorEnableCollision',self=player,bNewActorEnableCollision=enable)
def view(e,target):
    return cmd(e,'PlayerController:SetViewTargetWithBlend',self=pc,NewViewTarget=target,BlendTime=.265,bLockOutgoing=True)
def camera(e):
    eye=offset(loc,forward,choose(bike,-409.,-645.),choose(bike,227.,288.))
    aim=offset(loc,forward,117.,choose(bike,88.,99.))
    # Cast from above the roof to avoid clipping through shop walls in reverse.
    roof=offset(loc,forward,0.,choose(bike,152.,194.))
    probe=call('KismetSystemLibrary:LineTraceSingle',execute=e,Start=roof,End=eye,TraceChannel='TraceTypeQuery2')
    wall=output(call('GameplayStatics:BreakHitResult',Hit=output(probe,'OutHit')),'Location')
    eye=val('SelectVector',A=val('VLerp',A=roof,B=wall,Alpha=.923),B=eye,bPickA=output(probe))
    e=output(probe,'then')
    return cmd(e,'Actor:K2_SetActorLocationAndRotation',NewLocation=eye,NewRotation=val('FindLookAtRotation',Start=eye,Target=aim),bTeleport=True)
def build():
    global row,pc,player,car,g,loc,forward,bike
    row=-1
    g=graph()
    assert g.add_member_variable('DrivenVehicle',lib.get_object_reference_type(u.Actor))
    for k,t,d in [('IsDriving','bool','false'),('VelocityCm','real','0.0'),('Steering','real','0.0')]:
        assert g.add_member_variable(k,lib.get_basic_type_by_name(t),d)
    assert lib.compile_blueprint(bp)
    g=graph()
    section('Tick and context')
    event=g.find_event_node('ReceiveTick')
    assert event
    dt=clamp(output(event,'DeltaSeconds'),.0001,.077)
    pc=val('GameplayStatics:GetPlayerController')
    player=val('GameplayStatics:GetPlayerCharacter')
    active,_=branch(output(event,'then'),val('KismetSystemLibrary:IsValid',Object=player))
    riding,foot=branch(active,get('IsDriving'))
    change=anyof(key('F'),key('Gamepad_FaceButton_Left'))
    car=get('DrivenVehicle')
    bike=val('Actor:ActorHasTag',self=car,Tag='YCBike')
    loc=val('Actor:K2_GetActorLocation',self=car)
    forward=val('Actor:GetActorForwardVector',self=car)
    right=val('Actor:GetActorRightVector',self=car)
    heading=val('Actor:K2_GetActorRotation',self=car)
    manager=val('ActorComponent:GetOwner',self=val('Actor:K2_GetRootComponent'))
    section('Only query the city on a fresh interaction')
    enter,_=branch(foot,change)
    _,enter=branch(enter,val('Controller:IsMoveInputIgnored',self=pc))
    candidates=call('GameplayStatics:GetAllActorsWithTag',execute=enter,Tag='YCDrive')
    closest=call('GameplayStatics:FindNearestActor',Origin=val('Actor:K2_GetActorLocation',self=player),ActorsToCheck=output(candidates,'OutActors'))
    valid,_=branch(output(candidates,'then'),val('KismetSystemLibrary:IsValid',Object=output(closest)))
    enter,_=branch(valid,val('LessEqual_DoubleDouble',A=output(closest,'Distance'),B=378.))
    enter=put(enter,'DrivenVehicle',output(closest))
    enter=put(enter,'IsDriving',True)
    enter=put(enter,'VelocityCm',0.)
    enter=put(enter,'Steering',0.)
    enter=cmd(enter,'Actor:SetActorTickEnabled',self=car,bEnabled=False)
    enter=motion(enter,False)
    view(camera(enter),manager)
    section('Leave to the sidewalk side when clear, try opposite side, then roof')
    leave,drive=branch(riding,anyof(change,key('M'),key('Gamepad_Special_Right')))
    leave=put(leave,'IsDriving',False)
    leave=motion(leave,True)
    def leave_at(e,where):
        result=call('Actor:K2_TeleportTo',self=player,execute=e,DestLocation=where,DestRotation=heading)
        return branch(output(result,'then'),output(result))
    left,fail=leave_at(leave,offset(loc,right,choose(bike,-113.,-184.),109.))
    other,fail=leave_at(fail,offset(loc,right,choose(bike,113.,184.),109.))
    roof=cmd(fail,'Actor:K2_SetActorLocation',self=player,NewLocation=offset(loc,forward,0.,294.),bTeleport=True)
    leave=cmd([left,other,roof],'Controller:SetControlRotation',self=pc,NewRotation=heading)
    view(leave,player)
    section('Speed, coasting and braking')
    w=anyof(key('W',True),key('Gamepad_RightTrigger',True))
    s=anyof(key('S',True),key('Gamepad_LeftTrigger',True))
    brake=anyof(key('SpaceBar',True),key('Gamepad_FaceButton_Bottom',True))
    target=choose(brake,0.,choose(w,choose(bike,955.,2080.),choose(s,choose(bike,-173.,-665.),0.)))
    accel=choose(brake,1840.,choose(anyof(w,s),choose(bike,369.,645.),257.))
    velocity=get('VelocityCm')
    drive=put(drive,'VelocityCm',val('FInterpTo_Constant',Current=velocity,Target=target,DeltaTime=dt,InterpSpeed=accel))
    section('Turn radius grows with road speed; steering reverses in reverse')
    a=anyof(key('A',True),key('Gamepad_LeftStick_Left',True))
    d=anyof(key('D',True),key('Gamepad_LeftStick_Right',True))
    turn=sub(choose(d,1.,0.),choose(a,1.,0.))
    steering=get('Steering')
    drive=put(drive,'Steering',val('FInterpTo',Current=steering,Target=turn,DeltaTime=dt,InterpSpeed=8.1))
    ratio=clamp(mul(velocity,choose(bike,1./377.,1./590.)),-1.,1.)
    step=mul(mul(mul(steering,ratio),choose(bike,113.,83.)),dt)
    drive=cmd(drive,'Actor:K2_AddActorLocalRotation',self=car,DeltaRotation=val('MakeRotator',Yaw=step))
    moved=call('Actor:K2_AddActorLocalOffset',self=car,execute=drive,DeltaLocation=vec(x=mul(velocity,dt)),bSweep=True)
    blocked=output(call('GameplayStatics:BreakHitResult',Hit=output(moved,'SweepHitResult')),'bBlockingHit')
    hit,ok=branch(output(moved,'then'),blocked)
    stopped=put(hit,'VelocityCm',0.)
    section('Road height and wall-aware chase camera')
    ray=call('KismetSystemLibrary:LineTraceSingle',execute=[stopped,ok],Start=offset(loc,forward,0.,17.5),End=offset(loc,forward,0.,-78.),TraceChannel='TraceTypeQuery1')
    valid,miss=branch(output(ray,'then'),output(ray))
    ground=output(call('GameplayStatics:BreakHitResult',Hit=output(ray,'OutHit')),'Location')
    align=cmd(valid,'Actor:K2_SetActorLocation',self=car,NewLocation=ground,bTeleport=True)
    drive=cmd([align,miss],'Actor:K2_SetActorLocation',self=player,NewLocation=offset(loc,forward,0.,107.),bTeleport=True)
    camera(drive)
    log('Built',len(g.list_all_nodes()),'nodes')
    ok=lib.compile_blueprint(bp)
    log('Compile',ok,'errors',g.list_nodes_with_errors(),'warnings',g.list_nodes_with_warnings())
    assert ok and not g.list_nodes_with_errors()
def main():
    global bp
    path=os.environ.get('DRIVE_PATH',DRIVER)
    ns,name=path.rsplit('/',1)
    if not ed.does_asset_exist(path):
        factory=u.BlueprintFactory()
        factory.set_editor_property('parent_class',u.Actor)
        bp=tools.create_asset(name,ns,u.Blueprint,factory)
        assert bp
        build()
        assert ed.save_loaded_asset(bp,only_if_is_dirty=False)
    log('Saved',path)
    # These two transient actors live only in the unsaved editor startup level.
    a=spawn_driver()
    log('Manager',a,'tick',a.get_editor_property('primary_actor_tick'))
    key='/Game/Yigao/Architecture/SM_YC_CrossPearl'
    m=ed.load_asset(key if ed.does_asset_exist(key) else '/Engine/BasicShapes/Cube')
    if m.get_name()=='SM_YC_CrossPearl':
        vehicle_collision(m)
        log('Chassis collision',m.get_bounds(),m.get_editor_property('body_setup').get_editor_property('agg_geom').get_editor_property('box_elems'))
    test=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,500),u.Rotator(),True)
    test.get_editor_property('static_mesh_component').set_static_mesh(m)
    from drive_setup import VEHICLES
    VEHICLES.add(m.get_name())
    arm_vehicle(test)
    log('Test root',test.get_editor_property('root_component').get_editor_property('mobility'),test.get_editor_property('tags'))
    log('Shapes',dir(u.ScriptCollisionShapeType),getattr(u,'KBoxElem',None))
    try:
        box=u.KBoxElem()
        for name,value in [('x',442.),('y',197.),('z',153.),('center',u.Vector(0.,0.,96.5))]:
            box.set_editor_property(name,value)
        agg=u.KAggregateGeom()
        agg.set_editor_property('box_elems',[box])
        log('Collision measurement',agg.get_editor_property('box_elems'))
    except Exception:
        log('Collision API',traceback.format_exc())
    log('READY')
if __name__!='drive_build':
    logfile=(D.parent/'work/logs/drive_build.txt').open('w',encoding='utf8')
    try:main()
    except:
        log(traceback.format_exc())
        raise
    finally:logfile.close()

