"""Adjust Overture features at the same stage as the other ground surveys.
All positions use metres in the shared game grid, not consumer map coordinates.
Source & confidence notes accompany the edition in 01_reference."""
from geo import *
import neighbourhoods
from mesh import off,twod,mix,stable_seed
D=(-.14924,.9888)
SCHOOL=(3293.61,-1559.91)
LAKE=(2536.4,-1657.737)
def pad(c,d,w,l):
    return sh.orient_polygons(Polygon([off(c,d,x*w*.5,z*l*.5) for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]))
def sanctuary(w):
    # Use identical exclusion areas for flora, parked bicycles and entrances.
    import commerce
    keep=commerce.reserves()
    for _,_,_,_,_,p,d,land,slim in w['gate_plans']:
        keep.extend([pad(p,d,18. if slim else 24.5,6.9),
                     LineString([p,land]).buffer(3.98,quad_segs=3)])
    return sh.union_all([*keep,
        pad(off(SCHOOL,D,0,12),D,108,128),pad(off(SCHOOL,D,0,59),D,240,33),
        pad(off(LAKE,D,0,29),D,139,76),box(2436,-1860,2492,-1836),
        pad(off(SCHOOL,D,7.28,-247.21),D,91,83),pad((2571.,-1904.),D,49.,49.),
        pad((2558.,-1844.),(.09,-.996),16.,99.),pad((2539.,-1741.),D,25.,104.),
        pad(off(LAKE,D,0,-25.),D,16,62),box(5320,-2989,5370,-2721),
        box(3470,-1704,3493,-1659),pad((4362.,-1342.),D,175,57),
        pad((4344.,-1313.),D,17.,18.),pad((5251.,-235.),D,18.5,29.),
        pad((2265.,-1586.),D,15.,40.),pad((4702.,1673.),D,24.,32.),
        pad((4320.,1666.),D,69,27),box(2991,-1568,3051,-1521)])
# Names for the adjoining sections only. Do not extend labels to unnamed lanes.
LABELS={'秋实路':[444,445,808],'交通路':[850,853],'牡丹路':[771,772,773,774,775,778,779],
        '汉韵西路':[2010,2011,2018,2019,2046,2047,2053],'汉韵东路':[2121,2122,1943,1944,1935]}
def rename(w):
    for s,ids in LABELS.items():
        for r in w['roads']:
            if r['num'] in ids and not r['name']:
                r.update(name=s,source='沿路街区位置对照，名称或范围待核')
def assign(b,style,title,levels=None,h=None):
    b['facade2']=style
    if not b.get('name'):b['name']=title
    if levels:
        b['floors']=levels
        b['h']=round(h if h else levels*3.36+.69,2)
        b['guess']='公开资料与同组楼体比对，估测'
    return b
def install(w):
    rename(w)
    neighbourhoods.prepare(w)
    import commerce
    commerce.prepare(w)
    kinds={i['name']:i for i in w['land'] if i['name']}
    campuses={s:r for s,r in kinds.items() if r['class'] in ('school','kindergarten','hospital','civic') and s!='永城市第一高级中学'}
    homes={s:r for s,r in kinds.items() if r['class']=='residential'}
    for a in kinds.values():sh.prepare(a['g'])
    office_foot=next(b['g'] for b in w['buildings'] if b['id'].startswith('a2fa9df0'))
    out=[]
    for b in w['buildings']: 
        uid=b['id'][:8]
        p=b['g'].centroid;x,z=p.coords[0]
        if b.get('facade2') in commerce.ROWS:
            out.append(b)
            continue
        if uid=='16b49c26':continue # tiny ancillary roof now enclosed in the podium
        if uid=='e50fec22':
            # The entrance canopy is open from below. Its supports are
            # generated with the gate so the street does not hit a sealed wall.
            continue
        if uid=='c1652662':
            # Narrow mapped canopy overlaps the rebuilt southern bay and
            # is already represented by the curved overhang of this station.
            continue
        if uid in ('b2870cb9','e74c20ac'):
            assign(b,'compound','中心站院边楼')
        elif uid=='084810c3':
            assign(b,'terminal','永城市中心汽车站',2,10.687)
        elif uid=='c5aef9dd':
            assign(b,'localmall','聚客隆时尚生活广场',2,11.74)
        elif uid=='d965c9d4':
            assign(b,'localmall','聚客隆',2,9.61)
        elif uid in ('123e9d5a','3bfc980f','88986b94','ad4d7793','ae9dcc40','dd7cc276','5d50f6b6','58e8a5e1'):
            assign(b,'trade','欧亚商贸城')
        elif uid in ('8d2287e5','cb741b3e'):
            assign(b,'buswest','永城汽车站')
        elif uid=='8800a884':
            wing=pad((4352.,-1359.),D,144.,57.).difference(office_foot.buffer(.183,join_style='mitre'))
            b['g']=sh.orient_polygons(mainpart(clean(b['g'].union(wing).difference(w['surface']['bed'].buffer(2.12))).simplify(.192)))
            assign(b,'jin','金博大购物广场',5,25.76)
        elif uid=='a2fa9df0':
            assign(b,'jintower','金博大广场',30,102.4)
        elif uid=='b9d2c546':
            assign(b,'starmall','星悦荟购物广场',4,20.38)
        elif uid in ('2bdf2e99','1d5b029b'):
            assign(b,'rivershop','先帅新天地',4,18.6)
        elif uid=='45d4c765':
            # The store pin is north of Yongxing, beside Wenchang. Keep
            # the surveyed red-roofed housing south of Wenhua unaltered.
            assign(b,'market','先帅超市永兴店',3,12.84)
        elif uid=='s2011005':
            # Both height rasters give 13–15 m at the south classroom wing;
            # the older shadow estimator had paired it with the next block.
            assign(b,'academy','永城市第三小学',4,14.74)
            b['guess']='三小南侧，按 CNBH 与 GBHM 两源测高重估'
            b['kind']='public'
        elif uid=='f47b0b4e':
            b['g']=pad(off(SCHOOL,D,0,-67.6),D,63.1,12.15)
            assign(b,'assembly','永城市第一高级中学 · 教学楼',5,20.27)
        elif uid in ('207b36b5','f42e983c'):
            assign(b,'frontoffice','一高沿街配房',1,3.87)
        elif uid in ('da92cd9e','7dd6c317','c9e743f5'):
            assign(b,'stand','一高运动场看台',1,1.86)
        elif uid in ('db3ffadc','34fa7469'):
            assign(b,'sportswing','一高校内场馆',3 if uid=='db3ffadc' else 2,13.21 if uid=='db3ffadc' else 8.4)
        elif b['block']=='E151' and -2157<z<-2071 and 3238<x<3464 and b['g'].area>310:
            assign(b,'campus_north','一高北侧住宅',6)
        elif b['block']=='E151' and kinds['永城市第一高级中学']['g'].covers(p) and b['kind'] not in ('hall','business'):
            if b['g'].area>85:
                dorm=z<-1786 or (-1705<z<-1649)
                assign(b,'dorm' if dorm else 'class','永城市第一高级中学',6 if dorm else max(4,b['floors']))
        elif uid.startswith('s2039') and b['block']=='E126':
            assign(b,'compound','中央名邸六期')
        elif b['block']=='E126' and 2200<x<2439 and -2061<z<-1751 and b['g'].area>82 and not uid.startswith('s2039'):
            # The outer row on Jiaotong reads appreciably taller than the
            # two-to-four-storey houses in the lanes behind it. Keep GH / CN
            # as separate measurements instead of rounding up a lone pixel.
            if x>2395 and b['g'].bounds[2]>2421 and b['gbhm_px']>=2:
                n=min(6,max(b['floors'],round(b['gbhm_med']/3.49)))
                assign(b,'compound','程楼' if z<-1909 else '交通路西沿街',n)
                b['guess']='交通路西沿街，按 GBHM 屋内中位数与层高估计'
            elif z<-1909 and b['floors']>=2:assign(b,'compound','程楼')
            elif x>2329 and b['floors']>=2:assign(b,'compound','交通路西沿街')
        elif 2461<x<2734 and -2394<z<-1628 and b['block']=='E138' and b['g'].area>86:
            assign(b,'lake_villa' if b['floors']<=4 and z>-1983 else ('lake_high' if b['floors']>8 else 'lake_low'),'观湖壹号组团')
        elif uid in ('b1605311','7f2d713c'):
            assign(b,'school_south','第一公馆' if uid=='b1605311' else '凤凰国际花园',11)
        elif b['block']=='E145' and x>2927 and -1897<z<-1540 and b['floors']>=7:
            assign(b,'west_high','幸福里三期')
        elif 3143<x<3496 and -1460<z<-1300 and b['g'].area>231 and b['block']=='E187':
            assign(b,'school_south','欧亚之星快捷宾馆' if uid=='a4a595f1' else '欧亚路沿街')
        elif b['kind']!='business' and kinds['城市之星']['g'].covers(p) and b['g'].area>108:
            assign(b,'star','创本城市之星')
        elif b['g'].area>97 and b['kind'] not in ('arena','business','gov','gate_side'):
            for name,r in campuses.items():
                if not r['g'].covers(p):continue
                assign(b,'civic' if r['class']=='civic' else 'clinic' if r['class']=='hospital' else  ('preschool' if '幼儿园' in name or r['class']=='kindergarten' else 'academy'),name)
                break
            for name,r in homes.items():
                if r['g'].covers(p) and b['floors']>=3:
                    assign(b,'compound',name)
                    break
        out.append(b)
    w['buildings']=out
    from quarter import gate_plans
    w['gate_plans']=gate_plans(w)
    for block in w['blocks']:
        if block['id'] in ('E151','E184','E116','E178','E199'):block['count']=sum(1 for b in out if b['block']==block['id'])
    # Keep a feature record independent of the 3D meshes. The release manifest
    # explains the difference between parcel names, grouped and measured detail.
    print('avenue additions',len([b for b in out if b.get('facade2')]))
def sheet(w):
    rows=[{'id':b['id'],'name':b['name'],'style':b['facade2'],'storeys':b['floors'],'h_m':b['h'],'block':b['block'],'g':b['g']} for b in w['buildings'] if 'facade2' in b]
    savegeo(CITY/'edition01'/'streetfront.geojson',rows)
