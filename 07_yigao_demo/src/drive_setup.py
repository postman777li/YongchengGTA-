"""Editor side utility. Call prepare_vehicles once before instancing, arm_vehicle per actor."""
import unreal as u

DRIVER='/Game/Yigao/Mobility/BP_DriveSystem'
CARS={'SM_YC_'+a for a in ('SedanCeramic','SedanStorm','CrossPearl','CrossGraphite')}
BIKES={'SM_YC_'+a for a in ('CityPedal','EbikeIvory','EbikeMint','EbikeCherry','ScooterNavy','ScooterPearl','ScooterOnyx')}
VEHICLES=CARS|BIKES

def vehicle_collision(mesh):
    editor=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    body=mesh.get_editor_property('body_setup')
    def has_box():
        return bool(body.get_editor_property('agg_geom').get_editor_property('box_elems'))
    if has_box() and body.get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX:
        return False
    mesh.modify()
    body.modify()
    body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX)
    if not has_box():
        # Keep the collision hull above wheel contact level so road paint and gutters
        # cannot cause an immediate stop. Mesh geometry itself stays rooted at Z=0.
        try:
            b=mesh.get_bounds()
            e=b.box_extent
            box=u.KBoxElem()
            box.set_editor_property('center',u.Vector(b.origin.x,b.origin.y,b.origin.z+10.))
            for key,v in [('x',e.x*1.97),('y',e.y*1.77),('z',e.z*2.-20.)]:
                box.set_editor_property(key,v)
            agg=body.get_editor_property('agg_geom')
            agg.set_editor_property('box_elems',[box])
            body.set_editor_property('agg_geom',agg)
        except Exception as err:
            u.log_warning('Using engine bounds collision '+str(err))
        if not has_box() and editor:
            assert editor.add_simple_collisions(mesh,u.ScriptCollisionShapeType.BOX)>=0
    assert has_box()
    return True

def prepare_vehicles(meshes):
    for key in sorted(set(meshes)&VEHICLES):
        mesh=meshes[key]
        if vehicle_collision(mesh):
            assert u.EditorAssetLibrary.save_loaded_asset(mesh,only_if_is_dirty=False),key

def arm_vehicle(actor):
    cmp=actor.get_editor_property('static_mesh_component')
    key=cmp.get_editor_property('static_mesh').get_name()
    if key not in VEHICLES:return actor
    cmp.set_mobility(u.ComponentMobility.MOVABLE)
    cmp.set_collision_profile_name('BlockAllDynamic')
    cmp.set_collision_enabled(u.CollisionEnabled.QUERY_AND_PHYSICS)
    tags=list(actor.get_editor_property('tags'))
    for t in ['YCDrive']+(['YCBike'] if key in BIKES else []):
        if t not in [str(v) for v in tags]:tags.append(u.Name(t))
    actor.set_editor_property('tags',tags)
    return actor

def spawn_driver():
    cls=u.EditorAssetLibrary.load_blueprint_class(DRIVER)
    assert cls,'Build the driving Blueprint with drive_build.py first'
    a=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(cls,u.Vector(0,0,750),u.Rotator(),False)
    a.set_actor_label('YC Drive System')
    a.set_folder_path('Yongcheng/Gameplay')
    a.get_editor_property('root_component').set_mobility(u.ComponentMobility.MOVABLE)
    return a

