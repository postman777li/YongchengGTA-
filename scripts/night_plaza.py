"""Zhongyuan North / Tuanjie West and the furnishing market.
Original modular elevations, columns, canopies, pedestrian passages and stalls.
Unknown shop tenants, fittings, lights and events are fictional."""
from streetfront import *
from cbd_scene import pairs,glasshouse,cap_details
from retail_scene import edge,illuminated
from commerce import YF,PARK0,PARK_D,D

DINING=['砂锅面','永城烧饼','鲜果茶','羊肉汤','面馆','炭火烤肉','大排档','老街小吃','酱香烤鱼','手工水饺','馄饨','手擀面','胡辣汤','水煎包']
FURNITURE=['灯饰','瓷砖','实木家具','卫浴','木门','全屋定制','墙布','门窗','沙发','地板','五金','厨电','窗帘']
COLOURS=['813023','273e42','995029','882e2f','3b4749','b04421','3d6055','354c5b','a1413e']
def row_elevation(bake,b):
    form=b['facade2']
    g=sh.orient_polygons(b['g'])
    c=g.centroid.coords[0]
    m=bake.cell(c,0)[0]
    f=bake.cell(c,2)[0]
    h=b['h'];levels=b['floors']
    faces=list(pairs(g))
    seed=stable_seed(b['id'][:8])
    if form=='buswest':
        from transport_hall import old_front
        old_front(bake,b,g,faces)
        return
    if form=='station_hall':
        from transport_hall import station
        station(bake,b,g,faces)
        return
    if form=='yifeng_hotel':
        glasshouse(g,m,f,-.26,h,levels,b['id'],'345060','a59685',1.93,.103,.24,.226)
        cap_details(m,g,c,h)
        for a,z,n,w in faces:
            o=Place(bake,mix(a,z,.5),n,0)
            for sd in [-1,1]:
                edge(o,sd*(w/2-1.75),h*.49,.213,3.68,h+.95,.688,'b4a591')
                edge(o,sd*(w/2-3.5),h*.5,.569,.344,h,.12,'aa754a')
                o.block(sd*(w/2-3.38),h*.5,.646,.12,h,.054,'ffb569',LIT)
            edge(o,0,h-.767,.27,w+.32,2.54,.686,'423e40')
            if n[1]<-.66:
                edge(o,0,2.627,.21,w,5.54,.665,'634c42')
                entrance(o,0,.584,11.72,.162)
                panel(o,'英顿酒店',0,5.33,.641,13.987,2.18,'53433a','fad49a')
                words(o,'英顿酒店',0,h-.619,.637,15.69,2.93,'ffe0b0',1.36)
            if n[0]>.68:panel(o,'英顿酒店',0,h-1.12,.704,13.9,3.115,'443d37','f3d9b8')
        return
    house=form.startswith('furniture') or form in ('localmall','trade')
    hall=form in ('furniture_hall','furniture_entry','yifeng_south')
    base=['d1c4b2','e1d4bf','ccbea9'][seed%3] if house else ['c7af94','b98967','c39476','a37760'][seed%4]
    if form=='spring_lane':base='d0a47a' if b['id'][-1]=='2' else 'b26e50'
    trim='464f59' if house else '45403c'
    m.poly(g,h,'9b9a93')
    best=max(faces,key=lambda e:e[3]*max(0,e[2][1] if form!='yifeng_south' else -e[2][1]))
    if form=='localmall':best=max(faces,key=lambda e:-e[3]*e[2][1])
    for info in faces:
        a,z,n,w=info
        o=Place(bake,mix(a,z,.5),n,0)
        edge(o,0,h*.489,.0,w,h+.72,.094,base)
        edge(o,0,h-.184,.0,w+.06,.442,.49,trim)
        if w<3.41:continue
        edge(o,0,4.365,.154,w,1.831,.354,trim)
        cells=max(1,round(w/(6.18 if house else 5.69)))
        spacing=w/cells
        for j in range(cells):
            xx=(j+.5-cells*.5)*spacing
            # Street flags and inset mullions sit in the foreground LOD only.
            edge(o,xx,1.85,.097,spacing-.31,3.46,.133,'27333b',o.f)
            for sd in (-1,1):
                o.f.face(o.pt(xx+sd*spacing*.233,.177),o.d,spacing*.451,.215,3.147,['324956','2e414d','535854'][(seed+j)%3],(25.,((j*7+seed)%17)/17.))
                if not j%3:o.f.face(o.pt(xx+sd*.18,.189),o.d,.046,1.,.834,'d3be98',STEEL)
            o.f.face(o.pt(xx,.186),o.d,spacing-.36,2.716,.064,'c8bfb2',STEEL)
            if j%2==0:edge(o,xx-spacing*.5+.115,2.124,.218,.268,4.531,.392,base,o.f)
            names=FURNITURE if house else DINING
            if form=='localmall':names=['生鲜','日用百货','茶叶','精品水果','面点']
            if form=='trade':names=['办公用品','箱包','五金','服饰','日用百货','超市','童装']
            shade=COLOURS[(j*5+seed)%len(COLOURS)]
            label=names[(j*3+seed)%len(names)]
            o.f.face(o.pt(xx,.345),o.d,spacing-.11,3.643,1.414,shade,STEEL)
            if w>9.7:words(o,label,xx,4.37,.373,min(spacing-.46,1.12*len(label)),.975,'fff0cc',.96)
            if form in ('spring_lane','market_lane','trade','localmall','furniture'):
                from spring_court import shop_fitting
                shop_fitting(o,xx,spacing,h,shade,label,j,seed,form)
            if not house:
                o.block(xx,3.546,.711,spacing-.061,.132,1.295,shade,STEEL,b=o.f)
                o.block(xx,3.433,1.327,spacing-.128,.143,.073,'ffce7c',LIT,b=o.f)
                if j%2:o.prop('lantern',xx-spacing*.403,1.196,3.222,.66,rank=2)
        if not (hall and info==best):
            for k in range(levels-1):
                rise=(h-5.6)/(levels-1)
                y=5.35+rise*(k+.5)
                o.m.face(o.pt(0,.083),o.d,w-.51,y-rise*.318,rise*.636,'344858' if house else '3b4749',GLASS)
                for j in range(cells):
                    xx=spacing*(j+.5-cells/2)
                    o.f.face(o.pt(xx,.151),o.d,.094,y-rise*.32,rise*.64,'a79a89',STEEL)
                    o.f.face(o.pt(xx-spacing*.5+.237,.159),o.d,.56,y-rise*.49,rise*.98,base,STEEL)
            for j in range(cells+1):
                if j%3:continue
                edge(o,(j-cells*.5)*spacing,2.65+h*.5,.234,.447,h-4.898,.66,trim,o.f)
        else:
            title='欧蓓莎国际商城' if house else '创本活力城'
            highlight='a53927' if house else '97633f'
            edge(o,0,h*.5+2.356,.233,w+.305,h-4.81,.591,'d9d5c9' if house else '54453b')
            for j in range(cells+1):
                edge(o,(j-cells/2)*spacing,h*.5+2.384,.532,.095,h-5.08,.124,'9f988b',o.f)
            for k in range(3):edge(o,0.,6.4+k*3.08,.586,w,.057,.045,'8c8a80',o.f)
            edge(o,0,h-2.424,.593,w,4.633,.581,highlight)
            words(o,title,0,h-2.363,.949,min(w-.98,5.7*len(title)),3.64,'fff4dc',1.127)
            edge(o,0,4.99,.648,14.33,9.89,1.14,trim)
            entrance(o,.0,1.224,12.443,.138)
            for j in range(9):o.m.face(o.pt((j-4)*1.484,1.226),o.d,1.32,3.762,5.535,'335369',GLASS)
            for sd in [-1,1]:
                pos=sd*w*.311
                if w>48:illuminated(o,pos,9.663,.76,min(18.,w*.246),7.788,2. if sd==1 else 4.)
                edge(o,sd*7.167,5.178,1.323,.571,10.624,.763,highlight)
        if form=='localmall' and info==best:
            panel(o,b['name'],0,h-2.499,.745,min(27.1,w-.31),3.034,'992c34','fff8eb',1.12)
        elif form=='trade' and info==best and w>14. and b['id'][:8] in ('123e9d5a','88986b94','dd7cc276'):
            panel(o,'欧亚商贸城',0,h-1.668,.832,12.34,2.16,'51443c','f7dc98',.93,1)
        if not house or hall:
            o.block(.0,h-.463,.311,w,.071,.076,'f7b446' if not house else 'f1dec8',LIT,b=o.f)

def stage(bake):
    o=Place(bake,off(YF,D,-39.,-175.),rev(D),0)
    o.step(0,1.76,20.,7.68,.841,c='443c39')
    for j in range(4):
        o.step(0,5.71+j*.37,10.6,.39,.733-j*.152,c='8e8984')
    # Backdrop and open-sided truss. Keep the stage accessible from the steps.
    o.block(0,4.366,-1.725,19.42,7.965,.621,'2b3036')
    o.coll_box(0,-1.725,19.42,.61,8.21)
    illuminated(o,.0,4.446,-1.296,15.573,5.449,6.074)
    o.block(0,8.375,1.89,20.44,.354,8.32,'313339',STEEL)
    for sd in [-1,1]:
        for z in [-1.332,5.112]:
            for u in (-.178,.178):
                o.beam((9.365*sd+u,.164,z),(9.365*sd+u,8.27,z),.048,'b4b1aa',STEEL,o.f)
            for k in range(17):
                dx=.178*(1 if k%2 else -1)
                o.beam((9.365*sd+dx,.19+.463*k,z),(9.365*sd-dx,.653+.463*k,z),.026,'c4c4b9',STEEL,o.f)
            o.bake.coll(o.pt(9.365*sd,z),.213,8.415)
        edge(o,8.49*sd,2.003,4.776,1.041,2.343,1.044,'27272a')
        for y in [1.524,2.496]:o.beam((sd*8.49,y,5.22),(sd*8.49,y,5.324),.385,'13171b',m=o.f,n=14)
        o.coll_box(sd*8.49,4.776,1.05,1.,3.12)
        o.light(sd*6.,6.703,3.,4)
    panel(o,'亿丰不夜城',0,8.642,5.971,14.05,1.973,'612520','ffda7c',1.31,1)
def food_lane(bake):
    o=Place(bake,YF,D,0)
    for z in (-198.,-118.,-38.,42.,122.):
        paving(Place(bake,o.pt(0,z),D,0),0,0,145.,80.06,'a6a197',.154)
    for i in range(6):
        q=Place(bake,o.pt(0,-137.+i*42),D,2)
        for x in [-8.04,-3.61,3.61,8.04]:
            q.slab(x,.168,0.,.187,41.99,'7b7468')
        for j in [-1,0,1]:
            z=j*9.13
            last=None
            for k in range(17):
                x=19.67*(k/16-.5)
                y=5.994+1.547*(x/9.774)**2
                s=(x,y,z)
                if last:q.beam(last,s,.022,'373432',m=q.f,n=4)
                if k%2==1:
                    q.prop('lantern',x,z,y-.64,.642,rank=2)
                    q.beam((x,y-.39,z),s,.011,'2d312e',m=q.f,n=4)
                else:q.f.sphere(q.at(x,y-.109,z),.103,.146,.103,'ffd28b',LIT,6,4)
                last=s
        for sd in (-1,1):
            for j in (-1,1):
                x=5.782*sd
                z=j*5.769+sd*1.83
                d=(-D[1]*sd,D[0]*sd)
                s=Place(bake,q.pt(x,z),d,2)
                idx=i*4+(j+1)+(sd+1)//2
                s.prop(('griddle','noodle_cart','syrup')[idx%3],.0,.0,.16,1.045)
                s.coll_box(0,0,2.235,1.21,1.182)
                s.prop('stool',1.484,.0,.16,.865,col='b84020',rank=3)
                s.bake.coll(s.pt(1.484,0),.16,.56)
                s.prop('basket',-1.487,.0,.168,.914,col='366840',rank=3)
                s.bake.coll(s.pt(-1.487,0),.243,.431)
                if idx%3!=2:bake.meta['fx'].append([*pt(s.pt(-.178,.0)),1.48,'steam',.458])
                bake.meta['actor'].append([*pt(s.pt(0,-1.153)),.164,*pt(s.d,5),'vendor',idx%7])
                if idx%3==0:bake.meta['actor'].append([*pt(s.pt(.683,1.541)),.164,*pt(rev(s.d),5),'shopper',idx%7])
                if j==1:s.light(.0,2.456,.894,4)
    for j in range(6):
        for sd in [-1,1]:
            q=Place(bake,o.pt(36.32*sd,-116.+42.*j),D,2)
            q.slab(0.,.163,0.,60.,3.782,'79746d')
            for k in [-1.,1.]:q.slab(0.,.169,k*1.865,59.99,.156,'b4aca1')
            for x in (-21.,0.,21.):
                q.prop('park_lamp',x,3.029,.157,.943)
                bake.coll(q.pt(x,3.029),.151,4.16)
                q.prop('seat',x-1.8,3.02,.154,.882,q=-1)
                q.coll_box(x-1.8,3.02,1.68,.593,.949)
    # The north apron is wider than the lanes. It has a stage, trees,
    # an unobstructed pedestrian approach and a two-sided destination board.
    stage(bake)
    for x in (-2.125,1.161):bake.meta['park_walk'].append([pt(o.pt(x,j)) for j in (-151.,-100.,-36.,20.,89.,154.)])
    for z in (-116.,-74.,-33.,8.,51.,93.):bake.meta['park_walk'].append([pt(o.pt(-66.,z)),pt(o.pt(66.,z))])
    g=Place(bake,o.pt(0,-232.),rev(D),0)
    for sd in (-1,1):
        for j in range(3):
            garden(g,(21.1+j*19.9)*sd,0.,14.09,4.3,2,'708a53',flowers=True)
        for z in [0,-22.56,-43.1]:
            g.prop('lamp',sd*12.12,z,.16,.869,rank=6)
            bake.coll(g.pt(sd*12.12,z),.144,5.7)
            g.light(sd*12.12,7.13,z,0)
        edge(g,sd*8.209,4.12,.0,1.245,8.449,1.587,'5b3d31')
        edge(g,sd*8.209,1.216,.0,1.691,2.477,1.884,'a5937d')
        g.coll_box(sd*8.209,0,1.635,1.855,8.535)
        g.block(sd*8.209,5.093,.816,.186,4.936,.092,'ffba51',LIT)
    edge(g,.0,8.2,.0,19.,2.94,1.825,'4b3530')
    for side in (1,-1):words(g,'亿丰广场',0.,8.268,.942*side,12.312,2.17,'ffd88d',1.363,1,side)
    edge(g,0,9.82,0,21.01,.48,2.64,'765540')
    for p,s in ((9.588,1.),(6.793,.94)):g.block(0,p,1.091,19.88*s,.113,.12,'ffd18b',LIT)

def park_square(bake):
    o=Place(bake,PARK0,PARK_D,0)
    paving(o,0.,0.,92.,83.,'c8bdaa',.155)
    for sd in (-1,1):
        # The cross-axis continues through the planted quadrants.
        paving(o,sd*76.,.0,60.03,16.,'b6b09f',.155)
        paving(o,0.,sd*81.75,17.,80.54,'b6b09f',.155)
        for x in (-4.69,4.69):
            o.slab(x,.164,sd*81.75,.29,80.43,'897c6e')
            o.slab(sd*76.,.164,x,59.93,.29,'897c6e')
        for i in (0,1,2,3):
            for s in (-1,1):
                x=sd*(13.99+i*8.921)
                z=s*38.397
                garden(o,x,z,7.06,3.34,1,'6d8849',flowers=i%2==1)
                o.prop('seat',x,z-s*2.45,.163,.985,q=-s)
                o.coll_box(x,z-s*2.45,1.79,.617,.96)
        for s in (-1,1):
            for j in range(9):
                x=sd*12.57;z=s*(47.82+8.83*j)
                plant(o,x,z,1.039,.066,'plane')
                if j%3==0:
                    o.prop('park_lamp',sd*7.13,z,.161,1.135)
                    bake.coll(o.pt(sd*7.13,z),.154,4.31)
                    o.light(sd*7.13,4.26,z,1)
            for j in range(7):
                x=sd*(49.+j*8.3);z=s*11.
                plant(o,x,z,1.056,.051,'plane')
                if j%2==0:
                    o.prop('park_lamp',x,s*6.9,.16,.99)
                    bake.coll(o.pt(x,s*6.9),.128,4.103)
                    o.light(x,4.,s*6.93,1)
            for j in range(3):
                z=s*(52.+j*25.)
                garden(o,sd*38.,z,32.47,4.73,4,'7c9459',y=.086,flowers=True)
                garden(o,sd*85.,z,28.51,4.73,4,'7c9459',y=.086)
            q=Place(bake,o.pt(62.*sd,s*68.),PARK_D,2)
            paving(q,0.,0.,5.48,108.,'ad9c89',.151)
            for j in range(6):
                plant(q,5.271*sd,(j-3)*16.,.81,.016,'poplar')
    for s in (-1,1):
        for path in [[(3.267*s,-111.),(3.267*s,124.)],[(-104.,2.619*s),(100.,2.619*s)],[(62.*s,-111.),(62.*s,120.)]]:
            bake.meta['park_walk'].append([pt(o.pt(x,z)) for x,z in path])
    # Cast stone paving bands. Nothing above the central square is inferred
    # from the name of the park alone.
    for j,r in enumerate([4.08,5.0,10.2,18.74,20.25,25.548,32.54]):
        band(o.m,o.p,r,r+.49,.165,.165,'92836c' if j%2 else 'a79b86',count=64)
    for s in (-1,1):
        for k in range(4):
            o.slab(s*(34.43+k*2.123),.164,0.,.316,70.,'968574')
    q=Place(bake,o.pt(-11.99,108.7),PARK_D,0)
    q.block(0.,.893,0,11.735,1.948,1.307,'8b7668')
    q.block(.431,1.287,.332,12.95,2.067,.643,'c4b29b')
    q.coll_box(.0,.0,12.93,1.38,2.34)
    words(q,'凤舞广场',0,1.455,.679,7.206,1.33,'963225',.23,1)
    garden(q,.0,1.899,13.84,2.22,0,'739144',flowers=True)
    for s in (-1,1):q.light(s*4.62,.442,1.533,1)

def hotel(bake):
    # The lobby extends from the midpoint of the curved north wall.
    o=Place(bake,(5195.,-2957.7),rev(D),0)
    edge(o,0,4.194,.168,19.84,8.774,1.82,'2b3849')
    o.coll_box(0,.341,19.7,1.51,7.)
    entrance(o,0,1.109,10.14,.162)
    for sd in (-1,1):
        for j in range(4):
            edge(o,sd*(5.784+j*.926),4.258,1.214,.347,8.655,.341,'b39464')
        o.light(sd*5.204,3.081,3.18,1)
        garden(o,sd*14.67,3.21,7.962,2.144,1,'77914a',flowers=True)
    edge(o,0,4.043,3.298,18.14,.557,5.071,'253044')
    o.block(0,3.811,5.842,17.87,.072,.088,'ffce80',LIT)
    words(o,'希尔顿欢朋酒店',0,6.597,1.149,10.66,1.614,'fff6d7',1.198)
    words(o,'城市之星  8号楼',0,5.026,1.15,7.91,.883,'d6bc8f',.889)
    paving(o,0,9.,36.05,16.415,'b5b4ab',.166)
    q=Place(bake,(5189.68,-2926.68),D,0)
    panel(q,'希尔顿欢朋酒店',0,54.483,.946,29.587,4.167,'213349','faf4dc',1.22)
    q=Place(bake,(5218.74,-2934.91),(.98876,.14949),0)
    panel(q,'欢朋酒店',0.,53.521,1.025,16.657,4.381,'263954','f4f5ec',1.025)
def run(bake,entries,register):
    park_square(bake)
    hotel(bake)
    food_lane(bake)
    o=Place(bake,(5765.74,-1847.73),(.0201,.99979),0)
    paving(o,0,17.128,89.6,35.839,'b8b0a2')
    for s in [-1,1]:
        for x in (16.,34.):
            garden(o,x*s,21.364,11.895,2.444,2 if x>25. else 0,'769752',flowers=True)
        for j in range(5):
            o.prop('bollard',s*(5.746+1.855*j),13.86,.162,.931)
            bake.coll(o.pt(s*(5.746+1.855*j),13.86),.146,.816)
    for name,cat,p,yaw,desc,keys,short,tilt in [
        ('凤舞广场','地标',off(PARK0,PARK_D,-1.57,121.35),320.7,'团结西路北、雪枫北路东，东边是城市之星。','广场 绿地 团结西路 天润城','凤舞广场',-.066),
        ('永城希尔顿欢朋酒店','商业',(5185.64,-2983.69),153.2,'创本城市之星 8 号楼。具体楼体和门厅位置为估测。','希尔顿酒店 欢朋酒店 城市之星8号楼 中原北路','欢朋酒店',-.199),
        ('亿丰广场','商业',off(YF,D,.0,-248.),181.7,'团结西路以南，中原北路西侧的夜市与商业街。','永城亿丰广场 特色餐饮街 中原北路588号','亿丰广场',-.231),
        ('亿丰不夜城','商业',off(YF,D,.36,-149.),187.7,'向南穿过摊位和横巷可以走到创本活力城。','夜市 美食街 亿丰广场 餐饮示范街','亿丰夜市',-.092),
        ('英顿酒店','商业',(5221.01,-2654.64),171.,'亿丰广场北侧。酒店轮廓按体量估配。','酒店 亿丰','英顿酒店',-.218),
        ('创本活力城','商业',off(YF,D,.614,83.493),245.9,'亿丰南段，两侧临街商业区。','购物 亿丰广场','活力城',-.174),
        ('欧蓓莎国际商城','商业',(5767.74,-1816.71),349.,'建设路北侧，文化路西。家居建材卖场与街铺。','欧蓓莎 欧贝莎 家居建材 家具城 国际商城','欧蓓莎',-.182)]:
        register(entries,name,cat,p,yaw,desc,keys,1,short)
        entries[-1].update(tilt=tilt,approximate=True)



