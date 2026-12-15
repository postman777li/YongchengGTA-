"""Inspect the whole declared footprint and every adopted block by land, road,
ordinary volumes and separate hand-made space. Produce a repeatable ledger.
This is a local game guide. No tiles, photographs or online layer dependency.
"""
from plan import *
from paths import BOOK,route,routes,getroads
from collections import Counter,defaultdict
import csv,zlib,math,sys
from season_review import NOTES
ED=CITY/'edition01'
OUT=REVIEW/'覆盖'
ZONE={'E':'新城','L':'联络路','W':'老城'}
GROUPS={'PF':'牌坊街','HH':'淮海路','DF':'东方大道','YX':'永兴街','WH':'文化路'}
def csvrows(name):
    with (ED/(name+'.csv')).open('r',encoding='utf-8-sig',newline='') as fp:return list(csv.DictReader(fp))
def cat(g):
    return float(round(g.area,2))
def qround(x):
    return round(float(x),2)
def parts_pct(g,areas):
    return {k:round(g.intersection(u).area,1) if g.intersects(u) else .0 for k,u in areas.items()}
def describe():
    w=worlddata()
    blocks=w['blocks']
    areas=sh.union_all([b['g'] for b in blocks])
    gap=LIMIT.difference(areas)
    fringe=areas.difference(LIMIT)
    print('Surface',LIMIT.area,areas.area,cat(gap),'fringe',cat(fringe))
    for geo in sorted(parts(gap),key=lambda x:-x.area)[:8]:
        print('excl.',int(geo.area),pt(geo.centroid.coords[0]),cat(geo.difference(w['surface']['bed'])))
    print('Regions')
    for code,a in [('W',WEST),('E',EAST),('L',LINK_AREA.difference(WEST).difference(EAST))]:
        b0=[b for b in blocks if b['zone']==code]
        print(code,len(b0),cat(a),len([b for b in b0 if b['count']]),sum(b['count'] for b in b0),cat(sh.union_all([b['g'] for b in b0])))
    print('Land',Counter(r['class'] for r in w['land']))
    print('Front',Counter(r['路段'] for r in csvrows('样板开间')))
    print('Blocks status')
    land=subsurface(w)
    data=[]
    for b in blocks:
        if b['count']:continue
        g=b['g']
        row=parts_pct(g,land)
        data.append((round(row['空地'],1),b['id'],b['area'],row))
    print('Empty',len(data))
    for item in sorted(data,reverse=True)[:21]:print(item)
def subsurface(w):
    road=w['surface']['bed']
    pool=w['water'].difference(road)
    used=sh.union_all([pool,road])
    garden=sh.union_all([r['g'] for r in w['land'] if r['class'] in ('meadow','park','recreation_ground','grass','forest','wood','farmland','garden','allotments','orchard','cemetery')]+[PARK,SQUARE]).difference(used)
    gaps=LIMIT.difference(sh.union_all([used,garden]))
    areas={'道路':road,'水面':pool,'绿地':garden,'空地':gaps}
    for r in areas.values():sh.prepare(r)
    return areas
if __name__=='__main__' and '--look' in sys.argv:describe()


def tok(r):
    return f"R{r['num']:04d}-{r['part']}"
def probe(w):
    dump(WORK/'bake'/'road_probes.json',[[tok(r),bool(r['walk']),line(r['g'],5),.0 if r['one'] or r['walk'] or r['w']<6.5 else min(2.1,r['w']*.2)] for r in w['roads']])
    print('prepared',len(w['roads']),'roads for the engine')
if __name__=='__main__' and '--probes' in sys.argv:probe(worlddata())


from pathlib import Path
import numpy as np
import json,re
from cartography import Sheet,font
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import mapping
from shapely.ops import substring
from shapely import STRtree
from paths import graph,connected,STADIUM,PAIFANG
from garden_layout import FLOWER,BREEZE

GROUPS.update(CN='淮海路斜角')
KIND={'primary':'干道','secondary':'次干道','trunk':'干线','motorway':'快速路','residential':'居住街','unclassified':'普通街',
    'tertiary':'支路','service':'设施路','trunk_link':'连接段','pedestrian':'步行街','footway':'步道','cycleway':'骑行道','track':'简易道',
    'primary_link':'干道连接段','secondary_link':'次干道连接段','tertiary_link':'支路连接段','living_street':'慢行街','path':'小径'}
STATUS={'landmark':'地标与样板街','group':'分组修订','house':'一般体量','transport':'道路与分隔带','water':'水面与岸线','garden':'绿地与场地','check':'空地待核'}
LANDCATS={'park':'公园','pitch':'运动场','track':'跑道','farmland':'农地','garden':'花园','residential':'住区','commercial':'商业','retail':'商业',
          'hospital':'医院','industrial':'工业','construction':'建设中','school':'学校','kindergarten':'幼儿园','greenfield':'未建地','meadow':'草地','pedestrian':'步行','plaza':'广场'}
ROUTES={'east':'老城至新城','west':'新城至老城','home':'汽车回牌坊街','loop':'东方大道环线','tower':'崇法寺塔','sports':'体育馆到东方大道','swim':'东方大道至水岸','waterfront':'停车点去水岸','twinride':'停车点去双塔','southride':'停车点去沱滨南路'}
def csvfile(dst,h,rows):
    dst.parent.mkdir(parents=True,exist_ok=True)
    with dst.open('w',encoding='utf-8-sig',newline='') as f:
        output=csv.writer(f);output.writerow(h)
        output.writerows(rows)
def trace_points(g,p=1):
    return sh.get_coordinates(g).round(p).tolist()
def xy(g):
    return pt(g.representative_point().coords[0])
def polyline(g,p=1):
    return [trace_points(g.exterior,p),*[trace_points(v,p) for v in g.interiors]]
def save_lines(g,p=1):
    return [polyline(q,p) for q in parts(g)]
def where(g):
    return [qround(k) for k in g.bounds]
def load_probes(w):
    samples=load(WORK/'logs'/'road_probes.json')
    probes={r[0]:r for r in samples['segments']}
    assert set(probes)=={tok(r) for r in w['roads']},'road probe data not current'
    points=[]
    west_axis=sh.union_all([road['g'] for road in w['roads'] if road['num'] in PAIFANG[:4]])
    crossed={'R'+str(n)+'-0' for n in (1351,1353,1361,1366,1367,1377)}
    boundary=LIMIT.boundary
    for uid,fail,terrain,x,z,start,length in samples['obstructions']:
        r=Point(x,z)
        code=int(fail)
        pos=qround(x),qround(z)
        m=boundary.distance(r)
        # Restrict the classification to the six documented approach ends.
        # Use the runtime axis as well as the measured distance to the curved source trace.
        in_cross=uid in crossed and not code&9 and -949.<z<-506. and abs(x+3068.79+(z+499.32)*.2693)<8.65 and west_axis.distance(r)<9.1
        label='边界收口' if m<4.72 else '步行区限行' if in_cross else '路口或路径障碍'
        points.append((uid,label,code,pos[0],pos[1],qround(start),qround(length),int(terrain)))
    return samples,probes,points
def issues():
    w=worlddata();by={tok(q):q for q in w['roads']}
    samples,probes,pts=load_probes(w)
    print('totals',len(probes),samples['points'],'issues',len(pts),len(set(v[0] for v in pts)),Counter(v[1] for v in pts))
    print('fail metres',np.asarray([v[5] for v in probes.values()]).sum(axis=0))
    for k,v in sorted(probes.items(),key=lambda a:-sum(a[1][5]))[:34]:
        r=by[k];p=next((t for t in pts if t[0]==k),None)
        if not p:break
        print(k,r['kind'],r['name'],r['walk'],round(r['g'].length,1),[round(q,1) for q in v[5]],p[1:5])
    print('highest climb',[(a,round(b[3],2)) for a,b in sorted(probes.items(),key=lambda q:-q[1][3])[:10]])
if __name__=='__main__' and '--issues' in sys.argv:issues()


import shutil,hashlib
BASEKEYS=('道路','水面','绿地','空地')
def fsum(items):return round(math.fsum(items),2)
def crange(a,g):
    return [[round(float(x),2),round(float(z),2)] for x,z in (a.coords[0],g.coords[-1])]
def probe_roads(w,brief):
    s,p,points=load_probes(w)
    tagged=defaultdict(set)
    for q in points:tagged[q[0]].add(q[1])
    data=[];roads0=[];crossing=[];geometry=[]
    dg=graph(w['roads'])
    cg=connected(dg)
    routed=Counter()
    for a,b,att in cg.edges(data=True):
        # Sum the geometric path only once even where it supports both directions.
        if a<b or not cg.has_edge(b,a):routed[att['idx']]+=att['dist']
    src_len=Counter();classes=Counter()
    rows=[];checks=Counter()
    dimensions=Counter()
    for n,r in enumerate(w['roads']):
        code=tok(r)
        v=p[code]
        g=r['g']
        assert abs(g.length-v[2])<.2,(code,g.length,v[2])
        meaning='、'.join(sorted(tagged.get(code,()))) or '未遇阻'
        length=g.length
        region=ZONE[r['zone']]
        spans=list(parts(g.intersection(w['water']),'LineString'))
        spans=[bit for bit in spans if bit.length>=1.25]
        ntag=len(r['bridges'])
        flags=[]
        for u in r['bridges']:
            if len(u)<2:continue
            for seg in parts(g.intersection(LineString(u).buffer(.05)),'LineString'):
                if seg.length>=.3:flags.append(LineString(u));break
        for m,bit in enumerate(spans,1):
            ref='水面与轴线相交'
            estimate='路基与局部桥侧，桥涵类型待核'
            if any(bit.distance(it)<.2 for it in flags):ref+='，有桥标注'
            if r['num'] in MAIN_BRIDGES:estimate='双幅沱河桥，游戏沿线升高约3.56米'
            elif r['num']==1365:estimate='东吊桥与券门，桥栏参照 W07'
            elif r['num']==1335:estimate='沿沟重叠，按路侧处理，未沿长边架桥墩'
            elif r['walk']:estimate='步行面，结构估计'
            mid=bit.interpolate(.5,normalized=True)
            crossing.append([code+'s'+str(m),code,r['name'],region,*pt(mid.coords[0]),qround(bit.length),ref,estimate,meaning,'桥名、标高、结构与净空均待现场资料'])
        for m,q in enumerate(flags,1):
            mid=q.interpolate(.5,normalized=True)
            crossing.append([code+'b'+str(m),code,r['name'],region,*pt(mid.coords[0]),qround(q.length),'原路段 bridge 范围','独立列示，可能与相交段重叠',meaning,'绝不能累加为桥长'])
        src_len[r['source']]+=length
        classes[r['kind']]+=length
        dimensions['总长']+=length
        dimensions['轴线点数']+=int(v[1])
        dimensions['步行' if r['walk'] else '车行']+=length
        dimensions['路由']+=min(length,routed[n])
        dimensions['水面交叠']+=sum(it.length for it in spans)
        dimensions['来源桥标']+=ntag
        dimensions['水面段数']+=len(spans)
        dimensions['行人通行']+=max(.0,length-v[5][0])
        if not r['walk']:
            dimensions['摩托通行']+=max(.0,length-v[5][1])
            dimensions['轿车通行']+=max(.0,length-v[5][2])
        typ=('步行' if r['walk'] else '单向' if r['one'] else '双向')
        lane=.0 if r['walk'] or r['one'] or r['w']<6.5 else min(2.1,r['w']*.2)
        meters=[qround(m) if i==0 or not r['walk'] else None for i,m in enumerate(v[5])]
        roads0.append([code,r['fid'],region,r['name'],r['source'],KIND.get(r['kind'],r['kind']),typ,qround(length),r['w'],r['side'],ntag,len(spans),qround(min(routed[n],length)),round(lane,3),int(v[1]),round(v[3],4),*meters,meaning,0,'游戏宽度和通行估计，未做独立全段实查'])
        road={k:r[k] for k in ('name','source','zone','w')}
        road.update(id=code,mode=typ,kind=KIND.get(r['kind'],r['kind']),line=trace_points(g,2),bounds=where(g),m=qround(length),nav=qround(min(routed[n],length)),bridge=ntag,water=len(spans),side=r['side'],result=meaning,bad=meters,checks=int(v[1]))
        data.append(road)
    csvfile(OUT/'逐段道路.csv',['路号','来源号','区域','路名','名称依据','类型','通行','几何长度m','建模路面宽m','单侧人行带估计m','来源桥标数','水面交叠数','双向可达主图内边长m','正反向探针偏距m','采样点数','采样间最大高差m','步行受限m','摩托受限m','汽车受限m','游戏净空检核','现实全段核验m','说明'],roads0)
    csvfile(OUT/'水路交叠与桥梁.csv',['编号','路号','路名','区域','东向m','南向m','参考长度m','依据','模型处理','整路游戏净空','待核'],crossing)
    csvfile(OUT/'受限点组.csv',['路号','归类','碰撞位码','首点东向m','首点南向m','沿线起距m','组长m','地面类型'],points)
    shutil.copy2(WORK/'logs'/'road_probes.json',OUT/'游戏净空原始.json')
    brief['road']={k:qround(v) for k,v in dimensions.items()}
    brief['road'].update(子段=len(data),源号=len(set(r['fid'] for r in w['roads'])),受限路数=len(tagged),受限组数=dict(Counter(q[1] for q in points)),名称依据米={k:qround(v) for k,v in src_len.items()},细类米={k:qround(v) for k,v in classes.items()})
    print('Road audit',brief['road'],flush=True)
    return data
def join_facades(w):
    fronts=defaultdict(list)
    for a in csvrows('样板开间'):
        p=json.loads(a['门面中心米'])
        fronts[a['街区']].append(dict(id=a['编号'],name=a['原创招牌'],p=p,road=GROUPS[a['路段']],w=float(a['宽米']),floors=int(a['层数']),color='#'+a['墙色HEX'],src=a['参考代号']))
    return fronts
def ledger(w,brief):
    blocks=w['blocks']
    gs=[b['g'] for b in blocks];index=STRtree(gs)
    sectors=defaultdict(list);landmarks=defaultdict(list);fronts=join_facades(w)
    yards={r['街区']:r for r in csvrows('住区宅间布置')}
    def home(p):
        return blocks[index.nearest(Point(p))]['id']
    for poi in BOOK:
        landmarks[home(poi['p'])].append(poi['name'])
    for name,pt0 in [('牌坊街北口',(-2949.64,-941.4)),('月季花廊',FLOWER),('东方大道圆台',BREEZE),('城市之星',(5262.,-2937.)),('麦穗方广场',(4049.8,2427.7)),('沱滨南路双运动场',(3587.,2387.))]:
        landmarks[home(pt0)].append(name)
    for b in w['buildings']:sectors[b['block']].append(b)
    roads=w['roads'];rtree=STRtree([q['g'] for q in roads])
    land=subsurface(w)
    uses=w['land']
    atree=STRtree([u['g'] for u in uses])
    ids=Counter();sheets=[];csvblocks=[];gaps=[];zoneinfo=defaultdict(Counter)
    survey=load(REVIEW/'抽查'/'逐项数据.json')
    audited=defaultdict(list)
    for a in survey:
        if a['kind']=='楼体':audited[a['block']].append(a['id'])
    for b in blocks:
        code=b['id'];g=b['g'];h=sectors[code]
        assert b['count']==len(h)
        solar=parts_pct(g,land)
        first=solar['空地']
        raw=Counter()
        for i in atree.query(g,predicate='intersects'):
            x=uses[i]
            p=g.intersection(x['g']).area
            if p>=min(120.,g.area*.1):raw[LANDCATS.get(x['class'],x['class'])]+=p
        entries=fronts[code]
        front_counts=Counter(a['road'] for a in entries)
        count=len(entries)
        front_width=fsum(a['w'] for a in entries)
        seen=sum(1 for o in h if o['guess'].startswith(('W12','E07','E08','E18','E19','S2 ','独立模型')))
        satellite=sum(1 for o in h if o['guess'].startswith('S2 '))
        adjusted=sum(o['floors']!=o['before_f'] for o in h)
        field=landmarks[code]
        kind='house'
        issue='普通立面与门厅按模块估算，逐栋实查待补'
        if field or count:
            kind='landmark'
            issue='重点外景，门店、背面、距离和尺度仍有估算项'
        elif seen:
            kind='group'
            issue='局部采用画面分组修订，未逐栋核高'
        elif not h:
            k=max(solar,key=solar.get)
            kind={'空地':'check','道路':'transport','绿地':'garden','水面':'water'}[k]
            issue={'空地':'无采用轮廓，待取新资料区分施工、漏楼和空地','道路':'道路占比最高，路缘与附属设施待核','绿地':'绿地占比最高，园路与小品位置待核','水面':'水域占比最高，岸型和可达性待核'}[k]
            if first>=min(7500.,max(650.,g.area*.2)) and kind!='check':issue+='。另有较大未分类地面'
        if satellite:issue+=f'。其中 {satellite} 条按多期卫星亮面估绘，栋数、位置与高度待核'
        if code in NOTES:issue+='。'+NOTES[code]
        if code=='E356':issue+='。旧园界西南局部按重复浅色屋面留出估绘楼群，北侧绿带保留'
        if code=='E108':issue+='。R1856 穿过疑似环形场地，保留道路，球场形状暂缺'
        if code=='E084':issue+='。球场周边有楼体侵入疑似外圈，保留楼体，未扩成跑道'
        if not h and kind not in ('transport','water','garden','check'):issue+='。本块无普通楼体轮廓'
        if kind=='check' or (not h and first>350.) or count or seen:gaps.append([code,ZONE[b['zone']],STATUS[kind],b['count'],count,qround(g.area),first,issue,'、'.join(field),'、'.join(raw)])
        ids[kind]+=1
        zon=zoneinfo[b['zone']]
        zon['街区']+=1;zon['面积']+=g.area;zon['有楼街区']+=int(bool(h));zon['轮廓数']+=len(h);zon['分组与独立']+=seen;zon['开间']+=count
        zon['双源调整']+=adjusted
        neighbors=[roads[i] for i in sorted(rtree.query(g,predicate='dwithin',distance=.38))]
        names=sorted(set(r['name'] for r in neighbors if r['name']))
        streets=sorted(tok(r) for r in neighbors)
        footprint=fsum(o['g'].area for o in h)
        stats=yards.get(code,{})
        parking=int(stats.get('停车',0))
        garden=int(stats.get('树',0))
        elev=max([o['h'] for o in h],default=0.)
        category='、'.join(x for x,y in raw.most_common(5))
        check='、'.join(audited[code])
        place='、'.join(field)
        target=ZONE[b['zone']]+'/'+code+'.blend'
        csvblocks.append([code,ZONE[b['zone']],'纳入',STATUS[kind],qround(g.area),*xy(g),b['count'],len(h)-seen,seen,adjusted,footprint,elev,count,front_width,*[solar[k] for k in BASEKEYS],category,place,'、'.join(names),','.join(streets),parking,garden,check,'未逐块实勘',issue,target])
        sheets.append(dict(id=code,z=b['zone'],type=kind,g=polyline(g,2),area=qround(g.area),box=where(g),xy=xy(g),
            count=b['count'],edited=seen,adjusted=adjusted,elev=elev,facades=entries,fw=front_width,surface=list(solar.values()),uses=category,landmarks=field,names=names,
            roads=streets,cars=parking,trees=garden,audit=audited[code],why=issue,file=target))
    whole=sh.union_all(gs)
    gap=LIMIT.difference(whole)
    shards=[]
    for i,g in enumerate(sorted((p for p in parts(gap) if p.area>.0001),key=lambda p:-p.area),1):
        n=f'J{i:03d}';loc=xy(g);road=g.intersection(land['道路']).area
        shards.append([n,*loc,qround(g.area),qround(road),qround(g.area-road),home(loc),'路网分区微面，保留在地表层，不另划街区'])
    csvfile(OUT/'微小接缝.csv',['面号','东向m','南向m','面积㎡','路床㎡','其余㎡','邻块','处理'],shards)
    csvfile(OUT/'街区覆盖.csv',['街区号','区域','边界','主分类','面积㎡','图内东向m','图内南向m','采用轮廓数','一般轮廓数','影像分组或独立估模数','双源调整层数的轮廓数','采用轮廓面积和㎡','最大估计楼高m','样板开间','开间宽合计m','路床㎡','路外水面㎡','扣路水的绿地及农地㎡','余下面积含楼体㎡','原用地类别','重点地点','相交路名','路号','宅间停车','宅间树','抽查楼体号','现实整块核实','待查','Blender 相对路径'],csvblocks)
    csvfile(OUT/'优先补查.csv',['街区号','区域','分类','轮廓数','开间','面积㎡','余下面积含楼体㎡','重点缺口','地点','原用地'],sorted(gaps,key=lambda a:(a[3]>0,-a[6])))
    sample=Counter();widths=Counter()
    for a in csvrows('样板开间'):
        sample[GROUPS[a['路段']]]+=1;widths[GROUPS[a['路段']]]+=float(a['宽米'])
    brief.update(status={STATUS[k]:v for k,v in ids.items()},zone={k:{n:qround(y) for n,y in e.items()} for k,e in zoneinfo.items()},
       blocks=len(gs),area=qround(LIMIT.area),represented=qround(whole.area),seams=qround(gap.area),n_seams=len(shards),
       extra=qround(gap.difference(land['道路']).area),outline=len(w['buildings']),far=len(sectors['FAR']),housed=sum(bool(b['count']) for b in blocks),front=dict(sample),front_w={k:qround(v) for k,v in widths.items()},
       excluded=len(csvrows('裁剪排除')),dropped=len(csvrows('样板避让')),empty=Counter(r['type'] for r in sheets if not r['count']))
    print('ledger',brief['status'],brief['zone'],'empty',brief['empty'],len(shards),flush=True)
    return sheets


def write_summary(b):
    r=b['road']
    def km(m):return f'{m/1000:,.3f}'
    def pct(m,k):return f'{100*m/max(1,k):.3f}%'
    msg=f"""# 永城双城 · 范围与实查记录

[打开可缩放的街区图](index.html)　·　[全图 PNG](范围图.png)　·　[街区覆盖表](街区覆盖.csv)　·　[按编号找 Blender 源文件](../../03_blender/街区索引.csv)　·　[实景记录](../../01_reference/实景与依据.md)

## 怎么读这版城市

本版以老城、沿湖联络线和新城的可玩边界为准。边界内约 **{b['area']*1e-6:.3f} 平方公里**。{b['blocks']} 个街区按闭合道路分区，{b['housed']} 个含楼体轮廓，另 {b['blocks']-b['housed']} 个查看下表。分区的区域号按代表点归类，跨区沿线可能与边界色块略有出入。两种分法覆盖的是同一处连续场景。

| 区域 | 街区数 | 有楼块 | 分区面积 km² | 采用轮廓 | 其中按画面成组或独立估模 | 双源调层数 | 细作开间 |
|---|---:|---:|---:|---:|---:|---:|---:|
"""
    for key in 'WLE':
        v=b['zone'][key]
        msg+=f"| {ZONE[key]} | {v['街区']:.0f} | {v['有楼街区']:.0f} | {v['面积']*1e-6:.4f} | {v['轮廓数']:,.0f} | {v['分组与独立']:.0f} | {v['双源调整']:.0f} | {v['开间']:.0f} |\n"
    msg+=f"""
街区并集 {b['represented']:,.2f} ㎡。另给道路切分留下的 {b['n_seams']} 处[接缝](微小接缝.csv)编号，合计 {b['seams']:,.2f} ㎡，其中仅 {b['extra']:.2f} ㎡在路床以外。微面已有地表，不另建独立街区。{b['outline']-b['far']:,} 条轮廓落入街区，{b['far']:,} 条只在近侧背景层。更远处的低模天际线不计入交付栋数。轮廓和真实独栋不一定一一对应。

| 无普通楼体的街区 | 个数 |
|---|---:|
"""
    for k,v in b['empty'].items():msg+=f'| {STATUS[k]} | {v} |\n'
    msg+=f"""
“道路”包含两侧铺面。“水面”扣除路床。“绿地”含园地、农地和广场，先去路和水。“空地待核”按剩余面占比判定，不代表现实空置。[优先补查](优先补查.csv)另列大块未分类地面和局部资料明显不足的重点街面。{b['excluded']} 条筛除记录及原因见[裁剪排除](../../02_city/edition01/裁剪排除.csv)。

## 五个日期的补查

逐街区的[地表对照](../../02_city/edition01/多时相地表抽查.csv)覆盖 2026 年 5、6、8、10、11 月的五次观测。初版 13 处未分类地面另有[空地判读](空地季相.csv)。北缘 E002 在后续估绘时加入了 6 个浅顶体块，南缘 E396 在 8 月呈连片植被，保留地面。剩余未分类地面继续列在补查表。

[补绘明细](../../02_city/edition01/季相楼群补绘.csv)记录 431 个屋面候选。采用 264 条，其中 253 条在街区内，11 条为背景。175 条有可辨的冬季暗边辅助估高。亮面或阴影在十米像元里会混入道路、邻房和树冠，因此只作为估模线索。[运动场比对](../../02_city/edition01/多时相运动场.csv)的 24 处疑似环道采用 22 处，其中包括对旧球场的扩围。保留 E108 支路和 E084 周边楼体，未强行补齐这两处。上述判断均未计作实测。Contains modified Copernicus Sentinel data 2026.

## 路面与玩法

| 量度 | 本版 |
|---|---:|
| 采用的来源或补绘编号 | {r['源号']:,} |
| 裁至边界后的子段 | {r['子段']:,} |
| 路轴总长 | {km(r['总长'])} km |
| 其中步行段 | {km(r['步行'])} km |
| 车行路轴 | {km(r['车行'])} km |
| 车辆导航主连通分量覆盖 | {km(r['路由'])} km |
| 路网测点 | {r['轴线点数']:,.0f} |
| 游戏步行形状净空 | {km(r['行人通行'])} km / {pct(r['行人通行'],r['总长'])} |
| 游戏摩托形状净空 | {km(r['摩托通行'])} km / {pct(r['摩托通行'],r['车行'])} |
| 游戏轿车形状净空 | {km(r['轿车通行'])} km / {pct(r['轿车通行'],r['车行'])} |
| 独立逐段核实长度 | 0 / {km(r['总长'])} km |

两幅分离的道路分别计长。指引主图只计可按游戏路向往返的车行边，去掉步道、设施路、步行街禁车段和未连通边，并按同一几何去重。没有把估设的宅间步道、园路和装饰小巷累加到道路总长。道路宽度、单行安排、现实转向及桥梁尺寸须复核。

[逐段道路](逐段道路.csv)按不大于 0.75 m 的步长对每段取中点，用游戏的角色半径和车身碰撞检测逐点通过。单向、窄于 6.5 m 及步行路按中线，其他道路各向右移路宽的 20%，上限 2.1 m。任一侧受限即记该小段，两侧受限只计一次。步道不测车辆。形状检查只能说明模型中该方向和位置的静态净空。动态转弯与完整行程见[试驾记录](../qa/性能与通行.md)。

[受限点组](受限点组.csv)有 {r['受限组数'].get('边界收口',0)} 组在边界附近，{r['受限组数'].get('步行区限行',0)} 组在牌坊街三处横道的禁车范围，另有 {r['受限组数'].get('路口或路径障碍',0)} 组需单独复查。按连续位码归组，每组可能只含一个测点。位 1、2、4 表示正向行人、摩托、汽车受限，8、16、32 对应另一侧。边界按首点离裁切线不足 4.72 m 分类，步行口只在指定六个支路端头且无行人失败时归类。游戏有边界护栏和水域限制。

[水路交叠与桥梁](水路交叠与桥梁.csv)包含 {r['水面段数']:.0f} 个大于等于 1.25 m 的路水相交段，另列来源桥标。沿沟重合、水岸宽度假设和分幅会产生重复，不能据此数现实中的桥。沱河主桥按来源桥段抬坡，东吊桥的桥侧专门建模。其他位置按游戏连续地面处理。

## 模型实查边界

| 样板 | 建模开间 | 开间宽合计 m | 逐店核实 |
|---|---:|---:|---:|
"""
    for k,v in b['front'].items():msg+=f"| {k} | {v} | {b['front_w'][k]:.2f} | 0 |\n"
    msg+=f"""
[样板开间](../../02_city/edition01/样板开间.csv)共 {sum(b['front'].values())} 间，另有 {b['dropped']} 处[避让](../../02_city/edition01/样板避让.csv)。开间宽包含双侧，不能直接当作街长。店名、招牌、装修和营业状态均为原创。已逐店现场对照 0 间，已逐街区独立核实 0 块。街景推断只能核到记录中写明的字段。塔高与形制有政府资料，其他形体多数为有依据的估算或暂用模块。[两城抽查](../抽查/index.html)保留 40 个路口、40 个楼体的来源与游戏对照。

[工程边界](../../02_city/edition01/limits.geojson)外侧仅供远眺，独立村落、外围产业区、完整日月湖景区和芒砀山排除。水岸体验区为虚构。全图仅供离线游戏制作与查看，不用于定位、测绘或现实出行。

数据来自 Overture Maps Foundation、© OpenStreetMap contributors 等，衍生路网、地面与建筑数据库依 ODbL 1.0 分享。建筑对照还使用 Qian Shi 等的 East Asian Buildings、Wu 等的 CNBH 与 Chen 等的 GBHM。详见[资料目录](../../01_reference/)。
"""
    (OUT/'覆盖说明.md').write_text(msg,encoding='utf8')
def product():
    w=worlddata()
    OUT.mkdir(exist_ok=True,parents=True)
    brief={}
    roads=probe_roads(w,brief)
    blocks=ledger(w,brief)
    dump(OUT/'汇总.json',brief,True)
    write_summary(brief)
    document=dict(meta=brief,blocks=blocks,roads=roads,labels=STATUS,zones=ZONE,
        limits=save_lines(LIMIT),rim=save_lines(CONTEXT),water=save_lines(w['water'].intersection(CONTEXT)),
        green=[p for r in w['land'] if r['class'] in ('park','garden','pitch','track','plaza','meadow','greenfield','forest') for p in save_lines(r['g'])]+[polyline(PARK)],
        places=[{k:r[k] for k in ('id','p','name','area','desc')} for r in BOOK],
        routes=[dict(id=v['route'],name=ROUTES[v['route']],m=v['metres'],g=trace_points(v['g'])) for v in getgeo(ED/'routes.geojson')],
        cameras=[{k:a[k] for k in ('id','position','title','heading')} for a in load(REVIEW/'机位'/'cameras.json')])
    features=defaultdict(list)
    for b in w['buildings']:
        features[b['block']].append([trace_points(b['g'].exterior),b['h'],b['floors'],b['id'][:8],b['guess']])
    document['houses']=features
    # Local scripts work with the file scheme and keep all map data offline.
    (OUT/'数据.js').write_text('const YC='+json.dumps(document,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n',encoding='utf8')
    page=ROOT/'scripts'/'pages'/'coverage.html'
    if page.exists():shutil.copyfile(page,OUT/'index.html')
    if 'print_plate' in globals():print_plate(w,document)
    print('Coverage saved',OUT,flush=True)


def print_plate(w,doc):
    # Wide paper atlas, 300 dpi preview. Local coordinates only.
    a=Sheet((-6440,-5990,7860,4600),3260,'#edede3')
    d=a.d;ink='#173a39'
    colors={'W':'#e8c6a9','L':'#e1d3a3','E':'#b7d1c9'}
    a.path(CONTEXT,'#d8dbce')
    a.path(LINK_AREA,colors['L']);a.path(WEST,colors['W']);a.path(EAST,colors['E'])
    for obj in doc['blocks']:
        q=next(q['g'] for q in w['blocks'] if q['id']==obj['id'])
        if obj['type']=='check':a.path(q,'#d6ae77')
        elif obj['type']=='landmark':a.path(q,'#fae29962')
    for q in w['land']:
        if q['class'] in ('park','pitch','garden','grass','meadow','greenfield'):a.path(q['g'],'#a5be8b')
    a.path(PARK,'#99bc82')
    a.path(w['water'],'#6ea8b5')
    for b in w['buildings']:
        a.path(b['g'],'#acb7ae' if b['block']=='FAR' else '#957a62' if b['zone']=='W' else '#61827c' if b['h']<25. else '#446863')
    for r in w['roads']:a.path(r['g'],color='#f9f9ed',width=max(1,round(r['w']*a.k+1)))
    a.path(LIMIT,color='#235951',width=3)
    eastline=next(g['g'] for g in getgeo(ED/'routes.geojson') if g['route']=='east')
    a.path(eastline,color='#fff4d9',width=13);a.path(eastline,color='#c85133',width=7)
    def text0(x,y,s,sz,co=ink,b=False,anchor='lm'):
        d.text((x,y),s,font=font(sz,b),fill=co,anchor=anchor)
    d.rounded_rectangle([85,90,1465,672],radius=24,fill='#fffdf6f7')
    d.rectangle([132,154,146,222],fill='#c75032')
    text0(169,189,'永城   老城与新城',67,ink,True)
    text0(1413,191,'01   /   范围草图',30,ink,True,'rm')
    text0(134,285,'YONGCHENG     /     TWIN TOWNS                                       2026.12',26,'#71847d',True)
    d.line((135,334,1412,334),fill='#c9d1c7',width=2)
    for j,(label,code,key) in enumerate([('老城','W',WEST),('联络路','L',LINK_AREA.difference(EAST).difference(WEST)),('新城','E',EAST)]):
        x=134+j*441
        d.rounded_rectangle((x,377,x+40,417),radius=6,fill=colors[code])
        n=doc['meta']['zone'][code]['街区']
        text0(x+59,395,label,33,ink,True)
        text0(x,466,f'{key.area/1e6:.3f} km²   /   {int(n)} 块',29,ink)
    text0(134,550,f"图内 {doc['meta']['area']*1e-6:.3f} km²     ·     路轴 {doc['meta']['road']['总长']/1000:.3f} km     ·     街区内 {doc['meta']['outline']-doc['meta']['far']:,} 条建筑轮廓",31,ink,True)
    text0(134,613,'边缘灰绿为远景     /     深黄为待核空地     /     朱红为去程试驾路线',28,'#556d67')
    for x,z,label in [(-4280,-1610,'老  城'),(5525,-2720,'新  城'),(-12,-736,'联  络  路')]:
        a.label((x,z),label,ink,43,4,'#f8f4e5',True)
    labels={'arch':(-310,153),'tower':(-367,-163),'donggate':(389,-94),'arena':(-260,-245),'square':(-319,191),'avenue':(220,-130),'loop':(195,71),'river':(-397,133),'lake':(-214,182),'bridge':(-270,-170)}
    labels.update(twins=(281,-184),southbank=(307,139))
    for p in doc['places']:
        if p['id'] not in labels:continue
        x,z=a.p(p['p']);dx,dz=labels[p['id']];u=x+dx;v=z+dz
        s=p['name'];ww=int(font(27,True).getlength(s))+44
        d.line((x,z,u,v),fill=ink,width=3)
        d.ellipse((x-10,z-10,x+10,z+10),fill='#ce5532',outline='#fffaf1',width=3)
        d.rounded_rectangle((u-ww/2,v-29,u+ww/2,v+29),radius=10,fill=ink)
        text0(u,v,s,27,'#fcf8e9',True,'mm')
    x=3092
    d.polygon([(x,120),(x+23,193),(x,179),(x-23,193)],fill=ink)
    text0(x,230,'北',27,ink,True,'mm')
    pos=135
    text0(pos,1848,'骑摩托，从牌坊街出发',46,ink,True)
    text0(pos,1939,'淮海路   →   老城南侧主路   →   沱河桥   →   欧亚路   →   雪枫路   →   东方大道',28,ink)
    text0(pos,2006,'约 10.18 公里。路向按游戏路线，单行分幅分别计长。',28,'#5a716a')
    ml=round(a.k*1000)
    for i in range(2):d.rectangle((pos+ml*i,2112,pos+ml*(i+1),2126),fill=ink if not i else '#93a89d')
    for i in range(3):text0(pos+ml*i,2163,str(i)+(' km' if i==2 else ''),24,ink,True)
    text0(pos,2276,'个人离线游戏示意    /    分界按连续街坊和沿线可见范围选取。禁止用于实际导航。',25,ink)
    text0(pos,2338,'Overture Maps Foundation    ·    © OpenStreetMap contributors    ·    Qian Shi et al.    ·    ODbL 1.0   /   CC BY 4.0',21,'#587069')
    a.im.save(OUT/'范围图.png',compress_level=8,dpi=(300,300))
    a.im.thumbnail((1300,1100),Image.Resampling.LANCZOS)
    a.im.save(WORK/'shots'/'limits.jpg',quality=90)
if __name__=='__main__' and len(sys.argv)==1:product()
