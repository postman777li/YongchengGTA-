"""People's Square. E08 2018 public exterior photos + the Overture
perimeter, street, channel and south facade. Details and levels are visual
estimates. The fountain runs continuously only in the game.
"""
from architecture import *
from streets import dirat,point_line
from shapely.geometry import Polygon,Point,LineString
from collections import defaultdict,Counter
from shapely.strtree import STRtree
import math,random
ORIGIN_SQ=(4054.65,.0)
SOUTH=twod((4029.8,-121.9),(4115.5,-108.3))
SOUTH=right(SOUTH)
MARBLE=(18.,0.);METAL=(1.,0.);VELVET=(8.,0.)
FACADE=[('aa4b33','78362c'),('9d442a','70342b'),('7c3b32','5d312d')]
BLUE='90b7ce'
def at(u,v):return off(ORIGIN_SQ,SOUTH,u,v)
def uv(p):return ((p[0]-ORIGIN_SQ[0])*SOUTH[1]-p[1]*SOUTH[0],(p[0]-ORIGIN_SQ[0])*SOUTH[0]+p[1]*SOUTH[1])
def span(u,v,w,l):
    return Polygon([at(u+i*w/2,v+j*l/2) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]])
def path(arr):return LineString([at(*v) for v in arr])
def route(points,loop=False,iterations=3):
    pts=np.asarray(points,float)
    for i in range(iterations):
        a=pts if loop else pts[:-1];b=np.roll(pts,-1,axis=0) if loop else pts[1:]
        pts=np.stack([a*.75+b*.25,a*.25+b*.75],axis=1).reshape(-1,2)
        if not loop:pts=np.vstack([a[:1],pts,b[-1:]])
    return path([*pts,pts[0]] if loop else pts)
POOLS=[(.0,65.2,3.7,29.),(.0,106.1,3.7,31.6)]
def walks():
    for dx in [-43.38,-18.2,-5.28,5.33,24.4,43.22]:
        yield path([(dx,34.4),(dx,137.43)])
    for z0 in (43.16,84.92,123.88,132.46):
        yield path([(-54.,z0),(54.,z0)])
    for a,b in [((-126.,46.),(-60.,46.)),((66.,52.),(112.,52.)),((68.,46.),(68.,147.)),((-72.,37.),(-72.,143.))]:
        yield path([a,b])
    yield from scenic_paths()
def scenic_paths():
    yield route([(64.,133.),(81.,96.),(103.,74.),(120.,52.),(161.,42.)])
    yield route([(91.,45.),(109.,61.),(141.,79.),(147.,119.),(136.,137.),(93.,155.),(56.,159.),(19.,169.),(14.,191.),(68.,211.),(128.,190.),(152.,156.),(171.,136.)])
    yield route([(99.,64.),(122.,65.),(133.,92.),(130.,112.),(118.,127.),(86.,116.),(75.,87.)],True)
    yield route([(122.,141.),(103.,129.),(92.,107.),(87.,84.),(117.,78.),(135.,101.)])
    yield route([(-220.,39.),(-229.,124.),(-207.,166.),(-215.,213.),(-236.,263.),(-199.,298.),(-71.,303.),(-33.,270.),(-7.,251.)])
    yield route([(-239.,101.),(-220.,178.),(-178.,194.),(-157.,220.),(-149.,274.),(-111.,303.),(-94.,318.)])
    yield route([(-197.,302.),(-187.,248.),(-173.,189.),(-145.,176.),(-115.,185.),(-92.,216.),(-111.,255.),(-135.,269.),(-172.,243.),(-191.,211.),(-228.,221.)])
    yield route([(-102.,303.),(-83.,265.),(-35.,251.),(-53.,213.),(-116.,189.)])
    yield route([(-197.,102.),(-230.,116.),(-231.,153.),(-172.,147.),(-150.,121.)])
    yield route([(-86.,146.),(-61.,111.),(-90.,90.),(-140.,71.),(-153.,48.),(-92.,45.),(-76.,65.),(-82.,98.)])
    yield route([(-121.,45.),(-104.,65.),(-111.,103.),(-98.,119.),(-68.,123.)])

def ornaments(bake):
    # Tall flower lights use two radial crowns, small lights two swept arms.
    for k in (0,1):
        m=bake.key('plaza_crown' if k else 'plaza_pair')[0]
        h=8.616 if k else 5.763
        for y,hei,rad,col,r2 in [(0.,.183,.336,'747671',.325),(.182,.461,.232,'4a5956',.229),(.641,.143,.264,'96774a',.205),(.781,h-.761,.109,'a7b5b0',.069)]:
            m.pole(.0,.0,y,hei,rad,col,METAL,9,r2)
        for y in (.83,1.19,h-.37,h-.29):m.pole(.0,.0,y,.043,.115,'8f845f',METAL,9)
        for y,N,r in ([(h-1.59,8,1.245),(h-.3,6,.981)] if k else [(h-.264,2,1.13)]):
            m.pole(.0,.0,y,.137,.148,'958458',METAL,8,.133)
            for j in range(N):
                t=j*math.tau/N
                d=(math.cos(t),math.sin(t))
                pts=[xyz(shift((.0,.0),d,r*u),y+l)for u,l in ((.0,.0),(.223,.053),(.414,.297),(.77,.647),(1.,.714))]
                tube(m,pts,.039,'778785',METAL,6)
                p=pts[-1]
                m.sphere(p,.211,.094,.207,'6b746f',METAL,8,4)
                m.sphere(add(p,(.0,-.106,.0)),.167,.162,.167,'ffeacb',(3.,2.4),9,5)
                m.pole(p[0],p[2],p[1]-.305,.063,.066,'6d745f',METAL,6)
        m.pole(.0,.0,h-.014,.292,.091,'958862',METAL,7,.024)
    c=bake.key('plaza_seat');m=c[0]
    for x in (-.766,.766):
        m.box((x,.216,.06),.182,.432,.576,'afa99b',MARBLE,shade=True)
        m.box((x,.097,.06),.217,.137,.676,'817e76',MARBLE)
        m.beam((x,.319,-.083),(x,.93,-.336),.032,'696659',METAL,7)
    for j in range(5):m.box((.0,.444,-.18+j*.121),2.14,.071,.113,'84563d',(7.,.0))
    for j in range(3):m.box((.0,.656+j*.109,-.172-j*.047),2.14,.097,.077,'966848',(7.,.0))
    m=bake.key('plaza_grey')[0]
    for s in (-1,1):
        m.pole(s*.207,0.,.073,.787,.226,'465555' if s<0 else '647873',METAL,10)
        m.pole(s*.207,0.,.722,.143,.233,'2f3c3a',METAL,10)
        m.box((s*.207,.452,.204),.182,.194,.016,'c7d0cc',MARBLE)
    m.box((.0,.91,.0),.973,.094,.539,'596964',METAL)
    m.box((.0,.046,.0),.942,.104,.486,'7e8380',MARBLE)
    m=bake.key('plaza_handrail')[0]
    m.box((.0,.096,.0),2.105,.191,.293,'9e9c88',MARBLE)
    m.box((.0,.942,.0),2.127,.082,.108,'936347',(7.,.0))
    m.box((.0,.839,.0),2.127,.052,.057,'575d59',METAL)
    for y in (.381,.532,.693):m.box((.0,y,.0),2.12,.021,.024,'696d67',METAL)
    m.box((-.981,.551,.0),.089,.775,.089,'484f48',METAL)

def jets(bake):
    for index,top in enumerate([.851,1.366,1.925,2.699]):
        rng=random.Random(80991+index)
        c=bake.key('spray'+str(index));m=c[0]
        # Static brass jet assembly, patterned toe lighting, churn throat.
        for y,h,r,col,t in [(.026,.097,.356,'687672',METAL),(.116,.071,.141,'74716d',METAL),(.181,.026,.087,'ac864a',METAL),(.211,.021,.049,'5d5751',METAL)]:
            m.pole(.0,.0,y,h,r,col,t,9)
        for j in range(5):
            t=j*math.tau/5
            m.pole(.227*math.cos(t),.227*math.sin(t),.123,.031,.064,'e4f6f9' if index%2 else 'ffe0aa',(3.,1.8),7)
        # Static profile for Cycles. GPU version also integrates falling spray
        # along short ballistic arcs in the local vertex function.
        n=7
        tag=(22.,float(index))
        for level in range(n):
            a,b=level/n,(level+1)/n
            radius=lambda q:.032+.008*math.sin(q*4.)+.041*q**3
            mid=lambda q:(.019*math.sin(q*2.13),.196+q*top,.027*math.sin(q*2.41))
            m.beam(mid(a),mid(b),radius(a),'c2e6f0',tag,7,radius(b),False,True)
        for i in range(64):
            phase=(i+.13+rng.random()*.66)/64.
            heading=math.tau*phase*29.7+index
            r=.087+.61*phase
            ht=.213+4*top*phase*(1.-phase)
            t=(22.,10.+index+phase)
            scale0=rng.uniform(.011,.029)
            m.sphere((math.cos(heading)*r,ht,math.sin(heading)*r),scale0,scale0*1.88,scale0,'d0f1fc',t,4,3)
        for i in range(31):
            tg=i*.803
            r=rng.uniform(.299,.857)
            m.sphere((r*math.cos(tg),.107+rng.random()*.042,r*math.sin(tg)),.151,.022,.062,'95bcc4',(22.,6.+rng.random()),5,3)
def assets(bake):
    ornaments(bake)
    jets(bake)
def fountain(bake,g):
    for u,v,w,l in POOLS:
        a=Place(bake,at(u,v),SOUTH,6)
        a.slab(0.,-.012,.0,w+.51,l+.51,'584e44',1,1.44)
        a.block(.0,.004,.0,w+.035,.137,l+.035,'343c39',MARBLE)
        a.base[4].rect(a.p,SOUTH,w-.122,l-.125,.123,'85b1bb',(2.,.0),quad_uv(w/1.23,l/1.23))
        for s in (-1.,1.):
            a.block(s*w*.5,.073,0,.242,.231,l+.173,'676960',MARBLE)
            a.block(s*w*.5,.199,0,.306,.057,l+.311,'9c9e8e',METAL)
            a.block(.0,.073,l*s*.5,w-.095,.231,.235,'60655b',MARBLE)
            a.block(.0,.199,l*s*.5,w+.045,.057,.309,'a09b89',METAL)
            for j in range(21):a.block(s*w*.5,.23,(j-10)*l/21,.302,.009,.016,'51514e',b=a.detail)
        a.coll_box(.0,.0,w+.264,l+.249,.25,'rail')
        for j in range(-3,4):
            code=[3,1,2,0][abs(j)]
            a.prop('spray'+str(code),.0,j*l/7.,.0,rank=2)
            if abs(j)==1:a.light(.0,.52,j*l/7.,1)
        for end in (-1.,1.):
            a.block(1.424*end,.073,.0,.04,.04,l-.13,'89918b',b=a.f)
        # Thin frame around each pool in the broad plaza paving.
        for sign0 in (-1,1):
            a.slab(sign0*(w*.5+.553),.006,.0,.155,l+1.23,'887260',1,1.08)
            a.slab(.0,.005,sign0*(l*.5+.534),w+1.122,.126,'877864',1,1.08)
    g.slab(.0,.012,85.03,16.5,8.04,'686d69',1,2.02)
    for x in (-8.2,-6.86,6.86,8.2):g.slab(x,.023,85.03,.056,8.12,'b9af8e',1,2.8)
    for z in (81.07,81.42,88.7,89.03):g.slab(.0,.024,z,16.5,.054,'beb293',1,2.8)


def swept_steps(bake,g):
    # Follow the southern fan of steps. The inside remains the plaza's
    # walking plane. Each arc has an independent step height and tread.
    basez=105.2
    n_segments=48
    for step in range(5):
        r=48.4+step*1.31
        h=.115+step*.14
        for seg in range(n_segments):
            angle=(seg+.5-n_segments*.5)*2.16/n_segments
            norm=(SOUTH[0]*cos(angle)+SOUTH[1]*sin(angle),SOUTH[1]*cos(angle)-SOUTH[0]*sin(angle))
            p=shift(at(0.,basez),norm,r)
            o=Place(bake,p,norm,6)
            sector=2*(r+.65)*math.tan(1.08/n_segments)
            nave=abs(angle)<.089 or .66<abs(angle)<.75
            col='b8b6a9' if nave else 'c9c6b6' if step%2 else 'cbcabc'
            # Wedges share the exact boundary angle. Rectangles underneath
            # are only for height queries, never for visible corner geometry.
            a=math.tan(1.08/n_segments)
            pts=[o.pt(s*(r+u)*a,u)for s,u in [(-1,-.655),(-1,.655),(1,.655),(1,-.655)]]
            m=o.base[1]
            m.quad(*[xyz(q,h)for q in pts],UP,col,(1.,0.),quad_uv(.42,sector/2.8))
            m.quad(xyz(pts[0],h),xyz(pts[3],h),xyz(pts[3],h-.149),xyz(pts[0],h-.149),(-norm[0],.0,-norm[1]),'847a6a',(4.,0.))
            for ii in ([0] if seg==0 else [2] if seg==n_segments-1 else [])+([1] if step==4 else []):
                p1,p2=pts[ii],pts[ii+1];out=left(twod(p2,p1))
                m.quad(xyz(p1,h),xyz(p2,h),xyz(p2,-.118),xyz(p1,-.118),(out[0],.0,out[1]),'aa9f8e',(4.,0.))
            o.block(.0,h-.011,-.622,sector-.058,.038,.081,'e0dcd1',MARBLE,b=o.f)
            if step in (0,2,4) and seg%3==0:o.block(.0,h-.088,-.664,sector*.52,.027,.017,'fce7bb',(3.,.88),b=o.f)
            bake.meta['steps'].append([*pt(p,3),*pt(norm,6),sector*.51,.692,round(h,3)])
            if step==4:bake.wall(pts[1],pts[2],h,'rail')
    # Frame a low, dark platform with rose-coloured stone blades.
    g.step(.0,143.04,43.85,8.03,.364,c='a49b8f')
    for j in range(3):
        g.step(.0,137.92+j*.417,45.08-j*.32,.426,.049+.109*j,c='b7b19e')
    for k in range(-10,11):
        g.block(k*1.989,.366,143.05,.031,.014,8.02,'706c63',b=g.f)
    for side in (-1.,1.):
        for i in range(6):
            u=side*(5.55+i*1.757)
            h=5.775-.155*i
            z=143.624+i*.046
            t,r=FACADE[i%len(FACADE)]
            g.block(u,h*.5+.374,z,1.675,h,1.43,t,MARBLE)
            for k in range(1,5):g.block(u,h*k/5.+.366,z-.717,1.647,.042,.042,r,MARBLE,b=g.f)
            g.block(u,h+.369,z,1.776,.129,1.56,'b87458',MARBLE)
            g.block(u,1.04,z-.726,1.31,.969,.036,'a95c44',MARBLE,b=g.f)
            g.block(u,.47,z-1.16,1.038,.151,.237,'716654',METAL,b=g.f)
            g.block(u,.553,z-1.16,.923,.055,.213,'ffda99',LAMP,b=g.f)
            if i==2:g.light(u,1.5,z-1.446,3)
        g.coll_box(side*9.949,143.73,10.53,1.78,6.19)
    # Simplified dark back wall. No slogans or old event posters copied.
    g.block(0.,2.608,144.272,10.13,4.5,1.1,'655447',MARBLE)
    g.block(0.,2.601,143.697,9.766,4.12,.084,'882f26',MARBLE)
    g.block(0.,4.955,144.25,10.673,.253,1.284,'a3664d',MARBLE)
    g.board(182,.0,2.751,143.637,7.442,1.309,-1,.54)
    g.coll_box(.0,144.282,10.17,1.21,4.93)

def layout(w):
    space=PLAZA.buffer(-.31).difference(w['water'].buffer(.35)).difference(w['surface']['bed'].buffer(.162))

    # Do not turn the photographed curved walkway into an unverified
    # elevated road. It follows the channel at the public park surface.
    wat=w['water']
    inner=span(.0,85.35,118.7,112.7)
    fan=Point(at(.0,105.2)).buffer(59.35,quad_segs=52).intersection(span(.0,155.68,126.31,58.7))
    palette=sh.union_all([inner,fan])
    banks=wat.buffer(10.438).intersection(space)
    alleys=[span(.0,30.,66.,31.),span(0.,80.21,152.,7.41),span(.0,165.32,178.,5.5),span(68.,94.1,6.6,133.71),span(-72.,95.,7.92,140.44)]
    alleys.extend(path0.buffer([2.58,2.14,1.774][i%3],quad_segs=5) for i,path0 in enumerate(scenic_paths()))
    alleys.extend([Point(at(-114.,211.)).buffer(19.3,quad_segs=22),Point(at(-209.,145.)).buffer(23.67,quad_segs=24),Point(at(112.,86.)).buffer(12.71,quad_segs=16),Point(at(-115.,86.)).buffer(11.83,quad_segs=18)])
    # Retain two six-metre-wide approaches to the two pedestrian crossings.
    for a,b in bridges():
        direction=twod(a,b)
        alleys.append(LineString([shift(a,direction,-26.),shift(b,direction,24.)]).buffer(4.7))
    paths=sh.union_all([*alleys,banks,palette]).intersection(space).buffer(.0)
    gardens=space.difference(paths)
    plaza=palette.intersection(space)
    return space,gardens,banks,plaza,paths

def pedestrian_links():
    return sh.union_all([LineString([a,b]).buffer(2.095,cap_style='flat') for a,b in bridges()])

def landscape(bake,w,g):
    space,gardens,banks,plaza,paths=layout(w)
    wat=w['water']
    ground=g.base[1]
    ground.poly(paths,-.039,'baafa1',(1.,0.),3.23)
    ground.poly(paths.buffer(-.218,quad_segs=2).difference(paths.buffer(-.492,quad_segs=2)),-.031,'746957',(4.,.0),3.15)
    ground.poly(gardens,-.041,'92a062',(3.,.0),4.27)
    ground.poly(gardens.difference(gardens.buffer(-.616,quad_segs=2)),-.032,'a49c85',(1.,.0),3.3)
    ground.poly(banks,-.025,'cdc6b4',(1.,0.),3.19)
    ground.poly(wat.buffer(4.05).difference(wat.buffer(3.68)).intersection(space),-.021,'8d7660',(1.,0.),3.16)
    ground.poly(plaza,-.018,'c7c2b4',(1.,.0),3.22)
    # Broad grid of dark joints and paired light strips.
    for i in range(-7,8):
        x=7.7*i
        for k in (-1.,1.):
            g.slab(x+.147*k,-.009,85.01,.076,109.42,'979182',1,2.27)
        g.slab(x,-.007,85.01,.243,109.42,'928a7d',1,2.34)
    for j in range(-7,8):
        v=85.11+7.674*j
        g.slab(.0,-.003,v,117.67,.296,'888477',1,2.14)
        for i in range(-7,8):
            g.slab(i*7.7,.001,v,.731,.731,'827464',1,1.41)
            g.slab(i*7.7,.004,v,.466,.466,'b4ad9b',1,1.41)
    for cx,cz,r in [(-114.,211.,18.57),(-209.,145.,22.76),(112.,86.,12.24),(-115.,86.,11.26)]:
        for j in range(6):
            outer=Point(at(cx,cz)).buffer(r-j*1.56,quad_segs=24)
            ring0=outer.difference(outer.buffer(-.51,quad_segs=2)).intersection(space)
            ground.poly(ring0,-.012,'996545' if j%2 else 'e7d7be',(1.,.0),3.4)
        for j in range(8):
            angle=j*math.pi*.25
            d=math.sin(angle),math.cos(angle);p=shift(at(cx,cz),d,r*.7)
            ground.rect(p,d,.36,r*.43,-.009,'9e8972',(1.,.0),quad_uv(.14,r*.14))
    return space,gardens,banks,plaza,paths
def bridges():
    # Short spans over the line-water surrogate. Not evidence of the
    # current bridge form. Width shared by the physical and visual models.
    return [((3884.,103.),(3917.,83.)),((3988.,228.),(4011.,203.))]
def park_bridge(bake,left0,right0):
    d0=twod(left0,right0)
    bridge=Place(bake,mix(left0,right0,.5),d0,2)
    length=math.dist(left0,right0)
    bridge.step(.0,.0,5.264,length,.167,c='b6b1a4')
    bridge.slab(0.,.175,.0,4.721,length,'967452',8,2.33)
    for s in (-1.,1.):
        rail(bake,bridge.pt(s*2.369,-length*.498),bridge.pt(s*2.369,length*.498),'plaza_handrail',2.1,.165)
        bridge.block(s*2.526,-.253,.0,.16,.616,length,'7e4e3a',MARBLE)
        for tt in (-.464,-.381,-.284,.281,.376,.466):
            bridge.block(s*2.543,1.699,tt*length,.211,3.646,.213,'7e3426',MARBLE)
        bridge.block(s*2.543,3.473,0.,.328,.272,length-.74,'aa4d33',MARBLE)
    for j in range(16):
        bridge.block(.0,3.54,(j-7.5)*length/16.,5.526,.16,.153,'864132',MARBLE)
        if j%3==1:
            bridge.block(0.,3.44,(j-7.5)*length/16.,1.46,.076,.144,'f8d4ad',LAMP)
    for z0 in (-.29,.0,.29):bridge.light(.0,2.926,z0*length,1)


def greenery(bake,w,g,garden,banks,inner,space):
    rng=random.Random(31907)
    water=w['water']
    keep=defaultdict(list)
    for a in (space,inner,garden,banks):sh.prepare(a)
    boundary=garden.boundary
    tree_count=0;lamp_count=0;seat_count=0
    def occupy(p,r):
        key=(math.floor(p[0]/8.),math.floor(p[1]/8.))
        keep[key].append((p,r))
    def ok(p,r=.44,plant=False):
        kx,kz=math.floor(p[0]/8.),math.floor(p[1]/8.)
        if not space.contains(Point(p)):return False
        if plant and not garden.contains(Point(p)):return False
        if plant and boundary.distance(Point(p))<min(1.8,.48*r):return False
        for j in range(kx-1,kx+2):
            for k in range(kz-1,kz+2):
                if any(math.dist(p,s)<r+t for s,t in keep[j,k]):return False
        occupy(p,r)
        return True
    def tree(p,k=None,s=1.):
        nonlocal tree_count
        tree_count+=1
        x,y=uv(p)
        if not k:
            k='willow' if water.distance(Point(p))<17. else rng.choice(('plane0','plane1','plane2','plane1','poplar0','poplar1'))
        tint0=rng.choice(('f1ebd2','f8f1d4','eceacc','ccd6bf','f0ead1','f7f5d8'))
        bake.cell(p,2).prop(k,xyz(p,-.046),rng.uniform(0.,math.tau),s,tint0)
        bake.cell(p,1).prop('far_poplar' if k.startswith('poplar') else 'far_willow' if k=='willow' else 'far_plane',xyz(p,-.08),rng.uniform(0.,math.tau),s*1.007,tint0)
        bake.coll(p,.21*s,5.76,'tree')
    def light(p,n,big=False):
        nonlocal lamp_count
        lamp_count+=1
        bake.cell(p,2).prop('plaza_crown' if big else 'plaza_pair',xyz(p,-.031),n)
        bake.coll(p,.227,8.9 if big else 5.97)
        bake.meta['light'].append([*pt(p),7.68 if big else 5.55,0])
    def seat(p,n,bin0=False):
        nonlocal seat_count
        seat_count+=1
        bake.cell(p,2).prop('plaza_grey' if bin0 else 'plaza_seat',xyz(p,-.026),n)
        half=.457 if bin0 else 1.015
        bake.wall(off(p,n,-half),off(p,n,half),.964,'solid')
    # Small planters set into the photographed grid, spaced to avoid
    # interrupting people crossing the plaza or blocking the entrance.
    for s in (-1,1):
        facing=left(SOUTH) if s<0 else right(SOUTH)
        for iz in range(-3,4):
            z=85.05+iz*15.35
            for rank,x in enumerate([30.8,52.916]):
                x*=s
                a=Place(bake,at(x,z),SOUTH,6)
                if rank==0:
                    a.block(0.,.143,0.,7.91,.426,3.05,'a59883',MARBLE)
                    a.block(0.,.372,0.,8.185,.138,3.312,'d2caba',MARBLE)
                    a.slab(.0,.449,.0,7.73,2.95,'7f7148',3,3.11)
                    a.coll_box(.0,.0,8.19,3.24,.5,'soft')
                    for j in range(9):
                        p=a.pt((j-4)*.821)
                        a.prop('shrub',(j-4)*.82,0.,.428,.615,col='dbd9aa' if j%4 else 'd6b692')
                        for t in (-1,1):a.prop('flowers',(j-4)*.821,t*.874,.414,.85,col='fff8df' if s<0 else 'fcdd72',rank=3)
                    if iz%2:
                        seat(a.pt(.0,-2.244),rev(SOUTH))
                        seat(a.pt(.0,2.244),SOUTH)
                else:
                    # Paired rows of trees in raised rectangular wells.
                    for xx in (-2.631,2.631):
                        loc=a.pt(xx)
                        a.block(xx,.119,.0,3.154,.347,3.317,'9c978b',MARBLE)
                        a.block(xx,.299,.0,3.287,.094,3.467,'c5c2b2',MARBLE)
                        a.slab(xx,.35,.0,2.92,3.138,'5e7741',3)
                        a.coll_box(xx,.0,3.228,3.357,.36,'soft')
                        tree(loc,'plane'+str((iz+3)%3),rng.uniform(.939,1.101))
                        occupy(loc,2.8)
                        for q in range(6):
                            angle=math.tau*q/6.
                            a.prop('shrub',xx+cos(angle),sin(angle),.331,.551,col='e5e1ba')
                if rank==1 and iz%2==0:
                    l=a.pt(-s*5.43,-4.93 if iz<3 else 4.93)
                    light(l,SOUTH,True);occupy(l,.457)
                    seat(a.pt(-s*5.274,1.803),facing)
                    seat(a.pt(-s*5.3,-.264),facing,True)
            if iz in (-3,0,3):
                p=at(s*22.8,z)
                light(p,SOUTH)
                occupy(p,.567)
        for u in (8.,16.,24.,32.):
            p=at(s*u,35.4)
            if not ok(p,.77):continue
            g.prop('planter',s*u,35.4,-.029,1.31)
            bake.cell(p,3).prop('flowers',xyz(p,.662),SOUTH,1.238,'ffd368')
            bake.coll(p,.688,.842,'soft')
        for u,v in [(20.,145.),(27.,145.),(39.,141.),(58.,140.)]:
            p=at(s*u,v)
            if ok(p,.641) and u>21.:light(p,SOUTH)
    # Narrow perimeter groves and forest on the old channel. Scatter in
    # park space only after subtracting paths, bridge ramps and lawns.
    for x in [-247.,-211.,-143.,-83.5,-77.1,-66.4,-61.7,62.18,73.75,79.8,151.,162.]:
        for j in range(0,40):
            z=37.44+7.57*j
            p=at(x,z)
            if ok(p,2.72,True):tree(p,'plane'+str(j%3),rng.uniform(.862,1.196))
    for x in range(-238,168,8):
        for z in [30.,37.,311.]:
            q=at(x,z)
            if ok(q,3.09,True):tree(q,s=rng.uniform(.913,1.173))
    for i in range(3725):
        x=rng.uniform(-258.,177.);z=rng.uniform(23.,331.)
        q=at(x,z)
        if not ok(q,rng.uniform(2.38,3.87),True):continue
        if -225.<x<-160. and 231.<z<276. and rng.random()<.74:continue
        tree(q,s=rng.uniform(.781,1.242))
        for j in range(3 if rng.random()<.76 else 6):
            u=rng.uniform(.98,2.38)
            a=rng.uniform(.0,math.tau)
            p=shift(q,(cos(a),sin(a)),u)
            if not garden.contains(Point(p)):continue
            prop='groundcover' if i%3==0 else 'shrub' if i%5 else 'flowers'
            bake.cell(p,3).prop(prop,xyz(p,-.054),a,rng.uniform(.68,1.197),'f0e3bc' if i%3 else 'cce4af')
    for b in parts(garden):
        if b.area<78.:continue
        perimeter=LineString(b.exterior.coords)
        for j,d in enumerate(np.arange(1.994,perimeter.length-3.84,4.533)):
            p=point_line(perimeter,d)
            n=right(dirat(perimeter,d))
            if garden.contains(Point(shift(p,n,.52))):n=rev(n)
            u,v=uv(p)
            if abs(u)<60. and v<167.:continue
            if water.distance(Point(p))<3.92 or not ok(p,1.394):continue
            if j%7==0:light(p,n)
            elif j%6==1:seat(shift(p,n,.256),n)
            elif j%9==3:seat(shift(p,n,.106),n,True)
            else:
                for i in range(4):
                    q=off(p,n,(i-1.5)*.897,-.251)
                    bake.cell(q,3).prop('flowers' if i%3 else 'groundcover',xyz(q,-.056),n,1.048,'f1eabc')
    # Low handrail on waterside promenades. The breaks line up with both
    # crossing ramps. Never block the bridge with a continuous rail run.
    bridge_lines=[LineString(s)for s in bridges()]
    entrances=sh.union_all([p.buffer(3.33)for p in bridge_lines])
    for strip in parts(water.buffer(1.073,quad_segs=6).boundary.intersection(space).difference(entrances),'LineString'):
        xy=list(strip.coords)
        for p,q in zip(xy,xy[1:]):
            if math.dist(p,q)>1.4:rail(bake,p,q,'plaza_handrail',2.1,-.034)
    print('E08 2018 plaza',tree_count,'trees',lamp_count,'lamps',seat_count,'furniture',round(inner.area),round(garden.area),flush=True)
def plaza(bake,w):
    g=Place(bake,at(.0,85.2),SOUTH,6)
    # The sub-mesh stays with the centre cell while local UVs are measured
    # from the road's southern carriageway, on the administrative axis.
    g.p=ORIGIN_SQ
    space,garden,banks,inner,paths=landscape(bake,w,g)
    swept_steps(bake,g)
    fountain(bake,g)
    greenery(bake,w,g,garden,banks,inner,space)
    for a,b in bridges():park_bridge(bake,a,b)
    logo=Place(bake,at(41.79,29.88),rev(SOUTH),6)
    logo.block(.0,.24,.0,11.015,.69,1.7,'847967',MARBLE)
    logo.block(.0,1.26,.0,10.66,1.51,1.46,'b49981',MARBLE)
    logo.board(182,.0,1.27,.749,6.721,1.27,1,1.)
    logo.coll_box(.0,.0,11.03,1.79,2.046)
    logo.light(.0,.6,1.526,2)
    for j in range(15):
        logo.prop('flowers',(j-7)*.715,1.426,-.043,.838,rank=3)
    bake.meta['event'].append(['square',*pt(at(7.59,85.08)),'人民广场','两段喷泉之间是方格铺地，往南走是弧形看台。西边的小路通向雪枫沟。'])

