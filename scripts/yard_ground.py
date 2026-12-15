"""Overlay generated court paving only on otherwise bare sites.
Passable areas and the municipal pavement/road mask have priority. Read from
an immutable base on every rebuild to prevent ghost paths or parking.
"""
from geo import *
from mesh import Archive,BAKE,read_archive,off
from rasterio.features import rasterize
from affine import Affine
import gzip
def cook(m):
    shapes=[clean(Polygon(p[0],p[1:])) for p in m['court_pave']]
    for x,z,dx,dz,*_ in m['parking']:
        shapes.append(Polygon([off((x,z),(dx,dz),u,v) for u,v in ((-1.383,-3.551),(1.383,-3.551),(1.383,2.635),(-1.383,2.635))]))
    for pad in m['fitness_pave']:
        shapes.append(Polygon(pad))
    decks=[Polygon(g) for g in m['entrance_deck']]
    fore=[Polygon(g) for g in m['forecourt']]
    extra=sh.STRtree(decks+fore)
    tree=sh.STRtree(shapes)
    base=BAKE/'terrain.base'
    raw=read_archive(base)
    result=Archive(BAKE/'terrain.yc')
    keys=set(raw)
    for geom in shapes+decks+fore:
        x0,z0,x1,z1=geom.bounds
        for i in range(math.floor(x0/256),math.floor(x1/256)+1):
            for j in range(math.floor(z0/256),math.floor(z1/256)+1):
                keys.add(f'{i},{j}')
    cells=0;pages=0
    with base.open('rb') as f:
        for key in sorted(keys):
            x,z=[256*int(v) for v in key.split(',')]
            idx=tree.query(box(x,z,x+256,z+256),predicate='intersects')
            if key in raw:
                off0,n,*_=raw[key]
                f.seek(off0)
                data=gzip.decompress(f.read(n))
            else:data=bytes(512*512)
            if len(idx):
                a=np.frombuffer(data,dtype='u1').reshape((512,512)).copy()
                cover=rasterize(tree.geometries.take(idx),out_shape=(512,512),transform=Affine(.5,0,x,0,.5,z),default_value=1,dtype='uint8')
                selection=(a==0)&(cover==1)
                a[selection]=4
                data=a.tobytes()
                cells+=int(selection.sum())
                pages+=1
            matches=extra.query(box(x,z,x+256,z+256),predicate='intersects')
            if len(matches):
                a=np.frombuffer(data,dtype='u1').reshape((512,512)).copy()
                valid=sorted(matches,reverse=True)
                marks=[(extra.geometries[i],7 if i<len(decks) else 2) for i in valid]
                cover=rasterize(marks,out_shape=(512,512),transform=Affine(.5,0,x,0,.5,z),fill=0,dtype='uint8')
                a[((a==0)|(a==4)|(a==5))&(cover==2)]=2
                a[(a!=1)&(a!=6)&(cover==7)]=7
                data=a.tobytes()
            result.store(key,data)
    result.finish()
    print('court paving / parking hard surface',pages,'pages,',cells*.25,'sqm')

