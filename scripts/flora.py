"""Local streetscape planting: forked plane trees, upright poplars, willow curtains and hedges.
All trunks, twigs and branch cards are built here. No photographed tree cutouts.
"""
from streets import *
import random
def leafpatch(b,pos,axis,length,front,span,col,theme=0):
    # axis points to the branch tip, UV v goes down the image
    axis=unit(axis)
    side=unit(cross(axis,front))
    normal=unit(cross(side,axis))
    a=add(pos,scale(side,-span*.5));q=add(pos,scale(side,span*.5))
    top=add(pos,scale(axis,length))
    e=add(top,scale(side,-span*.5));c=add(top,scale(side,span*.5))
    uv=quad_uv(.496,.496,(theme%2)*.5+.002,(theme//2)*.5+.002)
    # Willow leaves are rooted at the top.
    if theme==2:uv=quad_uv(.496,-.496,.002,.998)
    plausible=unit(add(scale(normal,.54),add(UP,scale(axis,.83))))
    b.quad(a,q,c,e,plausible,col,(1.,0.),uv,colors=(tint(col,.76),tint(col,.80),tint(col,1.07),tint(col,1.01)))
def crown(b,p,k,rng,kind,co):
    count=5 if kind=='poplar' else 6
    for i in range(count):
        a=TAU*i/count+rng.random()*.69
        n=(sin(a),0,cos(a))
        v=rng.uniform(-.16,.90) if kind=='plane' else rng.uniform(.52,1.24)
        t=(n[0],v,n[2])
        d=(n[0]*.77+cos(a)*.56,rng.uniform(-1.,1.),n[2]*.77-sin(a)*.56)
        d=unit(d)
        size=k*rng.uniform(.71,1.21)
        origin=add(p,scale(unit(t),-size*.32))
        leafpatch(b,origin,t,size*1.49,d,size*rng.uniform(1.29,1.64),tint(co,rng.uniform(.77,1.17)),rng.choice([0,1,3,1]))
    for j in range(1):
        leafpatch(b,add(p,(0,-k*.41,0)),(rng.uniform(-.42,.42),1.,rng.uniform(-.27,.27)),k*1.64,(1-j,0.,j),k*2.,co,1)
def tree(c,kind,variant):
    rng=random.Random(1800*variant+stable_seed(kind))
    solid=c[0];leaf=c[5]
    height=rng.uniform(7.3,8.9) if kind=='plane' else rng.uniform(10.1,11.8) if kind=='poplar' else rng.uniform(6.3,8.2)
    bark=rng.choice(('877357','918164','827761','8d826b'))
    stem=height*(.42 if kind=='plane' else .61 if kind=='poplar' else .47)
    radius=.186 if kind=='plane' else .156 if kind=='poplar' else .234
    solid.pole(0.,0.,-.24,1.42,radius*1.16,'d6d2c6' if kind!='willow' else bark,(0.,0.) if kind!='willow' else (5.,0.),8,radius)
    top=(rng.uniform(-.16,.16),stem,rng.uniform(-.13,.13))
    solid.beam((0.,1.145,0.),top,radius,bark,(5.,0.),8,radius*.68,True,True)
    if kind=='poplar':
        solid.beam(top,(0.,height-.57,0.),.095,bark,(5.,0.),6,.022)
    count=8 if kind=='willow' else 9 if kind=='plane' else 11
    palette=['789d39','709339','789a43','88a943','62832c','639644','5d8d46'] if kind=='plane' else ['779940','789b43','839e42','719046','678c38']
    if kind=='willow':palette=['8fa841','8caa4d','91a949','709648']
    for j in range(count):
        a=j*2.402+rng.uniform(-.30,.30)
        f=j/(count-1)
        start=top
        if kind=='poplar':
            start=(.09,2.74+(height-4.2)*f,-.02)
            breadth=(1.-f*.52)*rng.uniform(.85,1.33)
            seen_height=start[1]+rng.uniform(.72,1.35)
        else:
            start=add(top,(0.,rng.uniform(-.48,.08),0.))
            breadth=rng.uniform(1.77,2.56)*(1.-f*.42) if kind=='plane' else rng.uniform(2.08,3.02)*(1.-f*.32)
            seen_height=height*(.57+.32*f)+rng.uniform(-.36,.49)
        direction=(sin(a),cos(a))
        p=(breadth*.46*direction[0],mix(start,(0.,seen_height,0.),.56)[1],breadth*.46*direction[1])
        bx=(direction[0]*breadth,seen_height,direction[1]*breadth)
        solid.beam(start,p,.083 if kind!='poplar' else .061,bark,(5.,0.),5,.061 if kind!='poplar' else .044,False,True)
        solid.beam(p,bx,.065 if kind!='poplar' else .04,bark,(5.,0.),5,.021,False,True)
        co=rng.choice(palette)
        k=rng.uniform(1.22,1.70) if kind=='plane' else rng.uniform(1.02,1.43)
        if kind=='willow':k=rng.uniform(1.35,1.86)
        crown(leaf,bx,k,rng,kind,co)
        # Forked secondary branches remain visible through the open leaf fans.
        for si in [-1,1]:
            tangent=(sin(a+si*.69),cos(a+si*.69))
            q=add(bx,(tangent[0]*.79*k,rng.uniform(.19,.55)*k,tangent[1]*.79*k))
            solid.beam(mix(p,bx,.64),q,.029,bark,(5.,0.),4,.005,False,True)
            leafpatch(leaf,add(q,(-tangent[0]*.27,-.43,-tangent[1]*.27)),(tangent[0]*.73,.73,tangent[1]*.73),k*1.27,(tangent[1],.05,-tangent[0]),k*1.35,tint(co,rng.uniform(.91,1.14)),rng.choice((0,1,3)))
        if kind=='willow':
            for t in range(7):
                lx=sin(a+t*.88)
                lz=cos(a+t*.88)
                root=add(bx,(lx*.8,.05,lz*.88))
                leafpatch(leaf,root,(.12*lx,-1.,.16*lz),rng.uniform(2.5,4.56),(lz,0.,lx),rng.uniform(1.1,1.53),co,2)
        if j%2==0 or kind=='plane':
            end=add(p,(sin(a+.64)*breadth*.61,rng.uniform(.72,1.49),cos(a+.64)*breadth*.61))
            solid.beam(p,end,.046,bark,(5.,0.),5,.018,False,True)
            crown(leaf,end,k*.86,rng,kind,rng.choice(palette))
    crown(leaf,(0.,height*.81,0.),1.73 if kind!='poplar' else 1.18,rng,kind,rng.choice(palette))
def inner_canopy(bake):
    # Keep silhouettes across the detail boundary. The smaller lobe overlaps the
    # alpha-tested boughs. Their lighting and wind stay independent.
    for kind in ('plane','poplar','willow'):
        m=bake.key('far_'+kind)[5]
        broad=kind!='poplar'
        r=2.36 if kind=='willow' else 2.11 if broad else 1.267
        h=5.485 if broad else 7.041
        m.sphere((.0,h,.0),r,1.568 if broad else 3.316,r*.941,'365832' if broad else '49652f',sides=6,rings=3)
        for j in range(3):
            d=j*2.094+.4
            p=(r*.581*sin(d),h+.615*j-.45,r*.598*cos(d))
            m.sphere(p,r*.763,1.48 if broad else 2.171,r*.802,('456d30','547b38','56753a')[j],sides=5,rings=3)
def assets(bake):
    inner_canopy(bake)
    for n in range(3):tree(bake.key('plane'+str(n)),'plane',n+1)
    for n in range(2):tree(bake.key('poplar'+str(n)),'poplar',n+1)
    tree(bake.key('willow'),'willow',3)
    rng=random.Random(4270)
    for k in ('hedge','shrub','far_tree','bedgreen','flowers','planter','groundcover'):
        c=bake.key(k)
        if k=='hedge':
            c[0].box((0,.365,0.),2.04,.63,.92,'496326',(0.,0.),bottom=False)
            for i in range(27):
                leafpatch(c[5],(rng.uniform(-.96,.96),.09,rng.uniform(-.38,.38)),(rng.uniform(-.4,.4),1.,rng.uniform(-.52,.52)),.79,(cos(i*2.1),0.,sin(i*2.1)),.87,rng.choice(('738f37','658635','6e9136')),1)
        elif k=='shrub' or k=='bedgreen':
            if k=='shrub':c[0].sphere((0,.37,0),.57,.437,.53,'4b6a2c',sides=7,rings=4)
            for i in range(24 if k=='shrub' else 9):
                a=TAU*i/15
                co=rng.choice(('91ad4b','7e9836','739d41','8dba59'))
                leafpatch(c[5],(0.,.04,0.),(sin(a)*.94,rng.uniform(.56,1.25),cos(a)*.94),rng.uniform(.9,1.37),(cos(a),0.,-sin(a)),1.27,co,1)
        elif k=='flowers':
            for i in range(12):
                p=(rng.uniform(-.55,.55),0.,rng.uniform(-.43,.43));a=rng.uniform(0,TAU)
                leafpatch(c[5],p,(sin(a)*.2,1.,cos(a)*.2),rng.uniform(.23,.42),(cos(a),0.,sin(a)),.51,'628942',1)
                co=rng.choice(('eb9371','f2d080','e5674d','ecb2ab'))
                c[0].sphere(add(p,(0.,rng.uniform(.27,.48),0.)),.082,.077,.09,co,sides=4,rings=3)
        elif k=='far_tree':
            c[0].pole(0,0,-.18,4.8,.15,'75674f',(5.,0.),5,.1)
            for j in range(4):
                for i in range(3):
                    a=i*2.09+j*.43
                    v=(sin(a),rng.uniform(.78,1.41),cos(a))
                    leafpatch(c[5],(0.,2.64+(j%2)*1.26,0.),v,5.03,(cos(a),0.,-sin(a)),5.47,('6c953e','7e993d','789c49','719544')[j],1)
        elif k=='planter':
            c[0].box((0.,.274,0.),1.26,.487,.66,'827468',(6.,10.))
            c[0].box((0.,.52,0.),1.31,.083,.71,'575852')
            for i in range(9):
                a=i*2.1
                leafpatch(c[5],(rng.uniform(-.39,.39),.539,0.),(sin(a),1.2,.64*cos(a)),.72,(cos(a),0.,-sin(a)),.67,'93b653',1)
        elif k=='groundcover':
            for i in range(13):
                a=i*1.86
                leafpatch(c[5],(rng.uniform(-1.,1.),-.04,rng.uniform(-1.,1.)),(sin(a)*.38,1.,cos(a)*.46),.43,(cos(a),0.,sin(a)),.84,'88a346',2)
    c=bake.key('treewell');m=c[0]
    for side in (-1,1):
        m.box((0.,.031,.568*side),1.25,.068,.12,'8c8d83')
        m.box((.568*side,.031,0),.12,.068,1.06,'8c8d83')
    m.box((.0,.012,.0),1.12,.031,1.12,'695239')
def run():
    bake=Bake('trees')
    w=worlddata()
    roads=w['roads'];water=w['water']
    asphalt=w['surface']['asphalt'];bed=w['surface']['bed']
    data=load(BAKE/'streets.json')
    buildings=STRtree([b['g'] for b in w['buildings']])
    from garden_layout import reservation
    import cbd_site
    from avenue_plan import sanctuary
    own=sanctuary(w); sh.prepare(own)
    keep_clear=sh.union_all([reservation(),cbd_site.RESERVE,own])
    for a in [asphalt,bed,water,LIMIT,PARK,PLAZA]:sh.prepare(a)
    taken=defaultdict(list)
    rng=random.Random(2333)
    def reserve(p,r=1.):
        taken[(floor(p[0]/8),floor(p[1]/8))].append((p,r))
    for x,z,rad,*_ in data['posts']:reserve((x,z),rad+.55)
    for b in BOOK:reserve(b['spawn'],3.)
    for p in [CAR,BIKE,TOWER]:reserve(p,5.5)
    def check(p,gap=.96):
        k=(int(p[0]//8),int(p[1]//8))
        for i in range(k[0]-1,k[0]+2):
            for j in range(k[1]-1,k[1]+2):
                for q,r in taken.get((i,j),[]):
                    if nearpoint(p,q,gap+r):return False
        return True
    def place(p,key,size=1.,y=0.,road=False,zone='E',rank=2,need_check=True):
        g=Point(p)
        if -2761<p[0]<-2689 and -1578.<p[1]<-1427.:return False
        if nearpoint(p,DONG_GATE,25.4) or nearpoint(p,EAST_MOAT,17.7):return False
        if -2966<p[0]<-2801 and -1300<p[1]<-962 and north.contains(g) and not road:return False
        if -650<p[0]<-407 and -515.<p[1]<-313.:
            if not road:return False
        if nearpoint(p,STADIUM,102.) and not road:return False
        if asphalt.covers(g) or water.covers(g) or (not road and bed.covers(g)):return False
        if not check(p,size*1.37):return False
        if own.intersects(g) or (not road and keep_clear.intersects(g)):return False
        if need_check and len(buildings.query(g,predicate='dwithin',distance=.89*size)):return False
        if not LIMIT.covers(g):return False
        if PARK.contains(g) or PLAZA.contains(g) or -166< p[0]<-60 and -1850<p[1]<-1720:return False
        if 3601<p[0]<3759 and 1541<p[1]<1680:return False
        if nearpoint(p,STADIUM,64) or -3110<p[0]<-2950 and -551<p[1]<-480:return False
        if -3260<p[0]<-2940 and -579<p[1]<-468 and road:return False
        if -3017<p[0]<-2983 and -1151<p[1]<-976:return False
        reserve(p,1.66*size)
        c=bake.cell(p,rank)
        angle0=rng.random()*TAU
        sc=(size*rng.uniform(.85,1.17),size*rng.uniform(.9,1.15),size*rng.uniform(.89,1.13))
        hue=rng.choice(('eff1d9','ebeebf','e4f2e2','f0f8de','e1eec7','e2e2c7','f5edc9'))
        c.prop(key,xyz(p,y),angle0,sc,hue)
        if rank==2:
            family='poplar' if key.startswith('poplar') else 'plane' if key.startswith('plane') else 'willow'
            bake.cell(p,1).prop('far_'+family,xyz(p,y),angle0,sc,hue)
        if rank==2:bake.coll(p,.198*size,5.4,'tree')
        if road and y>.08 and rank==2:bake.cell(p,3).prop('treewell',xyz(p,y))
        return True
    adj=junctions(roads)
    north=next(r['g'] for r in roads if r['num']==survey.NO).buffer(10.4)
    sh.prepare(north)
    for r in roads:
        g=r['g'];i=r['num'];l=g.length
        if i==survey.NO or i in ROUND_IDS or i in MAIN_BRIDGES or i in PAIFANG or r['walk'] or l<28 or r['kind'] in ('living_street','service'):continue
        w0=r['w'];sidew=r['side']
        if r['kind']=='unclassified' and rng.random()<.77:continue
        small=r['zone']=='W'
        sides=[1] if r['one'] else [1,-1] if w0>7.5 else [rng.choice([1,-1])]
        step=rng.uniform(7.2,10.9) if not small else rng.uniform(10.25,17.6)
        key0='plane' if rng.random()<.84 else 'poplar'
        if r['zone']=='L':key0='poplar'
        m0=approach(r,False,adj)[0]+4.;end=l-approach(r,True,adj)[0]-4
        for side in sides:
            t=m0+rng.uniform(0,6)
            while t<end:
                q=edgeline(g,t,side*(w0*.5+min(1.21,sidew*.52)))
                key=key0+str(rng.randrange(3 if key0=='plane' else 2))
                size=rng.uniform(.76,1.021) if not small else rng.uniform(.67,.94)
                if not small or rng.random()<.69:
                    place(q,key,size,.159+river_profile(*q),True,r['zone'])
                if r['kind']=='trunk' and r['zone']=='L' or r['num'] in (434,435):
                    q2=edgeline(g,t,side*(w0*.5+7+rng.uniform(0,2)))
                    place(q2,'poplar'+str(rng.randrange(2)),rng.uniform(1.,1.44),-.054)
                t+=step
        # Slightly elevated planted islands between paired lanes. Only place in paved gaps.
        if r['name']=='文化路' and -1300.<culture.cross_pos(*g.centroid.coords[0])[1]<1490.:continue
        if r['one'] and w0>=8. and i not in [1154,1193,1194,1156,1272,1273,1202] and r['kind'] in ('primary','secondary','trunk'):
            t=m0+2.
            while t<end-1:
                d=dirat(g,t);q=edgeline(g,t,-w0*.5-.69);p=Point(q)
                if bed.covers(p) and not asphalt.covers(p) and not water.contains(p) and check(q,.4) and max([asphalt.contains(Point(shift(q,d,x))) for x in [-.97,.97]])==False:
                    bake.cell(q,2).prop('hedge',xyz(q,.16),right(d),(1.14,rng.uniform(.7,.97),.85),rng.choice(('d8ddc0','d6be87','cde2bf')))
                    reserve(q,.44)
                t+=2.18
    # W12, 00:14 and 00:23: two unusually continuous lines of shade.
    for g in (r['g'] for r in roads if r['num'] in (1374,1375)):
        for sd in (-1,1):
            for u in np.arange(7.7 if sd<0 else 8.8,g.length-9.,7.75):
                p=edgeline(g,float(u),sd*5.287)
                place(p,'poplar1' if int(u)%5==1 else 'plane'+str((int(u)+sd)%3),.928+.025*(int(u)%5),.153,True,'W')
    print('street trees',len(bake.meta['posts']),flush=True)
    # Park interiors, field edges and canal-bank forests. Keep the authored plazas clear.
    for r in w['land']:
        if r['class'] not in ('park','garden','meadow','residential','school','greenfield','hospital'):continue
        g=clean(r['g']);x0,z0,x1,z1=g.bounds
        if g.area<=5 or r['name']=='人民广场':continue
        sh.prepare(g)
        park=r['class'] in ('park','garden','meadow','greenfield')
        dense=int(min(5600,g.area/(112 if park else 395)))
        for j in range(dense):
            p=(rng.uniform(x0,x1),rng.uniform(z0,z1))
            if not g.contains(Point(p)):continue
            key='plane'+str(rng.randrange(3)) if rng.random()<.76 else 'poplar0'
            size=rng.uniform(.62,1.19)
            if place(p,key,size,-.071):
                if rng.random()<.45:
                    q=(p[0]+.87,p[1]-1.26)
                    bake.cell(q,3).prop('shrub',xyz(q,-.067),rng.random()*TAU,rng.uniform(.65,1.22))
    for part in parts(water):
        if part.area<570:continue
        outline=sh.orient_polygons(part).exterior
        for j in np.arange(1.,outline.length,7.51):
            s=float(j)
            q=edgeline(outline,s,-rng.uniform(2.1,7.1))
            if not LIMIT.covers(Point(q)) or nearpoint(q,STADIUM,80):continue
            if place(q,'willow' if part.area>9200 else 'plane1',rng.uniform(.73,1.096),-.069) and rng.random()<.49:
                q2=(q[0]+.49,q[1]+.3)
                bake.cell(q2,3).prop('groundcover',xyz(q2,-.07),rng.random()*TAU,rng.uniform(1.,1.54))
    # Distant groves remain inexpensive. Sparse reed patches hide the end of the backdrop.
    for j in range(9250):
        x,z=rng.uniform(-5610,7030),rng.uniform(-5140,4070)
        s=Point(x,z)
        if not LIMIT.covers(s):continue
        if (WEST.contains(s) or EAST.contains(s)) and rng.random()<.745:continue
        for q in range(rng.randrange(3,8)):
            p=(x+rng.uniform(-15.,15.),z+rng.uniform(-15.,15.))
            if buildings.query(Point(p),predicate="dwithin",distance=5.31).size:continue
            if bed.distance(Point(p))<7 or nearpoint(p,TOWER,93):continue
            place(p,'far_tree',rng.uniform(.78,1.33),-.079,False,'E',1,False)
    # Calm planted strips in the residential courtyards. Draw after the
    # street pass to avoid moving established rows with future revisions.
    from east_survey import cross_pos,at as site
    from lots import CULTURE_RED,CULTURE_FIELD,CULTURE_WEST
    skip=sh.union_all([PARK.buffer(4),PLAZA.buffer(29),Point(STADIUM).buffer(210),CULTURE_RED,
          CULTURE_FIELD,CULTURE_WEST,box(-3380,-1525,-2700,-424),box(3720,-250,4700,350),
          box(3370,1380,3940,1790),Point(BOOK[9]['p']).buffer(142)])
    sh.prepare(skip)
    paving_limit=STRtree([r['g'] for r in w['roads']])
    def garden(q,size,variant,den=0):
        pt0=Point(q)
        if skip.contains(pt0) or not LIMIT.covers(pt0) or not check(q,1.88*size):return False
        if bed.intersects(pt0.buffer(2.14)) or water.covers(pt0) or buildings.query(pt0,predicate='dwithin',distance=4.35*size).size:return False
        if place(q,variant,size,-.07):
            if den and rng.random()<.76:
                for k in range(2):
                    t=(q[0]+1.966*cos(2.*k),q[1]+1.669*sin(2.*k))
                    bake.cell(t,2).prop('shrub',xyz(t,-.078),rng.random()*TAU,rng.uniform(.707,1.18))
            return True
        return False
    for v in range(26500):
        x,z=rng.uniform(-5440,7095),rng.uniform(-5180,3850)
        if x<550 and (x>-1660 or rng.random()<.41):continue
        q=(x,z)
        if not LIMIT.covers(Point(q)):continue
        size=rng.uniform(.782,1.329)
        variant=rng.choice(('plane0','plane1','poplar1','plane2'))
        if not garden(q,size,variant):continue
        for i in range(rng.randrange(1,4)):
            p=(x+rng.uniform(-10,10),z+rng.uniform(-10,10))
            garden(p,rng.uniform(.674,1.066),variant)
    # E07. The eastern edge has a deep tree belt. The west has a less
    # continuous line beside the street shops. Preserve forecourts.
    for u,sa,sb in [(25.,-386.,-96.),(41.,-376.,-287.),(-22.,-737.,-451.),(29.,21.,504.),
                    (73.,-347.,-129.),(-94.,-397.,-351.),(-52.,-385.,-336.),(77.,511.,543.),
                    (-113.,71.,260.),(23.,664.,903.),(32.,957.,1135.),(-77.,950.,1360.),
                    (70.,137.,164.),(32.,-757.,-452.),(-22.,506.,816.)]:
        for s in np.arange(sa,sb,5.823):
            q=site(u+rng.uniform(-1.393,1.266),s+rng.uniform(-1.14,1.28))
            garden(q,rng.uniform(.888,1.374),rng.choice(('plane0','plane1','plane2','poplar1')),1)
    for s in (403.,414.,894.,910.,948.):
        for u in np.arange(-250.,270.,5.98):
            if abs(u)<19.:continue
            q=site(u+rng.uniform(-1.16,.964),s+rng.uniform(-1.7,1.83))
            garden(q,rng.uniform(.925,1.46),rng.choice(('plane1','plane2','poplar0')),1)
    import boulevards
    boulevards.planting(bake,check,reserve)
    print('all trees',len(bake.meta['posts']),flush=True)
    bake.finish()
if __name__=='__main__':run()
