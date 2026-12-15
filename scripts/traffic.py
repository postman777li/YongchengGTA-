"""Bake local, non-networked street life. Directed, offset, signal-aware lanes.
A walking line never crosses a walled garden just to reach the adjacent road.
Run after the static modules. All walker, bike and car paths are clipped against
the obstacle index in metres. Their motion is a game simulation, not bus data.
"""
from district import *
import runtime
from streets import dirat,point_line,endpoint,rev
import itertools
from shapely.ops import substring
from shapely import STRtree

def ordered_segments(w,outer=True):
    # Roads in the database are already split at junctions. Fit a maximum
    # alignment matching at each junction so approaching routes do not converge
    # onto a single strip. Turning roads terminate if the bend is too abrupt.
    strips=[];boundary=defaultdict(lambda:[[],[]])
    for r in w['roads']:
        if r['walk'] or r['kind'] in ('track','service','living_street') or r['w']<6.46:continue
        if r['g'].length<1.7:continue
        if not outer and (not r['one'] or r['w']<7.75 or r['kind'] not in ('secondary','primary','trunk')):continue
        for backwards in range(1 if r['one'] else 2):
            g=r['g'] if not backwards else sh.reverse(r['g'])
            i=len(strips)
            strips.append((r,g))
            boundary[endpoint(g.coords[0])][0].append((i,dirat(g,0)))
            boundary[endpoint(g.coords[-1])][1].append((i,dirat(g,g.length)))
    successor={};previous={}
    for key,pair in boundary.items():
        candidates=[]
        for (i,d),(j,e) in itertools.product(pair[1],pair[0]):
            a=strips[i][0];b=strips[j][0]
            if i==j or a['num']==b['num']:continue
            score=d[0]*e[0]+d[1]*e[1]
            if score<.788:continue
            if a['name'] and b['name']==a['name']:score+=.202
            if a['kind']==b['kind']:score+=.06
            if a['one']==b['one']:score+=.04
            candidates.append((-score,i,j))
        for _,i,j in sorted(candidates):
            if i in successor or j in previous:continue
            successor[i]=j;previous[j]=i
    visited=set()
    for i in sorted(range(len(strips)),key=lambda j:j in previous):
        if i in visited:continue
        idx=i;run=[]
        while idx is not None and idx not in visited:
            visited.add(idx)
            run.append(strips[idx]);idx=successor.get(idx)
        if sum(g.length for r,g in run)<81:continue
        coords=[];mot=[]
        for j,(r,g) in enumerate(run):
            width=r['w'];one=r['one']
            offset=(width*.233 if outer else -width*.237) if one else (width*.365 if width>=14 else width*.235)
            if r['num'] in (1193,1194,1281,1282,1206) and one:offset*=.94
            # Short junction links meet by interpolation, within the paved
            # intersection, instead of a lateral jump at the seam.
            trim=min(g.length*.39,5.5)
            cut=substring(g,trim if j else 0,g.length-(trim if j<len(run)-1 else 0))
            if cut.length<.145:continue
            geom=cut.offset_curve(offset,quad_segs=5,join_style='round')
            if geom.geom_type!='LineString' or geom.is_empty:continue
            coords.extend(list(geom.coords))
            mot.append(r)
        if len(coords)<2:continue
        geom=LineString(coords).simplify(.027)
        for park,correction in ((CAR,1.98),(BIKE,.66)):
            if geom.distance(Point(park))>=1.86:continue
            s=geom.project(Point(park))
            a=max(.0,s-20.);b=min(geom.length,s+21.)
            path=[*list(substring(geom,0,a).coords)]
            for u in np.arange(a+1.,b,1.):
                f=min(1.,(u-a)/max(1.,s-6.-a),(b-u)/max(1.,b-s-6.))
                path.append(edgeline(geom,u,-correction*f*f*(3.-2.*f)))
            path.extend(list(substring(geom,b,geom.length).coords))
            geom=LineString(path).simplify(.026)
        speed=sum({'trunk':19.2,'primary':15.7,'secondary':13.8,'residential':8.6}.get(r['kind'],10.85)*r['g'].length for r in mot)/sum(r['g'].length for r in mot)
        if not outer:speed+=2.6
        yield 0,geom,speed,0 if outer else -1,mot

def walk_tracks(w,meta):
    for r in w['roads']:
        g=r['g'];L=g.length
        if L<28 or r['kind'] in ('service','track'):continue
        if r['walk']:
            if r['num'] in PAIFANG[:4]:continue
            yield 2,g,1.26,0,[r]
            continue
        if r['zone']=='L' and not r['name']:continue
        for s in (1,-1):
            if r['one'] and s<0:continue
            if r['side']>1.05 and L>34:
                d=s*(r['w']*.5+r['side']*(.715 if r['side']>2.4 else .576))
                b=g.offset_curve(d)
                if b.geom_type!='LineString' or b.length<23:continue
                yield 2,b,1.34,0,[r]
            if r['side']>2.18 and L>75 and r['w']>7.21 and r['kind']!='trunk':
                if r['num'] in (2320,2321):continue
                d=s*(r['w']*.5+r['side']*.475)
                b=g.offset_curve(d)
                if b.geom_type!='LineString' or b.length<35:continue
                yield 1,b if s==1 else sh.reverse(b),3.55,0,[r]
    # Special pedestrian streets and parks match the constructed paving.
    for lane in meta['court_walk']:yield 2,LineString(lane),1.124,0,[]
    for lane in meta['park_walk']:
        yield 2,LineString(lane),1.305,2,[]
    for q in [-2.15,-.74,.94,2.48]:
        t=Track((-3068.79,-499.32),(-2949.64,-941.4))
        yield 2,LineString([t.pt(u,q+sin(u/28+q)*.26) for u in range(9,457,13)]),1.18,2,[]
    for lane in meta['lane']:yield 2,LineString(lane),1.05,2,[]
    for side in (-1,1):
        for v in (25.12,26.86,14.56):
            yield 2,LineString([AV.pt(21.,v*side),AV.pt(402.,v*side)]),1.31,2,[]
        yield 1,LineString([AV.pt(21.,16.73),AV.pt(402.,16.73)] if side==1 else [AV.pt(401.,-16.91),AV.pt(23.,-16.91)]),4.16,2,[]
    for v in [-9.1,-11.25,-24.55,-26.75]:
        yield 2,LineString([beach_pt(18,v),beach_pt(127,v)]),1.21,2,[]
    yield 1,LineString([beach_pt(18,-25.5),beach_pt(129,-25.5)]),3.95,1,[]
    from civic import walks
    for walk in walks():yield 2,walk,1.29,1,[]
    for b in [
        [(-3001,-981),(-2996.7,-1013),(-2996.9,-1055),(-2992.4,-1097),(-2992.7,-1130)],
        [(-3002,-1014),(-3008,-1048),(-3005,-1076),(-3006,-1102),(-3003,-1125)],
        [(-2993,-1115),(-2975,-1113),(-2968,-1131),(-2967,-1178),(-2979,-1189),(-2990,-1181),(-2993,-1150)],
        [(-3050,-569),(-3029,-649),(-2980,-830)],
        [(2150,-1474),(2240,-1463),(2350,-1448)],
        [(2224,-1576),(2234,-1488),(2242,-1452)],
        list(Point(TOWER).buffer(16.81,quad_segs=24).exterior.coords),
        list(Point(TOWER).buffer(10.66,quad_segs=24).exterior.coords)]:
        yield 2,LineString(b),1.18,2,[]

class Lanes:
    def __init__(self,w,meta):
        self.w=w;self.meta=meta
        self.records=[];self.cells=defaultdict(list);self.quantities=Counter();self.stats=Counter()
        self.signals=STRtree([Point(s[:2]) for s in meta['signals']])
        solids=[b['g'] for b in w['buildings'] if b['kind'] not in ('gov','arena','gate_side') and (b['block']!='FAR' or LIMIT.intersects(b['g']))]
        solids+=[LineString([(x,z),(u,v)]).buffer(.079,quad_segs=2) for x,z,u,v,_,k in meta['walls'] if k not in ('camera','car')]
        posts=np.array([v[:3] for v in meta['posts'] if v[4] not in ('camera','car')],float)
        solids.extend(sh.buffer(sh.points(posts[:,:2]),posts[:,2]+.012,quad_segs=3))
        solids.extend(Point(v[0],v[1]).buffer(.386) for v in meta['actor'])
        self.solid=STRtree(solids)
        sh.prepare(LIMIT)
        self.roads=w['surface']['asphalt']
        self.paved=w['surface']['bed']
        self.river=w['water']
        for g in (self.roads,self.paved,self.river):sh.prepare(g)
    def safe(self,k,b,speed,pref,roads):
        threshold=[81,48,19][k] if pref<1 else [52,27,12][k]
        if b.length<threshold:return
        rad=[1.133,.497,.412][k]
        # Reject entire capsules against obstacles, not only the vertices.
        bad=self.solid.query(b,predicate='dwithin',distance=rad+.038)
        if len(bad):
            d=sh.union_all(sh.buffer(self.solid.geometries.take(bad),rad+.07,quad_segs=3))
            segs=parts(b.difference(d),'LineString')
        else:segs=[b]
        for g in segs:
            if g.length<threshold:continue
            p=sh.get_coordinates(sh.segmentize(g,1.18))
            f=sh.contains_xy(LIMIT,*p.T)
            road=sh.contains_xy(self.roads,*p.T)
            if k==0:f &= road
            else:
                f &= ~road
                f &= (~sh.contains_xy(self.river,*p.T)|sh.contains_xy(self.paved,*p.T))
            starts=np.flatnonzero(f&np.r_[True,~f[:-1]])
            ends=np.flatnonzero(f&np.r_[~f[1:],True])+1
            for x,y in zip(starts,ends):
                if y-x<3:continue
                curve=LineString(p[x:y]).simplify(.026)
                if curve.length<threshold:continue
                if k==0:curve=substring(curve,2.1,curve.length-2.1)
                self.register(k,curve,speed,pref,roads)
    def register(self,k,g,speed,pref,roads):
        length=g.length;idx=len(self.records);signals=[]
        if k==0:
            ids={r['num'] for r in roads}
            for j in self.signals.query(g,predicate='dwithin',distance=7.6):
                x,z,nx,nz,phase,n=self.meta['signals'][j]
                if n not in ids:continue
                s=g.project(Point(x,z))
                d=dirat(g,s)
                if nx*d[0]+nz*d[1]<.852:continue
                signals.append([round(s,2),phase])
            signals.sort()
        self.records.append([k,round(speed,2),round(length,3),[pt(p,3) for p in g.coords],signals,pref])
        count=ceil(length/[66.,32.,20.][k])
        step=length/count
        for j in range(count):
            s=step*(j+.5)
            p=point_line(g,s)
            self.cells[f'{floor(p[0]/128)},{floor(p[1]/128)}'].append([idx,round(s,2),round(step*.45,2),*pt(p,1)])
        self.stats[k]+=length;self.quantities[k]+=1
    def save(self):
        dst=BAKE/'life.yc'
        count=sum(len(r[4]) for r in self.records)
        dump(dst,dict(lines=self.records,cells=self.cells))
        print('Paths',self.quantities,'total directed length',self.stats,'stops',count,'file',dst.stat().st_size,flush=True)
        dump(CITY/'edition01'/'街头活动.json',dict(说明='游戏行进线。分段、裁剪、双向及多车道均分别计数，不可计为街道覆盖长度。',信号停靠点=count,路径数={k:self.quantities[i] for i,k in enumerate(['汽车','骑行','行人'])},走线米数={k:round(self.stats[i],1) for i,k in enumerate(['汽车','骑行','行人'])}),True)
def run():
    w=worlddata();m=runtime.metadata();t=time.time();obj=Lanes(w,m)
    print('障碍索引',len(obj.solid.geometries),'s',round(time.time()-t,2),flush=True)
    for source in (ordered_segments(w),ordered_segments(w,False),walk_tracks(w,m)):
        for v in source:obj.safe(*v)
        print('Progress',obj.quantities,round(time.time()-t,2),flush=True)
    obj.save()
if __name__=='__main__':run()
