"""E19 & E20. Layout fitted to the river crossing, plaza and road junctions.
Coordinates are estimated. The original database remains intact. All editing
rules refer to IDs or local axes, so they do not move unrelated buildings.
"""
from geo import *
from math import sin,cos,pi,sqrt
import csv
from shapely.affinity import scale
O=(5074.,-3182.)
D=(-.15,sqrt(1.-.15**2))
E=(D[1],-D[0])
def at(x,z,origin=O):
    return (origin[0]+E[0]*x+D[0]*z,origin[1]+E[1]*x+D[1]*z)
def uz(p,origin=O):
    a=p[0]-origin[0];b=p[1]-origin[1]
    return (a*E[0]+b*E[1],a*D[0]+b*D[1])
def rectangle(centre,w,d):
    return Polygon([at(x*w/2,z*d/2,centre) for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]])
def oval(centre,w,d,n=36):
    return Polygon([at(cos(t*2*pi/n)*w,sin(t*2*pi/n)*d,centre) for t in range(n)])
def arc_poly(centre,w,d,depth):
    # Slightly convex northern frontage and a straight rear wall.
    pts=[at(i*w/24,-d/2+depth*(i/12.)**2,centre) for i in range(-12,13)]
    return Polygon(pts+[at(w/2,d/2,centre),at(-w/2,d/2,centre)])
def shell(centre,side,west):
    # Two straight sides, a bevel at the outward point, and a broad arc
    # facing the water. The two sides are mirrored about the promenade.
    s=1. if west else -1.
    v=side*.5
    pts=[(-v,-v+2.),(-v+2.,-v),(v-1.,-v)]
    for j in range(15):
        theta=pi*.5*j/14.
        pts.append((-v+2.+(side-2.)*cos(theta),-v+2.+(side-2.)*sin(theta)))
    return sh.orient_polygons(Polygon([at(x*s,z,centre) for x,z in pts]))
# Pier and podium area is included in the collision footprint. The upper
# curtain wall uses a separate, much slimmer section for the far silhouette.
def podium(centre,west):
    radius=78. if west else 57.
    s=1. if west else -1.
    x0=-39. if west else -25.
    z0=-32. if west else -26.
    pts=[(x0,z0+4.),(x0+4.,z0),(x0+radius-2.,z0)]
    for i in range(25):
        a=i*pi/48.
        pts.append((x0+radius*cos(a),z0+radius*sin(a)))
    return sh.orient_polygons(Polygon([at(x*s,z,centre) for x,z in pts]))
def key(name):
    return 'yc-cbd-'+name
WEST=at(-154.,-89.)
EAST=at(115.,-91.)
POOL=oval(at(0.,64.),84.2,60.2,64)
TOWER_A=key('01-west')
TOWER_B=key('02-east')
CITYSTAR={'33414083':'arc','a6975166':'round_n','55c6257b':'round_s'}
PLAZA=Polygon([(4789.,-3387.),(5416.,-3291.),(5367.,-2998.),(4744.,-3089.)])
RESERVE=sh.union_all([PLAZA,box(5098,-2982,5346,-2802)])
def row(name,p,w,d,g,h,f,style,source,delta):
    return dict(name=name,centre=p,w=w,d=d,g=sh.orient_polygons(g),h=h,f=f,style=style,source=source,delta=delta)
def models():
    out={}
    out[TOWER_A]=row('商务中心区 · 西塔',WEST,42.4,42.4,podium(WEST,True),186.,42,'west','E19、E20、S2','两侧塔身、深色幕墙、弧顶框、扇形裙房。186 米为图像与公开介绍估值，层数暂按幕墙分格。')
    out[TOWER_B]=row('商务中心区 · 东塔',EAST,35.,35.,podium(EAST,False),109.,26,'east','E19、S2','前排较矮的深色塔楼，基座、层数与塔顶为估计，保留东侧路口。')
    for k,c,w,d,h,n,t in [
        ('33414083',(5192.,-2942.),55.,31.,57.2,14,'arc'),
        ('a6975166',(5262.,-2937.),36.,33.,93.6,22,'round_n'),
        ('55c6257b',(5260.,-2843.),33.,35.,104.1,25,'round_s')]:
        g=arc_poly(c,w,d,6.) if t=='arc' else oval(c,w/2,d/2)
        out[k]=row('城市之星 · '+{'arc':'弧形楼','round_n':'北圆楼','round_s':'南圆楼'}[t],c,w,d,g,h,n,t,'E19、S2、用地 b85e2bcc','2023 年日夜照片重估幕墙和塔冠，鼓形楼依封顶报道取 104.1 米。前后楼位、余楼高度和分层均含估测。')
    # White low-rise groups east of the glass tower. Keep the lane to
    # their west and setbacks from both the mall and the channel.
    for j in range(4):
        for i in range(3):
            if i==0 and j==3:continue
            c=(5271.+42.5*i-.75*j,-3286.+53.25*j+5.7*i)
            w=28.+[1.,0.,-2.,2.][(i+2*j)%4]
            d=26.+(j+2*i)%3*1.15
            f=7+int((2*j+i)%3!=0)+int(j==0)
            g=rectangle(c,w,d).buffer(-3.25).buffer(3.25,quad_segs=4)
            out[key(f'3{j}{i}-court')]=row('',c,w,d,g,round(f*3.18+1.27,2),f,'court','E19、S2','依据白色层板楼群估算位置、数目和层数，保留东西通道。')
    return out
ALL=models()
def lookup(uid):return ALL.get(uid) or ALL.get(uid[:8])
def silhouette(uid):
    s=lookup(uid)
    if s['style'] in ('west','east'):return shell(s['centre'],s['w'],s['style']=='west')
    return s['g']
def additional():
    return [dict(id=uid,name=item['name'],g=item['g'],**{'class':'office'}) for uid,item in ALL.items() if uid.startswith('yc-')]
def changed(primary):
    return [dict(b,g=ALL[b['id'][:8]]['g'],name=ALL[b['id'][:8]]['name']) if b['id'][:8] in CITYSTAR else b for b in primary]
def modify_water(raw):
    # Retain the source channel and pool outline, fill the parts of the
    # elliptical open water absent from the old polygon.
    other=sh.union_all([r['g'] for r in raw if r['g'].intersects(POOL)])
    extension=POOL.difference(other)
    if not extension.is_empty:
        raw.append(dict(num=-1900,fid='yc-e19-pool',g=extension,name='',kind='pond',width_assumed=0))
def modify_land(land):
    for entry in land:
        if entry['id'][:8] in ('0b5c8454','7c61990a'):
            entry['g']=entry['g'].difference(PLAZA)
    land[:]=[u for u in land if not u['g'].is_empty and u['g'].area>14]
    for ident,g,role in [('west-lot',rectangle(WEST,138.,128.),'commercial'),
                         ('east-lot',rectangle(EAST,71.,109.),'commercial'),
                         ('court',box(5251,-3314,5391,-3066),'residential')]:
        land.append(dict(g=g.intersection(PLAZA),name='',id='yc-e19-'+ident,**{'class':role}))
def ledger(builds):
    path=CITY/'edition01'/'商务中心区观察.csv'
    raw={r['id'][:8]:r for r in records('building') if r['id'][:8] in CITYSTAR}
    rows=[];chosen=[]
    for b in builds:
        item=lookup(b['id'])
        if not item:continue
        chosen.append(b);x,z=item['centre']
        old=raw.get(b['id'][:8])
        rows.append([b['id'],b['block'],b['name'],item['style'],item['source'],*pt((x,z)),b['floors'],b['h'],round(b['g'].area,2),round(b['g'].centroid.distance(old['g'].centroid),2) if old else '',round(old['g'].area,2) if old else '新增',item['delta']])
    assert len(rows)==len(ALL),(len(rows),len(ALL))
    for a in chosen:
        assert not a['cut'],a['id']
        for b in chosen:
            if a!=b:assert a['g'].intersection(b['g']).area<.01,(a['id'],b['id'])
    with path.open('w',encoding='utf-8-sig',newline='') as fd:
        w=csv.writer(fd)
        w.writerow(['来源编号','街区','名称','形制','参考','局部东','局部南','层数估计','体高估计米','采用轮廓面积㎡','形心调整米','原轮廓面积㎡','缺口与改动'])
        w.writerows(rows)
if __name__=='__main__':
    src=CITY/'edition01'
    used=[r for r in getgeo(src/'buildings.geojson') if not lookup(r['id']) and r['g'].distance(Point(O))<740]
    roads=sh.union_all([r['g'].buffer(r['w']/2+2.4) for r in getgeo(src/'roads.geojson') if r['g'].distance(Point(O))<760])
    for uid,item in ALL.items():
        g=item['g']
        a=[(b['id'][:8],round(b['g'].intersection(g).area,2)) for b in used if b['g'].intersects(g)]
        within=sh.union_all([b['g'] for i,b in ALL.items() if i!=uid]).distance(g)
        print(uid,pt(item['centre']),round(g.distance(roads),1),round(g.distance(POOL),1),round(within,2),a)

