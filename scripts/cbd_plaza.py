"""The CBD lakefront and the public outdoor space between two towers.
Layout follows the 2025 visual observations at E19. The detail work, lamps
and surface patterns are original and the dimensions remain estimates.
"""
from cbd_scene import *
from parks import lamp,stand_bench,leafpot
from greens import record,mosaic
from district import access
from streets import dirat,point_line
from shapely.ops import substring
at=site.at
D=site.D
E=site.E
oval=site.oval
rect=site.rectangle
R=math.radians
STONE0='bebcb4'
BRONZE='725646'
RED='ae455b'
GOLDEN='ffd89c'
FLOOR=-.061
def lane(*args):
    return LineString([at(x,z)for x,z in args])
def colonnade(bake):
    # Low staircase open on all four sides. The rectangular footprint matches
    # the stepping volume on each tread. No vertical collision across the steps.
    o=Place(bake,at(0,-22),D,5)
    for j in range(6):
        wid,l=19.-j*.948,25.72-j*1.13
        access(o,0.,-1.,wid,l,.086+.145*j,1,'d7d3c7',FLOOR if not j else .086+.145*(j-1)-.011)
        for side in (-1.,1.):
            o.block(.0,.066+.145*j,side*(l*.5+.003)-1.,wid-.124,.032,.026,'bba68c',METAL,o.f)
            if j%3==2:
                o.block(.0,.027+.145*j,side*(l*.5+.018)-1.,wid-4.,.033,.029,'ffdba3',GLOW,o.f)
    centre=o.p
    bake.coll(centre,3.186,4.08)
    bake.coll(centre,1.853,41.8)
    m=bake.cell(centre,0)[0]
    rings=[(.78,3.22,.32,3.17,'867e74'),(1.1,3.145,.37,2.961,'9b897a'),
           (1.47,2.946,.56,2.355,'605b59'),(2.03,2.38,1.09,2.31,'564c47'),
           (3.12,2.4,.19,2.4,'ba9067'),(3.31,2.219,28.91,1.758,'444247'),
           (32.22,1.846,1.71,2.018,'5c5b59'),(33.93,2.084,.212,2.146,'be9a72'),
           (34.142,2.134,.79,2.371,'7c7664'),(34.932,2.481,.243,2.481,'e4d8bf')]
    for y,r,h,t,col in rings:m.pole(*centre,y,h,r,col,METAL,16,t)
    # Fluted vertical cladding and a pierced crown of curved fins, open in
    # silhouette from the whole promenade. No inferred names or inscriptions.
    def point(t,y,r):
        return xyz(at(cos(t)*r,sin(t)*r,centre),y)
    for j in range(16):
        a=2*pi*j/16
        m.beam(point(a,3.34,2.203),point(a,32.198,1.778),.089,'746a5c',METAL,6)
        if j%2==0:
            m.beam(point(a,4.,2.294),point(a,32.,1.851),.029,'efbf82',(3.,.61),4)
        if j%2==1:continue
        prev=point(a,35.17,2.138)
        for k in range(1,13):
            t=k/12.
            p=point(a+t*.385,35.17+7.32*t,2.138*(1.-t)+.61*t+1.698*sin(pi*t))
            m.beam(prev,p,.163,'bcab89' if j%4 else 'e5dfca',METAL,7)
            if k<12:m.beam(prev,p,.041,GOLDEN,GLOW,4)
            if k in (5,10):
                p2=point(a+t*.385+pi/4.,35.17+7.32*t,2.138*(1.-t)+.61*t+1.698*sin(pi*t))
                m.beam(p,p2,.081,'8e7b60',METAL,6)
            prev=p
    m.pole(*centre,42.41,.24,.665,'edd6a7',NIGHT,12,.347)
    m.pole(*centre,35.21,4.21,.246,'fff0cf',GLOW,8,.04)
    for y in (3.314,11.23,20.7,29.48,32.184,34.36):
        r=2.254-(min(y,32.)-3.31)*.0159
        if y>33:r=2.228
        o.f.pole(*centre,y,.078,r,'c7ad84',METAL,24)
    for side in (-1,1):
        for z in (-7.654,5.65):
            q=o.pt(5.65*side,z)
            o.f.pole(*q,.78,.125,.296,'625b53',METAL,12)
            o.f.pole(*q,.9,.073,.228,'ffce85',GLOW,12)
            bake.meta['light'].append([*pt(q),1.042,1])
def edge(bake,path):
    """Open horizontal rails follow the dry bank. Segments never cross a lane."""
    if path.length<1.:return
    n=max(1,round(path.length/2.31))
    for j in range(n+1):
        p=point_line(path,path.length*j/n)
        tangent=dirat(path,path.length*j/n)
        m=bake.cell(p,2)[0];d=bake.cell(p,3)[0]
        m.box(xyz(p,.47),.091,1.08,.088,'4a5351',METAL,d=tangent)
        m.box(xyz(p,.027),.192,.207,.192,'686967',METAL,d=tangent)
        if j%4==0:m.box(xyz(p,.972),.132,.06,.132,'ffe7aa',NIGHT,d=tangent)
        if j==n:break
        q=point_line(path,path.length*(j+1)/n)
        for y,r,col,m0 in ((1.,.073,'8b6e55',m),(.096,.042,'5f605d',m),(.408,.018,'777870',d),(.646,.018,'777870',d),(.832,.018,'777870',d)):
            m0.beam(xyz(p,y),xyz(q,y),r,col,METAL,6)
        bake.wall(p,q,1.044,'rail')
def island(bake,s,x,z,length,width,angle,kind,rng):
    # A garden bed shaped as two unequal arcs. Branching walkways between
    # separate leaves, with flush edging for a continuous walking surface.
    t=np.linspace(.0,1.,20)
    pts=[]
    for hand in (1,-1):
        for v in (t if hand>0 else t[::-1])[:-1]:
            u=(v-.5)*length
            a=(.385+hand*.11)*width*sin(pi*v)**.875*hand
            b=width*.179*sin(pi*v)
            k=R(angle)
            pts.append(at(s*(x+u*sin(k)+(a+b)*cos(k)),z+u*cos(k)-(a+b)*sin(k)))
    g=Polygon(pts)
    if not g.is_valid:g=mainpart(clean(g))
    mosaic(bake,g.buffer(.391),-.045,'908878',1)
    mosaic(bake,g.buffer(.208),-.035,'dad3bf',1)
    mosaic(bake,g,-.025,'628042' if kind else '717f43',3,2.74)
    inner=g.buffer(-.94)
    mosaic(bake,inner,-.018,'973b52' if kind else '93a34a',3,2.37,2)
    x0,z0,x1,z1=g.bounds
    for iz,z1p in enumerate(np.arange(z0,z1,.94)):
        for ix,x1p in enumerate(np.arange(x0,x1,.934)):
            q=(x1p+rng.uniform(-.214,.214),z1p+rng.uniform(-.24,.24))
            if not inner.covers(Point(q)):continue
            if rng.random()<.397:bake.cell(q,3).prop('flowers',xyz(q,-.055),rng.random()*math.tau,rng.uniform(.79,1.24))
    return g
def curve(radiusx,radiusz,a,b,steps=104):
    return LineString([at(sin(t)*radiusx,64.-cos(t)*radiusz)for t in np.linspace(R(a),R(b),steps)])
def buoy_decks(bake):
    # The bright blue rectangles are offshore scenic accents in E19 00:07.
    # Floating craft are fixed to the water and never act as swimming entries.
    for ix,x,z,dx,dz in [(0,-31,23,20.,9.),(1,1.,95.,27.,4.8)]:
        o=Place(bake,at(x,z),twod(at(0,0),at(.32 if ix==0 else -.07,1)),1)
        o.block(0.,-.535,0.,dx,.44,dz,'436f86',METAL)
        o.block(0.,-.287,0.,dx-.09,.081,dz-.082,'4086bb',METAL)
        for j in range(round(dx/1.24)):
            o.block(.54-dx/2.+j*1.24,-.24,.0,.019,.012,dz-.13,'2a637c',METAL,o.f)
        for s in (-1,1):
            o.block(.0,-.295,dz*.5*s,dx,.096,.159,'84bcc8',METAL)
            if ix:continue
            for k in range(5):
                u,v=-7.89+k*3.78,2.36*s
                o.block(u,.08,v,2.41,.686,1.53,'ad5a36' if (s+k)%2 else 'a52d42',METAL,o.f)
                o.block(u,.446,v,2.55,.127,1.71,'f8cd9e',METAL,o.f)
                for t in (-1.,1.):
                    o.f.pole(*o.pt(u+t*1.14,v),.47,1.39,.049,'f7f2ed',METAL,5)
                o.block(u,1.85,v,2.836,.134,2.011,'eacc85' if k%2 else 'cf5a54',METAL,o.f)
def court_wings(bake,safe):
    # Faceted light paving on the promenade. Direct lines through the towers
    # lead to the two real roads. A semicircular green finger indents the north.
    west=rect(site.WEST,113.,124.).union(rect(at(-102,-81),87.,22.))
    east=rect(site.EAST,79.,103.).union(rect(at(94,-81),89.,22.))
    fore=rect(at(0.,-80.),121.,173.)
    north=sh.union_all([oval(at(0.,-152.),19.68,20.052),rect(at(0.,-165.),39.36,27.42)])
    west=west.union(rect(at(-158.,-142.),12.,55.))
    east=east.union(rect(at(107.,-142.),12.,55.))
    def inset(v):return 54.-14.*math.cos((v+113.)/78.*pi) if v<-35. else 68.
    pts=[at(s*inset(z),z)for s in (1,-1) for z in np.linspace(-170.,-12.,34)[::s]]
    axial=fore.intersection(Polygon(pts))
    wings=sh.union_all([axial,west,east,rect(at(0,-80),153.,23.),rect(at(0,-11),111.,22.)]).intersection(safe).difference(north)
    cross=rect(at(0,-80),291.,17.).intersection(wings)
    side=sh.union_all([west,east]).difference(axial).intersection(safe)
    mosaic(bake,wings,FLOOR,'bcbab1',1,3.2)
    mosaic(bake,side,-.053,'a2a39e',2,3.8)
    mosaic(bake,axial.intersection(wings),-.052,'c8c9c3',1,4.4)
    mosaic(bake,cross,-.049,'bebfbc',1,2.92)
    mosaic(bake,north.buffer(.57).difference(north).intersection(wings),-.042,'95836c',1,2.7)
    ring=curve(91.8,71.8,-120.,120.,176)
    pink=sh.union_all([ring.buffer(2.54,cap_style='round'),
        oval(at(0.,.35),22.,18.,42),
        *[oval(at(x*93.,51.),10.53,11.05).difference(oval(at(x*93.,51.),4.,4.3)) for x in [-1,1]]]).intersection(safe)
    shore=sh.union_all([ring.buffer(4.553),oval(at(0.,-1.),26.,18.),pink.buffer(1.13)]).intersection(safe)
    spurs=[lane((-86,48),(-93,77),(-105,90)),lane((94,40),(99,81),(111,76)),
        lane((-98,-35),(-78,-24),(-76,-9),(-74,10),(-82,36)),lane((88,-51),(75,-42),(71,-24),(75,7),(88,36))]
    paths=sh.union_all([path.buffer(1.73)for path in spurs]).intersection(safe)
    mosaic(bake,paths,-.0534,'c9b9a4',2)
    mosaic(bake,shore,-.049,'c5b1a0',1,3.63)
    mosaic(bake,pink,-.04,RED,9,3.34)
    mosaic(bake,pink.buffer(-.145,quad_segs=3).boundary.buffer(.057,quad_segs=3),-.031,'ead8bf',9,3.16,2)
    word=ring.difference(oval(at(.0,.0),20.1,17.)).intersection(safe)
    record(bake,sh.union_all([wings,shore,paths]))
    for path in [word,*spurs,lane((-112,-81.),(75,-81.)),*[lane((u*25,-163.),(u*11.,-126.),(u*8.,-59.),(u*14,-41.),(u*14.,-10.))for u in [-1,1]]]:
        for p in parts(path.intersection(safe),'LineString'):
            if p.length>9.:bake.meta['park_walk'].append(line(p))
    # Pavement has dark granite bands left and right and shallow saw cuts.
    panels=[]
    for s in (-1.,1.):
        panels.extend([rect(at(s*x,-74.),width,144.) for x,width in ((.49,.14),(8.,.2),(9.,.075),(48.,.14))])
        for x in (-33.,-9.,15.):panels.append(rect(at(s*134.,x-77.),89.,.121))
    for z in range(-159,-36,12):
        panels.extend([rect(at(.0,z+delta),425.,width)for delta,width in ((.0,.177),(.34,.06))])
    mosaic(bake,sh.union_all(panels).intersection(wings).difference(shore),-.042,'897f72',1,3.1,2)
    return wings,north,ring,shore,paths
def playground(bake,safe):
    rng=random.Random(1013)
    pad=sh.union_all([oval(at(122.,31.),15.3,16.48),oval(at(136.,23.),15.,11.)]).intersection(safe)
    record(bake,pad)
    mosaic(bake,pad,FLOOR,'447d9f',9,4.1)
    mosaic(bake,pad.buffer(-.788).boundary.buffer(.123),-.053,'e5ddbe',9,4.1)
    for x,z,r,t in [(121,22,4.51,'548fb5'),(137,27,5.67,'489b94'),(119,36,6.1,'5fa99d'),(133,19,2.21,'cf9452')]:
        mosaic(bake,oval(at(x,z),r,r).intersection(pad),-.048,t,9,3.2)
    for x,z,f in [(119.,36.,1.),(123.,34.4,.899),(116.,30.,.759),(138.,28.,.88)]:
        p=at(x,z);m=bake.cell(p,2)[0];d=bake.cell(p,3)[0]
        m.pole(*p,-.06,2.721*f,.124,'318782',METAL,9)
        m.pole(*p,2.257*f,.11*f,1.311*f,'d6b17a',METAL,15)
        m.pole(*p,2.363*f,.507*f,1.317*f,rng.choice(('e4714d','edb660','ffcf8a','63b1bd')),METAL,15,.121*f)
        bake.coll(p,.149,3.02*f)
        for j in range(6):
            t=(2*pi*j/6.)
            d.beam(xyz(p,2.62*f),xyz(at(cos(t)*1.22*f,sin(t)*1.22*f,p),2.304*f),.036,'eee3c8',METAL,6)
    for a in [0.,1.,2.,3.,4.]:
        q=at(129.6+a*2.,19.+1.5*sin(a))
        m=bake.cell(q,2)[0]
        m.pole(*q,-.076,.39,.439,'c07243' if a%2 else '35a0b0',METAL,14,.346)
        m.pole(*q,.314,.079,.395,'f9d477',METAL,14)
        bake.coll(q,.462,.414)
    return pad
def stars(bake,w):
    # Paving sections leave the riverbank, the public roads and all secondary
    # footprints undisturbed. Furnishings stay clear of the actual entrances.
    court=Polygon([(5122,-2989),(5340,-2982),(5320,-2812),(5224,-2806),(5149,-2872)])
    homes=sh.union_all([r['g']for r in w['buildings']if r['g'].intersects(court.buffer(20.))])
    street=w['surface']['bed'].intersection(court.buffer(3.))
    wet=w['water'].intersection(court.buffer(2.))
    walk=court.difference(sh.union_all([homes.buffer(-.11),wet,street]))
    record(bake,walk)
    mosaic(bake,walk,-.062,'c6bdad',1,4.14)
    placed=[]
    def clear(q,r):
        if not walk.covers(Point(q).buffer(r)) or any(math.dist(q,p)<r+k for p,k in placed):return False
        placed.append((q,r))
        return True
    for k in site.CITYSTAR:
        shape=site.ALL[k]['g']
        c=site.ALL[k]['centre']
        ring=shape.buffer(5.664,quad_segs=5)
        mosaic(bake,ring.intersection(walk),-.054,'a2a29d',1,3.66)
        for i in (.824,4.91,5.38,7.97,10.72):
            line0=shape.buffer(i,quad_segs=4).boundary.buffer(.191 if i>7 else .084)
            mosaic(bake,line0.intersection(walk),-.042,'877766'if i<5. else '998977',1,3.78)
        front=at(0.,-site.ALL[k]['d']*.5,c)
        for d,w0,col in [(0.,10.4,'9a978c'),(.344,9.393,'c7bfae'),(1.006,6.7,'bdb5a4')]:
            mat=rect(at(0.,-12.4,front),w0,24.96-2.*d)
            mosaic(bake,mat.intersection(walk),-.039+d*.004,col,1,3.5)
        for j in (-1,1):
            for z in (-6.2,-17.6,-25.2):
                p=at(7.077*j,z,front)
                if clear(p,.8):lamp(bake,p,D,-.062,1.024)
                p=at(9.123*j,z,front)
                if clear(p,1.682):stand_bench(bake,p,E if j<0 else rev(E))
            for x in (11.84,21.96,32.08):
                p=at(j*x,-11.3,front)
                if not clear(p,3.21):continue
                leaf=Point(p).buffer(2.52,quad_segs=16)
                mosaic(bake,leaf,-.037,'837161',1,3.41)
                mosaic(bake,leaf.buffer(-.294),-.031,'6b8045',3,2.64)
                bake.cell(p,2).prop('plane1',xyz(p,-.052),j*x,.956)
                bake.cell(p,1).prop('far_plane',xyz(p,-.067),j*x,.956)
                bake.coll(p,.196,5.7,'tree')
                for a in range(6):
                    q=at(1.3*sin(a*1.047),1.3*cos(a*1.047),p)
                    bake.cell(q,3).prop('shrub',xyz(q,-.053),a,.719)
        for d in (-6.51,6.51):
            q=at(d,-3.1,front)
            if clear(q,.62):
                bake.cell(q,2).prop('bollard',xyz(q,-.054),D)
                bake.coll(q,.146,.814)
    print('citystar plaza',round(walk.area),'placements',len(placed))
def square(bake,w):
    rng=random.Random(8172)
    extent=rect(at(15.,-4.),524.,345.)
    water=w['water'].intersection(extent.buffer(2.))
    streets=w['surface']['bed'].intersection(extent.buffer(2.))
    houses=sh.union_all([b['g'] for b in w['buildings']if b['g'].intersects(extent)])
    safe=extent.difference(sh.union_all([water.buffer(.115),streets,houses.buffer(-.216)]))
    wings,north,ring,shore,paths=court_wings(bake,safe)
    play=playground(bake,safe)
    colonnade(bake)
    buoy_decks(bake)
    events=[('cbd_column',at(0.,-30.),'仰看塔冠','站在浅色台阶上，朝西越过花坛看过去。幕墙一直铺到塔顶，在最上面才露出两片斜切的天光。'),
            ('cbd_bank',at(35.,-2.),'一弯胭脂色','傍晚的水边适合散步。沿着红道往南看，对面白色的线绕过两座圆楼，又接上弯弯的楼板。')]
    for key,p,name,note in events:
        assert safe.contains(Point(p)),(key,p)
        bake.meta['event'].append([key,*pt(p),name,note])
    reserve=sh.union_all([play,paths,shore,wings,houses,water,streets]).buffer(1.65)
    sh.prepare(reserve)
    taken=[(p,3.42) for _,p,*_ in events]+[(at(-18.,-9.),3.16)]
    def choose(q,r):
        if not safe.contains(Point(q)) or water.distance(Point(q))<1.12 or streets.distance(Point(q))<.83 or houses.distance(Point(q))<1.15:return False
        if any(math.dist(q,a)<d+r for a,d in taken):return False
        taken.append((q,r))
        return True
    def tree(q,scale1,trim=False):
        if not trim and reserve.contains(Point(q)):return
        if not choose(q,2.13*scale1):return
        k=rng.choice(('poplar1','plane1','plane2','plane0')) if water.distance(Point(q))>22. else rng.choice(('willow','willow','plane2'))
        tint0=rng.choice(('f8f1d4','fdf1ce','f6eacf','eceacc','d5daba','f2e7ca'))
        rot=rng.random()*math.tau
        bake.cell(q,2).prop(k,xyz(q,-.062),rot,scale1,tint0)
        family='plane' if 'plane' in k else 'poplar' if 'poplar' in k else 'willow'
        bake.cell(q,1).prop('far_'+family,xyz(q,-.078),rot,scale1,tint0)
        bake.coll(q,.196*scale1,5.76,'tree')
        if trim:
            leaf=oval(q,1.37,1.12,16)
            mosaic(bake,leaf.buffer(.178),-.026,'857b6a',1,2.4,2)
            mosaic(bake,leaf,-.019,'6a7e3c',3,2.4,2)
            for a in np.linspace(0,pi*2.,5,endpoint=False):
                p=at(.782*cos(a),.674*sin(a),q)
                bake.cell(p,3).prop('shrub',xyz(p,-.058),a,.713)
    for s in (-1.,1.):
        front=rev(E) if s>0 else E
        for x,z,l,beta,angle in [(20.,-114.,9.,4.2,-17),(21.,-94.,20.2,9.4,8),(28.3,-71.,17.2,9.,15.),
                                (24.,-53.65,15.,10.,-34.),(37.44,-62.76,14.66,6.75,-6.)]:
            island(bake,s,x,z,l,beta,angle,z<-82 or z>-56,rng)
        for x in np.arange(23.6,45.,2.8):
            q=at(s*x,-158.)
            if choose(q,.213):
                bake.cell(q,2).prop('bollard',xyz(q,-.052),D)
                bake.coll(q,.17,.926)
        for i,z in enumerate([-141.,-119.,-97.,-66.,-43.,-20.]):
            q=at((35.1 if z<-90 else 48.)*s,z)
            if choose(q,1.131):
                bake.cell(q,2).prop('plaza_pair',xyz(q,-.056),front)
                bake.coll(q,.21,5.971)
                bake.meta['light'].append([*pt(q),5.54,0])
            if i in (0,2,4,5):
                b=at((34.8 if z<-90 else 47.3)*s,z+3.04)
                if choose(b,1.25):stand_bench(bake,b,front)
        for z in (-145.,-137.,-129.,-121.,-113.,-105.,-97.,-63.,-55.,-47.,-39.,-31.):
            tree(at(s*(43.62 if z<-90 else 55.63),z),rng.uniform(.851,1.135),True)
        for x in np.arange(15.,62.,10.4):
            q=at(x*s,-14.8)
            if choose(q,.983):
                lamp(bake,q,D,-.051,1.097)
                if x>19.:
                    seat=at(x*s+2.67,-14.65)
                    if choose(seat,1.124):stand_bench(bake,seat,D)
        for a in (19.,32.,45.,58.,71.,84.,97.,110.):
            v=R(a)*s
            q=at(sin(v)*96.4,64.-cos(v)*76.53)
            if choose(q,.65):lamp(bake,q,twod(q,at(.0,64.)))
        for x in range(23,55,6):
            p=at(s*x,-27.56)
            tree(p,rng.uniform(.91,1.21),True)
    # Surface between the portal and public entrance. A stepped circular
    # rail ends on each bank before the two bridges.
    toe=water.buffer(.869,quad_segs=3).boundary.intersection(rect(at(0,36.),178.,116.)).difference(streets.buffer(1.6))
    for g in parts(sh.line_merge(toe),'LineString'):
        edge(bake,g.simplify(.174))
    # The south bank, side paths and west lawn are intentionally kept open.
    for x in np.arange(-198,230,7.4):
        for z in np.arange(-159.,145.,7.85):
            q=at(x+rng.uniform(-2.17,2.17),z+rng.uniform(-2.14,2.14))
            if rng.random()>(.61 if x<-80 or z>112 else .415):continue
            tree(q,rng.uniform(.76,1.275))
    for a in np.linspace(-pi*.498,pi*.498,22):
        q=at(17.73*sin(a),-152.+17.72*cos(a))
        if choose(q,.375):bake.cell(q,2).prop('shrub',xyz(q,-.063),a,1.8,'d4cd9e')
    for x in [-202.,-188.,-166.,-131.,-111.,-90.,94.,112.,129.]:
        for z in (-140.,-51.):
            q=at(x,z)
            if choose(q,.782):lamp(bake,q,D,-.061,1.061)
    bake.meta['business_square'].append({'source':'E19 00:01 00:07','wings':round(wings.area,2),'shore':round(shore.area,2),'play':round(play.area,2),'flags':len(taken),'ring':round(ring.length,2)})
    print('CBD square',bake.meta['business_square'][-1])
if __name__=='__main__':
    b=Bake('cbdstest')
    square(b,worlddata())
    b.finish()

