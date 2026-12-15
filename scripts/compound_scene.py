"""Distinct housing groups for Ouya Road and identified parcels.
Balconies, entrance porches, setbacks, terraces, ridge lines and services
are dimensioned in metres. No aerial photographs are stored in the game."""
from streetfront import *
from avenue_plan import D,LAKE
import lakeside
HOMES={
 'lake_low':('d4bf9e','665448','e5d9c6','506272',6,'hips'),
 'lake_villa':('dcc6a4','80614d','eee5d0','465767',1,'hips'),
 'lake_high':('d6b893','88715d','f4e5cc','77523d',7,'cap'),
 'west_high':('ded6c5','685d55','ece6da','6b5553',7,'box'),
 'campus_north':('e1d4c2','8a463a','eee5d0','767575',8,'box'),
 'school_south':('c49762','90643d','ddd2bb','c88976',8,'cap'),
 '芙蓉里':('cbb498','795643','ebdbc7','756560',8,'hips'),
 '蓝色港湾':('c1bcb3','4e6772','dddeda','536476',7,'hips'),
 '龙城御园':('bdab90','806753','ddd0b8','55483f',8,'cap'),
 '双湖湾':('d5c9ad','705d53','eee2c6','826457',7,'cap'),
 '滨湖桃源':('d6d1c5','67676a','f4f3e5','555f69',7,'box'),
 '第一公馆':('ceb192','875748','efe5ce','525455',8,'cap'),
 '凤凰国际花园':('e4bc87','9b5e4b','ecddc1','b37669',8,'cap'),
 '书苑名家':('d7c4a6','906956','e0d3bf','6b6560',7,'cap'),
 '书苑名家二期':('ddc5a4','925d41','e9d7c1','8a5a41',7,'cap'),
 '育新苑':('dbd6c6','805d4c','eee8d8','6c5151',9,'box'),
 '电业局明珠小区':('e4ddd1','964d3f','ebd9c6','775d53',8,'box'),
 '状元府邸':('cab18c','674638','e8d9ba','7f7168',7,'cap'),
 '名门世家':('edd6b3','694530','f0dcba','624e44',9,'cap'),
 '天润城':('dabd95','815338','f1e4cf','9b6952',8,'cap'),
 '富景国际':('baad9d','5f544b','ebe6d9','5a5b60',7,'box'),
 '中央名邸六期':('d3ccbf','605b55','f6f1e8','575659',9,'box'),
 '中央名邸三期':('dbb284','694d3e','e9ceb0','705744',7,'cap'),
 '信友天润府':('d5c9b4','675c50','eae1ce','554b43',7,'box'),
 '益民小区':('ded8cb','9d5740','eee7ce','847b6b',8,'box'),
 '运和上郡':('d9c3a8','986948','f4dfc9','7a5945',7,'cap'),
 '运和上郡和悦湖畔':('c9c4b7','535555','eeede8','717576',7,'box'),
 '上海公馆':('dac299','6d4e3e','e4d7c7','77614e',9,'cap'),
 '明珠花园':('e4d5b9','994b36','f5e7d3','626774',8,'box'),
 '中央名邸':('d7b891','725c4b','e9dac3','645347',7,'cap'),
 '江南世家':('dcc192','996c50','efe1c8','78503a',7,'hips'),
 '尚品国际':('cac4b7','706157','dfd5c2','605747',9,'box'),
 '农业嘉苑':('c9bbae','916c5c','efe3ce','8a7769',8,'box'),
 '中心站院边楼':('bc6c5a','8c463d','ededdf','a69c91',8,'box'),
 '上海春天':('dec8a9','824931','f3e1c5','6d5648',9,'cap'),
 '金博大公馆':('c8b497','634636','e7decf','795a48',7,'cap'),
 '永馨园':('d3cbb9','964c3e','ede7d6','75706a',8,'hips'),
 '华欣家园':('d9d6cc','956047','ebe2d7','727d87',8,'box'),
 '程楼':('dfdacf','915542','f7f3ea','797571',8,'box'),
 '交通路西沿街':('e3ded1','857666','f8f3e3','a06d59',9,'box'),
 '常青散居片':('d9d9d2','97695a','edece3','838886',8,'box'),
 'compound':('c8b99f','766a5b','e3d8c0','645849',7,'box')}
def bounds(g):
    pts=g.minimum_rotated_rectangle.exterior.coords[:]
    a,b=max(zip(pts,pts[1:]),key=lambda pair:math.dist(*pair))
    d=left(twod(a,b))
    if d[1]<0:d=rev(d)
    u=math.dist(a,b)
    return d,u,g.minimum_rotated_rectangle.area/u
def front_stone(o,x,z,width,primary,second,trim):
    entrance(o,x,z,width,.025,False)
    for side in (-1,1):
        xx=x+side*(width*.5+.287)
        for y,h,w,depth,c in [(1.79,3.63,.485,.594,second),(.24,.39,.57,.669,trim),(3.413,.184,.569,.743,trim)]:
            o.block(xx,y,z+.194,w,h,depth,c)
    o.block(x,3.673,z+.72,width+1.68,.397,2.22,primary)
    o.block(x,3.931,z+.75,width+1.893,.166,2.346,trim)
    o.block(x,3.726,z+1.931,width+1.207,.067,.08,'f5dfb4',LIT,b=o.f)
def bay(o,x,w,y,h,depth,color,trim,glass,open0=False):
    # Concrete slab projection and glazed return at the two ends.
    o.block(x,y+.131,depth*.5,w+.058,.23,depth+.168,trim,b=o.f)
    for side in (-1,1):o.block(x+side*(w*.5-.104),y+h*.5,depth*.5,.192,h,depth,color,b=o.f)
    o.block(x,y+.499,depth,w-.17,.715,.111,color,b=o.f)
    o.block(x,y+.914,depth+.073,w-.066,.08,.085,trim,STEEL,b=o.f)
    if not open0:
        o.f.face(o.pt(x,depth+.021),o.d,w-.299,y+.952,h-1.133,glass,GLASS)
        for dx in [-.221,.221]:
            o.detail.face(o.pt(x+dx*w,depth+.065),o.d,.049,y+.933,h-1.09,'abb3af',STEEL)
        o.detail.face(o.pt(x,depth+.066),o.d,w-.21,y+h*.744,.042,'b3b5b0',STEEL)
    else:
        o.block(x,y+1.213,depth+.05,w-.17,.05,.053,'544f4b',STEEL,b=o.detail)
        for j in range(10):o.block(x+w*(j-4.5)*.086,y+1.04,depth+.05,.028,.341,.028,'54504d',STEEL,b=o.detail)
def block(bake,b):
    style=b['facade2']
    g=sh.orient_polygons(b['g'])
    c=g.centroid.coords[0];cell=bake.cell(c,0)
    seed=stable_seed(b['id'])%183
    rng=random.Random(seed)
    primary,second,trim,roof,mode,finish=HOMES.get(b['name'],HOMES[style])
    high=b['floors']>=9
    if b['name']=='幸福里三期':primary,second,trim,roof='ddd9d0','515455','eee9df','777473'
    spring=high and b['name']=='上海春天'
    six=b['name']=='中央名邸六期'
    if high and style=='school_south':mode=7
    frontshop=(style=='school_south' and c[1]<-1378) or b['name'] in ('农业嘉苑','金博大公馆','上海春天')
    h=b['h'];n=int(b['floors']);story=h/n
    d,w,l=bounds(g)
    o=Place(bake,c,d,0)
    cell[1].poly(g,h,'938d84',(4.,0.),4.2)
    lakes=style in ('lake_low','lake_villa')
    if finish=='hips' and g.area/(w*l)>.697 and l>5.3:
        solid_roof(o,h+.11,0,w+.705,l+.745,roof,min(l*.231,3.382))
        for j in range(max(0,round(w/(10. if lakes else 6.))-1)): 
            x=(j+.5)*w/max(1,round(w/(10. if lakes else 6.))-1)-w*.5
            o.block(x,h+.91,l*.328,2.141,1.592,l*.28,trim,b=o.f)
            o.block(x,h+.93,l*.471,1.486,1.15,.152,'43585c',GLASS,b=o.f)
            o.block(x,h+1.786,l*.357,2.56,.279,l*.31,roof,b=o.f)
    else:
        # Lift overruns sit over the stair cores. The front cornice follows
        # the actual footprint, so setbacks survive on nonrectangular sites.
        for j in range(max(1,round(w/24.3))):
            xx=(j+.5)*w/max(1,round(w/24.3))-w*.5
            edge=Point(o.pt(xx,-.124*l))
            radius=min(edge.distance(g.boundary),5.181)
            if radius<1.65 or not g.contains(edge):continue
            rh=(4.12 if high else 2.7)
            o.block(xx,h+rh*.449,-.124*l,1.48*radius,rh,radius*1.16,roof if finish=='cap' else primary)
            o.block(xx,h+rh*.949,-.124*l,1.48*radius+.464,.26,radius*1.16+.412,trim)
            if spring:
                o.block(xx,h+rh+.474,-.124*l,1.16*radius,1.09,.873*radius,second)
                o.block(xx,h+rh+1.14,-.124*l,1.24*radius,.22,.934*radius,trim)
            if high:
                for s in [-1,1]:
                    x=xx+s*(.71*radius)
                    o.block(x,h+rh*.447,-.124*l+radius*.583,.52,rh,.53,second)
                    o.beam((x,h+rh,-.124*l),(x,h+rh+1.443,-.124*l),.032,'696e6f',STEEL,o.f,6)
            if rng.random()<.69:o.prop('heatpump',xx,-.124*l,h+rh+.05,.972,rank=2)
    front=False
    for ring in [g.exterior,*g.interiors]:
        for a,u in zip(ring.coords,ring.coords[1:]):
            width=math.dist(a,u)
            if width<.018:continue
            center=mix(a,u,.5)
            direction=left(twod(a,u))
            side=Place(bake,center,direction,0)
            major=width>9.624
            south=direction[1]>.654
            shop=frontshop and width>7.6 and (direction[1]<-.658 or (b['name']=='金博大公馆' and direction[1]>.71))
            jiaotong=b['name'] in ('程楼','交通路西沿街') and center[0]>2421. and direction[0]>.79
            shop=shop or (jiaotong and width>7.)
            if width<2.4:
                side.m.face(center,direction,width,-.3,h+.3,primary)
                continue
            if lakes:
                lakeside.frontage(side,width,h,n,seed,south,style=='lake_villa')
                if not front and major and south:
                    front=True
                    front_stone(side,0,.773,3.68,'c5ac8c','ddc8a5','e7d9bf')
                continue
            bays=max(1,round(width/(3.19 if high else 3.354)))
            pitch=width/bays
            color=primary if major else tint(primary,.902)
            cell[2].face(center,direction,width,-.298,h+.298,color,(mode+(10 if shop else 0),seed),quad_uv(bays,-n-.1,0,n))
            if b['name']=='中心站院边楼':
                cell[2].face(side.pt(0.,.062),direction,width,h-story,story,'e6e4d9',(8.,seed),quad_uv(bays,-1.,0,1))
                side.block(0,h-story,.139,width,.234,.392,'f4efe4')
            if width>3:
                side.block(0,.272,.059,width,.777,.23,second,b=side.f)
                side.block(0,h+.162,.026,width+.22,.364,.346,trim)
                side.block(0,h-.236,.077,width+.108,.208,.411,second,b=side.f)
                for s in (-1,1):side.block((width*.5-.231)*s,h*.5,.057,.393,h,.274,trim if high else second,b=side.f)
            if not major:continue
            if six:
                # Deep corners and horizontal ribbons observed in the
                # construction view. Finish colours are a game estimate.
                for k in range(1,n+1):
                    y=k*story
                    side.block(0,y,.191,width+.75,.195,.695,'ecede8')
                    side.block(0,y-.161,.202,width+.72,.097,.649,'595961',STEEL,b=side.f)
                    if south and width>20.:
                        for sign in (-1.,1.):
                            ww=pitch*1.83
                            xx=sign*(width*.5-ww*.5-.022)
                            side.block(xx,y,.548,ww+.48,.223,1.324,'ebe7df')
                            side.block(xx,y-.186,.433,ww+.287,.108,1.298,'645f5d',b=side.f)
                            if k<n:
                                side.block(xx,y+.68,.996,ww,1.198,.088,'384c56',(23.,.45))
                                side.block(xx,y+1.226,.991,ww+.085,.07,.134,'443e37',STEEL,b=side.f)
                                for j in range(6):side.block(xx+ww*(j/5-.5),y+.652,1.045,.043,1.184,.057,'514840',STEEL,b=side.f)
                                side.block(xx+sign*(ww*.5-.1),y+story*.51,.387,.251,story,.75,'504f50')
                side.block(0,h+.401,.066,width+.391,.363,.458,'474748')
                side.block(0,h+.643,.169,width+1.348,.174,1.126,'eeeae2')
                if south:
                    for sign in (-1.,1.):
                        xx=sign*width*.276
                        side.block(xx,h*.5,.091,.596,h,.315,'8c7969')
                        side.block(xx,h*.5,.273,.094,h,.116,'f7f3e5',STEEL,b=side.f)
            if spring:
                from spring_court import residence
                residence(side,width,h,n,story,seed)
            for k in range(1,n):
                if not high or k%3==0 or k in (1,2,n-1):
                    side.block(0,story*k,.121,width+.144,.212 if k in (1,n-1) else .104,.357,trim if not high or k%3 else second,b=side.f)
            if high and not six:
                for j in range(0,bays,4):
                    x=-width*.5+min(width-.69,(j+1.014)*pitch)
                    side.block(x,h*.499,.124,.613,h-.14,.47,second)
                    side.block(x+.16,h*.5,.38,.111,h,.092,trim,b=side.f)
                    if finish=='cap':
                        side.block(x,h-.914,.116,1.15,2.48,.66,second,b=side.f)
                        side.block(x,h+.29,.117,1.41,.282,.73,trim,b=side.f)
            # Actual projecting balconies at the street elevation and spaced
            # outdoor condensers. Side walls retain the varying facade shader.
            if abs(direction[1])>.63 or width>20:
                for j in range(bays):
                    x=(j+.5)*pitch-width*.5
                    if six and south and width>20. and (j<2 or j>=bays-2):continue
                    if (j+seed)%3==1 and (south or high):
                        for k in range(1,n):
                            bay(side,x,pitch*.951,k*story,story,.815 if spring else .528 if high else .714,second if high and j%2 else primary,trim,
                                rng.choice(['3c5056','4f5c59','6a7475','566967']),not high and rng.random()<.244)
                        side.block(x,h-.071,.314,pitch,.233,.958,trim,b=side.f)
                    else:
                        for k in range(1,n):
                            if b['name']!='幸福里三期' and (seed+j*5+3*k)%7<3:side.prop('aircon',x+.12*pitch,.211,k*story+.603,.786+((seed+k)%4)*.036,rank=3)
                    if j%5==2 and width>12:
                        side.beam((x-pitch*.388,.105,.171),(x-pitch*.388,h,.171),.047,'a5a09a',STEEL,side.detail,5)
            if shop:
                count=max(1,round(width/5.74))
                for j in range(count):
                    x=width*((j+.5)/count-.5)
                    side.prop('shopbase',x,.269,-.048,(width/count/4.64,.862,.82))
                    if jiaotong:
                        # A public clinic, confectionery, small groceries and
                        # family eateries face the west pavement, not the lane.
                        span=width/count
                        clinic=b['id'].startswith('f5cf9425')
                        if clinic:
                            if j==0:panel(side,'华星社区卫生所',0.,3.45,.563,width-.4,1.027,'f6f2e9','ac302c')
                            side.block(x,2.854,.932,span,.108,1.47,'8ac1c2',STEEL,b=side.f)
                        else:
                            labels=['家常菜','鲜果','卤味','便利店','家纺','早餐','烟酒','文具']
                            tones=['95382d','4f7750','805139','3c6662','924451','bd6e30','854336','396284']
                            k=(seed+j*5)%8
                            panel(side,labels[k],x,3.361,.563,span-.156,.923,tones[k])
                            if k%3:
                                side.block(x,2.781,1.149,span-.24,.109,1.657,tones[k],b=side.f)
                                for q in range(9):
                                    side.block(x+(q-4)*(span-.24)/9.,2.66,1.977,(span-.24)/9.,.317,.097,'eee4ce' if q%2 else tones[k],b=side.f)
                            if (j+seed)%3==0:side.prop('aircon',x+.942,.42,4.514,.944,rank=3)
                    else:side.board(32+(j+seed)%64,x,3.391,.57,width/count*.934,.97,1,.9)
                if b['name']=='欧亚之星快捷宾馆' and width>29.:
                    panel(side,'欧亚之星快捷宾馆',0,5.488,.842,17.12,1.792,'79504c','f4d3a0')
                if b['name'] in ('第一公馆','凤凰国际花园') and width>24.:
                    side.block(.0,4.778,.856,16.652,.49,3.994,'746459')
                    panel(side,b['name'],0,5.372,1.627,11.17,1.576,'695040','f1d5a7')
            elif not front and (south or width>w*.818):
                front=True
                front_stone(side,0,.083,3.24,primary,second,trim)
                if high and width>23.:
                    for xx in [-.345*width,.345*width]:front_stone(side,xx,.083,3.556,primary,second,trim)
                if b['name']=='光明大酒店':panel(side,b['name'],0,h+.386,.417,14.4,2.16,'6f372b')
def lake_gate(bake):
    lakeside.lake_garden(bake)
    o=Place(bake,LAKE,D,0)
    # Pale masonry, a pitched blue roof, rounded upper window and two long
    # diagonal planes flanking the glazed centre, as visible in the cover.
    cream='e7dcc8';tile='4e657c';sand='c4ab84';gold='d9b77b'
    for s in (-1,1):
        x=s*15.681
        o.block(x,4.361,-2.46,8.97,8.74,9.051,cream)
        solid_roof(o,8.921,-2.46,10.278,10.641,tile,3.14,x)
        o.block(x,.84,-2.485,9.128,1.549,9.158,'947c61')
        o.block(x,4.51,2.114,9.477,.48,.521,'c1a982')
        o.block(x,4.817,2.104,9.644,.201,.647,cream)
        for dx in (-3.897,-1.373,1.373,3.897):
            o.block(x+dx,4.896,2.212,.361,7.661,.595,sand)
            o.block(x+dx,8.389,2.26,.561,.373,.716,cream)
        for j in range(3):
            for y in (2.824,6.593):
                xx=x+(j-1)*2.63
                o.block(xx,y,2.143,1.881,2.758,.225,'39576a',GLASS)
                o.block(xx,y,2.344,.091,2.755,.193,'b2b6b0',STEEL,b=o.f)
                for height in (-1.397,.694,1.398):o.block(xx,y+height,2.354,2.036,.112,.228,'e7dbc7',b=o.f)
        o.coll_box(x,-2.46,8.963,9.064,8.95)
        for t in (-1,1):
            xc=9.523*s
            z=t*2.416
            o.beam((xc,.12,z),(xc,8.078,z),.559,cream,n=12)
            for y,r,h in [(.413,.854,.597),(.83,.699,.248),(7.858,.792,.346),(8.064,.897,.18)]:
                o.beam((xc,y-h*.5,z),(xc,y+h*.5,z),r,sand,n=12)
            o.bake.coll(o.pt(xc,z),.628,8.3)
        o.block(s*24.493,1.437,-.287,8.74,2.838,1.52,'a39277')
        o.block(s*24.493,2.896,-.268,8.88,.242,1.876,cream)
        o.coll_box(s*24.493,-.3,8.7,1.526,3.08)
        handrail(o,s*57.3,-.178,56.326,2.035,.124,sand)
        shutter(o,s*7.231,1.283,2.379,True)
        o.light(s*9.55,5.15,2.788,2)
    o.block(0,8.367,0.,22.118,.92,6.652,cream)
    o.block(0,8.764,.184,23.148,.412,7.11,'b19a78')
    o.block(0,10.345,0.,20.171,3.401,6.253,cream)
    o.block(0,10.416,3.198,15.914,2.678,.261,'385b70',GLASS)
    for j in range(-5,6):o.block(j*1.409,10.416,3.376,.105,2.784,.116,'d0c7b5',STEEL,b=o.f)
    solid_roof(o,12.137,0,23.434,7.86,tile,3.211)
    # Curved dormer and a double arch under the roof.
    for j in range(20):
        for z,r in [(3.591,3.3),(3.364,3.73)]:
            def q(i):return (r*cos(i*pi/20),11.131+r*.87*sin(i*pi/20),z)
            o.beam(q(j),q(j+1),.253,cream,n=7)
        o.m.tri(o.at(0,11.131,3.31),o.at(*q(j)),o.at(*q(j+1)),(o.d[0],0.,o.d[1]),'365564',GLASS)
    o.block(0,8.13,3.437,14.737,1.874,.416,'786247')
    o.block(0,8.142,3.668,14.512,1.598,.074,'483b31',STEEL)
    words(o,'观 湖 壹 号',0,8.148,3.731,9.87,1.497,'ffe1a3',.96,1)
    words(o,'观湖壹号',-24.493,1.567,.563,7.338,1.528,'f6d791',.84,1)
    words(o,'GUANHU  NO. 1',24.493,1.497,.563,7.751,1.112,'efce95',.724,2)
    paving(o,0,5.29,54.2,14.082,'b3aa98')
    paving(o,0,22.0,23.16,40.07,'bcb4a6')
    pedbridge(o,0,26.49,22.67,19.229)
    paving(o,0,51.86,23.11,28.641,'bdb6a7')
    for s in (-1,1):
        lakeside.lantern(o,s*11.95,9.157)
        lakeside.lantern(o,s*12.73,57.331)
        lakeside.urn(o,s*8.857,5.434)
        lakeside.urn(o,s*20.29,5.037)
        garden(o,s*16.55,8.233,9.419,5.27,2,'839054',flowers=True)
        for i in range(5):
            plant(o,s*(16.42+8.664*i),42.288,.92,-.068,'willow')
            o.prop('shrub',s*(16.42+8.664*i),40.721,.0,1.16)
        for k in [0,1,2,3]:
            x=4.221+s*.0+k*1.296
            o.prop('bollard',x*s,6.235,.153,.848)
            o.bake.coll(o.pt(x*s,6.235),.117,.917)
    # West pedestrian & vehicle exit faces the north-south service road.
    w=Place(bake,(2460.934,-1848.66),(-.99959,.02843),0)
    for s in (-1,1):
        w.block(s*7.125,2.528,0.,1.279,5.176,2.294,'b7a384')
        w.block(s*7.125,4.999,0.,1.839,.476,2.698,'dbc7a3')
        w.coll_box(s*7.125,0.,1.292,2.314,5.305)
        handrail(w,s*16.237,.0,16.859,1.915,.094)
    w.block(0.,5.376,0.,16.447,1.02,2.349,'947758')
    solid_roof(w,6.,0.,17.,3.099,tile,1.011)
    panel(w,'观湖壹号   西门',0,5.355,1.272,9.777,1.097,'6e523f','ffe2ad',.975,1)
    paving(w,0,-1.576,14.42,9.86)
    shutter(w,4.23,.717,3.98,True)
    w.light(0.,4.68,.0,2)
