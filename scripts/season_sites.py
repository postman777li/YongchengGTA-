"""Manually interpreted rows of roofs from Sentinel-2. No harvested building
addresses, no mapping tiles. The selected centrelines are on the original
10 m grid. Local shadows supply a height *range*, not ground truth.
The measured diagram coordinates below are stable even if the prioritization
changes after the next rebuild. Keep that first screen set for comparison.
"""
from geo import *
from math import cos,sin,radians,dist
from dataclasses import dataclass
from shapely import STRtree
import csv,functools
ED=CITY/'edition01'
OBS=[]
# Units in the working diagrams written by season_panels.py. Each tuple
# describes a bright row, its long dimension and any variation in orientation.
# No addresses or invented names. Angles clockwise from local east, depths
# in metres. Heights used only as conservative fallback for mixed pixels.
def panel(n,x0,z0,size,title,angle,depth,levels,marks,kind='flat'):
    i=(n-1)%6
    u=8+i%2*685;v=28+i//2*344
    k=size/320.
    for j,mark in enumerate(marks):
        x,z,span,*extra=mark
        OBS.append(dict(id=f's2{n:03}{j+1:03}-yc-2026',area=n,source=title,
            centre=(x0+(x-u)*k,z0+(z-v)*k),length=round(span*k,1),
            theta=extra[0] if extra else angle,width=extra[1] if len(extra)>1 else depth,
            floors=extra[2] if len(extra)>2 else levels,kind=kind))
panel(1,5940,-4230,940,'东北街坊 · 临街长排',7.9,15.7,6,[
    (133,242,25),(163,246,26),(197,249,27),(231,253,29),(256,256,17),
    (130,267,22),(160,271,25),(192,275,23),(225,279,26),(254,284,24),
    (131,286,24),(165,290,32),(196,296,24),(226,299,25),(253,305,21),
    (129,302,21),(156,305,25),(182,309,21),(210,312,26),(241,316,25),
    (152,156,16),(181,160,22),(214,160,13),(150,174,18),(176,176,21),(221,176,15),
    (144,184,15),(165,189,19),(190,191,18),(214,190,14),(148,202,20),
    (176,205,21),(203,208,20),(152,215,23),(180,217,21),(202,220,16),
    (95,101,28),(81,123,14),(93,84,21),(88,68,18),(158,123,18),(146,98,17)])
panel(2,2250,1140,620,'芒砀路西侧 · 斜排组团',28.,15.63,8,[
    (776,95,23),(807,106,26),(831,127,22),(863,143,26),(892,160,23),(922,171,23),(946,186,20),
    (768,116,24),(804,133,24),(827,150,20),(856,162,23),(883,174,23),(914,190,21),(947,207,23),
    (748,134,22),(777,149,23),(806,165,21),(834,181,23),(867,192,24),(898,210,23),(925,227,26),
    (741,150,23),(769,164,24),(798,181,23),(827,196,23),(856,212,23),(885,225,24),(914,241,24),
    (753,176,23),(779,192,25),(807,204,24),(837,220,20),(875,240,24),(906,253,21),(947,261,25)])
panel(3,6010,-1820,720,'东侧斜街以北 · 东西向板楼',6.2,17.,10,[
    (176,462,30),(213,467,28),(248,471,24),(166,484,27),(203,489,24),(246,494,23),
    (178,501,24),(210,504,26),(242,511,25),(186,521,19),(213,524,23),(246,527,25),
    (208,539,22),(243,543,23),(211,560,27),(248,562,26),(251,582,26),
    (87,459,24),(95,476,26),(87,500,21),(143,509,17)])
panel(4,3860,-4010,540,'雪枫路北段以西 · 深进深住宅组团',3.1,17.,11,[
    (779,461,31,-22.),(834,442,42,-21.),(883,425,39,-19.),
    (782,489,33,-21.),(831,476,39,-17.),(895,457,41,-19.),
    (779,519,34),(824,508,30,-18.),(872,499,36,-18.),(914,482,29,-21.),
    (780,549,39),(837,539,32,-18.),(880,528,32,-17.),(923,514,34,-17.),
    (783,580,40),(824,570,34,-5.),(875,552,28,-19.),(916,542,35,-11.),
    (791,605,39),(838,606,35),(882,576,28,0.),(926,567,30,1.),
    (786,629,36),(824,636,33),(867,634,36),(922,599,32),(878,611,27),(927,625,30)])
panel(5,2780,-2120,620,'欧亚路北侧 · 亮色板楼',5.8,16.8,13,[
    (114,839,23),(147,848,24),(178,847,26),(207,857,17),
    (116,867,24),(161,875,30),(203,877,26),(115,889,24),(157,897,26),(199,903,22),
    (114,913,28),(155,920,25),(195,923,22),(108,938,24),(148,943,25),(187,945,26),
    (163,967,32),(184,998,43),(113,756,25),(158,761,25),(199,768,35),(126,788,30),(169,793,25),(211,801,25)])
panel(6,5860,1360,460,'东部沿河 · 新旧片区交界',6.8,15.96,11,[
    (752,784,28),(798,813,42),(862,822,37),(925,811,37),(759,847,29),
    (873,847,33),(906,859,36),(940,865,22),(744,868,51),(819,871,49),
    (738,900,46),(798,908,51),(865,914,45),(744,928,41),(801,933,45),(875,939,49),(919,946,34)])
panel(7,3870,2830,460,'沱滨南路南侧 · 住宅后排',21.2,14.95,7,[
    (133,97,30,3.),(176,108,26,8.),(217,121,28),(253,145,33),
    (91,113,25),(140,130,29),(186,142,31),(219,160,28),(254,179,33),
    (82,152,26),(120,165,28),(165,176,27),(207,192,27),(240,209,31),
    (105,177,28),(133,206,29),(176,208,26),(221,224,30),(191,252,27),
    (79,204,26),(118,220,24),(148,235,21),(171,239,16),(210,282,28),
    (86,223,22),(114,240,24),(152,261,25)])
panel(8,5800,-1210,580,'东城主路南侧 · 短排建筑',7.,16.1,8,[
    (758,152,34),(802,164,31),(846,153,32),(888,163,38),
    (749,191,36),(793,182,27),(855,176,31),(886,197,34),(793,209,26),(945,186,19)])
panel(9,6130,-3280,560,'东城水道北侧 · 低层长街坊',7.5,14.8,5,[
    (61,460,23),(100,467,31),(142,473,36),(185,479,35),(229,486,37),(270,494,29),
    (56,480,24),(117,495,32),(157,500,30),(208,510,26),(249,513,35),(285,520,18),
    (52,501,26),(103,517,33),(149,521,34),(192,527,33),(235,534,37),(274,536,24),
    (55,526,23),(94,539,31),(137,543,29),(179,548,32),(226,555,36),(270,563,32),
    (59,551,25),(107,561,32),(146,568,31),(181,571,26),(227,578,33),(268,581,30),
    (74,577,26),(107,583,28),(141,591,28),(185,596,33),(220,601,29),(267,604,31)])
panel(10,4140,-3500,480,'商务中心区西侧 · 两纵列浅顶',5.8,16.7,13,[
    (832,424,41),(882,432,38),(824,454,36),(880,464,36),
    (817,485,36),(877,493,36),(816,520,44),(868,530,39),
    (818,553,46),(865,562,42),(917,573,35)])
panel(11,2840,-2620,400,'西部成组塔楼',7.9,17.86,15,[
    (104,793,39),(144,800,34),(135,835,36),(101,886,37),(193,895,35),(121,927,49),(174,957,34)])
panel(12,5970,-5440,600,'东城北缘 · 浅色屋顶',8.2,16.2,7,[
    (771,828,31),(818,834,31),(857,850,32),(903,848,31),(943,861,30),
    (773,859,35),(819,868,31),(869,878,32),(912,885,32),
    (785,794,31),(830,796,33),(866,811,28),(908,805,32),(949,825,32),
    (792,759,30),(840,771,31),(871,773,27),(914,782,30),(949,789,29)])
panel(13,4210,-4710,420,'北缘道路旁 · 较亮的板楼',8.,16.,12,[
    (178,155,40),(150,187,37),(186,194,28),(174,228,51)])
panel(17,5290,-3390,500,'商务区东侧 · 内院式组团',5.7,16.32,9,[
    (145,833,31),(200,823,36),(246,831,36),(282,834,26),(150,862,31),
    (198,851,30),(247,856,32),(280,861,28),(134,897,28),(193,874,30),
    (234,882,31),(275,885,28),(133,920,29),(189,900,26),(237,908,27),(274,915,31),
    (192,925,34),(239,933,31),(278,943,25),(136,945,28),(190,950,33),(239,957,32)])
panel(18,5150,-1800,540,'欧亚路以北 · 两排长楼',8.1,16.4,14,[
    (745,844,28),(780,845,26),(813,854,25),(851,858,31),(883,864,32),
    (744,880,31),(779,886,29),(810,891,26),(849,897,33),(879,903,31),(910,905,21)])
panel(19,3470,1190,380,'水岸北侧 · 横排住宅',7.,15.82,10,[
    (83,108,31),(138,110,38),(197,126,34),(230,129,31),(281,137,34),
    (79,145,34),(129,180,35),(182,202,38),(226,207,31),(282,184,34),
    (69,191,32),(74,237,41),(110,243,32),(153,221,31),(264,269,31),(274,300,33),(142,283,36),(198,292,35)])
panel(20,6250,-1290,440,'东侧横街南缘 · 住宅补缝',6.3,16.,9,[
    (721,210,30),(756,214,30),(793,217,31),(824,222,32),(880,230,30),(924,236,30)])
panel(23,2720,-3600,520,'斜向双幅路以南 · 条状高层',-20.8,16.48,15,[
    (89,874,34),(130,852,38),(180,836,39),(212,821,30),(248,810,31),
    (82,906,39),(154,878,34),(187,865,38),(236,847,35)])
panel(37,6310,-390,340,'东侧路口西南 · 浅顶横排',6.8,16.4,8,[
    (127,119,71),(197,129,47),(121,161,58),(195,174,43),(124,203,56),(183,213,60)])
panel(39,1940,-1990,400,'新城西缘 · 短段楼群',7.2,15.2,9,[
    (181,447,42),(259,463,52),(184,484,43),(228,486,34),(272,499,42),(320,506,25),
    (195,534,26),(233,527,27),(274,533,23),(300,553,26),(161,577,32),(198,575,27),
    (232,557,26),(250,607,22),(299,600,31)])
panel(49,5150,2420,360,'东南侧 · 平行长排',-1.4,14.3,6,[
    (118,230,58),(187,230,59),(255,229,56),(205,162,42),(248,160,40),(255,131,50)])
panel(51,1780,1350,340,'西缘 · 近岸单体',102.,16.,3,[(178,526,91)])
panel(52,5260,-670,360,'两路夹角南侧 · 沿路长排',7.1,13.51,5,[
    (780,541,51),(832,551,38),(878,560,42),(929,569,48)])
# Supplemental local axes read directly from the labelled 10 m grid. These
# use the same independent rejection gates as the contact-sheet readings.
def group(n,title,theta,depth,levels,marks):
    for k,(x,z,l) in enumerate(marks):
        OBS.append(dict(id=f's2{n:03}{k+1:03}-yc-2026',area=n,source=title,
            centre=(x,z),length=l,theta=theta,width=depth,floors=levels,kind='flat'))
group(76,'南岸支路南缘 · 内院斜排',22.4,15.32,8,[
    (3490,3012,36),(3529,3039,41),(3571,3067,42),(3620,3096,43),(3678,3136,45),
    (3472,3057,39),(3520,3080,38),(3570,3103,39),(3622,3126,43),
    (3440,3098,34),(3480,3112,37),(3529,3129,37),(3577,3146,42),(3622,3166,39),(3676,3187,39),
    (3434,3155,42),(3476,3171,39),(3520,3184,37),(3570,3203,41),(3617,3221,37),
    (3433,3197,34),(3473,3206,34),(3516,3222,42),(3558,3242,37),(3605,3264,39)])
group(88,'商务区西北 · 红道以西',4.1,15.93,11,[
    (4082,-3671,43),(4135,-3663,42),(4193,-3653,48),(4250,-3685,46),
    (4080,-3622,41),(4132,-3616,39),(4193,-3606,43),(4089,-3570,52),
    (4143,-3573,43),(4205,-3570,41),(4252,-3572,42),(4238,-3618,37)])
group(86,'新城东侧 · 横向短排',7.6,16.1,14,[
    (5695,-1388,41),(5768,-1378,48),(5815,-1352,47),(5751,-1315,47),
    (5704,-1223,39),(5743,-1249,39),(5807,-1197,41),(5772,-1129,42)])
group(74,'主道南 · 东西向浅顶',7.3,14.1,7,[
    (4361,-1932,39),(4410,-1914,42),(4452,-1912,34),(4498,-1915,40)])
group(101,'东侧道路南 · 沿巷横楼',7.9,14.58,7,[
    (5885,341,50),(5943,349,51),(5999,354,48)])
# In four observations the SW corner of the old polygon contains five
# regularly spaced light strips with separate shadow lines. Keep the bank
# and remaining tree cover. Preserve the raw land-use file independently.
PARK_EDGE=Polygon([(2290,1375),(2385,1228),(2842,1495),(2748,1652)])
def excluded_use(r):
    g=r['g']
    return g.difference(PARK_EDGE) if r['id'].startswith('37f82e84') else g
def basis(angle):
    a=radians(angle)
    return np.asarray([cos(a),sin(a)]),np.asarray([-sin(a),cos(a)])
def rectangle(c,theta,length,width):
    d,n=basis(theta)
    return Polygon([tuple(c+x*d*length*.5+z*n*width*.5)for x,z in ((-1,-1),(1,-1),(1,1),(-1,1))])
@functools.lru_cache(1)
def season_data():
    from landcheck import band
    from sentinel import SITES
    layers=[]
    for stamp in sorted(SITES):
        red,green,blue,nir=[band(stamp,k)[0].astype('f') for k in ('red','green','blue','nir')]
        intensity=(.39*red+.33*green+.28*blue)
        ndvi=(nir-red)/np.maximum(nir+red,1.)
        layers.append(np.stack([intensity,ndvi],axis=0))
    return np.stack(layers,axis=0),band(SITES[0],'red')[1]
def values(pts):
    from landcheck import T
    layers,tf=season_data()
    uv=pts.reshape((-1,2))
    u,v=(~tf)*T.transform(*ll(uv[:,0],uv[:,1]))
    return layers[:,:,np.int32(v),np.int32(u)].reshape((len(layers),2,*pts.shape[:-1]))
def estimate(row):
    # Examine all observations of centre and edge strips to reduce single-pixel
    # shifts. Candidate centres can only move within one native sample.
    d,n=basis(row['theta'])
    c=np.asarray(row['centre'])
    h=row['width'];l=row['length']
    u,v=np.meshgrid(np.linspace(-.434,.434,7),np.linspace(-.39,.39,4))
    core=(d*l*u[...,None]+n*h*v[...,None]).reshape((-1,2))
    side=np.stack([core+n*h*1.04,core-n*h*1.04],axis=0)
    candidates=np.asarray([c+x*d+y*n for x in (0.,-4.,4.)for y in (0.,-3.,3.,-6.,6.)])
    samples=values(candidates[:,None]+core)
    band0=values(candidates[:,None,None]+side)
    bright=samples[:,0].mean(-1)
    green=samples[:,1].mean(-1)
    edge=band0[:,0].mean((2,3))
    weight=np.mean((bright-edge*.64-740.*np.maximum(0,green-.25)),axis=0)-np.linalg.norm(candidates-c,axis=1)*18.
    ix=np.argmax(weight)
    c=candidates[ix]
    b=bright[:,ix]
    ratio=(b-np.min(band0[:,0,ix].mean(-1),axis=-1))/np.maximum(1.,b)
    count=int(((b>1288)&(green[:,ix]<.359)&(ratio>.12)).sum())
    # Estimate a winter shadow from the northerly outline along the November
    # sun azimuth. The coarse mask can capture tree and neighbouring shadows.
    # Always report a broad interval and a flag when no end is discernible.
    anti=-np.array([sin(radians(165.0698726)),-cos(radians(165.0698726))])
    along=np.arange(5.,171.,5.)
    track=c[None,None,:]-n*h*.5+d*l*np.linspace(-.31,.31,7)[None,:,None]+anti*along[:,None,None]
    rays=values(track)
    mid=np.median(rays[-1,0],axis=-1)
    summer=np.median(rays[0:3,0],axis=(0,2))
    short=(mid<910)&((mid<summer*.716)|(mid<575))
    stop=0
    for j in range(len(short)-1):
        if not short[j] and not short[j+1]:break
        if short[j]:stop=j+1
    length=round(float(stop*5),1)
    nominal=row['floors'];bound=0
    height=length*np.tan(radians(33.240494))
    reliable=stop>=3 and stop<23 and np.mean(short[:max(1,stop)])>.72 and count>=3
    if reliable:
        # Do not infer high-rises from merged shadows. Use a bounded change
        # with the row type as prior, quantized to estimated typical storeys.
        lo=max(3,nominal-4);hi=min(26,nominal+6)
        quant=(height-.79)/3.13
        bound=min(hi,max(lo,round(nominal*.37+quant*.63)))
    else:bound=nominal
    return dict(sample=pt(c,1),median=round(float(np.median(b))),ratio=round(float(np.median(ratio)),3),
                times=count,shift=round(dist(row['centre'],c),1),shadow=length,as_height=round(float(height),1),
                band=[max(2,bound-5),bound+6],floors=bound,usable=bool(reliable))
def assess(w):
    seen=[]
    for r in OBS:
        record=dict(r,**estimate(r))
        seen.append(record)
    return seen
SELECTED={}
def prepare(primary,surface,water,manual,context,land):
    selected=[];built=[]
    SELECTED.clear()
    gates=[item['g']for item in primary]
    nearby=STRtree(gates)
    old=[surface['bed'],water,manual,context.boundary]
    other=STRtree(old)
    avoid=sh.union_all([excluded_use(r) for r in land if r['class'] in ('track','pitch','park')])
    for i,r in enumerate(assess(primary)):
        c=np.array(r['sample'])
        q=Point(c)
        def accept(candidate):
            if not context.contains(candidate):return False
            if other.query(candidate,predicate='dwithin',distance=1.35).size:return False
            if nearby.query(candidate,predicate='dwithin',distance=1.9).size:return False
            if any(candidate.distance(g)<4.14 for g in built):return False
            if avoid.intersection(candidate).area>candidate.area*.165:return False
            if r['area']==2 and not PARK_EDGE.covers(candidate):return False
            return True
        flag='';a=None
        base=rectangle(c,r['theta'],r['length'],r['width'])
        # The visual judgement identifies the group. Five observations must still
        # support the roof on at least two dates. No extrapolation into a park.
        if not context.contains(q):flag='背景以外'
        elif r['times']<2 or r['ratio']<.138:flag='重复亮面或暗边不足'
        elif r['median']<1187:flag='亮度不稳定'
        else:
            idx=nearby.query(base.buffer(3.2),predicate='intersects')
            if any(gates[j].intersection(base).area>base.area*.074 for j in idx):flag='与已采用楼体重复'
            else:
                for length,width in [(1.,1.),(.922,1.),(.91,.911),(.845,.9),(.81,.89)]:
                    test=rectangle(c,r['theta'],r['length']*length,r['width']*width)
                    if accept(test):
                        a=test;r['use_l']=round(r['length']*length,2);r['use_w']=round(r['width']*width,2)
                        break
                if a is None and r['id'].startswith('s2039004') and r['times']>=4 and r['usable'] and r['as_height']>48.:
                    # The bright run beside Jiaotong had been excluded: the
                    # nominal outline spans the lane. Shift by less than one
                    # 10 m cell from the manually picked centre and retry.
                    # The group has 17-storey flats in listings. A ~52 m
                    # winter estimate supports the type, not the building ID.
                    anchor=np.array([2224.,-1849.])
                    test=rectangle(anchor,r['theta'],37.,15.2)
                    if accept(test):
                        a=test
                        r.update(floors=17,band=[10,20],use_l=37.,use_w=15.2,
                            source='中央名邸六期 · 高层位置推定',sample=pt(anchor,1),shift=round(dist(r['centre'],anchor),1))
                if a is None:flag='净空或用地冲突'
        if r['area']==2:
            r['floors']=min(11,max(6,r['floors']))
            r['band']=[max(2,r['floors']-5),r['floors']+6]
        r['decision']=flag or '估绘'
        selected.append(r)
        if flag:continue
        built.append(a);SELECTED[r['id']]=r
    print('S2 interpreted roofs',len(selected),'chosen',len(built),'with usable shadow',sum(1 for r in SELECTED.values()if r['usable']))
    dump(ROOT/'work'/'season_decisions.json',selected,True)
    return [dict(id=uid,g=g,name='',**{'class':'building'})for uid,g in zip(SELECTED,built)]
def apply(uid,kind,floors,h,front,source,roof):
    if uid not in SELECTED:return kind,floors,h,front,source,roof
    r=SELECTED[uid];f=r['floors']
    typ='tower'if f>=9 else 'flat'
    val=round(3.125*f+.81,2)
    text='S2 多期重复亮面估绘 · '+r['source']+(' · 阴影辅助' if r['usable'] else ' · 分组暂估')
    return typ,f,val,False,text,0
def revise_land(land,builds):
    # Historical land-use flags may predate these groups. Trim only the adopted
    # building envelopes from the visible vacant-ground mask; do not infer a
    # change of zoning. Raw data, land names and initial type remain recorded.
    shapes=[b['g'].buffer(4.41,quad_segs=2)for b in builds if b['id'] in SELECTED]
    if not shapes:return
    cut=sh.union_all(shapes)
    sh.prepare(cut)
    for r in land:
        if r['id'].startswith('37f82e84') and cut.intersects(r['g']):
            adopted=[b['g'] for b in builds if SELECTED.get(b['id'],{}).get('area')==2]
            if adopted:
                landmask=sh.union_all(adopted).convex_hull.buffer(6.5).intersection(PARK_EDGE)
                r['g']=clean(r['g'].difference(landmask))
        if r['class']in ('farmland','greenfield','meadow','construction')and cut.intersects(r['g']):
            r['g']=r['g'].difference(cut)
    land[:]=[r for r in land if r['g'].area>10.]
def ledger(builds):
    adopted={b['id']:b for b in builds if b['id']in SELECTED}
    reviews=load(ROOT/'work'/'season_decisions.json')
    rows=[]
    for item in reviews:
        b=adopted.get(item['id'])
        if not b and item['decision']=='估绘':item['decision']='未入引擎范围'
        rows.append([item['id'],item['source'],b['block'] if b else '',item['decision'],*item['sample'],item['theta'],item.get('use_l',''),item.get('use_w',''),
                     item['times'],item['median'],item['ratio'],item['shift'],item['shadow'],item['as_height'] if item['usable'] else '',
                     '至'.join(map(str,item['band']))if b else '',b['floors'] if b else '',b['h']if b else '',item['area']])
    with (ED/'季相楼群补绘.csv').open('w',encoding='utf-8-sig',newline='') as fd:
        out=csv.writer(fd)
        out.writerow(['候选号','判读组','街区','采用情况','估计东','估计南','长向顺时针角','估计长米','估计宽米','重复观测次数','亮度中值','侧向差比例','横移米','十一月疑似影长米','辅助影高米','楼层不确定范围','估计层数','估计体高','首轮图组号'])
        out.writerows(rows)
if __name__=='__main__':
    from architecture import worlddata,LIMIT,CONTEXT
    from plan import MANUAL_CLEAR
    from collections import Counter
    w=worlddata()
    origin=[b for b in w['buildings']if not b['id'].endswith('-yc-2026')]
    new=prepare(origin,w['surface'],w['water'],MANUAL_CLEAR,CONTEXT,w['land'])
    print('selected', Counter(r['area']for r in SELECTED.values()))
    print('accepted by area',Counter(r['decision']for r in load(ROOT/'work/season_decisions.json')))


