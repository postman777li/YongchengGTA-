"""Public street names and identifiable sites in the local metric grid.
Each anchor is matched against an existing way or the buildings inside a
parcel. Source notes, confidence and dates: 01_reference/街区复核.md.
No third-party map tiles, search records or personal data are included."""
from geo import *
from mesh import shift,off
import city_blocks

# Original parcel id, or a clip of a particular neighbourhood. The centre
# is only used for choosing the front gate, never as a building template.
AREAS={
    '金博大公馆':('a13aeb24','住宅',2275,(4474,-1517),'汉兴大道 长寿西路 金博大购物广场北 雪枫北路'),
    '永馨园':('a859f010','住宅',2276,(4507,-1734),'永馨园北区 雪枫北路 长寿西路'),
    '上河国际嘉园':('60d81de5','住宅',2415,(5196,1626),'龙呈嘉园 上河国际 沱滨路 永城职业学院东'),
    '天鹅堡':('e2450d65','住宅',2416,(5224,1672),'沱滨路 上河国际嘉园 沱河'),
    '天润城':('4e56c3da','住宅',2044,(4667,-2912),'天润城三期 天润城五期 雪枫北路 凤舞广场 团结西路'),
    '富景国际':('bb7211fa','住宅',2280,(4453,-2703),'天润城南 团结西路 雪枫北路'),
    '中央名邸三期':('6a8cb01b','住宅',2018,(4509,-3491),'中央名邸3期 汉韵西路 淮海大道'),
    '信友天润府':('ea3a8b21','住宅',2128,(5542,-2701),'信友·天润府 雨亭北路 中原北路 团结东路 城市之星东'),
    '益民小区':('11919cb5','住宅',2127,(5764,-2793),'益民 雨亭北路 团结东路'),
    '运和上郡':('c0d602fc','住宅',2535,(5994,-2686),'运和上郡 团结东路 文化北路'),
    '运和上郡和悦湖畔':('b7164ce4','住宅',2121,(5639,-3233),'和悦湖畔 汉韵东路 运和上郡 中原北路'),
    '上海公馆':('99925890','住宅',2128,(5513,-2643),'团结东路 雨亭北路 中原北路'),
    '永阳花苑':('973c35c1','住宅',2187,(5440,-213),'永兴街 文昌街 铁南东路 先帅'),
    '育新苑':('da67c856','住宅',736,(3210,-2031),'一高西侧 博学路 建设路'),
    '书苑名家':('48ed102e','住宅',726,(3536,-1929),'书苑名家一期 一高 芒砀路 建设路'),
    '书苑名家二期':('e5ce3856','住宅',727,(3518,-1680),'书苑名家2期 长寿路 芒山路 一高东'),
    '明珠花园':('1e78db45','住宅',725,(3473,-2130),'芒砀路 一高北 建设路'),
    '中央名邸':('255226f7','住宅',701,(3977,-2094),'建设路 民生路 五中'),
    '江南世家':('12c1f092','住宅',2284,(4248,-2125),'民生路 建设路'),
    '尚品国际':('e165dd2b','住宅',2287,(4113,-1945),'民生路 长寿西路 建设路'),
    '永城市第五初级中学':('ea8e70fe','学校',720,(3503,-2492),'永城五中 五中 第五初中 芒砀路536号 芒山路'),
    '状元府邸':('2efa2857','住宅',718,(3451,-2719),'团结西路 五中北'),
    '名门世家':('da799731','住宅',744,(3082,-2206),'建设路北 三小南'),
    '七小教育集团建设路校区':('80505fc1','学校',702,(3845,-2032),'永城市第七小学建设路校区 七小分校 小学'),
    '永城市第七小学':('1d705193','学校',2288,(4017,-1578),'永城七小 市七小 英才街1号 民生路 金博大'),
}
# Smaller splits use the same base land geometry, retaining its exterior
# offsets. Additions carry the source of the match for later surveys.
PARTS=[
    ('永馨园幼儿园','a859f010',box(4411,-1731,4499,-1651),'学校',2299,(4453,-1649),'长寿西路北 永馨园'),
    ('常青散居片','',Polygon([(4446,-1102),(4562,-1084),(4551,-993),(4431,-1010)]),'住宅',2330,(4501,-1090),'常青 明珠西路 农业嘉苑南'),
    ('华欣家园','',Polygon([(4393,-854),(4655,-814),(4624,-696),(4377,-731)]),'住宅',2303,(4397,-788),'铁北路 雪枫路'),
    ('聚客隆时尚生活广场','',Polygon([(4325,-349),(4410,-335),(4398,-229),(4311,-244)]),'商业',2305,(4376,-336),'聚客隆 永兴街 雪枫路 生活广场'),
    ('上海春天','',Polygon([(4516,-1599),(4715,-1569),(4605,-1410),(4497,-1430)]),'住宅',2271,(4634,-1455),'上海风情街 雪枫北路 长寿东路'),
    ('农业嘉苑','',Polygon([(4480,-1255),(4594,-1232),(4579,-1199),(4474,-1218)]),'住宅',2267,(4513,-1246),'雪枫路388号 铁北一巷 永城客运站'),

    ('永城市第二小学','',Polygon([(3011,-628),(3223,-605),(3204,-470),(3000,-499)]),'学校',9303,(3040,-490),'永城二小 市二小 电教巷6号 第二小学南门 二小南门 卓然路 站南路 芒砀路'),
    ('永城同济医院','',Polygon([(3236,-677),(3272,-672),(3268,-631),(3228,-637)]),'医疗',651,(3250,-618),'永城市同济医院 站南路 中心汽车站 二小'),
    ('市政家属院','',Polygon([(3223,-605),(3288,-595),(3268,-463),(3204,-470)]),'住宅',9303,(3239,-457),'市政家属楼 卓然路 第二小学东 站南路 芒砀路'),
    ('阳光小区','',Polygon([(2997,-478),(3115,-459),(3108,-369),(2994,-377)]),'住宅',9303,(3090,-452),'二小南 新风街 芒砀路'),
    ('烟草小区','',box(2806,-420,2985,-274),'住宅',797,(2812,-368),'互助街 新风街 东方大道'),
    ('裕华苑','',box(3107,-248,3247,-162),'住宅',648,(3191,-180),'芒砀路 东方大道'),
    ('永城职业学院','',Polygon([(4507,1550),(4612,1569),(4661,1250),(4746,1255),(4772,1158),(5010,1205),(4987,1407),(4925,1468),(4899,1703),(4490,1642)]),'学校',9300,(4703,1665),'永城职院 职业技术学院 学府路2号 沱滨东路 文德街 先帅新天地'),
    ('永城市第十三小学','',Polygon([(4556,1261),(4658,1275),(4638,1400),(4530,1385)]),'学校',9301,(4542,1324),'永城十三小 十三小 文德街 职业学院'),
    ('豫锦苑','',Polygon([(4319,1432),(4496,1459),(4473,1607),(4296,1584)]),'住宅',2346,(4327,1519),'中原路 文德街 职业学院西'),
    ('和谐家园','',Polygon([(4348,1236),(4521,1262),(4497,1433),(4319,1406)]),'住宅',2346,(4345,1337),'中原路 文德街 豫锦苑北'),
    ('师风苑','',Polygon([(4532,1399),(4649,1423),(4628,1549),(4512,1526)]),'住宅',9301,(4525,1447),'十三小南 文德街'),
    ('师雅苑','',Polygon([(4572,1139),(4690,1155),(4675,1261),(4553,1245)]),'住宅',9301,(4564,1201),'十三小北 文德街'),
    ('永城市第一小学','',Polygon([(4977,-192),(5106,-179),(5089,-23),(4953,-39)]),'学校',2215,(4963,-113),'永城一小 市一小 中原路 永兴街'),
    ('永城市第五小学','',Polygon([(5890,-99),(6027,-75),(6014,11),(5883,3)]),'学校',2503,(5961,-93),'永城五小 市五小 永兴街 文化路东'),
    ('永城市第十小学','',Polygon([(6014,-732),(6180,-714),(6167,-614),(5997,-638)]),'学校',2504,(6089,-633),'永城十小 铁北东路 文化路'),
    ('永城市第三初级中学','',Polygon([(5950,-387),(6211,-351),(6192,-225),(5935,-257)]),'学校',2505,(6091,-371),'永城三中 永城三初中 铁南东路 未来路'),
    ('永城市实验中学分校','',Polygon([(5775,-426),(5918,-408),(5893,-259),(5758,-276)]),'学校',2160,(5774,-339),'实验中学分校 文化路 铁南东路'),
    ('黄金小区','',Polygon([(5029,-510),(5205,-491),(5202,-248),(5003,-282)]),'住宅',2216,(5004,-357),'中原路 永兴街 文昌街'),
    ('怡和嘉园','',Polygon([(5756,-270),(5924,-248),(5910,-145),(5741,-170)]),'住宅',2503,(5837,-164),'永兴街 文化路 未来路'),
    ('伊顿小镇','',Polygon([(5927,-243),(6119,-214),(6103,-115),(5914,-145)]),'住宅',2503,(5998,-134),'永兴街 未来路 永城三中'),
    ('东方华府','',box(5586,-125,5700,135),'住宅',2175,(5681,-48),'文化路 永兴街'),
    ('永兴里','',Polygon([(5237,-198),(5410,-177),(5394,-7),(5237,-34)]),'住宅',2187,(5346,-174),'永兴街 文昌街 东兴农贸市场'),
    ('金明花园','',Polygon([(5808,-636),(5976,-614),(5964,-481),(5789,-519)]),'住宅',2515,(5901,-621),'文化路 铁南东路'),
    ('翰林学府','',Polygon([(5244,-737),(5492,-700),(5474,-506),(5241,-532)]),'住宅',2188,(5367,-508),'文昌街 铁南东路'),
    ('自然康桥','',Polygon([(5063,-745),(5214,-731),(5204,-544),(5032,-570)]),'住宅',2219,(5104,-552),'中原路 文昌街 铁南东路'),
    ('朝阳小区','',Polygon([(4788,-252),(4958,-227),(4897,48),(4747,22)]),'住宅',2215,(4942,-104),'中原路 人和路 东方大道'),
    ('永城市第三小学','',Polygon([(3042,-2540),(3189,-2522),(3170,-2366),(3030,-2386)]),'学校',743,(3123,-2384),'永城三小 市三小 第三小学 名门世家北'),
    ('电业局明珠小区','1e78db45',box(3174,-2511,3320,-2350),'住宅',746,(3185,-2408),'电业局明珠小区 三小东 明珠花园西'),
    ('凤凰国际花园','277a4d55',box(2980,-1494,3142,-1256),'住宅',742,(3074,-1454),'凤凰花园 博学路 欧亚路 一高对面 体育馆东'),
    ('第一公馆','277a4d55',box(2880,-1494,2980,-1267),'住宅',771,(2923,-1394),'第壹公馆 壹公馆 凤凰国际花园西 牡丹路'),
]
# Use split labels only on connected streets. A missing label is preferable
# to guessing how far a road name continues past a turn.
WAYS={
    '长寿东路':[2270,2224],
    '昌盛路':[2304,2325],
    '铁南路':[2328],
    '铁北路':[2329],
    '明珠西路':[2330,9305],

    '中原路':[2229,2222,2223,2217,2216,2215,2214,2339,2338,2337,2345,2347,2348],
    '站南路':[651,9308],
    '铁南西路':[687,688],
    '铁北西路':[686,653],
    '文昌街':[2197,2196,2198,2199,2206],
    '铁南东路':[2219,2188,2505],
    '铁北东路':[2516,2514,2506],
    '人和路':[2322],
    '博学路':[736,739],
    '民生路':[2283,2287,2288,2289,698,685,684,683,681,682],
    '长寿西路':[693,699,2286,2299],
    '团结西路':[764,747,748,718,719,703,2280,2261,2259,2254,2251],
    '团结东路':[2128,2535,2546],
    '雪枫北路':[2043,2044],
    '雨亭北路':[2105,2123,2124,2127,2126],
    '汉兴大道':[2292,2300],
    '欧亚路辅路':[733,742,852],
}
AREAS.update(city_blocks.AREAS)
PARTS.extend(city_blocks.EAST+city_blocks.WEST)
for name,nums in city_blocks.WAYS.items():WAYS.setdefault(name,[]).extend(nums)

def south_streets(roads):
    # Join the college frontage at a genuine graph junction. Keep the
    # original polyline in two pieces so old trip locations stay unchanged.
    from shapely.ops import substring
    west=next(r for r in roads if r['num']==655)
    primary=west['g']
    t=primary.project(Point(3297.59,-448.222))
    elbow=primary.interpolate(t).coords[0]
    roads.append(dict(west,part=1,num=9302,g=substring(primary,t,primary.length)))
    west.update(g=substring(primary,0.,t))
    roads.append(dict(num=9303,part=0,fid='yc-v2-second-south',name='卓然路',
        source='第二小学南门与卓然路，参照芒砀路西侧屋间通道估测',kind='service',
        zone='E',g=LineString([elbow,(3008.,-491.8)]),w=5.34,side=1.41,one=0,walk=0,bridges=[]))
    south=next(r for r in roads if r['num']==2342)
    g=south['g']
    length=g.project(Point(4475.5,1653.4))
    branch=g.interpolate(length).coords[0]
    roads.append(dict(south,part=1,num=9300,g=substring(g,0.,length)))
    south.update(g=substring(g,length,g.length))
    roads.append(dict(num=9301,part=0,fid='yc-v2-wende',name='文德街',
        source='文德街南段，沿实际屋顶间隙与公开路口位置估测',kind='residential',
        zone='E',g=LineString([branch,(4551.5,1163.)]),w=6.2,side=1.79,one=0,walk=0,bridges=[]))
    # Tiebei Lane 1 turns out of the southern carriageway of Ouya Road
    # alongside the coach yard. Follow the gap between the two residential bars.
    def connect(num,newid,px,pz):
        source=next(r for r in roads if r['num']==num)
        route=source['g']
        h=route.project(Point(px,pz))
        mid=route.interpolate(h).coords[0]
        roads.append(dict(source,num=newid,part=1,g=substring(route,h,route.length)))
        source['g']=substring(route,0.,h)
        return mid
    q0=connect(2267,9304,4597.,-1251.)
    q1=connect(2330,9305,4573.,-1088.)
    roads.append(dict(num=9306,part=0,fid='yc-v2-tiebei-1',name='铁北一巷',
        source='农业嘉苑与车站东侧支巷，按实有屋间空档拟合',kind='service',
        zone='E',g=LineString([q0,(4594.28,-1212.43),(4586.47,-1177.56),(4576.89,-1110.36),q1]),
        w=5.352,side=1.243,one=0,walk=0,bridges=[]))
    for r in roads:
        if r['num'] in (2274,2275,2276,2278,2279):r.update(name='雪枫北路',source='公开路口核对，欧亚路以北段')
    north=connect(652,9307,3124.7,-910.5)
    south0=connect(651,9308,3095.8,-639.6)
    roads.append(dict(num=9309,part=0,fid='yc-v2-hongyun',name='鸿运巷',
        source='站南路至铁北路西段之间，中心站西侧巷道，沿屋顶间隙估计',kind='service',
        zone='E',g=LineString([south0,(3103.,-730.),(3106.,-787.),(3118.47,-883.4),north]),
        w=5.717,side=1.21,one=0,walk=0,bridges=[]))
    # West of Jiaotong, the sport centre faces a mixed low-rise strip
    # and a newer estate. Resolve the small streets against our own roof
    # outlines. Use service roads so the district IDs remain unchanged.
    south_arm=connect(853,9310,2448.,-1741.)
    north_arm=connect(9310,9311,2444.,-1910.)
    for r in roads:
        if r['num'] in (853,9310,9311):r.update(name='交通路',source='公开路名对照，支巷路口估测')
    def lane(num,points,width=4.83,side=.85):
        roads.append(dict(num=num,part=0,fid='yc-v2-west-of-jiaotong-'+str(num),name='',
            source='体育馆北侧赵庄与程楼一带，按开放楼体间的通道估绘',kind='service',
            zone='E',g=LineString(points),w=width,side=side,one=0,walk=0,bridges=[]))
    elbow=(2201.,-1910.43)
    middle=(2198.7,-1824.)
    south=(2200.,-1719.)
    lane(9312,[north_arm,(2371.,-1909.73),(2340.,-1909.85),(2300.,-1910.4),
               (2259.,-1909.63),(2241.,-1908.51),elbow],5.25,1.16)
    lane(9313,[elbow,(2197.4,-1886.),middle])
    lane(9314,[middle,(2198.5,-1791.),(2197.15,-1767.5),south])
    lane(9315,[south_arm,(2373.,-1741.),(2335.,-1739.),(2334.,-1706.),(2327.,-1691.),
               (2298.,-1693.),(2288.,-1714.),(2250.,-1722.),south])
    lane(9316,[middle,(2222.,-1829.),(2256.,-1827.),(2267.,-1807.),(2267.,-1783.),(2305.,-1784.)],4.46,.72)
    lane(9317,[elbow,(2167.,-1914.),(2101.,-1912.),(2062.,-1912.),(2056.,-1746.)])
    lane(9318,[south,(2170.,-1723.),(2160.,-1748.),(2056.,-1746.)],4.36,.63)
    # Small accesses on the north bank meet the westbound carriageway.
    # A turn from the eastbound lane is not implied. Keep 816 on the
    # west half so its Qiu Shi signal head stays with the actual junction.
    junction=connect(816,9319,2230.5,-1628.)
    left=next(r for r in roads if r['num']==816)
    tail=next(r for r in roads if r['num']==9319)
    left['g'],tail['g']=tail['g'],left['g']
    lane(9320,[left['g'].coords[-1],(2027.,-1702.4),(2035.,-1738.),(2056.,-1746.)],5.46,1.122)
    lane(9321,[junction,(2229.,-1687.),(2222.,-1703.),south],5.94,1.133)
    # West and east spurs lie across the bend in the river embankment.
    for r in roads:
        if r['num'] in (2342,2352,9300):r.update(name='沱滨东路',source='公开路牌与学院路段，东段位置估测')

def prepare(w):
    base={r['id'][:8]:r for r in w['land']}
    records=[]
    for key,(uid,category,road,p,alias) in AREAS.items():
        area=base[uid]
        assert not area['name'] or area['name']==key,(uid,key)
        if area['class'] in ('farmland','meadow','construction') and category=='住宅':
            # season_sites had removed each working footprint from the old
            # field shading. Restore its outside contour for residential use.
            area['g']=Polygon(mainpart(area['g']).exterior)
            area['class']='residential'
        area['name']=key
        area['match']='公开地址与既有用地对照，边界估计'
        records.append((key,road,p,category,alias))
    for i,(name,source,clip,category,road,p,alias) in enumerate(PARTS):
        shape=clip.intersection(base[source]['g']) if source else clip
        shape=mainpart(clean(shape))
        assert shape.area>84.,name
        if source and source in {v[0] for v in AREAS.values()}:
            base[source]['g']=base[source]['g'].difference(shape)
        label={'住宅':'residential','学校':'school','医疗':'hospital','商业':'commercial','政务':'civic'}[category]
        w['land'].append(dict(id='yc-v2-area-%03d'%i,name=name,g=shape,match='按街区估计的范围',**{'class':label}))
        records.append((name,road,p,category,alias))
    links={r['num']:r for r in w['roads']}
    for name,ids in WAYS.items():
        for i in ids:
            r=links[i]
            if not r['name']:r.update(name=name,source='相接街段与公开地址比对，范围估计')
    for key,num,p,cat,_ in records:
        assert links[num]['g'].distance(Point(p))<190,(key,num)
    w['site_series']=records
    return records

