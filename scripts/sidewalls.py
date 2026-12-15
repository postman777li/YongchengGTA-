"""Additional street-facing gable treatments on exposed, undecorated walls.

These are inferred motifs, not photographic identifications. Ground objects
remain inside the existing building collision margin. Recesses are shallow
meshwork; the window glass and curtains behind are part of the wall shader.
"""
import math,random
from mesh import *
from shapely.geometry import Point
from sculpt import tube
METAL=(1.,0.);CONCRETE=(18.,.0);GLASS=(2.,0.)
CORNERS={'46975d4b':1,'86ae4f80':1,'76b4b023':3,'a15e734a':1,'688b9d5b':2}

def assets(bake):
    m=bake.key('drain_drop')[0]
    # A standard storey-high vertical section. Collars sit at the joints.
    m.pole(.0,.109,.0,3.205,.053,'e0ddce',METAL,8,cap=False)
    m.pole(.0,.109,2.939,.134,.066,'c6c5b9',METAL,8)
    m.pole(.0,.109,.37,.042,.063,'686862',METAL,8)
    m.box((.0,.393,.044),.215,.061,.073,'72716a',METAL)
    for s in [-1,1]:m.box((s*.089,.393,.086),.018,.021,.011,'484844')
    m=bake.key('drain_knee')[0]
    tube(m,[(.0,.275,.109),(.0,.206,.109),(.0,.156,.144),(.0,.115,.202),(.0,.104,.258)],.059,'b2b1a7',METAL,8)
    m.beam((.0,.104,.245),(.0,.104,.27),.066,'878d84',METAL,8)
    m.beam((.0,.104,.269),(.0,.104,.272),.048,'22292a',sides=8)
    m=bake.key('signal_box')[0]
    m.box((.0,.0,.083),.351,.437,.132,'8b989e',METAL)
    m.box((.0,-.005,.152),.324,.411,.023,'b8bcb5',METAL)
    m.box((.0,.226,.099),.384,.044,.218,'818c8f',METAL)
    m.box((-.121,.0,.176),.019,.091,.024,'4e5d63',METAL)
    m.box((.005,.11,.171),.21,.083,.009,'326e98')
    m.box((.0,.11,.177),.163,.022,.007,'d1dfdf')
    for i in range(3):m.box((.0,-.085-.027*i,.17),.165,.011,.014,'69777c',METAL)
    for i in range(4):
        x=i*.057-.082
        tube(m,[(x,-.197,.082),(x,-.265-.03*i,.078),(x-.112,-.306-i*.029,.051),(-.236+i*.017,-.405,.034),(-.236+i*.017,-.784,.034)],.009,'302f2d',sides=4)
    # Upper half of the wall, turned bracket and looped cable with a porcelain spacer.
    m=bake.key('wall_hank')[0]
    m.box((.0,.0,.062),.166,.171,.114,'625852',METAL)
    m.beam((.0,.0,.108),(.0,.0,.268),.019,'78766e',METAL,6)
    for i in range(2):m.beam((.0,.0,.185+.04*i),(.0,.0,.208+.04*i),.053,'c4d3cd',METAL,8)
    for i in range(3):
        r=.157+i*.012
        circum=[(r*cos(t*math.tau/16.),r*sin(t*math.tau/16.)-.172,.12+i*.017) for t in range(17)]
        tube(m,circum,.011,'292929',sides=4)
    m=bake.key('stone_reveal')[0]
    # Whitewash returns extend either side of the procedural window.
    for s in (-1,1):
        m.box((s*1.009,.015,.022),.071,2.033,.071,'b7b5ae',CONCRETE,bottom=False)
        m.box((s*.966,.0,.047),.024,1.94,.019,'999a91',METAL,bottom=False)
    m.box((.0,1.012,.047),2.176,.106,.138,'cdcabe',CONCRETE)
    m.box((.0,-1.007,.068),2.159,.107,.244,'aaa79f',CONCRETE)
    m.box((.0,-1.066,.066),2.064,.052,.118,'706d66',CONCRETE,bottom=False)
    m=bake.key('window_cage')[0]
    for v in (-1.,1.):
        m.box((v*.984,.0,.073),.038,2.013,.039,'707b7d',METAL)
        m.box((.0,v*.977,.104),2.014,.042,.056,'707674',METAL)
        m.box((.0,v*.449,.127),2.009,.021,.022,'8b9896',METAL)
    for i in range(-7,8):m.box((i*.129,.0,.107),.018,1.944,.018,'a0a8a7',METAL,bottom=False)
    m=bake.key('airloop')[0]
    tube(m,[(.0,.0,.002),(.0,-.033,.136),(.126,-.182,.109),(.122,-.423,.092),(.052,-.482,.068),(-.238,-.493,.041),(-.293,-.52,.022),(-.293,-.583,.018)],.027,'b2ab95',sides=6)
    m.beam((-.293,-.583,.018),(-.293,-.583,-.021),.063,'817e77',sides=7)
    m=bake.key('wall_vent')[0]
    m.box((.0,.0,.013),.541,.31,.05,'a9aaa2',CONCRETE)
    m.box((.0,.0,.045),.49,.253,.024,'373f42')
    for i in range(-2,3):m.box((.0,i*.051,.058),.486,.016,.054,'999d93',METAL,bottom=False)
    m=bake.key('rail_dryer')[0]
    for s in (-1.,1.):
        m.beam((s*.846,.0,.012),(s*.846,.0,.612),.021,'bec4c1',METAL,6)
        m.beam((s*.846,-.285,.012),(s*.846,.0,.422),.016,'8a9695',METAL,5)
    for k in range(3):m.beam((-1.026,.0,.53-.187*k),(1.026,.0,.53-.187*k),.015,'b9b8ae',METAL,6)

def exposed(test,b,edge,c,m,unit,entered):
    score,p,n,length,bays,w,shop,gap,face=edge
    ident=b['id'];key=ident[:8];g=b['g'];west=b['zone']=='W'
    if shop or b['h']<3.24 or length<3.64 or b['kind'] not in ('west','east','flat'):return
    hero=key in CORNERS
    if not hero and (gap>63 or b['floors']>9 or b['kind']=='flat' and not west or length>40):return
    if not hero and b['zone']=='E' and gap>14.3:return
    if not hero and b['zone']=='W' and not b['front'] and gap>25.8:return
    seed=stable_seed(ident+'g%03d'%round((math.atan2(n[0],n[1])+math.pi)*89))
    rng=random.Random(seed)
    if not hero and rng.random()>(.81 if west else .457):return
    if not test.exterior(p,n,.64,min(2.1,length-.13)):return
    def point(dx,dz,y):return xyz(off(p,n,dx,dz),y)
    def clear(dx,w0=.41,l=.352):
        return test.exterior(off(p,n,dx),n,l,w0)
    floors=b['floors'];h=b['h'];width=min(w*.593 if b['kind']=='west' else w*.66,3.)
    level=.1*unit-.32
    # The short side of a row often has a darker waterproof lower wall.
    trim=rng.choice(['b4b4a9','9d9b91','b1ac9f','b5ab98','9d9e99','a89d87'])
    base=rng.choice(['6c7169','767772','6b6d6b','949282','8d857a'])
    y0=.387+rng.uniform(-.085,.128)
    if not entered:
        m[0].box(point(0,.007,y0*.46),length-.047,y0+.095,.045,base,CONCRETE,d=n,bottom=False)
        m[0].box(point(0,.014,y0+.051),length-.017,.076,.088,trim,CONCRETE,d=n)
    if h>5.6 and (hero or rng.random()<.52):
        m[0].box(point(.0,.057,unit+level-.037),length-.012,.107,.155,trim,CONCRETE,d=n)
    if not b['roof'] and h>5.5:
        m[0].box(point(0,.05,h-.176),length-.023,.152,.261,trim,CONCRETE,d=n)
    sgn=rng.choice([-1,1])
    px=sgn*(length*.5-.235)
    if not clear(px):sgn=-sgn;px=-px
    if clear(px):
        for k in range(floors):
            c.prop('drain_drop',point(px,.0,.229+k*(h-.316)/floors),n,(1.,(h-.316)/floors/3.205,1.))
        c.prop('drain_knee',point(px,.0,.015),n)
        m[0].box(point(px,.041,h-.208),.228,.213,.239,'969b94',METAL,d=n)
    if bays>1 and floors>=2 and (hero or rng.random()<.52):
        z0=min(h-.3,unit+.31)
        q=-sgn*(length*.5-min(1.,w*.3))
        if clear(q):
            c.prop('wall_hank',point(q,.0,z0),n,.98)
            c[0].beam(point(px,.168,z0+.145),point(q,.158,z0),.0145,'383636',sides=4)
        if clear(px-sgn*.222):
            x=px-sgn*.222
            c.prop('signal_box',point(x,.0,1.579),n,.97)
            c[0].beam(point(x,.048,1.766),point(x,.048,z0+.125),.015,'4c4a44',sides=4)
    grid=rng.random()<.31 or hero
    high=min(floors,7 if hero else 3)
    for j in range(bays):
        dx=(j+.5-bays*.5)*w
        if (not hero and j>7) or not clear(dx,width+.15,.307):continue
        for i in range(high):
            if i==0 and j in entered:continue
            yc=level+(i+.54)*unit
            hspan=(.548 if b['kind']=='west' else .579)*unit
            if hero or rng.random()<.65:
                c.prop('stone_reveal',point(dx,.0,yc),n,(width/2,hspan/2,.823))
            if grid and i==0 and (hero and j%3!=0 or rng.random()<.55):
                c.prop('window_cage',point(dx,.014,yc),n,(width/2,hspan/2,1.))
            if i>0 and rng.random()<(.27 if hero else .083):
                c.prop('rail_dryer',point(dx,.004,yc+.29*hspan),n,(min(width*.489,1.31),1.,.818))
        if (hero or rng.random()<.17) and not j%3 and j not in entered:
            c.prop('wall_vent',point(dx,.02,.553),n,.784)
        if floors>1 and w>2.66 and j<bays-1:
            x=dx+w*.5
            if hero and j==0 and clear(x):c.prop('water_meter',point(x,.004,.0),n,.93)
            if not clear(x,1.,.47):continue
            if hero and j%3==1 or rng.random()<.238:
                for i in range(1,min(floors,5)):
                    if i!=1 and rng.random()>.62:continue
                    y=unit*(i+.327)
                    s=rng.uniform(.847,.973)
                    c.prop('aircon',point(x,.032,y),n,s,rng.choice(['c5c9c6','ebebdf','bbb5a4','dbd1bc']))
                    c.prop('airloop',point(x+.418*s,.073,y-.07),n,s)
    return True

