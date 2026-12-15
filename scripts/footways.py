"""Clip a half-metre walking field against the actual collision geometry.
This is separate from the vehicle network; footbridges and the market remain
walkable. The game can request local strips without loading a city-size grid.
"""
from runtime import *
from rasterio.features import rasterize
from scipy.ndimage import binary_dilation
from affine import Affine
from shapely import STRtree
import numpy as np
import shapely as sh
import struct,gzip,time
def obstacles(w,meta):
    pts=np.array([[x,z,r] for x,z,r,h,k in meta['posts'] if k not in ('car','camera') and h>.08])
    seg=np.array([[a,b,c,d] for a,b,c,d,h,k in meta['walls'] if k not in ('car','camera') and h>.08])
    buildings=np.array([b['g'] for b in w['buildings'] if b['kind'] not in ('arena','gov','gate_side') and (b['block']!='FAR' or LIMIT.intersects(b['g']))],dtype=object)
    geometry=[sh.buffer(sh.points(pts[:,:2]),pts[:,2]+.565,quad_segs=3),
              sh.buffer(sh.linestrings(seg.reshape((-1,2,2))),.636,quad_segs=3),
              sh.buffer(buildings,.585,quad_segs=3)]
    for g in parts(LIMIT):
        for ring0 in [g.exterior,*g.interiors]:
            for a,b in zip(ring0.coords,list(ring0.coords)[1:]):
                geometry.append(np.array([LineString([a,b]).buffer(.79,quad_segs=3)]))
    return STRtree(np.concatenate(geometry))

def pack(mask):
    """One 32-bit run per row interval. Coordinates and width are 9 bits each."""
    if not mask.any():return struct.pack('<3I',0,0,0)
    delta=np.diff(np.pad(mask.astype(np.int8),((0,0),(1,1))),axis=1)
    z,u=np.where(delta==1)
    _,v=np.where(delta==-1)
    code=(z.astype('<u4')<<18)|(u.astype('<u4')<<9)|((v-u-1).astype('<u4'))
    assert (v>u).all() and (v-u<=512).all()
    return struct.pack('<3I',len(z),int(mask.sum()),0)+code.tobytes()

def main():
    st=time.time()
    w=worlddata()
    idx=obstacles(w,metadata())
    print('obstacles',len(idx.geometries),round(time.time()-st,1))
    al=Archive(BAKE/'footways.yc')
    terrain=BAKE/'terrain.yc'
    view=read_archive(terrain)
    x0,z0,x1,z1=LIMIT.bounds
    count=0;open_area=0;merges=0
    sh.prepare(LIMIT)
    with terrain.open('rb') as f:
        for ix in range(floor(x0/256),ceil(x1/256)):
            for iz in range(floor(z0/256),ceil(z1/256)):
                key=f'{ix},{iz}'
                x=ix*256;z=iz*256
                rect=box(x,z,x+256,z+256)
                if not LIMIT.intersects(rect):continue
                shapes=idx.query(rect,predicate='intersects')
                data=list(idx.geometries.take(shapes))
                if not LIMIT.covers(rect):data.append(rect.difference(LIMIT))
                mask=np.zeros((512,512),dtype='uint8')
                if data:rasterize(data,out=mask,transform=Affine(.5,0,x,0,.5,z),default_value=1)
                if key in view:
                    start,size,*_=view[key]
                    f.seek(start)
                    ar=np.frombuffer(gzip.decompress(f.read(size)),dtype=np.uint8).reshape((512,512))
                    mask[binary_dilation((ar==3)|(ar==6))]=1
                if np.all(mask):continue
                count+=1
                open_area+=int(262144-mask.sum())
                blob=pack(mask)
                merges+=(len(blob)-12)//4
                al.store(key,blob)
                if count%200==0:print(count,'tiles',round(time.time()-st,2))
    al.finish()
    shutil.copy2(al.path,RUNTIME/al.path.name)
    print('footways',count,'available cells',open_area,'spans',merges,'MiB',round(al.path.stat().st_size/2**20,3),'s',round(time.time()-st,2))
if __name__=='__main__':main()

