"""Observed motifs on the Paifang approach and the blocks beyond Zhongshan.
W12 is a 2022 reference. Dimensions, colours, occupancy and uses are conjecture.
"""
from district import *
from streets import dirat,point_line
from athletics import line2,arc,court_border
from shapely.ops import nearest_points
import west_survey as survey

def residential(f):
    bake=f.bake
    road=next(r['g'] for r in f.world['roads'] if r['num']==survey.NO)
    rng=random.Random(717397)
    # Angle parking at mixed intervals, leave the cross streets and entries open.
    occupied=0;spaces=0
    for a,b in zip(road.coords,road.coords[1:]):
        t=Track(a,b)
        if t.len<26:continue
        for side in [-1,1]:
            u=2.45
            while u<t.len-5.7:
                n=rng.choice((4,5,6,8,10))
                count=0
                for i in range(n):
                    if u>=t.len-4.7:break
                    p=t.pt(u+1.35,side*6.96)
                    pad=rect(p,t.n,2.716,5.517)
                    u+=2.72
                    if not f.free(p,1.271):continue
                    if f.index.query(pad.buffer(1.375),predicate='intersects').size:continue
                    if f.forbid.intersects(pad):continue
                    count+=1;spaces+=1
                    o=Place(bake,p,t.n,2)
                    access(o,0.,0.,2.724,5.55,.155,4,'999690')
                    m=o.mid[1]
                    for x in (-1.289,1.289):m.rect(o.pt(x),o.d,.066,5.05,.172,'d8d9c5',(9.,0.))
                    m.rect(o.pt(.0,2.494*side),o.d,2.61,.083,.173,'e8e1c5',(9.,0.))
                    if rng.random()<.62:
                        for x in (-.687,.687):
                            o.block(x,.211,1.94*side,.572,.114,.162,'52554d',b=o.f)
                            o.block(x,.266,1.94*side,.261,.027,.167,'edc275',b=o.f)
                    if rng.random()<.30:continue
                    d=polar(slide(t.n,side*rng.choice((-1,-1,1))),rng.uniform(-.084,.084))
                    scale0=rng.uniform(.9,1.032)
                    model=rng.choice(('estate','commuter','commuter','commuter'))
                    col=rng.choice(('fcf8f1','e9e7e4','c9cfcf','e7e9e2','583d42','374149','d0d1ce','eeeae3','9badae','383638'))
                    # The aerial shot shows light and dark paint in irregular
                    # clusters. Retain the parking line and vary body proportions.
                    sample=random.Random(stable_seed(('W12',spaces)))
                    colours=['fbf7f0','7c888e','cdd0cf','f5f3e7','4a565f','2e3439','926b5e','576269','dde0de','31495b','f1ede5','49454d','8c3932','a9b8c4','9faaa5']
                    col=sample.choice(colours)
                    choice=sample.random()
                    if choice<.186:
                        model='mini'
                        col=sample.choice(['c4e3d8','b7c6d3','ebe4ce','c2bcce','596870','efe8e1'])
                    elif choice<.319:model='wagon';col=sample.choice(['c5c6c4','b3b2ab','859ba6','f0ede7','81888a','425968'])
                    elif choice<.50:model='estate'
                    short=model=='mini'
                    bake.cell(p,2).prop(model,xyz(p,.173),d,scale0,with_colour(col))
                    for v in ((-.796,0.,.796) if short else (-1.419,0.,1.419)):
                        bake.coll(shift(p,d,v*scale0),(.781 if short else .911)*scale0,1.894 if model=='wagon' else 1.565)
                    f.occupy(p,1.254)
                    bake.meta['parking'].append([*pt(p),*pt(d,4),model,col])
                    m.rect(p,d,(1.429 if short else 1.635)*scale0,(2.802 if short else 4.015)*scale0,.169,'494844',(4.,0.))
                    occupied+=1
                if count and u<t.len-2.7:
                    # Couplets of scooters standing in the openings.
                    if rng.random()<.72:
                        park_bikes(f,t,side,u+1.36,5.212,2,rng,.208,.162,False,1.083)
                    p=t.pt(u+3.16,5.098*side)
                    if f.free(p,.568) and count>=4:
                        n=slide(t.n,-side)
                        if u+4<t.len and rng.random()<.53:
                            o=Place(bake,p,n,2)
                            o.prop('lamp_old',.0,.0,.15,.906)
                            bake.coll(p,.139,5.5)
                            o.light(.0,4.948,1.542,0)
                            f.occupy(p,.45)
                        else:
                            wrap_physical(bake,p,n,.58,.568,'bin',.152,'fff',.862)
                            f.occupy(p,.42)
                u+=rng.uniform(5.12,8.956)
    print('W12 north',round(road.length,2),'m areas',spaces,'vehicles',occupied)
    # The aligned footway at the end of this drive is too small for a car.
    lane=next(r['g'] for r in f.world['roads'] if r['num']==survey.NO+1)
    p=point_line(lane,12.4);d=rev(dirat(lane,12.4))
    for side in [-1,1]:
        q=off(p,d,side*.687)
        g=Place(bake,q,d,2)
        g.f.pole(*q,.041,.754,.072,'81827a',METAL,8)
        g.f.pole(*q,.443,.161,.075,'deb139',METAL,8)
        bake.coll(q,.09,.821)
        f.occupy(q,.11)
    for j in range(16,73,11):
        p=point_line(lane,j);d=dirat(lane,j)
        bake.cell(p,3).prop('duct',xyz(p,.049),d,.818)
    surveyout=[]
    for j in range(0,337,4):
        p=point_line(road,j);d=dirat(road,j)
        pairs=[]
        for sign in [-1,1]:
            line0=LineString((p,off(p,d,sign*45,0)))
            closest=sorted((line0.intersection(f.houses[i]).distance(Point(p)),f.world['buildings'][i]['id']) for i in f.index.query(line0,predicate='intersects'))
            val,uid=closest[0] if closest else ('','')
            pairs.extend([round(val,3) if uid else '',uid])
        surveyout.append([j,*pt(p,3),*pairs])
    with (CITY/'edition01'/'北口横断面.csv').open('w',newline='',encoding='utf-8-sig') as fd:
        wr=csv.writer(fd);wr.writerow(['中线桩距米','局部东','局部南','东侧至轮廓米','东侧来源号','西侧至轮廓米','西侧来源号'])
        wr.writerows(surveyout)

def old_wiring(f):
    # Concrete service poles, insulators and catenaries. No collision on
    # hanging detail over the player. Poles avoid stalls, bikes and pedestrian gaps.
    bake=f.bake;seed=random.Random(625720)
    tracks=[Track((-3109.93,-350.99),A0),*ARCH_TRACKS]
    previous=None;links=0
    for t in tracks:
        terrain=t is tracks[0]
        width=5.817 if terrain else 4.606
        for s in range(16,int(t.len)-2,27):
            if t is tracks[2] and 43<s<74:continue
            for offset in [0,2,-2,4,-4,7,-7,9,-9]:
                u=s+offset
                if not 9.67<u<t.len-7.:continue
                p=t.pt(u,-width)
                if f.free(p,.584):break
            else:continue
            if previous and math.dist(previous[0],p)<12.6:continue
            f.occupy(p,.317)
            bake.cell(p,2).prop('concrete_post',xyz(p,.157),t.d,1.)
            bake.coll(p,.171,8.991)
            if previous and math.dist(previous[0],p)<55.:
                pp,d0=previous
                drop=seed.uniform(.53,.781)
                for j in range(-2,3):
                    q1=xyz(off(pp,d0,j*.46),8.846)
                    q2=xyz(off(p,t.d,j*.46),8.846)
                    lead(bake,q1,q2,drop+.03*j,.015,'2c3132',9)
                for j in [-1,1]:
                    q1=xyz(off(pp,d0,j*.46),6.18)
                    q2=xyz(off(p,t.d,j*.46),6.18)
                    lead(bake,q1,q2,drop+.04*j,.024 if j<0 else .013,'303337',10)
                links+=1
            previous=p,t.d
    print('W12 catenaries',links)
    bake.meta['event'].append(['wires',*pt(ARCH_TRACKS[2].pt(94.,-1.74)),'老街的天际线','屋檐之上，电线从一根水泥杆牵向下一根。再往高处看，红瓦与蓝顶一片接着一片。'])
    bake.meta['event'].append(['lane_n',-2851.04,-1288.73,'街尽头的窄巷','穿过两排高楼，宽路到了这里，转眼收成一道窄缝。抬头看看斜坡上的光伏板。'])

def sports(f):
    bake=f.bake
    # Location suggested by the white/blue blocks along 1305 and the large
    # gap east of 1381. Draw the exterior only, with no supposed school name.
    axis=LineString([(-2724.,-1544.),(-2724.,-1460.)])
    footprint=survey.TRACK
    assert not f.index.query(footprint,predicate='intersects').size
    o=Place(bake,(-2724.,-1502.),ZD,6)
    m=o.mid[1];g=o.base[1]
    g.poly(footprint,-.026,'aa4637',(4.,0.),7.3)
    g.poly(axis.buffer(24.05,quad_segs=24),-.021,'427657',(4.,0.),7.6)
    for j in range(7):
        r=24.17+1.082*j
        for k in (-1,1):
            line2(m,o.pt(k*r,-42.),o.pt(k*r,42.),.008,.068,'e2cdb1')
            arc(m,o.pt(.0,k*42.),r,.066,.009,'e2cdb1',-pi*.5 if k>0 else pi*.5,pi*.5 if k>0 else pi*1.5,64)
    for j in range(10):
        m.rect(o.pt(.0,13.+(j-4.5)*7.),o.d,42.,6.969,.003,'558469' if j%2 else '609171',(4.,.0),quad_uv(5.5,.93))
    for k in (-1,1):
        line2(m,o.pt(k*21.,-22.),o.pt(k*21.,48.),.022,.119)
        line2(m,o.pt(-21.,13.+k*35.),o.pt(21.,13.+k*35.),.023,.119)
        for w,d in [(14.,13.),(7.41,4.825)]:
            for s in (-1,1):
                line2(m,o.pt(s*w,13.+k*35.),o.pt(s*w,13.+k*(35.-d)),.023,.12)
            line2(m,o.pt(-w,13.+k*(35.-d)),o.pt(w,13.+k*(35.-d)),.024,.12)
        for s in (-1,1):
            o.beam((s*3.47,.0,13.+k*35.),(s*3.47,2.3,13.+k*35.),.056,'efebe4',METAL)
            o.beam((s*3.47,2.3,13.+k*35.),(s*3.47,.0,13.+k*37.),.026,'b7c1bc',METAL)
        o.beam((-3.47,2.3,13.+k*35.),(3.47,2.3,13.+k*35.),.052,'efebe4',METAL)
        f.bake.wall(o.pt(-3.47,13.+k*35.),o.pt(3.47,13.+k*35.),2.32)
        for j in range(3):
            line2(m,o.pt(k*24.17,37.-j),o.pt(k*30.66,37.-j),.022,.078)
    line2(m,o.pt(-21.,13.),o.pt(21.,13.),.021,.119)
    arc(m,o.pt(.0,13.),7.15,.126,.027)
    # Three green courts north of the pitch, within the outer red track (02:02).
    from athletics import hoop
    for j in (-1,0,1):
        q=Place(bake,o.pt(j*14.,-36.1),ZD,6)
        q.slab(.0,-.009,.0,13.78,25.8,'5e8f82',9,4.14)
        q.slab(.0,.012,.0,13.58,.071,'dcd5c3',9)
        arc(q.mid[1],q.p,1.639,.081,.012)
        for s in (-1,1):
            q.slab(.0,.011,s*11.2,13.6,.089,'dcd5c3',9)
            q.slab(s*6.756,.01,.0,.081,22.4,'dcd5c3',9)
            q.slab(.0,.013,s*8.631,4.774,5.002,'c27751',9)
            arc(q.mid[1],q.pt(.0,6.142*s),1.62,.078,.021)
            hoop(q,s)
    edge=[o.pt(x,z) for x,z in [(-32.37,-50.),(-22.,-72.),(24.,-72.),(32.21,-46.),(32.21,49.),(21.,73.),(-21.,73.),(-32.37,49.)]]
    for a,b in zip(edge,edge[1:]+edge[:1]):
        court_border(o,a,b,2.232)
        o.f.box(xyz(mix(a,b,.5),.19),math.dist(a,b),.585,.186,'d2c4ad',CEMENT,d=right(twod(a,b)))
    for b in f.world['buildings']:
        if b['id'][:8] not in survey.BLUE_ROOF:continue
        g=b['g'];h=b['h']
        for a,e in zip(g.exterior.coords,g.exterior.coords[1:]):
            length=math.dist(a,e);n=left(twod(a,e))
            if length<45.1 or n[1]<.6:continue
            p=mix(a,e,.5);q=Place(bake,p,n,6)
            for j in range(1,6):
                q.block(0.,j*h/6.-.084,.144,length,.428,.462,'ebeee6',CEMENT)
            for j in range(7):
                x=(j-3)*length/7
                q.block(x,h*.534,.16,.317,h*.949,.542,'f3efe8',CEMENT)
                q.block(x,h+.412,-1.68,1.725,1.208,1.763,'dbdad3',CEMENT)
            q.block(.0,h+.164,.225,length+.35,.417,.85,'4b98b7',METAL)

def corner(f):
    # A diagonal shop window rather than a square projecting gable.
    bays={a['id']:a for a in f.bays}
    a=bays['YC-PF-B-001'];b=bays['YC-HH-A-022']
    start=off(a['p'],a['n'],a['w']*.50)
    end=off(b['p'],b['n'],-b['w']*.50)
    w=math.dist(start,end)
    n=right(twod(start,end))
    centre=mix(start,end,.5)
    o=f.emit('CN',1,shift(centre,n,9.14),n,w,9.14,9.08,4.58,1.31,2,'c6c5bb',121,1,corner=0,
             extra=dict(h=6.764,closed=False,awning=False,merch=False,apron=False))
    assert o and math.dist(o.p,centre)<.14
    face=f.bays[-1]
    # The red mouth of the shop, slate-grey tile skirt, and blue skyline sign
    # are colour and silhouette cues only. All words are made for the game.
    for unit in (a,face,b,bays['YC-PF-B-002'],bays['YC-HH-A-023']):
        unit['ref']='W03 W04 W12 00:36'
        unit['status']='参照转角形制估建，招牌原创'
        p=Place(f.bake,unit['p'],unit['n'],6)
        y=unit['h']
        width=unit['w']
        p.block(.0,y+.076,-.073,width+.038,.201,.212,'b8b7ab',CEMENT)
        p.block(.0,y+.15,.151,width+.073,.101,.315,'515355',CEMENT,b=p.f)
        p.mid[1].face(p.pt(.0,.517),p.d,width+.214,y-.323,.567,'625f5c',(5.,0.),quad_uv(width/3.3,.224),incline=-.517)
        p.block(.0,y-.343,.492,width+.194,.087,.141,'696960',CEMENT,b=p.f)
        for k in range(int(width/.127)):
            x=(k+.5)*.127-width*.5
            p.beam((x,y-.333,.541),(x,y+.252,-.011),.037,'717067',CEMENT,m=p.detail,n=6)
        if unit is face or unit is b:
            p.block(.0,y+1.083,-.419,width-.137,1.484,.133,'2f6293',METAL)
            sign(p.base,246,*p.at(.0,y+1.079,-.337),width-.293,1.332,.28,p.d)
            for s in (-1.,1.):
                x=s*(width*.395)
                p.block(x,y+.854,-.57,.074,1.707,.127,'7a7974',METAL)
                p.beam((x,y+1.464,-.57),(x,y+.038,-1.48),.044,'656964',METAL)
        if unit is face or unit is b or unit is a:
            p.block(.0,3.26,.451,width-.025,1.099,.108,'a43128',METAL,b=p.f)
            sign(p.mid,unit['sign'],*p.at(.0,3.244,.515),width-.129,.873,1.03,p.d)
    t=ARCH_TRACKS[0]
    # Apron on the south corner. Stone joint direction follows the road,
    # avoiding the motorbike's starting bay at the kerb.
    q=Place(f.bake,t.pt(7.06,14.612),t.d,2)
    access(q,0.,.0,13.847,3.443,.182,2,'bf7866')
    p=Place(f.bake,centre,n,2)
    access(p,.0,1.339,w+.574,3.016,.188,2,'b76a55')
    for s in (-1.,1.):
        p.block((w*.5-.23)*s,.204,1.58,.116,.034,3.141,'d5ba92',CEMENT)
    print('W12 diagonal',w,face['n'],face['area'])

def canopy(f):
    # Additional metal covers on the shallow, flat commercial roofs and on
    # the northern field edge. Avoid duplicate facades and private interiors.
    rng=random.Random(7242739)
    for bay in f.bays:
        if bay['group']!='PF' or bay['depth']<3.42 or int(bay['id'][-3:])<4:continue
        if rng.random()>.386:continue
        n=bay['n'];o=Place(f.bake,bay['p'],n,6)
        w=bay['w']-.133;y=bay['h'];l=min(5.9,bay['depth']-.295)
        col=rng.choice(['61aac2','6389a6','5388b1','7aafa9','995944','7c665b','994b38'])
        for s in [-1,1]:
            o.block((w*.5-.103)*s,y+.301,-l*.5,.083,.629,.084,'666763',METAL,b=o.f)
        o.base[1].face(o.pt(.0,-.12),o.d,w,y+.17,.463,col,(5.,1. if col in ('995944','994b38','7c665b') else 2.),quad_uv(w/3.3,l/3.3),incline=-l)
        o.block(.0,y+.141,-.12,w,.114,.093,tint(col,.83),METAL)
        o.block(.0,y+.395,-l-.123,w,.491,.067,tint(col,.729),METAL)
        for s in (-1,1):
            o.beam((s*w*.5,y+.158,-.119),(s*w*.5,y+.612,-l-.123),.046,tint(col,.861),METAL,m=o.f,n=4)
    b=next(b for b in f.world['buildings'] if b['id'][:8]=='29bb90df')
    wall=b['g']
    # Split the top of the long aggregated footprint into narrower runs.
    for k in range(24):
        z=-1583.4+6.47*k
        slab=wall.intersection(box(-2810,z,-2777.2,z+6.398))
        for r in parts(slab):
            if r.area<11:continue
            m=f.bake.cell(r.centroid.coords[0],6)
            m[1].poly(r,b['h']+.09,rng.choice(('69b4da','426e9b','995136','92918a','88604c')),(5.,1. if k%3 else 2.),3.135)

def build(f):
    corner(f)
    canopy(f)
    residential(f)
    sports(f)
    old_wiring(f)

