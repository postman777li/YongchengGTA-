"""Original city mesh toolkit. +Y up, +Z south. Godot front faces are clockwise.
This module has no Godot runtime dependency. Gzip streams carry untrusted-object-free PackedArray variants.
"""
from pathlib import Path
from array import array
from math import pi,cos,sin,sqrt,hypot,atan2,floor,ceil
import gzip,struct,json,functools,random,zlib,hashlib,time
import numpy as np
import shapely as sh
import mapbox_earcut as earcut
from collections import defaultdict,Counter
from geo import ROOT,GAME
WORK=ROOT/'work'
BAKE=WORK/'bake'
BAKE.mkdir(exist_ok=True,parents=True)
VERT=struct.Struct('<II')
TAU=pi*2
UP=(0.,1.,0.)
DOWN=(0.,-1.,0.)
RED=(1,0,0)
WHITE=(1.,1.,1.,1.)
# Materials:
# 0 details (UV2.x 0 paint,1 metal,2 glass,3 nightlight,4 steady,5 bark,6 grille,7 timber,8 fabric,9/10 traffic lights,11 beacon)
# 1 ground world UV (0 asphalt,1 fine stone,2 footbrick,3 grass,4 plaster,5 roof tile,6 masonry,7 sand,8 panel,9 paint,10 roadwear)
# 2 buildings UV in bays and storeys (UV2.x style 0 old,1 flat,2 tower,3 office,4 hall,5 public,6 shop; UV2.y seed)
# 3 printed graphics (atlas, UV2.x lighting mode)
# 4 river surface, 5 vegetation, 6 alpha decals
@functools.lru_cache(maxsize=35000)
def rgb(code):
    if isinstance(code,str):
        x=code.lstrip('#')
        if len(x)==3:x=''.join(k+k for k in x)
        return tuple(int(x[i:i+2],16)/255.0 for i in (0,2,4))+(int(x[6:8],16)/255. if len(x)>6 else 1.,)
    if isinstance(code,int):return ((code>>16&255)/255.,(code>>8&255)/255.,(code&255)/255.,1.)
    if len(code)==3:return (*code,1.)
    return code
def tint(c,k=1.,a=None):
    r,g,b,t=rgb(c)
    return (max(0.,min(1.,r*k)),max(0.,min(1.,g*k)),max(0.,min(1.,b*k)),t if a is None else a)
def vec(a,b):
    return (b[0]-a[0],b[1]-a[1],b[2]-a[2])
def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def scale(a,s):return (a[0]*s,a[1]*s,a[2]*s)
def unit(v):
    m=sqrt(v[0]**2+v[1]**2+v[2]**2)
    if m<1e-9:return UP
    return v[0]/m,v[1]/m,v[2]/m
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def xyz(p,y):return (p[0],y,p[1])
def xz(p):return (p[0],p[2])
def mix(a,b,t):return tuple(u+(v-u)*t for u,v in zip(a,b))
def shift(p,fwd,d):return (p[0]+d*fwd[0],p[1]+d*fwd[1])
def twod(a,b):
    dx=b[0]-a[0];dz=b[1]-a[1];length=hypot(dx,dz)
    return (dx/length,dz/length) if length>.00001 else (1.,0.)
def right(d):return (-d[1],d[0])
def left(d):return (d[1],-d[0])
def heading(d):return atan2(d[0],d[1])
def off(p,d,u,v=0):
    # d is local +Z, local +X = (dz,-dx)
    return (p[0]+u*d[1]+v*d[0],p[1]-u*d[0]+v*d[1])
def quad_uv(u=1.,v=1.,x=0.,y=0.):
    return ((x,y+v),(x+u,y+v),(x+u,y),(x,y))
UV=quad_uv()
def _append(data,values):
    data.extend(values)
def var(code,n,buf):
    return VERT.pack(code,n)+buf
def raw_str(s):
    b=s.encode('utf8')
    return struct.pack('<I',len(b))+b
def stable_seed(name):return zlib.crc32(str(name).encode('utf8'))
def tris2(poly):
    rings=[list(poly.exterior.coords)[:-1]]+[list(p.coords)[:-1] for p in poly.interiors]
    if len(rings[0])<3:return [],[]
    ps=rings[0] if len(rings)==1 else [p for r in rings for p in r]
    if len(ps)==3:return ps, [0,1,2] if sh.is_ccw(poly.exterior) else [2,1,0]
    if len(ps)==4 and len(rings)==1 and len(poly.convex_hull.exterior.coords)==5:
        return ps,[0,1,2,0,2,3] if sh.is_ccw(poly.exterior) else [2,1,0,3,2,0]
    ends=np.cumsum([len(r) for r in rings],dtype=np.uint32)
    idx=earcut.triangulate_float64(np.asarray(ps,dtype=np.float64),ends)
    return ps,idx.tolist()
class Batch:
    __slots__=('v','n','uv','ctrl','c','ix')
    def __init__(self):
        self.v=array('f');self.n=array('f');self.uv=array('f');self.ctrl=array('f');self.c=array('f');self.ix=array('i')
    def vert(self,p,n,uv,ctrl,c):
        self.v.extend(p);self.n.extend(n);self.uv.extend(uv);self.ctrl.extend(ctrl);self.c.extend(c)
    def quad(self,a,b,c,d,n,col,ctrl=(0.,0.),uv=UV,colors=None):
        v1=vec(a,b);v2=vec(a,d)
        cross1=cross(v1,v2)
        if n is None:n=unit(cross1)
        rev=dot(n,cross1)>0
        i=len(self.v)//3
        self.v.extend((*a,*b,*c,*d))
        self.n.extend(n*4)
        self.ctrl.extend(ctrl*4)
        self.uv.extend((*uv[0],*uv[1],*uv[2],*uv[3]))
        if colors:self.c.extend((*rgb(colors[0]),*rgb(colors[1]),*rgb(colors[2]),*rgb(colors[3])))
        else:self.c.extend(rgb(col)*4)
        if rev:self.ix.extend((i,i+2,i+1,i,i+3,i+2))
        else:self.ix.extend((i,i+1,i+2,i,i+2,i+3))
    def tri(self,a,b,c,n,col,ctrl=(0.,0.),uv=UV):
        cp=cross(vec(a,b),vec(a,c))
        if n is None:n=unit(cp)
        i=len(self.v)//3
        self.v.extend((*a,*b,*c));self.n.extend(n*3)
        self.uv.extend((*uv[0],*uv[1],*uv[2]));self.ctrl.extend(ctrl*3)
        self.c.extend(rgb(col)*3)
        self.ix.extend((i,i+2,i+1) if dot(cp,n)>0 else (i,i+1,i+2))
    def poly(self,g,y,col,ctrl=(0.,0.),uvscale=1.,flip=False,warp=None):
        if g.is_empty or g.area<.00008:return
        if g.geom_type!='Polygon':
            for p in getattr(g,'geoms',[]):self.poly(p,y,col,ctrl,uvscale,flip,warp)
            return
        ps,idx=tris2(g)
        if not idx:return
        i=len(self.v)//3
        clr=rgb(col)
        n=DOWN if flip else UP
        for x,z in ps:self.vert((x,y+(warp(x,z) if warp else 0.),z),n,(x/uvscale,z/uvscale),ctrl,clr)
        if flip:idx.reverse()
        self.ix.extend(v+i for v in idx)
    def face(self,p,d,w,y,h,col,ctrl=(0.,0.),uv=UV,incline=0.):
        a=off(p,d,-w/2);b=off(p,d,w/2)
        c=shift(b,d,incline);e=shift(a,d,incline)
        self.quad(xyz(a,y),xyz(b,y),xyz(c,y+h),xyz(e,y+h),unit((d[0],-incline/max(h,.001),d[1])),col,ctrl,uv)
    def rect(self,p,d,w,l,y,col,ctrl=(0.,0.),uv=UV,warp=None):
        a,b,c,e=[off(p,d,u,v) for u,v in ((-w/2,l/2),(w/2,l/2),(w/2,-l/2),(-w/2,-l/2))]
        self.quad(*[xyz(q,y+(warp(*q) if warp else 0.)) for q in (a,b,c,e)],UP,col,ctrl,uv)
    def box(self,p,w,h,l,col,ctrl=(0.,0.),d=(0.,1.),bottom=True,uv=UV,shade=False):
        x,y,z=p
        dx=d[1]*w*.5;dz=-d[0]*w*.5
        fx=d[0]*l*.5;fz=d[1]*l*.5
        v=y-h*.5;u=y+h*.5
        a=(x-dx+fx,v,z-dz+fz);b=(x+dx+fx,v,z+dz+fz)
        c=(x+dx-fx,v,z+dz-fz);e=(x-dx-fx,v,z-dz-fz)
        A=(a[0],u,a[2]);B=(b[0],u,b[2]);C=(c[0],u,c[2]);E=(e[0],u,e[2])
        n,m=d
        ca=tint(col,.91) if shade else col
        self.quad(a,b,B,A,(n,0.,m),col,ctrl,uv)
        self.quad(b,c,C,B,(m,0.,-n),ca,ctrl,uv)
        self.quad(c,e,E,C,(-n,0.,-m),col,ctrl,uv)
        self.quad(e,a,A,E,(-m,0.,n),ca,ctrl,uv)
        self.quad(A,B,C,E,UP,col,ctrl,uv)
        if bottom:self.quad(e,c,b,a,DOWN,ca,ctrl,uv)
    def beam(self,a,b,r,col,ctrl=(0.,0.),sides=6,r2=None,cap=True,soft=False):
        h=vec(a,b)
        if dot(h,h)<1e-9:return
        d=unit(h)
        x=unit(cross(d,UP if abs(d[1])<.89 else RED))
        z=cross(d,x)
        self._tube(a,b,x,z,d,r,r if r2 is None else r2,col,ctrl,sides,cap,soft)
    def pole(self,x,z,y,h,r,col,ctrl=(0.,0.),sides=8,r2=None,cap=True,soft=True):
        self._tube((x,y,z),(x,y+h,z),(1.,0.,0.),(0.,0.,1.),UP,r,r if r2 is None else r2,col,ctrl,sides,cap,soft)
    def _tube(self,a,b,x,z,d,r,r2,c,ctrl,sides,cap,soft):
        dirs=[add(scale(x,cos(t)),scale(z,sin(t))) for t in angles(sides)]
        p=[add(a,scale(u,r)) for u in dirs]
        q=[add(b,scale(u,r2)) for u in dirs]
        for k in range(sides):
            j=(k+1)%sides
            n=unit(add(dirs[k],dirs[j]))
            self.quad(p[k],p[j],q[j],q[k],n,c,ctrl)
            if soft:self.n[-12:]=array('f',(*dirs[k],*dirs[j],*dirs[j],*dirs[k]))
            if cap:
                self.tri(b,q[k],q[j],d,c,ctrl)
                self.tri(a,p[k],p[j],scale(d,-1),c,ctrl)
    def sphere(self,p,rx,ry,rz,col,ctrl=(0.,0.),sides=10,rings=6,d=(0.,1.),smooth=True):
        index=len(self.v)//3
        for i in range(rings+1):
            elev=pi*(i/rings-.5)
            for j in range(sides+1):
                angle=TAU*j/sides
                x=cos(elev)*cos(angle);z=cos(elev)*sin(angle);y=sin(elev)
                q=(p[0]+x*rx*d[1]+z*rz*d[0],p[1]+y*ry,p[2]-x*rx*d[0]+z*rz*d[1])
                n=unit((x*d[1]/rx+z*d[0]/rz,y/ry,-x*d[0]/rx+z*d[1]/rz))
                self.vert(q,n,(j/sides,1.-i/rings),ctrl,rgb(col))
                if i and j:
                    a=index+(i-1)*(sides+1)+j-1;b=a+1;c=a+sides+2;e=c-1
                    if i>1:self.ix.extend((a,b,c))
                    if i<rings:self.ix.extend((a,c,e))
    def serialize(self):
        n=len(self.v)//3
        if not len(self.ix):return b''
        assert len(self.n)==n*3 and len(self.uv)==len(self.ctrl)==n*2 and len(self.c)==n*4
        return b''.join([var(36,n,self.v.tobytes()),var(36,n,self.n.tobytes()),var(35,n,self.uv.tobytes()),var(35,n,self.ctrl.tobytes()),var(37,n,self.c.tobytes()),var(30,len(self.ix),self.ix.tobytes())])
@functools.lru_cache(100)
def angles(sides):
    return [i*TAU/sides for i in range(sides)]
class Cell:
    def __init__(self):
        self.ms=defaultdict(Batch)
        self.prefabs=defaultdict(lambda:array('f'))
    def __getitem__(self,k):return self.ms[k]
    def prop(self,name,p,d=(0.,1.),size=(1.,1.,1.),tint=WHITE):
        # column basis as rows, rotation around Y. 12 floats transform + 4 custom data.
        if isinstance(d,(float,int)):d=(sin(d),cos(d))
        if isinstance(size,(float,int)):size=(size,)*3
        u,v,w=size
        dx,dz=d
        self.prefabs[name].extend((u*dz,0.,w*dx,p[0],0.,v,0.,p[1],-u*dx,0.,w*dz,p[2],*rgb(tint)))
    def matrix(self,name,transform,tint=WHITE):
        self.prefabs[name].extend((*transform,*rgb(tint)))
    def serialize(self):
        blobs=[]
        for k,m in self.ms.items():
            blob=m.serialize()
            if blob:blobs.append(struct.pack('<I',k)+blob)
        data=[struct.pack('<I',len(blobs)),*blobs,struct.pack('<I',len(self.prefabs))]
        for key,x in self.prefabs.items():
            data.extend([raw_str(key),var(32,len(x),x.tobytes())])
        return b''.join(data)
class Archive:
    def __init__(self,path):
        self.path=path
        self.file=path.open('wb')
        self.index={}
    def store(self,k,blob,extra=None):
        if not blob or len(blob)<=8:return
        if str(k) in self.index:raise ValueError(f'Overlapping cell {k} in {self.path.name}: finish the cell before flush')
        offset=self.file.tell()
        compressed=gzip.compress(blob,compresslevel=2,mtime=0)
        self.file.write(compressed)
        self.index[str(k)]=[offset,len(compressed),len(blob)]+(extra or [])
    def finish(self):
        data=json.dumps(self.index,ensure_ascii=False,separators=(',',':')).encode('utf-8')
        self.file.write(data)
        self.file.write(VERT.pack(len(data),0x59433031));self.file.close()
def keypos(p):
    return floor(p[0]/256),floor(p[1]/256)
def read_archive(path):
    with path.open('rb') as f:
        f.seek(-8,2)
        n,m=VERT.unpack(f.read(8));assert m==0x59433031
        f.seek(-n-8,2)
        return json.loads(f.read(n))
class Bake:
    def __init__(self,name):
        self.name=name
        self.cells=defaultdict(Cell)
        self.archive=Archive(BAKE/(name+'.yc'))
        self.counters=Counter()
        self.placed=Counter()
        self.meta=defaultdict(list)
        self.start=time.time()
        self.mark=0
    def cell(self,p,layer):
        x,z=keypos(p)
        return self.cells[f'{x},{z},{layer}']
    def key(self,key):return self.cells[key]
    def parked(self,p,d,l,w,high,model):
        # Quantize the same single-precision origin as the MultiMesh buffer.
        # One capsule is removed together with its body when the player takes it.
        x,z=struct.unpack('<ff',struct.pack('<ff',*p))
        if model not in ('commuter','estate','wagon','mini','moped','cycle','runabout','shuttle'):
            raise ValueError('unknown vehicle '+model)
        radius=min(l*.47,w*.495)
        self.meta['fleet'].append([round(x*100),round(z*100),*d,max(.08,l*.5-radius),radius,high,model])
    def coll(self,p,r,h=2,category='solid'):
        self.meta['posts'].append([round(p[0],3),round(p[1],3),round(r,2),h,category])
    def wall(self,a,b,h,category='solid'):
        self.meta['walls'].append([round(a[0],3),round(a[1],3),round(b[0],3),round(b[1],3),h,category])
    def flush(self):
        for k,c in self.cells.items():
            inp=sum(len(x.ix)//3 for x in c.ms.values())
            obj=sum(len(x)//16 for x in c.prefabs.values())
            self.archive.store(k,c.serialize(),[inp,obj])
            self.counters[k.split(',')[-1]]+=inp
            for t,x in c.prefabs.items():self.placed[t]+=len(x)//16
        self.cells.clear()
    def finish(self):
        self.flush();self.archive.finish()
        from geo import dump
        dump(BAKE/(self.name+'.json'),dict(self.meta))
        print(self.name,round(time.time()-self.start,2),'s',round(self.archive.path.stat().st_size/1e6,2),'MB','tri',sum(self.counters.values()),'props',sum(self.placed.values()),'items',len(self.archive.index),self.counters.most_common(6),self.placed.most_common(8),flush=True)
        dump(BAKE/(self.name+'.stats.json'),{'triangles':self.counters,'instances':self.placed},True)
