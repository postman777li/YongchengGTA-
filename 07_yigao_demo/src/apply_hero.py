from pathlib import Path
import sys,os,traceback,json
sys.path.insert(0,str(Path(__file__).parent))
from construct import *
def main():
    sk=u.load_asset('/Game/Characters/Mannequins/Meshes/SK_Mannequin')
    tp='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'
    bp=ed.load_asset(tp)
    opt=os.environ.get('YC_HERO','full')
    specs=json.loads((W/'rig/avatar_face_materials.json').read_text('utf8'))
    mats={k:make_mat(k,v,opt=='refresh') for k,v in specs.items()}
    for m in mats.values():
        try:
            u.MaterialEditingLibrary.set_material_usage(m,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
            save(m)
        except Exception as ex:log('usage',ex)
    playername='SK_YC_Face'
    asset=load(path+'/Hero/'+playername)
    if not asset or opt in ('full','refresh'):
        asset=run([task(W/'rig'/(playername+'.fbx'),'Hero',playername,True,sk)])[0]
    log('POST',asset,gv(asset,'skeleton'))
    assert gv(asset,'skeleton')==sk
    materials=list(gv(asset,'materials'))
    keyed=[]
    for i,m in enumerate(materials):
        nm=str(gv(m,'material_slot_name')).split('.')[0]
        if nm not in mats:raise ValueError(nm)
        m=m.copy()
        setv(m,material_interface=mats[nm])
        keyed.append(m)
        log('slot',nm,i)
    setv(asset,materials=keyed)
    assert len(keyed)>=10 and all(gv(m,'material_interface') for m in gv(asset,'materials'))
    save(asset)
    bp.modify()
    cls=ed.load_blueprint_class(tp)
    cdo=u.get_default_object(cls)
    comp=gv(cdo,'mesh')
    comp.modify()
    anim=gv(comp,'anim_class')
    comp.set_skeletal_mesh_asset(asset)
    setv(comp,anim_class=anim,override_materials=[],cast_shadow=True)
    assert u.BlueprintEditorLibrary.compile_blueprint(bp)
    save(bp)
    cdo=u.get_default_object(ed.load_blueprint_class(tp));comp=gv(cdo,'mesh')
    log('HERO',gv(comp,'skeletal_mesh_asset'),gv(comp,'anim_class'),gv(comp,'relative_rotation'),gv(comp,'relative_location'))
    assert gv(comp,'skeletal_mesh_asset')==asset
try:main()
except:
    log(traceback.format_exc());raise
