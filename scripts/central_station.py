"""Mangdang Road coach station. The west lot, shopping lane and road
entrance share the underlying metric grid. Refer to 街区复核 for estimates."""
from streetfront import *
from retail_scene import edge
from cbd_scene import pairs
from transport_hall import coach
E=(.98766,.15643)
A=(3269.62,-708.88)
B=(3238.81,-715.28)
def terminal(bake,b):
    g=b['g']
    m=bake.cell(g.centroid.coords[0],0)[0]
    h=b['h']
    m.poly(g,h,'979795')
    for a,z,n,w in pairs(g):
        o=Place(bake,mix(a,z,.5),n,0)
        o.block(.0,(h-.145)*.5,.0,w,h+.43,.114,'ad5946',BRICK)
        edge(o,0.,h-.158,.073,w+.094,.384,.426,'e0e0d3')
        count=max(1,round(w/3.1))
        if w<3.4:continue
        for j in range(count):
            x=w*((j+.5)/count-.5)
            for y in (2.387,7.764):
                edge(o,x,y,.128,w/count-.364,3.456,.179,'d7d6c9',o.f)
                o.m.face(o.pt(x,.23),n,w/count-.477,y-1.637,3.251,'415463',GLASS)
                edge(o,x,y+.082,.246,.096,3.241,.064,'b0b5b2',o.f)
                edge(o,x,y+.673,.248,w/count-.48,.079,.071,'aeb1a9',o.f)
        for y in [.37,4.874,5.5,9.877]:
            edge(o,0,y,.148,w,.247,.4,'e6d6c0' if y>1. else '8c7c75')
    # Central glazed frontage and rounded brick corner; letter proportions
    # follow the station name rather than reproducing advertising imagery.
    o=Place(bake,A,E,0)
    edge(o,0.,6.,.185,34.39,12.541,1.11,'603331')
    for i in range(17):
        x=(i-8)*1.968
        for j in range(4):
            o.m.face(o.pt(x,.777),E,1.85,.372+j*2.725,2.544,'405564' if (i+j)%7 else '354b58',GLASS)
        edge(o,x-.924,5.792,.793,.111,11.188,.097,'c6c6c0',o.f)
    for j in range(5):edge(o,0,.305+j*2.725,.794,33.31,.164,.161,'d9d1be')
    for s in (-1,1):
        entrance(o,5.277*s,.874,9.713,.152,False)
        for k in (7.47,15.36):
            x=k*s
            o.beam((x,.0,5.674),(x,5.74,5.674),.347,'9da6a1',STEEL,n=12)
            o.beam((x,.0,5.674),(x,.643,5.674),.532,'6b605b',n=12)
            o.bake.coll(o.pt(x,5.674),.396,5.67)
            o.light(x,4.79,5.159,1)
        panel(o,'售票厅' if s==1 else '出站口',s*26.851,5.297,.547,8.921,1.373,'653631','fff2d1',1.06)
        entrance(o,s*26.851,.362,6.361,.171,True)
    edge(o,.0,5.451,2.927,37.051,.588,8.234,'726563')
    o.block(.0,5.764,6.971,36.843,.134,.145,'e5bf80',LIT)
    # Stepped horizontal overhangs over a half-drum at the south end.
    for j in range(13):
        a=(j/13.-.5)*math.pi
        z=((j+1.)/13.-.5)*math.pi
        p=o.pt(-27.415+math.sin(a)*8.38,-.63+math.cos(a)*8.38)
        q=o.pt(-27.415+math.sin(z)*8.38,-.63+math.cos(z)*8.38)
        t,d,w=line(p,q)
        u=Place(bake,t,d,0)
        u.block(0.,8.573,0.,w+.144,5.627,.329,'a85341',BRICK)
        u.m.face(u.pt(0,.188),u.d,w-.085,6.283,3.161,'4c4646',GLASS)
        for y in (5.73,9.803,11.379):
            edge(u,0.,y,.127,w+.227,.32,.755,'bfaca0')
    centre=o.pt(-27.415,-.63)
    o.m.poly(Point(centre).buffer(8.42,quad_segs=16),11.506,'7a7470')
    o.m.poly(Point(centre).buffer(8.42,quad_segs=16),5.905,'beb9af')
    for y in [11.371,12.418]:edge(o,0,y,.586,34.851,.442,1.637,'d4c2b2')
    panel(o,'永城市中心汽车站',0,12.056,1.439,31.482,2.763,'66362f','ffe8b7',1.254,1)
    words(o,'候车大厅',0,4.329,.94,9.617,1.322,'f3e3b4',1.248)
    q=Place(bake,B,rev(E),0)
    for x in (-25.,-12.,.0,12.,25.):
        entrance(q,x,.271,5.237,.157,False)
        edge(q,x,4.311,3.021,12.62,.312,6.177,'b8bbad')
        panel(q,'乘车区',x,3.866,5.981,4.931,.874,'345470','fef0d4')
def square(bake):
    o=Place(bake,A,E,0)
    paving(o,.0,23.985,73.,47.99,'bcb5a9',.16)
    for x in (-28.,-21.,21.,28.):
        o.slab(x,.172,22.582,.325,44.,'918272')
        o.prop('seat',x,10.1,.166)
        o.coll_box(x,10.1,1.886,.58,.872)
    for sd in (-1,1):
        for z in [19.3,34.2]:
            garden(o,sd*30.,z,4.716,12.744,2,'748d4e',flowers=True)
            o.prop('lamp',sd*25.222,z,.16,.904,rank=6)
            bake.coll(o.pt(sd*25.222,z),.135,6.92)
            o.light(sd*25.222,6.963,z,0)
        for i in range(11):
            x=sd*(4.287+i*1.812)
            o.prop('bollard',x,14.216,.166,.932)
            bake.coll(o.pt(x,14.216),.162,.774)
        for v in [-2.18,2.041]:
            bake.meta['park_walk'].append([pt(o.pt(sd*32.,v+27.1)),pt(o.pt(sd*4.628,v+27.1)),pt(o.pt(sd*2.948,v+23.1)),pt(o.pt(sd*2.68,5.0))])
    q=Place(bake,B,E,0)
    paving(q,33.2,-41.12,132.5,82.246,'9a9a90',.159)
    paving(q,63.6,18.,50.,36.01,'a3988a',.158)
    # Leave wide circulation aisles connecting the west lot to the exit.
    for j,z in enumerate((-17.462,-68.487)):
        for i in range(23):
            if i in (12,13,14) or (i+j)%8==7:continue
            x=-26.855+i*5.16
            champagne=['dfc59a','dfcca6','d4b377','e1c99f','e8d2ac'][(i+j)%5]
            coach(q,x,z,champagne,1 if j else -1)
        for i in range(22):q.slab(-26.773+i*5.167,.17,z+(5 if j else -5),.98,.108,'e5da98')
    for x in (-27.6,-3.,21.6,72.6):
        edge(q,x,2.535,-8.92,.192,5.111,.21,'747776')
        bake.coll(q.pt(x,-8.92),.146,5.13)
        q.light(x,4.93,-9.9,0)
    for side in (1,-1):
        bake.meta['park_walk'].append([pt(q.pt(-32.,-6.823+side*1.289)),pt(q.pt(34.,-6.823+side*1.289))])
def addresses(entries,register):
    for name,p,yaw,desc,keys,short,tilt in [
        ('永城市中心汽车站',off(A,E,3.13,39.528),254.7,'在芒砀路西侧，南边是站南路和二小。发车场在站房背面。','中心站 新城汽车站 芒山路 芒砀路 中心车站 站南路','中心汽车站',-.121),
        ('中心汽车站发车场',off(B,E,42.086,-43.117),116.4,'中巴停在两侧。靠近后按 F 上车。','站内停车场 中巴 车站接驳','中心站发车场',-.087)]:
        register(entries,name,'交通',p,yaw,desc,keys,1,short)
        entries[-1].update(approximate=True,tilt=tilt)
