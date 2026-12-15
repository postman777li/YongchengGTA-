"""永城市体育馆、球场、外环场地与邻近螺旋园。

E01 and E05 are used as guidance for form and direction. The paths, canal
and pitch boundaries come from the ground database. Court layout, planting,
fences, material, furniture, parking and building details are estimates.
"""
from parks import *
from streets import paint
from shapely.strtree import STRtree
from collections import Counter
RING=(2232.27,-1419.48)
SPIRAL=(2413.7,-1114.6)
CIVIC=(2256.43,-1301.76)
PALETTE=['fff7e2','d7e8cc','b6cfa9','c1bf98','d4d5b0','c2e0ce','eeefde','d6c994']
SOFT='dfdad0'
CUP='d1915a'
RESIN='437f6b'
MULCH='769548'
STRIPE='e6e6d5'
SATIN='9aabae'
GRILLE='4b685c'
WHITE='f8f6e9'
PAVING='bfbfb8'
def line2(m,a,b,y,t,co=STRIPE):
    m.rect(mix(a,b,.5),twod(a,b),t,math.dist(a,b),y,co,(9.,.0))
def arc(m,p,r,w,y,co=STRIPE,a=.0,b=TAU,count=44):
    for t in range(count):
        u=a+(b-a)*t/count;v=a+(b-a)*(t+1)/count
        m.quad(*[xyz((p[0]+sin(x)*z,p[1]+cos(x)*z),y) for x,z in ((u,r-.5*w),(u,r+.5*w),(v,r+.5*w),(v,r-.5*w))],UP,co,(9.,.0))
def court_lights(g,u,v,sg):
    p=g.pt(u,v)
    b=g.f
    b.pole(*p,-.064,.75,.187,'4c564e',CEMENT,12)
    b.pole(*p,.51,7.846,.104,'59776b',METAL,10,.069)
    g.block(u,8.209,v,.156,.124,1.843,'bdbeb1',METAL,b=b)
    for j in [-.613,.0,.613]:
        g.block(u,8.361,v+j,.345,.429,.534,'667673',METAL,b=b)
        g.block(u-sg*.177,8.361,v+j,.032,.371,.465,'f7fedb',SHINE,b=b)
    g.light(u-sg*.357,7.95,v,3)
    g.bake.coll(p,.186,8.52)
def wire_mesh(g,a,b,top,low=.12,step=.16,col='639179',fine=True,frame=True,tube=.03):
    # Galvanised welded wire with independent top and base rails.
    length=math.dist(a,b)
    if length<.15:return
    n=twod(a,b);ax=right(n);ctr=mix(a,b,.5)
    if frame:
        for j in (low,top):
            g.f.box(xyz(ctr,j),length,.041,.069,col,METAL,d=ax)
    m=g.detail if fine else g.f
    heights=max(1,round((top-low)/step))
    for j in range(1,heights):
        h=low+(top-low)*j/heights
        m.box(xyz(ctr,h),length,tube,tube,col,METAL,d=ax,bottom=False)
    spans=max(2,round(length/step))
    for j in range(1,spans):
        p=mix(a,b,j/spans)
        m.box(xyz(p,.5*(top+low)),tube,top-low,tube,col,METAL,d=ax,bottom=False)
def court_border(g,a,b,height=3.367):
    span=math.dist(a,b)
    num=max(1,round(span/2.473))
    for j in range(num+1):
        p=mix(a,b,j/num)
        if j==num:break
        g.f.pole(*p,-.11,height+.186,.059,'2e5549',METAL,7)
        g.f.pole(*p,-.086,.213,.098,'8e9995',CEMENT,7)
        g.f.pole(*p,height+.063,.064,.069,'bdc4ae',METAL,7)
    wire_mesh(g,a,b,height,.071,.208,GRILLE,tube=.013)
    g.bake.wall(a,b,height,'wall')
def net(g,a,b,playheight=.93):
    length=math.dist(a,b)
    for p in (a,b):
        g.f.pole(*p,-.069,playheight+.226,.052,'446565',METAL,10)
        g.f.pole(*p,-.019,.143,.13,'58736b',METAL,8)
        g.bake.coll(p,.09,playheight+.15)
    wire_mesh(g,a,b,playheight,.044,.108,'354e50',frame=False,tube=.009)
    g.f.beam(xyz(a,playheight),xyz(b,playheight),.029,'e9e9db',CEMENT,6)
    g.bake.wall(a,b,playheight,'rail')
def tennis(g):
    g.slab(.0,-.032,.0,10.94,23.76,'9f6349',9,3.57)
    for side in (-1.,1.):
        for x in (4.13,5.465):
            g.slab(side*x,-.021,0.,.076,23.791,STRIPE,9)
        g.slab(.0,-.017,side*11.865,10.963,.085,STRIPE,9)
        g.slab(.0,-.018,side*6.419,8.267,.073,STRIPE,9)
        g.slab(.0,-.018,side*11.742,.075,.268,STRIPE,9)
    g.slab(.0,-.019,0.,.077,12.841,STRIPE,9)
    net(g,g.pt(-6.41),g.pt(6.41))
def hoop(g,s):
    x,z=.0,s*11.175
    back=z+1.185*s
    m=g.f
    g.block(x,.319,back,.697,.643,.776,'245b55',CEMENT,b=m)
    g.beam((x,.501,back),(x,2.835,z+.736*s),.163,'4e9683',METAL,m=g.f,n=9)
    g.beam((x,2.835,z+.736*s),(x,3.234,z-.69*s),.114,'457a66',METAL,m=m,n=9)
    g.beam((x,1.321,z+.967*s),(x,3.227,z-.59*s),.061,'a9bab6',METAL,m=m,n=7)
    g.block(x,3.462,z-.688*s,1.815,1.048,.091,'c1d8d4',CEMENT,b=m)
    for side in (-1.,1.):
        g.block(x+.916*side,3.462,z-.69*s,.054,1.086,.112,'32665a',METAL,b=m)
        g.block(x,3.462+.525*side,z-.69*s,1.828,.061,.112,'32665a',METAL,b=m)
        g.block(x+.299*side,3.28,z-.75*s,.046,.471,.017,'bd4534',CEMENT,b=m)
        g.block(x,3.28+.221*side,z-.75*s,.634,.049,.017,'bd4534',CEMENT,b=m)
    rz=z-1.096*s
    g.block(x,3.001,z-.82*s,.154,.081,.254,'ce4d2f',METAL,b=m)
    def loop(a,y,r):return g.at(x+sin(a)*r,y,rz+cos(a)*r)
    for j in range(18):
        t=TAU*j/18;v=t+TAU/18
        m.beam(loop(t,3.013,.236),loop(v,3.013,.236),.018,'d75636',METAL,7)
        for k in range(2):
            y=3.006-k*.195
            for sign0 in (-1,1):
                g.detail.beam(loop(t,y,.22-.04*k),loop(t+sign0*TAU/18,y-.199,.184-.04*k),.005,'e7ded2',TEXTILE,4)
    g.bake.coll(g.pt(x,back),.457,2.84)
def court(g):
    surf=g.mid[1]
    g.slab(.0,-.034,.0,14.97,22.36,'528b85',9,4.622)
    g.slab(.0,-.021,.0,14.99,.076,STRIPE,9)
    for s in (-1.,1.):
        z=s*11.18
        g.slab(7.475*s,-.02,.0,.082,22.37,STRIPE,9)
        g.slab(.0,-.019,z,14.998,.087,STRIPE,9)
        g.slab(.0,-.028,z-2.547*s,4.819,5.091,'c77545',9)
        for q in [-1.,1.]:
            g.slab(q*2.414,-.019,z-2.549*s,.067,5.096,STRIPE,9)
            g.slab(q*6.42,-.019,s*10.607,.081,1.151,STRIPE,9)
        g.slab(.0,-.019,z-5.089*s,4.856,.071,STRIPE,9)
        arc(surf,g.pt(.0,s*6.095),1.71,.077,-.018)
        angle=atan2(*g.d)
        arc(surf,g.pt(.0,s*10.059),6.421,.084,-.017,a=angle+pi*.5*s,b=angle+1.5*pi*s)
        hoop(g,s)
    arc(surf,g.p,1.87,.076,-.017)
    arc(surf,g.p,.713,.067,-.017,'e6b074')
def sporting_pitch(bake,item,index):
    shape=item['g']
    a,b,c,d,*_=list(shape.exterior.coords)
    front=twod(c,b)
    ctr=shape.centroid.coords[0]
    w=math.dist(a,b)-.387;l=math.dist(c,b)-.381
    g=Place(bake,ctr,front,2)
    g.slab(.0,-.052,.0,w+.29,l+.299,'456c4b',9,4.731)
    if index>=2:court(g)
    else:tennis(g)
    for s in (-1.,1.):
        court_border(g,g.pt(-w*.5,s*l*.5),g.pt(w*.5,s*l*.5))
        for sign0 in (-1.,1.):
            court_border(g,g.pt(s*w*.5,sign0*1.46),g.pt(s*w*.5,sign0*l*.5))
            court_lights(g,s*(w*.5-.161),sign0*l*.293,s)
        if index>=2:stand_bench(bake,g.pt(s*(w*.5-1.123),-4.22),right(front) if s==1 else left(front))
        else:stand_bench(bake,g.pt(s*(w*.5-1.066),5.333),right(front) if s==1 else left(front))
        g.block(s*w*.5,2.97,.0,.064,.18,3.099,GRILLE,METAL,b=g.f)
    bake.meta['pitches'].append(dict(p=pt(ctr),d=pt(front,5),source=item['id'],application='网球' if index<2 else '篮球',size=pt((w,l)),note='开放数据为运动场。具体用途、篮架与网架根据鸟瞰照片推定，篮球场为缩短场。'))
    if index==0:
        bake.meta['event'].append(['ballgame',*pt(g.pt(-w*.5-.16,0.)),'场边的白线','球场跟着场馆西南一侧的小路排开。走过这条林荫步道，就能听到路上的车声。'])
def shielded(bake,p,d,dist=1.,base=-.061):
    g=Place(bake,p,d,2)
    g.f.pole(*p,base,.331,.247,'67685d',CEMENT,9,.188)
    g.f.pole(*p,.214,6.96,.096,'594f3b',METAL,9,.065)
    for s in [-1,1]:
        g.beam((.0,6.1,.0),(s*.7,6.844,.0),.034,BRASS,METAL,g.f)
        g.block(s*.481,6.875,.0,1.03,.123,.167,'73644b',METAL,b=g.f)
        g.block(s*.706,6.826,.0,.43,.087,.409,'555749',METAL,b=g.f)
        g.block(s*.706,6.774,.0,.399,.074,.38,'ffe5b0',SHINE,b=g.f)
    g.f.pole(*p,7.154,.184,.083,'c8ad78',METAL,8)
    g.light(.0,6.626,.0,3)
    g.bake.coll(p,.179,7.14)


class Grounds:
    """All beds and curb sectors are cut against the actual paths and water.
    Moving traffic keeps the unmodified route centreline."""
    def __init__(self,bake,w):
        self.bake=bake
        self.w=w
        self.rng=random.Random(753)
        self.water=w['water']
        self.urban=box(1940.,-1634.,2632.,-907.)
        self.foot=w['surface']['bed'].intersection(self.urban)
        self.mask=sh.union_all([self.foot.buffer(.041),self.water.intersection(self.urban).buffer(.199),*[b['g'].buffer(.8) for b in w['buildings'] if self.urban.intersects(b['g']) and b['kind']!='arena']])
        self.courts=sorted([g for g in w['land'] if g['class']=='pitch' and g['g'].distance(Point(STADIUM))<240],key=lambda r:-r['g'].centroid.x)
        self.half=sh.union_all([g['g'].buffer(.647) for g in self.courts])
        self.haz=sh.union_all([self.mask,self.half,Point(BOOK[6]['spawn']).buffer(3.7)])
        self.roads={r['num']:r['g'] for r in w['roads'] if r['g'].intersects(self.urban)}
        self.seats=Counter()
        self.spatial=defaultdict(list)
        self.count=Counter()
        self.marks=[]
        for a in [self.mask,self.haz,self.half]:sh.prepare(a)
        for item in ['streets','trees','landmarks','alleys']:
            for x,z,r,h,k in load(BAKE/(item+'.json')).get('posts',[]):
                if 1950<x<2650 and -1640<z<-886:
                    self.occupy((x,z),r+.15 if k!='tree' else 2.18)
    def occupy(self,p,r=1.):
        self.spatial[(floor(p[0]/7),floor(p[1]/7))].append((p,r))
    def free(self,p,width=.3,space=.3):
        x,z=floor(p[0]/7),floor(p[1]/7)
        for i in [x-1,x,x+1]:
            for j in [z-1,z,z+1]:
                for q,t in self.spatial.get((i,j),[]):
                    if (p[0]-q[0])**2+(p[1]-q[1])**2<(space+t)**2:return False
        return not self.haz.intersects(Point(p).buffer(width,quad_segs=4))
    def tree(self,p,space=2.38,size=None,well=False,model=None,clear=.61):
        if not self.free(p,clear,space):return
        r=self.rng
        t=r.choice(('plane0','plane1','plane2','poplar0','poplar1')) if model is None else model
        if size is None:size=r.uniform(.74,1.362)
        cell=self.bake.cell(p,2)
        cell.prop(t,xyz(p,-.026),r.uniform(0.,TAU),size,r.choice(PALETTE))
        if well:cell.prop('treewell',xyz(p,-.028),r.choice([.0,pi*.5]),.85)
        self.bake.coll(p,.18*size,5.3,'tree')
        self.occupy(p,space)
        self.count['乔木']+=1
        return True
    def ground(self,g,height,colour,tag=1,scale=3.821,cell=None):
        if g.is_empty:return
        p=cell or g.centroid.coords[0]
        self.bake.cell(p,1)[1].poly(g,height,colour,(tag,.0),scale)
    def fence_garden(self,p,q,h,tint0):
        span=math.dist(p,q)
        if span<.29:return
        d=right(twod(p,q));c=self.bake.cell(p,2)
        num=ceil(span/1.89)
        for j in range(num):
            t=mix(p,q,(j+.5)/num)
            c.prop('hedge',xyz(t,.01),d,(span/num/2.021,h,.647),tint0)
    def island(self,o,w,l,plant='seat',height=.13):
        p=o.p;rng=self.rng
        g=rect(p,o.d,w,l)
        if self.haz.intersects(g) or not self.free(p,1.21,1.67):return False
        # Pale stone curb against a shaded flower bed.
        o.block(0.,-.065,0.,w+.125,.164,l+.11,'92887a',CEMENT,b=o.f)
        o.block(.0,height*.5-.026,.0,w-.081,height+.041,l-.081,'65783f',b=o.f)
        for s in (-1,1):
            o.block(.0,height*.5,s*(l*.5-.068),w,height+.078,.171,'c0bdb1',CEMENT,b=o.f)
            o.block(s*(w*.5-.058),height*.5,.0,.166,height+.079,l,'b0ae9e',CEMENT,b=o.f)
        for j in range(2):
            for k in range(2):
                dx=w*(j-.5)*.63;dz=l*(k-.5)*.612
                if w<4.2 and j==1:continue
                if plant=='seat' and k==0:continue
                p1=o.pt(dx,dz)
                o.mid.prop('shrub',xyz(p1,height-.019),rng.random()*TAU,1.17,'d9d7b6')
                o.near.prop('flowers',xyz(p1,height+.203),rng.random()*TAU,1.071,'e1d197')
        if plant=='seat':
            o.prop('seat',.0,-l*.172,height)
            self.bake.wall(o.pt(-.86,-l*.17),o.pt(.86,-l*.17),1.086)
        else:
            size=rng.uniform(.69,1.17)
            o.prop(plant,.0,.0,height,size)
            self.bake.coll(p,.212,4.917,'tree')
        self.occupy(p,max(1.213,min(l,w)*.421))
        self.bake.meta['steps'].append([*pt(p,3),*pt(o.d,6),w*.5,l*.5,height])
        self.count['树池']+=1
        return True
    def fixture(self,p,n,style='seat'):
        if not self.free(p,.44 if style!='seat' else 1.043,1.033):return False
        b=self.bake
        if style=='lamp':lamp(b,p,n,-.048,1.016)
        elif style=='sign':shielded(b,p,n)
        elif style=='bin':
            b.cell(p,2).prop('bin',xyz(p,-.058),n,.89);b.coll(p,.351,.91)
        else:stand_bench(b,p,n,-.042)
        self.occupy(p,.67)
        self.count[style]+=1
        return True
    def stadium(self):
        b=self.bake;rng=self.rng;ctr=Point(RING)
        plaza=ctr.buffer(101.81,quad_segs=50).difference(self.mask)
        self.ground(plaza,-.06,'c1bfaf',1)
        inside=ctr.buffer(64.01,quad_segs=42).difference(self.mask)
        self.ground(inside,-.055,'b9b5ae',1)
        promenade=ctr.buffer(91.34,quad_segs=42).difference(ctr.buffer(72.5,quad_segs=42)).difference(self.mask)
        self.ground(promenade,-.051,'abb2ae',4)
        # Two arcs of angled parking, with walk-through breaks at the entrances.
        carmask=self.haz.buffer(.146)
        sh.prepare(carmask)
        n=174
        for i,t in enumerate(angles(n)):
            normal=sin(t),cos(t)
            # Leave the four radial approaches, the canal and both vehicle roads clear.
            if min(abs(sin(t+.124)),abs(cos(t+.124)))<.217:continue
            r=84.935
            o=Place(b,shift(RING,normal,r),normal,2)
            if carmask.intersects(rect(o.p,o.d,3.08,6.03)):continue
            if i%17 in (2,3):continue
            for side in (-1.,1.):
                a=o.pt(1.474*side,-2.612);u=o.pt(1.541*side,2.612)
                line2(o.mid[1],a,u,-.028,.086)
                o.block(side*.633,.018,2.135,.54,.147,.21,'e0ad42',CEMENT,b=o.f)
                o.block(side*.633,.039,2.131,.225,.156,.22,'514d42',CEMENT,b=o.f)
            o.slab(.0,-.02,2.606,3.05,.074,STRIPE,9)
            self.count['车位']+=1
            if rng.random()<.33:
                n0=normal if rng.random()<.57 else rev(normal)
                wrap_physical(b,o.p,n0,4.7,1.847,rng.choice(('commuter','estate')),-.047,rng.choice(CAR_COLOURS),1.487,'solid',layer=2,vehicle=True)
                self.count['停放车辆']+=1
                self.occupy(o.p,2.442)
        for i,t in enumerate(angles(80)):
            t-=.106
            normal=sin(t),cos(t)
            delta=min(abs(normal[0]),abs(normal[1]))
            if delta<.176:continue
            p=shift(RING,normal,76.296)
            if i%9==0:
                self.fixture(p,normal,'sign')
            elif i%5==0:
                self.island(Place(b,p,normal,2),4.313,3.829,'seat')
            else:
                self.island(Place(b,p,normal,2),4.295,4.512,rng.choice(('plane1','plane0','plane2')))
        # Public approach to the northern entrance, with a paving inlay and offset birches.
        n0=twod((2242.42,-1509.27),(2258.85,-1601.25))
        q=shift(RING,n0,95.498)
        plazaway=rect(shift(q,n0,31.62),n0,23.998,97.3).difference(self.mask)
        self.ground(plazaway,-.044,'c1bcad')
        badge=rect(shift(q,n0,46.),n0,5.821,58.091).difference(self.mask)
        self.ground(badge,-.029,'889170',3)
        for i in range(12):
            for s in (-1.,1.):
                p=off(q,n0,6.312*s,1.524+7.165*i)
                if i%3==2:self.fixture(p,rev(n0),'sign')
                elif i%4==1:self.fixture(p,rev(n0),'seat')
                else:self.tree(p,1.616,rng.uniform(.79,1.06),True,'poplar0')
                self.tree(off(q,n0,16.82*s,1.7+7.173*i),1.92,rng.uniform(.71,.969),True,'plane0')
        for t in np.linspace(-pi,pi,63,endpoint=False):
            normal=sin(t),cos(t)
            skip=min(abs(normal[0]),abs(normal[1]))
            if skip<.21:continue
            p=shift(RING,normal,98.838)
            if rng.random()<.31:
                self.fixture(p,normal,'sign')
                self.fixture(off(p,normal,2.634,.0),normal,'seat')
            else:self.tree(p,2.004,rng.uniform(.73,1.146),True,'plane1')
        # Move along a gap between the steps and the first wash of lamps.
        for r in (50.24,55.18,62.42):
            b.meta['park_walk'].append(line(LineString(Point(STADIUM).buffer(r,quad_segs=30).exterior.coords)))
        self.count['场馆']+=1

    def spiral_park(self):
        r=self.rng;o=SPIRAL;b=self.bake
        # The circular plan in E05 is southeast of the arena in this coordinate system.
        p=Point(o);delta=p.buffer(168.281,quad_segs=85)
        garden=p.buffer(124.438,quad_segs=67)
        plaza=delta.difference(garden).difference(self.mask)
        self.ground(plaza,-.058,'d5cfc3',1,4.926)
        self.ground(p.buffer(123.972,quad_segs=66).difference(self.mask),-.048,'758847',3,2.516)
        # Contrast band, patterned seated bays and planter edge. Entrances stay clear.
        belt=p.buffer(135.1,quad_segs=81).difference(p.buffer(130.158,quad_segs=81)).difference(self.mask)
        self.ground(belt,-.036,'9b5341',9)
        lane=p.buffer(132.54,quad_segs=81).difference(p.buffer(132.446,quad_segs=81)).difference(self.mask)
        self.ground(lane,-.029,'e1caad',9)
        for i,th in enumerate(angles(76)):
            n=sin(th),cos(th)
            if i%19 in (0,1,9,10,11,12,17,18):continue
            self.fixture(shift(o,n,137.445),n,'lamp' if i%3!=2 else 'seat')
            if i%19 in (2,8,13):
                self.fixture(shift(o,n,144.33),n,'bin')
        def crossed(th):
            n=sin(th),cos(th)
            return abs(math.sin((th-.522)*2.))<.229 or abs(math.sin((th-.522)*4.))<.116
        for i,th in enumerate(angles(52)):
            tang=th+.056
            if crossed(tang):continue
            n=sin(tang),cos(tang)
            centre=shift(o,n,155.371)
            edge=rect(centre,n,15.621,9.54)
            if self.haz.intersects(edge):continue
            self.ground(edge.buffer(.593,quad_segs=3),-.039,'9b998e')
            self.ground(edge,-.022,'78934b',3)
            for sx in (-1,1):
                for x in (-4.726,0.,4.726):
                    q=off(centre,n,x,sx*2.456)
                    self.tree(q,1.398,r.uniform(.64,.912),False,r.choice(('plane0','plane1')))
                self.fence_garden(off(centre,n,-7.377,sx*4.28),off(centre,n,7.377,sx*4.28),.744,'bfcb8e')
            self.count['环岛树池']+=1
        # Preserve the footway spirals, light or furnish the outside of each turn.
        for idx in [836,837,838,839,840,841,842,843,844,845,846,847]:
            g=self.roads[idx]
            b.meta['park_walk'].append(line(g))
            for j,t in enumerate(np.arange(3.264,g.length-2.5,17.271)):
                d=dirat(g,t)
                n=right(d) if j%3!=2 else left(d)
                q=shift(point_line(g,t),n,2.966)
                self.fixture(q,rev(n),'lamp' if j%3==0 else 'seat' if j%3==2 else 'bin' if j%5==2 else 'lamp')
        # Dense multi-storey native looking planting with clear trunk spacing.
        occupied=[]
        for j in range(4150):
            q=(o[0]+r.uniform(-121.3,121.3),o[1]+r.uniform(-121.,121.))
            radius=math.dist(o,q)
            if radius>120.38 or radius<4.823:continue
            factor=(.15*cos(q[0]*.159)+.162*sin(q[1]*.081))
            h=r.uniform(.725,1.283)+factor
            tree=r.choice(('plane0','plane1','plane0','plane2','poplar0','poplar1','willow'))
            if not self.tree(q,2.944,h,False,tree,1.443):continue
            occupied.append(q)
            for m in range(r.randint(1,4)):
                spot=shift(q,polar(ZD,r.uniform(.0,TAU)),r.uniform(.772,2.637))
                if self.haz.contains(Point(spot)):continue
                model=r.choice(('shrub','groundcover','shrub','shrub','bedgreen','flowers'))
                b.cell(spot,3).prop(model,xyz(spot,-.045),j*.862,r.uniform(.733,1.448),r.choice(PALETTE))
        # Tiny resting point among shaded paths with no fabricated historic marker.
        for i in range(5):
            a=(i+.5)*TAU/5
            n=sin(a),cos(a)
            self.fixture(shift(o,n,4.1),rev(n),'seat')
        b.meta['event'].append(['greenring',*pt(point_line(self.roads[836],20.85)),'树影里的圆心','体育馆外的路在水边拐弯。远看是一个大圆，走进树林，几圈小路会把你带回河边。'])
    def surroundings(self):
        b=self.bake;r=self.rng
        # The two mapped pairs of fenced courts and their shared walkway.
        for i,g in enumerate(self.courts):
            sporting_pitch(b,g,i)
            shape=g['g']
            paving=shape.buffer(5.345,quad_segs=2).difference(self.haz)
            self.ground(paving,-.048,PAVING)
        outer=Point(RING).buffer(116.869,quad_segs=52)
        area=Point(RING).buffer(102.47,quad_segs=50)
        circle=Point(SPIRAL).buffer(169.79,quad_segs=62)
        layout=Polygon([(1990,-1468.),(2044,-1561.),(2200,-1583.),(2323,-1565.),(2461,-1441.),(2458,-1267.),(2579,-1191.),(2615,-1058.),(2534,-974.),(2365,-919.),(2216,-988.),(2143,-1124.),(1995,-1272.)])
        fields=layout.difference(sh.union_all((self.haz,area,circle)))
        self.ground(fields,-.062,'80974d',3,3.319,CIVIC)
        reserve=fields.difference(self.half.buffer(4.1))
        sh.prepare(reserve)
        for i in range(2351):
            q=(r.uniform(1993,2583),r.uniform(-1568,-989))
            if not reserve.covers(Point(q)):continue
            if 2219<q[0]<2273 and q[1]<-1514:continue
            if self.tree(q,3.132,r.uniform(.728,1.047)):
                for _ in range(2):
                    a=r.uniform(.0,TAU);p=shift(q,(sin(a),cos(a)),r.uniform(.851,2.05))
                    if reserve.covers(Point(p)):b.cell(p,3).prop('shrub',xyz(p,-.057),a,r.uniform(.8,1.077))
        for k in [813,814,815,826,830,831,832,837]:
            g=self.roads[k]
            for i,t in enumerate(np.arange(6.,g.length-7.,11.735)):
                tangent=dirat(g,t)
                for sign0 in (-1.,1.):
                    p0=point_line(g,t)
                    d=left(tangent) if sign0==1 else right(tangent)
                    p=shift(p0,d,3.365 if k in (826,830,837) else 4.054)
                    if area.contains(Point(p)) or circle.contains(Point(p)):continue
                    if i%5 in (0,3):self.fixture(p,rev(d),'lamp' if i%5==0 else 'seat')
                    else:self.tree(p,1.944,r.uniform(.734,1.088),True,r.choice(('plane1','plane2')))
        # Canal-side stone landings facing the arena.
        for index in (826,830):
            path=self.roads[index]
            b.meta['park_walk'].append(line(path))
        reach=self.water.intersection(box(2211.,-1516.,2432.,-1155.))
        for part0 in parts(reach):
            outline=LineString(part0.exterior.coords)
            for t in np.arange(1.9,outline.length-1.,4.26):
                p=point_line(outline,t)
                n=right(dirat(outline,t))
                if self.water.covers(Point(shift(p,n,1.08))):n=rev(n)
                if not self.water.covers(Point(shift(p,n,-1.11))) or self.water.covers(Point(shift(p,n,1.124))):continue
                if self.foot.distance(Point(p))<2.736:continue
                a=shift(p,n,r.uniform(-.51,-.99))
                b.cell(a,3).prop('reed',xyz(a,-.94),r.uniform(.0,TAU),r.uniform(.8,1.255),'dcd4af')
                if r.random()<.233:self.tree(shift(p,n,1.86),1.898,r.uniform(.67,1.052),False,'willow')
    def run(self):
        self.stadium();self.spiral_park();self.surroundings()
        self.bake.meta['sport_detail'].append(dict(p=pt(STADIUM),spiral=pt(SPIRAL),refs=['E01','E05'],layout=dict(self.count),roads=[819,820,835,*range(836,848)]))
        print('体育馆',self.count,flush=True)
def athletics(bake,w):
    Grounds(bake,w).run()

