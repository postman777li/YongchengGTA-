"""文化路 × 永兴街：双幅道路两侧的人行尺度、门面、街角停放和阅报栏。
The four corners reference real street centreline directions. The uses and
front setbacks are replaceable facades, not claims about existing merchants.
"""
from district import *
from streets import road_sign,rail
def axes(w):
    result={}
    for r in w['roads']:
        k=r['num']
        if k in (2159,2160,2172,2175,2187,2503):
            p,q=r['g'].coords[0],r['g'].coords[-1]
            if math.dist(p,BOOK[9]['p'])>200:p,q=q,p
            result[k]=Track(p,q)
    return result
def pad(f,t,s,a,l,edge,depth,co='c6c1b5'):
    # Keep original kerbs at the lip; add a real walking ledge at the back.
    o=t.row(f.bake,a+l*.5,s*(edge+depth*.5),s)
    access(o,.0,.0,l,depth,.158,1,co)
    for sign0 in (-1.,1.):
        o.slab(.0,.168,(depth*.5-.158)*sign0,l,.166,'726c64',1)
    for i in range(1,round(l/6.25)):
        o.slab(l*(i/round(l/6.25)-.5),.167,.0,.093,depth,'9a9281',1)
    return o
def walk_strip(f,t,s,a,b,d):
    # Amber tactile tiles with separated cut-outs at junctions.
    o=t.row(f.bake,(a+b)*.5,s*d,s)
    o.slab(.0,.174,.0,b-a,.371,'cc9f4d',2)
    for j in range(4):
        z=(j-1.5)*.078
        o.block(.0,.18,z,b-a,.014,.026,'deb45e',CEMENT,b=o.f)
    for x in (a,b):
        q=t.row(f.bake,x,s*d,s)
        q.slab(.0,.188,.0,.616,.473,'cba550',2)
        for j in range(7):
            for k in range(5):
                p=q.pt((j-3)*.082,(k-2)*.079)
                q.detail.pole(*p,.19,.019,.017,'d3bf79',CEMENT,6)
def reserved(s,t,u,v,width,depth,f):
    poly=rect(t.pt(u,s*v),t.n,width,depth)
    if f.index.query(poly,predicate='intersects').size:return True
    if any(poly.intersects(g) for g in f.solid if not g.is_empty):return True
    if f.forbid.intersects(poly):return True
    return False
def newspaper(f,t,u,v,s):
    bake=f.bake
    o=t.row(bake,u,s*v,s)
    if reserved(s,t,u,v,3.624,.627,f) or not f.free(o.p,1.44):return False
    o.prop('newspaper',.0,.0,.156)
    bake.wall(o.pt(-1.562),o.pt(1.562),2.28)
    f.occupy(o.p,1.673)
    o.light(.0,1.884,.482,2)
    return True
def paved_island(f,t,s,a,b,d,depth):
    # E06 whitewashed trunks, a green rail with pale finials and occasional chairs.
    length=b-a
    p=t.pt(.5*(a+b),s*d)
    n=slide(t.n,-s)
    o=Place(f.bake,p,n,2)
    if reserved(s,t,.5*(a+b),d,length,depth,f):return False
    for j in np.arange(a+.32,b,1.12):
        if not f.free(t.pt(j,s*d),depth*.376):return False
    o.block(.0,.243,.0,length,.201,depth,'7e8175',CEMENT,b=o.f)
    o.block(.0,.364,.0,length+.122,.097,depth+.159,'c6c2ac',CEMENT,b=o.f)
    o.block(.0,.438,.0,length-.25,.081,depth-.241,'69723c',CEMENT,b=o.f)
    o.coll_box(.0,.0,length,depth,1.099,'rail')
    for k in (-1,1):
        x0=k*length*.5;z0=k*depth*.5
        rail(f.bake,o.pt(-x0,z0),o.pt(x0,z0),'garden_rail',2.,.411,False)
        rail(f.bake,o.pt(x0,-z0),o.pt(x0,z0),'garden_rail',2.,.411,False)
    for j in range(ceil(length/1.024)):
        x=(j+.5)*length/ceil(length/1.024)-length*.5
        o.prop('shrub',x,.0,.411,.892,col='cad5ae')
        if j%3!=1:o.prop('flowers',x+.11,.0,.722,.822,col='e2d192',rank=3)
        f.occupy(o.pt(x),.575)
    count=max(1,round(length/6.8))
    for i in range(count):
        x=length*((i+.5)/count-.5)
        o.prop('plane'+str(i%3),x,.0,.422,.823)
        f.bake.coll(o.pt(x),.175,5.421,'tree')
    return True
def awning_station(f,t,s,a,v):
    o=t.row(f.bake,a,v*s,s)
    if reserved(s,t,a,v,9.545,3.064,f):return
    if any(not f.free(o.pt(dx),.819)for dx in (-4.32,.0,4.32)):return
    for i in range(3):
        x=-4.36+i*4.36
        o.block(x,1.42,-.966,.136,2.913,.146,'53716d',METAL,b=o.f)
        o.block(x,.311,-.966,.197,.323,.21,'8a9088',CEMENT,b=o.f)
        o.beam((x,1.887,-.966),(x,2.482,.901),.063,'586d6b',METAL,o.f)
        o.block(x,2.566,.0,.137,.114,3.06,'749290',METAL,b=o.f)
        o.bake.coll(o.pt(x,-.966),.119,2.77)
    for i in range(19):
        x=-4.41+i*.49
        o.block(x,2.702,.0,.492,.109,2.951,'557f74' if i%2==0 else 'dee4d8',CEMENT,b=o.f)
    o.block(.0,2.639,1.475,9.498,.327,.125,'275750',METAL,b=o.f)
    o.block(.0,2.641,1.561,3.048,.482,.122,'6a9480',METAL,b=o.f)
    o.board(176,.0,2.644,1.644,2.722,.459,lit=.69)
    o.block(.0,2.611,-.277,7.989,.086,.114,'fbd190',(3.,1.56),b=o.f)
    for x in (-2.144,2.144):o.light(x,2.398,-.243,1)
    park_bikes(f,t,s,a,v,8,random.Random(12626),.06,.165,True,1.026)
    f.occupy(o.p,1.422)
def build(f):
    """Place the four arms from mapped lanes, before alleys.py scatters fixtures."""
    b=f.bake;w=f.world;rng=random.Random(6684)
    local=axes(w)
    t=local[2187];e=local[2503];c=local[2159];u=local[2160];h=local[2175];v=local[2172]
    east=Rows(f,'YX',SHOP_E,True);south=Rows(f,'WH',SHOP_E,True)
    gray=dict(stone='ddd6c4',glazing='3f5258',metal='455257',cap='896e56',var=1)
    pale=dict(stone='c3beb0',glazing='4b686d',metal='526164',cap='b8874f',var=0,louvres=False)
    red=dict(stone='aa7458',glazing='384748',metal='424749',cap='624236',var=1,louvres=False)
    dark=dict(stone='979b97',glazing='40535a',metal='565252',cap='606559',var=0)
    # Southwestern shops back onto the retained long wing. There is a real break
    # at the footway leading behind this wing, separate from the right turn.
    q=east.part(t,-1,10.41,39.53,2,[7.16,6.57,7.603,7.4],17.627,14.831,9.557,2.017,[67,75,57,54],gray)
    east.part(t,-1,47.45,63.43,2,[5.6,4.94,6.061],17.611,14.554,9.82,2.173,[32,115,104],red)
    east.part(t,-1,112.31,143.42,2,5,15.082,11.579,8.89,1.55,None,dark)
    east.part(t,1,16.684,58.73,2,[8.133,6.14,6.87,5.648,8.38,6.88],20.714,16.67,11.893,2.74,[72,103,65,57,51,123],dark)
    east.part(t,1,65.11,123.55,3,9,20.714,14.81,11.892,2.745,None,pale)
    east.part(t,1,123.631,152.871,2,4,20.714,14.414,11.611,2.742,None,pale)
    # Southeastern end block has no measured commercial depth. Narrow displays
    # hold the line and leave the existing 5-storey volume in place.
    east.part(e,1,42.63,91.639,2,8,12.682,11.637,5.148,1.295,[67,100,77,55,108,107,123,32],pale)
    east.part(e,1,91.712,145.314,2,8,12.611,11.542,5.132,1.313,None,gray)
    east.part(e,-1,75.134,115.734,3,6,17.744,14.332,10.152,2.255,None,red)
    east.part(e,-1,127.781,170.052,2,6,17.744,14.332,10.16,2.166,None,gray)
    # Independent facades face the two halves of 文化路.
    south.part(c,-1,28.214,72.85,2,7,14.682,10.621,8.313,1.89,[5,111,78,94,58,56,35],pale)
    south.part(c,-1,73.06,114.371,2,6,14.52,10.633,7.244,1.881,None,gray)
    south.part(u,1,16.56,56.98,3,6,16.784,13.958,10.532,2.485,[21,102,35,101,66,78],red)
    south.part(u,1,67.313,134.318,3,10,16.72,13.122,10.087,2.262,None,dark)
    south.part(h,1,52.131,97.178,2,7,16.381,12.651,10.112,2.202,None,dark)
    south.part(h,1,97.327,137.7,2,6,16.381,12.66,9.811,2.289,None,red)
    south.part(v,-1,16.47,63.657,2,7,16.218,12.574,8.971,2.13,[32,54,75,67,23,89,86],gray)
    south.part(v,-1,73.581,124.25,3,8,16.22,12.736,9.819,2.248,None,pale)
    # Correct the foreground surface at the corner first, then furnish.
    pad(f,t,-1,8.98,55.376,9.873,7.82)
    pad(f,t,1,10.123,142.57,10.788,10.295)
    pad(f,e,1,9.53,133.41,10.675,1.968)
    pad(f,e,-1,9.81,22.672,10.666,6.698)
    pad(f,e,-1,75.124,94.952,10.664,7.318)
    for arm,s,start,end,outer in ((c,-1,13.27,115.,14.611),(u,1,13.21,137.14,16.76),(h,1,39.46,140.8,16.28),(v,-1,13.3,127.15,16.16)):
        pad(f,arm,s,start,end-start,8.08,outer-8.051,'c1bdaf')
        walk_strip(f,arm,s,start+2.,end-3.,9.488)
    for arm,s in [(t,1),(t,-1),(e,1),(e,-1)]:
        walk_strip(f,arm,s,15.241,92.285,10.137)
        walk_strip(f,arm,s,96.029,142.467,10.137)
    for a,z in [(16.34,23.7),(40.61,49.701),(79.315,90.528),(111.6,119.491)]:
        paved_island(f,t,1,a,z,12.546,1.913)
    paved_island(f,u,1,18.3,29.8,11.761,1.425)
    paved_island(f,h,1,67.822,74.578,11.995,1.451)
    for arm,s in [(c,-1),(e,-1),(h,1),(t,-1),(u,1),(v,-1)]:
        along=10.787 if arm==t or arm==e else 7.701
        label=132 if arm==t or arm==e else 133
        for x in [16.541,18.791,23.325,24.613]:
            p=arm.pt(x,s*along)
            if not f.free(p,.811):continue
            road_sign(b,p,slide(arm.n,-s),label,2.88)
            f.occupy(p,.813)
            break
    park_bikes(f,t,-1,27.92,11.641,5,rng,-.462,.17,False,1.171)
    park_bikes(f,t,1,36.121,12.088,6,rng,.187,.164,True,1.074)
    park_bikes(f,c,-1,49.078,11.208,3,rng,.115,.167,True,1.167)
    park_bikes(f,v,-1,46.16,11.77,4,rng,.227,.16)
    park_bikes(f,v,-1,70.042,11.77,4,rng,.227,.16)
    park_bikes(f,e,-1,103.12,12.124,6,rng,.45,.165,False,1.041)
    awning_station(f,h,1,46.611,13.137)
    awning_station(f,t,1,62.068,15.644)
    newspaper(f,t,34.81,11.992,-1)
    newspaper(f,t,27.715,12.853,1)
    newspaper(f,c,66.568,11.832,-1)
    newspaper(f,u,53.41,12.31,1)
    newspaper(f,v,30.461,12.374,-1)
    for a,dst in [(68.944,3),(94.248,5),(122.751,6)]:
        avenue_parking(f,t,a,dst,14.274,1,rng,.56)
    # Short sections of light-grey floral guard rail. No fence crosses the turn.
    for way,lo,hi in ((t,24.,69.),(t,82.,132.),(e,29.,83.),(e,96.,163.)):
        rail(b,way.pt(lo),way.pt(hi),'circle_guard',3.,.032,True)
    for arm,s,start,end,off0 in [(t,-1,12.,41.1,12.04),(t,1,27.61,50.,12.52),(v,-1,16.3,56.,11.421),(h,1,41.,68.,12.09)]:
        for rr in np.arange(start,end,8.32):
            p=arm.pt(rr,s*off0)
            if f.free(p,1.163) and not reserved(s,arm,rr,off0,2.207,.893,f):
                n=slide(arm.n,-s)
                b.cell(p,2).prop('citybench',xyz(p,.165),n)
                b.wall(off(p,n,-.972),off(p,n,.972),1.22)
                f.occupy(p,1.072)
    for way,s,qx,d2,angle0,co in ((t,1,52.831,13.856,.36,'bd3933'),(t,-1,22.272,11.861,.317,'a93b27'),(c,-1,42.866,11.473,-.12,'e9e3d9'),(e,-1,95.774,13.426,-.42,'53848b')):
        p=way.pt(qx,s*d2)
        if not f.free(p,1.005):continue
        d3=polar(slide(way.n,-s),angle0)
        wrap_physical(b,p,d3,1.919,1.021,'runabout',.173,co,1.77,'solid',layer=2,vehicle=True)
        f.occupy(p,1.162)
    if q:
        b.meta['event'].append(['xing',*pt(t.pt(12.65,-13.93)),'永兴街的转角','文化路在这里分成两幅，往西是永兴街。沿街走到雪枫路，再向南就会回到人民广场。'])
    for item in f.bays:
        if item['group'] in ('YX','WH'):item['ref']='E03 E06 样式参照'

