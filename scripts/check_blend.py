"""Read back authoring deliverables with the actual Blender binary.
Reject missing linked meshes or atlases, wrong camera intrinsics, absolute
external paths, missing source IDs, and non-metric scaling.
"""
from pathlib import Path
import sys,os,math,json,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,mathutils
from citymesh import *
def verify(path,external=False):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    sc=bpy.context.scene;origin=[float(v) for v in sc.get('原点数组',[.0,.0,.0])]
    problems=[]
    def assert_(ok,error):
        if not ok and error not in problems:problems.append(error)
    assert_(sc.unit_settings.system=='METRIC' and abs(sc.unit_settings.scale_length-1.)<.00001,'尺度非米制')
    assert_(sc.camera is not None,'缺少相机')
    assert_(sc.world is not None,'缺少天空')
    missing=[]
    for group in [bpy.data.images,bpy.data.libraries,bpy.data.materials,bpy.data.meshes,bpy.data.objects,bpy.data.collections,bpy.data.node_groups,bpy.data.worlds]:
        for data in group:
            if data.is_missing:missing.append(data.name)
    assert_(not missing,'缺少引用 '+str(missing[:5]))
    for obj in bpy.data.libraries:
        if obj.parent:continue
        dest=Path(bpy.path.abspath(obj.filepath))
        assert_(dest.is_file(),'无效引用 '+obj.filepath)
        assert_(obj.filepath.startswith('//'),'绝对库路径 '+obj.filepath)
    images=0
    for img in bpy.data.images:
        if img.source!='FILE' or img.packed_file or not img.filepath:continue
        dest=Path(bpy.path.abspath(img.filepath,library=img.library))
        assert_(dest.is_file(),'未找到贴图 '+dest.name)
        assert_(img.filepath.startswith('//'),'存在绝对贴图路径 '+img.filepath)
        images+=1
    local_meshes=0;tri=0;uid=[];mn=1.e9;mx=-1.e9;props=0
    for ob in bpy.data.objects:
        if ob.library or ob.type!='MESH':continue
        mesh=ob.data
        if mesh.library:continue
        if ob.get('YC_ID'):uid.append(ob.get('YC_ID'))
        if ob.get('数量'):props+=int(ob.get('数量'))
        local_meshes+=1
        if not len(mesh.polygons):continue
        tri+=len(mesh.polygons)
        assert_(mesh.color_attributes.get('原色') is not None,'缺少着色属性 '+mesh.name)
        assert_(len(mesh.uv_layers)>0,'缺少 UV '+mesh.name)
        assert_(len(mesh.materials)>0,'未绑定材质 '+mesh.name)
        assert_(not any(x is None for x in mesh.materials),'空材质槽')
        for v in ob.bound_box:
            p=ob.matrix_world@mathutils.Vector(v)
            assert_(all(math.isfinite(b) for b in p),'非有限坐标')
            mn=min(mn,p.z);mx=max(mx,p.z)
        if external and len(mesh.polygons)<250000:
            copy=mesh.copy()
            assert_(not copy.validate(verbose=False,clean_customdata=False),'网格规范化 '+mesh.name)
            bpy.data.meshes.remove(copy)
    assert_(len(uid)==len(set(uid)),'同文件内重复轮廓编号')
    if sc.get('街区编号'):
        key=sc['街区编号']
        allunits=read_json(CACHE/'houses.json').get(key,[])
        identifiers={h['id'] for h in allunits if h['kind'] not in ('gov','arena','gate_side')}
        assert_(set(uid)==identifiers,'可编辑轮廓清单不符')
        assert_(len(allunits)==sc['建筑数'],'建筑数量错误')
        count=sum(1 for q in sc.objects if q.instance_type=='COLLECTION' and q.instance_collection is not None)
        assert_(count==sc['公共格数'],'公共环境数量错误')
    if path.parent.name=='机位':
        expected=next(v for v in read_json(DATA/'cameras.yc') if v['id']==path.stem)
        cam=sc.camera
        p=to_local(expected['position'],origin);q=to_local(expected['look'],origin)
        target=(mathutils.Vector(q)-mathutils.Vector(p)).normalized()
        axis=cam.matrix_world.to_quaternion()@mathutils.Vector((0.,0.,-1.))
        lens=36./(2.*math.tan(math.radians(expected['fov'])*.5)*16./9.)
        assert_(math.dist(tuple(cam.location),p)<.002,'机位不同')
        assert_(axis.angle(target)<.0018,'镜头朝向不同')
        assert_(abs(cam.data.lens-lens)<.001,'等效焦距不符')
        assert_(sc.render.resolution_x*9==sc.render.resolution_y*16,'渲染宽高比')
    result=dict(file=path.relative_to(SRC).as_posix(),size=path.stat().st_size,objects=len(sc.objects),individuals=len(uid),source_meshes=local_meshes,shared_files=len(bpy.data.libraries),textures=images,faces=tri,point_instances=props,problems=problems)
    if mn<1e8:result['height_range_m']=[round(mn,4),round(mx,4)]
    if path.name.startswith('W01_'):
        assert_(abs(mx-34.6)<.1,'塔顶高度超差 '+str(mx))
    return result
def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    rows=[]
    subset=[k for k in args if not k.startswith('-')]
    name=next((k.split('=')[1] for k in args if k.startswith('--id=')),'blend_readback')
    out=ROOT/'work/logs'/(name+'.json')
    started=time.perf_counter()
    for p in sorted(SRC.rglob('*.blend')):
        if subset and not (p.stem in subset or p.parent.name in subset or p.stem.split('_')[0] in subset):continue
        try:r=verify(p,'--deep' in args)
        except Exception as exc:
            import traceback
            traceback.print_exc()
            r=dict(file=str(p),problems=[repr(exc)])
        rows.append(r)
        print('READ',len(rows),r['file'],r['problems'],r.get('height_range_m',''),round(time.perf_counter()-started,1),flush=True)
        if len(rows)%25==0:write_json(out,rows)
    write_json(out,rows)
    fails=sum(bool(r['problems']) for r in rows)
    print('BLEND_END',len(rows),'FAIL',fails,flush=True)
    if fails or not rows:raise RuntimeError('Review readback log')
if __name__=='__main__':main()
