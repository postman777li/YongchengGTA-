"""Build editable 2.0 street scenes from the same geometry as the Windows game.
Blender --background --factory-startup --python scripts/street_blend.py -- library
Blender --background --factory-startup --python scripts/street_blend.py -- streets
Blender --background --factory-startup --python scripts/street_blend.py -- verify
The previous block library remains untouched. All positions in metres.
"""
from pathlib import Path
import sys,math,gc
sys.path.insert(0,str(Path(__file__).resolve().parent))
import author as a
from citymesh import *
import bpy
OUT=SRC/'2.0.0'
a.MASTER=OUT/'组件与材质.blend'
TITLES=dict(a.MODULES,quarter='临街立面与门楼',northhomes='北区住宅',southhomes='南区住宅')
# name, area centre, horizontal half-extents and the main doorway or street view
AREAS=[
 ('01 体育馆与中央名邸六期',(2235,-1635),(321,323),(2260,8,-1596),(2234,12,-1414)),
 ('02 交通路与观湖壹号',(2552,-1801),(245,261),(2528,6,-1606),(2542,8,-1681)),
 ('03 永城一高与幸福里三期',(3219,-1748),(360,414),(3282,5,-1481),(3295,9,-1551)),
 ('04 金博大与雪枫路客运站',(4397,-1290),(264,242),(4344,7,-1272),(4349,16,-1359)),
 ('05 城市之星与星悦荟',(5201,-2843),(340,340),(5363,10,-2669),(5203,44,-2873)),
 ('06 亿丰广场与夜市',(5172,-2498),(269,213),(5311,22,-2483),(5169,14,-2510)),
 ('07 上海春天与风情街',(4647,-1635),(264,215),(4504,5,-1526),(4616,10,-1511)),
 ('08 中心汽车站与二小',(3214,-612),(292,309),(3372,6,-699),(3194,10,-738)),
 ('09 先帅新天地与职业学院',(4430,1521),(373,306),(4346,7,1643),(4322,12,1742)),
 ('10 老城汽车站与南关小学',(-3493,-672),(285,221),(-3579,6,-624),(-3580,9,-727)),
 ('11 一高北与建设路学校',(3463,-2255),(439,341),(3474,20,-2221),(3500,13,-2428)),
 ('12 牌坊街与老城商铺',(-3021,-736),(232,350),(-3068,5,-534),(-3037,7,-648))]
def make_area(row,archives,lights):
    title,(x,z),(w,h),eye,aim=row
    dest=OUT/(title+'.blend')
    if dest.exists():
        a.log('保留已存在的编辑文件',title)
        return
    sc=a.clean_scene(title)
    db=a.Studio(sc)
    origin=(x,0.,z)
    a.setorigin(sc,origin)
    rig=a.coll('00 相机与光照',sc.collection)
    focus=to_local(aim,origin)
    a.camera(rig,to_local(eye,origin),focus,55.,'01 街头')
    a.camera(rig,(w*.23,-h*1.04,max(w,h)*.88),(0,0,6),57.,'02 鸟瞰',False)
    a.camera(rig,(-w*.76,-h*.61,.43*h),(0,0,9),54.,'03 斜侧',False)
    samples=sorted(lights,key=lambda v:math.hypot(eye[0]-v[0],eye[2]-v[1]))
    a.lib.write_light(sc,rig,origin,[l for l in samples[:16] if math.hypot(eye[0]-l[0],eye[2]-l[1])<85.])
    for j,(name,source) in enumerate(archives.items(),1):
        chips=[]
        for key in source:
            tx,tz,l=map(int,key.split(','))
            cx,_,cz=a.tile_origin(tx,tz)
            if abs(cx-x)<=w+128. and abs(cz-z)<=h+128.:chips.append((tx,tz,l,key))
        if not chips:continue
        part=a.coll(f'{j:02} '+TITLES[name],sc.collection)
        for tx,tz,l,key in sorted(chips):
            surfaces,items=source.read(key)
            cut=defaultdict(list)
            for k,rows in items.items():
                ok=(np.abs(rows[:,3]-x)<=w)&(np.abs(rows[:,11]-z)<=h)
                if k in ('far_plane','far_poplar','far_willow'):continue
                if np.any(ok):cut[k].append(rows[ok])
            tag=f'{tx}_{tz} {a.UNITS[l]}'
            for batch in surfaces:
                b0=batch[1][batch[-1][:,0]]
                mask=(np.abs(b0[:,0]-x)<=w)&(np.abs(b0[:,2]-z)<=h)
                if not mask.any():continue
                mesh=batch if mask.all() else select(batch,mask)
                ob=db.object(tag+' '+a.lib.PART[batch[0]],[mesh],origin,part)
                if ob:ob['游戏网格']=name+'/'+key
            if cut:db.scatter(cut,origin,part,amount=5)
    db.finish()
    a.add_text(sc,title,'2.0.0 Windows 游戏制作切片。按街景、住宅、道路、植被和标识拆层。每件网格保留游戏分区名。边界截断属编辑范围。沿街招牌与外墙取用游戏源贴图，需保留同级的组件与材质文件以及项目 04_game/assets。动态人物和车流仅在游戏中出现。车辆和橱窗着色、灯光时段为 Blender 近似表现。资料详见 01_reference/街区复核.md。')
    a.edit_view(max(w,h)*1.56,(0.,0.,9.))
    a.save(dest)
    a.log(title,db.count,db.tri,db.placed)
    gc.collect()
def verify(rows):
    report={}
    for title,*_ in rows:
        f=OUT/(title+'.blend')
        bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
        s=bpy.context.scene
        assert s.camera and s['独立网格三角形']>5000 and s['实例数']>0,title
        assert all(not q.is_missing for q in [*bpy.data.materials,*bpy.data.libraries,*bpy.data.meshes,*bpy.data.node_groups])
        missing=[i.name for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file and not Path(bpy.path.abspath(i.filepath,library=i.library)).exists()]
        assert not missing,(title,missing)
        report[title]=dict(bytes=f.stat().st_size,triangles=s['独立网格三角形'],instances=s['实例数'],cameras=len(s.objects) and sum(o.type=='CAMERA' for o in s.objects))
        a.log('回读',title,report[title])
    write_json(OUT/'回读.json',report)
def main():
    args=a.args_()
    selected=[item for item in AREAS if len(args)<2 or item[0].split()[0] in args[1:]]
    if not args:raise ValueError('library / streets / verify')
    if args[0]=='library':
        if not a.MASTER.exists():a.make_master()
    elif args[0]=='streets':
        files=a.archives(TITLES)
        assert set(files)==set(TITLES)
        lights=[q for group in read_json(DATA/'guide.yc')['lights'].values() for q in group]
        try:
            for row in selected:make_area(row,files,lights)
        finally:
            for f in files.values():f.close()
    elif args[0]=='verify':verify(selected)
    else:raise ValueError(args[0])
if __name__=='__main__':main()

