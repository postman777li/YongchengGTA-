"""Rebuild the independent landmark set for UE from third-edition geometry.
Run with Blender background factory startup. This reads the existing archives
without touching them. Trees and ground vegetation belong to the city scatter.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode = True
S = Path(__file__).resolve().parent
sys.path[:0] = [str(S), str(S.parents[1] / 'scripts')]
from collections import Counter, defaultdict
from functools import lru_cache
import gc, json, math
import bpy
import numpy as np
import yard as y
import citymesh as cm

# x east and z south in the source. Do not round the placement anchor to the
# nearest cell. Art is exported near zero to retain detail at UE import time.
SITES = {
    'E01_Arena': (2234.37, -1414.10),
    'W02_PaifangSouth': (-3064.56, -515.55),
    'W03_PaifangNorth': (-2949.64, -941.40),
    'W05_ZhongshanGate': (-2697.039, -904.111),
    'W01_W04_Chongfa': (-2992.70, -1140.20),
    'E02_CivicHall': (4076.918, -132.964),
    'E03_PeoplesSquare': (4054.50, 113.30),
    'E03_WestGarden': (3780., 158.),
    'E03_EastGarden': (4210., 158.),
    'E04_Lakefront': (5126., -3209.),
    'E05_StarCourt': (5221., -2895.),
    'E06_WestBank': (3984., 2420.),
    'E06_CentreBank': (4202., 2420.),
    'E06_EastBank': (4480., 2420.)
}
SCATTER = {'plane0','plane1','plane2','poplar0','poplar1','cedar0','cedar1',
           'willow','groundcover','shrub','flowers'}
LABELS = {180:'永城市人民政府',181:'永城体育馆',182:'人民广场',
          184:'街坊牌',186:'崇法寺塔',192:'永城'}

def group(x,z):
    if x == -12:
        return {-5:'W01_W04_Chongfa',-3:'W02_PaifangSouth',-4:'W03_PaifangNorth'}[z]
    if x == -11: return 'W05_ZhongshanGate'
    if x == 8: return 'E01_Arena'
    if x >= 18: return 'E04_Lakefront' if z <= -13 else 'E05_StarCourt'
    if z >= 8: return {15:'E06_WestBank',16:'E06_CentreBank',17:'E06_EastBank'}[x]
    if z < 0: return 'E02_CivicHall'
    return {14:'E03_WestGarden',15:'E03_PeoplesSquare',16:'E03_EastGarden'}[x]

def materials():
    # Diffuse means measured in linear space in the local material library.
    # Vertex colours carry all of the source's individual panel tinting.
    y.pbr('LM_Stone','white_plaster_02',[3.21,3.51,4.21],.704,1.75)
    y.pbr('LM_Bond','concrete_brick_wall_001',[2.52,3.07,4.02],.806,2.75)
    y.pbr('LM_Walk','concrete_pavers',[4.76,5.79,7.47],.696,3.21)
    y.pbr('LM_Lawn','leafy_grass',[2.12,2.94,5.72],.92,2.55)
    y.pbr('LM_Timber','rough_wood',[5.82,6.85,8.51],.637,2.01)
    y.pbr('LM_Cement','brushed_concrete',[4.49,5.30,6.59],.723,2.97)
    y.mat('LM_Metal',[.962,.981,1.],.294,.604)
    y.mat('LM_Window',[1.19,1.31,1.47],.136,.455)
    y.mat('LM_Fixture',[1.,.974,.939],.308,.084,emit=.14)
    y.mat('LM_Enamel',[.906,.924,.94],.347,.241)
    y.mat('LM_Water',[.737,.879,.967],.103,.266)
    y.mat('LM_Plaque',[1.,1.,1.],.446,.145)
    y.mat('LM_Relief',[1.,1.,1.],.291,.498)
    y.mats['LM_Window']['double'] = True
    y.mats['LM_Water']['double'] = True

@lru_cache(None)
def glyph(char):
    old = y.geo
    y.geo = y.Geometry()
    y.letters(char,'LM_Relief',0.,0.,0.,1.,1.,.018,'ma')
    p = np.asarray(y.geo.v)
    faces = y.geo.f
    y.geo = old
    assert len(p) and len(faces), char
    p -= .5*(p.max(axis=0)+p.min(axis=0))
    return p, faces

def plaque(code, points, raw_normal, origin):
    # Remove the legacy atlas plane. Place real raised lettering and two
    # recessed edge courses on the exact recorded face of each gateway.
    text = LABELS[code]
    p = cm.coords(points,origin)
    x,n,z = p.mean(axis=0).tolist()
    w = np.linalg.norm(p[1]-p[0])
    h = np.ptp(p[:,2])
    angle = math.atan2(raw_normal[0],raw_normal[2])
    cs,sn = math.cos(angle),math.sin(angle)
    tangent = np.array([cs,sn,0.])
    out = np.array([sn,-cs,0.])
    pos = np.array([x,n,z])
    light = code in (184,192,180)
    stone = (.58,.494,.363) if light else (.076,.053,.036)
    ink = (.402,.017,.009) if code==180 else ((.037,.021,.012) if light else (.933,.672,.238))
    rim = (.214,.151,.082) if light else (.545,.382,.141)
    def panel(dx,dz,depth,width,height,thick,tint):
        q = pos+dx*tangent+depth*out
        y.box('LM_Plaque',q[0],q[1],q[2]+dz,width,thick,height,tint,ang=angle)
    panel(0.,0.,0.,w,h,.022,stone)
    for side in (-1,1):
        panel(0.,side*h*.453,.013,w-.071*h,.019*h,.009,rim)
        panel(side*(.5*w-.045*h),0.,.013,.019*h,h*.89,.009,rim)
    step = (w-(1.22 if code==184 else .94)*h)/(len(text)-1)
    if len(text)==2: step = .426*w
    if code == 184: step = .317*w
    for i,ch in enumerate(text):
        vertices,faces = glyph(ch)
        scale = min(.74*h/np.ptp(vertices[:,2]),.85*step/np.ptp(vertices[:,0]))
        t = (i-(len(text)-1)*.5)*step
        pts = pos + (vertices[:,0:1]*scale+t)*tangent + (.014 + (.018-vertices[:,1:2])*scale)*out
        pts[:,2] += vertices[:,2]*scale
        y.geo.add(pts.tolist(),faces,'LM_Relief',ink,axis=(0,2))

@lru_cache(None)
def flowers():
    # Same photographed plant library and UV convention as the school yard.
    # In this archive planter leaves use an unsupported alpha-atlas shader.
    path = y.H/'flower_gazania_1k.gltf'
    src = json.loads(path.read_text())
    pri = src['meshes'][0]['primitives'][0]
    def decode(ix,k):
        a = src['accessors'][ix]
        b = src['bufferViews'][a['bufferView']]
        return np.memmap(path.parent/src['buffers'][b['buffer']]['uri'],mode='r',
            offset=b.get('byteOffset',0)+a.get('byteOffset',0),
            dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],
            shape=(a['count'],k))
    attrs = pri['attributes']
    p = decode(attrs['POSITION'],3)
    norm = decode(attrs['NORMAL'],3)
    uv = decode(attrs['TEXCOORD_0'],2)
    f = decode(pri['indices'],1).reshape(-1,3).astype('i')
    scale = np.array([1.09,1.21,.72],dtype='f')
    p = (p-.5*(p.max(0)+p.min(0)))*scale
    p[:,1] += .765
    return 5,p,norm/scale,uv,np.zeros((len(p),2),'f'),np.ones((len(p),4),'f'),f

def prop_parts(props, key, transforms):
    batches,_ = props.read(key)
    parts = [b for b in batches if b[0]!=5]
    if key == 'planter': parts.append(flowers())
    for tr in transforms:
        mat = tr[:12].reshape(3,4)
        inv = np.linalg.inv(mat[:,:3])
        for stage,v,n,uv,tag,rgb,indices in parts:
            q = v@mat[:,:3].T+mat[:,3]
            normal = n@inv
            normal /= np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1.e-8)
            if key == 'runabout':
                color = rgb.copy()
                color[tag[:,0]==12] *= tr[12:]
            else: color = rgb*tr[12:]
            yield stage,q,normal,uv,tag,color,indices

def assign(g, name):
    # Code values are local to each surface family.
    stage = g['layer']
    first = g['triangles'][:,0]
    kind = np.rint(g['control'][first,0]).astype('i')
    table = {
        0: {0:'Stone',1:'Metal',2:'Window',3:'Fixture',4:'Fixture',6:'Enamel',
            7:'Timber',8:'Stone',12:'Enamel',14:'Window',17:'Bond',
            18:'Enamel' if name=='E01_Arena' else 'Stone',20:'Window',22:'Water'},
        1: {1:'Walk',2:'Walk',3:'Lawn',4:'Cement',8:'Metal',9:'Cement'},
        2: {5:'Stone'}, 4:{2:'Water'}, 5:{0:'Flower'}, 7:{0:'Window'}}
    keys = []
    slots = np.full(len(stage),-1,dtype='i')
    for layer in np.unique(stage):
        m = stage==layer
        for k in np.unique(kind[m]):
            match = m & (kind==k)
            label = table[layer][k]
            key = 'LM_'+label if label!='Flower' else label
            if key not in keys: keys.append(key)
            slots[match] = keys.index(key)
    assert (slots>=0).all()
    return keys,slots

def unwrap(g, slot_names, slots, origin):
    v = g['vertices']
    n = np.abs(g['normals'])
    ground = n[:,2] > .704
    plane_u = np.where(n[:,0]>.717,v[:,1]+(-origin[2]),v[:,0]+origin[0])
    plane_v = np.where(ground,v[:,1]+(-origin[2]),v[:,2])
    uv = g['uv'].copy()
    for i,mat in enumerate(slot_names):
        mask = (slots==i) & ~np.isin(g['layer'],(1,5))
        if not mask.any(): continue
        idx = g['triangles'][mask].ravel()
        scale = y.mats[mat].get('uv',1.)
        uv[idx,0] = plane_u[idx]/scale
        uv[idx,1] = plane_v[idx]/scale
    # Subtract integer tile offsets before the engine's half-precision UV
    # storage. Preserve true scale instead of quantizing 1600th tile detail.
    for i,mat in enumerate(slot_names):
        if mat=='Flower': continue
        idx = g['triangles'][slots==i].ravel()
        local = uv[idx]
        uv[idx] = local-np.floor(.5*(local.min(0)+local.max(0)))
    return uv

def export(name, g, origin):
    mesh_name = 'SM_LM_'+name
    keys,slots = assign(g,name)
    uv = unwrap(g,keys,slots,origin)
    v,n,f = g['vertices'], g['normals'],g['triangles']
    assert np.isfinite(v).all() and np.isfinite(uv).all() and np.isfinite(n).all()
    rot = np.array([1.,-1.,1.],'f')
    def arr(a,fmt='f'): return np.ascontiguousarray(a,dtype=fmt).ravel()
    mesh = bpy.data.meshes.new(mesh_name)
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set('co',arr(v[:,[1,0,2]]*rot))
    mesh.loops.add(f.size)
    mesh.loops.foreach_set('vertex_index',arr(f,'i'))
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i'))
    mesh.update(calc_edges=True)
    obj = bpy.data.objects.new(mesh_name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    for key in keys:
        mat = bpy.data.materials.get(key) or bpy.data.materials.new(key)
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',slots)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype='?'))
    uvlayer = mesh.uv_layers.new(name='UVMap')
    uvlayer.data.foreach_set('uv',arr(uv[f]))
    colors = mesh.color_attributes.new(name='Patina',type='BYTE_COLOR',domain='POINT')
    colors.data.foreach_set('color',arr(np.clip(g['colour'],0.,1.)))
    norm = n[:,[1,0,2]]*rot
    norm /= np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1.e-8)
    mesh.normals_split_custom_set_from_vertices(np.ascontiguousarray(norm,'f'))
    y.save(obj,mesh_name,True,False,keys)
    y.put(mesh_name,float(origin[0]),-float(origin[2]),0.)
    if len(y.geo.f):
        title = mesh_name+'_Type'
        y.flush(title,block=False,place=False)
        y.put(title,float(origin[0]),-float(origin[2]),0.)

def build(name, cells, archive, props, histogram):
    ox,oz = SITES[name]
    origin = [ox,0.,oz]
    batches = []
    tags = []
    static = defaultdict(list)
    for cell in cells:
        base,instances = archive.read(cell)
        for b in base:
            stage,v,n,uv,ctrl,col,faces = b
            histogram['source'] += len(faces)
            if stage!=3:
                batches.append(b)
                continue
            assert len(v)%4==0 and len(v)==2*len(faces)
            for j in range(0,len(v),4):
                tile = (uv[j:j+4].mean(axis=0)*[8,32]).astype('i')
                code = int(tile[0]+tile[1]*8)
                plaque(code,v[j:j+4],n[j],origin)
                tags.append(LABELS[code])
                histogram['plaques'] += 1
        for k,values in instances.items():
            if k.startswith('far_') or k in SCATTER: continue
            static[k].extend(values)
    for key,trs in static.items():
        histogram['props'] += len(trs)
        batches.extend(prop_parts(props,key,trs))
    data = cm.prepare(cm.merge(batches),origin)
    if not data: return
    histogram['triangles'] += len(data['triangles'])
    histogram['degenerate'] += data['degenerate']
    histogram['text_triangles'] += sum(len(f)-2 for f in y.geo.f)
    print('SITE',name,origin,len(cells),tags,flush=True)
    del batches
    export(name,data,origin)

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    histogram = Counter()
    with cm.Geometry(cm.DATA/'landmarks.yc') as src, cm.Geometry(cm.DATA/'props.yc') as props:
        groups = defaultdict(list)
        for key in src:
            x,z,layer = map(int,key.split(','))
            groups[group(x,z)].append(key)
        assert not set(groups)-set(SITES)
        for name in SITES:
            build(name,groups[name],src,props,histogram)
            gc.collect()
    used = {k for m in y.models.values() for k in m['slots']}
    result = {'models':y.models,'instances':y.instances,'mats':{k:y.mats[k] for k in sorted(used)}}
    assert len(y.models)==len(y.instances)
    total = sum((y.A/(s+'.fbx')).stat().st_size for s in y.models)
    print('LANDMARKS',len(y.models),len(used),round(total/1048576,2),'MiB',dict(histogram),flush=True)
    (y.A/'landmarks.json').write_text(json.dumps(result,ensure_ascii=False),'utf8')

if __name__ == '__main__': main()
