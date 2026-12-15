"""South shore, E18 00:36–01:09. All site furnishing and detailing original.
The principal walks and crossings are generated independently of the two
school sports grounds so neither a route nor an activity requires entry.
"""
from parks import lamp,stand_bench,leafpot,timber_railing
from greens import record,mosaic
from district import access
from streets import dirat,point_line
from cbd_scene import *
import river_survey as site
from garden_layout import branch
import park_sports as sport
from shapely import affinity
from shapely.ops import nearest_points
def sports(bake,w):
    school=next(b['g']for b in w['land']if b['id'].startswith(site.SCHOOL))
    build=[b['g'] for b in w['buildings']if b['g'].distance(school)<16.]
    old=next(b for b in w['land']if b['id'].startswith(site.OVAL1))
    for j,(c,width,length,n) in enumerate(site.RUNS):
        place=Place(bake,c,site.RUN_D,1)
        mesh=place.base[1]
        outer=site.oval(c,width,length)
        clearance=min(b.distance(outer) for b in build)
        assert school.covers(outer) and clearance>2.,(j,clearance)
        lane_width=1.127 if j==0 else 1.069
        inner=outer.buffer(-(lane_width*n+.63),quad_segs=14)
        mesh.poly(outer,-.06,'aa4e3e',(9.,0.),3.18)
        mesh.poly(inner,-.053,'507f5e',(3.,0.),3.237)
        record(bake,outer.difference(inner))
        bake.meta['runner_track'].append([line(outer.exterior),line(inner.exterior)])
        for i in range(n+1):
            mark=outer.buffer(-(.328+i*lane_width),quad_segs=8).boundary.buffer(.041,quad_segs=2)
            mesh.poly(mark,-.032,sport.CHALK,(9.,0.),2.73)
        for s in (-1.,1.):
            for i in range(n):
                u=s*(width*.5-.33-(i+.5)*lane_width)
                v=s*((length-width)*.315-i*2.665)
                place.slab(u,-.022,v,lane_width,.121,'f9e3bc',9)
                if i%2==1:place.slab(u,-.024,v+1.78,.318,.123,'e7bc62',9)
            place.slab(s*(width*.5-.32-n*lane_width*.5),-.024,-s*(length-width)*.278,n*lane_width,.164,'e9e6d3',9)
            for t in (-1.,1.):
                sport.court_lights(place,s*(width*.5+.957),(length-width)*.336*t,s)
        field=(43.49,65.44) if not j else (35.24,53.91)
        size=sport.football(place,*field,small=True)
        for s in (-1.,1.):
            for rot in (-1,1):
                q=place.pt(s*(width*.5+1.35),rot*4.2)
                if school.buffer(-.6).covers(Point(q)):stand_bench(bake,q,right(site.RUN_D)if s>0 else left(site.RUN_D))
        note=(f'E18 00:36、{site.SEASON} 两片红色环道。近似轮廓 {width:g} × {length:g} 米，离最近楼体 {clearance:.1f} 米。'
              +('保留西侧已有球场中心。'if not j else '东场按影像相对位置估计。')+'场线、道数、用途均待核。')
        bake.meta['pitches'].append(dict(p=pt(c),d=pt(site.RUN_D,6),size=pt(field),striping=pt(size),
            application='环形跑道与小球场',source=old['id'] if not j else 'E18-east-oval',note=note))
        print('E18 athletics',j,round(outer.area),round(clearance,2))
W1=(3985.,2298.)
W2=(4049.8,2427.7)
W3=(4097.5,2530.)
E1=(4178.,2567.)
E2=(4309.,2496.)
E3=(4421.,2427.)
E4=(4384.,2240.)
DW=twod(W1,W2);DE=twod(E1,E2)
AD=math.atan2(DE[1],DE[0])
BASE=-.061
def quad(c,d,dx,dz):
    return Polygon([off(c,d,x*dx*.5,z*dz*.5)for x,z in ((-1,-1),(-1,1),(1,1),(1,-1))])
def ring(c,r):return Point(c).buffer(r,quad_segs=39)
def fan_arc(c,lo,hi,r,count=63):
    return LineString([(c[0]+r*cos(a),c[1]+r*sin(a)) for a in np.linspace(lo,hi,count)])
def fan_area(c,lo,hi,inner,outer,count=63):
    pts=list(fan_arc(c,lo,hi,outer,count).coords)
    return Polygon(pts+list(fan_arc(c,hi,lo,inner,count).coords))
def design(bake,w):
    cover=site.space(w)
    bed=w['surface']['bed']
    guard=sh.union_all([b['g'].buffer(1.63,quad_segs=3)for b in w['buildings']if site.RESERVE.intersects(b['g'])])
    use=cover.difference(guard)
    ribbons=[];areas=[];walks=[]
    # Direct ramps and branching walks converge at two geometric centres on
    # the west side. The broad access across the road opens towards the lake.
    def way(path,width,style=0,record0=True):
        path=path if isinstance(path,LineString) else LineString(path)
        art=path.buffer(width*.5,quad_segs=5).intersection(use)
        areas.append(art)
        ribbons.append((art,style))
        for curve in parts(path.intersection(use.buffer(-.475,quad_segs=2)),'LineString'):
            if curve.length>10 and record0:
                walks.append(curve)
                bake.meta['park_walk'].append(line(curve,3))
        return art
    def pave(g):
        shape=g.intersection(use)
        areas.append(shape)
        return shape
    def stroke(g,col,y=-.041,theme=1,size=3.42,level=1):
        mosaic(bake,g.intersection(use),y,col,theme,size,level)
    safe_union=[]
    def decorate(g,col,y=-.042,theme=1,size=3.42,level=1):safe_union.append((g,col,y,theme,size,level))
    q0=pave(quad(W1,DW,72.16,72.36))
    q1=pave(quad(W2,DW,56.81,55.41))
    q2=pave(Point(W3).buffer(34.5,quad_segs=14))
    # Original planters and walkable paths along a narrow blue eave on the pond.
    way([off(W1,DW,0,-54.),W1,W2,W3,(4118.,2566.)],16.,0,False)
    for s in (-1,1):
        way([off(W1,DW,s*5.,-23.),off(W2,DW,5.*s,-33.),off(W2,DW,s*12.,-12.),
             off(W2,DW,s*12.,14.),off(W2,DW,5.*s,33.),off(W3,DW,9.*s,5.)],3.14,0)
        way(branch(off(W1,DW,s*24.,7.),off(W2,DW,s*18.,24.),12.1*s),3.46,1)
        way(branch(off(W1,DW,s*70.,-43.),off(W3,DW,s*12.,21.),-9.794*s),3.514,2)
        way(branch(off(W2,DW,s*14.,19.),off(W2,DW,s*90.,28.),6.153*s),2.985,0)
        way([off(W3,DW,s*14.,.0),off(W3,DW,s*48.,.0)],4.2)
    for centre,span in [(W1,66.4),(W2,52.1)]:
        for k,delta in enumerate((.0,.96,1.36)):
            g=quad(centre,DW,span-delta,span-delta)
            decorate(g.boundary.buffer(.133 if k==0 else .064),('8d8071','a99a82','756f64')[k],-.04)
        for i in range(-3,4):
            for j in range(-3,4):
                if max(abs(i),abs(j))<=1:continue
                u=off(centre,DW,i*6.914,j*6.914)
                decorate(quad(u,DW,2.136,2.136).boundary.buffer(.143),'979486',-.038,level=2)
                decorate(quad(u,DW,.661,.661),'9c967f',-.035,level=2)
    for j in range(5):
        r=(1.+j*1.722)
        decorate(ring(W1,r).boundary.buffer(.156),'80796a' if j%2 else 'a5a492',-.033)
    # Grassy, fan-shaped tiers. Stone crossings interrupt every band so the
    # principal walk and its two flanks are visually and physically clear.
    lo=AD-.525;hi=AD+.549
    broad=pave(fan_area(E1,lo,hi,.23,125.))
    way([(4157.,2574.),E1,E2,E3],16.7,0)
    centre=pave(quad(E2,DE,58.14,58.14))
    for r in [11.38,15.68,24.43,25.17,26.15]:
        decorate(quad(E2,DE,r*2,r*2).boundary.buffer(.188 if r<23. else .086),'7d7569',-.039)
    for z in [-19.,-16.,16.,19.]:
        for x in (-1.,1.):decorate(quad(off(E2,DE,x*14.,z),DE,15.32,.582),'b2a894',-.046)
    cuts=sh.union_all([quad(E1,(cos(a),sin(a)),width,276.) for a,width in [(AD,18.48),(lo+.291,5.49),(hi-.282,5.49)]])
    beds=[]
    for j,(a,b) in enumerate([(29.,32.2),(37.1,41.1),(46.,50.82),(56.44,65.55),(70.,91.4),(96.14,115.)]):
        patch=fan_area(E1,lo+.024,hi-.024,a,b).difference(cuts).intersection(use)
        for k in parts(patch):
            if k.area<3.5:continue
            beds.append(k)
            decorate(k,'908770',-.046)
            decorate(k.buffer(-.39),'83a14f' if j%2 else '728e44',-.032,3)
        if b-a>7.:
            for sg in (-1.,1.):
                for i in range(2):
                    t=AD+sg*(.148+.244*i)
                    start=shift(E1,(cos(t),sin(t)),a+2.)
                    end=shift(E1,(cos(t),sin(t)),b-2.)
                    if i==0 and a<82.:continue
                    decorate(LineString([start,end]).buffer(.93).intersection(patch.buffer(-.83)),'b56256',-.026,3,3.66,2)
    for r in (27.,35.,44.,53.,67.,93.,118.):
        way(fan_arc(E1,lo,hi,r),1.4,0,r>=35.)
    for a in (lo+.291,hi-.282):
        way([shift(E1,(cos(a),sin(a)),18.),shift(E1,(cos(a),sin(a)),124.)],3.76)
    for sign0 in (-1,1):
        way(branch(off(E1,DE,sign0*42.,38.),off(E3,DE,sign0*36.,.0),sign0*11.3),3.7,2)
        way(branch(off(E2,DE,sign0*26.,6.),off(E2,DE,sign0*108.,3.),-9.14*sign0),3.15,0)
        way(branch(off(E3,DE,sign0*12.,.0),off(E3,DE,sign0*105.,16.),15.7*sign0),3.11,0)
    # The three circles at the water are cut against the real bank. No spare
    # paved surface floats above an unmapped part of the pond.
    p3=pave(ring(E3,51.37))
    p4=pave(ring(E4,34.68))
    for c,radii in ((E3,(4.,12.6,16.8,23.18,31.16,34.71,45.8,49.34)),(E4,(5.61,11.,16.18,23.47,25.14,32.718))):
        for j,r in enumerate(radii):
            decorate(ring(c,r).boundary.buffer(.57 if j%3==0 else .321),'918573' if j%2 else 'ae9882',-.036)
        decorate(ring(c,3.42),'7b7570',-.039)
    way([E3,(4380.,2377.),(4353.,2358.),(4351.,2312.),(4361.,2276.),E4],7.6)
    way(branch(E3,E4,-72.66),3.92,2)
    near=w['water'].intersection(box(4206.,2023.,4632.,2576.))
    for t in parts(near.buffer(5.87).exterior if near.geom_type=='Polygon' else near.buffer(5.87).boundary,'LineString'):
        for p in parts(t.intersection(use),'LineString'):
            if p.length>4.2:way(p,6.82,2)
    road0=sh.union_all(areas).buffer(.031).simplify(.043)
    border=road0.buffer(.133,quad_segs=3).intersection(use)
    mosaic(bake,border,-.064,'8d8e7e',1)
    mosaic(bake,road0,BASE,'cbc7b9',1,4.53)
    for i,c in enumerate(['c9c9bc','c5ae8f','ab5744']):
        piece=sh.union_all([g for g,k in ribbons if k==i])
        if i>0:piece=piece.difference(sh.union_all([q0,q1,q2,broad,centre,p3,p4]))
        mosaic(bake,piece,(-.056+i*.004),c,[1,2,9][i],3.16)
        if i==2:
            mosaic(bake,piece.buffer(-.156).boundary.buffer(.036),-.036,'e0cfaa',9,4.4,2)
    for g,col,y,theme,scale1,level in safe_union:stroke(g,col,y,theme,scale1,level)
    pond_ring=near.buffer(1.224,quad_segs=3).boundary.intersection(use.buffer(-.13))
    for curve in parts(sh.line_merge(pond_ring),'LineString'):
        if curve.length>5.:
            from cbd_plaza import edge
            edge(bake,curve.simplify(.178))
    record(bake,road0.difference(sh.union_all(beds)))
    return use,road0,walks,beds
def plinth(bake):
    """Bronze grain motif. The existence and type of a real sculpture cannot
    be established from the aerial shot. Keep the artwork separable."""
    o=Place(bake,W2,DW,5)
    for j in range(5):
        t=20.44-j*1.168
        access(o,0.,0.,t,t,.082+.144*j,1,'898684' if j%2 else 'aeaaa1',-.067 if not j else .057+(j-1)*.144)
        for s in (-1.,1.):
            o.block(0.,.035+.144*j,s*t*.5,t-.31,.058,.034,'cfb386',METAL,o.f)
            o.block(s*t*.5,.035+.144*j,0.,.034,.058,t-.31,'cfb386',METAL,o.f)
    for t in (-1.,1.):
        for u in (-1.,1.):
            o.block(t*6.51,.776,u*6.51,.77,.176,.77,'53504a',METAL,b=o.f)
            o.block(t*6.51,.882,u*6.51,.648,.041,.648,'ffd697',GLOW,b=o.f)
            o.light(t*6.51,.91,u*6.51,3)
    for j,(h,w,t,col) in enumerate([(.74,8.96,.236,'514541'),(.94,8.37,.269,'837064'),(1.17,7.77,.323,'564941'),(1.828,6.917,1.15,'704939'),(2.44,7.07,.174,'986c4c')]):
        o.block(.0,h,.0,w,t,w,col,METAL if j in (0,3,4)else (0.,.0))
    o.coll_box(0.,0.,8.94,8.94,2.61)
    bake.coll(W2,1.75,10.5)
    for k in range(5):
        t=k/5.*math.tau
        def stem(alt):
            r=.863+1.86*alt**2
            return cos(t+.71*alt)*r,2.42+(6.33+1.8*(k%3)*.5)*alt,sin(t+.71*alt)*r
        for j in range(11):
            a=j/11.;b=(j+1.)/11.
            o.beam(stem(a),stem(b),.21-.09*a,'9f5a39',METAL,n=8)
            if j<4:continue
            x,y,z=stem(a)
            for s in (-1.,1.):
                r=t+s*(pi*.617)
                end=(x+1.084*cos(r),y+1.29,z+1.084*sin(r))
                mid=(x+.64*cos(r),y+.59,z+.64*sin(r))
                shade='bc8151' if j%2 else 'a86843'
                o.beam((x,y,z),mid,.076,shade,METAL,n=6,r2=.26)
                o.beam(mid,end,.26,shade,METAL,n=6,r2=.027)
        o.beam(stem(1.),stem(1.081),.13,'e6ac70',METAL,n=6,r2=.031)
    # Narrow ornamental centrepiece near the crossing. It is decorative and
    # deliberately not connected to the swimming trigger or water collision.
    z0=off(W3,DW,0.,-23.)
    o=Place(bake,z0,DW,1)
    def taper(v):
        return abs(19.4-v)*.153+.943
    pts=[o.pt(s*taper(z),z)for s in (-1,1)for z in (-18.*s,18.*s)]
    g=Polygon(pts)
    apron(o.m,g,-.072,.4,'76665c',METAL,False)
    apron(o.f,g.buffer(-.411),.402,.493,'41686c',GLASS,False)
    for a,b,n,L in pairs(g):bake.wall(a,b,.476)
    for j in range(12):
        z=13.5-j*2.532
        for s in (-1.,1.):
            p=o.pt(s*(taper(z)-.726),z)
            o.f.pole(*p,.49,.079,.122,'c7ac74',METAL,sides=9)
            o.f.pole(*p,.57,.038,.086,'fff3bf',GLOW,sides=9)
        if j%2==1:o.light(.0,.926,z,2)
        if j%3==1:o.block(0.,.587,z,taper(z)*1.51,.18,.244,'b4ac99',METAL,b=o.f)
def shelters(bake):
    # Open shelters on the northern edge, each bay passable from either side.
    for i in (-1,1):
        o=Place(bake,off(W1,DW,i*18.95,-33.16),DW,1)
        access(o,.0,.0,22.83,5.16,.108,1,'a49a87')
        for j in range(-2,3):
            for s in (-1.,1.):
                x=j*5.233;z=s*1.936
                o.block(x,1.897,z,.198,3.709,.213,'cfc6b2',METAL,b=o.m)
                o.block(x,.431,z,.317,.636,.333,'534945',METAL,b=o.f)
                o.block(x,3.28,z,.252,.498,.274,'947657',METAL,b=o.f)
                o.beam((x,2.676,z),(x+(.816 if j<2 else -.816),3.53,z),.056,'5c737a',METAL,o.f)
                bake.coll(o.pt(x,z),.168,3.841)
            o.block(x,3.64,.0,.217,.179,5.246,'586d76',METAL)
            if j<2:
                stand_bench(bake,o.pt(x+2.63,-1.532),DW,.106)
                o.block(x+2.63,3.613,.0,1.736,.062,.191,'f5d19c',GLOW,o.f)
                o.light(x+2.63,3.498,.0,1)
        for s in (-1.,1.):
            o.block(0.,3.691,s*1.966,22.44,.219,.153,'3b5863',METAL)
            o.block(0.,3.752,s*2.7,23.782,.165,.124,'4684a2',METAL)
        o.block(0.,3.869,.0,23.752,.126,5.52,'526d87',METAL)
        for j in range(38):
            x=.619*(j-18.5)
            o.block(x,3.967,.0,.042,.083,5.46,'648cad',METAL,b=o.f)
def tiers(bake,bed):
    # Grass-protected raised planters with a continuous stone seat along their
    # edges. They are approached along openings, never by stepping through.
    shapes=[]
    for i,k in enumerate(bed):
        if k.area<5.5:continue
        c=k.representative_point().coords[0]
        v=mainpart(k.buffer(-.229,quad_segs=2)).simplify(.244)
        if v.is_empty or v.area<3.4:continue
        shapes.append(v)
        m=bake.cell(c,2)[0]
        height=.33 if i%3==0 else .411
        apron(m,v,-.053,height,'b7ac9b',(0.,0.),False)
        lid=mainpart(v.buffer(.073,quad_segs=2))
        apron(m,lid,height,height+.083,'cbc0ae',METAL,False)
        face=mainpart(v.buffer(-.381,quad_segs=2))
        bake.cell(c,2)[1].poly(face,height+.09,'7a9b4c',(3.,.0),3.)
        for a,b,n,L in pairs(v):
            bake.wall(a,b,height+.095,'soft')
            if L>2.73 and i%2:
                m.box(xyz(shift(points(a,b,.5),n,.03),height-.096),min(2.43,L*.516),.044,.069,'f5c983',NIGHT,d=n)
        rng=random.Random(38841+i)
        minx,minz,maxx,maxz=v.bounds
        for z in np.arange(minz,maxz,1.63):
            for x in np.arange(minx,maxx,1.787):
                q=(x+rng.uniform(-.43,.43),z+rng.uniform(-.56,.56))
                if not face.contains(Point(q)):continue
                k0=rng.choice(('flowers','shrub','shrub','groundcover')) if i>7 else 'flowers'
                bake.cell(q,2 if k0=='shrub' else 3).prop(k0,xyz(q,height+.05),rng.random()*math.tau,rng.uniform(.74,1.27))
    return sh.union_all(shapes)
def furnishings(bake,use,road0,bands,walks,w):
    rng=random.Random(6250618)
    avoid=sh.union_all([bands.buffer(.486),quad(W2,DW,22.54,22.54),quad(off(W1,DW,0,-32.),DW,63.,10.),
        quad(off(W3,DW,0.,-21.),DW,16.,40.),quad(E1,DE,22.,202.),quad(E2,DE,14.,151.)])
    sh.prepare(avoid);sh.prepare(use);sh.prepare(road0)
    valid=use.buffer(-1.416,quad_segs=3)
    sh.prepare(valid)
    hold=[];stats=Counter()
    def free(q,r,allow=False):
        p=Point(q)
        if not valid.covers(p) or avoid.contains(p):return False
        if not allow and road0.distance(p)<r+.24:return False
        if any(math.dist(q,a)<r+d for a,d in hold):return False
        hold.append((q,r))
        return True
    def tree(q,scale1,allow=False):
        if not free(q,2.4*scale1,allow):return
        k='willow' if w['water'].distance(Point(q))<17.52 else rng.choice(('plane1','plane2','poplar0','plane1','plane0','poplar1'))
        grp='plane' if 'plane' in k else 'willow' if k=='willow' else 'poplar'
        a=rng.uniform(.0,math.tau);t=rng.choice(['eee0ba','eaebd8','dcdac7','f6ebce','d9e8c6'])
        bake.cell(q,2).prop(k,xyz(q,-.061),a,scale1,t)
        bake.cell(q,1).prop('far_'+grp,xyz(q,-.075),a,scale1,t)
        bake.coll(q,.193*scale1,6.,'tree')
        stats['tree']+=1
        if not allow:return
        m=bake.cell(q,2)[1]
        m.poly(ring(q,1.561),-.026,'a99b84',(1.,.0),3.)
        m.poly(ring(q,1.368),-.022,'7a883c',(3.,.0),2.7)
        for a in np.linspace(0,math.tau,6,endpoint=False):
            b=shift(q,(cos(a),sin(a)),1.032)
            bake.cell(q,3).prop('groundcover',xyz(b,-.052),a,1.14,t)
    def outfit(q,n,mode):
        if free(q,1.17 if mode!='lamp' else .53,True):
            if mode=='lamp':lamp(bake,q,n,-.056,rng.uniform(.94,1.21))
            elif mode=='bench':stand_bench(bake,q,n)
            else:leafpot(bake,q,n)
            stats[mode]+=1
    for s in [-1.,1.]:
        for i in range(19):
            z=34.+i*11.33
            n=right(DW)if s>0 else left(DW)
            x=30.8 if abs(z-144.)<31.5 else 13.72
            tree(off(W1,DW,x*s,z),rng.uniform(.938,1.137),True)
            outfit(off(W1,DW,(x-3.5)*s,z+1.8),n,'lamp' if i%2 else 'bench')
        for i in range(14):
            z=107.+i*10.72
            n=right(DE)if s>0 else left(DE)
            x=30.7 if abs(z-148.)<33. else 12.3
            if z>224:x=38.9
            tree(off(E1,DE,x*s,z),rng.uniform(.96,1.176),True)
            outfit(off(E1,DE,(x-2.68)*s,z+2.73),n,'lamp' if i%2 else 'bench')
        for i in range(6):
            p=off(W1,DW,s*32.26,-21.+i*10.45)
            tree(p,rng.uniform(.96,1.16),True)
        for i in range(6):
            p=off(E1,DE,s*15.61,24.18+i*20.39)
            outfit(p,twod(p,E1),'lamp')
    for pos,r,n in ((E3,39.,22),(E4,28.4,16)):
        for i in range(n):
            a=math.tau*i/n
            p=shift(pos,(sin(a),cos(a)),r)
            outfit(p,twod(p,pos),('lamp','bench','pot','bench')[i%4])
            if i%4 not in (1,2):
                tree(shift(pos,(sin(a),cos(a)),r+5.454),rng.uniform(.91,1.162),True)
    for p in walks:
        for j,t in enumerate(np.arange(12.28,p.length-6.25,24.535)):
            u=point_line(p,t)
            d=dirat(p,t)
            side=left(d) if j%2 else right(d)
            v=shift(u,side,3.56)
            if road0.contains(Point(v)):continue
            outfit(v,rev(side),rng.choice(('lamp','lamp','bench','pot')))
    for z in np.arange(2153.,2612.,7.3):
        for x in np.arange(3870.,4543.,7.31):
            p=(x+rng.uniform(-2.89,2.89),z+rng.uniform(-2.713,2.713))
            if not use.contains(Point(p)) or rng.random()>.588:continue
            tree(p,rng.uniform(.83,1.26))
    for _ in range(4257):
        p=(rng.uniform(3880,4520),rng.uniform(2164,2608))
        if not free(p,.751):continue
        for i in range(3):
            b=(p[0]+rng.uniform(-.624,.64),p[1]+rng.uniform(-.64,.652))
            bake.cell(p,2 if i==0 else 3).prop('shrub' if i==0 else 'groundcover',xyz(b,-.069),rng.random()*math.tau,rng.uniform(.78,1.35))
            stats['shrub']+=1
    return stats
def gardens(bake,w):
    use,road0,walks,beds=design(bake,w)
    plinth(bake);shelters(bake)
    guard=tiers(bake,beds)
    for uid,c,caption,note in [
        ('river_fan',off(E1,DE,0.,64.),'草阶如扇','从路口顺着草阶之间的浅色砖面走，会遇见一个方形广场。再往前，铺地的纹路渐渐变成圆圈。'),
        ('river_circle',off(E3,DE,0.,14.),'水边的同心圆','走到离湖最近的那道圆弧，能看见水边的灯一盏接着一盏。沿着岸上红路走，树影也跟着拐弯。'),
        ('river_wheat',off(W2,DW,0.,8.216),'风过麦穗','穿过树阵，脚下的石板围着一方台座。几枝金色麦穗是为这座游戏里的广场专门设计的。')]:
        assert road0.contains(Point(c)) and guard.distance(Point(c))>2.
        bake.meta['event'].append([uid,*pt(c),caption,note])
    stats=furnishings(bake,use,road0,guard,walks,w)
    report={'source':'E18 00:52 00:54 00:57 01:00','open_ground':round(use.area),'paved':round(road0.area),'walk_m':round(sum(t.length for t in walks)),**stats}
    bake.meta['river_south'].append(report)
    print('E18 south shore',report)
if __name__=='__main__':
    b=Bake('riverspec')
    w=worlddata()
    sports(b,w)
    gardens(b,w)
    b.finish()

