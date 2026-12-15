"""Build the two-district local dataset and inspectable coverage ledger.
No basemap graphics are used. Raw geometries, exclusion reasons and manual overrides stay independent.
"""
from districts import *
import west_survey as survey
import east_survey as culture
import height_review
import cbd_site
import river_survey
import season_sites
import season_fields
from shapely import STRtree
from scipy.spatial import cKDTree
from pyproj import Transformer
import rasterio,csv,pickle,time,random,zlib,sys,os
from collections import Counter,defaultdict
WORK=ROOT/'work'
STADIUM=(2234.37,-1414.10)
# Areas with their own models. Remove duplicate extractions only inside these envelopes.
PLAZA=sh.affinity.scale(SQUARE,.965,.96)
MANUAL_CLEAR=sh.union_all([PARK,Point(*TOWER).buffer(11),Point(*STADIUM).buffer(57),PLAZA])
DIVIDER=sh.union_all([WEST.boundary,EAST.boundary,LINK_AREA.boundary])
LIMIT_AREA=LIMIT.buffer(.01)
FOOT={'footway','pedestrian','cycleway','track','steps'}
def dircode(r):
    for a in r.get('access_restrictions') or []:
        when=a['when'] or {}
        if a['access_type']=='denied' and not when.get('mode') and not a.get('between') and not when.get('vehicle') and not when.get('during'):
            if when.get('heading')=='forward':return -1
            if when.get('heading')=='backward':return 1
    return 0
def getroads():
    roads=[]
    opp={v:k for k,arr in PAIRS.items() for v in arr}
    old={v:k for k,arr in OLD_NAMES.items() for v in arr}
    for i,r in enumerate(records('segment')):
        cls=r['class']
        if r['subtype']!='road' or cls in EXCLUDE:continue
        g0=r['g']
        if not LIMIT_AREA.intersects(g0):continue
        direction=dircode(r)
        if i in ROUND_IDS:direction=1
        name=r['name'] or opp.get(i) or old.get(i,'')
        source='原名' if r['name'] else '同路推断' if i in opp else '街名待核' if i in old else '未命名'
        if not name and i in (633,574,575,2360,2397,2405):
            name='沱滨南路'
            source='E18 道路转折与河弯推断'
        for j,g in enumerate(parts(g0.intersection(LIMIT_AREA),'LineString')):
            if g.length<.22:continue
            # Only one interurban corridor, the bridge and the core approach roads.
            mp=g.interpolate(.5,normalized=True);x,z=mp.coords[0];zone=region(x,z)
            if zone=='L' and i not in ROUND_IDS and i not in (434,435,1143,1145,1154,1156,1151,1201,1202,1203,1193,1194,1206,1281,1282,1272,1273,1324,1299,1280,1274,1205,1207,1209,1215,1216,1217,1218):
                if LINK_LINE.distance(mp)>145 or cls in ('unclassified','service'):continue
            if g0.project(Point(g.coords[-1]))<g0.project(Point(g.coords[0])) and not g0.is_ring:g=sh.reverse(g)
            if direction<0:g=sh.reverse(g)
            w=width(i,cls,bool(direction),zone,name)
            side=sidewalk(i,cls,zone,name)
            # Preserve the full named cross-section on the short links
            # between paired carriageways instead of pinching the through road.
            if g.length<18 and i not in PAIFANG and not name:
                if cls=='secondary' and w>12:w=10
            flag=[]
            for fr in r.get('road_flags') or []:
                if 'is_bridge' not in fr['values']:continue
                a,b=fr.get('between') or (0.,1.)
                section=substring(g0,a,b,normalized=True)
                if g.distance(section)<.15:
                    flag.append(line(section))
            out={'g':g,'num':i,'part':j,'fid':r['id'],'name':name,'source':source,'kind':cls,'zone':zone,'one':int(direction!=0),
                 'walk':int(cls in FOOT or i in (1368,1370,1369,1373)),'w':w,'side':side,'bridges':flag}
            roads.append(out)
    survey.north_link(roads)
    return roads
def waterdata():
    raw=[];tang=None
    clip=LIMIT.buffer(165)
    for i,row in enumerate(records('water')):
        geom=row['g']
        if not clip.intersects(geom):continue
        g=geom.intersection(clip)
        # Both visible northern water polygons of 日月湖 need their original
        # far bank. A 165 m rectangular cut was visible from the public walk.
        # Leave the southern basin outside the edition. No playable expansion.
        if row['name']=='日月湖':
            g=sh.union_all([g]+[p for p in parts(geom) if p.distance(Point(-517.44,-352.30))<180.])
        typ=row['class']
        name=row['name']
        if name=='沱河' and geom.bounds[2]>1500:tang=geom
        w=0
        if 'LineString' in g.geom_type:
            if name=='沱河':w=37
            elif name=='雪枫沟':w=7
            elif typ=='river':w=9
            elif typ=='ditch':w=3.65
            elif typ=='stream':w=4.5
            else:w=5.5
            g=g.buffer(w,quad_segs=3)
        if g.area<15:continue
        raw.append(dict(num=i,fid=row['id'],g=g,name=name,kind=typ,width_assumed=w*2))
    # Main river level exists as a centreline beyond the old town polygons.
    cbd_site.modify_water(raw)
    water=sh.union_all([r['g'] for r in raw]).simplify(.42)
    # The plaza channel is retained. A fictional game-only shallow beach on the north bank
    # is described independently, with a broad graded shoreline for walk-in / walk-out.
    assert tang
    p=tang.interpolate(tang.project(Point(3640,1850)))
    return raw,water,pt(p.coords[0])
def widths(roads):
    # two separately offset carriageways are kept separate, including the raised centre strip
    asphalts=[];beds=[];walks=[]
    for r in roads:
        g,w,s=r['g'],r['w'],r['side']
        shape=g.buffer(w/2,quad_segs=4,join_style='round')
        (walks if r['walk'] else asphalts).append(shape)
        beds.append(g.buffer(w/2+s,quad_segs=4,join_style='round'))
    asphalt=sh.union_all(asphalts,grid_size=.01).simplify(.025)
    bed=sh.union_all(beds,grid_size=.01).simplify(.035)
    # A tiny *enclosed* hole can appear where two pairs of road surfaces
    # intersect. Remove the orphan piece of footway between two flows, never
    # a long median or a landscaped traffic island. Retain the open source
    # centrelines verbatim. Each intervention is inspectable in the ledger.
    ends=STRtree([Point(p) for r in roads if r['one'] for p in (r['g'].coords[0],r['g'].coords[-1])])
    patches=[];rows=[]
    for poly in parts(asphalt):
        for r in poly.interiors:
            area0=Polygon(r)
            if area0.area>109 or area0.area<.05:continue
            x,z=area0.centroid.coords[0]
            if region(x,z)!='E' or area0.length>52 or not bed.covers(area0):continue
            if len(ends.query(area0,predicate='dwithin',distance=15.))<6:continue
            patches.append(area0)
            rows.append([*pt((x,z)),round(area0.area,3),'双幅路中心铺装接缝，游戏估计'])
    if patches:asphalt=sh.union_all([asphalt,*patches],grid_size=.005)
    (CITY/'edition01').mkdir(exist_ok=True,parents=True)
    write_csv(CITY/'edition01'/'路口收边.csv',['局部东','局部南','补面平方米','处理理由'],sorted(rows))
    print('closed intersection seams',len(rows),round(sum(r[2] for r in rows),2),flush=True)
    foot=sh.union_all(walks,grid_size=.01).difference(asphalt).simplify(.025)
    pave=bed.difference(asphalt).difference(foot).simplify(.045)
    return dict(asphalt=asphalt,bed=bed,pave=pave,foot=foot)
def roadblocks(roads):
    useful=[r['g'] for r in roads if r['kind'] not in FOOT and r['kind']!='service' and r['num']!=survey.NO]
    edges=sh.union_all(useful+[LIMIT.boundary,WEST.boundary.intersection(LIMIT),EAST.boundary.intersection(LIMIT)])
    blocks=[p for p in sh.get_parts(sh.polygonize(sh.get_parts(edges))) if p.area>390 and LIMIT.covers(p.representative_point())]
    blocks.sort(key=lambda p:(round(p.centroid.y/100),p.centroid.x))
    out=[]
    counts=Counter()
    for p in blocks:
        v=p.representative_point()
        zone=region(v.x,v.y)
        counts[zone]+=1
        out.append(dict(g=p,id=f'{zone}{counts[zone]:03}',zone=zone,area=round(p.area),count=0,mode='纳入',basis='沿路闭合街坊'))
    return out,STRtree([b['g'] for b in out])
def get_heights(geoms):
    with rasterio.open(CITY/'raw'/'CNBH'/'yc_cnbh.tif') as ds:
        coords=sh.get_coordinates(sh.point_on_surface(geoms))
        lls=coords/FACTORS+ORIGIN
        t=Transformer.from_crs(4326,ds.crs,always_xy=True)
        ex,north=t.transform(lls[:,0],lls[:,1])
        data=ds.read(1)
        rows,cols=rasterio.transform.rowcol(ds.transform,ex,north)
        around=np.stack([data[rows+j,cols+i] for i,j in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1))],axis=-1)
        # Prefer the central estimate, but smooth the noisier roof boundaries.
        from warnings import catch_warnings,simplefilter
        with catch_warnings():
            simplefilter('ignore',RuntimeWarning)
            center=around[:,0];aside=np.nanmedian(around,axis=1)
            heights=np.where(np.isfinite(center),.65*center+.35*aside,aside)
        return np.nan_to_num(heights).round(1)
def typology(zone,h0,area,breadth,length,nearest,land,isfront,rng):
    # CNBH is a 2020 area estimate, not a tape measurement. Promote large isolated
    # apartment slabs only where raster and spacing support a higher skyline.
    old=zone=='W'
    small=area<112 or breadth<6
    h=float(h0)
    story=3.05
    if land in ('industrial','construction') or area>5800 or (breadth>31 and area>2100 and h<19):
        floors=1 if area<470 or h<13 else 2
        return 'hall',floors,round(5.5+floors*2.05,1)
    if land in ('school','hospital','kindergarten'):
        floors=max(2,min(10,round(h/3.45))) if h else 4
        return 'public',floors,round(floors*3.55+.35,2)
    if old or zone=='L':
        if small:
            floors=1 if h<12.8 and not isfront else 2 if h<17 else 3
            if rng.random()<.19:floors=max(1,floors-1)
        elif area<300:
            floors=max(1,min(5,round((h-5)/3.2))) if h else rng.choice([1,2,2,3])
        elif area<1400:
            floors=max(2,min(7,round((h-2.8)/3.05))) if h else rng.choice([2,3,3,4])
        else:floors=min(8,max(2,round(h/3.2))) if h else 3
        if isfront and area>35:floors=max(2,floors)
        typ='west' if floors<=4 else 'flat'
    else:
        if small:
            floors=max(1,min(4,round((h-5.5)/3.35))) if h else rng.choice([1,2,2,3])
        elif area<235 or breadth<8:
            floors=max(1,min(7,round((h-3.6)/3.2))) if h else 3
        elif h>=22.2 and area>=295 and breadth>=10:
            floors=min(31,round(8.5+(h-21.8)*1.45))
            if nearest<9:floors=min(11,floors)
            floors=min((8,9,11,12,15,16,17,18,20,22,24,26,28,30,31),key=lambda x:abs(x-floors))
        elif area>450 and h>=17 and nearest>14:
            floors=11 if h>=20 else 6
        elif nearest>18 and area>=390 and 9<breadth<26 and length>26 and h==0:
            floors=rng.choice([6,9,11,16])
        else:
            floors=max(2,min(7,round((h-1.4)/3.05))) if h else rng.choice([3,4,5,6])
        typ='tower' if floors>=9 else 'flat' if floors>=4 else 'east'
        if land in ('commercial','retail') and area>560:
            typ='office';story=3.65
    return typ,floors,round(story*floors+(.87 if isfront else .16),2)
def makebuildings(roads,surface,water,blocks,index,land):
    print('footprint filters',flush=True)
    primary=records('building')
    from fill_review import supplementation
    others=culture.supplemental(primary)+cbd_site.additional()
    data=cbd_site.changed(primary)+others+supplementation(primary,others,surface,water,MANUAL_CLEAR)
    data+=season_sites.prepare(data,surface,water,MANUAL_CLEAR,CONTEXT,land)
    original=np.array([b['g'] for b in data],dtype=object)
    oldi=sh.point_on_surface(original)
    context=CONTEXT
    sh.prepare(context)
    chosen=np.where(sh.contains(context,oldi))[0]
    geoms=original[chosen]
    centers=oldi[chosen]
    cent=sh.get_coordinates(centers)
    nearest=cKDTree(cent).query(cent,k=2)[0][:,1]
    heights=get_heights(geoms)
    rectangle=sh.oriented_envelope(geoms)
    sides=sh.length(sh.get_exterior_ring(rectangle))
    area_rect=sh.area(rectangle)
    half=sides/2
    breadth=(half-np.sqrt(np.maximum(0,half**2-4*area_rect)))/2
    l_tree=STRtree([r['g'] for r in land])
    street=[r for r in roads if r['kind'] not in ('footway','track','service')]
    streets=STRtree([r['g'] for r in street])
    sid=streets.nearest(centers)
    masker=sh.union_all([surface['bed'].buffer(-.17),water,MANUAL_CLEAR],grid_size=.025)
    maskpieces=[]
    for x in range(-23,30):
        for z in range(-22,17):
            bounds=box(x*256,z*256,(x+1)*256,(z+1)*256)
            patch=sh.clip_by_rect(masker,*bounds.bounds)
            if not patch.is_empty:maskpieces.append(clean(patch))
    print('cut roads out of roofs',len(geoms),flush=True)
    tree=STRtree(maskpieces)
    sh.prepare(LIMIT)
    misses=[]
    builds=[]
    order=sorted(range(len(geoms)),key=lambda k:data[chosen[k]]['id'])
    for k in order:
        row=data[chosen[k]];g=clean(geoms[k]);center=centers[k]
        x,z=cent[k];area=g.area
        inside=LIMIT.covers(center)
        zone=region(x,z)
        btype=row['class']
        ref=row['id']
        if ref==river_survey.KEY:
            misses.append((ref,zone,'E18 00:52、00:57 与 S2 · 露天广场取代原屋面',round(area,2)))
            continue
        if inside and (area<8.5 or breadth[k]<1.12):
            misses.append((ref,zone,'面积过小或细碎屋面',round(area,2)));continue
        if not inside and area<125:continue
        override=''
        if row['name']=='永城市人民政府':override='gov'
        elif abs(x-STADIUM[0])<6 and abs(z-STADIUM[1])<6:override='arena'
        elif ref in GATE_IDS:override='gate_side'
        if not override:
            if MANUAL_CLEAR.contains(center):
                misses.append((ref,zone,'手工公园或地标范围替代',round(area,2)));continue
            ids=tree.query(g,predicate='intersects')
            if len(ids):
                cut=maskpieces[ids[0]] if len(ids)==1 else sh.union_all([maskpieces[j] for j in ids])
                g=mainpart(clean(g.difference(cut)))
                if g.area<max(7.0,area*.12):
                    misses.append((ref,zone,'路面或水岸冲突',round(area,2)));continue
        g=mainpart(clean(g.simplify(.33 if inside else 1.1)))
        if g.area<5.5:
            misses.append((ref,zone,'退化轮廓',round(area,2)));continue
        if not g.is_valid:g=g.buffer(0)
        g=sh.orient_polygons(g)
        streetref=street[sid[k]]
        dist=streetref['g'].distance(g)-streetref['w']*.5
        front=bool(inside and dist<14 and streetref['kind'] not in ('unclassified','residential','living_street'))
        types=[land[j]['class'] for j in l_tree.query(center,predicate='within')]
        landtype=next((j for j in ('commercial','hospital','school','kindergarten','industrial','construction','retail','residential') if j in types),'')
        rng=random.Random(ref)
        typ,floors,h=typology(zone,heights[k],g.area,breadth[k],half[k]-breadth[k],nearest[k],landtype,front,rng)
        if override=='gov':h=22.32;typ='gov';floors=6
        if override=='arena':h=28.1;typ='arena';floors=1
        if override=='gate_side':h=8.9;typ='gate_side';floors=1
        block=index.nearest(center)
        if inside:blocks[block]['count']+=1
        buildingsource='CNBH 区域估算' if heights[k]>0 else '类型暂估'
        if override:buildingsource='独立模型估算'
        if override=='gov':buildingsource='E08 南面轮廓与 CNBH 区域值，檐口估计 22.32m'
        if ref[:8] in survey.EDGE:
            floors,col,typ=survey.EDGE[ref[:8]]
            h=round(3.17*floors+.65,2)
            buildingsource='W12 北巷与场地相对位置估算'
            front=False
        if ref[:8] in survey.ROW_FLOORS:
            floors=survey.ROW_FLOORS[ref[:8]]
            typ='flat' if floors>=5 else 'west'
            h=round(3.02*floors+(.80 if floors>3 else 1.02),2)
            buildingsource='W12 街段层数与轮廓估算'
            front=False
        roof=survey.roof_type(ref,typ,floors,rng,zone,breadth[k])
        typ,floors,h,front,buildingsource,roof=culture.adjust(ref,typ,zone,blocks[block]['id'] if inside else 'FAR',floors,h,g,landtype,front,buildingsource,roof)
        typ,floors,h,front,buildingsource,roof=river_survey.adjust(ref,typ,floors,h,front,buildingsource,roof)
        typ,floors,h,front,buildingsource,roof=season_sites.apply(ref,typ,floors,h,front,buildingsource,roof)
        business=cbd_site.lookup(ref)
        if business:
            typ,floors,h,front,roof='business',business['f'],business['h'],False,0
            buildingsource=business['source']+' · '+business['delta']
        if ref.startswith('e07b0001'):buildingsource+=' · EAB 1613671 退路'
        builds.append({'id':ref,'g':g,'name':row['name'],'zone':zone,'block':blocks[block]['id'] if inside else 'FAR',
            'h':h,'floors':floors,'kind':typ,'road':streetref['num'],'front':int(front),'land':landtype,'cnbh':round(float(heights[k]),2),
            'guess':buildingsource,'cut':int(g.area<area*.97),'roof':roof})
    height_review.refine(builds,CITY/'edition01')
    for b in builds:
        if b['id'].startswith('b') and '-EAB-Shangqiu-' in b['id']:b['guess']+=' · EAB 补绘'

    print('made',len(builds),Counter(b['kind'] for b in builds),'exclusions',Counter(m[2] for m in misses))
    return builds,misses
def write_csv(path,header,records0):
    with open(path,'w',encoding='utf-8-sig',newline='') as out:
        w=csv.writer(out);w.writerow(header);w.writerows(records0)
def main():
    start=time.time()
    roads=getroads()
    print('roads',len(roads),'flags',sum(len(r['bridges']) for r in roads))
    surface=widths(roads)
    print('road overlay',round(time.time()-start,2))
    wraw,water,swim=waterdata()
    land=[]
    for r in records('land_use'):
        if r['g'].intersects(CONTEXT):
            g=clean(r['g'].intersection(CONTEXT))
            if g.area>14:land.append(dict(g=g,name=r['name'],id=r['id'],**{'class':r['class']}))
    cbd_site.modify_land(land)
    blocks,idx=roadblocks(roads)
    print('blocks',len(blocks),'water',round(water.area),'swim',swim)
    builds,misses=makebuildings(roads,surface,water,blocks,idx,land)
    season_sites.revise_land(land,builds)
    for block in blocks:
        if not block['count']:block['basis']='检查空地、河道或道路隔离带'
    # A single shared snapshot feeds the game, map and editable Blender assets.
    world=dict(buildings=builds,roads=roads,water=water,water_raw=wraw,blocks=blocks,land=land,swim=swim,surface=surface)
    season_fields.install(world)
    (WORK/'world.pkl').write_bytes(pickle.dumps(world,protocol=5))
    print('snapshot',round(time.time()-start,2))
    dst=CITY/'edition01';dst.mkdir(exist_ok=True,parents=True)
    savegeo(dst/'limits.geojson',[dict(g=g,mode=m,label=n) for g,m,n in [(WEST,'纳入','老城'),(LINK_AREA.difference(EAST).difference(WEST),'纳入','联络线'),(EAST,'纳入','新城'),(CONTEXT.difference(LIMIT),'只做远景','边缘背景')]])
    savegeo(dst/'roads.geojson',[{k:v for k,v in r.items() if k!='bridges'} for r in roads])
    savegeo(dst/'water.geojson',wraw)
    savegeo(dst/'buildings.geojson',builds)
    culture.ledger(builds)
    cbd_site.ledger(builds)
    river_survey.ledger(builds,misses)
    season_sites.ledger(builds)
    savegeo(dst/'blocks.geojson',blocks)
    savegeo(dst/'land.geojson',land)
    write_csv(dst/'街区.csv',['街区号','区域','用地面积平方米','采用轮廓数','范围','说明','立面'],[
        (b['id'],zone_desc(b['zone']),b['area'],b['count'],b['mode'],b['basis'],'待逐户核验') for b in blocks])
    write_csv(dst/'建筑.csv',['来源编号','区域','街区','项目名','局部东','局部南','层数估计','体高米','CNBH参考','高度来源','类别','有裁剪','邻近路号','沿路','外观','GBHM屋面像元数','GBHM中位米','GBHM八十分位米','双源调整前估计层数'],[
        (b['id'],zone_desc(b['zone']),b['block'],b['name'],*pt(b['g'].centroid.coords[0]),b['floors'],b['h'],b['cnbh'],b['guess'],b['kind'],b['cut'],b['road'],b['front'],'独立估模' if b['kind'] in ('arena','gov','gate_side','business') else '通用模块',b['gbhm_px'],b['gbhm_med'],b['gbhm_p80'],b['before_f']) for b in builds])
    write_csv(dst/'道路.csv',['路段编号','子段','来源编号','区域','路名','名称依据','分类','单向','步行','中心线米','暂估净宽米','桥标注段数'],[
        (r['num'],r['part'],r['fid'],zone_desc(r['zone']),r['name'],r['source'],r['kind'],r['one'],r['walk'],round(r['g'].length,1),r['w'],len(r['bridges'])) for r in roads])
    write_csv(dst/'裁剪排除.csv',['来源编号','区域','原因','原轮廓面积平方米'],misses)
    dump(dst/'crs.json',{'origin_lon_lat':ORIGIN,'factors':FACTORS.tolist(),'local_axes':['east','south'],'units':'m','source_crs':'EPSG:4326','orientation_godot':['east','height','south'],'orientation_blender':['east','north','height']},True)
    print('done',round(time.time()-start,2))
def worlddata():
    return pickle.loads((WORK/'world.pkl').read_bytes())
if __name__=='__main__':main()
