"""Reader for the city's geometry container. Usable by Blender's bundled
Python or standalone Python without Godot, GIS, pickle or network access.
A cell is six typed arrays per mesh surface and a list of affine transforms.
"""
from pathlib import Path
import gzip,struct,json,io,os,math
from collections import defaultdict
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'04_game/world'
ASSETS=ROOT/'04_game/assets'
SRC=ROOT/'03_blender'
REVIEW=ROOT/'05_review'
KINDS=['land','houses','streets','trees','alleys','district','landmarks','extras']
CACHE=ROOT/'work/layout'
SCALE=256.
SWAP=np.asarray([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]],dtype='f4')
EPS=1.e-7
PAIR=struct.Struct('<II');NUM=struct.Struct('<I')
BATCH=[(36,'<f4',3),(36,'<f4',3),(35,'<f4',2),(35,'<f4',2),(37,'<f4',4),(30,'<i4',1)]
def coords(raw,origin=(0,0,0)):
    a=raw[:,[0,2,1]].copy()
    a[:,0]-=origin[0];a[:,1]=origin[2]-a[:,1];a[:,2]-=origin[1]
    return np.ascontiguousarray(a,dtype=np.float32)
def to_local(p,origin=(0,0,0)):
    return p[0]-origin[0],origin[2]-p[2],p[1]-origin[1]
def north(p):
    return p[0],-p[2],p[1]
def worldXZ(p):return p[0],p[2]
def linearize(c):
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def decode(data):
    pos=0
    def read_int():
        nonlocal pos
        v=NUM.unpack_from(data,pos)[0];pos+=4;return v
    def typed(code,dtype,count):
        nonlocal pos
        tag,n=PAIR.unpack_from(data,pos);pos+=8
        if tag!=code:raise ValueError('Packed array '+str(tag)+' expected '+str(code))
        value=np.frombuffer(data,dtype,count=n*count,offset=pos)
        pos+=value.nbytes
        return value.reshape(-1,count if count>1 else (3 if tag==30 else 16))
    props={};batches=[]
    for i in range(read_int()):
        material=read_int()
        batches.append((material,*[typed(*q) for q in BATCH]))
    for j in range(read_int()):
        n=read_int()
        name=data[pos:pos+n].decode('utf8');pos+=n
        props[name]=typed(32,'<f4',1)
    if pos!=len(data):raise ValueError('Unparsed cell data')
    return batches,props
class Geometry:
    def __init__(self,path):
        self.path=Path(path);self.fd=self.path.open('rb')
        self.fd.seek(-8,2)
        size,magic=PAIR.unpack(self.fd.read(8))
        if magic!=0x59433031:raise ValueError(self.path.name)
        self.fd.seek(-size-8,2)
        self.keys=json.loads(self.fd.read(size))
    def __iter__(self):return iter(self.keys)
    def __contains__(self,k):return k in self.keys
    def raw(self,key):
        x,y,n=self.keys[key][:3]
        self.fd.seek(x)
        data=gzip.decompress(self.fd.read(y))
        if len(data)!=n:raise ValueError('Incorrect expansion size')
        return data
    def read(self,key):return decode(self.raw(key))
    def close(self):self.fd.close()
    def __del__(self):
        if hasattr(self,'fd'):self.close()
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()
def read_json(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write_json(path,value):
    path=Path(path);path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')
def merge(batches):
    # Join batches that share an index. Used for edit-ready street groups.
    by=defaultdict(list)
    for b in batches:by[b[0]].append(b)
    for key,group in by.items():
        if len(group)==1:
            yield group[0];continue
        out=[];n=0
        for b in group:
            out.append(b[-1]+n);n+=len(b[1])
        yield key,*(np.concatenate([b[i] for b in group],axis=0) for i in range(1,6)),np.concatenate(out,axis=0)
def select(b,mask):
    faces=b[-1][mask]
    used,remap=np.unique(faces.ravel(),return_inverse=True)
    return (b[0],*[a[used] for a in b[1:-1]],remap.reshape(-1,3).astype('i4'))
def prepare(batches,origin,reduce=False):
    """Convert axis, normals, UV origin and winding. Keep custom smooth
    normals and unmerged split edges. No geometry is changed in the game."""
    vertices=[];indices=[];uvs=[];normals=[];colours=[];controls=[];layers=[]
    n=0;removed=0;flipped=0
    for layer,v,nrm,uv,ctrl,col,idx in batches:
        if not len(v) or not len(idx):continue
        x=coords(v,origin)
        tri=idx[:,[0,2,1]].copy()
        normals0=coords(nrm)
        y=x[tri[:,0]]
        fn=np.cross(x[tri[:,1]]-y,x[tri[:,2]]-y)
        invalid=(fn**2).sum(axis=1)<1.e-18
        invalid|=~np.isfinite(fn).all(axis=1)
        if np.any(invalid):
            removed+=int(invalid.sum());tri=tri[~invalid];fn=fn[~invalid]
        if not len(tri):continue
        dot=(fn*normals0[tri].sum(axis=1)).sum(axis=1)
        wrong=dot<-1.e-9
        if np.any(wrong):
            flipped+=int(wrong.sum());tri[wrong]=tri[wrong,::-1]
        if reduce:
            # Overview keeps wall / roof colours and the real volumes only.
            if layer not in (0,1,2,3,4):continue
        vertices.append(x)
        normals.append(normals0)
        indices.append(tri+n)
        c=col.copy();c[:,:3]=linearize(np.clip(c[:,:3],0.,1.))
        colours.append(c)
        u=uv.copy();u[:,1]=1.-u[:,1]
        uvs.append(u)
        controls.append(ctrl)
        layers.append(np.full(len(tri),layer,dtype='i4'))
        n+=len(v)
    if not n:return None
    return {**{name:np.ascontiguousarray(np.concatenate(data)) for name,data in [('vertices',vertices),('normals',normals),('triangles',indices),('uv',uvs),('colour',colours),('control',controls),('layer',layers)]},'degenerate':removed,'flipped':flipped}
def check():
    for k in [*KINDS,'props']:
        path=DATA/(k+'.yc')
        if not path.exists():continue
        with Geometry(path) as a:
            v=faces=inst=removed=flipped=0;tags=defaultdict(set)
            for key in a:
                batches,params=a.read(key)
                inst+=sum(len(x) for x in params.values())
                b=prepare(batches,[0,0,0])
                if b:
                    v+=len(b['vertices']);faces+=len(b['triangles'])
                    removed+=b['degenerate'];flipped+=b['flipped']
                    for j,p,ni,uv,t,c,f in batches:
                        tags[j].update(np.unique(t[:,0].astype(int)).tolist())
            print(k,'verts',v,'tris',faces,'instances',inst,'skipped',removed,'normal correction',flipped,'tags',dict(tags))
if __name__=='__main__':check()
