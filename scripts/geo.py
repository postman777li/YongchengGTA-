"""One projection throughout. +X east, +Z south, Y up in the runtime. Units are metres."""
import math,functools,json,collections
from pathlib import Path
import numpy as np
import shapely as sh, pyarrow.parquet as pq
from shapely.geometry import Point,LineString,box,Polygon,MultiPolygon
from shapely.ops import substring
ROOT=Path(__file__).resolve().parents[1]
CITY=ROOT/'02_city'
GAME=ROOT/'04_game'
REVIEW=ROOT/'05_review'
BLEND=ROOT/'03_blender'
RAW=CITY/'raw'/'2026-11-18.0'
ORIGIN=(116.400000,33.930000)
e2=.00669437999014
f=1-e2*math.sin(math.radians(ORIGIN[1]))**2
SX=6378137*math.cos(math.radians(ORIGIN[1]))/math.sqrt(f)*math.pi/180
SZ=-6378137*(1-e2)/f**1.5*math.pi/180
FACTORS=np.array([SX,SZ])
def local(x,y):return (x-ORIGIN[0])*SX,(y-ORIGIN[1])*SZ
def ll(x,z):return ORIGIN[0]+x/SX,ORIGIN[1]+z/SZ
def project(geom):return sh.transform(geom,lambda a:(a-ORIGIN)*FACTORS)
def unproject(geom):return sh.transform(geom,lambda a:a/FACTORS+ORIGIN)
def clean(g):
    if g.is_empty:return g
    if not g.is_valid:g=sh.make_valid(g)
    return g
def parts(g,tag='Polygon'):
    if g.is_empty:return
    if g.geom_type==tag:
        yield g
    elif hasattr(g,'geoms'):
        for child in g.geoms:yield from parts(child,tag)
def mainpart(g):
    return max(parts(g),key=lambda e:e.area,default=Polygon())
@functools.lru_cache(16)
def records(typ):
    out=[]
    for p in sorted(RAW.glob(typ+'_[0-9]*.parquet')):
        t=pq.read_table(p)
        if not len(t):continue
        geoms=project(sh.from_wkb(t['geometry'].to_numpy()))
        if typ=='building':
            # compact source records for the entire extraction window
            names=t['names'].to_pylist()
            for i,(fid,c,g) in enumerate(zip(t['id'].to_pylist(),t['class'].to_pylist(),geoms)):
                out.append({'id':fid,'g':g,'name':names[i]['primary'] if names[i] else '','class':c})
        else:
            for row,g in zip(t.drop(['geometry','bbox']).to_pylist(),geoms):
                row['g']=g
                row['name']=(row.get('names') or {}).get('primary') or ''
                out.append(row)
    return out
def dump(path,data,pretty=False):
    path=Path(path)
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2 if pretty else None,separators=(',',':') if not pretty else None),encoding='utf-8')
def load(path):return json.loads(Path(path).read_bytes())
def quantize(g,digits):
    # A tiny ring or a pair of parallel edges can collapse after rounding.
    # Preserve the winding of ordinary features and repair only affected ones.
    a=sh.transform(g,lambda x:x.round(digits))
    if a.is_valid and not a.is_empty:return a
    # Projection can turn an exactly repeated vertex into a zero-area spur.
    # Keep area features polygonal for software that rejects mixed layers.
    if g.geom_type in ('Polygon','MultiPolygon'):
        fixed=a.buffer(0)
        if fixed.is_valid and not fixed.is_empty and abs(fixed.area-g.area)<.0025*max(1e-25,g.area):
            return fixed
    # Retain the original order of directed roads even when a very short
    # bend collapses to a point.
    if not g.is_empty and g.is_valid:
        b=sh.set_precision(g,10.**-digits,mode='valid_output')
        if b.is_valid and not b.is_empty and b.geom_type==g.geom_type:return b
    return clean(g)
def geom2json(g):return json.loads(sh.to_geojson(quantize(g,3)))
def savegeo(path,rows,geo=True):
    features=[]
    for r in rows:
        g=r['g']
        geojson=json.loads(sh.to_geojson(quantize(unproject(g),7))) if geo else geom2json(g)
        features.append(dict(type='Feature',geometry=geojson,properties={k:v for k,v in r.items() if k!='g'}))
    dump(path,dict(type='FeatureCollection',features=features))
def getgeo(path,geo=True):
    for f in load(path)['features']:
        g=sh.geometry.shape(f['geometry'])
        yield dict(g=project(g) if geo else g,**f['properties'])
def pt(v,dig=2):
    return [round(float(v[0]),dig),round(float(v[1]),dig)]
def line(g,dig=2):return [pt(v,dig) for v in g.coords]
def ring(g,dig=2):return line(g.exterior,dig)[:-1]
def qgrid(x,z):return math.floor(x/256),math.floor(z/256)
def printnodes():
    for typ in ['land_use','building','place','water']:
        print(typ)
        for r in records(typ):
            if r['name']:
                g=r['g']
                print(r['name'],r.get('class',''),pt(g.centroid.coords[0],0),[round(c,5) for c in ll(*g.centroid.coords[0])],round(g.area))
if __name__=='__main__':printnodes()
