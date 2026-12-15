"""Repeatable Chinese street and residential details, supplemental to houses.yc.

Every placement derives from the adopted polygon and bay spacing. Doors face
open sides. Ground props check street masks, neighbouring footprints, known
fixtures and protected walking routes. No guessed courtyard is walled shut.
"""
from district import *
from buildings import house_color
from collections import defaultdict,Counter
from shapely.strtree import STRtree
import sys,sidewalls,residences
DAY_Y=-.066
CAR_HUE=['cac6be','d4d9da','7e9aab','704435','373b43','f1efed','c8c5bc','435b5a','323d49']
ALLEY_ACCENT=['80302a','772c25','57403a','6f4035','872d23','845147','6f2d2c','773430','903d32']
PATIO_COAT=['325b66','55555a','4d6d62','467473','696760','5a6570','4d5d68','596b81','627074','6c7b7e','45584d']
GATE_GRAD=['b9bcbd','8d9997','788986','75554b','756359','69645f']
SHADE_FABRIC=['657e76','705c58','697580','77504a','c3b59d','8b9996']
ORNAMENT=['7c6751','725c50','4c6862','718080','44686e','4b595f']
MASON=['b4a99a','bcbbad','b3b0a2','a4a197','c6bca9','bfbeb5','c5c7be']
def houseseed(b):
    # Mirrors the bay-width draws in buildings.make(), before any optional features.
    rng=random.Random(stable_seed(b['id']))
    colour=house_color(b,rng)
    seed=rng.randrange(1,193)
    pitch=b['roof'] and b['g'].area>=34 and b['block']!='FAR'
    rng.choice(range(7))
    if pitch:rng.choice(range(8))
    if b['kind']=='hall':rng.choice(range(8))
    if not pitch and b['kind'] in ('flat','tower'):rng.choice(range(5))
    if not pitch and b['kind'] in ('flat','tower','office','public') and b['g'].area>115:
        g=b['g']
        centers=[g.representative_point().coords[0]]
        if g.area>700:centers.append(g.centroid.coords[0])
        for j,p in enumerate(centers):
            if Point(p).distance(g.boundary)<1.15 or j==1 and math.dist(centers[0],centers[1])<8:continue
            if rng.random()<.78:rng.uniform(.72,1.03)
    width=rng.uniform(4.1,5.7) if b['kind']=='hall' else rng.uniform(3.18,4.)
    return colour,width,pitch,seed
class EmptyArea:
    """Metric collision checks for decorating public forecourts."""
    def __init__(self,w,extra=()):
        self.w=w
        self.slots=defaultdict(list)
        self.guards=[]
        self.store=load(BAKE/'district.json')
        self.walks=[LineString(a).buffer(1.14) for a in self.store['lane']]
        self.hulls=[b['g'] for b in w['buildings']]
        self.hulls.extend(Polygon(m['footprint']).buffer(.018) for m in self.store['shops_detail'] if 'footprint' in m)
        self.index=STRtree(self.hulls)
        self.water=w['water'];sh.prepare(self.water)
        self.road=w['surface']['bed'];sh.prepare(self.road)
        self.walks.append(next(r['g'] for r in w['roads'] if r['num']==survey.NO+1).buffer(.893))
        from garden_layout import reservation
        self.district=sh.union_all([survey.TRACK.buffer(.55),PARK,SQUARE,reservation(),Point(*DONG_GATE).buffer(21.),Point(*STADIUM).buffer(113),self.water.intersection(box(3530,1450,3930,1700)).buffer(33),*self.walks])
        sh.prepare(self.district)
        self.spares=[Point(p['spawn']).buffer(2.3,quad_segs=6) for p in BOOK]+[Point(p).buffer(4.) for p in (BIKE,CAR)]
        from avenue_plan import sanctuary
        self.spares.append(sanctuary(w))
        self.reserve=sh.union_all(self.spares);sh.prepare(self.reserve)
        for key in ('streets','trees','district','landmarks',*extra):
            meta=load(BAKE/(key+'.json'))
            for x,z,r,h,k in meta.get('posts',[]):self.occupy((x,z),r+.06)
            for x,z,u,v,h,k in meta.get('walls',[]):self.guards.append(LineString(((x,z),(u,v))))
            for x,z,u,v,hw,hd,h in meta.get('steps',[]):self.guards.append(rect((x,z),(u,v),hw*2.,hd*2.))
        self.hard=STRtree(self.guards)
    def occupy(self,p,r):
        self.slots[(int(p[0]//6),int(p[1]//6))].append((p,r))
    def near(self,p,r):
        u,v=int(p[0]//6),int(p[1]//6)
        for k in (u-1,u,u+1):
            for j in (v-1,v,v+1):
                for q,s in self.slots.get((k,j),()):
                    if (q[0]-p[0])**2+(q[1]-p[1])**2<(r+s)**2:return True
        return False
    def isfree(self,p,r=.5,public=True,lawn=True,hulls=True):
        if self.near(p,r):return False
        t=Point(p);buf=t.buffer(r,quad_segs=4)
        if self.water.intersects(buf) or self.reserve.intersects(buf) or self.district.intersects(buf):return False
        if public and self.road.intersects(buf):return False
        if hulls and self.index.query(buf,predicate='intersects').size:return False
        if lawn and self.hard.query(buf,predicate='intersects').size:return False
        return True
    def exterior(self,p,n,l,w=2.33,skip=-1):
        g=rect(shift(p,n,l*.5+.045),n,w,l)
        if self.district.intersects(g) or self.water.intersects(g):return False
        if self.hard.query(g,predicate='intersects').size:return False
        if self.reserve.intersects(g):return False
        if self.index.query(g,predicate='intersects').size:return False
        return True
    def floor(self,p):
        if self.w['surface']['pave'].contains(Point(p)):return .159
        if self.w['surface']['foot'].contains(Point(p)):return .05
        return DAY_Y
def write_stats(bake,out,totals):
    csvfile=CITY/'edition01'/'院落与屋面.csv'
    with csvfile.open('w',encoding='utf-8-sig',newline='') as fd:
        cw=csv.writer(fd)
        cw.writerow(['建筑ID','街区','入口模块数','外机','窗罩','窗台','防护窗','屋面组件','前院点缀','附注'])
        cw.writerows(out)
    dump(CITY/'edition01'/'院落计数.json',dict(范围='按采用轮廓定位的外观模块，均为暂估。未把院门当成室内通道。',采用户型轮廓数=len(out),分项统计=dict(totals)),True)
    print('院落',len(out),totals,flush=True)
class BackStreet:
    def __init__(self,bake,w):
        self.bake=bake;self.w=w
        self.test=EmptyArea(w)
        self.roads={r['num']:r for r in w['roads']}
        self.shops=dict(load(BAKE/'houses.json')['shops'])
        self.totals=Counter();self.out=[]
    def roof(self,b,site,c,n,colour,rng):
        g=b['g'];h=b['h'];kind=b['kind'];r=site.distance(g.boundary)
        attics=kind in ('flat','tower','office','public')
        if r<1.03 or residences.has_hips(b):return
        p=site.coords[0]
        if b['id'][:8]=='a506e687':
            for x in range(-2898,-2854,3):
                for z in range(-1332,-1317,2):
                    q=(x+.67,z+.166)
                    if g.contains(rect(q,(.0,1.),3.,1.92)):
                        c.prop('pv_set',xyz(q,h-.015),(.0,1.),(.918,.928,.952))
            return
        if b['roof'] and g.area>=34:
            # Gabled dwellings get a short cylindrical flue embedded just below the ridge.
            if rng.random()<.37 and g.area>33 and kind!='hall':
                box0=g.minimum_rotated_rectangle
                aa,bb,cc=box0.exterior.coords[:3]
                if math.dist(aa,bb)<math.dist(bb,cc):aa,bb=bb,cc
                axis=twod(aa,bb)
                q=shift(box0.centroid.coords[0],axis,math.dist(aa,bb)*rng.uniform(-.31,.31))
                if g.contains(Point(q)):
                    rh=min(2.,max(.70,math.sqrt(g.area)*.105))
                    c.prop('roofvent',xyz(q,h+rh-.636),n,(.735,1.36,.688))
            return
        if kind=='hall':
            if r>2.4:
                for j in range(-2,3):
                    q=off(p,n,j*r*.38,.0)
                    c.prop('turbine',xyz(q,h-.023),n,1.34)
            return
        if not attics and r>2.43 and b['zone']=='W' and stable_seed(b['id']+'pv')%7==0:
            d=(.14,.99015)
            total=0
            for u in [.0,-3.37,3.37]:
                for v in [.0,-2.14,2.14]:
                    q=off(p,d,u,v)
                    if g.contains(rect(q,d,3.527,2.19)):
                        c.prop('pv_set',xyz(q,h-.023),d)
                        total+=1
            if total:return
        if not attics and r>2.65 and g.area>67. and rng.random()<.36:
            # A second little room or stair cap is common on the flat roofs.
            q=off(p,n,r*.31,-r*.2)
            scale=rng.uniform(.71,1.15)
            if g.contains(Point(q).buffer(scale*1.88,quad_segs=4)):
                c.prop('roofhut',xyz(q,h-.017),n,scale,colour)
        if not attics and rng.random()<.225 and r>1.52:
            c.prop('solar',xyz(off(p,n,-r*.48,r*.061),h-.053),(.11,.99393),rng.uniform(.663,.948))
        if not attics and rng.random()<.156 and r>1.3:
            c.prop('aerial',xyz(off(p,n,-r*.491,-r*.461),h-.022),rng.uniform(0.,math.tau),rng.uniform(.661,1.072))
        if r>1.5 and (attics or rng.random()<.57):
            count=min(6,max(1,round(g.area/182.)))
            for j in range(count):
                q=off(p,n,(j+.5-count*.5)*3.42,r*.74)
                if attics and math.dist(p,q)<3.89:continue
                if g.contains(Point(q).buffer(.733,quad_segs=4)):
                    c.prop('roofvent',xyz(q,h-.012),n,rng.uniform(.71,1.18))
            if attics and r>5. and rng.random()<.71:
                for j in range(min(6,int(math.sqrt(g.area)/7.))):
                    q=off(p,n,(j-1.5)*3.29,-r*.724)
                    if math.dist(p,q)<4. and r>4.:continue
                    if g.contains(Point(q).buffer(1.673,quad_segs=4)):
                        c.prop('solar',xyz(q,h+.007),(.08,.99679),rng.uniform(.843,1.039))
    def edges(self,b,span,site,rng):
        # Evaluate wall normal against the closest public road. Retain other
        # open walls for courtyard entrances if no public one is suitable.
        g=b['g'];dwell=self.shops.get(b['id'],[])
        road=self.roads.get(b['road'])
        if not road:return []
        seg=road['g'];edges=[]
        xy=g.exterior.coords[:]
        for u,v in zip(xy,xy[1:]):
            length=math.dist(u,v)
            if length<2.54:continue
            center=mix(u,v,.5);n=left(twod(u,v))
            bays=max(1,round(length/span));w=length/bays
            t=Point(center)
            q=seg.interpolate(seg.project(t)).coords[0]
            towards=twod(center,q)
            dot0=np.dot(n,towards)
            gap=math.dist(q,center)-.5*road['w']-road['side']
            edge_shop=any(k[2]*n[0]+k[3]*n[1]>.979 and math.dist(k[:2],center)<length*.51+.23 for k in dwell)
            score=(min(length,23.)*.66+max(.0,dot0)*(8. if gap>38 else 17.))*(1.3 if gap<12. else 1.)+rng.random()*1.4
            edges.append((score,center,n,length,bays,w,edge_shop,gap,dot0))
        edges.sort(reverse=True)
        return edges
    def entry(self,b,m0,m,c,centre,n,length,bays,w,road_gap,facing,unit,rng,medium=False):
        kind=b['kind']
        western=kind=='west';small=kind in ('west','east')
        order=sorted(range(bays),key=lambda k:abs(k+.5-bays/2)+rng.random()*.667)
        if western and rng.random()<.6:order=list(range(bays))[::rng.choice((-1,1))]
        count=0
        arrived=set()
        for j in order[:max(3,min(12,bays))]:
            if count>=1 and (kind!='flat' or length<29. or count>=max(1,int(length/27.))):break
            if any(abs(k-j)*w<17. for k in arrived):continue
            p=off(centre,n,(j+.5-bays*.5)*w,.025)
            width=min(w-.16,3.01 if small else 3.86)
            if width<2.024:continue
            if not self.test.exterior(p,n,1.67,min(width,2.95)):continue
            if self.test.near(shift(p,n,1.09),.64):continue
            if self.w['surface']['asphalt'].intersects(Point(shift(p,n,.89))):continue
            if small:
                k=rng.choices([0,1,2],[47,28,25] if western else [14,32,54])[0]
                module='court'+str(k);color=rng.choice([ALLEY_ACCENT,PATIO_COAT,GATE_GRAD][k])
                size=(width/2.55,min(1.199,max(.831,unit*.97/2.819)),1.)
                tint0=with_colour(color)
            else:
                k=1 if b['h']>=23 or rng.random()<.52 else 0
                module='lobby'+str(k);color=None
                size=(width/3.18,min(1.14,max(.897,unit*.994/(3.+.27*k))),1.)
                tint0='fff'
            y=self.test.floor(shift(p,n,.31))
            m.prop(module,xyz(p,y),n,size,tint0)
            # Keep the player clear of the threshold and projecting door frame.
            self.bake.wall(off(p,n,-width*.499,.223),off(p,n,width*.499,.223),min(2.84,unit*.96),'wall')
            self.test.occupy(shift(p,n,.716),.874)
            if small and rng.random()<.643:
                a=off(p,n,width*.537,.015)
                c.prop('water_meter',xyz(a,y),n,(.764,.867,.878))
            elif not small and rng.random()<.65:
                c.prop('entryboard',xyz(off(p,n,-width*.52-.351,.066),y+1.38),n)
            if facing>.6 and road_gap<30. and rng.random()<(0.17 if small else .32):
                self.bake.meta['light'].append([*pt(shift(p,n,.677)),round(2.64*size[1],2),3])
            if rng.random()<.63:
                for s in (-1,1) if rng.random()<.44 else [rng.choice((1,-1))]:
                    q=off(p,n,s*(width*.419+.24),.659)
                    if not self.test.isfree(q,.355):continue
                    self.test.occupy(q,.322)
                    c.prop('porchgreen',xyz(q,y-.01),n,rng.uniform(.66,1.12))
                    self.bake.coll(q,.169,y+.473,'soft')
            count+=1;arrived.add(j)
        return arrived

    def skins(self,b,ed,c,m,entered,unit,rng,index):
        score,p,n,length,bays,w,shops,gap,face=ed
        small=b['kind'] in ('east','west')
        close=gap<24 and face>.42
        if b['kind']=='hall' or b['h']<3.24:return
        if not self.test.exterior(p,n,.655,min(length*.84,3.)):return
        floors=b['floors'];g=b['g']
        bright=b['kind'] in ('public','office')
        if small and gap>55 and index and rng.random()>.24:return
        sills=rng.random()<(.72 if close else .43)
        sill_color=rng.choice(MASON)
        metal=rng.choice(ORNAMENT)
        grill=(b['zone']=='W' or b['floors']<8) and not bright and rng.random()<.43
        porch=rng.choice(SHADE_FABRIC) if small and rng.random()<.325 else ''
        count=0
        first=1 if shops else 0
        for j in range(bays):
            if count>=19:break
            wallx=(j+.5-bays*.5)*w
            q=off(p,n,wallx,.053)
            if (j%3==0 or bays<=3) and not self.test.exterior(q,n,.48,min(1.2,w*.61)):continue
            breadth=(.542 if b['kind']=='west' else .681)*w
            sillh=(.286 if b['kind']=='west' else .267)*unit
            if sills and not bright and rng.random()<.79:
                # Same projected height as the facade shader. Concrete lip and shallow drip.
                for i in range(first,min(floors,4)):
                    if i==0 and j in entered:continue
                    c.prop('windowsill',xyz(q,sillh+i*unit),n,(breadth*.524,1.,1.),sill_color)
            if j not in entered and not shops and grill and rng.random()<.73:
                h0=.539*unit
                c.prop('security',xyz(q,h0),n,(min(w*.77,breadth*1.025)/1.895,unit*.309,1.),'dddcd6')
            if porch and j%2==1 and (not shops or floors>1):
                if j not in entered or first!=0:
                    c.prop('raincap',xyz(q,(first+.881)*unit),n,(min(breadth+.28,w*.916)/2.3,1.,.98),with_colour(porch))
            if not bright and rng.random()<(0.2 if close else .053) and floors>=2:
                y=(rng.randrange(1,min(floors,6))+.72)*unit
                if j not in entered:c.prop('clothesline',xyz(q,y),n,(min(w/3.,1.15),1.,1.),rng.choice(('d6c3b4','b6d4d7','b1bbc0')))
            if rng.random()<(.48 if close else .26) and w>=2.95 and floors>=2:
                # Mount the unit at the wall pier, independent of the window glass.
                side=-1 if j>=bays-1 else 1
                unit0=off(q,n,side*w*.408,.121)
                total=0
                for f in range(1,min(9,floors)):
                    if rng.random()<(.65 if not small else .85):
                        c.prop('aircon',xyz(unit0,unit*(f+.373)),n,rng.uniform(.795,.961),rng.choice(('fff','d8e1da','dcdcdf','c2c9c5','dddbce')))
                        total+=1
                        count+=1
                if total and rng.random()<.66:
                    q1=off(unit0,n,-side*.39,-.077)
                    h=max(3.,min(floors*unit*.937,9.*unit))
                    c[0].pole(*q1,.06,h,.034,'d4d3cc',METAL,5,cap=False)
            count+=1
        if length>5.7 and index==0 and rng.random()<.77 and g.area>41.:
            q=off(p,n,length*.5-.21,.083)
            height=max(1.,b['h']-.116)
            m[0].pole(*q,.004,height,.057,'a5ada6',METAL,6,cap=False)
            for level in range(1,min(14,floors)):
                c[0].pole(*q,unit*level,.063,.071,'737974',METAL,6,cap=False)
            if not shops:
                shade=metal if small else rng.choice(['748182','74695b','676e70'])
                m[0].box(xyz(shift(p,n,.006),.226),length-.018,.637,.068,shade,CEMENT,d=n,shade=True)
            if floors>=2 and index==0:
                y=unit+.04
                m[0].box(xyz(shift(p,n,.033),y),length+.034,.115,.201,sill_color,CEMENT,d=n)
        return True
    def green(self,p,n,w,l,rng,med,near):
        # Small brick planter set back from the nearest pavement.
        n=polar(n,rng.uniform(-.021,.021))
        grey=rng.choice(('a7a99e','958d7d','aea692','8b8d86','978578'))
        med[0].box(xyz(p,.093),w,.333,l,grey,CEMENT,d=n,shade=True,bottom=False)
        med[0].box(xyz(p,.241),w+.054,.072,l+.052,'b1aa99',CEMENT,d=n)
        med[1].rect(p,n,w-.161,l-.176,.282,'5d6444',(7.,.0),quad_uv(w/3.,l/3.))
        self.bake.wall(off(p,n,-w*.41,.0),off(p,n,w*.41,.0),.37,'soft')
        count=max(2,round(w/.91))
        for k in range(count):
            q=off(p,n,(k+.5-count*.5)*w/count,rng.uniform(-.145,.145))
            plant=rng.choice(('groundcover','groundcover','shrub','flowers'))
            med.prop(plant,xyz(q,.293),rng.uniform(0.,math.tau),rng.uniform(.526,.783) if plant=='shrub' else rng.uniform(.63,1.14),rng.choice(('ede3ae','d1daaf','ebeed5','e5ebc8')))
        self.test.occupy(p,w*.44+.107)
    def apron(self,b,ed,med,c,rng):
        score,p,n,length,bays,w,shops,gap,face=ed
        if gap<3.3 or face<.66 or gap>31.9 or length<4:return
        if b['land'] in ('industrial','school','pitch','hospital','kindergarten'):return
        r=self.roads[b['road']]
        if r['num']==survey.NO or r['walk'] or r['kind'] in ('service','footway','living_street'):return
        if not self.test.exterior(p,n,gap*.57,1.92):return
        # Keep the middle strip open for a person on foot. Do not add any
        # vehicles, trees, or planters to a mapped road or sidewalk mask.
        if 5.7<gap<24.2 and length>7.75 and rng.random()<.6:
            width=min(16.,length-.28);depth=min(gap-.41,7.21)
            q=off(p,n,.0,depth*.5+.11)
            g=rect(q,n,width,depth)
            if not self.test.index.query(g,predicate='intersects').size and not self.test.district.intersects(g) and not self.test.road.intersects(g):
                med[1].rect(q,n,width,depth,-.053,rng.choice(MASON),(2.,.0),quad_uv(width/2.93,depth/2.93))
                med[1].rect(off(q,n,0.,depth*.5-.084),n,width,.126,-.05,'817b6a',(1.,.0),quad_uv(width/2.,.112))
        count=round(length/5.33)
        for k in range(count):
            x=(k+.5-count*.5)*length/count
            slot=off(p,n,x,gap*.674)
            if math.dist(p,slot)<2.3:continue
            if self.test.reserve.intersects(Point(slot).buffer(2.19)):continue
            choice=rng.random()
            if choice<.315 and gap>9.6 and length>9 and abs(x)>1.5:
                if not self.test.isfree(slot,2.583):continue
                if self.test.near(shift(slot,n,-2.31),1.37):continue
                # Short marked curbside bay. Presentation only.
                d=polar(n,rng.choice((-.19,.0,.165))+rng.choice((0.,pi)))
                color=rng.choice(CAR_COLOURS)
                which=rng.choice(('commuter','commuter','estate'))
                variation=stable_seed((round(slot[0],2),round(slot[1],2)))%11
                if variation<=1:which='mini'
                if variation==2:which='wagon'
                wrap_physical(self.bake,slot,d,3.12 if which=='mini' else 4.45,1.56 if which=='mini' else 1.79,which,-.055,color,1.896 if which=='wagon' else 1.574,'solid',layer=2,vehicle=True)
                self.test.occupy(slot,2.48)
                # Match the space occupied by the car. This layer lies above
                # the garden ground, clear of the road and the tyres.
                pad=rect(slot,d,2.887,5.223)
                if not self.test.water.intersects(pad) and not self.test.road.intersects(pad):
                    med[1].rect(slot,d,2.887,5.223,-.0542,'928f84',(4.,.0),quad_uv(1.04,1.93))
                    med[1].rect(slot,d,1.835 if which!='mini' else 1.47,4.318 if which!='mini' else 2.891,-.051,'514f48',(4.,.0),quad_uv(.715,1.446))
                for side in (-1.,1.):
                    q=off(slot,d,1.319*side,0.)
                    med[0].rect(q,d,.089,4.95,-.039,'dfdfd2')
                self.totals['停车格']+=1
            elif choice<.528 and gap>5.9 and abs(x)>1.35 and self.test.isfree(slot,2.15):
                self.green(slot,n,rng.uniform(2.18,3.743),rng.uniform(.857,1.3),rng,med,c)
                self.totals['花池']+=1
            elif choice<.688 and gap>4.1:
                if self.test.isfree(slot,1.12):
                    k0=rng.choice(('cycle','moped','moped'))
                    trike=(choice>.654 and gap>5.021 and self.test.isfree(slot,1.23))
                    if trike:k0='runabout'
                    wrap_physical(self.bake,slot,polar(n,rng.uniform(-.61,.61)+rng.choice((.0,pi))),1.914 if trike else 1.64,1.0 if trike else .616,k0,-.053,rng.choice(VEHICLE_COLOURS),1.763 if trike else 1.171,'solid',.95,layer=3,vehicle=True)
                    self.test.occupy(slot,1.239 if trike else 1.068)
                    if trike:self.totals['带篷电动三轮']+=1
                    self.totals['非机动车']+=1
            elif choice<.836 and gap>7.17 and abs(x)>2.3 and self.test.isfree(slot,1.663):
                s=rng.uniform(.625,.88)
                med.prop(rng.choice(('plane0','plane1','plane2')),xyz(slot,-.06),rng.uniform(0.,math.tau),s,rng.choice(('e2e6d3','fcf6ef','d6d7b4','f1e8cb')))
                med.prop('treewell',xyz(slot,-.078),n)
                self.bake.coll(slot,.19,5.5,'tree')
                self.test.occupy(slot,1.218);self.totals['补植']+=1
            elif choice<.916 and gap>5.94 and self.test.isfree(slot,1.12):
                obj=rng.choice(('bin','toolbox','seat','seat'))
                wrap_physical(self.bake,slot,n,.442,1.33,obj,-.052,'fff',1.05,layer=3)
                self.test.occupy(slot,1.028)
                self.totals['小品']+=1
    def dress(self,b):
        if b['block']=='FAR' or b['kind'] in ('arena','gov','gate_side','business'):return
        g=b['g'];key=b['id'];address=g.centroid.coords[0]
        if g.area<12.:return
        near=self.bake.cell(address,3);mid=self.bake.cell(address,2)
        before=Counter({k:len(v) for k,v in near.prefabs.items()})
        for k,v in mid.prefabs.items():before[k]+=len(v)
        colour,span,pitch,seed=houseseed(b)
        rng=random.Random(stable_seed(key+'_alley'))
        site=g.representative_point()
        unit=(b['h']+.32)/(b['floors']+.1)
        walls=self.edges(b,span,site,rng)
        if not walls:return
        a=walls[0]
        self.roof(b,site,mid,a[2],colour,rng)
        door=False
        count=0
        if b['kind']!='hall':
            finished=set();entries={}
            for i,ed in enumerate(walls[:min(4,len(walls))]):
                score,p,n,length,bays,w,shop,gap,face=ed
                if i>=2 and door and length<10.:continue
                arrived=set()
                if not shop and not door:
                    arrived=self.entry(b,None,mid,near,p,n,length,bays,w,gap,face,unit,rng)
                    if arrived:
                        door=True;count+=len(arrived)
                entries[i]=arrived
                if i<=1 or gap<24 and face>.57:
                    if self.skins(b,ed,near,mid,arrived,unit,rng,i):finished.add(i)
                if i<2 and gap<34 and face>.45:self.apron(b,ed,mid,near,rng)
            for index,wall in enumerate(walls[:6]):
                if index not in finished:
                    if sidewalls.exposed(self.test,b,wall,near,mid,unit,entries.get(index,())):self.totals['山墙细化']+=1
        delta=Counter()
        for group in (near,mid):
            for k,v in group.prefabs.items():delta[k]+=len(v)
        for k in list(delta):delta[k]=(delta[k]-before[k])//16
        self.totals.update(delta)
        self.out.append([key,b['block'],count,delta['aircon'],delta['raincap'],delta['windowsill']+delta['stone_reveal'],delta['security']+delta['window_cage'],sum(delta[k] for k in ('roofvent','turbine','aerial','roofhut','solar','pv_set')),sum(delta[k] for k in ('porchgreen','seat','moped','mini','wagon','commuter','estate','bin','toolbox','flowers','cycle','runabout')), '通用外观，开间和细节未实勘'])
    def run(self):
        groups=defaultdict(list)
        for b in self.w['buildings']:
            if b['block']!='FAR':groups[keypos(b['g'].centroid.coords[0])].append(b)
        for i,(key,items) in enumerate(sorted(groups.items())):
            if '--test' in sys.argv and not (-13<=key[0]<=-11 and -5<=key[1]<=-1 or 14<=key[0]<=22 and -2<=key[1]<=1):continue
            # All wall details stay in the parent house's stream cell, even on an edge.
            self.bake.mark=key
            for b in items:self.dress(b)
            if i%50==0:print(round(time.time()-self.bake.start,1),i,'/',len(groups),len(self.out),flush=True)
        self.bake.finish();write_stats(self.bake,self.out,self.totals)
def run():
    w=worlddata()
    bake=Bake('alleys')
    BackStreet(bake,w).run()
if __name__=='__main__':run()

