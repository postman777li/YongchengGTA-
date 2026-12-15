"""Two unrelated coach terminals. All visible coaches have live parking
records. Railings stop short of the vehicle exits on both sides of the street."""
from streetfront import *
from retail_scene import edge
from avenue_plan import D

def station(bake,b,g,faces):
    h=b['h']
    anchor=max(faces,key=lambda r:r[3]*r[2][1])
    bake.cell(g.centroid.coords[0],0)[0].poly(g,h,'848b8d')
    for info in faces:
        a,b0,n,w=info
        q=Place(bake,mix(a,b0,.5),n,0)
        edge(q,.0,h*.5,.0,w,h+.23,.094,'e2e3d6')
        edge(q,.0,h-.346,.115,w+.32,.466,.416,'b5b8b8')
        if info!=anchor:
            for y in [2.,5.612]:
                for i in range(max(1,int(w/4.))):
                    x=w*((i+.5)/max(1,int(w/4.))-.5)
                    q.m.face(q.pt(x,.08),n,2.41,y-1.022,2.044,'435767',GLASS)
                    edge(q,x,y,.109,.084,2.049,.116,'a7b0b6',q.f)
            continue
        for i in range(20):
            x=w*((i+.5)/20.-.5)
            for y in (1.823,5.236):
                q.m.face(q.pt(x,.092),q.d,w/20.-.138,y-1.559,3.118,'385361',GLASS)
            edge(q,x,2.57,.111,w/20.-.061,.104,.152,'c5c3ba',q.f)
        for s in [-1,1]:
            for j in (1.,2.,3.):
                edge(q,s*6.68*j,3.46,.306,.73,7.28,.83,'e4e4df')
            entrance(q,s*4.42,.257,6.282,.143,False)
            edge(q,s*8.792,2.335,4.471,.458,4.79,.461,'b2b3ac')
            q.coll_box(s*8.792,4.471,.476,.476,4.659)
            q.light(s*5.8,3.729,3.576,1)
        edge(q,0,4.592,2.373,27.431,.455,5.561,'afafa9')
        edge(q,0,4.59,5.193,27.49,.492,.153,'823439')
        edge(q,.0,7.568,.217,w+.27,2.066,.682,'eeeae1')
        words(q,'永城客运站',.0,7.651,.619,13.659,1.807,'b4362f',.872)
        panel(q,'候车厅',.0,3.795,2.142,5.516,.932,'284e69','f6f5f0')
        panel(q,'售票处',-15.4,3.973,.621,5.17,.849,'324961','fffdfa')

def coach(o,x,z,colour,q=1):
    o.prop('shuttle',x,z,.159,1.,q=q,col=colour,rank=2)
    o.bake.parked(o.pt(x,z),o.facing(q),6.354,2.151,2.874,'shuttle')
    o.slab(x,.169,z-3.884*q,3.395,.113,'efede2')
    for s in (-1,1):o.slab(x+1.7*s,.171,z,.119,7.875,'ecead6')
def layby(bake):
    o=Place(bake,(4535.,-1191.),D,0)
    paving(o,0,43.82,51.9,75.,'a19b91',.159)
    for dx in [-17.84,-13.74,11.17,15.47,19.94]:
        coach(o,dx,21.414,['dec398','f3e6c9','e0ceaa','e6cc99','ecddc5'][round(dx)%5])
    for side in [-1,1]:
        for i in range(3):
            s=side*(8.37+i*3.04)
            o.prop('seat',s,12.509,.165)
            o.coll_box(s,12.509,1.952,.652,.956)
        garden(o,side*20.,55.644,4.94,27.602,3,'798f4f',flowers=True)
        edge(o,side*7.953,2.313,69.721,.949,4.716,1.243,'b5b3a5')
        o.coll_box(side*7.953,69.721,.955,1.261,4.681)
        handrail(o,side*16.25,69.734,15.875,1.882,stone='b0afa1')
        o.prop('lamp',side*15.84,44.75,.16,.823,rank=6)
        bake.coll(o.pt(side*15.84,44.75),.143,6.121)
        o.light(side*15.84,6.642,44.45,0)
    panel(o,'永城客运站',0.,4.804,69.761,17.13,1.339,'375b75','f6f1df')
    for dx in [-6.2,4.316]:
        bake.meta['park_walk'].append([pt(o.pt(dx,j)) for j in (12.5,33.,63.,75.5)])
    for side in [-1.,1.]:
        o.slab(side*5.378,.167,47.827,.169,32.11,'e5cb7b')
    # Ibis facing Xuefeng North, outside the west of the yard.
    p=Place(bake,(4481.14,-1167.26),(-.9874,-.158),0)
    panel(p,'宜必思酒店',0.,12.15,.773,16.42,2.48,'ae3631','fff8e9',1.125)
    entrance(p,.0,.49,6.094,.149)
    o=Place(bake,(4533.,-1228.27),(.196,-.9806),0)
    panel(o,'农业嘉苑',0.,5.823,.886,14.64,1.689,'6b5644','f6e0b1',.884,1)
def spring(bake):
    # The shopping passage opens to the west and has a second line of
    # shopfronts perpendicular to Xuefeng North Road.
    anchor=(4541.34,-1547.26)
    q=Place(bake,anchor,D,0)
    from spring_court import inner
    inner(q)
    paving(q,.0,-5.122,16.96,65.29,'bcb8aa')
    paving(q,53.769,-11.103,91.75,11.433,'a79c91')
    for s in [-1,1]:
        q.slab(s*4.191,.171,-4.838,.298,63.456,'926e55')
        edge(q,5.072*s,3.74,9.733,.877,7.656,.881,'754237')
        edge(q,5.072*s,.501,9.733,1.546,.979,1.55,'bca894')
        edge(q,5.072*s,7.548,9.733,1.636,.512,1.866,'cac1aa')
        q.coll_box(5.072*s,9.733,1.432,1.432,7.933)
        q.prop('lantern',s*4.18,10.373,5.305,.744)
        q.prop('park_lamp',s*3.67,-8.14,.161,.981)
        bake.coll(q.pt(s*3.67,-8.14),.171,4.112)
        q.light(s*3.67,3.631,-7.91,3)
    panel(q,'上海风情街',0,6.932,9.855,9.745,1.376,'4a4039','f5d698',1.17,1)
    for s in [-1,1]:
        q.beam((0,7.894,9.734),(s*5.646,7.492,9.734),.145,'ae845b',STEEL)
    q=Place(bake,(4525.21,-1559.02),(-.989,-.148),0)
    panel(q,'上海风情街',0.,9.267,.489,17.426,2.343,'803b29','fbe4b3',1.04,1)
    for i in range(5):
        edge(q,(i-2)*3.478,4.138,2.971,.352,8.434,.42,'caa57c')
        q.coll_box((i-2)*3.478,2.971,.352,.44,8.53)
    edge(q,.0,7.73,1.497,15.419,.581,4.04,'5c4239')
    paving(q,0,3.84,52.353,7.132,'baa88e')
    bake.meta['park_walk'].append([pt(q.pt(-25.,4.734)),pt(q.pt(24.,4.734))])
def run(bake,entries,register):
    layby(bake)
    spring(bake)
    old_yards(bake)
    for name,cat,p,yaw,desc,keys,short,tilt in [
        ('永城汽车站','交通',(-3559.,-635.),174.1,'老城淮海路与解放路交叉口以西，北面对着第二发车区。','老城汽车站 西城汽车站 老汽车站 西城区 车站','永城汽车站',-.271),
        ('永城汽车站第二发车区','交通',(-3571.176,-633.466),17.,'淮海路北侧，解放路西。','老城 客运 淮海路 汽车站','第二发车区',-.163),
        ('老城汽车站发车场','交通',(-3599.327,-552.647),232.,'淮海路南侧。场内中巴可驾驶。','老城汽车站 中巴','发车场',-.053),
        ('永城客运站','交通',off((4535.,-1191.),D,-1.99,41.76),13.,'农业嘉苑后，西临雪枫路，东临铁北一巷。可在站内驾驶中巴。','雪枫路客运站 新城客车站 汽车站 车站 中巴','永城客运站',-.062),
        ('上海风情街','商业',(4536.48,-1524.53),4.84,'长寿东路南侧，沿雪枫北路到上海春天。','上海春天 上海风情街 雪枫北路 妙沏市集农贸市场','上海风情街',-.214),
        ('宜必思酒店','商业',(4464.15,-1173.81),106.87,'雪枫路东，汽车站西侧。','客运站 雪枫路 宜必思','宜必思酒店',-.291)]:
        register(entries,name,cat,p,yaw,desc,keys,1,short)
        entries[-1].update(approximate=True,tilt=tilt)

def old_front(bake,b,g,faces):
    h=b['h']
    k=b['id'].startswith('8d2287e5')
    bake.cell(g.centroid.coords[0],0)[0].poly(g,h,'8e8880')
    for a,z,n,w in faces:
        o=Place(bake,mix(a,z,.5),n,0)
        edge(o,0,(h-.23)*.5,.0,w,h+.35,.107,'d3cdbc' if k else 'd0c9b9')
        for dx in (-w/2+.249,w/2-.249):
            edge(o,dx,h*.5,.082,.51,h+.083,.306,'bbc4bc')
        edge(o,.0,h-.368,.093,w+.038,.267,.329,'386963')
        if w<4.:continue
        count=max(1,round(w/3.21))
        for j in range(count):
            x=w*((j+.5)/count-.5)
            for floor in range(3):
                y=1.751+h/3*floor
                o.m.face(o.pt(x,.088),o.d,w/count-.406,y-1.003,1.878,'36505b',GLASS)
                edge(o,x,y-.029,.111,.084,1.935,.062,'cad2cf',o.f)
                edge(o,x,y+.284,.119,w/count-.396,.076,.063,'bdc6c2',o.f)
            if j%3==1:unit_ac(o,x,h-3.042,.128)
        if k and n[1]<-.65 and w>20.:
            for i in [-1,1]:
                entrance(o,i*4.5,.189,7.47,.144,False)
                o.light(i*4.125,3.161,2.433,1)
            edge(o,.0,3.745,1.996,19.417,.415,4.313,'e5dbbe')
            edge(o,.0,3.709,4.165,19.438,.503,.178,'286b6b')
            edge(o,.0,h-.018,.191,22.27,2.339,.728,'f1eedc')
            words(o,'永城汽车站',.0,h+.173,.583,16.242,1.838,'bc372b',.844,1)
            panel(o,'候车厅',4.416,4.406,2.827,6.542,1.11,'256c67','ffffee')
            panel(o,'售票处',-4.416,4.406,2.827,6.542,1.11,'256c67','ffffee')
        elif not k and n[0]>.88 and w>34.:
            panel(o,'永城汽车站',0,4.078,.391,15.621,1.623,'2e7167','e5f2db')
            entrance(o,0,.14,7.66,.145)
        elif k and n[1]>.76 and w>25.:
            panel(o,'永城汽车站',0,4.669,.463,12.938,1.75,'1f6969','f7ece1')
            entrance(o,0,.149,6.358,.152)
def old_yards(bake):
    o=Place(bake,(-3596.5,-563.),(.279,-.96029),0)
    paving(o,.0,0.,33.3,52.9,'a8a39c')
    paving(o,.0,37.44,9.656,22.053,'958f87',.161)
    for j in range(4):
        coach(o,1.608+j*3.994,-15.7,'eeeeef' if j%2 else 'b9d7d7')
    for s in [-1,1]:
        o.prop('park_lamp',s*11.167,14.965,.158,1.184)
        o.light(s*11.167,4.093,14.965,1)
        bake.coll(o.pt(s*11.167,14.965),.156,4.39)
    q=Place(bake,(-3562.5,-657.),(-.27,.96286),0)
    paving(q,.0,-.61,16.,43.53,'aaa49c')
    for j in [-1,0,1]:coach(q,j*4.423,-10.31,'dfe2d3' if j else 'd0e0e3')
    for s in [-1,1]:
        edge(q,6.291*s,2.54,13.736,.841,5.31,.861,'e5ded0')
        q.coll_box(6.291*s,13.736,.861,.898,5.28)
        q.light(6.291*s,4.11,14.34,1)
    panel(q,'永城汽车站  第二发车区',0.,5.107,13.807,14.72,1.396,'326768','fffbdc',1.038)
