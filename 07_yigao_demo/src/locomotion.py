"""Build a keyboard walk/jog gait switch in the sample's existing movement path.
Run only in the Yigao project via ./src/env.ps1 and Invoke-YigaoEditor locomotion Move.
The character's skeletal mesh and ABP are never replaced.
"""
import unreal as u
import os, traceback, shutil, json
from pathlib import Path
D=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert D.name=='Yigao' and D.parent.name=='07_yigao_demo'
W=D.parent/'work'
BAK=W/'locomotion_backup'
TP='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
ANIM='/Game/Characters/Mannequins/Anims/Unarmed/'
BS=ANIM+'BS_Idle_Walk_Run'
WALK=192.
JOG=384.
mode=os.environ.get('YG_MOVEMENT','write')
logfile=(W/('locomotion_'+mode+'.txt')).open('w',encoding='utf-8')
def log(*args):
    print(*args,file=logfile,flush=True)
def backup(asset):
    rel=Path(asset.removeprefix('/Game/')+'.uasset')
    before=D/'Content'/rel
    backup=BAK/rel
    if not backup.exists():
        backup.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(before,backup)
        log('Backup',before,backup)
def gv(o,k):return o.get_editor_property(k)
def setv(o,**kw):
    for k,v in kw.items():o.set_editor_property(k,v)
def save(obj):
    assert u.EditorAssetLibrary.save_loaded_asset(obj,only_if_is_dirty=False),obj
    log('saved',obj.get_path_name())
def pins(n):
    return ' '.join(str(p.get_pin_name())+'='+','.join(q.get_owning_node().get_name()+'.'+str(q.get_pin_name()) for q in p.list_connected_pins()) for p in n.list_all_pins())
def pin(n,key,output=False):
    p=(n.find_output_pin if output else n.find_input_pin)(key)
    if not p or not p.is_valid():
        raise RuntimeError('missing '+key+' in '+n.get_name()+' '+pins(n))
    return p
def connect(a,b):
    assert a.try_create_connection(b),(a.get_pin_name(),b.get_pin_name(),a.can_create_connection(b))
def value(p,v):
    assert p.set_pin_value(str(v)),(p.get_pin_name(),v)
def collect(bp):
    lib=u.SubobjectDataBlueprintFunctionLibrary
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        data=lib.get_data(h)
        o=lib.get_object_for_blueprint(data,bp)
        if o:yield o
def setup_graph(bp,graph):
    target=None
    for n in graph.list_all_nodes():
        label=graph.get_creation_name_for_node(n)
        try:action=str(gv(n,'input_action').get_name())
        except:action=''
        log('existing',n.get_name(), label,action, pins(n),n.get_node_comment())
        if action=='IA_Move' or (n.get_class().get_name()=='K2Node_EnhancedInputAction' and 'IA_Move' in label):target=n
    if any(str(n.get_node_comment())=='Yigao gait limit' for n in graph.list_all_nodes()):
        for n in graph.list_all_nodes():
            if str(n.get_node_comment())=='Hold Shift to jog':
                key=pin(n,'Key')
                value(key,'LeftShift')
                assert key.get_pin_value()=='LeftShift'
                assert u.BlueprintEditorLibrary.compile_blueprint(bp)
        log('Already patched')
        return
    assert target is not None,'Move trigger missing'
    triggered=pin(target,'Triggered',True)
    receivers=triggered.list_connected_pins()
    assert len(receivers)==1
    old=receivers[0]
    def add(n,x,y,title):
        if n is None:raise RuntimeError('Node not found '+title)
        n.set_node_pos(u.IntPoint(x,y))
        n.set_node_comment(title)
        log('new',n.get_name(),title,pins(n))
        return n
    def call(cl,fn,x,y,title):
        n=graph.add_call_function_node('/Script/Engine.'+cl+':'+fn)
        if not n:n=graph.add_call_function_node('/Script/Engine.'+cl+'.'+fn)
        return add(n,x,y,title)
    pc=call('GameplayStatics','GetPlayerController',-3220,-2430,'Local controller')
    isdown=call('PlayerController','IsInputKeyDown',-2820,-2430,'Hold Shift to jog')
    connect(pin(pc,'ReturnValue',True),pin(isdown,'self'))
    key=pin(isdown,'Key')
    value(key,'LeftShift')
    log('Shift key',key.get_pin_value())
    sel=call('KismetMathLibrary','SelectFloat',-2440,-2490,'Gait in cm/s')
    value(pin(sel,'A'),JOG)
    value(pin(sel,'B'),WALK)
    connect(pin(isdown,'ReturnValue',True),pin(sel,'bPickA'))
    mov=add(graph.add_get_member_variable_node('CharacterMovement'),-2410,-2610,'Movement')
    cap=add(graph.add_set_member_variable_node('MaxWalkSpeed','/Script/Engine.CharacterMovementComponent'),-2130,-2610,'Yigao gait limit')
    connect(pin(mov,'CharacterMovement',True),pin(cap,'self'))
    connect(pin(sel,'ReturnValue',True),pin(cap,'MaxWalkSpeed'))
    triggered.break_single_pin_link(old)
    connect(triggered,pin(cap,'execute'))
    connect(pin(cap,'then',True),old)
    log('Inserted gait limit',pins(cap))
    ok=u.BlueprintEditorLibrary.compile_blueprint(bp)
    log('compile',ok,'errors',graph.list_nodes_with_errors(),'warnings',graph.list_nodes_with_warnings())
    assert ok and not graph.list_nodes_with_errors()
def tune(bp):
    cls=u.EditorAssetLibrary.load_blueprint_class(TP)
    cdo=u.get_default_object(cls)
    mv=gv(cdo,'character_movement')
    mv.modify()
    setv(mv,max_walk_speed=WALK,max_acceleration=862.,min_analog_walk_speed=11.,
         braking_deceleration_walking=1060.,use_separate_braking_friction=True,braking_friction=1.3,
         braking_friction_factor=1.,ground_friction=5.35,rotation_rate=u.Rotator(roll=0.,pitch=0.,yaw=414.),
         orient_rotation_to_movement=True,jump_z_velocity=396.,air_control=.236,gravity_scale=1.215,
         max_step_height=34.,falling_lateral_friction=.35)
    seen=set()
    for obj in collect(bp):
        if isinstance(obj,u.SpringArmComponent):
            obj.modify()
            setv(obj,target_arm_length=323.,target_offset=u.Vector(0,0,46.),socket_offset=u.Vector(0,38,8),
                 enable_camera_lag=True,camera_lag_speed=11.35,camera_lag_max_distance=24.,
                 enable_camera_rotation_lag=True,camera_rotation_lag_speed=22.8,use_camera_lag_substepping=True,
                 camera_lag_max_time_step=1./90.,do_collision_test=True,probe_size=12.)
            seen.add('arm')
        if isinstance(obj,u.CameraComponent):
            obj.modify()
            setv(obj,field_of_view=75.,constrain_aspect_ratio=False)
            seen.add('camera')
    assert len(seen)==2,seen
    log('CDO set',mv,seen)
def inspect(bp,bs):
    cdo=u.get_default_object(u.EditorAssetLibrary.load_blueprint_class(TP))
    move=gv(cdo,'character_movement')
    log('Movement',*[k+'='+str(gv(move,k)) for k in ['max_walk_speed','rotation_rate','max_acceleration','ground_friction','braking_deceleration_walking','jump_z_velocity']])
    for obj in collect(bp):
        if isinstance(obj,u.SpringArmComponent):log('Arm',gv(obj,'target_arm_length'),gv(obj,'target_offset'),gv(obj,'socket_offset'),gv(obj,'enable_camera_lag'))
        if isinstance(obj,u.CameraComponent):log('Field',gv(obj,'field_of_view'))
    for key in ['blend_parameters','target_weight_interpolation_speed_per_sec','target_weight_interpolation_ease_in_out','interpolation_param','allow_marker_based_sync','should_match_sync_phases']:
        log(key,gv(bs,key))
    for item in gv(bs,'sample_data'):
        if abs(gv(item,'sample_value').x)<0.1:
            a=gv(item,'animation')
            log('Sample',a.get_name(),gv(item,'sample_value'),gv(item,'rate_scale'),a.get_play_length(),gv(a,'rate_scale'),gv(a,'force_root_lock'),gv(a,'enable_root_motion'))
    for cl in [u.AnimPoseExtensions,u.AnimationLibrary,u.AnimPoseEvaluationOptions]:
        log(cl.__name__,[n for n in dir(cl) if ('root' in n or 'bone' in n or 'pose' in n) and not n.startswith('_')])
def tune_blends(bs):
    bs.modify()
    # Preserve the stock direction sectors and sync markers. Only the speed axis is rescaled.
    axes=list(gv(bs,'blend_parameters'))
    speed=axes[1]
    setv(speed,max=JOG)
    samples=[]
    for old in gv(bs,'sample_data'):
        item=old.copy()
        v=gv(item,'sample_value')
        if v.y>0.01:
            name=gv(item,'animation').get_name()
            walk='_Walk_' in name
            v.y=WALK if walk else JOG
            clip=gv(item,'animation')
            sec=clip.get_play_length()
            start=u.AnimationLibrary.extract_root_track_transform(clip,0.).translation
            end=u.AnimationLibrary.extract_root_track_transform(clip,sec).translation
            speed=((end.x-start.x)**2+(end.y-start.y)**2)**.5/sec
            fallback=298. if walk else 565.
            den=speed if 120.<speed<850. else fallback
            scale=max(.55,min(1.22,v.y/den))
            log('Cadence',name,'root',round(speed,1),'goal',round(v.y,1),'scale',round(scale,4),'result',round(scale*speed,2))
            setv(item,sample_value=v,rate_scale=scale)
        samples.append(item)
    setv(bs,sample_data=samples,blend_parameters=axes,target_weight_interpolation_speed_per_sec=8.5,target_weight_interpolation_ease_in_out=True)
    axes=gv(bs,'blend_parameters')
    ys=sorted({round(gv(it,'sample_value').y) for it in gv(bs,'sample_data')})
    log('After normalized sample speeds',ys,axes)
    assert ys==[0,int(WALK),int(JOG)] and len(gv(bs,'sample_data'))==27
def run():
    for addr in [TP,BS]:backup(addr)
    bp=u.load_asset(TP);bs=u.load_asset(BS)
    graph=u.BlueprintGraphEditor.get_graph_editor_by_name(bp,'EventGraph')
    inspect(bp,bs)
    if mode in ('verify','retune'):
        for n in graph.list_all_nodes():
            if n.get_node_comment():
                log('verify',n.get_name(),n.get_node_comment(),pins(n),[(str(p.get_pin_name()),p.get_pin_value()) for p in n.list_input_pins()])
                if mode=='verify' and str(n.get_node_comment())=='Hold Shift to jog':
                    assert pin(n,'Key').get_pin_value()=='LeftShift'
        if mode=='verify':return
        for name in ['BlueprintFactory','HUD','GameModeBase','PlayerController','SystemLibrary','KismetMathLibrary','GameplayStatics','AssetTools','BlueprintEditorLibrary','WidgetBlueprintLibrary','Texture2D','InputSettings']:
            c=getattr(u,name,None)
            if not c:continue
            (W/'docs'/('locomotion_'+name+'.txt')).write_text(str(c.__doc__)+'\n'+'\n'.join(a+' : '+str(getattr(c,a).__doc__) for a in dir(c) if not a.startswith('_') and callable(getattr(c,a))),'utf8')
    bp.modify()
    setup_graph(bp,graph)
    tune(bp)
    tune_blends(bs)
    inspect(bp,bs)
    if mode in ('write','retune'):
        save(bs)
        save(bp)
    log('SUCCESS')
try:run()
except:
    log(traceback.format_exc())
    raise
finally:logfile.close()

