"""East-town public architecture. Ring positions and public street outlines are retained.
Facets, ornamental landscaping, plaza furniture and facade rhythms are separate estimates."""
from architecture import *
from streets import paint,along,dirat,point_line
WARM='e8e3d7'
WHITEGREY='d2d4cf'
WINDOW=(2.,0.)
COPPER='a14c2a'
PLATE=(18.,0.)
def sports_centre(bake,w):
    p=STADIUM
    b=Place(bake,p)
    m,f,d=b.m,b.f,b.detail
    sides=40
    # Reinforced concrete base with a recessed door line and faceted skin.
    turned(m,p,[(44.55,-.24,'777a77'),(44.55,.32,'908d85'),(44.03,.47,'293b3f',WINDOW),(44.03,5.24,'c7c7bc'),(45.42,5.38,'676d6e'),(45.7,5.726,'243b43',WINDOW),(47.46,19.55,'324b56',WINDOW),(46.34,21.11,'c14d26'),(46.43,23.32,'d45935'),(46.431,24.13,'d7dbd7'),(50.17,24.32,'c7ceca'),(50.08,24.93,'a8b7bf'),(39.68,25.90,'95aabb'),(34.8,26.142,'607689',WINDOW),(30.25,26.376,'879caa'),(22.21,26.84,'8093a1'),(18.04,27.61,'8197a7'),(4.213,28.04,'273c4a',WINDOW),(.084,28.09,'fafbdf')],sides)
    m.pole(*p,28.,.106,.11,'a6b0a9',sides=12)
    q=[]
    for i,a in enumerate(angles(sides)):
        n=(sin(a),cos(a))
        e=a+pi/sides
        n0=(sin(a-pi/sides),cos(a-pi/sides))
        n1=(sin(e),cos(e))
        q.append(shift(p,n0,44.51))
        normal=xyz(n,0)
        def at(v,r,y):return xyz(shift(p,v,r),y)
        l=at(n0,45.62,5.25)
        centre=at(n,47.89,16.19)
        r=at(n1,45.62,5.25)
        lt=at(n0,50.59,19.4)
        rt=at(n1,50.59,19.4)
        # The folded external frame alternates light and shade. Slanted framing
        # runs continuously down to the perimeter gallery.
        m.tri(l,r,centre,unit(add(normal,(0.,-.22,0.))),'2e4953',WINDOW)
        m.tri(l,centre,lt,unit(add(normal,xyz(left(n),-.296))),'e6e4dd',PLATE)
        m.tri(centre,r,rt,unit(add(normal,xyz(right(n),-.28))),'c1c8c6',PLATE)
        m.tri(lt,centre,rt,unit(add(normal,(0.,-.51,0.))),'dddcd6',PLATE)
        m.quad(lt,rt,at(n1,49.88,20.7),at(n0,49.88,20.7),unit(add(normal,(0.,.21,0.))),'f0eee8',PLATE)
        m.quad(at(n0,49.88,20.69),at(n1,49.88,20.69),at(n1,46.38,21.14),at(n0,46.38,21.14),UP,'8c6b55')
        m.beam(l,lt,.143,'ecece6',PLATE,7)
        for v in [l,r]:
            m.beam(v,centre,.108,'d4d7d3',PLATE,6)
            for t in [.27,.55,.766]:f.beam(mix(v,centre,t),mix(lt if v==l else rt,centre,t),.017,'8c9998',STEEL,5)
        for t in [.211,.416,.621,.825]:
            a0=mix(l,centre,t);b0=mix(r,centre,t)
            f.beam(add(a0,scale(normal,.044)),add(b0,scale(normal,.044)),.044,'89989a',STEEL,5)
        for t in [.18,.34,.5,.66,.82]:
            a0=add(mix(l,r,t),scale(normal,.052));b0=add(centre,scale(normal,.073))
            f.beam(a0,b0,.037,'a0afa9',STEEL,5)
        m.beam(at(n0,46.38,21.25),at(n1,46.38,21.25),.077,'feaa53',(3.,1.86),5)
        m.beam(at(n0,49.96,20.36),at(n1,49.96,20.36),.084,'edede6',(3.,.68),6)
        for j in range(4):
            angle=a+(j/4.-.5)*TAU/sides
            v=sin(angle),cos(angle)
            m.beam(at(v,46.49,21.06),at(v,46.51,24.18),.083,'dc672f',STEEL,6)
        m.beam(at(n0,48.51,25.08),at(n0,22.,26.91),.067,'e0e1da',STEEL,5)
        m.beam(at(n0,22.4,26.94),at(n0,1.6,28.06),.071,'afb6b0',STEEL,5)
        # E05. Forty radial sheet joints, paired skylights and an inner dark crown.
        if i%2==0:
            for j in range(5):
                ang0=a+(j-2)*.0145
                ang1=ang0+.0097
                def roofpt(angle,r,y):return at((sin(angle),cos(angle)),r,y)
                m.quad(roofpt(ang0,5.39,28.041),roofpt(ang0,16.89,27.708),roofpt(ang1,16.89,27.708),roofpt(ang1,5.39,28.041),UP,'516774',WINDOW)
                m.quad(roofpt(ang0,19.034,27.51),roofpt(ang0,27.723,26.596),roofpt(ang1,27.723,26.596),roofpt(ang1,19.034,27.51),UP,'688396',WINDOW)
        for sk in (4.65,17.13,22.83,30.21,34.77):
            sy=28.12-(sk-4.)*.031 if sk<18 else 27.04-(sk-20.)*.061
            m.beam(at(n0,sk,sy),at(n1,sk,sy),.066,'c0cacc',STEEL,5)
        if i%2==1:m.beam(at(n,48.715,25.19),at(n,34.53,26.267),.095,'718995',STEEL,5)
        # Ground level is a glazed arcade with real round columns and stairs.
        g=Place(bake,shift(p,n,44.04),n)
        g.m.pole(*g.pt(-3.42,.9),-.144,5.631,.298,'cec8bd',PLATE,12,.36)
        bake.coll(g.pt(-3.42,.9),.34,5.32)
        g.block(0.,5.383,.807,7.047,.31,2.94,'d5d4ca')
        g.block(0.,5.208,1.9,6.817,.054,.117,'ffe5ae',LAMP,f)
        g.block(0.,3.72,.034,7.001,.206,.156,'a8a79d',STEEL,f)
        for j in range(5):
            x=(j-2)*1.327
            g.block(x,2.576,.047,.095,5.1,.151,'b7bdb4',STEEL,f)
        if i%10 in (0,1,9):
            for j in range(3):
                g.step(0.,2.206-j*.875,6.986,.884,.071+.132*j,c='aaaba6' if j%2 else 'bdc0b8')
            for j in (-1.,0.,1.):
                x=j*1.956
                g.block(x,1.858,.18,1.887,2.942,.166,'243642',WINDOW)
                for t in [-.912,-.027,.027,.912]:
                    g.block(x+t,1.825,.277,.051,2.935,.084,'8b9b9e',STEEL,f)
                for sx in [-1.,1.]:g.block(x+sx*.135,1.558,.381,.035,.615,.085,'d5d1bc',STEEL,d)
                g.block(x,3.303,.297,1.906,.083,.091,'a8adb0',STEEL,f)
            if i%10==0:
                g.block(0.,4.427,.457,8.02,.966,.357,'39494c')
                g.board(181,0.,4.439,.645,5.989,.931,lit=1.)
                g.light(0.,4.53,2.33,1)
            g.block(0.,4.982,2.318,7.566,.24,4.665,'d2d3c8')
            g.block(0.,4.841,4.41,7.067,.055,.16,'ffce82',LAMP)
        if i%3==0:
            g.prop('park_lamp',.0,15.23)
            g.light(0.,3.45,15.23)
            bake.coll(g.pt(0.,15.23),.125,3.68)
            g.prop('seat',2.,15.21)
            bake.wall(g.pt(1.2,15.21),g.pt(2.8,15.21),.91)
        if i%10 not in (0,1,9):
            g.prop('planter',0.,7.03)
            bake.coll(g.pt(0.,7.03),.51,.72)
    for a,b0 in zip(q,q[1:]+q[:1]):bake.wall(a,b0,26.7,'wall')
    collar=bake.cell(p,1)[1]
    for r in [49.,52.5,56.8,61.5,64.77]:
        loop=Point(p).buffer(r+.61,quad_segs=20).difference(Point(p).buffer(r,quad_segs=20))
        collar.poly(loop,-.047,'776f63',(1.,0.),3.51)
    bake.meta['event'].append(['arena',*pt(shift(p,(0.,-1.),52.3)),'永城体育馆','围着场馆走一圈，抬头可以看见白色折面、三角玻璃和檐下的暖色饰带。'])
def municipal(bake,w):
    """E08. Public south elevation with two lower wings. CNBH 21.7 m is
    a regional estimate. Height, opening widths, paving and planting are
    approximations, with no inference about the building's interior."""
    outline=sh.orient_polygons(GOV)
    p=outline.centroid.coords[0]
    g=Place(bake,p)
    f=g.f
    h=21.72
    g.base[1].poly(outline,h,'b7b5af',(4.,0.),4.2)
    g.base[1].poly(outline.buffer(-1.72),h+.064,'9e9b94',(4.,0.),5.3)
    white='e4e4da';cream='e9e8df';steel='698080'
    vv=outline.exterior.coords
    for a,b in zip(vv,vv[1:]):
        l=math.dist(a,b);mid=mix(a,b,.5)
        if l<.06:continue
        n=left(twod(a,b))
        wall=Place(bake,mid,n)
        bays=25 if n[1]>.87 and l>60 else max(1,round(l/3.54))
        wall.base[2].face(mid,n,l,-.14,h+.14,cream,(5.,12.),quad_uv(bays,-6.04,.0,6.))
        bake.wall(a,b,h+.55,'wall')
        for i in range(6):
            y=i*3.62
            wall.block(0.,y+.292,.052,l+.105,.265,.184,'cbd0cc',b=wall.m if l>41 else f)
            if i==1:wall.block(0.,y-.16,.093,l+.256,.218,.468,'ada9a1')
        wall.block(0.,h-.272,.115,l+.328,.368,.544,white)
        wall.block(0.,h+.188,.052,l+.125,.681,.231,cream)
        wall.block(0.,h+.558,.054,l+.219,.083,.32,'898783',STEEL)
        wall.block(0.,.387,.14,l+.199,.96,.41,'9f9d96',PLATE)
        for side in [-1,1]:wall.block(side*(l*.5-.34),h*.505,.043,.556,h*.986,.242,white)
        if n[1]<.87 or l<60:continue
        # Five panels around a narrow centre of bluish glazing, punctuated
        # by a shallow vestibule with a shadowed six-column canopy.
        for j in range(-12,13):
            x=l*j/bays
            if abs(j)<3:continue
            for i in range(6):
                y=i*3.62+1.949
                wall.block(x,y-1.07,.149,2.52,.11,.401,'d1d3cc',b=f)
                wall.block(x,y+1.072,.132,2.6,.102,.35,'f5f5ef',b=f)
                for s in (-1.,1.):wall.block(x+s*1.219,y,.067,.098,2.1,.222,'d5d8d5',b=f)
                if j%6==2:wall.block(x,y+1.19,.231,2.312,.05,.17,'fff3d6',(3.,.435),b=f)
            if j in (-11,-8,-5,5,8,11):
                wall.block(x-1.71,11.045,.076,.268,20.478,.336,'d9dcd4')
        wall.block(0.,h+.375,-6.,19.532,.96,13.393,'e9e8e1')
        wall.block(0.,h+1.501,-6.,14.11,1.556,10.857,'dedfd8')
        wall.block(0.,h+2.313,-6.,14.94,.169,11.407,'b5b8af')
        wall.block(.0,12.077,.239,12.931,20.136,1.371,'264354',WINDOW)
        for j in range(-4,5):
            wall.block(j*1.489,12.641,.979,.069,18.811,.173,'728588',STEEL,f)
        for j in range(12):
            wall.block(0.,3.976+j*1.63,.983,12.85,.098,.136,'758a8e',STEEL,f)
        for s in (-1.,1.):
            x=s*7.456
            wall.block(x,11.61,.692,2.194,22.33,2.216,'e6e5db')
            wall.block(x+s*1.241,11.4,.54,.38,21.84,1.55,'c2c8be')
            for sx in (-.565,0.,.565):
                wall.block(x+sx,12.41,1.761,.179,20.024,.195,'f3f0df')
            wall.block(s*12.56,3.643,.73,6.911,7.041,1.682,'a59e93',PLATE)
            for k in (-1,0,1):
                wall.block(s*(12.54+k*2.16),3.35,1.618,1.867,4.905,.222,'334656',WINDOW)
                for t in (-1,1):
                    wall.block(s*(12.54+k*2.16)+t*.889,3.37,1.747,.088,4.856,.131,'aeafa2',STEEL,f)
        wall.block(0.,22.029,1.132,17.64,1.188,2.142,white)
        wall.block(0.,22.683,1.108,18.635,.198,2.519,'acaea2')
        wall.block(0.,6.989,3.77,32.74,1.168,8.616,'aca39a',PLATE)
        wall.block(0.,7.638,3.891,33.24,.272,8.798,'eeeae4')
        wall.block(0.,6.407,7.37,32.57,.066,.217,'ffe1a3',LAMP)
        wall.board(180,0.,6.922,8.096,10.172,.998,lit=.68)
        wall.step(0.,4.09,32.4,8.311,1.067,c='bbb5ac')
        for j in range(8):
            wall.step(.0,8.443+j*.381,32.551+.376*j,.391,1.01-.139*j,c='cdc8bc')
        for x in (-14.41,-10.064,-5.646,5.646,10.064,14.41):
            q=wall.pt(x,6.691)
            wall.m.pole(*q,1.052,5.43,.43,'cecbc3',PLATE,16,.393)
            for y in (1.065,1.345,6.032,6.244):
                wall.m.pole(*q,y,.173,.528,'bdb8af',PLATE,16,.502)
            bake.coll(q,.521,6.5)
        for x in (-3.87,-1.936,0.,1.936,3.87):
            wall.block(x,3.48,1.382,1.918,4.891,.277,'233744',WINDOW)
            for s in (-.91,.0,.91):
                wall.block(x+s,3.44,1.556,.054,4.8,.08,'b0b7b2',STEEL,f)
            for s in (-.08,.08):
                wall.block(x+s,2.642,1.639,.036,.772,.105,'baa78b',STEEL,wall.detail)
            for y in (1.152,4.133,5.869):
                wall.block(x,y,1.555,1.913,.075,.09,'acb2b2',STEEL,f)
        wall.coll_box(.0,1.,32.21,1.494,6.29)
        wall.slab(.0,-.044,45.741,76.9,84.38,'b3b2aa',1,3.44)
        for j in (-1,1):
            for k in range(3):
                wall.slab(j*(11.31+k*7.57),-.032,46.,.26,70.,'848179',1,2.35)
            wall.light(j*6.66,5.77,5.087,1)
            for k in [-1,0,1]:
                wall.slab(j*16.9,-.027,42.+k*8.,31.8,.267,'8a857a',1,3.14)
            # Low flower beds edging the forecourt. Leave the main path open.
            for x,z,sx,sz in [(21.399,69.,17.31,16.89),(32.86,45.,7.924,45.4),(24.89,16.46,11.41,6.8)]:
                if any(q['kind']!='gov' and q['g'].distance(Point(wall.pt(x*j,z)))<max(sx,sz)*.45 for q in w['buildings'] if abs(q['g'].bounds[0]-4050)<130. and abs(q['g'].bounds[1]+70)<130.):continue
                wall.block(j*x,.13,z,sx,.42,sz,'b4aca0',PLATE)
                wall.slab(j*x,.352,z,sx-.394,sz-.394,'7f934a',3,2.4)
                for k in range(int(sx)):
                    t=j*(x-sx*.5+.52+k)
                    wall.prop('flowers',t,z+sz*.5-.59,.337,.978,rank=3)
                wall.coll_box(j*x,z,sx,sz,.383,'soft')
            for i in range(8):
                x,z=j*24.18,21.+i*7.92
                wall.prop('plane'+str(i%3),x,z,.282 if i in (6,7) else -.057,.901+.097*(i%3))
                wall.prop('far_plane',x,z,-.057,1.015,rank=1)
                bake.coll(wall.pt(x,z),.221,6.95,'tree')
                if i%3==1:
                    wall.prop('plaza_pair',j*17.92,z,-.047,1.03)
                    bake.coll(wall.pt(j*17.92,z),.225,5.97)
                    wall.light(j*17.92,5.64,z)
    return g

from civic import plaza
