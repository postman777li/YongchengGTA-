"""Blender 4.5 batch authoring. Invoke through tools/blender*/blender.exe:
 --background --factory-startup --python-exit-code 1 --python scripts/author.py -- library
 -- ... -- environment [G_-3_-1]
 -- ... -- blocks [W027 E259]
 -- ... -- landmarks
 -- ... -- overview
 -- ... -- view [W01] [render] [draft]
The block split is independent of game streaming. Buildings are individual
editable meshes. Public-space layers are shared at their original grid scale.
"""
from pathlib import Path
import sys,os,time,math,json,traceback,gc
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector,Matrix,Quaternion
from citymesh import *
import blend_mats as lib
COMMON=SRC/'共用'
PUBLIC=COMMON/'环境'
MASTER=COMMON/'永城组件.blend'
HERO=SRC/'地标'
GALLERY=SRC/'机位'
UNITS=['主体','地面','中景','细部','近物','地标','外观']
MODULES={'land':'地坪与河流','houses':'房屋与院落','trees':'绿化','streets':'标线与道路','landmarks':'地标与公共空间','district':'样板街与水岸','alleys':'支巷和院墙','extras':'街区细部'}
KINDS_CN={'business':'商务中心区','west':'老城住户','east':'多层住户','flat':'公寓','tower':'高层','office':'办公','public':'公共建筑','hall':'大跨空间','arena':'体育馆','gov':'市府楼'}
AXIS='1 Blender 单位 = 1 m。+X 向东，+Y 向北，+Z 向上。游戏坐标 (X,Y,Z) 转为 (X,-Z,Y)。'
SETTINGS='第 1 帧是日间，第 121 帧是蓝调暮色。F12 渲染。选择物体后按小键盘句点聚焦，Tab 编辑网格，N 展开工具栏。'
POSTERS=ASSETS/'posters.png'
DEFAULT_SRC='公开轮廓与街景模块的估算还原。请按对象 ID 回查 02_city/edition01。'
T0=time.perf_counter()
def log(*a):
    print(f'[{time.perf_counter()-T0:.2f}]',*a,flush=True)
def args_():
    return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def clean_scene(title):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.view.show_splash=False
    sc=bpy.context.scene
    sc.name=title
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    sc.unit_settings.length_unit='METERS'
    sc.render.engine='CYCLES'
    sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
    sc.render.film_transparent=False
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.fps=30
    sc.render.use_file_extension=True
    sc.cycles.samples=42
    sc.cycles.max_bounces=5
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=3
    sc.cycles.transmission_bounces=4
    sc.cycles.transparent_max_bounces=10
    sc.cycles.use_denoising=True
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.046
    sc.cycles.sample_clamp_indirect=4.6
    sc.view_settings.view_transform='AgX'
    try:sc.view_settings.look='AgX - Medium High Contrast'
    except Exception:pass
    sc.timeline_markers.new('01 日间',frame=1)
    sc.timeline_markers.new('02 暮色',frame=121)
    sc['制作说明']=DEFAULT_SRC
    sc['坐标']=AXIS
    sc['长度检查']='原始坐标采用局部正交近似。请勿用作现实导航。'
    return sc
def add_text(sc,title,content):
    t=bpy.data.texts.new('说明 · '+title)
    t.write('永城 · 老城与新城    /    '+title+'\n\n'+AXIS+'\n'+SETTINGS+'\n\n'+content+'\n\n'+DEFAULT_SRC+'\n© OpenStreetMap contributors / Overture Maps Foundation / CNBH Wu et al. / Qian Shi et al. / GBHM Chen et al. / Poly Haven. 见项目署名文件。\n')
    t.use_fake_user=True
    for area in bpy.context.screen.areas:
        if area.type=='TEXT_EDITOR':area.spaces.active.text=t
def coll(title,parent=None):
    c=bpy.data.collections.new(title)
    if parent:parent.children.link(c)
    return c
def setorigin(sc,origin):
    sc['原点东向米']=float(origin[0]);sc['原点南向米']=float(origin[2]);sc['原点高度米']=float(origin[1])
    sc['原点数组']=list(map(float,origin))
def edit_view(distance=180,focus=(0.,0.,0.),mode='SOLID',cam=False):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            view=area.spaces.active
            view.clip_start=.052 if distance<800 else .55
            view.clip_end=max(5000.,distance*6.5)
            view.overlay.show_floor=False
            view.overlay.show_axis_x=False;view.overlay.show_axis_y=False
            view.overlay.show_extras=False
            view.overlay.show_relationship_lines=False
            view.shading.type=mode
            view.shading.light='STUDIO'
            view.shading.color_type='VERTEX'
            view.shading.show_cavity=True
            view.shading.cavity_type='WORLD'
            view.shading.show_object_outline=False
            view.shading.show_specular_highlight=True
            view.lens=49.
            r=view.region_3d
            if not r:continue
            r.view_rotation=Vector((-.474,.685,-.554)).to_track_quat('-Z','Y')
            r.view_distance=distance
            r.view_location=focus
            if cam:r.view_perspective='CAMERA'
def asset_group(tx,tz):
    return f'G_{tx//4}_{tz//4}'
def tile_name(tx,tz):return f'地块 {tx}_{tz}'
def tile_origin(x,z):return (x*256.+128.,.0,z*256.+128.)
def skip(dst,collection,code):
    if not dst.is_file():return False
    if 'resume' in args_():return True
    locks=SRC/'锁定清单.json'
    if not locks.exists():return False
    return code in read_json(locks).get(collection,[])
def save(dst,relative=True):
    dst.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    # Remap only direct external references. Nested linked libraries retain
    # their own relative path and can be moved with the project root.
    for i in bpy.data.images:
        if i.library or i.source!='FILE' or not i.filepath:continue
        absfile=bpy.path.abspath(i.filepath)
        if os.path.isfile(absfile):i.filepath=bpy.path.relpath(absfile,start=str(dst.parent))
    for i in bpy.data.libraries:
        if i.parent:continue
        absfile=bpy.path.abspath(i.filepath)
        if os.path.isfile(absfile):i.filepath=bpy.path.relpath(absfile,start=str(dst.parent))
    res=bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False,copy=True,check_existing=False)
    if 'FINISHED' not in res or not dst.is_file():raise RuntimeError(dst)
    log('写入',dst.relative_to(SRC),dst.stat().st_size)
def camera(parent,pos,target,fov,tag='主相机',activate=True):
    cd=bpy.data.cameras.new(tag)
    ob=bpy.data.objects.new(tag,cd);parent.objects.link(ob)
    cd.sensor_fit='HORIZONTAL'
    cd.sensor_width=36.
    cd.lens=36./(2.*math.tan(math.radians(fov)*.5)*16./9.)
    cd.clip_start=.074;cd.clip_end=max(7020.,(Vector(target)-Vector(pos)).length*2.7)
    ob.location=pos
    ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    ob['游戏垂直视野度']=float(fov)
    ob['画幅']='16:9，水平感光面 36 毫米'
    if activate:bpy.context.scene.camera=ob
    return ob
def wire(name,lines,origin,group):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D';data.resolution_u=1
    for vs in lines:
        p=data.splines.new('POLY')
        p.points.add(len(vs)-1)
        flat=[]
        for x,z in vs:flat.extend([x-origin[0],origin[2]-z,.341,1.])
        p.points.foreach_set('co',flat)
    obj=bpy.data.objects.new(name,data);group.objects.link(obj)
    obj.hide_render=True;obj.show_in_front=True;obj.color=(.95,.49,.13,1.)
    return obj
class Studio:
    def __init__(self,sc,create=False):
        self.sc=sc;self.mats={};self.assets={};self.nodes={}
        self.tri=0;self.count=0;self.bad=0;self.placed=0;self.flips=0
        self.props=defaultdict(int)
        if create:
            self.mats=lib.material_library()
            sc.world=lib.weather()
        else:
            if not MASTER.is_file():raise FileNotFoundError(MASTER)
            with bpy.data.libraries.load(str(MASTER),link=True) as (catalog,data):
                data.materials=[x for x in catalog.materials if x.startswith('YC')]
                data.meshes=[x for x in catalog.meshes if x.startswith('部件 ')]
                data.node_groups=[x for x in catalog.node_groups if x.startswith('排布 ')]
                data.worlds=[x for x in catalog.worlds if x.startswith('YC ')]
            for m in data.materials:
                self.mats[m['YC_layer'],m['YC_code']]=m
            for m in data.meshes:self.assets[m.name[3:]]=m
            for n in data.node_groups:self.nodes[n.name[3:]]=n
            if not data.worlds:raise ValueError('Missing world')
            sc.world=data.worlds[0]
    def finish(self):
        self.sc['独立网格三角形']=self.tri
        self.sc['独立网格数']=self.count
        self.sc['实例数']=self.placed
        self.sc['剔除退化面']=self.bad
        self.sc['方向检查修正']=self.flips
    def mesh(self,name,batches,origin,light=False,reduce=False):
        out=prepare(batches,origin,reduce)
        if not out:return None
        vertices=out['vertices'];normals=out['normals'];uv=out['uv']
        tri=out['triangles'];t=tri.reshape(-1)
        col=out['colour'];ctrl=out['control']
        layer=out['layer'];n=len(vertices);m=len(tri)
        data=bpy.data.meshes.new(name)
        self.tri+=m;self.bad+=out['degenerate'];self.count+=1;self.flips+=out['flipped']
        data.vertices.add(n)
        data.vertices.foreach_set('co',vertices.ravel())
        data.loops.add(3*m);data.loops.foreach_set('vertex_index',t)
        data.polygons.add(m);data.polygons.foreach_set('loop_start',np.arange(0,3*m,3,dtype=np.int32))
        data.update(calc_edges=True)
        # Custom split normals are essential on round handrails, bent tiles,
        # vehicle shells and the many small surfaces of the pagoda.
        if n<129000 and not reduce:
            data.polygons.foreach_set('use_smooth',np.ones(m,dtype=np.bool_))
            data.normals_split_custom_set_from_vertices(normals.tolist())
        uv0=data.uv_layers.new(name='UVMap')
        uv0.uv.foreach_set('vector',np.ascontiguousarray(uv[t]).ravel())
        source=data.color_attributes.new(name='原色',type='FLOAT_COLOR',domain='POINT')
        source.data.foreach_set('color',col.ravel())
        data.color_attributes.active_color=source
        for index,title in enumerate(['类型','明暗']):
            at=data.attributes.new(title,'FLOAT','POINT')
            at.data.foreach_set('value',np.ascontiguousarray(ctrl[:,index]))
        if np.any(layer==2):
            # Reproduce the GPU's flat building hash in single precision.
            # Using a point attribute avoids random material changes when
            # a neighbourhood is split or a different view is rendered.
            s=ctrl[:,1]
            x=(s*.1031)%1.;y=((s+.134)*.1030)%1.;z=(s*.0973)%1.
            q=x*(y+33.33)+y*(z+33.33)+z*(x+33.33)
            lot=((x+q+y+q)*(z+q))%1.
            at=data.attributes.new('外墙分组','FLOAT','POINT')
            at.data.foreach_set('value',np.ascontiguousarray(lot,dtype='f4'))
        kc=np.rint(ctrl[tri[:,0],0]).astype('i4')
        kc[layer>=3]=0
        if np.any(layer==5):kc[layer==5]=(ctrl[tri[layer==5,0],0]>.5).astype('i4')
        both=layer*100+kc
        k0,indices=np.unique(both,return_inverse=True)
        for code in k0:
            l=int(code//100);k=int(code%100)
            data.materials.append(self.mats.get((l,k),self.mats[(l,0)]))
        data.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32).ravel())
        # Out-of-place validation of synchronisation tags is run on reload.
        data.update()
        return data
    def object(self,name,batches,origin,parent,position=(.0,.0,.0),reduce=False):
        data=self.mesh(name,batches,origin,reduce=reduce)
        if not data:return None
        obj=bpy.data.objects.new(name,data);parent.objects.link(obj)
        obj.location=position
        return obj
    def inst(self,kind,affine,origin,group,amount=9):
        if not len(affine):return
        model=self.assets.get(kind)
        if model is None:raise KeyError('Missing module '+kind)
        self.placed+=len(affine)
        self.props[kind]+=len(affine)
        x=affine
        p=coords(x[:,[3,7,11]],origin)
        a=x[:,0:12].reshape((-1,3,4))[:,:,:3]
        matr=SWAP@a@SWAP.T
        rgb=linearize(x[:,12:15])
        if len(affine)<amount or kind not in self.nodes:
            for i,v in enumerate(matr):
                obj=bpy.data.objects.new(kind,model)
                group.objects.link(obj)
                t=Matrix(v).to_4x4();t.translation=p[i]
                obj.matrix_world=t
                obj.color=(*rgb[i],1.)
            return
        # A point mesh is the master for each repeater. Its Named Attributes
        # survive conversion to real geometry in Geometry Nodes.
        size=np.linalg.norm(matr,axis=1).astype('f4')
        euler=np.zeros((len(p),3),'f4')
        euler[:,2]=np.arctan2(matr[:,1,0],matr[:,0,0])
        select=np.flatnonzero(np.abs(matr[:,2,:2]).max(axis=1)>.0003)
        if len(select):
            for i in select:euler[i]=tuple(Matrix(matr[i]).to_euler())
        data=bpy.data.meshes.new('点阵 '+kind)
        data.vertices.add(len(p))
        data.vertices.foreach_set('co',p.ravel())
        data.update()
        for name,q in [('方向',euler),('尺度',size),('色彩',rgb)]:
            attr=data.attributes.new(name,'FLOAT_VECTOR','POINT')
            attr.data.foreach_set('vector',np.ascontiguousarray(q,dtype='f4').ravel())
        data.update()
        obj=bpy.data.objects.new(f'{kind} × {len(p)}',data);group.objects.link(obj)
        obj['部件名']=kind
        obj['数量']=len(p)
        obj.color=(*np.mean(rgb,axis=0),1.)
        mod=obj.modifiers.new('实例排布','NODES')
        mod.node_group=self.nodes[kind]
        return obj
    def scatter(self,items,origin,parent,amount=9):
        for kind,rows in sorted(items.items()):
            params=np.concatenate(rows) if isinstance(rows,list) else rows
            self.inst(kind,params,origin,parent,amount)
    def populate(self,title,batches,items,origin,parent,one=False):
        if one:self.object(title,batches,origin,parent)
        else:
            for b in merge(batches):
                self.object(title+' · '+lib.PART[b[0]],[b],origin,parent)
        self.scatter(items,origin,parent)

def make_master():
    sc=clean_scene('永城 · 公用部件和材质')
    db=Studio(sc,True)
    group=coll('01 组件展台',sc.collection)
    sky=coll('02 基准光线',sc.collection)
    origin=(0.,0.,0.)
    setorigin(sc,origin)
    with Geometry(DATA/'props.yc') as arch:
        order=sorted(arch)
        for j,source in enumerate(order):
            q,items=arch.read(source)
            assert not items
            mesh=db.mesh('部件 '+source,q,origin)
            if not mesh:raise RuntimeError(source)
            mesh.use_fake_user=True
            obj=bpy.data.objects.new('母件 '+source,mesh)
            obj.use_fake_user=True
            asset=lib.point_group(source,obj)
            shown=bpy.data.objects.new(source,mesh)
            shown.location=((j%12-5.5)*9.7,(j//12-4.5)*9.7,.0)
            group.objects.link(shown)
            shown['模块编号']=source
    camera(sky,(89.,-113.,91.),(0.,0.,2.9),43.)
    lib.write_light(sc,sky,origin)
    add_text(sc,'组件库','部件和材质由全部街区共用。公共实例通过几何节点“排布”引用零点母体，展示物按名称排列。修改网格会传递到引用的全部街区。点阵属性“方向”“尺度”以弧度与比例保存。\n材质的“原色”保留顶点底色，UVMap 的纵向已经按 Blender 变换。字体和砖纹图像在 04_game/assets，移动工程时请保留并列目录。')
    edit_view(146.,(.0,.0,2.))
    db.finish()
    save(MASTER)


def selected(name,filters):
    return not filters or name in filters
def archives(kinds):
    return {name:Geometry(DATA/(name+'.yc')) for name in kinds if (DATA/(name+'.yc')).is_file()}
def add_instance(c,parent,position,name=''):
    obj=bpy.data.objects.new(name or c.name,None)
    obj.instance_type='COLLECTION'
    obj.instance_collection=c
    obj.location=position
    obj.empty_display_size=.607
    parent.objects.link(obj)
    return obj
def public_space(filters):
    entries=read_json(CACHE/'cells.json')
    groups=defaultdict(list)
    for tx,tz in entries:groups[asset_group(tx,tz)].append((tx,tz))
    kinds=[k for k in KINDS if k!='houses']
    maps=archives(kinds)
    for group,cells in sorted(groups.items()):
        dst=PUBLIC/(group+'.blend')
        if skip(dst,'groups',group) or not selected(group,filters):continue
        sc=clean_scene('街道与水系 · '+group)
        d=Studio(sc)
        top=coll('01 共享环境',sc.collection);sky=coll('02 基准光线',sc.collection)
        origin=tile_origin(sum(k[0] for k in cells)/len(cells),sum(k[1] for k in cells)/len(cells))
        setorigin(sc,origin)
        for tx,tz in cells:
            tile=coll(tile_name(tx,tz))
            o=tile_origin(tx,tz)
            tile['地块北向米']=-o[2];tile['地块东向米']=o[0]
            for name,arch in maps.items():
                mats=[];props=defaultdict(list)
                for level in range(7):
                    key=f'{tx},{tz},{level}'
                    if key not in arch:continue
                    obj,items=arch.read(key)
                    mats.extend(obj)
                    for k,batch in items.items():props[k].append(batch)
                if not mats and not props:continue
                title=MODULES[name]
                party=coll(title,tile)
                d.populate(title,mats,props,o,party)
            add_instance(tile,top,to_local(o,origin))
        lib.write_light(sc,sky,origin)
        camera(sky,(627.,-855.,844.),(0.,0.,3.),41.5)
        edit_view(1246.)
        add_text(sc,'共享环境','道路、护栏、公共地坪、水面、绿化与公共构筑物按 256 米格网共用。双击大纲里的实例集合或另存后将集合实例转为实体，再单独编辑。位置属性均为本地米。此文件的地坪和背景随格子延伸，游戏范围由 02_city 中的边界表定义。')
        d.finish()
        save(dst)
def link_tiles(entries,parent,origin):
    groups=defaultdict(list)
    count=0
    for tx,tz in entries:groups[asset_group(tx,tz)].append((tx,tz))
    for file,cells in groups.items():
        path=PUBLIC/(file+'.blend')
        if not path.is_file():raise FileNotFoundError(path)
        index={tile_name(*q):tile_origin(*q) for q in cells}
        with bpy.data.libraries.load(str(path),link=True) as (source,data):
            data.collections=[name for name in source.collections if name in index]
        for c in data.collections:
            add_instance(c,parent,to_local(index[c.name],origin));count+=1
    if count!=len(entries):raise ValueError('Missing shared context '+str(count)+' / '+str(len(entries)))
def blocks(filters):
    entries=read_json(CACHE/'blocks.json')
    houses=read_json(CACHE/'houses.json')
    source=Geometry(CACHE/'individual.ycm')
    for b in entries:
        code=b['id'];title=b['district']+' · '+code
        if not selected(code,filters):continue
        dst=SRC/b['district']/(code+'.blend')
        if skip(dst,'blocks',code):continue
        sc=clean_scene(title)
        d=Studio(sc)
        prop=coll('01 本街区 · 建筑',sc.collection)
        props=coll('02 本街区 · 立面部件',sc.collection)
        context=coll('03 相邻街道 · 共享环境',sc.collection)
        book=coll('04 范围与相机',sc.collection)
        origin=(b['centre'][0],.0,b['centre'][1])
        setorigin(sc,origin)
        wire(code+' 范围',b['outlines'],origin,book)
        sc['街区编号']=code;sc['参考信息']=b['basis']
        sc['建筑数']=int(b['count']);sc['面积（平方米）']=int(b['area'])
        sc['公共格数']=len(b['cells'])
        items=defaultdict(list);total=0
        for h in houses.get(code,[]):
            i=h['id'];center=h['center']
            if i not in source:
                if h['kind'] in ('gov','arena','gate_side'):
                    total+=1
                    continue
                raise ValueError('Missing object '+i)
            batches,models=source.read(i)
            local=(center[0],0.,center[1])
            label=h['name'] or KINDS_CN[h['kind']]
            ob=d.object(f"{label} {h['floors']}F · {i[:10]}",batches,local,prop,to_local(local,origin))
            if ob:
                ob['YC_ID']=i;ob['街区号']=code
                ob['原型类别']=h['kind']
                ob['屋面高度米']=h['h'];ob['估算层数']=int(h['floors'])
                ob['高度依据']=h['guess']
                ob['东向米']=center[0];ob['南向米']=center[1]
                ob['使用情况']='仅外观，室内未建。'
                total+=1
            for k,x in models.items():items[k].append(x)
        if total!=b['count']:raise ValueError(f"Count mismatch for {code}, {total} and {b['count']}")
        d.scatter(items,origin,props)
        link_tiles(b['cells'],context,origin)
        lib.write_light(sc,book,origin)
        span=max(68.,b['width']*.87)
        camera(book,(span*.755,-span*.932,span*.733),(.0,.0,5.),44.)
        edit_view(max(88.,span*1.33),(.0,.0,6.))
        add_text(sc,title,f"{b['district']} {code}   记录面积约 {b['area']} 平方米   采用轮廓 {total} 项。\n{b['basis']}\n本文件的建筑原点设在平面几何中心。按自定义属性 YC_ID 回查建筑记录。体育馆、市府主体与东城门是单独的地标资产，作为共享街景引用。空地、隔离带或者水岸街区可没有建筑。\n关闭集合 03 可以单独编辑本街区。点阵内各点可在编辑模式下移动，方向、尺度存于属性。道路、场景物件和植被按相邻整格显示，刻意超出单个街区以便编辑转角。\n将 {code} 写入 03_blender/锁定清单.json 的 blocks 后，生成工具跳过该文件。")
        d.finish();save(dst)
def landmarks(filters):
    entries=read_json(CACHE/'individual.json')
    lights=read_json(DATA/'guide.yc')['lights']
    all_lights=[l for g in lights.values() for l in g]
    for b in entries:
        code=b['code'];title=b['title']
        if not selected(code,filters):continue
        dst=HERO/(code+'_'+title+'.blend')
        if skip(dst,'landmarks',code):continue
        sc=clean_scene(title+' · 永城')
        d=Studio(sc);root=coll('01 '+title,sc.collection);sky=coll('02 灯光与镜头',sc.collection)
        origin=(b['center'][0],.0,b['center'][1])
        setorigin(sc,origin);span=b['extent']
        with Geometry(CACHE/(code+'.ycm')) as archive:
            for key in archive:
                layer=int(key.split(',')[-1])
                batches,items=archive.read(key)
                group=coll(UNITS[layer]+' '+key,root)
                d.populate(title,batches,items,origin,group)
        near=lambda x:math.hypot(x[0]-origin[0],x[1]-origin[2])
        lamps=[l for l in sorted(all_lights,key=near) if near(l)<max(span*.6,8.0)][:35]
        lib.write_light(sc,sky,origin,lamps)
        if code=='W01':
            camera(sky,(7.,-47.,8.),(0.,0.,16.9),44.5)
            camera(sky,(-21.,-23.,36.),(.0,.0,24.),38.2,'俯视 · 顶刹',False)
            camera(sky,(3.,-8.,1.68),(.0,.0,3.11),59.,'基座 · 门洞',False)
            sc['确定部分']='八角，九层。基座标称周长 24 米，标称高度 1.6 米，总标称高度 34.6 米。'
            sc['估算部分']='门窗比例、塔刹、外挑、砖色与公园位置。'
        elif code in ('W02','W03'):
            n=(.31,-.95) if code=='W02' else (-.27,.96)
            camera(sky,(span*n[0]*1.32,span*n[1]*1.32,2.),(0.,0.,4.83),42.)
        elif code=='W05':camera(sky,(52.,-8.,5.4),(.0,.0,8.47),32.8)
        elif code=='E01':camera(sky,(span*.23,span*1.32,21.),(.0,.0,12.),36.)
        elif code=='E02':camera(sky,(-span*.22,-span*1.25,23.),(.0,.0,12.),41.)
        else:camera(sky,(span*.67,-span*.94,span*.71),(.0,.0,5.),48.)
        target=16.9 if code=='W01' else (4.7 if code in ('W02','W03') else 6.)
        edit_view(span*1.42,(0.,0.,target))
        add_text(sc,title,'独立地标编辑文件。构件按材质和原始细节层拆开，F12 可从主相机渲染。此文件便于选取轮廓，周围街景请打开所在街区或 03_blender/机位 下的场景。尺寸和参考资料请见 01_reference/实景与依据.md。')
        d.finish();save(dst)
def overview():
    dst=SRC/'永城双城总览.blend'
    sc=clean_scene('永城 · 双城总览');d=Studio(sc)
    book=coll('01 镜头与方向',sc.collection)
    divide={k:coll(f'{i+2:02} {k}',sc.collection) for i,k in enumerate(['老城','联络路','新城'])}
    source=archives(['houses','land','landmarks','district','streets'])
    origin=(.0,.0,.0)
    setorigin(sc,origin)
    for name,archive in source.items():
        for key in archive:
            x,z,level=map(int,key.split(','))
            if name=='land' and level!=1:continue
            if name=='houses' and level!=0:continue
            if name=='landmarks' and level not in (5,6,1):continue
            if name=='district' and level!=6:continue
            if name=='streets' and level!=1:continue
            batches,_=archive.read(key)
            if not batches:continue
            o=tile_origin(x,z)
            loc='老城' if o[0]<-1610. else ('新城' if o[0]>1490. else '联络路')
            d.object(MODULES[name]+' '+key,batches,o,divide[loc],to_local(o,origin),reduce=False)
    blocks0=read_json(CACHE/'blocks.json')
    borders=coll('05 街区边界 · 仅供编辑',sc.collection)
    for entry in blocks0:
        ob=wire(entry['id'],entry['outlines'],origin,borders)
        ob['采用轮廓数']=int(entry['count']);ob['区域']=entry['district']
    borders.hide_viewport=True
    cam=camera(book,(944.,-10187.,13071.),(762.,343.,.0),37.2,'01 老城与新城')
    cam.data.type='ORTHO';cam.data.ortho_scale=15050.;cam.data.clip_end=32100.
    camera(book,(-2634.,-763.,1086.),(-3151.,801.,10.),54.,'02 老城',False)
    camera(book,(5783.,-1826.,1712.),(3816.,892.,16.),53.,'03 新城',False)
    camera(book,(264.,711.,857.),(-438.,1526.,1.),48.,'04 联络路',False)
    lib.write_light(sc,book,origin)
    add_text(sc,'双城总览','总览按 256 米流送格组合主体，保留道路、楼体、地标轮廓和水面，适合检查两城距离和地标关系。关闭的第五组保留街区轮廓和编号。编辑楼栋与细部请打开对应街区。')
    edit_view(14246.,(680.,447.,.0))
    d.finish();save(dst)


def skyline(sc,db,origin,p,vdir,frustum,limit):
    # The horizon shares the low-detail prisms used by the realtime game.
    # Discard blocks already in the near archive. Use the same roof and
    # cladding split as the game, with distant lamps attenuated by depth.
    parent=coll('远景延伸 · 无碰撞',sc.collection)
    with Geometry(DATA/'backdrop.yc') as back:
        batches=[]
        for key in back:
            for b in back.read(key)[0]:
                pts=b[1][b[-1]].mean(axis=1)
                dx=pts[:,0]-p[0];dz=pts[:,2]-p[2]
                gx=np.floor(pts[:,0]/256.)*256.+128.-p[0]
                gz=np.floor(pts[:,2]/256.)*256.+128.-p[2]
                near=np.hypot(np.maximum(np.abs(gx)-128.,0),np.maximum(np.abs(gz)-128.,0))
                rad=np.hypot(dx,dz)
                keep=(near>limit-3.)&(rad<6120.)&(dx*vdir[0]+dz*vdir[1]+151.>frustum*rad)
                if not keep.any():continue
                wall=b[4][b[-1][:,0],0]<.5
                for which in (True,False):
                    selected=keep&(wall if which else ~wall)
                    if not selected.any():continue
                    out=list(select(b,selected))
                    if which:
                        out[0]=2
                        flank=out[4][:,1]>250.
                        out[4][:,0]=np.where(flank,9.,1.)
                        out[4][flank,1]-=260.
                    else:out[4].fill(.0)
                    batches.append(tuple(out))
        if batches:db.object('同源轮廓 · 6.1 km',list(merge(batches)),origin,parent,reduce=True)
    # Game ground is at y=0, place the catchment well under receiving water.
    positions=np.array([[p[0]+u*7680,-3.94,p[2]+v*7680] for u,v in ((-1,-1),(-1,1),(1,1),(1,-1))],dtype='f4')
    uv0=(positions[:,[0,2]]+np.array([6144.,5632.],dtype='f4'))/np.array([14336.,10240.],dtype='f4')
    ground=(0,positions,np.tile(np.array([0,1,0],'f4'),(4,1)),
            uv0,np.zeros((4,2),'f4'),
            np.tile(np.array([.33,.423,.409,1],'f4'),(4,1)),np.array([[0,1,2],[0,2,3]],dtype='i4'))
    plane=db.object('平原远景承托面',[ground],origin,parent,reduce=True)
    backing=bpy.data.materials.new('YC 平原 · 双城地面与沿路灯光')
    backing.use_nodes=True
    nodes=backing.node_tree
    nodes.nodes.clear()
    s=lib.Graph(nodes)
    texture=s.create('TexImage')
    texture.image=lib.image_source(ASSETS/'horizon.png')
    texture.image.alpha_mode='CHANNEL_PACKED'
    texture.extension='EXTEND'
    surface=s.create('BsdfPrincipled')
    dst=s.create('OutputMaterial')
    s.set(surface,'Base Color',texture.outputs[0])
    s.set(surface,'Roughness',.925)
    s.set(surface,'Emission Color',(.176,.092,.042,1.))
    s.set(surface,'Emission Strength',s.mul(texture.outputs[1],s.clock()))
    s.set(dst,0,surface.outputs[0])
    lib.layout(nodes,dst)
    plane.data.materials.clear()
    plane.data.materials.append(backing)
    sc.use_nodes=True
    sc.view_layers[0].use_pass_z=True
    nt=sc.node_tree
    nt.nodes.clear()
    render=nt.nodes.new('CompositorNodeRLayers')
    render.layer=sc.view_layers[0].name
    render.label='原图与距离（米）'
    def op(key,a,b):
        node=nt.nodes.new('CompositorNodeMath');node.operation=key
        for i,x in enumerate((a,b)):lib.link(nt,node.inputs[i],x)
        return node.outputs[0]
    depth=render.outputs['Depth']
    extinction=op('MULTIPLY',depth,-.000409)
    lib.schedule(extinction.node.inputs[1],-.000409,-.000746)
    extinction.node.label='空气衰减 · 双时段'
    term=op('POWER',math.e,extinction)
    amount=op('MULTIPLY',op('SUBTRACT',1.,term),op('LESS_THAN',depth,68000.))
    mix=nt.nodes.new('CompositorNodeMixRGB')
    mix.label='远近层次 · 日与暮'
    nt.links.new(amount,mix.inputs[0])
    nt.links.new(render.outputs['Image'],mix.inputs[1])
    lib.schedule(mix.inputs[2],(.455,.554,.671,1.),(.081,.108,.187,1.))
    final=nt.nodes.new('CompositorNodeComposite')
    nt.links.new(mix.outputs[0],final.inputs[0])
    lib.layout(nt,final)
    sc.render.use_compositing=True

def portfolio(v,files):
    # Export the same LOD geometry as the game for a named camera. The
    # near margin includes shadow casters outside the image. Ultradistant
    # streets at the back of the camera are discarded before materialization.
    p=v['position'];q=v['look']
    vdir=np.asarray([q[0]-p[0],q[2]-p[2]],float)
    vdir/=max(.001,np.linalg.norm(vdir))
    pitch=abs(math.radians(v['pitch']))
    half=math.radians(v['fov'])*.5
    # An oblique camera has a wider horizontal ground footprint than a
    # level one. Nadir views see ground in all compass directions. A
    # forward wedge used to cut off the southern half of the sports park.
    nadir=pitch+half>=math.pi*.5-.015
    side=math.tan(half)*16./9.
    depth=math.cos(pitch)-math.tan(half)*math.sin(pitch)
    frustum=-1. if nadir else math.cos(math.atan2(side,depth)+.31)
    detail=1.12 if not 'draft' in args_() else .82
    step=[1380.,1370.,362.,134.,75.,1820.,530.]
    if nadir and pitch>math.radians(80):
        footprint=p[1]*math.hypot(side,math.tan(half))+135.
        step=[min(footprint,x) for x in step]
    sc=clean_scene(v['id']+' · '+v['title'])
    db=Studio(sc)
    rig=coll('00 机位与灯光',sc.collection)
    origin=(round(p[0]/10.)*10.,0.,round(p[2]/10.)*10.)
    setorigin(sc,origin)
    c=camera(rig,to_local(p,origin),to_local(q,origin),v['fov'],v['id']+' · '+v['title'])
    c['来源']=v['reference']
    sc['实景参照']=v['notes']
    for name,archive in files.items():
        master=coll(MODULES[name],sc.collection)
        objects=defaultdict(list)
        for key in archive:
            tx,tz,level=map(int,key.split(','))
            effect=step[level]*detail
            center=tile_origin(tx,tz)
            dx=center[0]-p[0];dz=center[2]-p[2]
            distance=math.hypot(max(abs(dx)-128.,0),max(abs(dz)-128.,0))
            if distance>effect:continue
            if dx*vdir[0]+dz*vdir[1]+261.<frustum*math.hypot(dx,dz):continue
            batches,props=archive.read(key)
            tag=f'{UNITS[level]} {tx} {tz}'
            for layer in batches:
                # Keep all meshes in the central tile. Outlying repeated
                # collections are clipped by visible region and height.
                if distance>203 and level in (2,3,4):
                    pts=layer[1];ix=layer[-1]
                    pts=pts[ix[:,0]]
                    dx=pts[:,0]-p[0];dz=pts[:,2]-p[2]
                    worth=dx*vdir[0]+dz*vdir[1]+90.>frustum*np.hypot(dx,dz)
                    if not worth.any():continue
                    if not worth.all():layer=select(layer,worth)
                db.object(tag+' '+lib.PART[layer[0]],[layer],origin,master)
            for k,rows in props.items():
                dx=rows[:,3]-p[0];dz=rows[:,11]-p[2]
                d=np.hypot(dx,dz)
                keep=(d<effect+84.)&(dx*vdir[0]+dz*vdir[1]+53.>frustum*d)
                if k in ('far_plane','far_poplar','far_willow'):keep&=(d>137.)
                if np.any(keep):objects[k].append(rows[keep])
        if objects:db.scatter(objects,origin,master,amount=7)
    skyline(sc,db,origin,p,vdir,frustum,7000. if nadir else step[0]*detail)
    table=read_json(DATA/'guide.yc')
    light=[k for group in table['lights'].values() for k in group if math.hypot(p[0]-k[0],p[2]-k[1])<66.]
    light.sort(key=lambda s:math.hypot(p[0]-s[0],p[2]-s[1]))
    lib.write_light(sc,rig,origin,light[:14])
    edit_view(47.,(.0,.0,3.),cam=True)
    add_text(sc,v['title'],f"{v['id']}    {v['title']}\n垂直视场 {v['fov']}°，36 mm 横幅等效焦距 {v['lens']} mm。位置和朝向与游戏相机表共用。\n{v['notes']}\n场景保留图像和投影需要的周围模型。完整各方向编辑请进对应街区。此组合不含玩家与动态交通。画面的精确对照以坐标和几何为准，Cycles 的天空照度、间接光、透明物和灯光与游戏着色器不同。")
    db.finish()
    log('同机位',v['id'],'mesh faces',db.tri,'objects',db.count,'props',db.placed)
    return sc
def set_renderer(scene,draft=False):
    try:
        pref=bpy.context.preferences.addons['cycles'].preferences
        for choice in ['OPTIX','CUDA','HIP','ONEAPI']:
            try:
                pref.compute_device_type=choice
                pref.refresh_devices()
                avail=[a for a in pref.devices if a.type==choice]
                if not avail:continue
                for dev in pref.devices:dev.use=dev.type==choice
                scene.cycles.device='GPU'
                log('Cycles',choice,[d.name for d in avail]);break
            except (ValueError,TypeError):pass
        else:
            log('Cycles CPU')
    except Exception:traceback.print_exc()
    scene.render.resolution_percentage=50 if draft else 100
    scene.cycles.samples=5 if draft else 44
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.09 if draft else .033
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.image_settings.compression=25
    scene.render.use_persistent_data=False
    scene.render.threads_mode='FIXED'
    scene.render.threads=9
def render_pair(sc,code):
    draft='draft' in args_()
    dst=ROOT/'work/shots' if draft else REVIEW/'机位'/'Blender'
    dst.mkdir(exist_ok=True,parents=True)
    # Cycles treats missing HDR and opacity maps as magenta, even when
    # render() returns FINISHED. Fail before writing an unusable reference.
    for im in bpy.data.images:
        if im.source!='FILE' or not im.filepath or im.packed_file:continue
        resolved=Path(bpy.path.abspath(im.filepath,library=im.library))
        if not resolved.is_file():raise FileNotFoundError(f'{code}: {im.name} {resolved}')
    set_renderer(sc,draft)
    for f,s in [(1,'day'),(121,'dusk')]:
        if 'day' in args_() and f!=1:continue
        if 'dusk' in args_() and f==1:continue
        target=dst/((('ref_' if draft else '')+code+'_'+s)+'.png')
        if 'resume' in args_() and target.exists() and target.stat().st_size>30000:continue
        sc.frame_set(f)
        sc.render.filepath=str(target)
        log('FRAME',f,code,s)
        status=bpy.ops.render.render(write_still=True)
        if 'FINISHED' not in status:raise RuntimeError(status)
        log('RENDER',target.name,target.stat().st_size)
    sc.frame_set(1)
def views(filters):
    points=read_json(DATA/'cameras.yc')
    files=archives(KINDS)
    for v in points:
        code=v['id']
        if not selected(code,filters):continue
        dst=GALLERY/(code+'.blend')
        exists=skip(dst,'views',code)
        if exists or 'baked' in args_():
            if 'render' not in args_():continue
            bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
            sc=bpy.context.scene
        else:
            sc=portfolio(v,files)
            if 'draft' not in args_():
                save(dst)
                if 'render' in args_():
                    # save(copy=True) leaves the previous base path active.
                    # Load exactly what the user will open, resolving the
                    # relative paths of local and nested shared textures.
                    bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
                    sc=bpy.context.scene
        if 'render' in args_():render_pair(sc,code)
        gc.collect()
def main():
    a=args_()
    if not a:raise ValueError('Select library, environment, blocks, landmarks, view or overview.')
    k=a[0];filters=[x for x in a[1:] if x not in ('resume','draft','render','day','dusk','baked')]
    if k=='library':make_master()
    elif k=='environment':public_space(filters)
    elif k=='blocks':blocks(filters)
    elif k=='landmarks':landmarks(filters)
    elif k=='overview':overview()
    elif k=='view':views(filters)
    else:raise ValueError(k)
    log('COMPLETE',k)
if __name__=='__main__':main()
