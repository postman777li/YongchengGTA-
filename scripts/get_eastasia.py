"""Download ONLY the relevant city geometry of Qian Shi et al. (CC BY 4.0).
Keep the resulting assessment layer separate from Overture. We use the public
bounding rectangle of the project, not the private details of individual points.
"""
from range_archive import *
from fetch_city import BOX
from geo import *
from pyproj import Transformer,CRS
import struct,binascii,mmap,hashlib
NAME='China/Henan/Shangqiu'
OUT=CITY/'raw'/'EAB'
def read():
    meta={}
    with open_eab() as z:
        for suffix in ('.prj','.shp'):
            i=z.getinfo(NAME+suffix)
            f=DL/(Path(NAME).name+suffix)
            if not (f.exists() and f.stat().st_size==i.file_size and binascii.crc32(f.read_bytes())==i.CRC):
                print('Extract',i.filename,i.file_size,'CRC32',hex(i.CRC),flush=True)
                with z.open(i) as src,f.open('wb') as dst:
                    while data:=src.read(4<<20):dst.write(data)
            assert f.stat().st_size==i.file_size
            meta[i.filename]=dict(sourceCRC32=hex(i.CRC),size=i.file_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
    return meta
def scan():
    crs=CRS.from_wkt((DL/'Shangqiu.prj').read_text())
    print('source',crs.name)
    extent=Transformer.from_crs(4326,crs,always_xy=True).transform_bounds(*BOX)
    t=Transformer.from_crs(crs,4326,always_xy=True)
    out=[]
    with (DL/'Shangqiu.shp').open('rb') as fp,mmap.mmap(fp.fileno(),0,access=mmap.ACCESS_READ) as m:
        header=struct.unpack_from('<II4d',m,28)
        print('shape header',header,'subset extent',extent,flush=True)
        assert header[1]==5
        a=100
        while a<len(m):
            fid,n=struct.unpack_from('>II',m,a)
            a+=8
            if struct.unpack_from('<I',m,a)[0]==5:
                x,y,u,v=struct.unpack_from('<dddd',m,a+4)
                if x<extent[2] and u>extent[0] and v>extent[1] and y<extent[3]:
                    npart,npts=struct.unpack_from('<ii',m,a+36)
                    starts=list(struct.unpack_from('<'+'i'*npart,m,a+44))+[npts]
                    xy=np.frombuffer(m,'<d',npts*2,a+44+4*npart).copy().reshape(-1,2)
                    xy=np.column_stack(t.transform(xy[:,0],xy[:,1]))
                    polys=[]
                    for i,j in zip(starts,starts[1:]):
                        if j-i<4:continue
                        p=Polygon(xy[i:j])
                        if not p.exterior.is_ccw:polys.append(p)
                        elif polys:polys[-1]=polys[-1].difference(clean(p))
                        else:polys.append(p)
                    if polys:
                        g=clean(polys[0]) if len(polys)==1 else clean(sh.union_all([clean(p) for p in polys]))
                        if not g.is_empty:out.append((fid,g))
            a+=n*2
    print('feature count',len(out),flush=True)
    np.savez_compressed(OUT/'subset.npz',id=np.array([r[0] for r in out],dtype=np.uint32),
        wkb=np.array([g.wkb.hex() for _,g in out],dtype='S'))
    return len(out)
def subset():
    a=np.load(OUT/'subset.npz')
    return a['id'],project(sh.from_wkb(a['wkb']))
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    meta=read()
    n=scan()
    data=load(DL/'eabdata.json')
    dump(OUT/'source.json',dict(title=data['metadata']['title'],creators=data['metadata']['creators'],doi=data['doi'],
        license='https://creativecommons.org/licenses/by/4.0/',url=data['links']['self'],
        changes='Shangqiu.shp within selected bbox only. Transformed to longitude/latitude, repaired invalid rings, retained original shape record number. Attributes omitted.',files=meta,bbox=list(BOX),count=n),True)
