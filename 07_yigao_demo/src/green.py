from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from yard import *
import yard as yd
bpy.ops.wm.read_factory_settings(use_empty=True)
def tree():
    src=np.load(A/'tree.npz')
    vs=src['v'];f=src['f'];uv=src['uv'];shade=src['shade']
    mesh=bpy.data.meshes.new('PlaneTree')
    mesh.from_pydata(np.stack([vs[:,1],-vs[:,0],vs[:,2]],1).tolist(),[],f.tolist());mesh.update()
    ob=bpy.data.objects.new('PlaneTree',mesh)
    bpy.context.scene.collection.objects.link(ob)
    for k in ['Trunk','Foliage']:mesh.materials.append(bpy.data.materials.new(k))
    mesh.polygons.foreach_set('material_index',np.ascontiguousarray(src['slot'],dtype='i'))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    u=mesh.uv_layers.new(name='UVMap')
    u.data.foreach_set('uv',np.ascontiguousarray(uv[f],dtype='f').ravel())
    col=mesh.color_attributes.new(name='Variation',type='BYTE_COLOR',domain='POINT')
    col.data.foreach_set('color',np.ascontiguousarray(np.c_[shade,shade,shade*.96,np.ones(len(shade))],dtype='f').ravel())
    save(ob,'SM_Crown',False,False,['Trunk','Foliage'])
def groundcover(source,key,m,n=0):
    src=json.loads((H/(source+'_1k.gltf')).read_text())
    def buf(ix):
        a=src['accessors'][ix];bb=src['bufferViews'][a['bufferView']]
        fmt={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']]
        count=bb['byteLength']//np.dtype(fmt).itemsize
        return np.memmap(H/(source+'.bin'),mode='r',dtype=fmt,offset=bb.get('byteOffset',0)+a.get('byteOffset',0),shape=(count,))
    pri=src['meshes'][n]['primitives'][0]
    v=buf(pri['attributes']['POSITION']).reshape(-1,3).astype(float)
    v=v[:,[0,2,1]]*[1,-1,1]
    v[:,2]-=np.min(v[:,2])
    v[:,:2]-=v[v[:,2]<.12*v[:,2].max(),:2].mean(0)
    f=buf(pri['indices']).reshape(-1,3)
    uv=buf(pri['attributes']['TEXCOORD_0']).reshape(-1,2)*[1,-1]+[0,1]
    yd.geo.add(v.tolist(),f.tolist(),m,.956,uv[f].tolist(),True)
    flush(key,False,place=False)
tree()
groundcover('shrub_02','SM_Bush','Bush')
groundcover('shrub_03','SM_Shrub','Shrub')
groundcover('grass_medium_02','SM_Weed','Weeds')
groundcover('flower_gazania','SM_Flower','Flower')
for s in [-1,1]:
    for j in range(21):
        y=-18.5+j*4.164
        x=s*(19.89+rng.random()*2.8 if y<3 else 15.853+rng.random()*2.645)
        h=rng.uniform(.526,.713) if y<4 else rng.uniform(.399,.554)
        if 1.<y<7.:continue
        put('SM_Crown',x,y,-.15,(h*.89,h*.92,h),rng.uniform(0,360))
        pier('Bark',x,y,-.179,3.91,h*.413,11,.819,h*.286)
        pier('Plaster',x,y,-.14,1.32,h*.43,11,.761,h*.399)
        if y>0:
            box('Plaster',x,y,.087,1.884,1.766,.173,.759)
            box('Ground',x,y,.177,1.732,1.612,.026)
        for q in range(2):
            put('SM_Bush',x+rng.uniform(-.78,.78),y+rng.uniform(-1.342,1.342),-.08,rng.uniform(.89,1.45),rng.uniform(-181,181))
    for j in range(12):
        y=-19+j*6.08;x=s*rng.uniform(25.61,29.91)
        put('SM_Crown',x,y,-.12,rng.uniform(.66,.954),rng.uniform(0,360))
    for j in range(9):
        x=s*(22+j*7.422);y=rng.uniform(-49.83,-44.55)
        put('SM_Crown',x,y,-.11,rng.uniform(.49,.712),rng.uniform(0,360))
        pier('Plaster',x,y,0,1.314,.215,9,.758,.192)
    for j in range(8):
        x=s*(29+j*8.762)
        put('SM_Crown',x,rng.uniform(6.71,24.),-.07,rng.uniform(.62,.89),rng.uniform(0,360))
    for j in range(17):
        put('SM_Weed',s*(17.935+rng.uniform(-.066,.067)),rng.uniform(-51.39,-5.02),.013,rng.uniform(.44,1.17),rng.uniform(0,360))
for j in range(37):
    x=-3.814+7.62*j/36
    put('SM_Shrub',x,-1.471+rng.uniform(-.074,.074),.486,(1.74,2.314,rng.uniform(1.413,1.81)),rng.uniform(-180,180))
    if j%2==0:put('SM_Flower',x,-1.018,.72,rng.uniform(.76,1.239),rng.uniform(0,360))
flush('SM_TrunkGuards',True)
manifest('plants')

