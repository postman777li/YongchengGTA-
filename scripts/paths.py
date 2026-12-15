"""Road topology, suggested drives and location book. Follows directed carriageways,
with no jump across disjoint parts. Coordinates in metres and local north at -Z."""
from plan import *
import networkx as nx
from shapely.ops import substring
from math import cos,sin,atan2,pi,hypot
# Travel anchors are distinct from the points visible on the in-game map.
SOUTH_GATE=(-3064.56,-515.55)
NORTH_GATE=(-2949.64,-941.4)
BIKE=(-3052.45,-498.75)
CAR=(4281.4,31.65)
BEACH=(3718.8,1604.6)
WATER_GATE=(3707,1574)
# Labels here describe the game itinerary. Only positions motivated by the footprint data are used.
BOOK=[
 dict(id='arch',name='牌坊街南口',area='老城',p=SOUTH_GATE,spawn=(-3067.47,-503.68),yaw=14.65,drive=(-3069,-499.3),rad=35,desc='从青石街往北，钻进沿街的巷子。南口停着一辆摩托。'),
 dict(id='tower',name='崇法寺塔',area='老城',p=TOWER,spawn=(-2992.62,-1100),yaw=-3.1,drive=(-3000,-979),rad=43,desc='九层八角的宋代砖塔。沿树间小径走近，抬头看塔檐和风铎。'),
 dict(id='market',name='淮海路夜市',area='老城',p=(-3134,-516),spawn=(-3133.25,-521.73),yaw=37.2,drive=(-3134,-516),rad=44,desc='傍晚来找热气腾腾的水煎包和平锅。这里的店铺与摊主均为虚构。'),
 dict(id='moat',name='护城河',area='老城',p=(-3024.2,-669.8),spawn=(-3024.1,-663.5),yaw=15,drive=(-3040,-610),rad=42,desc='从狭窄石桥上看老城背街。街边的短巷参考建筑间隙布置。'),
 dict(id='lake',name='日月湖北岸',area='联络路',p=(-517.44,-352.3),spawn=(-517.39,-364.68),yaw=201.95,drive=(-444.12,-421.88),rad=58,desc='从支路走上红色慢行道，沿廊架看湖面。地图仅保留沿线可见的局部水岸。'),
 dict(id='bridge',name='沱河桥',area='联络路',p=(-352,-1501),spawn=(-346,-1496),yaw=42,drive=(-352,-1501),rad=85,desc='两幅桥面分开抬坡。过桥后从环岛驶入欧亚路。'),
 dict(id='arena',name='永城体育馆',area='新城',p=STADIUM,spawn=(2240.,-1498.7),yaw=183.6,drive=(2262,-1608),rad=92,desc='白色折面绕圆形场馆展开，旁边是运动场和水面。'),
 dict(id='avenue',name='东方大道 · 雪枫路',area='新城',p=EAST_HUB,spawn=(4285.76,37.82),yaw=300,drive=(4257,24),rad=50,desc='在人民广场东北角辨认十字路口。路口东南边可以换乘轿车。'),
 dict(id='square',name='人民广场',area='新城',p=(4055,98),spawn=(4057,85),yaw=350,drive=(4063,-4),rad=80,desc='沿广场向北望东方大道，步行穿过树阵或在水边休息。'),
 dict(id='loop',name='文化路 · 永兴街',area='新城',p=(5709,-148),spawn=(5691,-137),yaw=273,drive=(5702,-149),rad=50,desc='从这里可以沿永兴街回到雪枫路，绕新城街区一周。'),
 dict(id='river',name='沱滨水岸',area='新城',p=BEACH,spawn=(3711.58,1580.62),yaw=192.69,drive=(3705,1532),rad=49,desc='沿木栈道走下浅滩，可以游泳再上岸。虚构体验区，不代表现实水域允许下水。'),
 dict(id='donggate',name='中山街 · 东城门',area='老城',p=DONG_GATE,spawn=(-2673.19,-892.85),yaw=293.6,drive=DONG_GATE,rad=39,desc='从东吊桥穿过券门，沿中山街去牌坊街北口。城楼参照公开照片估建。'),
 dict(id='twins',name='商务中心区 · 双塔',area='新城',p=(5077.,-3203.8),spawn=(5057.55,-3193.60),yaw=310.,drive=(5100.,-3353.45),rad=73,desc='从湖畔沿台阶走上中轴广场，回头看一高一低两座玻璃塔。沿红道向东，可以隔水望见两座圆楼。'),
 dict(id='southbank',name='沱滨南路 · 临水广场',area='新城',p=(4217.,2546.),spawn=(4199.,2555.),yaw=61.7,drive=(4182.47,2607.51),rad=55,desc='从中原路口沿扇形草阶去湖边。西侧树间直路还连着一座方广场。游泳体验在北岸的沱滨水岸。')]
def angle(a,b):
    return math.atan2(b[0]-a[0],a[1]-b[1])
def edgepos(g,s,offset=0):
    a,b=g.interpolate(max(0,s-.5)),g.interpolate(min(g.length,s+.5))
    d=angle((a.x,a.y),(b.x,b.y))
    v=g.interpolate(s)
    return (v.x+offset*math.cos(d),v.y+offset*math.sin(d)),d
def edgeline(g,s,offset=0):
    return edgepos(g,s,offset)[0]
def graph(roads,walk=False,public=True,step=29):
    dig=nx.DiGraph()
    for n,r in enumerate(roads):
        if not walk and (r['walk'] or (public and r['kind'] in ('service','track'))):continue
        g=r['g']
        # Vehicles can approach the three cross-aisles but cannot use
        # them to cut through Paifang's pedestrian section.
        if not walk:
            if r['num'] in (1351,1353,1366,1367,1377):g=substring(g,0,g.length-11.6)
            if r['num']==1361:g=substring(g,11.6,g.length)
        path=[]
        pts=list(g.coords)
        for a,b in zip(pts,pts[1:]):
            m=math.ceil(math.dist(a,b)/step)
            for j in range(m):
                path.append((round(a[0]+(b[0]-a[0])*j/m,2),round(a[1]+(b[1]-a[1])*j/m,2)))
        path.append(tuple(pt(pts[-1])))
        for a,b in zip(path,path[1:]):
            dist=math.dist(a,b)
            if dist<.015:continue
            factor={'trunk':.85,'primary':.87,'secondary':.94,'service':1.45,'unclassified':1.26,'residential':1.29,'living_street':1.26}.get(r['kind'],1.02)
            attr=dict(road=r['num'],idx=n,dist=dist,cost=dist*(factor if not walk else 1))
            dig.add_edge(a,b,**attr)
            if walk or not r['one']:dig.add_edge(b,a,**attr)
    return dig
def node(g,p):return min(g.nodes,key=lambda v:(v[0]-p[0])**2+(v[1]-p[1])**2)
def connected(dig):
    part=max(nx.strongly_connected_components(dig),key=len)
    return dig.subgraph(part).copy()
def route(dig,via):
    way=[]
    for p,q in zip(via,via[1:]):
        path=nx.shortest_path(dig,node(dig,p),node(dig,q),weight='cost')
        way+=path[1:] if way else path
    return way
def flatten(dig,path):
    info=[dig.get_edge_data(a,b) for a,b in zip(path,path[1:])]
    ordered=[]
    for e in info:
        if not ordered or ordered[-1]!=e['road']:ordered.append(e['road'])
    return ordered
def withlanes(path,dig,roads):
    pts=[]
    for i,p in enumerate(path):
        a,b=path[max(i-1,0)],path[min(i+1,len(path)-1)]
        info=dig.get_edge_data(p,b) if p!=b else dig.get_edge_data(a,p)
        r=roads[info['idx']]
        heading=angle(a,b)
        offset=0 if r['one'] or r['num'] in (1193,1194,1281,1282,1206) or r['w']<6.5 else min(2.1,r['w']*.20)
        pts.append([p[0]+offset*cos(heading),p[1]+offset*sin(heading)])
    # Limit corner cuts to around 3m. Use a physically traversable turn at each junction.
    smooth=[pts[0]]
    for k in range(1,len(pts)-1):
        prev,p,nex=map(np.array,pts[k-1:k+2])
        d1,d2=np.linalg.norm(prev-p),np.linalg.norm(nex-p)
        if min(d1,d2)<.05:continue
        a=p+(prev-p)*min(.43,5.25/d1)
        b=p+(nex-p)*min(.43,5.25/d2)
        if np.dot((prev-p)/d1,(nex-p)/d2)<-.994:
            smooth.append(p)
        else:
            for t in (0.,.2,.4,.6,.8,1.):smooth.append(a*(1-t)**2+2*t*(1-t)*p+t**2*b)
    smooth.append(pts[-1])
    return LineString(smooth).simplify(.055)
def routes(w,verbose=False):
    roads=w['roads']
    dg=graph(roads)
    cg=connected(dg)
    entries={d['id']:d['drive'] for d in BOOK}
    if verbose:
        print('Network',len(dg),'routable',len(cg))
        print({b['id']:round(math.dist(node(cg,b['drive']),b['drive'])) for b in BOOK})
    def trip(stops):
        via=[entries[k] if isinstance(k,str) else k for k in stops]
        path=route(cg,via)
        order=flatten(cg,path)
        geom=withlanes(path,cg,roads)
        if verbose:print(stops[0],stops[-1],round(geom.length),order)
        return geom,order
    runs={
        'east':['arch',(-2493,-39),(-306,-1549),(1205.9,-1699.2),(4463,-1273),'avenue'],
        'west':['avenue',(4466,-1284),(1350,-1724),(-411,-1460),(-2507,-40),'arch'],
        'loop':['avenue',(5646,244),'loop',(4321,-360),'avenue'],
        'swim':['avenue',(3992,371),'river'],
        'tower':['arch','tower'],
        'sports':['arena','avenue']}
    # Approaches and stops are on the same directed road graph. The car
    # parking bay is on the eastbound half of Dongfang, so westbound
    # traffic must use the next junction and cannot just cross the median.
    result={k:trip(v) for k,v in runs.items()}
    bike_entry=(-3043.09,-492.31)
    car_lane=(4306.4,32.89)
    for name,stops,origin,finish in [
            ('east',[bike_entry,*runs['east'],car_lane],BIKE,(4275.85,28.0)),
            ('loop',[*runs['loop'],car_lane],CAR,CAR),
            ('home',[CAR,(4914,131),(4321,-360),*runs['west'][1:]],None,None),
            ('waterfront',[CAR,(4914,131),*runs['swim']],None,None),
            ('twinride',[CAR,(4914,131),'twins'],None,None),
            ('southride',[CAR,(4914,131),'southbank'],None,None),
            ('tower',[bike_entry,*runs['tower']],BIKE,None)]:
        g,order=trip(stops)
        a=g.project(Point(origin)) if origin is not None and name!='loop' else 0.
        b=g.project(Point(finish)) if finish and name!='loop' else g.length
        if name=='loop':
            a=substring(g,0,48).project(Point(CAR))
            b=g.length-48+substring(g,g.length-48,g.length).project(Point(CAR))
        current=substring(g,a,b)
        if origin==BIKE:
            # Ease away from the northern kerb into the through lane.
            current=LineString([BIKE,*list(current.coords)[1:]])
        if name in ('home','waterfront','loop','twinride','southride'):
            # Start at the kerb. Merge over 26 m, keeping the same heading.
            current=LineString([CAR,edgeline(current,8,1.57),*list(substring(current,26,current.length).coords)])
        if name in ('east','loop'):
            # Southbound approach turning into the eastbound curb bay.
            # Stop behind the next vehicle with the through lanes clear.
            ctrl=np.asarray([[4256.39,20.15],[4256.25,28.11],[4263.56,28.88],[4270.31,30.04]])
            arc=[tuple((1.-t)**3*ctrl[0]+3.*(1.-t)**2*t*ctrl[1]+3.*(1.-t)*t*t*ctrl[2]+t**3*ctrl[3]) for t in np.linspace(.0,1.,14)]
            endpt=(4276.04,31.03) if name=='east' else CAR
            current=LineString([*list(substring(current,0,current.project(Point(*arc[0]))-.035).coords)[:-1],*arc,endpt])
        result[name]=current,order
        if verbose:print('Parking approach',name,round(current.length,2),pt(current.coords[0]),pt(current.coords[-1]))
    for name in ('home','west'):
        g,order=result[name]
        coords=list(substring(g,.0,g.length-8.44).coords)
        a=np.asarray(coords[-1]);p=np.asarray((-3067.93,-495.72));b=np.asarray((-3060.72,-493.79))
        for t in np.linspace(.1,1.,10):
            coords.append(a*(1-t)**2+2.*(1-t)*t*p+b*t*t)
        result[name]=LineString([*coords,(-3054.21,-492.11)]),order+[1371]
    return result,cg
def persist():
    w=worlddata()
    trips,cg=routes(w,True)
    for name,(g,order) in trips.items():
        p=g.difference(w['surface']['asphalt'].buffer(.3))
        print(name,'off road',round(p.length,2),'m', [pt(q.coords[0]) for q in parts(p,'LineString')][:3])
    dst=CITY/'edition01'
    savegeo(dst/'routes.geojson',[dict(g=v[0],route=k,metres=round(v[0].length,1),segments=','.join(map(str,v[1]))) for k,v in trips.items()])
    dump(dst/'destinations.json',BOOK,True)
    print('anchors')
    b=STRtree([b['g'] for b in w['buildings']])
    for poi,p in [(v['id'],v['spawn']) for v in BOOK]+[('bike',BIKE),('car',CAR)]:
        g=Point(*p);print(poi,'b',round(g.distance(b.geometries[b.nearest(g)]),2),'water',round(w['water'].distance(g),2),'rd',round(w['surface']['asphalt'].distance(g),2))
if __name__=='__main__':persist()

