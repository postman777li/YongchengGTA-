"""Residential garden and service courts. Derived *after* the street, house,
tree and landmark passes. Never create a through street, close an entry or
change a building polygon to fit the following hypothetical details.
"""
from alleys import *
from lots import CULTURE_RED,CULTURE_FIELD,CULTURE_WEST,CULTURE_SPINE,WALK_FRAME
from shapely.ops import nearest_points
from shapely.geometry import box,Point,LineString,Polygon
from shapely.strtree import STRtree
import shapely as sh
from collections import defaultdict,Counter
import csv,time

CURB=(18.,.0)
DECK=(7.,.0)
PAINT=(1.,.0)
CLRS=['827766','acafa6','939b94','777e7b','8d8a7a']
GREENS=['779341','718331','5a7933','6d8841','738848','70923c']
ASPHALT=('8b8883','8e8b84','8c877f','969189')
URBAN_BELTS=('欧亚路','雪枫路','东方大道','文化路','永兴街','芒砀路','沱滨路','建设路','中原路','中原北路')
def line0(p,n,l):
    return LineString([off(p,n,-.5*l),off(p,n,.5*l)])
def mark(bake,p,n,w,l,y,col,kind=4,rank=2):
    bake.cell(p,rank)[1].rect(p,n,w,l,y,col,(float(kind),.0),quad_uv(w*.338,l*.338))
def long_sides(g):
    vv=g.exterior.coords
    return sorted([(math.dist(a,b),mix(a,b,.5),left(twod(a,b))) for a,b in zip(vv,vv[1:]) if math.dist(a,b)>8.5],reverse=True)

def assets(bake):
    # Reusable flower border with a stone coping, steel fence on low
    # brickwork, bicycle shelter and courtyard fitness equipment.
    for i in range(2):
        c=bake.key('court_border'+str(i));m=c[0]
        m.box((0.,.091,.0),3.14,.181,.261,'a4947d' if i else '918c80',CURB,bottom=False)
        m.box((.0,.207,.0),3.146,.053,.297,'c1bcad',CURB,bottom=False)
        if i==0:continue
        for x in (-1.446,1.446):
            m.box((x,.641,.0),.093,.887,.093,'454e4e',PAINT,bottom=False)
            m.pole(x,0.,1.069,.128,.072,'bd9150',PAINT,6,.037)
        for y in (.441,.913):m.box((0.,y,.0),3.13,.046,.06,'5c6461',PAINT)
        for x in range(-6,7):m.box((x*.213,.701,.0),.042,.637,.042,'525957',PAINT,bottom=False)
    for i in range(2):
        c=bake.key('court_wall'+str(i));m=c[0]
        stone='b9b29d' if i==0 else 'a6adb0'
        brick='994b40' if i==0 else '7e8075'
        m.box((.0,.282,.0),3.608,.554,.291,brick,(17.,.0),bottom=False)
        m.box((.0,.562,.0),3.643,.092,.361,stone,CURB)
        m.box((-1.622,.846,.0),.369,1.759,.386,brick,(17.,.0),bottom=False)
        m.box((-1.622,1.734,.0),.487,.115,.502,stone,CURB)
        m.box((-1.622,1.827,.0),.374,.087,.393,'8f8477',CURB)
        for y in (.738,1.355,1.499):m.box((.18,y,.0),3.227,.066,.071,'425453',PAINT)
        for j in range(16):
            x=(j-7.5)*.192+.18
            m.box((x,1.098,.0),.041,.957,.048,'414b46',PAINT,bottom=False)
            m.pole(x,.0,1.568,.079,.037,'9e9774',PAINT,4,.005)
    for k in (0,1):
        c=bake.key('court_shelter'+str(k));m=c[0]
        rib='5d6a67' if k==0 else '6f7871'
        roof='6d989c' if k==0 else '7a919e'
        for x in (-2.868,.0,2.868):
            m.box((x,1.139,-.933),.134,2.273,.13,rib,PAINT)
            m.box((x,.097,-.933),.256,.202,.257,'8e8c7f',CURB)
            m.beam((x,1.736,-.938),(x,2.532,.665),.041,rib,PAINT,5)
            for j in range(4):
                u=-1.515+j*.786
                h=lambda v:2.56-.131*v*v
                m.beam((x,h(u)-.053,u),(x,h(u+.786)-.053,u+.786),.054,rib,PAINT,6)
        for j in range(4):
            a=-1.515+j*.786
            b=a+.786
            up=unit((0.,1.,.131*(a+b)))
            m.quad((-3.041,h(a),a),(3.041,h(a),a),(3.041,h(b),b),(-3.041,h(b),b),up,roof,PAINT)
            m.quad((-3.041,h(b)-.024,b),(3.041,h(b)-.024,b),(3.041,h(a)-.024,a),(-3.041,h(a)-.024,a),scale(up,-1),'4a6267',PAINT)
        for z in (-1.513,-.721,.0,.84,1.618):m.box((.0,h(z)-.052,z),6.117,.104,.074,'a2aead',PAINT)
        for j in (-1,1):
            m.box((j*1.43,2.355,.715),1.137,.073,.147,'ffefca',(3.,1.21))
        m.box((.0,.937,-1.021),5.721,.229,.252,'8b9383',CURB)
        for x in range(-2,3):
            m.box((x*1.146,.941,-.887),.127,.154,.033,'474e50',PAINT)
            m.box((x*1.146,.975,-.868),.032,.041,.013,'5fe18a',(3.,.733))
    for i in range(2):
        m=bake.key('court_fitness'+str(i))[0]
        blue='38788c' if i==0 else '347b97'
        amber='db982d' if i==0 else 'e4a348'
        if i==0:
            m.pole(0.,0.,.0,1.363,.079,blue,PAINT,10)
            for s in (-1.,1.):
                m.beam((.0,1.,.0),(.67*s,1.,.0),.052,amber,PAINT,8)
                m.pole(.71*s,.0,.0,.199,.275,blue,PAINT,12)
                m.pole(.71*s,.0,.192,.047,.295,amber,PAINT,12)
                m.beam((.67*s,1.,-.353),(.67*s,1.,.353),.029,blue,PAINT,7)
                for v in (-.11,.11):m.box((s*.71,.237,v),.286,.034,.095,'7b6734',PAINT)
        else:
            for s in (-1.,1.):
                m.pole(s*.701,.0,.0,1.342,.061,blue,PAINT,10)
                m.beam((s*.705,1.277,.0),(s*.715,1.389,-.436),.033,amber,PAINT,7)
                m.beam((s*.688,1.096,.0),(s*.464,.195,.0),.053,amber,PAINT,8)
                m.box((s*.289,.172,.0),.335,.074,.487,blue,PAINT)
            m.beam((-.71,1.389,-.436),(.71,1.389,-.436),.032,amber,PAINT,7)
    m=bake.key('court_sign')[0]
    for s in (-1.,1.):
        m.box((s*1.132,1.107,.0),.095,2.308,.09,'606d6d',PAINT)
        m.box((s*1.132,.121,.0),.193,.239,.194,'9c9e8f',CURB)
    m.box((.0,2.218,.0),2.738,.131,.778,'5d7977',PAINT)
    m.box((.0,1.418,.0),2.357,1.34,.102,'607875',PAINT)
    m.box((.0,1.424,.06),2.161,1.169,.043,'d3d2b8',CURB)
    for j in (-1,0,1):
        m.box((j*.693,1.45,.083),.603,.935,.022,'f1eddd')
        m.box((j*.693,1.818,.104),.481,.102,.026,'9e4741' if j==0 else '417876')
        for k in range(6):m.box((j*.693,1.689-.083*k,.104),.419 if k%3 else .474,.019,.026,'8a9389')
    m.box((.0,2.136,.287),1.817,.041,.083,'ffdfa9',(3.,.974))

class Gardens:
    def __init__(self,bake,w):
        self.bake,self.w=bake,w
        self.test=EmptyArea(w,('alleys',))
        for x,z,r,h,k in bake.meta['posts']:self.test.occupy((x,z),r+.071)
        self.guards=STRtree([LineString(((x,z),(u,v))) for x,z,u,v,h,k in bake.meta['walls']])
        from garden_layout import reservation
        self.forbid=sh.union_all([reservation()]+[sh.intersection(b['g'],LIMIT) for b in w['land'] if b['class'] in ('park','pitch','track','grass','construction','industrial','farmland','hospital','school','kindergarten')]+[
            PLAZA.buffer(4.),PARK.buffer(4.),Point(*DONG_GATE).buffer(76.),Point(STADIUM).buffer(281.),Point((2317.,-1167.)).buffer(193.),
            Point((4064.,-84.)).buffer(53.),survey.TRACK.buffer(16.),self.test.reserve,CULTURE_RED,CULTURE_WEST,CULTURE_FIELD,CULTURE_SPINE,WALK_FRAME,
            box(-3182.,-1321.,-2767.,-365.),box(3509.,1537.,3950.,1742.)])
        for g in (self.forbid,LIMIT):sh.prepare(g)
        self.roads={r['num']:r for r in w['roads']}
        self.centres=[]
        self.half=[]
        self.positions=[]
        self.sites=[]
        self.boards=[]
        self.fence=[]
        self.occ=defaultdict(list)
        self.hulls=self.test.index
        self.stats=defaultdict(Counter)
        self.edges=STRtree([b['g'] for b in w['blocks']])
        self.now=0
    def allowed(self,q,r=.0):
        p=Point(q)
        if not LIMIT.covers(p) or self.forbid.covers(p):return False
        if self.test.road.contains(p) or self.test.water.contains(p):return False
        if r>0.:
            if len(self.hulls.query(p,predicate='dwithin',distance=r)):return False
            if len(self.guards.query(p,predicate='dwithin',distance=r)):return False
        return True
    def owner(self,q):
        return self.w['blocks'][self.edges.nearest(Point(q))]['id']
    def conflicts(self,pad,paths=True):
        if self.test.water.intersects(pad) or self.test.road.intersects(pad) or self.forbid.intersects(pad) or not LIMIT.contains(pad):return True
        if len(self.hulls.query(pad,predicate='dwithin',distance=.462)):return True
        if len(self.guards.query(pad,predicate='dwithin',distance=.352)):return True
        if len(self.test.hard.query(pad,predicate='dwithin',distance=.373)):return True
        if paths and len(self.roadnet.query(pad,predicate='intersects')):return True
        return False
    def reserve(self,q,n,w,l):
        pad=rect(q,n,w,l)
        if self.conflicts(pad):return False
        cells=[(i,j) for i in range(math.floor((pad.bounds[0]-.2)/8),math.floor((pad.bounds[2]+.2)/8)+1)
               for j in range(math.floor((pad.bounds[1]-.2)/8),math.floor((pad.bounds[3]+.2)/8)+1)]
        for key in cells:
            if any(pad.intersects(z) for z in self.occ.get(key,())):return False
        count=math.ceil(w/1.66)
        cnt=math.ceil(l/1.66)
        if any(self.test.near(off(q,n,((i+.5)/count-.5)*w,((j+.5)/cnt-.5)*l),min(1.,w*.61,l*.61)) for i in range(count) for j in range(cnt)):return False
        for key in cells:self.occ[key].append(pad)
        return True
    def path(self,r,half,block,joins=False):
        if r.length<2.46:return False
        # Subtract against open data before drawing. A driveway can approach
        # the public footway, but never paints a new road over it.
        sample=r.interpolate(.5,normalized=True)
        if self.forbid.contains(sample):return False
        pieces=self.hulls.query(r,predicate='dwithin',distance=half+.161)
        if len(pieces):r=r.difference(sh.union_all(sh.buffer(self.hulls.geometries.take(pieces),half+.142,quad_segs=2)))
        if r.is_empty:return False
        # Avoid global GEOS differences on most sites. Only clip against
        # local portions of the as-built right of way, rivers and parks.
        x,z,u,v=r.bounds
        for mask in (self.test.road,self.test.water,self.forbid):
            if not mask.intersects(r):continue
            m=sh.clip_by_rect(mask,x-half-4,z-half-4,u+half+4,v+half+4)
            r=r.difference(m.buffer(half*.151,quad_segs=3))
            if r.is_empty:return False
        if not LIMIT.contains(r):r=r.intersection(LIMIT)
        valid=False
        for g in parts(r,'LineString'):
            if g.length<(2.33 if joins else 8.47):continue
            g=g.simplify(.085)
            if not joins and len(g.coords)>1:
                self.centres.append(g)
                self.half.append(half)
                self.positions.append(block)
                if g.length>29. and stable_seed((block,len(self.centres)))%3==1:
                    self.bake.meta['court_walk'].append(line(g))
            else:self.edges_extra.append((g,half))
            self.stats[block]['walk_m']+=g.length
            valid=True
        return valid

    def survey(self):
        self.edges_extra=[]
        for item in self.w['buildings']:
            block=item['block']
            if block=='FAR' or item['kind'] in ('arena','gov','gate_side','hall','public','business'):continue
            old=block.startswith('W')
            if not (item['floors']>=3 and item['g'].area>184. or item['g'].area>440.):continue
            if old and item['g'].area<461.:continue
            if block.startswith('L'):continue
            p=item['g'].centroid
            if self.forbid.contains(p):continue
            if '--short' in sys.argv and not (3750.<p.x<5945. and -2180.<p.y<720. or 3560<p.x<4130 and 1300<p.y<1548):continue
            road=self.roads.get(item['road'])
            if road is None:continue
            rng=random.Random(item['id']+'courtyard')
            sides=long_sides(item['g'])
            placed=0
            priority=[]
            for d,q,n in sides[:5]:
                if d<11.4:continue
                r=road['g'].interpolate(road['g'].project(Point(q))).coords[0]
                away=twod(q,r)
                gap=math.dist(q,r)-road['w']*.5-road['side']
                front=away[0]*n[0]+away[1]*n[1]
                value=d+min(14.,gap*.54)+max(front*.154*d,.0)+max(n[1],0.)*7.51
                priority.append((value,d,q,n,r,gap,front))
            for score,d,q,n,r,gap,front in sorted(priority,reverse=True):
                if front>.5 and gap<8.42:continue
                if placed>=2 or (placed and d<26.):continue
                if not self.allowed(shift(q,n,4.918),.723):continue
                dist=5.867 if d>26. or item['kind']=='tower' else 4.912
                centre=shift(q,n,dist)
                first=len(self.centres)
                half=2.031 if d>22 and not old else 1.331
                if not self.path(line0(centre,n,d+7.9),half,block):continue
                placed+=1
                # House entrances are left clear. Pattern the two ends of a
                # block differently to avoid two long parallel strips.
                for ix in range(first,len(self.centres)):
                    road0=self.centres[ix]
                    u=road0.length
                    loc=road0.interpolate(.5,normalized=True).coords[0]
                    self.sites.append((ix,loc,n,block,item['id'],item['kind'],u,half))
                    count=1 if u<31 else min(7,math.ceil(u/23.2))
                    for j in range(count):
                        t=(j+.5)/count-.5
                        a=off(loc,n,t*u,.0);b=shift(a,n,-dist-.7)
                        self.path(LineString((a,b)),1.17 if item['kind']=='tower' else .948,block,True)
                    if front>.712 and 10.<gap<49. and ix==first:
                        pick=rng.choice([-.378,.0,.378])
                        a=off(loc,n,pick*u,.0)
                        d0=road['g'].interpolate(road['g'].project(Point(a))).coords[0]
                        self.path(LineString((a,d0)),1.462 if old else 1.724,block,True)
        self.link_footways()
        print('courts',len(self.centres),len(self.sites),len(self.edges_extra),round(time.time()-self.bake.start,2),flush=True)
    def link_footways(self):
        # Visibility graph restricted to endpoints on neighbouring buildings.
        # Do not connect across large streets, buildings or waterways.
        idx=STRtree(self.centres)
        covered=set()
        for j,l in enumerate(self.centres):
            for i,q in enumerate((l.coords[0],l.coords[-1])):
                best=31.;url=None
                end=Point(q)
                for k in sorted(idx.query(end,predicate='dwithin',distance=27.65)):
                    if k==j or self.positions[k]!=self.positions[j] or (k,j) in covered:continue
                    b0=self.centres[k]
                    hit=nearest_points(end,b0)[1]
                    d=end.distance(hit)
                    if d<1.9:
                        url=None
                        break
                    if d>=best:continue
                    line1=LineString([q,hit.coords[0]])
                    if len(self.hulls.query(line1,predicate='dwithin',distance=1.17)):continue
                    if self.test.road.intersects(line1) or self.test.water.intersects(line1) or self.forbid.intersects(line1):continue
                    best=d;url=(line1,k)
                if url:
                    self.edges_extra.append((url[0],1.537 if best>7. else 1.852))
                    self.stats[self.positions[j]]['walk_m']+=best
                    covered.add((j,url[1]))
        # Main street setbacks and the wide grassed area behind the walk.
        # No gates across a crossing, and no vehicle over a service road.
        for road in self.w['roads']:
            if road['zone']!='E' or road['walk'] or road['kind'] in ('unclassified','residential','service','living_street'):continue
            route=road['g']
            if route.length<67.:continue
            if '--short' in sys.argv and not route.intersects(box(3690,-2270,6075,1715)):continue
            important=road['name'] in URBAN_BELTS
            stagger=road['w']*.5+road['side']+6.742
            for side in [-1,1]:
                nstep=max(1,math.floor((route.length-26.)/48.))
                step0=(route.length-26.)/nstep
                for k in range(nstep):
                    s=13.+(k+.5)*step0
                    p=route.interpolate(s).coords[0]
                    tangent=twod(route.interpolate(s-4.).coords[0],route.interpolate(s+4.).coords[0])
                    n=tuple(v*side for v in right(tangent))
                    loc=shift(p,n,stagger)
                    if not self.allowed(loc,.88):continue
                    block=self.owner(loc)
                    if not block.startswith('E'):continue
                    if not len(self.hulls.query(Point(loc),predicate='dwithin',distance=94. if important else 56.)):continue
                    q0=(road['num'],round(s,2),side)
                    f=stable_seed(q0)
                    if f%11<2 and not important:continue
                    if f%7<3 or important or f%2==0:
                        self.path(line0(loc,n,step0+.23),1.246 if important else 1.069,block,True)
                        if f%4<2:
                            a=off(loc,n,step0*.29,.0)
                            self.path(LineString([shift(a,n,-7.41),shift(a,n,14.5)]),1.071,block,True)
                    self.boards.append((loc,n,step0,block,q0,important,stagger,f%7<3 or important or f%2==0))
        allpaths=[*zip(self.centres,self.half),*self.edges_extra]
        self.roadnet=STRtree([r.buffer(half,quad_segs=3) for r,half in allpaths])
    def sidewalks(self):
        records=0;shown=0.
        by_tile=defaultdict(list)
        for path in self.roadnet.geometries:
            x,z,u,v=path.bounds
            for i in range(floor(x/256),floor(u/256)+1):
                for j in range(floor(z/256),floor(v/256)+1):
                    by_tile[(i,j)].append(path)
        for (tx,tz),arr in sorted(by_tile.items()):
            x,z=tx*256,tz*256
            b=box(x,z,x+256,z+256)
            pad=b.buffer(.47,join_style='mitre')
            yard=sh.union_all(arr,grid_size=.049).intersection(pad).simplify(.065)
            for m in [self.test.road,self.forbid,self.test.water]:
                if m.intersects(yard):
                    q=sh.clip_by_rect(m,x-1,z-1,x+257,z+257)
                    yard=yard.difference(q.buffer(.065,quad_segs=3))
            if not LIMIT.covers(b):yard=yard.intersection(LIMIT)
            for patch in parts(yard):
                if patch.area<.28:continue
                cell=self.bake.cell((x+128,z+128),1)
                pavement=patch.intersection(b)
                if pavement.area<.1:continue
                cell[1].poly(pavement,-.059,'96948a',(4.,.0),4.18)
                inner=patch.buffer(-.137,quad_segs=2).intersection(b)
                if inner.area>.124:cell[1].poly(inner,-.056,'a8a69a' if x>0 else 'a6a299',(1. if patch.area<231 else 4.,1.),3.652)
                shown+=pavement.area;records+=1
                for r in parts(pavement):
                    if r.area>3.9:
                        self.bake.meta['court_pave'].append([line(r.exterior),*[line(j) for j in r.interiors]])
        print('courtyard paving',records,round(shown),'sqm',round(time.time()-self.bake.start,2),flush=True)
    def tree(self,p,n,rng,block,well=True,large=False):
        key=rng.choice(['plane0','plane1','plane1','plane2','poplar1','poplar0'])
        factor=rng.uniform(.732,.985) if not large else rng.uniform(.969,1.196)
        tint0=rng.choice(['e6e5c8','e8edde','d4dfc8','f4dfb4','ebe5bb','ebe9d9','d7dfcb'])
        a=rng.uniform(.0,math.tau)
        self.bake.cell(p,2).prop(key,xyz(p,-.061),a,factor,tint0)
        self.bake.cell(p,1).prop('far_plane' if key.startswith('plane') else 'far_poplar',xyz(p,-.087),a,factor,tint0)
        self.bake.coll(p,.187*factor,5.6,'tree')
        self.stats[block]['tree']+=1
        if well:self.bake.cell(p,2).prop('treewell',xyz(p,-.066),n)
    def plant(self,p,n,rng,block,width=2.39,privet=False):
        # Low clipped planting (no generic billboard). Geometric pots, hedge,
        # flower heads and soil are independent instances.
        c=self.bake.cell(p,2)
        count=max(1,round(width/.934))
        for j in range(count):
            q=off(p,n,(j+.5-count*.5)*width/count,rng.uniform(-.183,.163))
            key='shrub' if privet or rng.random()<.51 else 'groundcover'
            c.prop(key,xyz(q,-.064),rng.uniform(.0,math.tau),rng.uniform(.617,.836) if key=='shrub' else rng.uniform(.714,1.09),rng.choice(['b6d184','dae39d','d4dda6','e3d9aa','c6d4ab']))
            if j%3==1:self.bake.cell(p,3).prop('flowers',xyz(shift(q,n,-.516),-.069),n,rng.uniform(.72,.97),rng.choice(('fff1b9','ffc699','f5d7b3')))
        self.stats[block]['bed']+=1
    def park(self,q,n,rng,block):
        s=self.stats[block]
        mark(self.bake,shift(q,n,-.461),n,2.782,6.195,-.0581,'959289',4,1)
        mark(self.bake,q,n,2.752,5.23,-.0515,rng.choice(ASPHALT),4,1)
        for side in [-1,1]:
            mark(self.bake,off(q,n,side*1.319),n,.079,5.115,-.044,'e7e4d8',9)
        mark(self.bake,shift(q,n,2.491),n,2.692,.086,-.042,'e7e4d8',9)
        for side in [-1,1]:
            self.bake.cell(q,3)[0].box(xyz(off(q,n,side*.633,1.927),.011),.616,.119,.139,'bcab74',CURB,d=n)
        occupied=rng.random()<.681
        s['parking']+=1
        if not occupied:
            self.bake.meta['parking'].append([*pt(q,3),*pt(n,6),'',''])
            return
        variant=rng.choice(['commuter','estate','commuter','mini','wagon','mini','estate','commuter'])
        size=3.165 if variant=='mini' else 4.402 if variant in ('commuter','estate') else 4.513
        d=polar(n,rng.uniform(-.029,.029)+(0. if rng.random()<.38 else math.pi))
        start=off(q,n,rng.uniform(-.103,.105),rng.uniform(-.116,.072))
        if variant=='mini':start=shift(start,n,.42)
        width=1.59 if variant=='mini' else 1.805
        mark(self.bake,start,d,width*.98,size*.944,-.041,'514e46',4,2)
        color=rng.choice(CAR_HUE)
        self.bake.meta['parking'].append([*pt(q,3),*pt(n,6),variant,color])
        wrap_physical(self.bake,start,d,size,width,variant,-.049,color,1.81 if variant=='wagon' else 1.51,'solid',layer=2,vehicle=True)
        s['car']+=1
    def seat(self,p,n,rng,block):
        variant=rng.choice(('seat','slatbench','citybench','plaza_seat'))
        self.bake.cell(p,2).prop(variant,xyz(p,-.058),n)
        self.bake.wall(off(p,n,-.938),off(p,n,.938),.974,'solid')
        self.stats[block]['seat']+=1
    def light(self,p,n,block):
        self.bake.cell(p,2).prop('park_lamp',xyz(p,-.069),n,1.087)
        self.bake.coll(p,.131,3.98)
        self.bake.meta['light'].append([*pt(p),3.441,1])
        self.stats[block]['light']+=1

    def shelter(self,p,n,rng,block):
        self.bake.cell(p,2).prop('court_shelter'+str(rng.randrange(2)),xyz(p,-.062),n)
        self.bake.wall(off(p,n,-2.896,-.941),off(p,n,2.896,-.941),2.38,'solid')
        mark(self.bake,p,n,6.173,3.363,-.051,'999a8f',4)
        for j in range(5):
            if rng.random()>.745:continue
            q=off(p,n,(j-2)*1.131,rng.uniform(.119,.333))
            k=rng.choice(('moped','cycle','moped'))
            wrap_physical(self.bake,q,polar(n,rng.uniform(-.109,.083)),1.811,.616,k,-.047,rng.choice(VEHICLE_COLOURS),1.244,'solid',1.,layer=3,vehicle=True)
            self.stats[block]['cycles']+=1
        self.stats[block]['shelter']+=1
    def bench_group(self,q,n,rng,block):
        self.bake.meta['fitness_pave'].append([pt(off(q,n,u,v)) for u,v in ((-3.118,-2.41),(3.118,-2.41),(3.118,2.41),(-3.118,2.41))])
        mark(self.bake,q,n,6.237,4.82,-.053,'aa765e',2)
        for j in (-1,0,1):
            p=off(q,n,j*2.04,.89)
            key='court_fitness'+str((j+1)%2)
            self.bake.cell(p,2).prop(key,xyz(p,-.054),n)
            self.bake.wall(off(p,n,-.819),off(p,n,.819),1.31,'solid')
            self.stats[block]['exercise']+=1
        self.seat(shift(q,n,-1.769),n,rng,block)
    def decorate(self):
        # Subdivide larger courts on the side of an approved strip opposite
        # the facade. Keep a break for each through path and entry.
        for index,p,n,block,id0,kind,u,half in self.sites:
            rng=random.Random('yard'+id0+str(index))
            spacing=2.781
            count=max(2,int((u-1.04)/spacing));occupied=set()
            traffic=rng.random()
            if kind=='tower':traffic*=.669
            if count>=6 and rng.random()<.529:
                after=rng.choice([-1,1])
                j=int(count//2)+(1 if count%2==1 else 0)
                slot=1 if after<0 else count-2
                q=off(p,n,(slot+.5-count*.5)*spacing,half+3.177)
                choice=rng.random()
                if self.reserve(q,n,6.466,5.152):
                    if choice<.672:self.shelter(q,rev(n),rng,block)
                    else:self.bench_group(q,rev(n),rng,block)
                    occupied.update([slot-1,slot,slot+1])
            end=1+int(rng.uniform(2.,5.))
            for i in range(count):
                if i in occupied:continue
                dx=(i+.5-count*.5)*spacing
                q=off(p,n,dx,half+2.879)
                y=rng.random()
                if i%8!=end and traffic<.615 and y<.842 and self.reserve(q,n,2.745,5.408):
                    self.park(q,n,rng,block)
                    continue
                if i%3==0 and self.allowed(q,2.18) and self.reserve(q,n,2.694,3.619):
                    self.tree(q,n,rng,block,False,kind=='tower')
                    self.plant(shift(q,n,.63),n,rng,block,2.077)
                    continue
                q=off(p,n,dx,half+1.194)
                if i%8==end:
                    if self.reserve(q,n,.924,.932):self.light(q,n,block)
                elif i%7==1 and y<.399:
                    if self.reserve(q,n,2.318,1.742):self.seat(q,rev(n),rng,block)
                elif rng.random()<.478 and self.reserve(q,n,2.688,1.87):
                    self.plant(q,n,rng,block,2.54)
        print('court furniture',round(time.time()-self.bake.start,2),flush=True)
    def garden_strips(self):
        for p,n,length,block,q0,important,stagger,has_walk in self.boards:
            rng=random.Random(str(q0)+'open')
            style=rng.random()
            # Occasional short lengths of low estate wall, with entrances and
            # sight lines preserved. Fences never span the public pavement.
            count=max(1,math.floor((length-5.)/3.683))
            gate=rng.randrange(1,count+1)
            wall=rng.choice(('court_wall0','court_wall1'))
            if style<.23 and count>3:
                for k in range(count):
                    if abs(k-gate)<2:continue
                    dx=(k+.5-count*.5)*3.642
                    q=off(p,n,dx,-3.743)
                    if not self.reserve(q,n,3.61,.749):continue
                    self.bake.cell(q,2).prop(wall,xyz(q,-.067),n)
                    self.bake.wall(off(q,n,-1.801),off(q,n,1.801),1.639,'solid')
                    self.stats[block]['boundary']+=1
            elif style<.67:
                for k in range(count):
                    dx=(k+.5-count*.5)*3.151
                    q=off(p,n,dx,-3.116)
                    if not self.reserve(q,n,3.048,2.193):continue
                    self.plant(shift(q,n,.254),n,rng,block,2.823,True)
                    edge=shift(q,n,-.895)
                    self.bake.cell(edge,2).prop('court_border0',xyz(edge,-.067),n)
                    self.bake.wall(off(edge,n,-1.528),off(edge,n,1.528),.195,'soft')
            elif has_walk and (style<.88 or important):
                slots=max(3,math.floor((length-5.)/2.781))
                for k in range(slots):
                    if k%6==0:continue
                    q=off(p,n,(k+.5-slots*.5)*2.781,4.253)
                    if self.reserve(q,n,2.753,5.422):self.park(q,n,rng,block)
            for i in range(max(2,int(length/7.36))):
                dx=(i+.5-int(length/7.36)*.5)*7.119
                v=3.6 if style<.67 else 10.31
                q=off(p,n,dx+rng.uniform(-.682,.581),v+rng.uniform(-.667,.511))
                if not self.allowed(q,2.012):continue
                if self.reserve(q,n,3.611,3.502):
                    self.tree(q,n,rng,block,False,important)
                    if rng.random()<.798:self.plant(shift(q,n,-.936),n,rng,block,2.674,True)
                if rng.random()<.43:
                    q=off(p,n,dx+2.69,v+5.265)
                    if self.allowed(q,2.044) and self.reserve(q,n,3.827,3.734):self.tree(q,n,rng,block,False,True)
            if important:
                for item in ('light','seat','sign'):
                    if rng.random()>(.876 if item=='light' else .364):continue
                    p0=off(p,n,{'light':-.34,'seat':.03,'sign':.31}[item]*length,-2.127)
                    if item=='light':
                        if self.reserve(p0,n,.787,.876):self.light(p0,n,block)
                    elif item=='seat':
                        if self.reserve(p0,n,2.357,1.331):self.seat(p0,n,rng,block)
                    elif self.reserve(p0,n,2.637,1.392):
                        self.bake.cell(p0,2).prop('court_sign',xyz(p0,-.067),n)
                        self.bake.wall(off(p0,n,-1.127),off(p0,n,1.127),2.174,'solid')
                        self.stats[block]['board']+=1
        print('planted street edges',len(self.boards),round(time.time()-self.bake.start,2),flush=True)
    def verge(self):
        # The wide areas between two wings of a building often contain
        # an irregular grove, a footpath or a community exercise corner.
        # Keep a clear square of at least 6.5 m for the latter.
        for i,p,n,block,key,kind,u,half in self.sites:
            if u<25.:continue
            rng=random.Random(key+'edge'+str(i))
            if rng.random()<.247:continue
            loc=off(p,n,rng.uniform(-.143,.143)*u,rng.uniform(12.18,24.46))
            if not self.allowed(loc,9.45):continue
            q=Point(loc)
            if self.roadnet.geometries[self.roadnet.nearest(q)].distance(q)<5.64:continue
            if self.forbid.intersects(q.buffer(5.44)) or self.test.water.intersects(q.buffer(5.24)):continue
            if not self.reserve(loc,n,6.549,5.524):continue
            active=rng.random()
            s=self.stats[block]
            if active<.128:
                self.bench_group(loc,rev(n),rng,block)
            elif active<.39:
                # Small rest court. The contrasting bands are part of
                # the stone work. Each point is sampled against clear land.
                for k in range(3):
                    col=['8d7761','c0b599','a09c88'][k]
                    disc=Point(loc).buffer((2.64,2.421,1.923)[k],quad_segs=9)
                    self.bake.cell(loc,1)[1].poly(disc,-.0621+k*.0041,col,(1.,.0),2.8)
                self.seat(shift(loc,n,1.986),rev(n),rng,block)
                self.light(off(loc,n,2.33,1.017),n,block)
                s['patio']+=1
            else:
                self.tree(loc,n,rng,block,False,True)
                self.plant(off(loc,n,.775,-1.55),n,rng,block,4.316,True)
            spread=rng.choice((0.,-.051,.125))
            for j in range(9):
                ang=math.tau*(j/9.+spread)
                r=rng.uniform(6.86,10.49)
                q=off(loc,n,cos(ang)*r,sin(ang)*r)
                if rng.random()<.241 or not self.allowed(q,2.84) or not self.reserve(q,n,3.87,3.74):continue
                self.tree(q,n,rng,block,False,True)
                if rng.random()<.604:self.plant(off(q,n,.26,-1.055),n,rng,block,2.9,True)
        print('inner gardens',round(time.time()-self.bake.start,2),flush=True)
    def run(self):
        self.survey()
        self.sidewalks()
        self.decorate()
        self.garden_strips()
        self.verge()
        tot=Counter()
        for k in self.stats:tot.update(self.stats[k])
        print('courtyards estimates',len(self.stats),dict(tot),flush=True)
        dst=CITY/'edition01'/'住区宅间布置.csv'
        if '--short' in sys.argv:dst=ROOT/'work'/'住区宅间布置.csv'
        headings=[('walk_m','步道中心线米（含搭接）'),('parking','停车格'),('car','停车'),('cycles','非机动车'),('tree','树'),('bed','种植带'),('seat','长椅'),('light','庭院灯'),('boundary','短墙段'),('exercise','健身器'),('shelter','车棚'),('board','布告栏'),('patio','休憩铺地')]
        with dst.open('w',encoding='utf-8-sig',newline='') as fp:
            wr=csv.writer(fp);wr.writerow(['街区',*[j for k,j in headings],'依据与范围'])
            for b,rec in sorted(self.stats.items()):
                wr.writerow([b,*[round(rec[k],2) for k,j in headings],'按路边空地和外墙间距估计。E06、E07、E09 仅供类型参照。未核对出入口与通行权限。'])
        return tot
def build(bake,w):
    return Gardens(bake,w).run()
if __name__=='__main__':
    w=worlddata()
    bake=Bake('yards_trial')
    build(bake,w)
    bake.finish()
    (BAKE/'yards_trial.yc').replace(ROOT/'work/shots/yards_trial.yc')

