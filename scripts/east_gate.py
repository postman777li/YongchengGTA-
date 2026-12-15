"""永城老城东吊桥与中山街入口。W07–W10.

The masonry side wings are tied to two Overture roof outlines, separate
from the local gateway at 牌坊街. All dimensions are photographic estimates.
The arch front and double timber roof are silhouettes, not an interior survey.
"""
from architecture import *
from mesh import TAU
import numpy as np
BASE='a6a49b'
BRICK=(17.,0.)
PLAIN=(18.,0.)
GOLD='c69b49'
BLUE='245478'
AQUA='3d8786'
DARKBLUE='153047'
BEAM='643c2e'
RED='883c2e'
ROOF='37414c'
EDGE='3e4955'
IVORY='c5c3bb'
STEPS='aaa99e'
LIME='bdbfb7'
WOOD=(7.,0.)
WINDOW=(20.,.622)
HALF=4.927
PAR=8.963
MAIN_WIDTH=30.824
ARCH_R=3.752
ARCH_H=3.355
PASS_X=6.693
PASS_R=1.401
PASS_H=2.846
BASE_Y=PAR-.008
COURT_Y=14.883
LION_X=4.931
LION_H=.572
LION_S=1.166
def dimensions(level):
    return (17.529,4.91,2.724) if level else (18.934,6.03,4.485)
def dims_roof(level):
    width,depth,h=dimensions(level)
    return (COURT_Y if level else BASE_Y)+h+.104,width+4.632,depth+3.327,1.507 if level else 1.38
FRONT=HALF+.011
def area(o,x,side):
    return xyz(o.facing(side),0.)
def face(g,m,pts,n,colour,tag=PLAIN):
    if len(pts)==3:m.tri(*[g.at(*p) for p in pts],n,colour,tag)
    else:m.quad(*[g.at(*p) for p in pts],n,colour,tag)
def body(g):
    bake=g.bake
    half=HALF
    shafts=[(-PASS_X,PASS_R,PASS_H),(.0,ARCH_R,ARCH_H),(PASS_X,PASS_R,PASS_H)]
    g.bake.meta['arch_void'].append([*pt(g.p,4),*pt(g.d,7),half,PAR,shafts])
    a,b=PASS_X-PASS_R,PASS_X+PASS_R
    piers=[(-MAIN_WIDTH*.5,-b),(-a,-ARCH_R),(ARCH_R,a),(b,MAIN_WIDTH*.5)]
    for a,b in piers:
        x=.5*(a+b)
        g.block(x,(PAR-.322)*.5,.0,b-a,PAR+.322,half*2,BASE,BRICK)
        g.coll_box(x,.0,b-a,half*2,PAR)
        for s in (-1,1):
            g.block(x,.342,s*(half+.018),b-a,.684,.077,'8a887f',BRICK,b=g.f)
            g.block(x,.705,s*(half+.042),b-a,.137,.092,'949188',PLAIN,b=g.f)
    for cx,r,y in shafts:
        n=26 if r>2. else 16
        g.block(cx,PAR,.0,2.*r,.035,2*half,BASE,PLAIN)
        for j in range(n):
            def q(i,radius,z):return (cx+radius*cos(i*pi/n),y+radius*sin(i*pi/n),z)
            x0,h0,_=q(j,r,0.)
            x1,h1,_=q(j+1,r,0.)
            t=pi*(j+.5)/n
            norm=unit(vec(g.at(cx+cos(t),sin(t),0.),g.at(cx,0.,0.)))
            # Radial intrados, alternating voussoirs and continuous returns.
            face(g,g.m,[(x0,h0,-half),(x0,h0,half),(x1,h1,half),(x1,h1,-half)],norm,'908d83',BRICK)
            for s in (-1.,1.):
                z=s*half
                face(g,g.m,[(x0,h0,z),(x1,h1,z),(x1,PAR,z),(x0,PAR,z)],area(g,cx,s),BASE,BRICK)
                band=.329 if r>2 else .192
                if j in (int(n/2),int(n/2)-1):band+=.063
                t0=j+.022;t1=j+.978
                face(g,g.f,[q(t0,r,z+s*.027),q(t1,r,z+s*.027),q(t1,r+band,z+s*.027),q(t0,r+band,z+s*.027)],area(g,cx,s),['b5b1a9','aaa79e','a09e95','b2b1a7'][j%4])
                g.beam(q(j,r+.017,z+s*.011),q(j+1,r+.017,z+s*.011),.031,'858177',PLAIN,g.f,5)
                g.beam(q(j,r+band+.018,z+s*.034),q(j+1,r+band+.018,z+s*.034),.04,'8e8c82',PLAIN,g.f,5)
            for zz in [-3.31,.0,3.31]:
                face(g,g.f,[q(j,r-.061,zz-.116),q(j+1,r-.061,zz-.116),q(j+1,r-.061,zz+.116),q(j,r-.061,zz+.116)],norm,'858078',BRICK)
        for h in (-1.,1.):
            x=cx+r*h
            for s in (-1,1):
                g.block(x+h*.115,y*.5,s*FRONT,.228,y,.168,'b1aea2',PLAIN,b=g.f)
            g.block(x-h*.016,y,.0,.092,.111,2*half+.184,'b3ada0',PLAIN,b=g.f)
            g.block(x-h*.046,y+.138,.0,.134,.177,2*half+.188,'a7a196',PLAIN,b=g.f)
            for z in (-3.31,.0,3.31):
                g.block(x-h*.013,y*.5,z,.096,y,.26,'848078',PLAIN,b=g.f)
        for k in [-2.56,2.56]:
            at=y+r-.118
            g.block(cx,at,k,.948,.099,.247,'474340',PLAIN,b=g.f)
            g.block(cx,at-.063,k,.822,.033,.168,'ffeece',(3.,1.943),b=g.f)
            g.light(cx,at-.156,k,2)
    # Separate tread covers span the two side portals at the height of the sidewalk.
    for s in (-1.,1.):
        g.block(s*PASS_X,.079,.0,2*PASS_R,.139,10.297,'aaa497',PLAIN,b=g.f)
        g.block(s*PASS_X,.146,.0,2*PASS_R,.034,10.444,'b2afaa',PLAIN,b=g.f)
        bake.meta['steps'].append([*pt(g.pt(s*PASS_X,0.),3),*pt(g.d,6),PASS_R,5.222,.163])
        g.block(.0,8.765,s*FRONT,MAIN_WIDTH+.139,.213,.319,'787b75')
        g.block(.0,8.905,s*FRONT,MAIN_WIDTH+.332,.153,.423,'a09d93')
        g.block(.0,9.091,s*FRONT,MAIN_WIDTH+.173,.238,.367,'898882',BRICK)
        for j in range(17):
            x=(j-8)*1.833
            g.block(x,9.459,s*HALF,1.072,.565,.531,'99968b',BRICK)
            g.block(x,9.768,s*HALF,1.117,.071,.577,'807d75',PLAIN,b=g.f)
        for x in (-15.092,15.092):
            g.block(x,9.43,s*HALF,.71,.886,.714,'85857f',BRICK)
            g.block(x,9.92,s*HALF,.87,.112,.839,'686969')
    g.block(.0,8.083,FRONT,2.694,.895,.235,'878479',PLAIN)
    g.block(.0,8.079,FRONT+.117,2.478,.779,.091,'c5c4b9',PLAIN)
    g.board(192,.0,8.081,FRONT+.172,2.42,.717,lit=.0)
    # The reverse side is not visible in the front picture. Leave the cartouche unlettered.
    g.block(.0,8.121,-FRONT,2.349,.697,.195,'aaa69a',PLAIN)
def wing(g,side):
    # Footprints slope slightly relative to the road. These offsets follow their
    # long walls, rather than creating a second row of ordinary residential buildings.
    length=29.3 if side>0 else 21.66
    start=14.234*side
    def z(x):return -x*.16-1.768
    d=unit((1.,.0,-.16))
    a=g.pt(start,z(start));q=g.pt(start+length*side,z(start+length*side))
    f=right(twod(a,q)) if side==1 else left(twod(a,q))
    if np.dot(f,g.d)<0:f=rev(f)
    m=Place(g.bake,mix(a,q,.5),f,6)
    w=math.dist(a,q)+.04
    depth=7.392 if side<0 else 9.011
    h=7.643 if side<0 else 7.812
    m.block(.0,h*.5-.151,.0,w,h+.302,depth,'909087',BRICK)
    m.coll_box(.0,.0,w,depth,h+.87,'wall')
    for sg in [-1,1]:
        r=depth*.5*sg
        m.block(.0,h-.238,r,w+.006,.122,.228,'75766d',PLAIN)
        m.block(.0,h-.111,r,w+.027,.116,.354,'95988d',PLAIN)
        m.block(.0,h+.109,r,w+.01,.294,.392,'8b897e',BRICK)
        ct=round(w/1.72)
        for j in range(ct):
            x=w*((j+.5)/ct-.5)
            m.block(x,h+.568,r,w/ct*.61,.625,.427,'9c998d',BRICK)
            m.block(x,h+.911,r,w/ct*.65,.078,.524,'74726b',PLAIN,b=m.f)
        m.block(.0,.264,r,w,.851,.161,'7d7d76',BRICK)
        for j in range(round(w/3.61)):
            x=-w*.5+1.791+j*3.61
            m.block(x,h-.739,r,.197,.196,.452,'605e58',PLAIN,b=m.f)
    return (a,q)
def eave_peak(y):return 1.631 if y<15.5 else 1.211
def roof(g,y,w,depth,rise):
    """Hipped roof with lifted swept eaves, ridged tiles and a stone end cap."""
    trim=.937
    ridge=w*.5-depth*.363
    front=depth*.5
    def surface(u,v,k):
        half=ridge+(w*.5-ridge)*v
        lift=eave_peak(y)*(.799*abs(u)**6+.201*abs(u)**15)*v**1.86
        up=rise*(1.-v)**1.58+lift
        if k in (0,1):return (u*half,y+up,front*v*(1. if k==0 else -1.))
        return ((1 if k==2 else -1)*half,y+up,front*u*v)
    for k in range(4):
        count=round((w if k<2 else depth)/.199)
        ring=lambda p:g.at(*p)
        normal=g.facing(1 if k==0 else -1)
        if k>=2:normal=left(g.d) if k==2 else right(g.d)
        for j in range(count):
            u0=j*2./count-1;u1=(j+1)*2./count-1
            for i in range(7):
                v0=i/7;v1=(i+1)/7
                p,q,r,s=[surface(u,v,k) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
                n=unit((normal[0]*(.63-.073*i),1.,normal[1]*(.63-.073*i)))
                if i==0 and k>=2:face(g,g.m,[p,r,s],n,ROOF)
                else:face(g,g.m,[p,q,r,s],n,ROOF)
                underside=[(x,h-.107,z) for x,h,z in (p,q,r,s)]
                if i==0 and k>=2:face(g,g.m,[underside[0],*underside[2:]],scale(n,-1.),DARKBLUE)
                else:face(g,g.m,underside,scale(n,-1.),DARKBLUE)
                if k<2 or i>1:
                    g.beam(q,r,.056,'4d5360',PLAIN,g.f,6)
            e0=surface(u0,1,k);e1=surface(u1,1,k)
            g.beam(e0,e1,.086,'37424f',PLAIN,g.m,6)
            g.f.sphere(ring(e0),.064,.072,.064,'797264',PLAIN,7,4)
            if j%2==0:
                a=surface(u0,.75,k);b=surface(u0,.988,k)
                g.beam((a[0],a[1]-.178,a[2]),(b[0],b[1]-.161,b[2]),.069,'4e4539',WOOD,g.f,6)
                h=add(ring(b),(.0,-.165,.0))
                g.f.sphere(h,.072,.074,.071,'caa150',METAL_T,7,4)
    g.block(.0,y+rise+.069,.0,2.*ridge+.327,.217,.243,'435360')
    g.block(.0,y+rise+.199,.0,2.*ridge+.405,.086,.342,'636567')
    for s in (-1.,1.):
        x=s*ridge
        tube(g.f,[g.at(x-.27*s,y+rise+.118),g.at(x+.077*s,y+rise+.285),g.at(x+.206*s,y+rise+.527),g.at(x+.135*s,y+rise+.861),g.at(x+.302*s,y+rise+.995)],[.186,.244,.192,.084,.025],'4d5a5a',PLAIN,10)
        g.f.sphere(g.at(x+s*.137,y+rise+.691),.162,.16,.104,'576363',PLAIN,10,6)
        for j in range(2):
            for m in range(10):
                a=surface(s,m/10,j);b=surface(s,(m+1)/10,j)
                g.beam((a[0],a[1]+.069,a[2]),(b[0],b[1]+.069,b[2]),.121,'70716c',PLAIN,g.m,7)
            for m in range(5):
                x,h,z=surface(s,.712+.064*m,j)
                g.f.sphere(g.at(x,h+.229,z),.093,.155,.091,'575952',PLAIN,8,4)
                g.beam((x,h+.18,z),(x,h+.44,z+(.084 if j==0 else -.084)),.059,'585b59',PLAIN,g.f,6,.021)
METAL_T=(1.,0.)

def brackets(g,x,h,z,w,sg):
    # Interlocking brackets and a small overhang, modelled on each painted bay.
    g.block(x,h,z,w,.214,.25,BLUE,PLAIN,b=g.f)
    for j in range(3):
        y=h+.123+j*.141
        g.block(x,y,z+sg*(.144+.11*j),w*(.36+.16*j),.121,.283,AQUA if j%2==0 else BLUE,PLAIN,b=g.f)
        for s in (-1,1):
            g.block(x+s*w*.217,y+.046,z+sg*(.163+.123*j),.103,.117,.461,DARKBLUE,b=g.f)
            g.block(x+s*w*.217,y+.046,z+sg*(.396+.123*j),.084,.069,.014,'ddb267',METAL_T,b=g.detail)
    g.block(x,h+.444,z+sg*.684,w*.27,.159,.201,'1d3750',b=g.f)
    g.block(x,h+.492,z+sg*.794,w*.207,.054,.024,'cf9b45',b=g.f)
def hall(g,y,level):
    # Earth-red doors and pillars below a cool cyan painted cornice.
    width,depth,h=dimensions(level)
    wall=h-.984
    g.block(.0,y+h*.5-.145,.0,width,h+.175,depth,'67362d',WOOD)
    for i in range(4):
        n=[g.d,rev(g.d),left(g.d),right(g.d)][i]
        w=(depth if i>=2 else width)
        side=(width if i>=2 else depth)
        r=Place(g.bake,shift(g.p,n,side*.5),n,6)
        bays=5 if i<2 else (2 if not level else 1)
        for k in range(bays+1):
            x=w*(k/bays-.5)
            r.m.pole(*r.pt(x,.053),y-.021,wall+.312,.231,RED,WOOD,12,.209)
            r.f.pole(*r.pt(x,.053),y+wall-.238,.124,.266,GOLD,METAL_T,12)
            if level==0:r.f.pole(*r.pt(x,.053),y-.039,.369,.303,'948e80',PLAIN,12)
            if k==bays:continue
            mx=x+w/bays*.5
            l=w/bays-.513
            r.block(mx,y+wall*.5,.043,l,wall-.187,.097,'332f26',WINDOW)
            r.block(mx,y+wall*.5,.1,.073,wall-.118,.111,BEAM,WOOD,b=r.f)
            for j in range(1,10):
                subx=mx+l*(j/10.-.5)
                r.block(subx,y+wall*.534,.127,.034,wall*.848,.039,'724639',WOOD,b=r.f)
            for j in range(6):
                r.block(mx,y+wall*(j+1)/7.,.13,l,.045,.048,'61382a',WOOD,b=r.f)
            if not level:r.block(mx,y+.316,.068,l,.662,.185,'7d4738',WOOD,b=r.f)
            for yy in [-.046,.436]:
                r.block(mx,y+wall+yy,.171,w/bays-.233,.055,.146,'ba8c42',METAL_T,b=r.f)
            r.block(mx,y+wall+.187,.13,l,.33,.054,'207070',PLAIN,b=r.f)
            r.block(mx,y+wall+.19,.173,l-.777,.241,.068,DARKBLUE,b=r.f)
            r.block(mx,y+wall+.19,.215,l-.857,.043,.034,'ecbe54',b=r.f)
            for s in (-1,1):
                xc=mx+s*(l/2.-.239)
                r.f.sphere(r.at(xc,y+wall+.175,.177),.15,.141,.06,GOLD,METAL_T,8,5)
                r.f.sphere(r.at(xc,y+wall+.175,.219),.085,.078,.04,AQUA,PLAIN,8,5)
        r.block(.0,y+wall+.224,.068,w+.42,.619,.247,BLUE)
        r.block(.0,y+h-.252,.446,w+.791,.216,1.084,BEAM)
        r.block(.0,y+h-.051,.897,w+1.175,.188,.46,'414d4c')
        r.block(.0,y+h-.14,1.13,w+1.106,.041,.019,'dda854',PLAIN,b=r.f)
        many=round(w/.805)
        for j in range(many+1):
            x=w*(j/many-.5)
            brackets(r,x,y+h-.692,.327,w/many,1)
            if j%6==2 and i==0 and not level:r.light(x,y+wall,1.542,2)
    roof(g,*dims_roof(level))
def lion(g,x,z,d):
    # Small stylised stone guardians at either end of the bridge.
    f=g.f;tag=PLAIN
    stone='bbb8ad'
    def ell(a,s,colour=stone,rings=6,sides=11):
        f.sphere(g.at(a[0]*LION_S+x,(a[1]-.8)*LION_S+.8+LION_H,a[2]*LION_S+z),*scale(s,LION_S),colour,tag,sides,rings,d=g.d)
    g.block(x,.314+LION_H*.5,z,.856,.614+LION_H,1.043,'9a998f',PLAIN,b=f)
    g.block(x,.272,z,.981,.367,1.141,'88897d',PLAIN,b=f)
    g.block(x,.482,z,.948,.074,1.115,'bdbdb3',PLAIN,b=f)
    g.block(x,.671+LION_H,z,.965,.134,1.148,'abab9f',PLAIN,b=f)
    g.block(x,.765+LION_H,z,.906,.091,1.095,'88897d',PLAIN,b=f)
    g.block(x,.804,z+.52,.628,.51,.046,'858478',PLAIN,b=f)
    g.block(x,.804,z+.54,.529,.416,.039,'b4b0a4',PLAIN,b=f)
    ell((0.,1.234,-.054),(.319,.502,.371))
    for s in (-1.,1.):
        ell((s*.211,.985,-.167),(.183,.22,.232))
        ell((s*.183,1.105,.167),(.118,.333,.149))
        ell((s*.178,.898,.262),(.122,.106,.139))
    ell((.0,1.705,.083),(.354,.345,.361))
    ell((.0,1.637,.376),(.222,.13,.093),'878579')
    ell((.0,1.685,.404),(.134,.083,.079))
    ell((.0,1.604,.417),(.152,.038,.061),'7d7974')
    ell((.0,1.564,.409),(.173,.047,.081))
    for i,a in enumerate(angles(12)):
        q=(.329*cos(a),1.721+.33*sin(a),.101)
        ell(q,(.089,.107,.108),'b6b5a5',4,7)
    for s in (-1.,1.):
        ell((s*.141,1.751,.38),(.083,.074,.063),'8b8879')
        ell((s*.141,1.752,.422),(.043,.039,.036),'b9baa9')
        ell((s*.143,1.845,.342),(.148,.05,.087))
        ell((s*.299,1.933,.123),(.093,.138,.116))
    ell((d*.18,.941,.352),(.132,.127,.133))
    g.bake.coll(g.pt(x,z),.516,2.966)
def wall_gate(bake,w):
    g=Place(bake,DONG_GATE,EAST_OUT,6)
    body(g)
    for sg in [-1.,1.]:wing(g,sg)
    hall(g,BASE_Y,0)
    hall(g,COURT_Y,1)
    for sg in [-1,1]:
        lion(g,sg*LION_X,HALF+.71,sg)
        for x in [sg*8.5,sg*11.69]:
            g.block(x,.366,HALF+.272,.438,.891,.514,'777972',PLAIN,b=g.f)
            g.block(x,.783,HALF+.297,.472,.088,.561,'dad1af',b=g.f)
            g.block(x,.867,HALF+.296,.386,.105,.384,'f9d785',(3.,1.671),b=g.f)
            g.light(x,.977,HALF+.58,2)
            g.bake.coll(g.pt(x,HALF+.23),.269,1.)
        g.light(sg*5.62,6.555,HALF+1.235,1)
        for k in range(4):
            z=HALF+1.39+3.02*k
            g.block(sg*4.945,.201,z,.144,.201,2.996,IVORY,b=g.f)
        # Low carved curb stones frame the centre approach, leaving a drivable corridor.
        for k in range(6):
            z=HALF+1.73+k*2.144
            g.m.pole(*g.pt(sg*4.945,z),.076,.502,.118,'b6b4a9',PLAIN,10)
            g.f.sphere(g.at(sg*4.945,.562,z),.142,.133,.142,IVORY,PLAIN,9,5)
            g.bake.coll(g.pt(sg*4.945,z),.14,.63,'rail')
    g.bake.meta['event'].append(['east_gate',*pt(g.pt(-5.995,HALF+1.86)),'东吊桥 · 永城','城墙下有三处券洞。在桥东向西望，能看见“永城”二字，向西走进中山街。'])
    g.bake.meta['old_gate'].append(dict(p=pt(g.p),d=pt(g.d,6),half=HALF,ids=list(GATE_IDS),source='W07,W08,W09,W10',note='中山街东段与护城河桥对应为估计。三处券门、垛口与双檐按实景照片建模。'))

