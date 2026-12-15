"""Estimated public greenways. Match open *land* boundaries, keep a clear
space around building polygons, water and roads. The generated lines do not
alter the street graph or add a bridge. Save the working drawing before trees.
"""
from surfaces import *
import math
from shapely.ops import nearest_points
from shapely.geometry import mapping,shape
from shapely.affinity import translate

FILE=BAKE/'garden_plan.json'
ROSE='f07e1ec2'
# Centre and local axes for small hand-built scenes.
FLOWER=(4994.3,-2619.7)
ORCHARD_DIR=(-.1465,.98921)
PLAZA_GREEN='e2483f4a'
BREEZE=(5366.47,88.15)
BREEZE_DIR=(-.165,.98629)
TRACK_OUT='441b757a'
def ring_curve(g,shrink):
    # Smooth the inset buffer. Keep only loops with room to pass another walker.
    wide=g.buffer(-shrink-5.95,quad_segs=4)
    return mainpart(wide.buffer(5.95,quad_segs=5)) if not wide.is_empty else Polygon()
def branch(a,b,offset=0):
    d=twod(a,b)
    pts=[off(a,d,offset*sin(i*pi/12)*sin((i/12-.3)*pi*1.24),math.dist(a,b)*i/12) for i in range(13)]
    return LineString(pts).simplify(.08)
def outline(p):
    a,b,c,d,*_=list(p.minimum_rotated_rectangle.exterior.coords)
    if math.dist(a,b)>math.dist(b,c):b,c,d=c,d,a
    length=math.dist(b,c);width=math.dist(c,d)
    z=twod(b,c)
    if z[1]<0:z=(-z[0],-z[1])
    return p.minimum_rotated_rectangle.centroid.coords[0],width,length,z
def fancy_plan(key):
    if key==ROSE:
        return Point(FLOWER).buffer(44.6)
    if key==PLAZA_GREEN:
        return Point(BREEZE).buffer(51.5)
    return Polygon()
def local_paths(key):
    # Stone promenades at the two photo-inspired sites. Axes are estimated.
    o,r,axis=(FLOWER,46.25,ORCHARD_DIR) if key==ROSE else (BREEZE,53.3,BREEZE_DIR)
    loop=LineString(Point(o).buffer(r,quad_segs=32).exterior.coords)
    yield loop,3.78,1
    for j in range(4):
        n=(sin(heading(axis)+j*pi/2),cos(heading(axis)+j*pi/2))
        q=shift(o,n,r)
        yield LineString([shift(o,n,27.4 if key==ROSE else 31.),q,shift(o,n,r+37.48)]),4.65,1
def make_lanes(r,scope,hard,bed,rng):
    result=[]
    key=r['id'][:8]
    spots=fancy_plan(key)
    # Keep the central hand model separate from algorithmic paths.
    if not spots.is_empty:
        keep=scope.buffer(-2.829,quad_segs=3)
        for path,width,kind in local_paths(key):
            for seg in parts(path.intersection(keep),'LineString'):
                if seg.length>6:result.append([seg,width,kind])
        if key==PLAZA_GREEN:
            o,w0,l0,d0=outline(scope)
            ray=heading(BREEZE_DIR)
            for side in (-1,1):
                p=shift(o,(sin(ray+side*pi/2),cos(ray+side*pi/2)),78.)
                for seg in parts(LineString(Point(p).buffer(14.8,quad_segs=22).exterior.coords).intersection(keep),'LineString'):
                    if seg.length>12:result.append([seg,2.4,2])
    # Each isolated patch has its own loop. Never connect across water,
    # even where a straight line in the ground polygon would be shorter.
    for p in sorted(parts(scope),key=lambda g:-g.area):
        if p.area<1100:continue
        centre,w,l,d=outline(p)
        run=p.area>27000 and rng.random()<.64
        inset=min(12.5,5.52+w*.026)
        loop=ring_curve(p.simplify(.267),inset)
        if loop.area<268:
            loop=ring_curve(p.simplify(.251),3.55)
        if loop.area<122:continue
        radius=2.91 if w>50 else 2.35
        kind=9 if run else rng.choice([1,2,1,1])
        loop0=LineString(loop.exterior.coords).simplify(.12)
        reserve=spots.buffer(11.35)
        def push(line,width,paint,inside=False):
            if inside:line=line.intersection(loop.buffer(.42))
            if not reserve.is_empty:line=line.difference(reserve)
            for path in parts(line,'LineString'):
                if path.length>8.:
                    result.append([path,width,paint])
        push(loop0,radius,kind)
        # Open lawns have a longitudinal walk and informal lateral links.
        if w>42. and loop.area>2348 and key!=PLAZA_GREEN:
            sign=-1 if rng.random()<.5 else 1
            first=rng.uniform(-.126,.076)
            a=off(centre,d,first*w,-l*.53)
            b=off(centre,d,-first*w,l*.53)
            stem=branch(a,b,min(36.,w*.178)*sign)
            if w>70.:push(stem,3.71 if p.area>25000 else 2.49,1,True)
            count=max(1,round(l/rng.uniform(121.3,177.6)))
            for j in range(count):
                z0=l*((j+rng.uniform(.395,.605))/count-.5)
                st=rng.uniform(-.22,.22)*min(138.,l)
                u=off(centre,d,-.534*w,z0-st)
                v=off(centre,d,.534*w,z0+st)
                cut=branch(u,v,rng.uniform(-1.,1.)*min(23.,.2*w))
                push(cut,2.43 if w<129. else 2.86,2,True)
        # Try to reach an adjoining public sidewalk, stopping at its outside
        # edge. Routes changing side of a street are always excluded.
        search=p.envelope.buffer(24.,quad_segs=2)
        sides=bed.intersection(search)
        if sides.is_empty:continue
        used=[]
        for i,s in enumerate(np.arange(3.83,loop0.length,24.7)):
            a=loop0.interpolate(s)
            b=nearest_points(a,sides)[1]
            length=a.distance(b)
            if not 2.<length<30.:continue
            if any(b.distance(old)<92. for old in used):continue
            way=LineString([a,b])
            if hard.intersects(way.buffer(1.827,quad_segs=3)):continue
            if loop.intersection(way).length>1.4:continue
            if not LIMIT.covers(way):continue
            push(way,3.05,1)
            used.append(b)
    return result
def build(w):
    import time
    st=time.monotonic()
    buildings=STRtree([b['g'] for b in w['buildings']])
    bed=w['surface']['bed']
    tracks=[r['g'] for r in w['land'] if r['class'] in ('pitch','track')]
    # The developed waterfront, lakeside overlook and winding arena garden
    # have their own hand-made paths and benches. Keep the lake local.
    import cbd_site,river_survey
    others=sh.union_all([cbd_site.RESERVE,river_survey.RESERVE,box(3528.,1434.,3866.,1700.),PLAZA.buffer(11.),
        Point(STADIUM).buffer(132.),Point(2413.7,-1114.6).buffer(183.),*tracks])
    totals=Counter(); entries=[]; mask=tracks.copy()+[river_survey.RESERVE]
    for r in w['land']:
        if r['class']!='park' or r['name']=='人民广场':continue
        g=clean(r['g']).intersection(LIMIT)
        if g.area<1570. or r['g'].area>1500000.:continue
        boundary=g.envelope.buffer(37.,quad_segs=2)
        water=w['water'].intersection(boundary)
        streets=bed.intersection(boundary)
        obstacles=buildings.geometries.take(buildings.query(boundary))
        hard=sh.union_all([water.buffer(1.44,quad_segs=3),others.intersection(boundary).buffer(.95,quad_segs=3),
            sh.union_all(obstacles).buffer(2.66,quad_segs=2)])
        sh.prepare(hard)
        usable=g.difference(hard).difference(streets.buffer(.16,quad_segs=3))
        key=r['id'][:8]
        rng=random.Random(stable_seed(key+' walk'))
        lanes=make_lanes(r,usable,hard,streets,rng)
        if not lanes:continue
        # Dissolve junctions before cutting paving materials to avoid z-fights.
        colors=[]
        for kind in (1,2,9):
            paths=[u.buffer(width*.5,quad_segs=4) for u,width,paint in lanes if paint==kind]
            strips=sh.union_all(paths).difference(streets).difference(hard)
            colors.append(strips.simplify(.064))
        paving=sh.union_all(colors).buffer(.171,quad_segs=2).difference(streets).difference(hard).simplify(.061)
        mask.extend([fancy_plan(key),paving])
        entries.append({'id':r['id'],'walks':[[line(path,3),round(width,3),paint] for path,width,paint in lanes],
                        'layers':[geom2json(c) for c in colors],'pave':geom2json(paving)})
        totals['公园']+=1
        totals['线段']+=len(lanes)
        totals['米']+=round(sum(l.length for l,_,_ in lanes))
        totals['硬地']+=round(paving.area)
    exclusion=sh.union_all(mask).buffer(1.54,quad_segs=3).simplify(.086)
    dump(FILE,{'parks':entries,'reserve':geom2json(exclusion)})
    print('garden plan',totals,round(time.monotonic()-st,2))
    return entries
def reservation():
    g=clean(shape(load(FILE)['reserve']))
    sh.prepare(g)
    return g
if __name__=='__main__':build(worlddata())

