"""Recreation grounds within the mapped districts. Riverside and lake facilities
are original approximations. Public park photo references do not confirm their position.
"""
from district import *
from streets import point_line,dirat
from shapely.ops import substring
SAND='c9bea7'
COAL='454c4c'
CEDAR='915f41'
LEAF='749342'
WHITE='e3e2d7'
PINE='356363'
COPPER='ab8457'
BRASS='bc985b'
SHINE=(3.,1.291)
BRIGHT=(3.,1.82)
TEXTILE=(8.,.0)
LAKE=BOOK[4]['p']
L_NORMAL=right(twod((-573.22,-365.24),(-450.71,-336.86)))
LAKE_CENTRE=shift(LAKE,L_NORMAL,-14.)
PATH_GRAY='bebbb0'
PITCH='416b51'
PLUM='975a45'
def runstrip(bake,points,width,y=-.045,co='c3beb3',theme=1,plinth=.138,under=.0,cut=None,border='726960',level=2):
    # A single, non-overlapping layer at a bend keeps joins continuous.
    t=LineString(points)
    band=t.buffer(width*.5,quad_segs=7,cap_style='flat',join_style='round')
    body=band.buffer(plinth,quad_segs=5)
    if cut is not None:
        band=band.difference(cut);body=body.difference(cut)
    c=bake.cell(t.interpolate(.5,normalized=True).coords[0],level)
    if plinth>0:c[1].poly(body,y-.007,border,(1.,.0),3.2)
    c[1].poly(band,y,co,(theme,.0),3.0)
    return t
def lamp(bake,p,n=ZD,y=-.061,d=1.,style='park_lamp',cat=3):
    bake.cell(p,2).prop(style,xyz(p,y),n,d)
    bake.coll(p,.139*d,4.02*d)
    bake.meta['light'].append([*pt(p),round(y+3.48*d,3),cat])
def stand_bench(bake,p,d,y=-.062,style='seat'):
    bake.cell(p,2).prop(style,xyz(p,y),d)
    bake.wall(off(p,d,-.816,.0),off(p,d,.816,.0),.944)
def arcpts(o,a,b,r,y=.0,step=2.7):
    count=max(3,ceil(abs(b-a)*r/step))
    return [off(o,(0.,1.),sin(t)*r,cos(t)*r)for t in np.linspace(a,b,count+1)]
def leafpot(bake,p,n=ZD,y=-.056):
    bake.cell(p,2).prop('planter',xyz(p,y),n)
    bake.cell(p,3).prop('flowers',xyz(p,y+.592),n)
    bake.wall(off(p,n,-.533,0.),off(p,n,.533,.0),.722,'soft')
def timber_railing(o,x1,z1,x2,z2,y=.06,ornate=True):
    p=(x1,z1);q=(x2,z2)
    n=max(1,round(math.dist(p,q)/2.34))
    perp=right(twod(o.pt(*p),o.pt(*q)))
    def pp(t,b):
        x,z=mix(p,q,t);return o.at(x,y+b,z)
    for j in range(n+1):
        t=j/n
        m=o.f
        m.box(pp(t,.536),.107,1.138,.107,'61523d',WOOD,perp)
        m.box(pp(t,.129),.156,.179,.153,'584e47',METAL,perp)
        m.box(pp(t,1.122),.193,.07,.163,'8f7155',WOOD,perp)
        if j==n:break
        t1=(j+1)/n;mid=(t+t1)*.5
        for level,width,co,h in [(.168,.079,COAL,.061),(1.044,.151,'8a6147',.097)]:
            m.box(pp(mid,level),math.dist(p,q)/n+.016,h,width,co,WOOD,perp)
        if ornate:
            for k in range(1,10):
                z=mix((t,t),(t1,t1),k/10)[0]
                o.detail.box(pp(z,.61),.026,.887,.038,'534f4b',METAL,perp)
        else:
            for k in range(1,4):
                m.beam(pp(t,.19+k*.2),pp(t1,.19+k*.2),.013,'817b6c',METAL,5)
        if j%3==1:m.box(pp(t,1.174),.112,.051,.117,'ffd68e',BRIGHT,perp)
    o.bake.wall(o.pt(*p),o.pt(*q),1.172+y,'rail')
def lake_deck(o,x,v,w,l,y):
    # The polygon bank stays in place. A walkable raised overlook has its
    # own elevation so that it never activates the river swimming controls.
    access(o,x,v,w,l,y,8,'a17755',-.432)
    for s in (-1,1):
        o.block(x,y-.196,v+s*(l*.5-.066),w+.114,.324,.199,'624c3e',WOOD,b=o.f)
        o.block(x+s*w*.5,y-.097,v,.133,.194,l+.164,'755944',WOOD,b=o.f)
    for k in range(round(w/1.91)+1):
        u=x+w*(k/round(w/1.91)-.5)
        for z in [v+.416*l,v-.171*l]:
            o.f.pole(*o.pt(u,z),-2.12,2.115,.108,'565451',METAL,9)
    for j in range(round(l/.18)):
        o.block(x,y+.003,v+(j/round(l/.18)-.5)*l,w-.15,.009,.013,'493b31',WOOD,b=o.detail)
    timber_railing(o,x-w*.5,v+l*.5,x+w*.5,v+l*.5,y,False)
    for sg in (-1.,1.):
        timber_railing(o,x+w*.5*sg,v+l*.5,x+w*.5*sg,v-l*.38,y,False)
def promenade(o):
    # Light steel-framed pergola with cedar battens. Walkers can pass between bays.
    x0=16.43;z0=-6.13
    access(o,x0,z0,21.891,5.137,.09,1,'b8b09f')
    for j in range(7):
        x=x0+(j-3)*3.347
        for s in (-1.,1.):
            z=z0+s*1.827
            for offs in (-.114,.114):
                o.block(x+offs,1.896,z,.126,3.643,.259,'74513f',WOOD,b=o.f)
                o.block(x+offs,.287,z,.159,.405,.29,COAL,METAL,b=o.f)
                o.beam((x+offs,2.915,z),(x+offs,3.584,z+s*.689),.053,'605447',METAL,o.f)
            o.block(x,3.415,z,.414,.131,.534,'a97744',WOOD,b=o.f)
            o.bake.coll(o.pt(x,z),.185,3.68)
        o.block(x,3.714,z0,.19,.275,5.493,'6a523c',WOOD,b=o.f)
        if j%2==0:
            o.block(x,3.565,z0,.086,.041,2.13,'ffdda5',SHINE,b=o.f)
            o.light(x,3.419,z0,1)
        if j<6 and j!=2:
            stand_bench(o.bake,o.pt(x+1.653,z0-1.36),o.d,.094)
    for s in (-1.,1.):
        o.block(x0,3.513,z0+s*1.863,21.892,.188,.251,'855b3b',WOOD,b=o.f)
    for j in range(81):
        t=j/80
        x=x0+(t-.5)*21.349
        co='905e3d' if j%4 else '875837'
        o.block(x,3.943,z0,.141,.198,5.384+.613*sin(2.*pi*t),co,WOOD,b=o.f)
    for lx in (x0-8.2,x0+8.2):
        leafpot(o.bake,o.pt(lx,z0+1.972),o.d,.096)
    o.bake.meta['event'].append(['lakeside',*pt(o.pt(13.,-6.08)),'廊下的风','水边的木格把午后的影子切成一条条。隔着这片局部湖湾，西面是老城，东北面是去新城的路。'])
def lake_stone(o):
    x=-7.17;z=-3.8
    pl=o.pt(x,z)
    # Low stone tablet with an irregular outline, facing the lakeside path.
    rng=random.Random(1927)
    rows=[]
    for y,s,x0 in [(.0,1.,.0),(.44,1.,.0),(1.334,.97,.0),(1.728,.884,.216),(1.955,.661,.31)]:
        pts=[]
        for i,t in enumerate(angles(14)):
            offx=math.copysign(abs(cos(t))**.56,cos(t))
            offz=math.copysign(abs(sin(t))**.37,sin(t))
            pts.append(o.at(x+x0+offx*2.491*s,y+rng.uniform(-.122,.175)-.035,z+offz*.695*s))
        rows.append(pts)
    for r in range(4):
        for i in range(14):
            j=(i+1)%14;a,b,c,d=rows[r][i],rows[r][j],rows[r+1][j],rows[r+1][i]
            n=unit(cross(vec(a,b),vec(a,d)))
            to=vec(xyz(pl,(a[1]+c[1])*.5),mix(a,c,.5))
            if dot(n,to)<0:n=scale(n,-1.)
            o.f.quad(a,b,c,d,n,rng.choice(['a6a292','b8b09f','aaa495','aea696','b8b2a4']),CEMENT)
    patch(o.f,rows[-1],UP,'b8b0a0',CEMENT)
    o.block(x,.953,z-.684,3.42,.986,.101,'b0a990',CEMENT,b=o.f)
    o.block(x,.951,z-.738,3.04,.867,.027,'695642',CEMENT,b=o.f)
    sign(o.mid,187,*o.at(x,.964,z-.76),3.013,.835,.0,rev(o.d))
    o.coll_box(x,z,4.738,1.291,1.94)
    for i in range(16):
        t=.35+i*.314
        p=o.pt(x+2.584*cos(t),z+sin(t)*.954)
        o.mid.prop('groundcover',xyz(p,-.046),t,.674)
        if i%3!=1:o.near.prop('flowers',xyz(p,-.038),t,.812)
    o.light(x,.711,z-1.545,2)
def lake(bake,w):
    n=L_NORMAL
    o=Place(bake,LAKE,n,6)
    water=w['water'];road=w['surface']['bed']
    sh.prepare(road);sh.prepare(water)
    rng=random.Random(124)
    # Line between two existing vertices of the water polygon.
    mask=sh.union_all([water.intersection(box(-690,-527,-392,-278)),road.intersection(box(-690,-527,-392,-278))])
    lo,hi=-56.41,66.78
    o.slab(5.2,-.051,-5.836,122.98,10.784,'b1ad9d',1,3.73)
    o.slab(5.2,-.047,-9.89,122.946,2.38,'b9b39f',2,3.8)
    o.slab(5.2,-.034,-10.142,122.9,2.363,'964b38',9,3.793)
    for v in (-11.206,-9.079):o.slab(5.2,-.026,v,122.93,.075,'eadaba',9)
    for j in range(18):
        u=-52.7+j*6.756
        o.slab(u,-.026,-10.152,3.56,.061,'e3c387',9)
    o.block(4.948,-.432,-.372,123.29,.856,.711,'706960',CEMENT,b=o.f)
    for i in range(58):
        xx=-55.73+i*2.124
        o.block(xx,-.028,-.404,2.111,.119,.718,'bfb8a8',CEMENT,b=o.f)
    # Two outlooks, a shade structure, a greenway painted in oxide red.
    for x,wid,v,depth,y in [(-.111,10.35,.975,8.23,.087),(-35.43,12.19,1.02,9.16,.13),(42.6,9.94,.626,8.42,.107)]:
        lake_deck(o,x,v,wid,depth,y)
        for sign0 in (-1,1):
            o.mid.prop('beach_lamp',o.at(x+sign0*(wid/2.-.72),y,v-3.177),n,.782)
            o.bake.coll(o.pt(x+sign0*(wid/2.-.72),v-3.177),.112,1.13)
    for l,r in [(lo,-41.51),(-29.37,-5.286),(5.064,37.61),(47.56,hi-.526)]:
        timber_railing(o,l,-.46,r,-.46,-.021,False)
    promenade(o);lake_stone(o)
    # Real road connection from the northwest bend to both ends of the path.
    us=[(-444.88,-416.29),(-449.1,-408.43),(-458.31,-405.88),(-469.33,-407.62),(-477.57,-409.07),(-490.64,-402.75),(-512.73,-388.339),(-515.02,-374.2),o.pt(-.111,-7.8)]
    path=runstrip(bake,us,3.881,-.026,'b7b3ac',1,.229,cut=mask)
    foot=[(-543.23,-481.6),(-540.,-449.52),(-551.96,-418.49),(-553.1,-398.64),(-550.43,-381.234),o.pt(-34.,-7.965)]
    trail=runstrip(bake,foot,3.253,-.03,'c9bfaa',2,.195,cut=mask)
    loop=[o.pt(-56.14,-10.23),o.pt(-63.5,-14.66),(-588.,-396.6),(-565.,-429.),(-552.,-430.),(-521.7,-411.7),(-498.,-419.6),(-485.1,-442.9),(-467.34,-448.66),(-461.85,-422.),(-451.,-397.6),o.pt(66.,-10.2)]
    bike=runstrip(bake,loop,2.299,-.027,'964d39',9,.144,cut=mask,border='eae1cb')
    for a in [path,trail,bike]:
        for j,t in enumerate(np.arange(4.,a.length-5.,13.43)):
            q=point_line(a,t);tangent=dirat(a,t)
            p=shift(q,right(tangent),2.846)
            if water.intersects(Point(p).buffer(2.)) or road.intersects(Point(p).buffer(2.)):continue
            if min(pa.distance(Point(p)) for pa in (path,trail,bike))<2.1:continue
            if j%3!=1:lamp(bake,p,left(tangent))
            else:stand_bench(bake,p,left(tangent))
    for x in [-52,-44,-25.6,-17.4,-11.476,3.84,29.6,35.34,49.57,62.0]:
        if x not in (-44,3.84,35.34):
            stand_bench(bake,o.pt(x,-4.486),n)
            leafpot(bake,o.pt(x+1.931,-4.478),n)
        lamp(bake,o.pt(x,-7.895),n,.0,.974)
    for i in range(12):
        x=-50.+i*9.84
        if abs(x)<5 or -39<x<-26 or 7<x<14:continue
        p=o.pt(x,-13.739+rng.uniform(-1.144,.572))
        if min(pa.distance(Point(p)) for pa in (path,trail,bike))<2.24:continue
        bake.cell(p,2).prop('willow' if i%3==0 else 'plane'+str(i%3),xyz(p,-.081),i,rng.uniform(.76,1.2))
        bake.coll(p,.193,4.93,'tree')
    keep=sh.union_all((path.buffer(4.22),trail.buffer(3.7),bike.buffer(3.45),rect(o.pt(4.,-5.),n,130.416,21.444),mask))
    sh.prepare(keep)
    used=[]
    for j in range(306):
        p=(rng.uniform(-642,-410),rng.uniform(-510.,-331.))
        at=Point(p)
        if keep.covers(at) or road.intersects(at.buffer(2.28)) or water.intersects(at.buffer(1.421)):continue
        if any(math.dist(q,p)<5.4 for q in used):continue
        used.append(p)
        t=rng.choice(('plane0','plane1','plane2','poplar0','poplar1','willow'))
        bake.cell(p,2).prop(t,xyz(p,-.072),j*1.24,rng.uniform(.71,1.26),rng.choice(('f3eed8','dedfc2','eadfb5','cdd8b2','fdf1d0')))
        bake.coll(p,.167,5.36,'tree')
        for k in range(5):
            q=shift(p,(cos(j+k*1.22),sin(j+k*1.22)),rng.uniform(.54,2.277))
            if keep.contains(Point(q)):continue
            bake.cell(q,3).prop(rng.choice(('shrub','groundcover','groundcover','flowers')),xyz(q,-.065),j*.98,rng.uniform(.747,1.241))
    for j in range(121):
        x=rng.uniform(-55.7,66.3)
        if -43<x<-28 or -6<x<6 or 35<x<48:continue
        p=o.pt(x,rng.uniform(.56,1.65))
        bake.cell(p,3).prop('reed',xyz(p,-.97),rng.uniform(.0,TAU),rng.uniform(.71,1.198))
    bake.meta['event'].append(['ri_yue',*pt(o.pt(-3.84,-5.045)),'日月湖的北岸','城与城之间的一片湖湾。这里可以看水、拍照。想游泳，去地图上标着浮圈的沱滨水岸。'])
    bake.meta['park_walk'].extend([line(t) for t in [path,bike,trail,LineString([o.pt(-53.,-6.71),o.pt(64.,-6.71)])]])
    bake.meta['overlook'].append([*pt(LAKE),*pt(n,6)])


def low_shore(bake,w):
    # Use the two actual northern polygons. The coast beyond the playable
    # envelope is a silhouette, and the south basin stays out of the build.
    r=next(a for a in w['water_raw'] if a['name']=='日月湖')
    rng=random.Random(7315)
    shore=w['water'];sh.prepare(shore)
    bed=w['surface']['bed'];sh.prepare(bed)
    count=0
    for basin in parts(r['g']):
        if basin.area<50000 or basin.distance(Point(LAKE))>180:continue
        outline=LineString(basin.exterior.coords)
        t=.0
        while t<outline.length:
            t+=rng.uniform(4.221,8.934)
            q=point_line(outline,min(t,outline.length-.015))
            tangent=dirat(outline,min(t,outline.length-.016))
            nn=right(tangent)
            if shore.contains(Point(shift(q,nn,1.23))):nn=rev(nn)
            dist=math.dist(q,LAKE)
            if dist<115 or LIMIT.contains(Point(q)):continue
            for j in range(rng.choice((2,2,3))):
                p=shift(q,nn,rng.uniform(1.,4.35)+j*7.56)
                if shore.covers(Point(p)) or bed.intersects(Point(p).buffer(2.11,quad_segs=3)):continue
                if LIMIT.covers(Point(p)):continue
                hgt=1.09+.187*sin(t*.053)+.113*sin(t*.084+.31)+rng.uniform(-.36,.34)+j*.135
                co=rng.choice(['9daf94','a2c29a','99aa8a','abc2bc','c6cca6','9db5a7','bad3c0','b7cca4'])
                c=bake.cell(p,5)
                c.prop('far_tree',xyz(p,-.07),rng.random()*TAU,(hgt*rng.uniform(.81,1.47),hgt,hgt),co)
                count+=1
                if j==0 and rng.random()<.72:
                    u=shift(p,nn,-1.01)
                    c.prop('far_tree',xyz(u,-1.71),rng.random()*TAU,(.811,.48,.825),'b5c1a2')
    bake.meta['far_bank'].append(dict(key=r['fid'],silhouettes=count,note='日月湖北部两个水面的非游玩对岸乔木，仅作远景'))
def carved_bridge(o,x,a,b,y=.187):
    # Sculpted limestone balustrade; raised caps, floral plugs and open panels.
    count=max(1,round((b-a)/1.97))
    span=(b-a)/count
    for i in range(count+1):
        z=a+span*i
        for ht,dy,r,col in ((.533,1.09,.137,'d2d0c1'),(.139,.265,.164,'b7b5a9'),(.287,.069,.155,'dad8cc'),(1.087,.087,.168,'acaea6'),(1.164,.093,.197,'d3d0c8')):
            o.block(x,y+ht,z,2.*r,dy,2.*r,col,CEMENT,b=o.f)
        o.f.pole(*o.pt(x,z),y+1.188,.086,.182,'adae9c',CEMENT,8,.089)
        o.f.sphere(o.at(x,y+1.323,z),.106,.089,.106,'d9d5c8',CEMENT,9,6)
        if i==count:break
        for h,wide,tall,col in ((.162,.199,.316,'acaca2'),(.344,.214,.127,'d0cfc5'),(.926,.176,.132,'c5c4b8'),(1.024,.218,.079,'e1dcd0')):
            o.block(x,y+h,z+span*.5,wide,tall,span,col,CEMENT,b=o.f)
        for j in (1.,2.,3.,4.,5.):
            at=z+span*j/6.
            o.block(x,y+.617,at,.081,.561,.089,'cbc7b7',CEMENT,b=o.f)
            o.block(x,y+.64,at,.126,.199,.124,'dbd7cd',CEMENT,b=o.f)
        for j in (-1,1):
            o.f.sphere(o.at(x+j*.112,y+.197,z+span*.5),.034,.083,.386,'c2c1b8',CEMENT,8,4,d=o.d)
    o.bake.wall(o.pt(x,a),o.pt(x,b),y+1.23,'rail')
def gate_banks(bake,w):
    from east_gate import PASS_X,HALF
    g=Place(bake,DONG_GATE,EAST_OUT,6)
    rng=random.Random(7791)
    hulls=STRtree([b['g'] for b in w['buildings'] if b['kind']!='gate_side' and b['g'].distance(Point(DONG_GATE))<88.])
    pool=w['water']
    for s in (-1,1):
        # Extend the mapped sidewalk over the stream to both side portals.
        access(g,s*6.743,11.74,3.356,13.296,.187,1,'c2bcad',-.41)
        access(g,s*6.758,19.23,3.192,1.789,.118,1,'bbb6a6')
        access(g,s*6.739,-7.35,3.182,4.31,.156,1,'b0ada3')
        carved_bridge(g,s*8.34,5.315,18.148)
        g.block(s*8.294,-.358,11.785,.481,.79,13.356,'938f82',(17.,0.),b=g.f)
        for v in (6.398,16.38):
            g.block(s*8.31,-.868,v,.722,1.871,1.624,'928f84',(17.,0.),b=g.f)
        for j in range(9):
            v=5.61+j*1.527
            g.block(s*6.654,.194,v,2.875,.013,.023,'857e73',CEMENT,b=g.detail)
        for at in (s*16.981,s*24.04,s*31.851):
            v=-at*.16+3.948
            if pool.contains(Point(g.pt(at,v))):continue
            g.block(at,.136,v,.731,.198,.38,'5c5c55',METAL,b=g.f)
            g.block(at,.251,v,.587,.051,.25,'fad192',SHINE,b=g.f)
            g.light(at,.384,v,2)
        # Low coping follows the actual stream edge. Gaps at bridge landings.
        stations=[]
        for j in range(73):
            x=s*(8.488+j*1.128)
            ab=LineString([g.pt(x,-4.),g.pt(x,36.)])
            chunks=list(parts(ab.intersection(pool),'LineString'))
            if not chunks:break
            edge=max(chunks,key=lambda a:a.length)
            u,t=sorted(ab.project(Point(z))-4. for z in (edge.coords[0],edge.coords[-1]))
            stations.append((x,u,t))
        for j,((x,u,t),(xx,uu,tt)) in enumerate(zip(stations,stations[1:])):
            for k,(a,b) in enumerate(((u,uu),(t,tt))):
                outward=1 if k else -1
                p=g.pt(x,a+.175*outward);q=g.pt(xx,b+.175*outward)
                if math.dist(p,q)>2.45:continue
                f=right(twod(p,q));m=mix(p,q,.5)
                if j<33 or k==1:
                    g.f.box(xyz(m,-.285),math.dist(p,q)+.013,.715,.33,'837c69',(17.,0.),d=f)
                    g.f.box(xyz(m,.085),math.dist(p,q)+.031,.124,.432,'c5bfae',CEMENT,d=f)
                if rng.random()<.697:
                    v=a-rng.uniform(.27,.717)*outward
                    p=g.pt(x,v)
                    g.mid.prop('reed',xyz(p,-.922),rng.random()*TAU,rng.uniform(.587,.992),'c8bb8b')
                if k==0:continue
                p=g.pt(x,a+rng.uniform(.676,1.28))
                if hulls.query(Point(p),predicate='dwithin',distance=.94).size:continue
                g.mid.prop(rng.choice(['groundcover','shrub','bedgreen']),xyz(p,-.058),rng.random()*TAU,rng.uniform(.76,1.25))
                if j%9==6 and not hulls.query(Point(p),predicate='dwithin',distance=2.72).size:
                    q=g.pt(x,a+2.2)
                    if not hulls.query(Point(q),predicate='dwithin',distance=1.85).size:
                        g.mid.prop('willow',xyz(q,-.065),rng.random()*TAU,rng.uniform(.75,1.162),'e5deb4')
                        bake.coll(q,.18,4.22,'tree')
                if j%15==1 and j<44:g.near.prop('flowers',xyz(p,-.02),rng.random()*TAU,.91)
        # A quieter line of wall lamps on the inner face.
        for x in (8.94,12.65):
            g.block(s*x,2.533,-HALF-.183,.161,.893,.435,'594e3d',METAL,b=g.f)
            g.block(s*x,2.875,-HALF-.302,.221,.084,.622,'776757',METAL,b=g.f)
            g.prop('lantern',s*x,-HALF-.514,2.295,.67,q=-1)
            g.light(s*x,2.361,-HALF-.868,2)
    bake.meta['gate_walk'].extend([[[*pt(g.pt(i*u,v))] for v in (-9.,-5.,.0,5.,19.)] for u in (PASS_X,) for i in (-1,1)])

