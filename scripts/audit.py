"""West and east field checks. Inspect 20 intersections and 20 footprints
in each, mixing core streets, a bridge approach, frontage, housing and edges.

All coordinates are local metres. The street comparison measures conservation
of the selected source data, not an independent physical survey.
"""
from streets import *
from get_eastasia import subset
from pathlib import Path
import csv,sys,html
from shapely.strtree import STRtree
from shapely.ops import nearest_points
from shapely.geometry import Point,LineString,Polygon
from collections import Counter
from math import atan2,pi
REF=REVIEW/'抽查'
IMG=REF/'游戏'
FOLDER=ROOT/'04_game'/'world'
TABLE=ROOT/'01_reference'/'抽查复核.csv'
LOCKED=load(ROOT/'01_reference'/'抽查选点.json')
# Coordinates identify junctions on the release grid, not a field GPS.
# Paired heads of a divided carriageway count as one crossing.
WEST_CHECKS=[
 (-3069,-499,'牌坊街南口','W03、W04、W12 00:36',''),
 (-3040,-610,'健康路口','W05、W12 00:58',''),
 (-3016,-700,'步行街中段','W12 01:00',''),
 (-2975,-852,'北段支巷','W12 01:17','86ae4f80'),
 (-2946,-955,'中山街北口','W12 01:22','46975d4b'),
 (-2813,-1276,'住宅便道北口以东','W12 01:50','76b4b023'),
 (-2803,-1608,'北侧运动场路口','W12 02:02',''),
 (-3261,-1315,'古塔西北街坊','W01、W02 方位待核',''),
 (-3299,-1128,'中山街西段','W08、W09 仅街名',''),
 (-2585,-881,'东吊桥东侧','W07、W08、W09','449b103f'),
 (-2757,-736,'护城河内侧','W05 仅片区',''),
 (-2697,-529,'健康路东段','W05 仅街名',''),
 (-2863,-443,'淮海路东段','W05 仅街名',''),
 (-3110,-351,'牌坊街南延','W12 00:14',''),
 (-3167,-123,'工业路方向','W12 00:01',''),
 (-2493,-39,'出城转向','L01',''),
 (-3494,-608,'淮海路西侧','W05 仅街名',''),
 (-3677,-828,'西侧交叉口','L01',''),
 (-4365,-858,'老城西部','L01',''),
 (-3202,-1682,'堤顶路以南','L01','')]
EAST_CHECKS=[
 (4258,14,'东方大道与雪枫路','E03',''),
 (3750,-63,'东方大道西侧','E03',''),
 (4281,-119,'人民广场东北侧','E03、E08','1d8314af'),
 (4322,-360,'雪枫路与永兴街','E03、E06 类型',''),
 (4466,-1284,'雪枫路与欧亚路','E03',''),
 (4573,-1981,'雪枫路北段','L01',''),
 (4916,119,'东方大道东侧支路','E03',''),
 (5647,232,'东方大道与文化路','E03、E07 00:24',''),
 (5703,-149,'文化路与永兴街','E07 00:42–00:46',''),
 (5749,-440,'文化路中段','E07 00:51–00:58',''),
 (5782,-653,'文化路北段','E07 01:04–01:13','e07b0001'),
 (5848,-1072,'文化路与欧亚路','E07 01:20–01:25',''),
 (5614,454,'文化路南侧','E07 00:20',''),
 (5564,757,'文化路南段双幅','E07 00:03–00:15',''),
 (3247,-139,'芒砀路一带','E03',''),
 (2900,-1526,'欧亚路双幅','L01',''),
 (2024,-1658,'体育馆西北侧','E01、E05','ef7fe2fc'),
 (3808,1551,'亲水岸以北','E02 类型',''),
 (6171,-3203,'新城东北片','L01',''),
 (5111,-1171,'中原北路与欧亚路','L01','')]
def nearest_adopted(p,j,manual,b,idx,seen):
    if manual:
        chosen=next(a for a in b if a['id'].startswith(manual))
        if chosen['id'] in seen:raise KeyError(manual)
        return chosen
    center=Point(p);near=idx.query(center.buffer(340))
    eligible=[]
    for i in near:
        r=b[i];g=r['g'];d=center.distance(g);uid=r['id'][:8]
        if r['block']=='FAR' or r['id'] in seen or g.area<32. or g.area>13700 or uid.startswith('e07a'):continue
        # Include an occasional clipped building. Do not pick only unchanged boxes.
        rank=d+g.centroid.distance(center)*.213+max(0,6.-g.area/22.)
        if r['cut'] and j%4==2:rank-=13.
        if uid in culture.FACADES:rank-=32.
        if uid in survey.ROW_FLOORS:rank-=29.
        if r['kind'] in ('public','tower','office') and j%2==0:rank-=19.
        if 100.<g.area<1000:rank-=7.
        eligible.append((rank,i))
    if not eligible:raise RuntimeError(p)
    return b[min(eligible)[1]]
def xyz0(p,h):return [round(float(p[0]),3),round(float(h),3),round(float(p[1]),3)]
def cam(ident,p,h,q,zt,fov):
    return dict(id=ident,position=xyz0(p,h),look=xyz0(q,zt),fov=round(fov,3),environment=0.)
def building_view(code,r,builds,idx,road):
    g=r['g'];p=g.centroid.coords[0]
    h=r['h']
    if not g.covers(Point(p)):p=g.representative_point().coords[0]
    a,b,c=g.minimum_rotated_rectangle.exterior.coords[:3]
    if math.dist(a,b)<math.dist(b,c):a,b=b,c
    width=math.dist(a,b);depth=g.minimum_rotated_rectangle.area/width
    useful=max(18.,width*.783,h*1.514+depth*.427)
    if r['kind']=='tower':useful=max(useful,h*1.698+depth*.48)
    if r['kind']=='arena':useful=103.
    d=left(twod(a,b));near=road['g'].interpolate(road['g'].project(Point(p)))
    preferred=twod(p,near.coords[0])
    poss=[]
    for side in [1.,-1.]:
        for ang in (-.42,.42,.075,-.81,.81):
            az=ang+(0. if side>0 else math.pi)
            n=(d[0]*math.cos(az)-d[1]*math.sin(az),d[0]*math.sin(az)+d[1]*math.cos(az))
            gap=useful+depth*.34
            extra=.0
            pos=shift(p,n,gap)
            height=max(h*1.27+7.,h*.47+gap*.69)
            ray=LineString((p,pos))
            for i in idx.query(ray,predicate='intersects'):
                other=builds[i]
                if other['id']==r['id']:continue
                front=other['g'].intersection(ray)
                if front.is_empty:continue
                t=min(1.,max(.14,Point(p).distance(front)/gap))
                required=(other['h']+2.5-.3*h*(1.-t))/t
                extra=max(extra,required-height)
            rating=-extra+4.5*(n[0]*preferred[0]+n[1]*preferred[1])-8.*abs(abs(ang)-.42)+5.*n[1]+3.3*n[0]
            poss.append((rating,pos,height+min(extra,27.+h*.36),p))
    rank,pos,y,p=max(poss)
    return cam(code,pos,y,p,h*.48,49.8)
def indexed(checks,zone,w,source,primary,idx,raw,street,adj,con,e_ids,e_mm,e_tree):
    seen=set();circles=set();rows=[];cams=[]
    geoms=w['buildings']
    for i,(x,z,title,ref,pref) in enumerate(checks,1):
        mark=zone+str(i).zfill(2);code=mark+'J';house=mark+'B'
        n=min(adj,key=lambda a:math.dist(a,(x,z)) if len(adj[a])>=3 else math.inf)
        if math.dist(n,(x,z))>2.4 or n in circles:raise ValueError((code,n))
        nodes=[k for k,v in adj.items() if len(v)>=3 and math.dist(k,n)<32.3]
        circles.update(nodes)
        p=tuple(np.mean(nodes,axis=0));label=Point(p)
        group=set();lines=set();walk=set();unmapped=set()
        for node in nodes:
            for r,d,side in adj[node]:
                lines.add(r['num'])
                if r['walk']:walk.add(r['num'])
                if r['num']>=9000:unmapped.add(r['num']);continue
                data=street[r['num']]
                assert data['id']==r['fid']
                for c in data.get('connectors',[]) or []:
                    idx0=c['connector_id']
                    if idx0 in con and con[idx0]['g'].distance(Point(node))<.5:group.add(idx0)
        raw_links={i for i,s in enumerate(street) if s['subtype']=='road' and any(c['connector_id'] in group for c in (s.get('connectors') or []))}
        new=lines-raw_links
        miss=raw_links-lines
        arrived=sorted([r for r in w['roads'] if r['num'] in lines],key=lambda r:r['num'])
        names=list(dict.fromkeys(r['name'] for r in arrived if r['name']))
        named='、'.join(names)
        part='/'.join(sorted(set(r['source'] for r in arrived)))
        size=max(67. if zone=='W' else 84.,42.+sum(sorted([q['w'] for q in arrived],reverse=True)[:2])*1.25)
        # Almost nadir, with a slight pitch so the camera always has north up.
        jcam=cam(code,(p[0],p[1]+size*.263),size*1.185,p,.034,51.)
        rows.append(dict(id=code,zone=zone,kind='路口',title=title,xy=pt(p),reference=ref,roads=sorted(lines),names=named,where=part,
                         branch=len(nodes),source_nodes=sorted(group),raw=sorted(raw_links),miss=sorted(miss),added=sorted(new),walk=sorted(walk),width=round(size*2.1,2),camera=jcam))
        b=nearest_adopted(p,i,LOCKED.get(mark,pref),geoms,idx,seen)
        seen.add(b['id'])
        g=b['g'];orig=primary.get(b['id'])
        if orig is None:orig=source.get(b['id'])
        if orig is None:raise ValueError('No raw footprint '+b['id'])
        original=clean(orig['g'])
        area=g.intersection(original).area
        iou=area/(g.area+original.area-area)
        match=[]
        for step in e_tree.query(g,predicate='intersects'):
            cmp=e_mm[step];a=cmp.intersection(g).area
            match.append((a/(g.area+cmp.area-a),int(e_ids[step])))
        matched,number=max(match) if match else (0.,-1)
        dgap=min(g.distance(road['g'])-.5*road['w'] for road in arrived)
        road=min(w['roads'],key=lambda a:g.distance(a['g']) if a['num']==b['road'] else math.inf)
        bcam=building_view(house,b,geoms,idx,road)
        dims=g.bounds
        bw=max(46.,max(dims[2]-dims[0],dims[3]-dims[1])*1.72)
        special={'gov':'人民政府主体','arena':'体育馆圆形主体','gate_side':'城门附属轮廓'}
        use=special.get(b['kind'],'轮廓与估高抽查')
        if b['id'][:8] in culture.FACADES:use='文化路分组调整'
        if b['id'][:8] in survey.ROW_FLOORS:use='牌坊街北侧住宅推断'
        rows.append(dict(id=house,kind='楼体',zone=zone,title=b['name'] or title+'附近',xy=pt(g.centroid.coords[0]),reference=ref,
                         uid=b['id'],block=b['block'],h=b['h'],floors=b['floors'],cnbh=b['cnbh'],gbhm50=b['gbhm_med'],gbhm80=b['gbhm_p80'],gbhm_count=b['gbhm_px'],orig_f=b['before_f'],rule=b['guess'],original=round(original.area,2),adopted=round(g.area,2),
                         iou=round(iou,5),difference=round(g.centroid.distance(original.centroid),3),source='East Asian Buildings' if b['id'] not in primary else 'Overture',
                         near=b['road'],roof=b['roof'],cut=b['cut'],shape=b['kind'],use=use,width=round(bw,2),edge_distance=round(dgap,2),eab=number,eab_iou=round(matched,4),camera=bcam))
        cams.extend((jcam,bcam))
        print(mark,','.join(str(x) for x in sorted(lines)),named,('漏'+str(sorted(miss)) if miss else ''),('增'+str(sorted(new)) if new else ''),b['id'][:8],b['block'],b['kind'],b['floors'],round(iou,2),flush=True)
    return rows,cams
def compute():
    REF.mkdir(exist_ok=True,parents=True);IMG.mkdir(exist_ok=True,parents=True)
    w=worlddata();idx=STRtree([b['g'] for b in w['buildings']])
    raw=records('building');primary={k['id']:k for k in raw}
    source={k['id']:k for k in culture.supplemental(raw)}
    # All future selections, including newly restored EAB roofs, trace back
    # to the untrimmed source. This does not modify the locked set of 80.
    adjacent_eab={int(k['id'].rsplit('-',1)[1]):k['id'] for k in w['buildings'] if '-EAB-Shangqiu-' in k['id']}
    adj=junctions(w['roads'])
    street=records('segment')
    con={r['id']:r for r in records('connector')}
    e_ids,e_mm=subset();e_tree=STRtree(e_mm)
    for ii,geom in zip(e_ids,e_mm):
        if int(ii) in adjacent_eab:source[adjacent_eab[int(ii)]]=dict(g=geom)
    allrows=[];allcams=[]
    for z,checks in [('W',WEST_CHECKS),('E',EAST_CHECKS)]:
        rows,cams=indexed(checks,z,w,source,primary,idx,raw,street,adj,con,e_ids,e_mm,e_tree)
        allrows.extend(rows);allcams.extend(cams)
    assert len({k['id'] for k in allrows})==80
    dump(REF/'逐项数据.json',allrows,True)
    dump(FOLDER/'audit.yc',allcams)
    print('AUDIT samples',len(allrows),len(allcams))
if __name__=='__main__':compute()

