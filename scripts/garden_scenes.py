"""Two made-to-measure game gardens inspired by local public photos.
The photography provides types of plantings and structures. All geometry is
original work, the chosen spots and sizes are hypothetical. No photo textures.
"""
from athletics import *
from garden_layout import FLOWER,ORCHARD_DIR,BREEZE,BREEZE_DIR
import random
SLATE='454f52'
WARMSTONE='d5ccba'
PARCHMENT='ece7cf'
PLASTER='cccabf'
COCOA='806150'
ENAMEL_GREEN='83af45'
SHRUB_COLOUR=['e9ffcb','cbd89c','e0e6b3','adc489']
def radial(axis,t):
    return sin(heading(axis)+t),cos(heading(axis)+t)
def floor_circle(o,r,y,col,k=1):
    pad=Point(o.p).buffer(r,quad_segs=32)
    o.base[1].poly(pad,y,col,(k,.0),3.92)
    o.bake.meta['court_pave'].append([line(pad.exterior,3)])
def stone_ring(o,r,y=.0,width=.129,co='a6a299'):
    arc(o.base[1],o.p,r,width,y,co,count=96)
def garden_tree(bake,q,size,rng,t='plane1',tone='dedbbf',y=-.047,well=False):
    ang=rng.random()*TAU
    family='plane' if t.startswith('plane') else 'poplar' if t.startswith('poplar') else 'willow'
    bake.cell(q,2).prop(t,xyz(q,y),ang,size,tone)
    bake.cell(q,1).prop('far_'+family,xyz(q,y),ang,size,tone)
    bake.coll(q,.184*size,6.02,'tree')
    if well:bake.cell(q,3).prop('treewell',xyz(q,y),ang,1.004)
def ribbon(m,fn,co,tag,face,count=16,parts=5):
    # Double-layer curved, open parametric sheet with edge highlights.
    for j in range(count):
        for k in range(parts):
            p,q,r,s=[fn(u/count,(v/parts)*2.-1.) for u,v in ((j,k),(j+1,k),(j+1,k+1),(j,k+1))]
            n=unit(cross(vec(p,q),vec(p,s)))
            if dot(n,face)<0:n=scale(n,-1.)
            lit=.83+.25*(j+.5)/count
            m.quad(p,q,r,s,n,tint(co,lit),tag)
            m.quad(s,r,q,p,scale(n,-1.),tint(co,.84*lit),tag)
def metal_flower(o):
    """Openwork leaf ribs, turned base, two overlapping corollas."""
    m=o.m
    m.pole(*o.p,-.156,.374,1.598,'827764',CEMENT,24,1.46)
    m.pole(*o.p,.2,.131,1.514,'bfbdb1',CEMENT,24)
    m.pole(*o.p,.331,5.992,.241,'6e962f',METAL,16,.156)
    m.pole(*o.p,6.13,.216,.567,'548836',METAL,12,.84)
    for j in range(4):
        n=radial(o.d,.823+j*1.743)
        sc=[.93,.587,.715,1.03][j]
        def lo(t,v):
            q=off(o.p,n,v*(.033+.49*sin(t*pi)),.08+sc*(1.43*t+.53*sin(t*pi)))
            return xyz(q,.28+4.99*t*sc+.123*sin(t*pi)*v)
        for i in range(18):
            for sign0 in (-1.,1.):
                m.beam(lo(i/18,sign0),lo((i+1)/18,sign0),.069,'7fb340',METAL,6)
            m.beam(lo(i/18,.0),lo((i+1)/18,.0),.035,'60892f',METAL,6)
            if i in (3,5,7,9,11,13):
                for s in (-1,1):
                    m.beam(lo(i/18,0.),lo((i+2)/18,s),.024,'8bb844',METAL,5)
    colors=['ba3440','c74047','d0434a','c63940','d64251','df5c5e','cd424b']
    for tier,count in enumerate((7,6,5)):
        for j,t in enumerate(angles(count)):
            n=radial(o.d,t+tier*.51)
            def petal(f,u):
                depth=(.078+1.93*f+.484*sin(pi*f))*(1.-tier*.25)
                width=(.033+.916*(max(.0,sin(f*pi*.919))**.64))*(1.-tier*.213)
                y=6.284+f*(1.691+.471*tier)+.164*tier+.192*sin(pi*f)-.415*u*u*f+.105*cos(t*5.)*f
                return xyz(off(o.p,n,width*u,depth-.289*u*u*f),y)
            ribbon(m,petal,colors[(j+tier)%len(colors)],METAL,(n[0],-.43,n[1]),10,6)
            for k in range(7):
                a=petal(.992,-1.+2.*k/7);b=petal(.992,-1.+2.*(k+1)/7)
                m.beam(a,b,.029,'f68c83',METAL,5)
    m.sphere(o.at(.0,8.19),.382,.615,.382,'d25a53',METAL,13,7)
    o.bake.coll(o.p,1.475,7.83)
    for j in range(4):
        n=radial(o.d,j*pi*.5+.754)
        p=shift(o.p,n,2.31)
        m.pole(*p,.029,.194,.189,'ced8ba',METAL,10)
        m.pole(*p,.201,.046,.153,'fbdf93',SHINE,10)
        o.bake.meta['light'].append([*pt(p),.56,2])
def petunia(o,p,y,rng,scale0=1.,roses=True):
    ang=rng.random()*TAU
    o.mid.prop('shrub',xyz(p,y),ang,scale0,rng.choice(SHRUB_COLOUR))
    if roses:
        shade=rng.choice(['ffd5d3','f5878a','fcaec9','fff7bf','fc939a'])
        o.near.prop('flowers',xyz(p,y+.513*scale0),ang+1.669,scale0*1.11,shade)
        for j in range(4):
            a=ang+j*1.597
            q=shift(p,(cos(a),sin(a)),.29*scale0)
            co=rng.choice(['b82145','db4a58','ffd3b0','d42635','ce2f4a','fff0d2'])
            o.f.sphere(xyz(q,y+(.723+.133*sin(a))*scale0),.161*scale0,.127*scale0,.167*scale0,co,TEXTILE,5,3)
def sail(g):
    # Four bowed tensile panels with an independent centre mast.
    m=g.f
    pts=[]
    for j in range(4):
        n=radial(g.d,j*TAU/4+.7854)
        p=shift(g.p,n,3.665);pts.append(p)
        m.pole(*p,-.081,4.342,.09,'887762',METAL,8,.056)
        m.pole(*p,-.042,.245,.16,'a69888',CEMENT,8)
        g.bake.coll(p,.14,4.452)
    for i in range(4):
        a=pts[i];b=pts[(i+1)%4]
        m.beam(xyz(a,3.303),xyz(b,3.303),.065,COCOA,METAL,7)
        m.beam(xyz(a,3.349),xyz(g.p,4.69),.066,COCOA,METAL,7)
        def panel(f,u):
            p=mix(g.p,mix(a,b,(u+1.)*.5),.046+.95*f)
            y=4.98-1.578*(f**.5)+.211*f*u*u
            return xyz(p,y)
        ribbon(m,panel,'efe8cc',TEXTILE,UP,8,6)
    m.pole(*g.p,4.69,.429,.186,'d1c7b3',METAL,9,.051)
    m.pole(*g.p,4.047,.533,.047,COCOA,METAL,7)
    m.pole(*g.p,3.852,.28,.233,'ffdd96',SHINE,8)
    g.light(.0,3.769,.0,1)
    for side in (-1,1):
        stand_bench(g.bake,g.pt(.0,side*1.686),g.facing(-side),-.029)
def arbor(g,rng,start,end):
    # A rose tunnel following an arc. Keep both axial walks free.
    m=g.f
    nbay=10
    r=24.55
    def point(v,x):
        n=radial(g.d,start+(end-start)*v)
        a=x*pi/12
        return xyz(shift(g.p,n,r+2.239*cos(a)),2.55+1.361*sin(a))
    for j in range(nbay+1):
        u=j/nbay
        for i in (0,12):
            p=xz(point(u,i))
            m.pole(*p,-.056,2.665,.088,'556a56',METAL,8)
            m.pole(*p,-.084,.289,.14,'bdb7a7',CEMENT,8)
            g.bake.coll(p,.16,2.589)
            for k in range(4):
                petunia(g,shift(p,g.d,.144*cos(i+k)),k*.515,rng,.545)
        for i in range(12):
            m.beam(point(u,i),point(u,i+1),.058,'6c7663',METAL,6)
        if j==nbay:break
        for i in (0,2,4,6,8,10,12):
            a=point(u,i);b=point((j+1)/nbay,i)
            m.beam(a,b,.035,'828672',METAL,6)
            for k in range(3):
                p=mix(a,b,(k+.313)/3)
                if i==6 and j%2==1:continue
                petunia(g,xz(p),p[1]-.211,rng,.699)
        if j%3==1:
            p=point(u,6)
            m.sphere(add(p,(0.,-.303,0.)),.147,.193,.147,'ffc58a',SHINE,8,5)
            g.bake.meta['light'].append([*pt(xz(p)),3.346,2])
def roses(bake):
    rng=random.Random(8524)
    o=Place(bake,FLOWER,ORCHARD_DIR,1)
    floor_circle(o,39.74,-.028,'cabfad')
    floor_circle(o,10.14,-.022,'bcb39d')
    stone_ring(o,10.1,-.014,.284,'846958')
    stone_ring(o,31.1,-.014,.171,'a4785f')
    # Eight individually edged beds. Do not put a tree or plinth on the axes.
    for j,t in enumerate(angles(8)):
        n=radial(o.d,t+.394)
        g=Place(bake,shift(o.p,n,15.5),n,2)
        base=rect(g.p,n,5.9,9.22).buffer(.71,quad_segs=5)
        g.mid[1].poly(base,-.014,'84934b',(3.,0.),4.5)
        for a,b in zip(base.exterior.coords,list(base.exterior.coords)[1:]):
            x=math.dist(a,b)
            g.f.box(xyz(mix(a,b,.5),.097),x+.047,.249,.224,PLASTER,CEMENT,d=right(twod(a,b)))
        for k in range(52):
            p=g.pt(rng.uniform(-3.16,3.15),rng.uniform(-4.81,4.741))
            petunia(g,p,.024,rng,rng.uniform(.87,1.282))
        for s in (-1,1):
            p=g.pt(3.889*s,.106)
            g.mid.prop('planter',xyz(p,-.037),left(n))
            g.bake.coll(p,.373,.649,'soft')
        if j%2:lamp(bake,g.pt(.0,-6.39),rev(n),-.024)
        if j in (1,2,5,6):sail(Place(bake,shift(o.p,n,34.069),rev(n),2))
        for a in np.arange(.0,.51,.151):
            p=shift(o.p,radial(n,a-.23),41.24)
            garden_tree(bake,p,rng.uniform(.873,1.223),rng,y=-.058)
    for i in range(4):
        a=i*1.570796
        arbor(o,rng,a+.187,a+1.381)
        n=radial(o.d,a+.79)
        for r in (31.732,37.5):
            stand_bench(bake,shift(FLOWER,n,r),rev(n),-.029)
        lamp(bake,shift(FLOWER,n,35.2),rev(n),-.027)
    for j,t in enumerate(angles(52)):
        n=radial(o.d,t)
        p=shift(FLOWER,n,3.736+.441*sin(t*7.))
        petunia(o,p,-.031,rng,1.045)
    metal_flower(o)
    for r in (7.194,24.54,31.96):
        bake.meta['park_walk'].append(line(LineString(Point(o.p).buffer(r,quad_segs=36).exterior.coords)))
    bake.meta['garden_special'].append(dict(p=pt(o.p),area='北部花园',basis=['E16'],summary='镂空花枝、双层花冠与花廊、花坛、张拉膜凉棚。仅类型，方位待核。'))


def atrium(g,theta):
    """Limestone gallery with an open grid of paired beams and rafter tails."""
    radius=33.36
    bays=9
    m=g.m
    def radial_pt(q,z=0.,y=0.):
        n=radial(g.d,theta+(q/bays-.5)*.801)
        return xyz(shift(g.p,n,radius+z),y)
    for j in range(bays+1):
        normal=radial(g.d,theta+(j/bays-.5)*.801)
        c=xz(radial_pt(j))
        for s in (-1.,1.):
            p=shift(c,normal,1.575*s)
            g.bake.coll(p,.157,3.68)
            m.box(xyz(p,1.661),.196,3.449,.184,'c4c1b5',CEMENT,d=normal)
            m.box(xyz(p,.172),.328,.455,.334,'81878a',CEMENT,d=normal)
            m.box(xyz(p,3.191),.299,.282,.302,'e3dfd4',CEMENT,d=normal)
            if j==bays:continue
            for dz,dy in [(-.117,3.425),(.117,3.425)]:
                q=radial_pt(j,s*1.575+dz,dy)
                u=radial_pt(j+1,s*1.575+dz,dy)
                m.box(mix(q,u,.5),math.dist(q,u)+.104,.29,.117,'d7d6cd',CEMENT,d=right(twod(xz(q),xz(u))))
        m.box(xyz(c,3.772),.198,.331,4.694,'dfddd2',CEMENT,d=normal)
        if j==bays:break
        for k in range(7):
            t=j+(k+.5)/7
            n=radial(g.d,theta+(t/bays-.5)*.801)
            g.f.box(radial_pt(t,.0,3.833),.094,.216,4.393,'e7e6d9',CEMENT,d=n)
        q=xz(radial_pt(j+.5,1.051))
        n=radial(g.d,theta+((j+.5)/bays-.5)*.801)
        if j%4!=0:stand_bench(g.bake,q,rev(n),-.018)
        if j%2==0:
            bulb=radial_pt(j+.5,.0,3.543)
            m.box(bulb,1.596,.084,.183,'ffe4bb',SHINE,d=n)
            g.bake.meta['light'].append([*pt(xz(bulb)),3.41,1])
def flower_border(o,a,b,inner,outer,rng,palette,canopy=False):
    n=max(5,round((b-a)*outer/1.926))
    ring=[]
    for theta in np.linspace(a,b,n+1):ring.append(shift(o.p,radial(o.d,theta),outer))
    for theta in np.linspace(b,a,n+1):ring.append(shift(o.p,radial(o.d,theta),inner))
    pad=Polygon(ring)
    o.base[1].poly(pad,.114,'627342',(3.,.0),3.2)
    for p,q in zip(ring,ring[1:]+[ring[0]]):
        d=right(twod(p,q))
        m=mix(p,q,.5)
        o.m.box(xyz(m,.087),math.dist(p,q)+.013,.267,.186,'747b77',CEMENT,d=d)
        o.m.box(xyz(m,.222),math.dist(p,q)+.028,.064,.251,'b9b6a9',CEMENT,d=d)
        o.bake.wall(p,q,.184,'soft')
    for j in range(round(pad.area/1.134)):
        angle=rng.uniform(a+.021,b-.024)
        p=shift(o.p,radial(o.d,angle),rng.uniform(inner+.353,outer-.304))
        o.mid.prop('shrub',xyz(p,.104),angle,rng.uniform(.891,1.296),rng.choice(palette))
        if rng.random()<.36:o.near.prop('flowers',xyz(p,.59),angle,.824)
    if canopy:
        for t in (.172,.501,.83):
            n=radial(o.d,a+(b-a)*t)
            p=shift(o.p,n,.5*(outer+inner))
            garden_tree(o.bake,p,rng.uniform(.884,1.223),rng,rng.choice(['plane0','plane1','plane2']),rng.choice(['dcd99b','d5e9b0','becaa9']),.128)
    o.bake.meta['islands'].append([line(pad.exterior),.119])
def white_form(o):
    # Three shallow steps and a planted centre. The white form is an
    # abstract pair of opening leaves, not a scan of the civic sculpture.
    for j in range(3):
        r=11.84-.512*j
        level=.107+.132*j
        o.m.pole(*o.p,-.068,level+.054,r,'b4b2ab',CEMENT,80)
        o.m.pole(*o.p,level-.036,.036,r+.062,'d4d1c7',CEMENT,80)
        for i in range(64):
            n=radial(o.d,TAU*i/64)
            p=shift(o.p,n,r-.303)
            o.bake.meta['steps'].append([*pt(p,3),*pt(n,6),round(pi*r/64+.037,3),.33,round(level,3)])
    o.m.pole(*o.p,.342,.063,10.214,'72914f',CEMENT,80)
    o.m.pole(*o.p,.389,.123,4.193,'c5bfaf',CEMENT,56)
    for w,y,h,col in ((6.324,.609,.262,'434347'),(5.802,1.114,.892,'30363d'),(6.056,1.593,.175,'5d6266'),(5.544,1.713,.093,'898b8a')):
        o.block(.0,y,.0,w,h,w,col,CEMENT)
    o.coll_box(.0,.0,6.347,6.347,2.06)
    rng=random.Random(556)
    for i in range(58):
        t=TAU*i/58
        n=radial(o.d,t);p=shift(o.p,n,10.259)
        # Prevent the player spawning inside the stepped garden.
        o.bake.wall(p,shift(o.p,radial(o.d,t+TAU/58),10.259),.766,'wall')
        for j in range(3):
            q=shift(o.p,n,rng.uniform(4.341,9.87))
            petunia(o,q,.397,rng,rng.uniform(.758,1.865),i%4==1)
        if i%5==2:
            q=shift(o.p,n,8.97)
            o.mid.prop('shrub',xyz(q,.402),t,2.31,'b4b11a')
    for j in range(3):
        n=radial(o.d,TAU*j/3+.2)
        def form(t,u):
            return xyz(off(o.p,n,u*(.233+1.193*sin(pi*t))+.23*sin(t*TAU),t*2.334-.257*u*u+.187*sin(pi*t)),
                      1.791+3.518*t+.522*sin(1.468*pi*t)+u*.538*sin(t*pi))
        ribbon(o.m,form,'f3f2ed',CEMENT,(n[0],-.33,n[1]),18,8)
        for k in range(20):
            for s0 in (-1.,1.):o.m.beam(form(k/20,s0),form((k+1)/20,s0),.055,'e8e6da',CEMENT,8)
        p=shift(o.p,n,3.922)
        o.m.pole(*p,.496,.158,.163,'ffe9ba',SHINE,8)
        o.bake.meta['light'].append([*pt(p),.786,2])
def breeze(bake):
    o=Place(bake,BREEZE,BREEZE_DIR,1)
    rng=random.Random(5819)
    floor_circle(o,46.86,-.027,'c5c4b7')
    floor_circle(o,39.11,-.021,'cfccc0')
    floor_circle(o,14.851,-.016,'c1bbab')
    for r in (13.03,15.39,23.48,30.01,37.4,42.543):
        stone_ring(o,r,-.012,.233 if r>16 else .154,'b3aea2')
    for j,t in enumerate(angles(4)):
        a=t+.154;b=t+pi/2-.161
        n=radial(o.d,t+pi*.25)
        flower_border(o,a,b,15.743,20.624,rng,SHRUB_COLOUR,True)
        atrium(o,t+pi*.25)
        flower_border(o,t+.307,t+1.26,36.45,39.07,rng,['d5d9a1','deb0a5','f9e8cc','f6d599'])
        for s in (-1,1):
            d=radial(o.d,t+pi*.25+s*.475)
            q=shift(o.p,d,32.386)
            lamp(bake,q,d,-.014)
        for v in (t+.175,t+.481,t+.79,t+1.129,t+1.395):
            d=radial(o.d,v)
            stand_bench(bake,shift(o.p,d,41.05),rev(d),-.024)
        for v in (t-.122,t+.122):
            d=radial(o.d,v)
            q=shift(o.p,d,25.839)
            lamp(bake,q,d,-.018)
            for u in (-1.3,1.3):
                leafpot(bake,off(q,d,.0,u),left(d),-.015)
    for i,t in enumerate(angles(28)):
        n=radial(o.d,t+.104)
        q=shift(o.p,n,45.01)
        # The December photo shows yellow London planes. Keep the leafy-season
        # silhouette, reserving warmer colours for the tips of this perimeter.
        garden_tree(bake,q,rng.uniform(1.537,1.996),rng,'plane'+str(i%3),rng.choice(['ffe0a7','ffdf99','efd9a2','ffca71']),-.026,True)
        for r in (47.415,49.778):
            q=shift(o.p,n,r)
            garden_tree(bake,q,rng.uniform(.738,1.21),rng,'poplar'+str(i%2),'ccddaf',-.067)
    white_form(o)
    for r in (13.585,22.1,28.23,42.576):
        bake.meta['park_walk'].append(line(LineString(Point(o.p).buffer(r,quad_segs=36).exterior.coords)))
    bake.meta['garden_special'].append(dict(p=pt(o.p),area='东方大道绿地',basis=['E14','E15'],summary='法桐、树池、弧形浅色廊架、圆台、石座和原创白色小品。位置未核，不认定为清风公园原址。'))

def create(bake,w):
    roses(bake);breeze(bake)
if __name__=='__main__':
    b=Bake('test_garden_design')
    create(b,None)
    b.finish()

