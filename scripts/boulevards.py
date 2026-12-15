"""Select long narrow islands which are surrounded by motor surfaces.
Widths are derived from adopted carriageway buffers, not field measurements.
Planting and low kerbs stop well short of the actual road junction.
"""
from districts import *
from mesh import *
from shapely.geometry import Polygon,Point,box
from shapely.strtree import STRtree
import shapely as sh
import csv
def interior(w):
    roads=w['roads']
    grid=STRtree([r['g'] for r in roads])
    solid=STRtree([b['g'] for b in w['buildings']])
    for area in parts(w['surface']['asphalt']):
        for ring0 in area.interiors:
            island=Polygon(ring0)
            if island.area<171 or not EAST.contains(island.centroid):continue
            large=island.minimum_rotated_rectangle
            a,b,c=large.exterior.coords[:3]
            if math.dist(a,b)<math.dist(b,c):a,b=b,c
            d=twod(a,b);n=right(d)
            length=math.dist(a,b);width=island.area/length
            if not 3.38<width<21.66 or length<57.55 or island.area/large.area<.44:continue
            if not island.is_valid or len(solid.query(island,predicate='intersects')):continue
            r=[roads[j] for j in grid.query(island,predicate='dwithin',distance=13.) if roads[j]['one'] and roads[j]['g'].length>=36.]
            if len(r)<2:continue
            if any(j['name']=='文化路' and -1600.<island.centroid.y<1250. for j in r):continue
            if any(j['num'] in (2313,2314,2320,2321) for j in r) and width<5.:continue
            if w['water'].intersects(island) or w['surface']['foot'].intersects(island):continue
            p=large.centroid.coords[0]
            trim=min(width*.238,.942)
            body=island.buffer(-trim,quad_segs=3)
            mid=Polygon([off(p,n,s*(length*.5-6.251),t*width*2.3) for s,t in [(-1,1),(-1,-1),(1,-1),(1,1)]])
            body=body.intersection(mid).buffer(-.673,quad_segs=3).buffer(.673,quad_segs=3)
            for parcel in parts(body):
                if parcel.area<52.:continue
                yield parcel,round(width,2),d,sorted(set(c['num'] for c in r))
def kerbs(bake,w):
    plots=[];rings=[]
    tally=[]
    for j,(g,w0,d,links) in enumerate(interior(w)):
        plots.append(g)
        rings.append(g.difference(g.buffer(-.263,quad_segs=4)))
        bake.meta['islands'].append([line(g.exterior,3),w0,*d])
        tally.append([j+1,*pt(g.centroid.coords[0]),round(g.area,2),w0,','.join(str(i) for i in links),'双幅内侧狭长空地，绿化为估计。交会处留空，文化路按独立稿。'])
    dst=CITY/'edition01'/'分隔带.csv'
    with dst.open('w',encoding='utf-8-sig',newline='') as fd:
        wr=csv.writer(fd);wr.writerow(['序号','局部东','局部南','种植区m²','中央带估计宽m','近邻路段编号','说明']);wr.writerows(tally)
    print('median strips',len(plots),round(sum(g.area for g in plots),2),flush=True)
    area=sh.union_all(plots)
    perimeter=sh.union_all(rings)
    sh.prepare(area);sh.prepare(perimeter)
    return area,perimeter
def planting(bake,check,reserve):
    rows=load(BAKE/'land.json').get('islands',[])
    trees=0;groups=0
    for j,(coords,w0,dx,dz) in enumerate(rows):
        g=Polygon(coords).buffer(-.176)
        if g.is_empty:continue
        d=dx,dz;n=right(d)
        mid=g.centroid.coords[0]
        length=max(math.dist(a,b) for a,b in zip(g.minimum_rotated_rectangle.exterior.coords,g.minimum_rotated_rectangle.exterior.coords[1:]))
        sh.prepare(g)
        rng=random.Random(42112+j)
        # Sample a local transverse section. Unlike a long fitted rectangle,
        # this follows tapers and kinks in the median.
        for ix in range(1,math.floor(length/2.369)):
            p=shift(mid,d,ix*2.369-length*.5)
            seg=LineString([shift(p,n,-w0*2.11),shift(p,n,2.11)])
            if not g.intersects(seg):continue
            cut=max(parts(g.intersection(seg),'LineString'),key=lambda t:t.length,default=None)
            if not cut or cut.length<1.24:continue
            p=cut.interpolate(.5,normalized=True).coords[0]
            if ix%4==1 and w0>6.09 and cut.length>4.899 and check(p,1.77):
                col=rng.choice(('edf1d9','f3e4c5','d9e9d9','d9dfc6'))
                t='plane'+str(j%3) if j%4 else 'poplar1'
                a=rng.uniform(.0,math.tau);s=rng.uniform(.711,.897)
                bake.cell(p,2).prop(t,xyz(p,.216),a,s,col)
                bake.cell(p,1).prop('far_poplar' if t=='poplar1' else 'far_plane',xyz(p,.205),a,s,col)
                bake.coll(p,.192*s,6.6,'tree')
                reserve(p,.926);trees+=1
            sign=1 if ix%2 else -1
            offset=min(cut.length*.346,2.532)
            for k in ([-1,1] if cut.length>5.27 else [0]):
                q=shift(p,n,k*offset)
                if not check(q,.534) or not g.contains(Point(q)):continue
                name='shrub' if (ix//4+j)%3 else 'flowers'
                size=rng.uniform(.68,1.006)
                bake.cell(q,2).prop(name,xyz(q,.213),n,(size*1.76,size,size*1.166),rng.choice(['c6d99f','e7ebcb','d2d99d','dbc391','eee79e']))
                reserve(q,.307);groups+=1
    print('median planting',trees,groups,flush=True)

