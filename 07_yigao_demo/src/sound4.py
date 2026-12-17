"""Add local street ambience, footsteps, landing and pitch-following vehicle audio.
Convert 04_game/audio/*.ogg to 44.1kHz PCM16 in work/waves/S_YC_<name>.wav first.
Run once after the driving Blueprint has been created. Saves only after compilation.
"""
import sys, traceback, shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import unreal as u
import drive_build as b
from drive_build import get,put,output,val,call,cmd,branch,mul,choose,clamp,sub,section,check,log,lib,ed
W=b.D.parent/'work'
clips={}
def assets():
    dest='/Game/Yigao/Audio'
    for f in sorted((W/'waves').glob('S_YC_*.wav')):
        name=f.stem[5:]
        s=dest+'/'+f.stem
        if not ed.does_asset_exist(s):
            job=u.AssetImportTask()
            for k,v in dict(filename=str(f),destination_path=dest,destination_name=f.stem,automated=True,save=False).items():
                job.set_editor_property(k,v)
            b.tools.import_asset_tasks([job])
            a=job.get_objects()[0]
            a.set_editor_property('looping',name.endswith('_loop') or name=='city')
            assert ed.save_loaded_asset(a,only_if_is_dirty=False)
        a=ed.load_asset(s)
        assert a and a.get_editor_property('looping')==(name.endswith('_loop') or name=='city')
        clips[name]=a.get_path_name()
        log(name,clips[name])
def play(e,name,gain,pitch=1.):
    return cmd(e,'GameplayStatics:PlaySound2D',Sound=clips[name],VolumeMultiplier=gain,PitchMultiplier=pitch,bIsUISound=False)
def add(x,y):return val('Add_DoubleDouble',A=x,B=y)
def gt(x,y):return val('Greater_DoubleDouble',A=x,B=y)
def valid(obj):return val('KismetSystemLibrary:IsValid',Object=obj)
def both(x,y):return val('BooleanAND',A=x,B=y)
def neg(x):return val('Not_PreBool',A=x)
def build():
    src=b.D/'Content/Yigao/Mobility/BP_DriveSystem.uasset'
    dst=W/'drive_before_sound.uasset'
    if not dst.exists():shutil.copy2(src,dst)
    bp=b.bp=ed.load_asset(b.DRIVER)
    g=b.g=b.graph()
    b.row=22
    for k,t in [('YC_Ambient','bool'),('YC_Flight','bool'),('YC_Right','bool'),('YC_Stride','real'),('YC_Throttle','real')]:
        assert g.add_member_variable(k,lib.get_basic_type_by_name(t),'false' if t=='bool' else '0.0'),k
    assert g.add_member_variable('YC_Motor',lib.get_object_reference_type(u.AudioComponent))
    assert g.add_member_variable('YC_CityBed',lib.get_object_reference_type(u.AudioComponent))
    assert lib.compile_blueprint(bp)
    g=b.g=b.graph()
    section('Street bed')
    tick=g.find_event_node('ReceiveTick')
    start=check(tick,'then',True)
    old=start.list_connected_pins()
    assert len(old)==1
    start.break_single_pin_link(old[0])
    player=val('GameplayStatics:GetPlayerCharacter')
    e,missing=branch(output(tick,'then'),valid(player))
    ready,init=branch(e,get('YC_Ambient'))
    ambient=call('GameplayStatics:SpawnSound2D',execute=init,Sound=clips['city'],VolumeMultiplier=.52)
    init=put(output(ambient,'then'),'YC_CityBed',output(ambient))
    init=put(init,'YC_Ambient',True)
    driving,walking=branch([ready,init],get('IsDriving'))
    motor=get('YC_Motor')
    section('Footfalls and jumps')
    leave,foot=branch(walking,valid(motor))
    leave=cmd(leave,'AudioComponent:Stop',self=motor)
    leave=play(leave,'open',.33)
    leave=put(leave,'YC_Throttle',0.)
    dt=clamp(output(tick,'DeltaSeconds'),.0001,.1)
    vel=val('Actor:GetVelocity',self=player)
    speed=val('VSizeXY',A=vel)
    falling=val('NavMovementComponent:IsFalling',self=get('CharacterMovement','/Script/Engine.Character',player))
    air,ground=branch([leave,foot],falling)
    airborne,jump=branch(air,get('YC_Flight'))
    jump=put(jump,'YC_Flight',True)
    jump=play(jump,'jump0',.41)
    land,walk=branch(ground,get('YC_Flight'))
    land=put(land,'YC_Flight',False)
    land=put(land,'YC_Stride',0.)
    land=play(land,'land0',.46)
    move,rest=branch(walk,gt(speed,27.))
    rest=put(rest,'YC_Stride',.28)
    walkrate=clamp(add(.82,mul(speed,.0075)),1.,3.68)
    advance=put(move,'YC_Stride',add(get('YC_Stride'),mul(dt,walkrate)))
    impact,quiet=branch(advance,gt(get('YC_Stride'),1.))
    impact=put(impact,'YC_Stride',sub(get('YC_Stride'),1.))
    left,right=branch(impact,get('YC_Right'))
    gain=clamp(add(.21,mul(speed,.00072)),.2,.49)
    pitch=val('RandomFloatInRange',Min=.95,Max=1.045)
    left=play(left,'step0',gain,pitch)
    right=play(right,'step1',gain,pitch)
    step=put([left,right],'YC_Right',neg(get('YC_Right')))
    section('Motor, chain, horn and impact')
    bike=val('Actor:ActorHasTag',self=get('DrivenVehicle'),Tag='YCBike')
    running,enter=branch(driving,valid(motor))
    two,four=branch(enter,bike)
    four=play(four,'start',.39)
    def engine(e,clip):
        n=call('GameplayStatics:SpawnSound2D',execute=e,Sound=clips[clip],VolumeMultiplier=.02,PitchMultiplier=.82)
        return put(output(n,'then'),'YC_Motor',output(n))
    two=engine(two,'bike_loop')
    four=engine(four,'sedan_loop')
    update,mute=branch([running,two,four],valid(motor))
    v=val('Abs',A=get('VelocityCm'))
    rate=clamp(mul(v,choose(bike,1./955.,1./2080.)),0.,1.)
    update=cmd(update,'AudioComponent:SetPitchMultiplier',self=motor,NewPitchMultiplier=add(.76,mul(rate,.82)))
    gain=choose(bike,mul(rate,.35),add(.16,mul(rate,.22)))
    update=cmd(update,'AudioComponent:SetVolumeMultiplier',self=motor,NewVolumeMultiplier=gain)
    hit,safe=branch(update,gt(sub(get('YC_Throttle'),v),272.))
    hit=play(hit,'bump',.48)
    update=put([safe,hit],'YC_Throttle',v)
    horn,done=branch(update,val('PlayerController:WasInputKeyJustPressed',self=val('GameplayStatics:GetPlayerController'),Key='H'))
    ring,honk=branch(horn,bike)
    ring=play(ring,'bell',.56)
    honk=play(honk,'horn',.33)
    for n,k in [missing,airborne,jump,land,rest,quiet,step,mute,done,ring,honk]:
        assert check(n,k,True).try_create_connection(old[0])
    ok=lib.compile_blueprint(bp)
    log('Compile',ok,len(g.list_all_nodes()),g.list_nodes_with_errors(),g.list_nodes_with_warnings())
    assert ok and not g.list_nodes_with_errors()
    assert ed.save_loaded_asset(bp,only_if_is_dirty=False)
    log('SAVED')
with (W/'logs/sound4.txt').open('w',encoding='utf8') as b.logfile:
    try:assets();build()
    except:
        log(traceback.format_exc())
        raise
