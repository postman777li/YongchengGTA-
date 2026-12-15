"""Ground, street furniture and planting on the estimated public park loops."""
from park_sports import *
from garden_layout import FILE,shape,ROSE,PLAZA_GREEN,fancy_plan
import park_sports
from shapely import STRtree
import csv
def mosaic(bake,g,y,co,code,scale=3.41,rank=1):
    if g.is_empty:return
    x0,z0,x1,z1=g.bounds
    for i in range(floor(x0/256),ceil(x1/256)):
        for j in range(floor(z0/256),ceil(z1/256)):
            pad=clip(g,i*256,j*256)
            if pad.area<.003:continue
            bake.cell((256*i+127.,256*j+127.),rank)[1].poly(pad,y,co,(code,.0),scale)
def record(bake,g):
    for p in parts(g):
        if p.area<.034:continue
        bake.meta['court_pave'].append([line(p.exterior,3),*[line(v,3) for v in p.interiors if len(v.coords)>3]])
def install(bake,w,data):
    byid={r['id']:r for r in w['land']}
    exclusions=[]
    for layer in ('trees','streets','district','landmarks','alleys',None):
        m=load(BAKE/(layer+'.json')) if layer else bake.meta
        pts=[(x,z) for x,z,*rest in m.get('posts',[])]
        if pts:exclusions.extend(sh.points(pts))
        if layer in ('landmarks','district','streets',None):
            exclusions.extend([LineString(((x,z),(a,b))) for x,z,a,b,*rest in m.get('walls',[])])
    exclusions.extend([b['g'] for b in w['buildings']])
    exclusions.extend(fancy_plan(key).buffer(4.1) for key in (ROSE,PLAZA_GREEN))
    blockers=STRtree(exclusions)
    keep=clean(shape(data['reserve']));sh.prepare(keep)
    for g in (w['water'],w['surface']['bed'],LIMIT):sh.prepare(g)
    total=Counter()
    for rec in data['parks']:
        g=byid[rec['id']]['g'];sh.prepare(g)
        cnt=Counter()
        key=rec['id'][:8]
        rng=random.Random(stable_seed(key))
        safe=clean(shape(rec['pave']))
        stone,brick,track=[clean(shape(l)) for l in rec['layers']]
        paver=rng.choice(['c5bdad','bdbaae','b8afa3','cbc4b6','bdb8a9'])
        mosaic(bake,safe,-.063,'8a8b80',1)
        mosaic(bake,stone,-.055,paver,1)
        mosaic(bake,brick,-.048,rng.choice(['b09c84','b9afa3','b39380']),2,3.177)
        mosaic(bake,track,-.041,rng.choice(['a6533b','b3654e','427a78','9c523f']),9,3.917)
        # Border paint on the jogging surface. No paint at crossings.
        if track.area>33.:
            rim=track.buffer(-.141,quad_segs=2).boundary.buffer(.046,quad_segs=2).difference(sh.union_all([stone,brick]).buffer(.26,quad_segs=2))
            mosaic(bake,rim,-.033,'e1dec3',9,2.9,2)
        record(bake,safe)
        seen=defaultdict(list)
        def free(q,r=1.023):
            p=Point(q)
            if not g.contains(p) or not LIMIT.covers(p) or w['water'].intersects(p) or w['surface']['bed'].intersects(p) or keep.intersects(p):return False
            if blockers.query(p,predicate='dwithin',distance=r+1.023).size:return False
            if any(h.distance(p)<r+.42 for h in (bank,street)):return False
            x,z=floor(q[0]/9),floor(q[1]/9)
            for i in range(x-1,x+2):
                for j in range(z-1,z+2):
                    if any(math.dist(p0,q)<r+w0 for p0,w0 in seen.get((i,j),[])):return False
            seen[(x,z)].append((q,r))
            return True
        frame=box(*g.bounds).buffer(4.,quad_segs=2)
        bank=w['water'].intersection(frame)
        street=w['surface']['bed'].intersection(frame)
        for ix,(pts,width,theme) in enumerate(rec['walks']):
            path=LineString(pts)
            if path.length>13.8:bake.meta['park_walk'].append(pts)
            cnt['步道m']+=path.length
            if path.length<24.:continue
            step=rng.uniform(15.745,21.183)
            for j,t in enumerate(np.arange(8.72,path.length-5.,step)):
                y=point_line(path,t);tangent=dirat(path,t)
                n=right(tangent) if (j+ix)%2 else left(tangent)
                q=shift(y,n,width*.5+2.397)
                kind='lamp' if j%2==0 else 'seat' if j%6==3 else 'bin' if j%10==5 else 'tree'
                if free(q,1.86 if kind=='tree' else .9 if kind=='seat' else .47):
                    d=rev(n)
                    if kind=='lamp':lamp(bake,q,d,-.064,rng.uniform(.969,1.038))
                    elif kind=='seat':
                        stand_bench(bake,q,d)
                        for s in (-1,1):
                            a=off(q,d,1.423*s,-.281)
                            if free(a,.333):bake.cell(a,3).prop('flowers',xyz(a,-.037),rng.random()*TAU,1.137)
                    elif kind=='tree':
                        scale0=rng.uniform(.88,1.267)
                        t0='willow' if bank.distance(Point(q))<19. else rng.choice(['plane0','plane2','plane1','poplar0'])
                        a0=rng.random()*TAU
                        bake.cell(q,2).prop(t0,xyz(q,-.072),a0,scale0)
                        family='plane' if 'plane' in t0 else 'poplar' if 'poplar' in t0 else 'willow'
                        bake.cell(q,1).prop('far_'+family,xyz(q,-.072),a0,scale0)
                        bake.coll(q,.18*scale0,4.593,'tree')
                    else:
                        bake.cell(q,2).prop('bin',xyz(q,-.058),d)
                        bake.coll(q,.388,1.07)
                    cnt[kind]+=1
                if rng.random()<.38:
                    p=off(y,n,.0,-width*.5-2.194)
                    for k in range(rng.randint(2,7)):
                        a=off(p,n,(k-2)*1.235,rng.uniform(-.532,.0))
                        if not free(a,.57):continue
                        angle=rng.random()*TAU
                        bake.cell(a,2).prop('shrub',xyz(a,-.058),angle,rng.uniform(.744,1.169))
                        bake.cell(a,3).prop('flowers',xyz(a,.318),angle,rng.uniform(.761,1.229),'fad9e1')
                        cnt['shrub']+=1
        cnt['硬地㎡']=safe.area
        info=dict(id=rec['id'],bounds=[round(x,2) for x in g.bounds],note='开放绿地轮廓内按宽度、临水、邻路关系估设步道。不作通行资料。')
        info.update({k:round(u,2) for k,u in cnt.items()})
        bake.meta['public_garden'].append(info)
        total.update(cnt)
    print('园路',len(data['parks']),{k:round(v,2) for k,v in total.items()},flush=True)

def report(bake):
    ed=CITY/'edition01'
    with (ed/'园路与设施.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['绿地源ID','本地范围','估设步道米（含搭接）','铺装㎡','园灯','座凳','垃圾桶','补植乔木','花灌木','依据'])
        for row in bake.meta['public_garden']:
            out.writerow([row.get(k,0) for k in ('id','bounds','步道m','硬地㎡','lamp','seat','bin','tree','shrub','note')])
    with (ed/'运动场.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['场地源ID','采用位置','朝向','宽米','长米','推测用途','依据与冲突'])
        for row in bake.meta['pitches']:
            out.writerow([row['source'],row['p'],row['d'],*row['size'],row['application'],row['note']])

def build(bake,w):
    install(bake,w,load(FILE))
    park_sports.choices(bake,w)
    import garden_scenes
    garden_scenes.create(bake,w)
    report(bake)
if __name__=='__main__':
    b=Bake('trial_green');w=worlddata()
    install(b,w,load(FILE))
    park_sports.choices(b,w)
    b.finish()

