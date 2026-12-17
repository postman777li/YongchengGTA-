"""Index and import the city in bounded batches, independent of gameplay changes."""
from pathlib import Path
import sys,os,traceback,json,time
sys.path.insert(0,str(Path(__file__).parent))
from construct import *
note=(W/'city_import.txt').open('a',encoding='utf8')
def report(*args):
    print(*args,flush=True,file=note)
    u.log('V4 '+str(args))
def config():
    models={};instances=[];spec={}
    for src in os.environ.get('V4_BOOKS','v4Main,v4Front,v4Trim,landmarks,traffic').split(','):
        info=json.loads((A/(src+'.json')).read_text('utf8'))
        models.update(info['models']);instances+=info['instances'];spec.update(info['mats'])
    return models,instances,spec
def docs():
    for n in 'FoliageType_InstancedStaticMeshFactory FoliageType_InstancedStaticMesh InstancedFoliageActor ScriptingCollisionShapeType StaticMaterial SubobjectDataSubsystem InstancedStaticMeshComponent HierarchicalInstancedStaticMeshComponent BlueprintGraphEditor AssetTools EditorLoadingAndSavingUtils AssetRegistryHelpers MaterialExpressionCustom CustomInput SubobjectDataBlueprintFunctionLibrary StaticMeshSourceModel StaticMeshBuildSettings'.split():
        c=getattr(u,n,None)
        if c:(W/'docs'/f'{n}.txt').write_text(str(c.__doc__)+'\n'+'\n'.join(a+' : '+str(getattr(c,a).__doc__) for a in dir(c) if not a.startswith('_') and callable(getattr(c,a))),'utf8')
def run_import():
    phase=os.environ.get('V4_STAGE','model')
    models,instances,spec=config()
    report('stage',phase,'jobs',len(models))
    if phase=='materials':
        docs()
        for name in sorted(set(k for i in models.values() for k in i['slots'])):
            make_mat(name,spec[name],name in os.environ.get('V4_REDO','').split(','))
            report('MAT',name)
        return
    mode=os.environ.get('V4_REDO','').split(',')
    made=0;out=0
    for name,item in models.items():
        filename=A/(name+'.fbx')
        dest=D/'Yigao/Content/Yigao/Architecture'/(name+'.uasset')
        if name not in mode and dest.is_file() and dest.stat().st_size>600:continue
        needs=item['slots']
        ts=task(filename,'Architecture',name,True,nan=False)
        options=gv(gv(ts,'options'),'static_mesh_import_data')
        setv(options,distance_field_resolution_scale=.125 if item.get('group')=='Main' else (.024 if item.get('group') in ('Trim','Front','Prop') else .425))
        mesh=run([ts])[0]
        slots=[s.copy() for s in gv(mesh,'static_materials')]
        for j,o in enumerate(slots):
            slot=str(gv(o,'material_slot_name'));k=slot if slot in needs else needs[j]
            mat=load(path+'/Materials/M_'+k)
            if not mat:raise Exception('Missing surface '+k)
            setv(o,material_interface=mat)
        setv(mesh,static_materials=slots)
        if not all(gv(s,'material_interface') and str(gv(s,'material_interface').get_path_name()).startswith(path+'/Materials/') for s in gv(mesh,'static_materials')):
            for i,s in enumerate(slots):mesh.set_material(i,gv(s,'material_interface'))
        body=gv(mesh,'body_setup')
        if body and item['block']:
            setv(body,collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        save(mesh)
        if not dest.exists():raise Exception('Missing output '+str(dest))
        made+=1;out+=filename.stat().st_size
        report('OK',name,made,out)
        del mesh
        if made%6==0:u.SystemLibrary.collect_garbage()
        if out>=int(os.environ.get('V4_BUDGET','115000000')):break
    report('FINISH',made,out)
try:run_import()
except:
    report(traceback.format_exc());raise
finally:note.close()

