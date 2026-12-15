"""Street geometry and public place catalogue for the second edition.
This archive is independent of the original numbered travel book. All authored
entrances use the collision and road masks that feed the game, not screen pins."""
from streetfront import *
from avenue_plan import D,SCHOOL,LAKE
from campus_scene import campus,education_wing
import campus_yard
import gate_details
import commerce,night_plaza,transport_hall,central_station
from compound_scene import block as housing,lake_gate,HOMES
from retail_scene import elevation,plazas
from shapely.strtree import STRtree
from streets import point_line,dirat
from collections import defaultdict,Counter
import math
SITES=[
    # name / fronting road ID / anchor on the parcel / display group / synonyms
    ('永城市人民医院',697,(3752,-1418),'医疗','新城人民医院 市医院 欧亚路'),
    ('永城市第三高级中学',2539,(6083,-2313),'学校','永城三高 第三高中 文化路555号'),
    ('永城市外国语学校',2539,(6056,-2166),'学校','外国语高级中学 文化北路100号'),
    ('小龙人中学',1939,(6106,-3008),'学校','小龙人 文化北路'),
    ('永城市第四初级中学',2114,(5557,-3672),'学校','四中 第四初中 中原北路'),
    ('永城市第六小学',807,(2198,22),'学校','永城六小 秋实路289号'),
    ('永城市第十七小学',2398,(4667,2887),'学校','十七小 沱滨南路 广州路'),
    ('永城市第三幼儿园',2358,(4402,2907),'学校','三幼'),
    ('永城市中医院',2366,(4240,3597),'医疗','中医院 杭州路'),
    ('芙蓉里',601,(3390,964),'住宅','光明大酒店'),
    ('蓝色港湾',454,(1621,1037),'住宅','蓝色港湾'),
    ('双湖湾',2359,(4419,3333),'住宅','双湖大道'),
    ('龙城御园',2360,(4269,2663),'住宅','沱滨南路'),
    ('滨湖桃源',2405,(5132,2643),'住宅','沱滨南路'),
    ('河南卢师傅食品有限公司',515,(2751,3208),'产业','卢师傅 苏州路')]
def look(dx,dz):return round(math.degrees(math.atan2(dx,-dz))%360,2)
def register(entries,name,category,p,angle,desc,keys='',rank=1,short='',radius=65.):
    entry=dict(name=name,cat=category,p=pt(p),yaw=angle,desc=desc,keys=keys,rank=rank,radius=radius)
    if short:entry['short']=short
    entries.append(entry)
def marker(o,name,cat,style,sideboard=False):
    # The names are constant in Chinese. Colours belong to the respective
    # group. Entrances vary in structure, scale and roof line.
    kindergarten='幼儿' in name
    school=cat=='学校'
    health=cat=='医疗'
    residential=cat=='住宅'
    if health:main,edge,ink='eeeae0','64847f','b02b2c'
    elif school:main,edge,ink=('e7c893','61897b','794832') if kindergarten else ('993b2e','d8c9b5','f7dfac')
    elif residential:main,edge,ink={'蓝色港湾':('3e596c','bdc1bd','ece1c7'),'芙蓉里':('725147','ceb58e','f0d3af'),
        '幸福里三期':('303637','d3cbb9','f7edcf'),'滨湖桃源':('555652','b6ac9a','d6b685'),
        '龙城御园':('584337','be9f70','f4d69b'),'双湖湾':('6d655b','d1c5ad','fff3db')}.get(name,('68554a','b99872','f2d5a5'))
    else:main,edge,ink='4b5354','c4c2bc','f2eada'
    if residential and name in HOMES:
        base,trim,stone,_,_,_=HOMES[name]
        main,edge,ink=trim,stone,'fff1c8'
    w=min(15.41,4.44+len(name)*1.2)
    if sideboard:
        o.block(0,1.687,0,w,3.28,.656,main)
        o.block(0,.272,0,w+.61,.504,.987,edge)
        o.block(0,3.388,.007,w+.382,.195,.854,edge)
        words(o,name,0,1.978,.357,w*.921,min(1.33,w/len(name)),ink,.94,1 if residential else 0)
        o.coll_box(0,0,w,.646,3.442)
        return
    if gate_details.build(o,name,cat,main,edge,ink):return
    cap=5.644 if not kindergarten else 4.55
    width=19.26 if health else (17.646 if not kindergarten else 14.15)
    half=width*.5
    for s in (-1,1):
        x=s*(half-.767)
        o.block(x,cap*.488,0.,1.442,cap,2.257,edge)
        o.block(x,cap*.484,1.17,1.011,cap-.461,.137,main,STEEL)
        o.block(x,.361,0,1.888,.673,2.612,main)
        o.block(x,cap-.612,1.231,1.289,.132,.16,'ecd7aa',LIT)
        o.coll_box(x,0.,1.48,2.31,cap+.179)
        if residential:
            for j in range(4):o.block(x+(j-1.5)*.203,cap*.476,1.32,.046,cap-.959,.065,edge,STEEL,b=o.f)
        if not health and not kindergarten:shutter(o,s*(half-2.64),.198,1.774,True)
    o.block(0,cap,.0,width+.47,1.131,2.802,main)
    o.block(0,cap+.614,.0,width+1.492,.255,3.152,edge)
    o.block(0,cap-.542,.0,width+.88,.179,2.94,edge)
    words(o,name,0.,cap,1.438,min(width-.45,len(name)*1.43),1.017,ink,.86,1 if residential else 0)
    if residential:
        if style%2:solid_roof(o,cap+.858,0,width+1.36,3.83,'495157',1.012)
        else:
            for y in (cap+.77,cap+.986):o.block(0.,y,-.126,width+2.451,.095,3.261,main,STEEL)
    if kindergarten:
        for i in range(10):
            x=width*((i+.5)/10.-.5)
            y=cap+1.535+.491*math.cos(x*.475)
            o.m.sphere(o.at(x,y-.677,0),.859,.899,.723,['bb6f50','d4a33f','4f8b87'][i%3],sides=10,rings=5)
    if health:
        for x in (-half+1.84,half-1.84):
            o.block(x,cap+.02,1.434,.39,.43,.048,'a73835',LIT)
            o.block(x,cap+.02,1.472,.277,.068,.052,'f8eee2',LIT)
            o.block(x,cap+.02,1.472,.067,.277,.05,'f8eee2',LIT)
    o.light(0,cap-.964,.72,1)
    paving(o,0,.0,width+.36,4.37,'b7b3ab')
def gate_plans(w):
    plans=[]
    reserved=[]
    groups={r['name']:r['g'] for r in w['land'] if r['name']}
    structures=STRtree([b['g'] for b in w['buildings']])
    road=w['surface']['asphalt'];water=w['water'];sh.prepare(road);sh.prepare(water)
    for name,num,ref,cat,aliases in SITES+w['site_series']:
        area=groups[name];g=next(r for r in w['roads'] if r['num']==num)
        line0=g['g']
        at=line0.project(Point(ref))
        candidates=[]
        for j in range(-25,26):
            t=min(max(at+j*3.,.51),line0.length-.51)
            v=point_line(line0,t);dire=dirat(line0,t)
            side=right(dire)
            if Point(shift(v,side,3.)).distance(area.centroid)>Point(v).distance(area.centroid):side=rev(side)
            off0=Point(v).distance(area)
            for sep in dict.fromkeys([max(off0+1.,g['w']*.5+5.2),g['w']*.5+13.33,g['w']*.5+6.5,g['w']*.5+3.36]):
                p=shift(v,side,sep);normal=rev(side)
                # Project the public approach back to the kerb. Reject a gate
                # hidden by a street building, even if the site centroid is
                # much closer to the opposite end of the parcel.
                land=shift(v,side,g['w']*.5+1.31)
                view=LineString([land,p]).buffer(.85,quad_segs=2)
                if water.intersects(view) or structures.query(view,predicate='intersects').size:continue
                if Point(p).distance(area)>max(42.,off0):continue
                for slim in (False,True):
                    size=min(15.8,4.73+len(name)*1.2) if slim else 21.6
                    hull=box2(p,normal,size,1.84 if slim else 4.63)
                    if road.intersects(hull) or structures.query(hull,predicate='intersects').size or water.intersects(hull):continue
                    gap=Point(p).distance(area)
                    if any(r.intersects(hull) for r in reserved):continue
                    cost=3.13*gap+abs(j)*3+16*int(slim)+max(0,sep-23.)*1.04+max(0.,11.-sep)*2.
                    if not slim:
                        exit0=box2(shift(p,side,4.3),normal,4.22,7.)
                        if structures.query(exit0,predicate='intersects').size:cost+=34
                    candidates.append((cost,p,normal,land,slim,hull))
        if not candidates:
            print('missing entrance',name)
            continue
        _,p,d,land,slim,hull=min(candidates,key=lambda q:q[0])
        reserved.append(hull.buffer(1.4,quad_segs=2))
        if math.dist(p,land)<8. and name!='永城职业学院':
            for offset in [9.88,-9.88,6.8,-6.8]:
                q=off(land,d,offset)
                if road.intersects(Point(q).buffer(.39)) or water.covers(Point(q)):continue
                sight=LineString([q,p]).buffer(.58,quad_segs=2)
                if structures.query(sight,predicate='intersects').size or water.intersects(sight):continue
                land=q
                break
        # A gate pillar can hide the entire sign from a side view. Prefer
        # the facing footway on narrow streets if the view stays clear.
        sep=Point(p).distance(line0)
        if math.dist(p,land)>29. and sep>g['w']*.5+25.4:land=shift(p,d,24.5)
        if not g['one'] and (sep-g['w']*.5<8.7 or name=='永城职业学院'):
            for lateral in (-1.5,1.5,0.,4.,-4.,-7.,7.):
                q=off(p,d,lateral,sep+g['w']*.5+min(2.26,g['side']*.64+.082))
                sight=LineString([q,p]).buffer(.71,quad_segs=2)
                cam=LineString([q,shift(q,d,4.12)]).buffer(.365,quad_segs=2)
                if road.intersects(Point(q).buffer(.41)) or water.intersects(cam) or water.intersects(sight):continue
                if structures.query(sight,predicate='intersects').size or structures.query(cam,predicate='intersects').size:continue
                land=q
                break
        if name in ('金博大公馆','信友天润府','农业嘉苑'):
            land=off(land,d,4.623 if name!='农业嘉苑' else 1.02)
        plans.append((name,num,ref,cat,aliases,p,d,land,slim))
    assert len(plans)==len(SITES)+len(w['site_series']),'an address needs a custom approach'
    return plans

def add_gates(bake,w,entries):
    roads={r['num']:r for r in w['roads']}
    footprints=STRtree([b['g'] for b in w['buildings']])
    reserved={row[0]:box2(row[5],row[6],19.9,4.1) for row in w['gate_plans']}
    used=[]
    for name,num,ref,cat,aliases,p,d,land,slim in w['gate_plans']:
        g=roads[num]
        o=Place(bake,p,d,0)
        marker(o,name,cat,stable_seed(name),slim)
        # Continue the threshold to the kerb over grass. Only add broad
        # paving if there is clearance across its full width.
        depth=Point(p).distance(g['g'])-g['w']*.5
        if not slim:
            avoid=used+[v for k,v in reserved.items() if k!=name and v.distance(Point(p))<41.]
            count=len(avoid)
            gate_details.flanks(o,w,footprints,name,cat,depth,avoid)
            used.extend(avoid[count:])
        if not slim and 5.3<depth<85.:
            for width in (10.88,7.3,3.54):
                ground=box2(o.pt(.0,depth*.5),d,width,depth-.38)
                if w['water'].intersects(ground) or footprints.query(ground,predicate='intersects').size:continue
                paving(o,.0,depth*.5,width,depth-.36,'adaaa2',.155)
                for x in [-.42,.42]:o.slab(x*width,.16,depth*.5,.194,depth-.51,'86847d')
                break
        desc={'商业':'临街商场入口','学校':'临街校门与教学区','医疗':'医院临街入口','住宅':'小区沿街入口','产业':'厂区外立面','政务':'公共建筑外景'}[cat]
        if g['name']:desc=g['name']+' · '+desc
        if (name,num,ref,cat,aliases) in w['site_series']:desc+='，沿街位置为估测。'
        short={'永城市第四小学':'永城四小','永城市城关镇南关小学':'南关小学','永城宏达东方名郡':'宏达东方名郡','七小教育集团建设路校区':'七小 · 建设路','永城市第七小学':'永城七小','永城市第三小学':'永城三小','永城市第二小学':'永城二小','永城市第五初级中学':'永城五中','永城市第四初级中学':'永城四中','永城市第三高级中学':'永城三高','永城市第六小学':'永城六小','永城市第一小学':'永城一小','永城市第五小学':'永城五小','永城市第十小学':'永城十小','永城市第三初级中学':'永城三中','永城市第十三小学':'永城十三小'}.get(name,name.replace('永城市',''))
        register(entries,name,cat,land,look(p[0]-land[0],p[1]-land[1])-8.1,desc,aliases,1 if cat!='产业' else 0,short)
        if name=='永城市初中西校区':
            entries[-1]['yaw']+=15.71
        dh=math.dist(p,land)
        entries[-1]['gate']=pt(p)
        entries[-1]['approximate']=True
        entries[-1]['tilt']=round(-min(.332,max(.02,math.atan2((1.885 if slim else 5.34)-1.6,dh+4.)*.729)),4)
        bake.meta['place_board'].append([name,*pt(p),*pt(d,4),slim])
    o=Place(bake,(3017.51,-1559.63),D,0)
    marker(o,'幸福里三期','住宅',2)
    for sd in [-1,1]:
        handrail(o,sd*21.,.0,22.9,2.,.0,'bdb3a1')
        o.block(sd*16.,1.113,1.675,11.448,2.039,.723,'574c40')
        o.coll_box(sd*16.,1.675,11.45,.72,2.141)
        garden(o,sd*18.23,4.12,15.02,2.36,2,'7c8e4f',flowers=True)
    words(o,'幸福里',-16.0,1.187,2.096,7.14,1.36,'f4cc88',.85,1)
    paving(o,0.,8.,19.5,17.95,'b2afa3')
    pedbridge(o,0.,14.198,13.63,18.326)
    paving(o,0.,30.22,15.43,14.42,'bcb6ad')
def roadside(o,title,sec,dir=0.,long0=False):
    y=.15
    o.block(.0,y+1.415,0,.116,2.831,.116,'7e8887',STEEL,b=o.f)
    o.block(.0,y+.244,0,.3,.487,.292,'868583',STEEL,b=o.f)
    o.bake.coll(o.p,.122,3.581)
    w=3.31 if long0 else 2.768
    o.block(0,y+2.921,0.,w,.886,.098,'eceeea',STEEL,b=o.f)
    o.block(0,y+2.921,.057,w-.073,.797,.051,'205a81',STEEL,b=o.f)
    words(o,title,0,y+3.05,.094,w-.227,.431,'fffcf3',.69)
    words(o,sec,0,y+2.687,.094,w-.527,.192,'e1eedf',.61,2)
    o.block(0,y+2.94,-.065,w-.09,.726,.032,'7c898e',STEEL,b=o.f)
def stop(o,s):
    # Narrow glass-fronted bus shelter and separate route flag.
    for x in [-3.167,-.993,1.183,3.367]:
        o.block(x,1.682,-.119,.128,3.161,.126,'536267',STEEL,b=o.f)
        o.bake.coll(o.pt(x,-.119),.098,3.17)
    o.block(.1,3.301,.743,7.468,.235,2.152,'48565a',STEEL)
    o.block(.1,3.474,.738,7.547,.133,2.276,'9ba6a7',STEEL)
    o.block(.1,3.187,1.796,7.064,.049,.074,'f9e6b2',LIT,b=o.f)
    for x in [-2.08,.09,2.27]:
        o.block(x,1.71,-.126,2.063,2.215,.079,'3c5054',GLASS,b=o.f)
        o.block(x,2.835,-.126,2.134,.088,.156,'5f6b68',STEEL,b=o.f)
    o.bake.wall(o.pt(-3.14,-.12),o.pt(3.29,-.12),2.936)
    panel(o,s,.06,2.609,.021,4.85,.65,'295350','fcf5c9')
    o.board(172,2.23,1.662,.014,1.966,.641,1,.821)
    o.block(-.876,.622,.47,4.151,.083,.419,'936e4e',(7.,0.),b=o.f)
    for x in (-2.686,.913):o.block(x,.349,.471,.069,.527,.333,'464e4c',STEEL,b=o.f)
    o.bake.wall(o.pt(-2.936,.42),o.pt(1.24,.42),.645)
    o.light(0.,2.988,1.297,1)
def avenue(bake,w):
    roads={r['num']:r for r in w['roads']}
    for name,num,t,side in [('永城体育馆',852,642.,-1),('观湖壹号',766,319.,1),('永城一高',734,108.,1),('金博大广场',2301,103.,1),('先帅新天地',2342,141.,1),('永城职业学院',9300,232.,1),('城市之星',2253,171.,1)]:
        r=roads[num];a=r['g'];t=min(t,a.length-11.)
        d=dirat(a,t);n=right(d) if side>0 else left(d)
        v=point_line(a,t);p=shift(v,n,r['w']*.5+2.313)
        if w['surface']['asphalt'].intersects(box2(p,n,7.7,2.23)) or w['water'].intersects(Point(p)):continue
        stop(Place(bake,p,rev(n),6),name)
    labels=[
        (434,25,'秋实路','QIUSHI LU'),(816,31,'秋实路','QIUSHI LU'),(808,30,'欧亚路','OUYA LU'),
        (766,29,'交通路','JIAOTONG LU'),(850,36,'欧亚路','OUYA LU'),
        (851,27,'牡丹路','MUDAN LU'),(741,27,'牡丹路','MUDAN LU'),(773,25,'欧亚路','OUYA LU'),
        (735,28,'芒砀路','MANGDANG LU'),(691,33,'芒砀路','MANGDANG LU'),(726,28,'欧亚路','OUYA LU'),
        (736,23,'欧亚路','OUYA LU'),(740,29,'博学路','BOXUE LU'),
        (2287,25,'建设路','JIANSHE LU'),(699,21,'民生路','MINSHENG LU'),
        (2289,27,'汉兴大道','HANXING DADAO'),(2286,20,'长寿西路','CHANGSHOU XILU'),
        (733,30,'博学路','BOXUE LU'),(724,28,'博学路','BOXUE LU'),
        (2218,21,'中原路','ZHONGYUAN LU'),(2187,26,'文昌街','WENCHANG JIE'),(2199,20,'铁南东路','TIENAN DONGLU'),
        (2505,24,'文化路','WENHUA LU'),(2160,27,'铁南东路','TIENAN DONGLU'),
        (9300,26,'文德街','WENDE JIE'),(2346,25,'沱滨东路','TUOBIN DONGLU'),
        (2253,28,'团结西路','TUANJIE XILU'),(2119,34,'汉韵东路','HANYUN DONGLU'),
        (2053,34,'中原北路','ZHONGYUAN BEILU'),(2047,28,'雪枫北路','XUEFENG BEILU'),
        (2121,27,'雨亭北路','YUTING BEILU'),(2127,24,'团结东路','TUANJIE DONGLU'),(2254,41,'中原北路','ZHONGYUAN BEILU'),
        (2295,38,'雪枫路','XUEFENG LU'),(2274,27,'欧亚路','OUYA LU'),(2120,31,'中原北路','ZHONGYUAN BEILU')]
    for num,back,s,py in labels:
        r=roads[num];g=r['g'];t=max(2.,g.length-back);q=point_line(g,t)
        d=dirat(g,t)
        if num==850:d=rev(d)
        p=shift(q,right(d),r['w']*.5+1.426)
        if w['surface']['asphalt'].covers(Point(p)) or w['water'].covers(Point(p)):continue
        roadside(Place(bake,p,rev(d),2),s,py)
    for p,angle,s,sub in [
        ((2281.48,-1600.96),(-.989,-.149),'体育馆入口','SPORTS CENTRE'),
        ((2242.12,-1633.55),(.989,.149),'中央名邸六期','ZHONGYANG MINGDI'),
        ((2436.8,-1920.73),(.03,.999),'程楼','CHENGLOU'),
        ((2429.81,-1603.89),(.989,.149),'观湖壹号','GUANHU'),
        ((3207.,-1483.32),(.99,.15),'永城一高','SENIOR HIGH'),
        ((5330.,-2766.),(-.15,.989),'星悦荟','CITY STAR')]:
        if w['surface']['asphalt'].covers(Point(p)):continue
        roadside(Place(bake,p,angle,2),s,sub,0.,True)
    # Aerial footage of Ouya shows a continuous layer of overhead conductors
    # above the tree crowns. Maintain the long spans without blocking turns.
    for num,side in [(816,1),(9319,1),(766,1),(741,1),(734,1),(691,1),(2301,1)]:
        r=roads[num];g=r['g'];count=round(g.length/47.)
        last=None
        for j in range(count):
            t=(j+.5)*g.length/count
            cn=point_line(g,t)
            n=right(dirat(g,t));q=shift(cn,n,9.432)
            if w['water'].contains(Point(q)) or w['surface']['asphalt'].contains(Point(q)):continue
            if (3261<q[0]<3305) or (2532<q[0]<2560):continue
            k=Place(bake,q,n,6)
            k.beam((0.,.032,0.),(0.,10.87,.0),.18,'999892',n=8,r2=.112)
            k.block(0,10.21,0.,.071,.121,2.877,'525857',STEEL,b=k.f)
            bake.coll(q,.179,8.2)
            for dx in [-1.229,-.51,.51,1.229]:
                k.beam((0.,10.21,dx),(0.,10.518,dx),.065,'d4d7cf',STEEL,k.f,n=6)
                if last:
                    a=last.at(0,10.49,dx);b=k.at(0,10.49,dx)
                    def curve(t):
                        x,y,z=mix(a,b,t)
                        return x,y-.64*4*t*(1.-t),z
                    for u in range(8):k.f.beam(curve(u/8),curve((u+1)/8),.0154,'272b2e',STEEL,4,cap=False)
            last=k
    # Parallel carriageways retain their pre-existing openings at junctions.
    # Set shrubs into the actual gap between the one-way ribbons.
    for first,second in [(816,851),(9319,851),(766,851),(741,740),(734,735),(2301,2295),(2252,2253)]:
        a=roads[first]['g'];b=roads[second]['g']
        count=round(a.length/3.247)
        for j in range(4,count-4):
            ratio=j/count
            u=a.interpolate(ratio,normalized=True)
            v=b.interpolate(b.project(u))
            dist=u.distance(v)
            q=mix(u.coords[0],v.coords[0],.5)
            if not 10.3<dist<26:continue
            if q[0]<2656 and any(abs(q[0]-x)<16.5 for x in (2260,2452,2547)):continue
            d=twod(u.coords[0],v.coords[0])
            o=Place(bake,q,d,6)
            width=min(2.24,dist-9.73)
            if width<.95 or w['surface']['asphalt'].intersects(box2(q,d,3.217,width)):continue
            o.block(0,.144,0,3.286,.339,width,'b9b4aa',b=o.f)
            o.slab(0,.322,0,3.283,max(.66,width-.17),'749046',3)
            o.prop('shrub',0,0,.306,.766+((j*3)%5)*.051,rank=6)
            if j%3==1:o.prop('flowers',.716,.27,.318,.72,rank=2)
            if j%6==2 and width>1.7:plant(o,0,.0,.786,.239,'poplar')
            o.bake.wall(o.pt(-1.618,0.),o.pt(1.618,0.),.625,'car')

def two_wheel_rank(o,x,z,count=6,height=.153):
    # Individual parked bikes with distinct origins. Both the runtime and the
    # front fork use the same axis. Leave the exit side open.
    for i in range(count):
        kind='moped' if i%3==1 else 'cycle'
        p=o.pt(x+(i-(count-1)*.5)*1.225,z)
        color=('c9d7d9','ab3a27','476875','182d46','d4b274','498384')[i%6]
        s=1. if kind=='cycle' else .973
        c=o.bake.cell(p,2)
        c.prop(kind,xyz(p,height),o.d,s,(*rgb(color)[:3],.397))
        o.bake.parked(p,o.d,1.671*s,.62*s,1.32,kind)
    w=count*1.225+.05
    for j in [-1.,1.]:o.block(x,height+.012,z+j*1.219,w,.013,.076,'eae4cf',b=o.f)
    for i in range(count+1):o.block(x+(i-count*.5)*1.225,height+.012,z,.061,.013,2.419,'eae4cf',b=o.f)

def catalogue(w,entries):
    locations=[
        ('永城市第一高级中学','学校',(3283.387,-1490.62),8.56,'欧亚路北侧，芒砀路西。沿石桥直行可到校门。','永城一高 新城一高 一高 东城一高 一高南门 一中 高中 芒山路',2,'永城一高',128.),
        ('观湖壹号','住宅',(2528.37,-1604.91),8.59,'欧亚路体育馆对面，西门临交通路。','观湖一号 观湖1号 永城体育馆 欧亚路',2,'观湖壹号',148.),
        ('城市之星','商业',(5326.41,-2741.74),321.5,'从中原北路一侧看购物广场与两座异形塔。','创本城市之星 城市之星天玺 云玺 团结路 中原路',2,'城市之星',118.),
        ('星悦荟购物广场','商业',(5337.85,-2842.49),287.39,'创本城市之星商业街，临中原北路。','星悦汇 永城星悦荟 城市之星',1,'星悦荟',54.),
        ('幸福里三期','住宅',(3012.614,-1526.241),8.57,'欧亚路北，牡丹路东，往东是一高。','幸福里 幸福里三期 欧亚路 一高西',2,'幸福里三期',105.),
        ('欧亚之星快捷宾馆','商业',(3217.6,-1462.4),163.5,'欧亚路南侧，博学路口向东。','永城欧亚之星 一高对面',0,'欧亚之星',44.),
        ('金博大购物广场','商业',(4341.56,-1311.93),11.71,'欧亚路与雪枫路交会处西北角，商业裙楼上方两座塔楼。','金博大广场 金博大公馆 金博大商城 商场 欧亚路',2,'金博大',107.),
        ('先帅超市永兴店','商业',(5248.38,-224.39),8.19,'永兴街北侧，临近文昌街。门面按公开位置估测。','先帅百货 永兴店 超市 永阳花苑 永兴东街',1,'先帅永兴店',56.),
        ('先帅新天地','商业',(4333.05,1650.566),186.8,'中原路与沱滨路交叉口东南角。','先帅百货新天地店 中原南路 商场',2,'先帅新天地',96.),
        ('一高运动场','学校',(3371.95,-1857.84),33.3,'教学区以北，田径场西侧是篮球场。','永城一高 球场 跑道',0,'一高操场',66.),
        ('一高环形花坛','学校',(3334.32,-1778.44),1.1,'教学楼背后的环形步道与雕塑。','永城一高 雕塑',0,'一高花坛',35.),
        ('观湖壹号庭园','住宅',(2568.2,-1883.44),342.,'园内水景、石岸与园灯。庭院按照片组合，位置为估测。','观湖一号 湖心 喷泉',0,'观湖庭园',35.),
        ('程楼','住宅',(2448.77,-2009.95),259.5,'交通路以西，华星社区卫生所附近。街巷边界为估测。','华星社区卫生所 程楼 交通路 西侧',1,'程楼',68.),
        ('交通路西沿街','街道',(2452.13,-1836.5),244.,'路西沿街店铺和住宅，往北经过支巷到程楼。','观湖壹号西门 体育馆 交通路',0,'交通路西',54.),
        ('观湖壹号西门','住宅',(2451.971,-1855.05),125.79,'小区西侧，沿交通路向南回欧亚路。','交通路 观湖一号 西门',0,'西门',53.),
        ('一高东侧','学校',(3486.59,-1680.99),290.45,'芒砀路一侧的校墙。南行到欧亚路再向西可到正门。','永城一高 东门 芒山路',0,'一高东侧',49.),
        ('创本天玺与云玺','商业',(5219.726,-2904.13),81.21,'中原北路西，城市之星广场内侧。','城市之星 5号楼',0,'天玺与云玺',49.),
        ('永城体育馆 · 欧亚路入口','地标',(2269.4,-1595.2),200.0,'往南进体育馆，向东沿欧亚路经过交通路、牡丹路可到一高。','体育馆大门 欧亚路 体育场',1,'体育馆入口',72.),
        ('体育馆对面 · 欧亚路','街道',(2236.738,-1636.38),350.04,'路北往中央名邸六期，向东过交通路是观湖壹号。','体育馆对面 交通路 观湖壹号 欧亚路',0,'',32.),
        ('欧亚路与牡丹路','路口',(2881.65,-1541.8),105.7,'沿欧亚路向东到幸福里和一高。','牡丹路口 红绿灯',1,'牡丹路口',48.),
        ('欧亚路与秋实路','路口',(2042.636,-1632.68),299.,'体育馆西侧的路口。','秋实路口 体育馆西',0,'秋实路口',44.),
        ('欧亚路与芒砀路','路口',(3426.135,-1452.9),111.,'西北侧是一高，向东可到新城人民医院。','芒山路 芒砀路口 一高东',1,'芒砀路口',43.),
        ('欧亚路与雪枫路','路口',(4445.08,-1299.21),299.21,'从人行道看金博大广场及两座塔楼。','金博大 雪枫北路口',1,'雪枫路口',44.),
        ('中原北路与团结路','路口',(5302.22,-2710.94),41.24,'城市之星南侧。','中原路 团结路 中原北路',0,'团结路口',48.),
        ('光明大酒店','商业',(3220.,770.),119.,'芙蓉里附近。','光明路',0,'光明大酒店',43.),
        ('永城市人民政府','政务',(4051.93,-78.61),17.45,'东方大道北侧，南面是人民广场。','市政府 政府大楼 人民广场',2,'市政府',86.)]
    for row in locations:register(entries,*row)
    rows=defaultdict(list)
    for r in w['roads']:
        if r['name'] and not r['walk']:rows[r['name']].append(r)
    for name,ways in sorted(rows.items()):
        r=max(ways,key=lambda e:e['g'].length)
        if name=='欧亚路':r=next(e for e in ways if e['num']==851)
        g=r['g']
        hit=g.length*.515
        p=point_line(g,hit);d=dirat(g,hit)
        q=shift(p,right(d),r['w']*.5+1.094)
        if w['water'].covers(Point(q)) or not LIMIT.covers(Point(q)):q=p
        register(entries,name,'街道',q,look(*d),'已选路段。也可在大地图点击其他位置。','道路 路口 '+{'芒砀路':'芒山路','团结西路':'团结路 团结路西段','团结东路':'团结路 团结路东段','汉韵西路':'汉韵路','汉韵东路':'汉韵路','雨亭北路':'雨亭路','雪枫北路':'雪枫路'}.get(name,''),0)
    import address_shapes
    address_shapes.attach(w,entries)
    dump(BAKE/'addresses.yc',entries)
    dump(CITY/'edition01'/'streetfront.json',entries,True)
    print('public entries',len(entries),Counter(r['cat'] for r in entries))
def run():
    w=worlddata()
    b=Bake('quarter')
    north=Bake('northhomes')
    south=Bake('southhomes')
    entries=[]
    for x in w['buildings']:
        tag=x.get('facade2')
        if not tag:continue
        if tag=='terminal':central_station.terminal(b,x)
        elif tag in commerce.ROWS or tag in ('localmall','trade','buswest'):night_plaza.row_elevation(b,x)
        elif tag=='compound':
            housing(north if x['g'].centroid.y<-1600. else south,x)
        elif tag in HOMES:housing(b,x)
        elif tag in ('stand','sportswing'):campus_yard.sports_wing(b,x)
        elif tag in ('class','assembly','dorm','academy','clinic','civic','preschool','frontoffice'):education_wing(b,x)
        else:elevation(b,x)
    campus(b,w)
    campus_yard.circle(b)
    two_wheel_rank(Place(b,SCHOOL,D,2),-16.4,12.836,5,.164)
    two_wheel_rank(Place(b,SCHOOL,D,2),16.4,12.836,5,.164)
    two_wheel_rank(Place(b,LAKE,D,2),-19.43,10.668,4,.164)
    lake_gate(b)
    plazas(b,w)
    night_plaza.run(b,entries,register)
    transport_hall.run(b,entries,register)
    central_station.square(b)
    central_station.addresses(entries,register)
    add_gates(b,w,entries)
    avenue(b,w)
    catalogue(w,entries)
    lettering()
    north.finish()
    south.finish()
    b.finish()
if __name__=='__main__':run()

