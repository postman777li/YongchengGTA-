"""Curated estimates for additional athletics envelopes.
Search in track_screen.py. Local axes and pitches are retained as evidence.
Never replace or move mapped roads, buildings or water for a field.
"""
from geo import *
from shapely import STRtree
from math import sin,cos,radians
import csv
MARK='s2oval-'
# Sample ID, optional earlier pitch, centre in local metre grid,
# full width, length, long-axis heading clockwise from East, lanes, notes.
SITES=[
('E151','421b16d2',3417.,-1926.,95.,179.,98.,8,'西侧另有红色矩形场地，未判定用途'),
('E198','4857cd95',2694.,-1273.,108.,185.,106.9,8,'靠近馆东侧，北边两个小球场保留'),
('E136','13095a4f',6466.,-2338.,99.,176.,96.,8,'东侧大环'),
('E118','6cc40b5f',3983.9,-2556.,62.,115.,99.2,5,'旧图球场中线'),
('W012','ef6426ce',-4397.,-1248.,75.,137.,103.,6,'老城西侧长轴略偏西'),
('E146','c2206408',3890.,-1956.,61.,98.,98.6,5,'原场地仅覆盖内圈中央'),
('E112','705e8657',3543.,-2583.,58.,89.,99.,5,'短轴小场地'),
('E248','e6d9df79',6172.,-292.,62.,109.,98.,5,'北侧有道路'),
('E227','77b85809',6036.,-678.,49.,78.,98.,4,'宽度受相邻道路限制'),
('E354','1f26303b',5052.,1248.,96.,168.,98.,7,'两端异色，南端浅色外道'),
('E040','59c0b64c',5761.,-3628.,73.,137.,97.,6,'东侧主道近旁'),
('E286','5dcf533e',5044.,482.,72.,130.,89.7,5,'北端为蓝色铺面，估计外缘'),
('E084','b8467468',5959.,-3111.,63.,116.,97.,5,'场心偏蓝，运动道边界不清'),
('W011a','',-2120.,-1442.,94.,171.,90.,7,'南侧建筑保留，近似环道缩短'),
('W011b','',-903.,-1184.,55.,102.,92.,5,'短环偏红，场心可能为多用途球场'),
('W037','',-2156.,-320.,69.,134.,113.7,6,'保留西侧原有小球场'),
('E060','',4038.,-3441.,71.,110.,100.,6,'北侧斜街以南，蓝绿内场'),
('E136s','',6258.,-2069.,57.,113.,94.,5,'东侧临近未判读的空地'),
('E136n','',6245.,-2505.,58.,96.,93.,5,'西有长排楼体'),
('E235','',3162.,-529.,55.,87.,97.,4,'小场地受周边楼体约束'),
('E386','',4691.,2844.,60.,107.,116.,5,'南岸支路夹角'),
('E255','',1964.,-29.,51.,88.,100.,4,'南边紧邻道路'),
('E160','',5053.,-1637.,61.,106.,6.,5,'东西向，内部铺装颜色较浅'),
('E108','',6928.,-3222.,94.,176.,97.8,7,'旧版支路 R1856 横穿疑似绿茵场，优先保留道路，环道待复核'),
]
def oval(p,d,a,b):
    t=(b-a)*.5
    return LineString([(p[0]+d[0]*t*k,p[1]+d[1]*t*k) for k in (-1,1)]).buffer(a/2,quad_segs=21)
def install(w,write=True):
    source={r['id'][:8]:r for r in w['land'] if r['class']=='pitch'}
    w['land'][:]=[r for r in w['land'] if not r['id'].startswith(MARK)]
    hard=STRtree([r['g']for r in w['buildings']]+[w['surface']['bed'],w['water']])
    ledger=[];adopted=[]
    for j,(zone,ref,x,z,a,b,t,n,note) in enumerate(SITES):
        p=(x,z);d=(cos(radians(t)),sin(radians(t)))
        orig=oval(p,d,a,b)
        narrow=[r['g'] for r in source.values()if r['id'][:8]!=ref and r['g'].distance(orig)<6]+adopted
        blocked=hard.geometries.take(hard.query(orig,predicate='dwithin',distance=16.))
        obstacles=STRtree([*blocked,*narrow])
        best=None;weight=0.
        for scale in (1.,.97,.94,.91,.88,.85,.82,.79,.76):
            for u in (0,2,-2,5,-5):
                for v in (0,3,-3,6,-6,9,-9):
                    score=scale-.007*(abs(u)+abs(v))
                    if weight>=score:continue
                    c=(x+d[0]*v+d[1]*u,z+d[1]*v-d[0]*u)
                    g=oval(c,d,a*scale,b*scale)
                    if obstacles.query(g,predicate='dwithin',distance=2.21).size:continue
                    if ref and g.intersection(source[ref]['g']).area<.76*source[ref]['g'].area:continue
                    best=(c,g,round(a*scale,2),round(b*scale,2))
                    weight=score
        key=MARK+zone
        if not best:
            ledger.append([key,ref,x,z,t,a,b,'','','','','','','冲突待核',note])
            continue
        c,g,width,length=best
        lanes=max(3,min(n,round((width-22.)/3.6)))
        measure=round(min([20.]+[g.distance(q) for q in blocked]),2)
        record=dict(id=key,g=g,name='',centre=pt(c,3),axis=pt(d,8),width=width,length=length,
                 basis=ref,lanes=lanes,gap=measure,note=note,**{'class':'track'})
        w['land'].append(record)
        adopted.append(g)
        ledger.append([key,ref,x,z,t,a,b,*pt(c),width,length,lanes,measure,'估绘',note])
    # Rectangular red-green striped surface immediately west of the E151
    # oval. Model the inner array of courts only where it clears all roofs,
    # the mapped school boundary and the separately generated running lanes.
    school=next(i['g'] for i in w['land'] if i['id'].startswith('36e09e51'))
    linked=next(i for i in w['land'] if i['id']==MARK+'E151')
    u,v=linked['axis'];x0,z0=linked['centre']
    w['land'][:]=[i for i in w['land']if not i['id'].startswith('s2court-')]
    for j,t0 in enumerate((-24.4,3.46,31.32)):
        for i,s0 in enumerate((-78.25,-59.9)):
            shape=Polygon([(x0+(s0+s)*v+(t0+t)*u,z0-(s0+s)*u+(t0+t)*v) for s,t in ((-8.88,-13.6),(8.88,-13.6),(8.88,13.6),(-8.88,13.6))])
            if not school.covers(shape) or linked['g'].distance(shape)<2.1:continue
            if hard.query(shape,predicate='dwithin',distance=1.9).size:continue
            w['land'].append(dict(id=f's2court-{i}-{j}',g=shape,name='',note='E151 西侧多色矩形区，按球场组估绘，场数及用途未证实。',**{'class':'pitch'}))
    print('season fields',len(adopted),'of',len(SITES),'red court pads',sum(1 for i in w['land']if i['id'].startswith('s2court-')))
    if write:
        with (CITY/'edition01/多时相运动场.csv').open('w',encoding='utf-8-sig',newline='')as f:
            out=csv.writer(f)
            out.writerow(['组号','原场编号前缀','红环初估东','红环初估南','长轴角度','初估宽','初估长','模型东','模型南','采用宽','采用长','估计道数','距障碍米（上限20）','采用情况','备注'])
            out.writerows(ledger)
    return ledger
def render(bake,w):
    import park_sports as sport
    from architecture import line,pt
    from athletics import Place
    replaced=set()
    for r in w['land']:
        if not r['id'].startswith(MARK):continue
        if r['basis']:replaced.add(r['basis'])
        cp,d,g=r['centre'],r['axis'],r['g']
        b=Place(bake,cp,d,1)
        m=b.base[1];width=r['width'];length=r['length']
        n=r['lanes'];pitch=1.132 if n>=6 else 1.018
        margin=pitch*n+.68
        inner=g.buffer(-margin)
        palette=sum(map(ord,r['id']))%4
        m.poly(g,-.059,['af4e40','a95643','ab5846','a64b3a'][palette],(9.,0.),3.41)
        m.poly(inner,-.054,['558255','568667','608f68','538576'][palette],(3.,0.),3.77)
        record=[line(g.exterior),line(inner.exterior)]
        bake.meta['runner_track'].append(record)
        bake.meta['court_pave'].append([record[0]])
        for i in range(n+1):
            edge=g.buffer(-(.32+i*pitch))
            m.poly(edge.boundary.buffer(.047,quad_segs=2),-.032,sport.CHALK,(9.,0.),3.4)
        for sign in (-1.,1.):
            for i in range(n):
                x=sign*(width/2-.32-pitch*(i+.5))
                z=sign*((length-width)*.29-2.29*i)
                b.slab(x,-.024,z,pitch,.132,'f9e4c4',9)
                if i%2:b.slab(x,-.024,z+.65,.203,.104,'f4c863',9)
            b.slab(sign*(width*.5-.32-pitch*n*.5),-.025,-sign*(length-width)*.295,n*pitch,.16,'efecdc',9)
            for side in (-1.,1.):
                sport.court_lights(b,sign*(width*.5+.771),side*(length-width)*.33,sign)
        # Place the entire rectangular lining and the back of the net inside
        # the two semicircles. Smaller fields use narrower goals.
        inner_w=width-2*margin
        inner_l=length-2*margin
        big=inner_w>=64. and inner_l>=106.
        tw=min(69.7 if big else 42.,inner_w*.831)
        tl=min(108.9 if big else 67.,inner_l-inner_w*.487)
        layout=sport.football(b,tw,tl,not big)
        bake.meta['pitches'].append(dict(p=pt(cp),d=pt(d,6),size=pt((tw,tl)),striping=pt(layout),
               application='环道与球场',source=r['id'],note='2026 多期 S2 场心与外圈色差。'+r['note']+'。跑道轮廓、用途、分道、球门与照明为估计。'))
    return replaced
if __name__=='__main__':
    from architecture import worlddata
    for row in install(worlddata(),False):print(*row)

