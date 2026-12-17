"""Select unobstructed straight sections of the V3 routes. Run with tools/Python."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from drive_park import A, Pavement, table
from math import hypot, degrees, atan2, sin, cos, radians
import random,json
from shapely import LineString, Point, STRtree
rng=random.Random(20261217)
def load(name):return json.loads((A/(name+'.json')).read_text('utf8'))
vehicles=load('drivable')+[a for a in load('school')['instances'] if a[0].startswith('SM_YC_') and 'CourtBays' not in a[0]]
def shape(o):
    k,x,y,h,_,yaw=o
    r=radians(yaw)
    car='Sedan' in k or 'Cross' in k
    return LineString([(x-sin(r)*t,-y-cos(r)*t) for t in ([-1.65,1.65] if car else [-.6,.6])]).buffer(1.14 if car else .42)
parked=STRtree([shape(o) for o in vehicles])
pave=Pavement()
g=table('guide')
focus=[(3283.,-1468.),(2240.,-1498.),(-3067.,-504.),(5058.,-3193.),(4285.,37.)]+[a['spawn'] for a in g['places']]
marks=focus+[a['p'] for a in table('addresses') if a['rank']<=2]
cars=[];walks=[]
for k,rate,length,pts,signals,pref in table('life')['lines']:
    if k==1:continue
    car=k==0
    limit=156 if car else 19
    start=0
    for a,b in zip(pts,pts[1:]):
        ax,az=a;bx,bz=b
        L=hypot(bx-ax,bz-az);base=start;start+=L
        if L<limit+6:continue
        ex=(bx-ax)/L;ez=(bz-az)/L
        def p(t):return ax+ex*t,az+ez*t
        if hypot(ax+355.6,az+1513.6)<225 or hypot(bx+355.6,bz+1513.6)<225:continue
        # Split each road at parked vehicles with enough space for the chassis.
        line=LineString([a,b])
        hazards=parked.query(line,predicate='dwithin',distance=1.22 if car else .49)
        bound=5.6 if car else 2.4
        at=bound
        for stop in sorted([line.project(parked.geometries[i].centroid) for i in hazards])+[L]:
            span=stop-bound-at
            if span>=limit:
                length=min(span,635. if car else 54.)
                for j in range(min(4,round(span/length))):
                    d=at+j*(span-length)/max(1,min(4,round(span/length))-1)
                    if not all(pave(*p(d+length*v/9))==(1 if car else 2) for v in range(10)):continue
                    mid=p(d+length/2)
                    if hypot(mid[0]+355.,mid[1]+1514.)<210:continue
                    if not car and hypot(mid[0]-3293.,mid[1]+1559.)<83:continue
                    if car:
                        sign=next(([t-base-d-4.,n] for t,n in signals if 20<t-base-d<length-13),[-100.,0])
                        cars.append([p(d),p(d+length),rate,sign])
                    else:walks.append([p(d),p(d+length),rate])
            at=stop+bound
def choose(rows,number,car):
    pool=[(LineString(row[:2]),row) for row in rows]
    out=[];origins=[]
    for a in focus+focus+marks:
        point=Point(a)
        if not pool or len(out)>=number:break
        for _ in range(4):
            entry=min(pool,key=lambda t:t[0].distance(point))
            line,row=entry
            if line.distance(point)>(340 if car else 198):break
            pool.remove(entry)
            s=max(.13,min(.82,line.project(point)/line.length+rng.uniform(-.115,.115)))
            p=line.interpolate(s,normalized=True)
            if any(p.distance(q)<(31. if car else 7.5) for q in origins):continue
            origins.append(p)
            out.append([*row,s])
            break
    return out
drive=choose(cars,64,True)
foot=choose(walks,112,False)
# The bridge was replaced by the new playable school deck after the V3 bake.
for i,u in enumerate([-11.86,-9.72,-5.99,5.94,9.4,11.8]):
    def gate(v):return (3293.61+u*.9888+v*.14924,-1559.91+u*.14924-v*.9888)
    ends=[gate(-49.+rng.uniform(0,2.)),gate(-6.4-rng.uniform(0,5.))]
    if i%2:ends.reverse()
    foot.append([*ends,1.38,[.13,.64,.87,.39,.76,.20][i],.246])
for u in (-5.3,6.4):
    def court(v):return (3293.61+u*.9888+v*.14924,-1559.91+u*.14924-v*.9888)
    foot.append([court(6.),court(39.),1.4,rng.random(),.245])
print('Walking',len(foot),'Traffic',len(drive))
for f in focus[:5]:
    print(f,[sum(LineString(r[:2]).distance(Point(f))<190 for r in m) for m in [foot,drive]])
assert len(drive)>30 and len(foot)>65
(A/'life_dynamic.json').write_text(json.dumps(dict(drive=drive,foot=foot),separators=(',',':')),'utf8')

