"""Portable glTF 2.0 exchange versions of the city modules.
Godot streams the same arrays from .yc; these GLB versions are independent
assets for editing and import. They retain UVs and linear vertex colours.
"""
from citymesh import *
import struct,hashlib,base64,zlib
from collections import Counter
from math import *
DST=SRC/'交换模型'
def align(b):return (len(b)+3)//4*4-len(b)
class File:
    def __init__(self):
        self.blob=bytearray()
        self.man=dict(asset=dict(version='2.0',generator='Yongcheng metric modeler',copyright='Original work with Overture / OpenStreetMap / CNBH footprint and height estimates. See project notices.'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[])
        self.mats={}
        self.textures={}
        self.shared={}
    def drop(self,field,obj):
        arr=self.man.setdefault(field,[]);idx=len(arr)
        arr.append(obj)
        return idx
    def section(self,data,target=None):
        self.blob.extend(b'\0'*align(self.blob))
        entry=dict(buffer=0,byteOffset=len(self.blob),byteLength=len(data))
        self.blob.extend(data)
        if target:entry['target']=target
        return self.drop('bufferViews',entry)
    def coord(self,data,shape='VEC3',position=False):
        idx=shape=='SCALAR'
        a=data.astype(('<u2' if data.max()<65535 else '<u4') if idx else '<f4',copy=False)
        section=self.section(a.tobytes(),34963 if idx else 34962)
        acc=dict(componentType=(5123 if a.itemsize==2 else 5125) if idx else 5126,type=shape,bufferView=section,count=a.size if idx else len(a))
        if position:acc.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        return self.drop('accessors',acc)
    def image(self,key):
        if key in self.textures:return self.textures[key]
        data=(ASSETS/(key+'.png')).read_bytes()
        image=self.drop('images',dict(name=key,mimeType='image/png',bufferView=self.section(data)))
        slot=self.drop('textures',dict(source=image))
        self.textures[key]=slot
        return slot
    def material(self,stage,code):
        key=stage,code
        if key in self.mats:return self.mats[key]
        pbr=dict(metallicFactor=.0,roughnessFactor=.715)
        mat=dict(name=f'YC {stage}.{code}',pbrMetallicRoughness=pbr,extras={'layer':stage,'code':code})
        if stage==0:
            if code in (1,2,12,20,23):pbr.update(roughnessFactor=.242,metallicFactor=.376)
            if code in (3,4,14,15,21):mat['emissiveFactor']=[.21,.146,.083]
        if stage==2:
            pbr.update(roughnessFactor=.83)
        if stage in (3,6):
            pbr.update(baseColorTexture=dict(index=self.image('lettering' if stage==3 else 'posters')))
            mat['doubleSided']=True
        if stage==5 and code>0:
            pbr.update(baseColorTexture=dict(index=self.image('leaves')))
            mat.update(alphaMode='MASK',alphaCutoff=.46,doubleSided=True)
        if stage==7:
            pbr.update(baseColorFactor=[.74,.85,.96,.286],metallicFactor=.29,roughnessFactor=.142)
            mat.update(alphaMode='BLEND',doubleSided=True)
        if stage==4:
            pbr.update(metallicFactor=.35,roughnessFactor=.13)
        idx=self.drop('materials',mat)
        self.mats[key]=idx
        return idx
    def mesh(self,batches,title,origin):
        data=prepare(batches,origin)
        if not data:return None
        verts=data['vertices'][:,[0,2,1]].copy()
        verts[:,2]*=-1
        norm=data['normals'][:,[0,2,1]].copy()
        norm[:,2]*=-1
        norm/=np.maximum(1.e-8,np.linalg.norm(norm,axis=1,keepdims=True))
        norm[np.linalg.norm(norm,axis=1)<.13]=(0.,1.,0.)
        uv=data['uv'];uv[:,1]=1.-uv[:,1]
        indices=data['triangles']
        ctrl=data['control']
        colours=data['colour'][:,:3]
        channels={'POSITION':self.coord(verts,position=True),'NORMAL':self.coord(norm),'TEXCOORD_0':self.coord(uv,'VEC2'),'COLOR_0':self.coord(colours),'_YC_V0':self.coord(ctrl,'VEC2')}
        stage=data['layer']
        codes=np.rint(ctrl[indices[:,0],0]).astype(int)
        codes[(stage>=3)&(stage!=5)]=0
        keys=stage*100+codes
        prim=[]
        for idx in np.unique(keys):
            sel=indices[keys==idx]
            if not len(sel):continue
            prim.append(dict(attributes=channels,indices=self.coord(sel,'SCALAR'),material=self.material(int(idx//100),int(idx%100)),mode=4))
        if not prim:return None
        return self.drop('meshes',dict(name=title,primitives=prim))
    def asset(self,name,models):
        if name in self.shared:return self.shared[name]
        mesh=self.mesh(models.read(name)[0],name,(.0,.0,.0))
        self.shared[name]=mesh
        return mesh
    def place(self,name,mesh,matrix=None,**meta):
        if mesh is None:return
        node=dict(name=name,mesh=mesh)
        if matrix is not None:node['matrix']=matrix.T.ravel().tolist()
        if meta:node['extras']=meta
        idx=self.drop('nodes',node)
        self.man['scenes'][0]['nodes'].append(idx)
    def save(self,dst):
        self.blob.extend(b'\0'*align(self.blob))
        self.man['buffers']=[dict(byteLength=len(self.blob))]
        manifest=json.dumps(self.man,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf8')
        manifest+=b' '*align(manifest)
        dst.parent.mkdir(exist_ok=True,parents=True)
        with dst.open('wb') as out:
            out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(self.blob)+len(manifest),len(manifest),b'JSON'))
            out.write(manifest)
            out.write(struct.pack('<I4s',len(self.blob),b'BIN\0'))
            out.write(self.blob)
        return dict(file=dst.relative_to(DST).as_posix(),nodes=len(self.man['nodes']),meshes=len(self.man['meshes']),bytes=dst.stat().st_size)
def inspect(dst):
    with dst.open('rb') as f:
        magic,version,size,n,tag=struct.unpack('<4sIII4s',f.read(20));assert magic==b'glTF' and version==2 and tag==b'JSON' and size==dst.stat().st_size
        info=json.loads(f.read(n))
        num,type0=struct.unpack('<I4s',f.read(8));assert num+n+28==size and type0==b'BIN\0'
        for v in info['bufferViews']:assert v.get('byteOffset',0)+v['byteLength']<=num
        for m in info['meshes']:
            for p in m['primitives']:
                acc=info['accessors'][p['indices']];sl=info['bufferViews'][acc['bufferView']]
                f.seek(28+n+sl.get('byteOffset',0))
                a=np.frombuffer(f.read(sl['byteLength']),'<u2' if acc['componentType']==5123 else '<u4')
                assert len(a)%3==0 and len(a)==acc['count'] and int(a.max())<info['accessors'][p['attributes']['POSITION']]['count']
def build():
    report=[]
    with Geometry(DATA/'props.yc') as models:
        for it in read_json(CACHE/'individual.json'):
            k=it['code'];title=it['title']
            origin=np.array([it['center'][0],0.,it['center'][1]])
            scene=File()
            with Geometry(CACHE/(k+'.ycm')) as file:
                for key in file:
                    batches,props=file.read(key)
                    scene.place(title+' '+key,scene.mesh(batches,title+' '+key,origin))
                    for kind,arr in props.items():
                        asset=scene.asset(kind,models)
                        for tr in arr:
                            a=tr[:12].reshape(3,4)
                            matrix=np.eye(4);matrix[:3,:4]=a
                            matrix[:3,3]-=origin
                            scene.place(kind,asset,matrix,tint=tr[12:].tolist())
            dst=DST/(k+'_'+title+'.glb')
            report.append(scene.save(dst));inspect(dst)
        for name in models:
            fi=File()
            fi.place(name,fi.asset(name,models))
            dst=DST/'组件'/(name+'.glb')
            report.append(fi.save(dst))
            inspect(dst)
        # A complete articulated car and motorcycle, including all wheels.
        for name,body,components in [
            ('双城摩托','roadster',[('moto_front',0.,.307,.703),('moto_rear',0.,.313,-.704)]),
            ('东方轿车','sedan',[('sedan_wheel',x,.335,z) for x in [-.806,.806] for z in [-1.365,1.365]])]:
            fi=File()
            fi.place(body,fi.asset(body,models))
            for k,x,y,z in components:
                a=np.eye(4);a[:3,3]=(x,y,z)
                fi.place(k,fi.asset(k,models),a)
            dst=DST/(name+'.glb')
            report.append(fi.save(dst));inspect(dst)
    write_json(DST/'模型索引.json',report)
    print('GLB',len(report),'bytes',sum(x['bytes'] for x in report))
if __name__=='__main__':build()
