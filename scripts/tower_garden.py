
"""Chongfa Pagoda garden. W01 + W02 geometry, W13 + W14 photograph details.
Original public-space furnishings. No reconstruction of a temple.
"""
from architecture import *
from flora import leafpatch
LIME=(18.,0.)
GREY='b8b4ae'
IRON='8e9899'
CHALK='cac5ba'
WALL=(17.,1.)
def conifer(c,idx):
    """Dark flat ranks of branches with a drooping fringe and upturned tips."""
    m=c[0]
    leaves=c[5]
    rng=random.Random(3297+idx)
    bark='705849'
    H=rng.uniform(9.3,11.7) if idx==0 else 8.6
    m.pole(.0,.0,-.163,H-.03,.177,bark,(5.,0.),10,.029)
    for k in range(12):
        t=k/11.
        level=1.983+(H-2.34)*t
        radius=(1.-.92*t**1.24)*rng.uniform(1.99,2.81)
        if idx==1:radius*=.618
        ct=rng.randint(6,8) if k<9 else 5
        for j in range(ct):
            a=(j+rng.uniform(-.22,.22))*TAU/ct+t*3.56
            d=np.sin(a),np.cos(a)
            ext=radius*rng.uniform(.84,1.19)
            reach=rng.uniform(-.37,.19)+t*.48
            mid=xyz(shift((0.,0.),d,ext*.716),level+reach-.153)
            tip=xyz(shift((0.,0.),d,ext),level+reach+.021)
            m.beam((.0,level,.0),mid,.027*(1.-t*.62),bark,(5.,0.),5,.01,False)
            m.beam(mid,tip,.011,bark,(5.,0.),4,.005,False)
            col=rng.choice(['366144','335541','315442','46634c','466844','4a704b','477753'])
            for s in (-1.,1.):
                ray=(d[0]+s*.4*d[1],.17+t*.43,d[1]-s*.4*d[0])
                normal=(d[1]*.583,1.,-d[0]*.583)
                pos=xyz(shift((0.,0.),d,ext*.093),level-.167+reach*.2)
                wide=ext*.61+.38
                leafpatch(leaves,pos,ray,ext*1.09+.236,normal,wide,tint(col,rng.uniform(.79,1.11)),1)
                ray=(d[0]+s*.305*d[1],rng.uniform(-.09,.17)+t*.63,d[1]-s*.305*d[0])
                pos=xyz(shift((0.,0.),d,ext*.39),level+reach-.29)
                normal=(d[1]*s,.296,-d[0]*s)
                leafpatch(leaves,pos,ray,ext*.795+.18,normal,wide*.59+.08,col,1)
    for j in range(4):leafpatch(leaves,(0.,H-.863,0.),(0.,1.,0.),1.32,(sin(j*.91),.1,cos(j*.91)),1.161,'446e4d',1)


def blind(g,y,w,h,col,full=True):
    # The false window is a brick relief. Its sandstone lozenges have no arch.
    mid=y+h/2.
    m=g.f
    m.face(g.pt(0.,.045),g.d,w+.145,y-.05,h+.141,'76614c',WALL)
    m.face(g.pt(0.,.048),g.d,w,y,h,'473e35')
    for side in [-1.,1.]:
        g.block(side*(w*.5+.068),mid,.084,.137,h+.176,.121,col,WALL,m)
        g.block(side*(w*.5-.004),mid,.075,.039,h+.031,.047,'a89578',WALL,m)
    for yy in (y-.052,y+h+.062):
        g.block(.0,yy,.098,w+.352,.116,.182,'b4a184',WALL,m)
        g.block(.0,yy-.061,.083,w+.219,.035,.116,'947e64',WALL,m)
    for yy in [y+.019,y+h-.019]:
        g.block(0.,yy,.062,w,.039,.057,'9b876e',WALL,m)
    # Three ranks of pierced diamond grilles bounded by straight channels.
    n=10 if full else 8
    for j in range(n+1):
        u=j/n-.5
        x=u*w
        g.block(x,mid,.086,.036,h-.03,.039,'ae9a80',WALL,m)
    for row in range(3):
        for j in range(n):
            x=(j+.5-n*.5)*w/n
            low=y+(h-.031)/3.*row+.012
            rel=(h-.041)/3.
            pts=[(x,low,.071),(x+w*.518/n,low+rel*.5,.082),(x,low+rel,.071),(x-w*.518/n,low+rel*.5,.082)]
            for a,b in zip(pts,pts[1:]+pts[:1]):
                g.beam(a,b,.0175,'b9a689',WALL,g.detail,4)
            if j<n-1:g.block(x+.5*w/n,low+rel*.5,.109,.045,.048,.032,'bba78c',WALL,g.detail)

def pillar(g,x,y=0.,tall=False):
    for z,height,w,c in [(.093,.189,.294,'878884'),(.204,.054,.332,GREY),(.61,.77,.214,GREY),(.987,.112,.247,CHALK),(1.07,.082,.282,'acaca9')]:
        g.block(x,y+z,0.,w,height,w,c,LIME)
    if tall:
        for j in range(2):
            g.f.sphere(g.at(x,y+1.222+j*.202),.115,.137,.115,'c7c6c1',LIME,10,6)
            g.block(x,y+1.32+.22*j,.0,.221,.056,.221,GREY,LIME)
    else:
        g.f.sphere(g.at(x,y+1.205),.088,.128,.088,CHALK,LIME,10,6)
        g.block(x,y+1.297,.0,.139,.04,.139,GREY,LIME)
    g.block(x,y+.603,.11,.142,.579,.032,CHALK,LIME,g.f)
    g.block(x,y+.603,.128,.098,.527,.012,GREY,LIME,g.detail)

def section(g,a,b,y=0.):
    x,w=(a+b)/2,b-a
    g.block(x,y+.094,0.,w,.178,.275,'969895',LIME)
    g.block(x,y+.221,0.,w,.077,.247,'c2c2bb',LIME)
    g.block(x,y+.455,0.,w,.424,.117,'b4b5af',LIME)
    for xx in [-.5,.5]:
        g.block(x+xx*(w-.213),y+.474,.0,.081,.412,.15,CHALK,LIME)
    g.block(x,y+.668,0.,w,.095,.212,'adaea9',LIME)
    g.block(x,y+.706,.0,w,.046,.247,CHALK,LIME)
    g.block(x,y+.965,.0,w,.165,.159,GREY,LIME)
    for sg in [-1,1]:
        g.block(x,y+.478,sg*.058,w-.32,.308,.031,'a4a5a0',LIME,g.f)
        for s in [-1,1]:
            g.block(x,y+.478+s*.128,sg*.087,w-.354,.034,.028,CHALK,LIME,g.f)
        for j in range(2):
            xx=x+(j-.5)*w*.322
            g.block(xx,y+.799,sg*.014,.127,.245,.098,GREY,LIME,g.f)
            for s in [-1.,1.]:
                g.beam((xx+.024*s,y+.786,sg*.044),(xx+s*.198,y+.883,sg*.044),.046,CHALK,LIME,g.f,7,.063)
                g.beam((xx,y+.461,sg*.082),(xx+s*w*.124,y+.469,sg*.087),.033,'bfc0ba',LIME,g.detail,7,.011)
            g.f.sphere(g.at(xx,y+.791,sg*.089),.071,.086,.029,'bebeaf',LIME,7,5,d=g.d)
            g.f.sphere(g.at(xx,y+.459,sg*.092),.059,.087,.026,CHALK,LIME,8,5,d=g.d)
    g.block(x,y+1.041,.0,w,.051,.192,CHALK,LIME)

def gate(g,y):
    # A steel gate in the stone balustrade, modelled closed. Public steps outside.
    z=.035
    for h in (.14,1.215):
        g.beam((-.986,y+h,z),(.986,y+h,z),.031,IRON,STEEL,g.m,10)
    for edge in (-.974,.974):
        g.beam((edge,y+.101,z),(edge,y+1.221,z),.032,'a7aba9',STEEL,g.m,10)
        for h in (.28,.987):
            g.block(edge,y+h,z,.179,.037,.068,'787c78',STEEL,g.f)
    for k in range(11):
        x=(k-5)*.167
        g.beam((x,y+.13,z),(x,y+1.35,z),.0185,'adaead',STEEL,g.m,8)
        g.f.sphere(g.at(x,y+1.351,z),.029,.038,.029,'c4c0b8',STEEL,9,5)
    g.block(.871,y+.727,.083,.171,.035,.063,'abadac',STEEL,g.f)
    g.block(.92,y+.679,.093,.055,.068,.046,'876143',STEEL,g.detail)

def plinth(bake):
    r=6.443
    base=.57
    ap=r*cos(pi/8)
    half=r*sin(pi/8)
    p=TOWER
    g=Place(bake,p,(0.,1.),2)
    turned(g.m,p,[(r+.165,-.102,'85807b',LIME),(r+.165,.129,'7b7978',LIME),(r+.081,.213,'999797',LIME),(r+.083,base-.09,GREY,LIME),(r+.115,base-.064,'a6a29a',LIME),(r+.115,base,CHALK,LIME),(3.78,base,CHALK,LIME),(3.64,base-.14,'716967')])
    for i,t in enumerate(angles(8)):
        d=(sin(t),cos(t))
        g=Place(bake,shift(p,d,ap),d,2)
        pillar(g,-half,base)
        bake.wall(g.pt(-half),g.pt(half),base+1.18,'wall')
        if i%2==0:
            for s in (-1.,1.):
                pillar(g,1.06*s,base,True)
                section(g,min(half*s,1.06*s),max(half*s,1.06*s),base)
            gate(g,base)
            for k in range(4):
                z=.239+(3-k)*.381
                y=-.023+(k+1)*.14825
                g.step(0.,z,2.149,.39,y,c=['97948b','aca99e','a29e93','aca8a1'][k])
                g.block(.0,y-.047,z+.179,2.157,.061,.044,'c0baaf',LIME,g.f)
                for sg in (-1.,1.):
                    g.block(sg*1.187,y*.5+.04,z,.196,y+.238,.384,GREY,LIME)
            for s in (-1.,1.):
                g.beam((1.196*s,.218,1.551),(1.196*s,.766,.08),.104,CHALK,LIME,g.m,8)
                bake.wall(g.pt(1.182*s,1.516),g.pt(1.182*s,.02),.599,'solid')
        angle=t+pi/8
        ray=(sin(angle),cos(angle))
        pos=shift(p,ray,4.986)
        g.m.box(xyz(pos,base+.082),.352,.178,.248,'444544',STEEL,ray)
        g.m.box(xyz(pos,base+.186),.277,.037,.178,'ffd49c',(3.,1.244),ray)
        bake.meta['light'].append([*pt(pos),base+.442,4])
        if i%2: 
            pillar(g,.0,base)
            section(g,-half,0.,base)
            section(g,0.,half,base)
    bake.meta['tower_garden'].append(dict(name='八角平台及望柱',radius=r,apron=base,ref='W02,W13,W14 01:07',accuracy='门数、铺地半径、台阶高度估测'))


def assets(bake):
    for i in range(2):conifer(bake.key('cedar'+str(i)),i)
    c=bake.key('bin_green');m=c[0]
    for j in [-1,1]:
        x=j*.267
        m.beam((x-.044,.115,-.214),(x+.044,.115,-.214),.106,'303535',(.0,.0),10)
        m.beam((x-.047,.115,-.214),(x+.047,.115,-.214),.046,'818885',STEEL,10)
    m.box((0,.39,0),.495,.571,.534,'256b52')
    m.box((0,.69,0),.53,.436,.582,'2b7758')
    m.box((0,.901,0),.568,.082,.648,'1d5346')
    m.box((0,.949,.024),.569,.062,.639,'448c67')
    m.box((0,.99,.002),.427,.058,.468,'39815e')
    m.box((.0,.644,.296),.246,.21,.021,'e1d8ae')
    m.box((.0,.643,.307),.219,.183,.012,'419566')
    for j in range(4):
        m.box((.0,.697-.03*j,.316),.156-j*.01,.014,.012,'ebe5c9')
    for s in [-1,1]:
        m.box((s*.251,.943,-.343),.078,.077,.083,'305e4f')
        m.box((s*.193,.947,.324),.122,.079,.059,'378659')
    m.beam((-.269,.945,-.34),(.269,.945,-.34),.029,'2f654e',STEEL,8)
    m=bake.key('garden_bend')[0]
    post='696f6e'
    m.pole(0.,0.,-.072,.235,.176,'656463',LIME,10,.163)
    m.pole(0.,0.,.161,.653,.116,post,STEEL,10,.103)
    m.pole(0.,0.,.786,3.404,.079,post,STEEL,9,.064)
    m.pole(0.,0.,.8,.093,.112,'b5945b',STEEL,10)
    for sg in (-1,1):
        m.beam((0.,3.75,.0),(0.,4.35,sg*.455),.053,post,STEEL,8)
        m.beam((0.,4.35,sg*.455),(0.,4.351,sg*.872),.052,post,STEEL,8)
        m.box((0.,4.313,sg*.741),.265,.112,.616,'717571',STEEL)
        m.box((0.,4.242,sg*.745),.21,.049,.541,'ffdb9d',(3.,1.55))
        m.beam((0.,4.15,.0),(0.,4.34,sg*.721),.018,'8f8a79',STEEL,6)
    m.pole(0.,0.,4.187,.139,.076,'b39660',STEEL,8,.026)

def furn(bake,land):
    plinth(bake)
    taken=[]
    p=TOWER
    rng=random.Random(418)
    # Keep two lanes open for the two park circuits at 10.66 and 16.81 m.
    for i in range(8):
        theta=i*TAU/8.+pi/8
        d=sin(theta),cos(theta)
        q=shift(p,d,13.752)
        # Square slatted granite tree wells and a taper to the earth bed.
        if not land.contains(Point(q)):continue
        g=Place(bake,q,(0.,1.),2)
        taken.append(q)
        for sg in (-1.,1.):
            for v in (-1.,1.):
                g.block(sg*.64,.121,v*1.241,1.274,.398,.185,'99938b',LIME)
                g.block(sg*1.198,.121,v*.568,.181,.398,1.135,'aaa399',LIME)
                g.block(sg*.658,.348,v*1.229,1.302,.091,.238,CHALK,LIME)
                g.block(sg*1.183,.348,v*.538,.238,.091,1.041,CHALK,LIME)
        g.block(.0,.066,.0,2.246,.327,2.279,'6d5b46')
        g.coll_box(.0,.0,2.48,2.53,.391)
        for j in range(7):
            a=TAU*j/7
            g.prop('shrub',.777*sin(a),.741*cos(a),.214,.448,col='dad8ad',rank=3)
        if i!=0:
            key='cedar1' if i%3 else 'plane0'
            bake.cell(q,2).prop(key,xyz(q,.145),rng.uniform(0,TAU),rng.uniform(.803,1.083))
            bake.coll(q,.163,4,'tree')
    for i in range(8):
        d=sin(i*TAU/8.),cos(i*TAU/8.)
        if i==0:continue
        g=Place(bake,shift(p,d,13.67),rev(d),2)
        g.prop('seat',.0,.0,y=-.033,size=1.103)
        g.coll_box(.0,.0,1.844,.56,.911)
        for j in (-1.,1.):
            g.block(1.211*j,.168,0.,.384,.396,.394,'b8b2a1',LIME)
        if i%2:
            g.prop('bin_green',1.96,-.088,y=-.023)
            bake.coll(g.pt(1.96,-.088),.296,.988)
    for angle in (1.,2.,3.,5.,6.,7.):
        a=angle*pi/4.
        d=(sin(a),cos(a))
        q=off(p,d,-2.62,13.48)
        if abs(q[0]+2993)<1.74:continue
        bake.cell(q,2).prop('garden_bend',xyz(q,-.033),rev(d))
        bake.meta['light'].append([*pt(q),4.,1])
        bake.coll(q,.115,4.39)
    for x,z,a,col in [(-3000.84,-1118.19,1.496,'aa5842'),(-3001.2,-1115.48,1.219,'7a948e')]:
        g=Place(bake,(x,z),(sin(a),cos(a)),2)
        g.prop('runabout',0.,0.,-.041,1.0,col=col)
        bake.parked((x,z),g.d,1.982,1.142,1.799,'runabout')
        taken.append((x,z))
    for i in range(7):
        # Interleave the lights and benches beside the south approach.
        r=LineString([(-3001,-981),(-2996.7,-1013),(-2996.9,-1055),(-2992.4,-1097),(-2992.7,-1130)])
        s=i*17.9+17.
        x,z=r.interpolate(s).coords[0]
        side=1. if i%2 else -1.
        q=(x+side*(3.444 if i<6 else 5.622),z)
        if not land.contains(Point(q)):continue
        taken.append(q)
        bake.cell(q,2).prop('garden_bend',xyz(q,-.059),(-side,0.))
        bake.meta['light'].append([*pt(q),4.,1])
        bake.coll(q,.135,4.3)
        if i%2==0 and i>0:
            q=(x+side*(3.12 if i<6 else 5.61),z+2.6)
            g=Place(bake,q,(-side,.0),2)
            g.prop('seat',.0,.0,y=-.044)
            g.coll_box(.0,.0,1.714,.561,.92)
            taken.append(q)
    return taken
def hardscape(p):
    return sh.union_all([box(p[0]-16.26,p[1]-15.903,p[0]+15.471,p[1]+16.142),
       box(-3003.39,-1125.86,-2983.1,-1113.4),box(-2998.72,-1115.,-2986.9,-1105.)])
def tile_band(ground,p):
    # Dark inlaid bands follow the octagonal base. The XZ coordinates are metres.
    for half,z,y,col in [(15.59,.198,-.013,'676e71'),(15.12,.057,-.011,'62686b'),(8.415,.047,-.011,'706f65')]:
        outer=box(p[0]-half,p[1]-half,p[0]+half,p[1]+half)
        ground.poly(outer.difference(outer.buffer(-z,join_style=2)),y,col,(1.,0.),3.321)
    for i,a in enumerate(angles(8)):
        n=(sin(a),cos(a))
        for sg in (-1.,1.):
            x,y=3.44*sg,10.38
            pts=[off(p,n,x+u,y+v) for u,v in [(-.125,-1.632),(.125,-1.632),(.102,1.75),(-.102,1.75)]]
            ground.poly(Polygon(pts),-.006,'87847a',(1.,0.),3.027)
    for i in range(12):
        q=(-2992.85,-1111.23+i*.495)
        ground.rect(q,(0.,1.),9.176,.043,-.015,'8b847c',(1.,0.),quad_uv(4.,.052))

