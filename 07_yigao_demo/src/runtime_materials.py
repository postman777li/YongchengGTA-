"""Save the exact shader usages needed for cooked street instances and walkers."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent))
import construct as c
import unreal as u
instanced={k for x in ['flora','v4Prop'] for item in json.loads((c.A/(x+'.json')).read_text('utf8'))['models'].values() for k in item['slots']}
pedestrians={'YC_PublicSkin','YC_TrafficMarine','YC_TrafficOchre','YC_TrafficSlate'}
for names,flag,usage in [(instanced,'used_with_instanced_static_meshes',u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES),
                         (pedestrians,'used_with_skeletal_mesh',u.MaterialUsage.MATUSAGE_SKELETAL_MESH)]:
    for name in sorted(names):
        m=c.load(c.path+'/Materials/M_'+name)
        assert m,name
        m.modify()
        m.set_editor_property(flag,True)
        assert m.get_editor_property(flag)
        c.mel.set_material_usage(m,usage)
        # Cook compiles the newly enabled permutations. This tool also runs in NullRHI.
        assert c.save(m),name
        c.log('Runtime surface',name,flag,m.get_editor_property(flag))
for key in ['T_facade_type_A','T_lettering_C','T_posters_C']:
    t=c.load(c.path+'/Surfaces/'+key)
    assert t,key
    t.modify()
    t.set_editor_property('never_stream',True)
    assert c.save(t)
c.log('Runtime surfaces saved')
