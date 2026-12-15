"""Internal diagnostic maps and block samples from Sentinel time series.
Inputs are reflectance bands and computed spectral classes. No background
raster is included as game texture. Local coordinates in metres, +Z south.
"""
from geo import *
from sentinel import SITES,OUT
from pyproj import Transformer
from PIL import Image,ImageDraw,ImageFont
from rasterio import open as rio
from functools import lru_cache
import sys,csv
ED=CITY/'edition01'
TEMP=ROOT/'work/shots'
T=Transformer.from_crs('EPSG:4326','EPSG:32650',always_xy=True)
T2=Transformer.from_crs('EPSG:32650','EPSG:4326',always_xy=True)
REF='Contains modified Copernicus Sentinel data 2026'
@lru_cache(10)
def band(stamp,k):
    p=next(OUT.glob('S2*_50SMC_'+stamp+'_*_L2A/'+k+'.tif'))
    with rio(p) as src:
        a=src.read(1)
        assert src.offsets[0]==0.
        return a,src.transform
def sample(stamp,k,x,z):
    a,tf=band(stamp,k)
    ex,ny=T.transform(*ll(x,z))
    u,v=(~tf)*(ex,ny)
    assert np.min(u)>=0 and np.max(u)<a.shape[1] and np.min(v)>=0 and np.max(v)<a.shape[0]
    return a[np.int32(v),np.int32(u)]
def local_grid(a,tf):
    v,u=np.indices(a.shape,dtype='float64')
    east,north=tf*(u+.5,v+.5)
    return local(*T2.transform(east,north))
def slice_grid(bounds):
    x0,z0,x1,z1=bounds
    a,tf=band(SITES[0],'red')
    x,z=np.array([x0,x1,x1,x0]),np.array([z0,z0,z1,z1])
    u,v=(~tf)*T.transform(*ll(x,z))
    start=(int(u.min())-1,int(v.min())-1)
    q=np.mgrid[start[1]:int(v.max())+2,start[0]:int(u.max())+2]
    return local(*T2.transform(*(tf*(q[1]+.5,q[0]+.5))))
def rgb_layer(stamp,x,z):
    return np.uint8(np.clip((np.stack([sample(stamp,k,x,z) for k in ['red','green','blue']],axis=-1).astype('f')-118.)/2368.,0,1)**.81*255.)
def measures(stamp,x,z):
    red,green,nir,swir,scl=[sample(stamp,k,x,z).astype('f') for k in ['red','green','nir','swir16','scl']]
    valid=(red>0)&(nir>0)&np.isin(scl,[2,4,5,6,7])
    vegetation=(nir-red)/np.maximum(nir+red,1.)
    waterindex=(green-swir)/np.maximum(green+swir,1.)
    water=((scl==6)|((waterindex>.12)&(nir<1450.)))&valid
    plant=(vegetation>.46)&(~water)&valid
    bright=(red>=1480.)&(vegetation<.28)&(~water)&valid
    return dict(valid=valid,veg=plant,water=water,bright=bright,ndvi=vegetation,mndwi=waterindex)
def chart(name,bounds,stamp='20261129',scale=2,step=200,layers='r',labels=False):
    x0,z0,x1,z1=bounds
    nx=int(math.ceil((x1-x0)/10.));nz=int(math.ceil((z1-z0)/10.))
    v,u=np.indices((nz,nx))
    x=x0+u*10.+5.;z=z0+v*10.+5.
    if stamp=='stat':
        t=measures('20260831',x,z)
        code=np.zeros(x.shape+(3,),dtype='uint8')+140
        code[t['veg']]=(39,108,82);code[t['water']]=(24,60,99);code[t['bright']]=(204,180,153)
        code[~t['valid']]=(55,55,55)
    else:code=rgb_layer(stamp,x,z)
    W=scale*nx;H=scale*nz
    pic=Image.new('RGB',(W+52,H+68),'#12272c')
    pic.paste(Image.fromarray(np.repeat(np.repeat(code,scale,0),scale,1)),(52,30))
    font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",14)
    small=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",12)
    dr=ImageDraw.Draw(pic,'RGBA')
    def at(a,b):return (52+(a-x0)*scale/10,30+(b-z0)*scale/10)
    for a in range(math.ceil(x0/step)*step,x1,step):
        dr.text((at(a,0)[0]-13,5),str(a),font=font,fill='#ffdaaf')
        dr.line([at(a,z0),at(a,z1)],fill=(245,220,179,60),width=1)
    for b in range(math.ceil(z0/step)*step,z1,step):
        dr.text((3,at(0,b)[1]-8),str(b),font=font,fill='#ffdaaf')
        dr.line([at(x0,b),at(x1,b)],fill=(245,220,179,60),width=1)
    clip=box(x0+.2,z0+.2,x1-.2,z1-.2)
    for key,source,color in [('w','water',(62,217,255,203)),('b','buildings',(255,199,99,180)),('l','land',(141,240,129,190)),('r','roads',(255,78,65,178)),('a','blocks',(248,223,157,180))]:
        if key not in layers:continue
        for f in getgeo(ED/(source+'.geojson')):
            if not clip.intersects(f['g']):continue
            gg=clip.intersection(clean(f['g']))
            for m in parts(gg if key=='r' else gg.boundary,'LineString'):
                dr.line([at(*p) for p in m.coords],color,1)
            if labels and (key=='a' or key=='r' and gg.length>120 or key=='b' and gg.area>200):
                p=gg.centroid
                label=f['name'] if key=='r' else (f['id'][:5] if key=='b' else f['id'])
                if label:dr.text(at(*p.coords[0]),label,font=small,fill=color,stroke_width=2,stroke_fill='black',anchor='mm')
    dr.text((53,H+40),name+'  /  '+stamp+'  /  '+REF,font=small,fill='#ffffec')
    output=TEMP/('gis_'+name+'.png')
    pic.save(output)
    print(output.name,pic.size)
def summary():
    blocks={r['id']:r['g'] for r in getgeo(ED/'blocks.geojson')}
    needs=[r for r in csv.DictReader((REVIEW/'覆盖/优先补查.csv').open(encoding='utf-8-sig')) if r['分类']=='空地待核']
    for q in needs:
        k=q['街区号'];g=blocks[k];x,z=slice_grid(g.bounds);mask=sh.contains_xy(g,x,z)
        vals=[]
        for stamp in sorted(SITES):
            ms=measures(stamp,x[mask],z[mask]);n=np.sum(ms['valid'])
            vals.append([int(np.sum(ms[s])*100/max(1,n)) for s in ['veg','water','bright']]+[round(float(np.median(ms['ndvi'])),2)])
        print(k,[round(v) for v in g.bounds],int(mask.sum()),vals)
if __name__=='__main__':summary()

