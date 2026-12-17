"""Compact the CC0 leaf clusters as intact sprigs, preserving the original atlas."""
from pathlib import Path
import json,numpy as np,fast_simplification as simp
D=Path(__file__).resolve().parents[1]
t=D.parent/'work/v3/dl'
j=json.loads((t/'jacaranda_tree_1k.gltf').read_text())
out=D/'work'/'art'
def load(i):
    a=j['accessors'][i];b=j['bufferViews'][a['bufferView']]
    kind={5125:'I',5123:'H',5126:'f'}[a['componentType']]
    return np.memmap(t/'jacaranda_tree.bin',mode='r',offset=b['byteOffset'],dtype=kind,shape=(b['byteLength']//np.dtype(kind).itemsize,))
rng=np.random.default_rng(38)
verts=[];faces=[];uvs=[];mats=[];shades=[]
def add(v,f,uv,k,shade):
    faces.append(f+sum(map(len,verts)));verts.append(v);uvs.append(uv)
    mats.extend([k]*len(f));shades.append(shade)
for g in [2,1,0]:
    prim=j['meshes'][0]['primitives'][g]
    f=load(prim['indices']).reshape(-1,3)
    p=load(prim['attributes']['POSITION']).reshape(-1,3)
    uv=load(prim['attributes']['TEXCOORD_0']).reshape(-1,2)
    if g==2:
        a=f[:-1].max(1);b=f[1:].min(1)
        sp=np.r_[0,np.where(np.maximum.accumulate(a)<np.minimum.accumulate(b[::-1])[::-1])[0]+1,len(f)]
        boundary=np.r_[0,np.maximum.reduceat(f.max(1),sp[:-1])+1]
        selections=rng.uniform(size=len(sp)-1)<.063
        ids=np.repeat(selections,np.diff(boundary))
        fids=np.repeat(selections,np.diff(sp))
        fg=f[fids]
        remap=np.cumsum(ids,dtype=np.int32)-1
        fg=remap[fg]
        pg=p[ids].copy()
        lens=np.diff(boundary)[selections].astype(np.int64)
        ctr=np.add.reduceat(pg,np.cumsum(lens)-lens,axis=0)/lens[:,None]
        sc=rng.uniform(2.72,3.82,len(lens))
        ctr2=np.repeat(ctr,lens,axis=0)
        pg=ctr2+(pg-ctr2)*np.repeat(sc,lens)[:,None]
        shade=np.clip(.5+.018*pg[:,1]+.14*np.sin(ctr2[:,2])+.1*np.cos(ctr2[:,0])+.2*np.repeat(rng.random(len(lens)),lens),.286,1.)
        add(pg,fg,uv[ids],1,shade)
    else:
        # Simplify wood without the duplicated UV-seam vertices.
        from scipy.spatial import cKDTree
        unit=160 if g else 34
        key=np.rint(p*unit).astype(np.int32)
        h=(key[:,0].astype(np.int64)*8192+key[:,1])*8192+key[:,2]
        _,idx,rev=np.unique(h,return_index=True,return_inverse=True)
        pts=p[idx];fa=rev[f]
        fa=fa[(fa[:,0]!=fa[:,1])&(fa[:,0]!=fa[:,2])&(fa[:,1]!=fa[:,2])]
        if len(fa)>20000:
            pts,fa=simp.simplify(pts.astype(float),fa.astype('i'),target_count=15800 if g else 23500)
        if g:tx=uv[cKDTree(p).query(pts)[1]]
        else:tx=np.c_[pts[:,0]*.64+pts[:,2]*.34,pts[:,1]*.86]
        add(pts,fa,tx,0,np.full(len(pts),.86 if g else .59))
    print(g,len(faces[-1]),len(verts[-1]),flush=True)
np.savez(out/'tree.npz',v=np.vstack(verts)[:,[0,2,1]]*[1,-1,1],f=np.vstack(faces),uv=np.vstack(uvs)*[1,-1]+[0,1],slot=np.array(mats),shade=np.hstack(shades))

