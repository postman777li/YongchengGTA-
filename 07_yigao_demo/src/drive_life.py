"""Author ambient street traffic. Run drive_life_data.py first, then this script in UE.
To place in a built level call spawn_life(meshes) after the parked fleet has been prepared.
"""
from pathlib import Path
import os,sys,traceback,random,json,math
sys.path.insert(0,str(Path(__file__).parent))
import unreal as u
import construct as c
import drive_build as graph
from drive_build import val,cmd,output,call,get,branch,put,choose,mul,sub,clamp,vec,wire,section,anyof
from drive_setup import CARS,arm_vehicle
ed=u.EditorAssetLibrary
lib=u.BlueprintEditorLibrary
ns='/Game/Yigao/Mobility'
sk_path=ns+'/SK_YC'
clip='/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd'
bp_cars=ns+'/BP_YCTraffic'
bp_people=ns+'/BP_YCPedestrian'
gv=c.gv
setv=c.setv
def log(*v):
    graph.log(*v)
def prepare_art():
    # Existing clothes can be shared. The head always references the generic
    # MakeHuman material from the original non-portrait asset.
    spec=json.loads((c.W/'rig/avatar_materials.json').read_text('utf8'))
    def material(k,data):
        m=c.make_mat(k,data)
        if c.mel.set_material_usage(m,u.MaterialUsage.MATUSAGE_SKELETAL_MESH):c.save(m)
        return m
    skin=material('YC_PublicSkin',spec['YC_Skin'])
    for key,rgb in [('YC_TrafficMarine',[.039,.106,.23]),('YC_TrafficOchre',[.533,.277,.073]),('YC_TrafficSlate',[.341,.356,.378])]:
        material(key,dict(spec['YC_Coat'],c=rgb))
    sk=ed.load_asset('/Game/Characters/Mannequins/Meshes/SK_Mannequin')
    mesh=c.load(sk_path)
    if not mesh:
        mesh=c.run([c.task(c.W/'rig/SK_YC.fbx','Mobility','SK_YC',True,sk)])[0]
    assert mesh.get_path_name().startswith(sk_path+'.') and gv(mesh,'skeleton')==sk
    result=[]
    for raw in gv(mesh,'materials'):
        slot=raw.copy()
        n=str(gv(slot,'material_slot_name')).split('.')[0]
        m=skin if n=='YC_Skin' else ed.load_asset('/Game/Yigao/Materials/M_'+n)
        assert m and n in spec,n
        setv(slot,material_interface=m)
        result.append(slot)
    setv(mesh,materials=result)
    assert c.save(mesh)
    log('Generic pedestrian',mesh.get_path_name(),len(result))
def build(car):
    p=bp_cars if car else bp_people
    if ed.does_asset_exist(p):return
    factory=u.BlueprintFactory()
    factory.set_editor_property('parent_class',u.StaticMeshActor if car else u.Character)
    bp=graph.bp=c.tools.create_asset(p.split('/')[-1],ns,u.Blueprint,factory)
    assert bp
    g=graph.g=graph.graph()
    keys=['RouteAX','RouteAY','RouteBX','RouteBY','PaceCm','NativePace','Cruise','HeadingSign','LightCm','PhaseOffset']
    for k in keys:
        assert g.add_member_variable(k,lib.get_basic_type_by_name('real'),'1.0' if k=='HeadingSign' else '0.0'),k
        lib.set_blueprint_variable_instance_editable(bp,k,True)
    assert lib.compile_blueprint(bp)
    g=graph.g=graph.graph()
    graph.row=-1
    section('Throttle updates when far from the local pawn')
    tick=g.find_event_node('ReceiveTick')
    assert tick
    player=val('GameplayStatics:GetPlayerPawn')
    ok,_=branch(output(tick,'then'),val('KismetSystemLibrary:IsValid',Object=player))
    distance=val('Actor:GetDistanceTo',OtherActor=player)
    def gt(a,b):return val('Greater_DoubleDouble',A=a,B=b)
    def lt(a,b):return val('Less_DoubleDouble',A=a,B=b)
    def dot(a,b):return val('Dot_VectorVector',A=a,B=b)
    def minus(a,b):return val('Subtract_VectorVector',A=a,B=b)
    def both(a,b):return val('BooleanAND',A=a,B=b)
    def scale(v,k):return val('VLerp',A=vec(),B=v,Alpha=k)
    far=gt(distance,21400. if car else 8800.)
    if car:
        ok=cmd(ok,'Actor:SetActorTickInterval',TickInterval=choose(far,.65,0.))
    else:
        idle,ok=branch(ok,far)
        cmd(idle,'Actor:SetActorTickInterval',TickInterval=1.06)
        ok=cmd(ok,'Actor:SetActorTickInterval',TickInterval=0.)
    dt=clamp(output(tick,'DeltaSeconds'),.0001,.77 if car else .086)
    pos=val('Actor:K2_GetActorLocation')
    z=output(call('BreakVector',InVec=pos),'Z')
    src=vec(get('RouteAX'),get('RouteAY'),z)
    dst=vec(get('RouteBX'),get('RouteBY'),z)
    axis=val('GetDirectionUnitVector',From=src,To=dst)
    done=dot(minus(pos,src),axis)
    remain=dot(minus(dst,pos),axis)
    cruise=get('Cruise')
    if car:
        section('Recycle only beyond both sightlines; stop at a red phase')
        at_end,ok=branch(ok,lt(remain,84.))
        away=val('Vector_Distance',V1=src,V2=val('Actor:K2_GetActorLocation',self=player))
        unseen=val('Not_PreBool',A=val('Actor:WasRecentlyRendered',Tolerance=2.2))
        can_leave=anyof(gt(distance,19600.),both(unseen,gt(distance,6800.)))
        restart,_=branch(at_end,both(can_leave,gt(away,19600.)))
        restart=put(restart,'Cruise',0.)
        cmd(restart,'Actor:K2_SetActorLocation',NewLocation=src,bTeleport=True)
        phase=val('Add_DoubleDouble',A=mul(val('GameplayStatics:GetTimeSeconds'),.162),B=get('PhaseOffset'))
        red=gt(val('Sin',A=phase),.012)
        approaching=sub(get('LightCm'),done)
        braking=both(gt(approaching,-33.),both(lt(approaching,1160.),red))
        slow=clamp(mul(approaching,.88),0.,get('PaceCm'))
        wanted=choose(braking,slow,get('PaceCm'))
        wanted=clamp(wanted,0.,mul(remain,.96))
        ok=put(ok,'Cruise',val('FInterpTo_Constant',Current=cruise,Target=wanted,DeltaTime=dt,InterpSpeed=choose(braking,535.,252.)))
        travel=axis
    else:
        section('Turn gradually and slow the stride at each end of the footpath')
        sign=get('HeadingSign')
        ok=put(ok,'HeadingSign',choose(lt(remain,39.),-1.,choose(lt(done,39.),1.,sign)))
        travel=scale(axis,sign)
        goal=val('FindLookAtRotation',Start=vec(),Target=travel)
        facing=val('RInterpTo_Constant',Current=val('Actor:K2_GetActorRotation'),Target=goal,DeltaTime=dt,InterpSpeed=216.)
        ok=cmd(ok,'Actor:K2_SetActorRotation',NewRotation=facing)
        dot_fwd=dot(val('Actor:GetActorForwardVector'),travel)
        factor=clamp(dot_fwd,0.,1.)
        ok=put(ok,'Cruise',mul(factor,get('PaceCm')))
        ok=cmd(ok,'SkeletalMeshComponent:SetPlayRate',self=get('Mesh'),Rate=mul(get('NativePace'),clamp(factor,.47,1.)))
    section('Sweep the chassis or pedestrian capsule')
    move=call('Actor:K2_AddActorWorldOffset',execute=ok,DeltaLocation=scale(travel,mul(cruise,dt)),bSweep=True)
    hit=output(call('GameplayStatics:BreakHitResult',Hit=output(move,'SweepHitResult')),'bBlockingHit')
    blocked,_=branch(output(move,'then'),hit)
    if car:put(blocked,'Cruise',0.)
    else:put(blocked,'HeadingSign',mul(sign,-1.))
    ok=lib.compile_blueprint(bp)
    log('Compile',p,len(g.list_all_nodes()),ok,g.list_nodes_with_errors(),g.list_nodes_with_warnings())
    assert ok and not g.list_nodes_with_errors() and c.save(bp)
def spawn_life(meshes,limit=0):
    routes=json.loads((c.A/'life_dynamic.json').read_text('utf8'))
    rng=random.Random(16867)
    outfits=[ed.load_asset('/Game/Yigao/Materials/M_YC_'+k) for k in ('Coat','TrafficMarine','TrafficOchre','TrafficSlate')]
    sk=ed.load_asset(sk_path)
    assert sk and all(outfits)
    jacket=next(i for i,m in enumerate(gv(sk,'materials')) if str(gv(m,'material_slot_name')).split('.')[0]=='YC_Coat')
    walk=ed.load_asset(clip)
    assert walk
    cars=ed.load_blueprint_class(bp_cars)
    people=ed.load_blueprint_class(bp_people)
    assert cars and people
    placed=[]
    for kind,rows in routes.items():
        car=kind=='drive'
        for i,row in enumerate(rows[:limit] if limit else rows):
            a,b,pace=row[:3]
            if car:
                (light,phase),t=row[3:];h=.018
            else:
                t=row[3];h=row[4] if len(row)>4 else .155
            ax,ay=-100.*a[1],100.*a[0];bx,by=-100.*b[1],100.*b[0]
            deg=math.degrees(math.atan2(by-ay,bx-ax))
            scale=rng.uniform(.939,1.036) if not car else 1.
            z=h*100.+(0 if car else 90.2*scale)
            pos=(ax+t*(bx-ax),ay+t*(by-ay),z)
            actor=c.spawn(cars if car else people,pos,(0,0,deg),'Street '+kind+' %03d'%i,'Yongcheng/Life')
            if car:
                speed=min(1130.,max(692.,pace*70.))*rng.uniform(.87,1.025)
                cmp=gv(actor,'static_mesh_component')
                cmp.set_mobility(u.ComponentMobility.MOVABLE)
                cmp.set_static_mesh(meshes[rng.choice(sorted(CARS))])
                arm_vehicle(actor)
                setv(cmp,ld_max_draw_distance=19300.)
                setv(actor,LightCm=light*100.,PhaseOffset=phase*math.pi)
            else:
                speed=rng.uniform(133.,167.)*scale
                cap=gv(actor,'capsule_component')
                cap.set_capsule_size(31.5,89.,True)
                actor.set_actor_scale3d(u.Vector(scale,scale,scale))
                cmp=gv(actor,'mesh')
                cmp.set_skeletal_mesh_asset(sk)
                cmp.set_relative_location(u.Vector(0,0,-89.),False,False)
                cmp.set_relative_rotation(u.Rotator(roll=0,pitch=0,yaw=-90.),False,False)
                cmp.set_material(jacket,outfits[i%4])
                rate=speed/(188.*scale)
                cmp.override_animation_data(walk,True,True,rng.uniform(0.,.68),rate)
                setv(cmp,ld_max_draw_distance=7900.,enable_update_rate_optimizations=True,visibility_based_anim_tick_option=u.VisibilityBasedAnimTickOption.ONLY_TICK_POSE_WHEN_RENDERED)
                setv(actor,NativePace=rate,auto_possess_ai=u.AutoPossessAI.DISABLED)
                setv(gv(actor,'character_movement'),run_physics_with_no_controller=False)
            setv(actor,RouteAX=ax,RouteAY=ay,RouteBX=bx,RouteBY=by,PaceCm=speed,Cruise=speed,HeadingSign=1.)
            placed.append(actor)
    return placed
def main():
    graph.logfile=(c.W/'logs/drive_life.txt').open('w',encoding='utf8')
    try:
        prepare_art()
        build(True);build(False)
        meshes={k:ed.load_asset('/Game/Yigao/Architecture/'+k) for k in CARS}
        preview=spawn_life(meshes,1)
        for actor in preview:
            log('Placement',actor.get_name(),actor.get_actor_location(),gv(actor,'PaceCm'),gv(actor,'tags'))
            if isinstance(actor,u.Character):
                mesh=gv(actor,'mesh')
                log('Walk',gv(mesh,'animation_mode'),gv(mesh,'animation_data'),gv(mesh,'relative_rotation'))
        log('READY')
    except:
        log(traceback.format_exc())
        raise
    finally:graph.logfile.close()
if __name__!='drive_life':main()

