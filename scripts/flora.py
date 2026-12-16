"""Local streetscape planting: forked plane trees, upright poplars, willow curtains and hedges.
The three-dimensional nursery and tree meshes are defined in canopy.py.
"""
from streets import *
import random
# The same plot coordinates are shared between all planting levels.
from canopy import assets,twig
def leafpatch(b,pos,axis,length,front,span,col,theme=0):
    twig(b,pos,scale(unit(axis),length),span,front,tint(col,1.72),3 if theme==1 else 2)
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
