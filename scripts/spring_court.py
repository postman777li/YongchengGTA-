"""The shopping passage and small residential garden off Xuefeng North.
The pavilion and crown use the development rendering as a design reference.
No claim to individual shop tenants or to the current courtyard layout."""
from streetfront import *
from retail_scene import edge

def shop_fitting(o,x,pitch,h,shade,label,j,seed,form):
    lane=form=='spring_lane'
    for s in (-1,1):
        edge(o,x+s*.136,1.476,.255,.034,.852,.064,'d8c3a2',o.f)
        edge(o,x+s*pitch*.194,1.822,.212,.057,3.201,.084,'32393b',o.f)
    edge(o,x,1.102,.239,pitch-.4,.061,.037,'e2c8a4',o.detail)
    if j%3==1 or lane:
        unit_ac(o,x-pitch*.253,5.605,.382)
        edge(o,x-pitch*.411,5.468,.331,.063,.795,.079,'a19889',o.f)
    if lane or form=='market_lane':
        if j%4==2:
            u=x+pitch*.354
            edge(o,u,5.74,1.012,.111,.134,1.899,'3b3531',o.f)
            edge(o,u,4.514,1.182,.127,2.336,1.364,shade,o.f)
            for s in [-1,1]:
                d=(o.d[1]*s,-o.d[0]*s)
                banner=Place(o.bake,o.pt(u+s*.073,1.18),d,2)
                words(banner,label[:2],0.,4.584,.017,1.241,.657,'fff1cf',1.322)
                words(banner,label[2:] if len(label)>2 else '小店',0.,3.978,.017,1.211,.614,'ffe2a6',1.)
        if j%3==2:
            o.board(255,x+.714,1.944,.27,.69,.241,1,.79)
    if not lane:return
    for yy in (5.367,8.542,h-.046):
        edge(o,x,yy,.386,pitch+.004,.211,.927,'dcc7a8',o.f)
        edge(o,x,yy-.128,.713,pitch+.014,.104,.231,'634735',o.f)
    for k in range(2):
        y=5.35+(h-5.6)*.5*(k+.5)
        for j0 in (-1,0,1):
            edge(o,x+j0*pitch*.245,y,.226,.061,2.087,.11,'cfbda8',o.f)
        edge(o,x,y+.446,.224,pitch-.33,.061,.114,'d2c1a9',o.f)
        if j%3!=1:
            for sd in [-1,1]:
                edge(o,x+sd*(pitch*.5-.23),y-.426,.516,.121,1.399,.83,'735b47',o.f)
            for h2 in (.677,.217):
                edge(o,x,y-h2,.902,pitch-.248,.055,.065,'4a392d',o.f)
            for t in range(12):
                edge(o,x+(t-5.5)*pitch*.077,y-.65,.902,.033,.974,.033,'624c3f',o.detail)
    if (seed+j)%3==0:o.light(x,3.165,1.389,1)

def residence(o,width,h,n,story,seed):
    # Broad relief flanking the dark inset loggias, cap and banded plinth.
    count=max(1,round(width/11.6))
    for j in range(count):
        a=width*((j+.5)/count-.5)
        u=width/count
        for s in (-1,1):
            x=a+s*(u*.5-.536)
            edge(o,x,h*.5+.685,.405,.911,h+1.38,.928,'855440')
            edge(o,x+s*.34,h*.5,.919,.089,h,.093,'d4b897',o.f)
        edge(o,a,h+.65,.432,u+.157,1.313,1.178,'bc936f')
        edge(o,a,h+1.405,.464,u+.273,.224,1.326,'f4e4ca')
        edge(o,a,h+.154,.743,u+.199,.242,.936,'e1cfb0')
    for y in (story*2,story*3,h-2*story):
        edge(o,0.,y,.364,width+.198,.26,1.32,'e2cbb1')
        edge(o,0.,y-.174,.307,width+.139,.109,1.242,'533c33',o.f)

def inner(o):
    # All dimensions are expressed relative to the sign above the passage.
    for x,z in [(-3.47,-16.61),(-3.241,.211),(4.536,-17.972),(10.856,-1.316),(17.752,-19.621)]:
        edge(o,x,.943,z,1.16,.098,.762,'a57d52',o.f)
        edge(o,x,.548,z,.155,.852,.181,'453c31',o.f)
        for s in (-1,1):
            edge(o,x,.635,z+.647*s,.919,.116,.334,'853c26',o.f)
            for t in (-1,1):edge(o,x+.318*t,.41,z+.647*s,.085,.452,.083,'4e4240',o.f)
            o.beam((x+.23*s,.997,z),(x+.23*s,1.091,z),.091,'f4e8d3',STEEL,o.detail,n=8,r2=.117)
        o.coll_box(x,z,1.18,1.47,.971)
    for z in (-19.8,1.96):
        o.bake.meta['park_walk'].append([pt(o.pt(1.43,z)),pt(o.pt(1.171,-22.93)),pt(o.pt(33.,-22.93)),pt(o.pt(98.,-22.897))])
    for j in range(4):
        x=24.063+j*21.498
        garden(o,x,-16.85,5.213,2.296,1,'849950',flowers=True)
        o.prop('park_lamp',x-3.25,-17.,.163,.912)
        o.bake.coll(o.pt(x-3.25,-17.),.141,3.933)
        o.light(x-3.25,3.213,-17.,3)
    # Rounded entry canopy under a shallow ribbed dome in the pocket garden.
    x,z=23.71,50.4
    paving(o,x,z,17.7,24.5,'c2ad96')
    paving(o,x,23.7,9.37,33.,'b1a292')
    paving(o,46.3,46.1,27.5,4.23,'bbab96')
    for k in [0,1]:
        for v in [-1,1]:
            garden(o,x+v*12.5,51.26+k*12.8,5.87,9.74,2,'76894c',flowers=True)
    for s in [-1,1]:
        o.prop('seat',x+s*6.071,z+6.63,.18,1.,q=-1)
        o.coll_box(x+s*6.071,z+6.63,1.841,.671,.935)
    def polar(a,r,y):return x+r*math.cos(a),y,z+r*math.sin(a)
    for i in range(8):
        a=(i+.5)*math.tau/8
        u,_,v=polar(a,3.43,0.)
        for lo,hi,r,c in [(.156,.673,.405,'9b7654'),(.64,4.69,.233,'e4ccad'),(4.62,4.979,.336,'c5ad89')]:
            o.beam((u,lo,v),(u,hi,v),r,c,n=10)
        o.bake.coll(o.pt(u,v),.352,4.93)
    for i in range(20):
        a=i*math.tau/20;b=(i+1)*math.tau/20
        for j in range(6):
            r=4.17*math.cos(math.pi*j/12)
            r2=4.17*math.cos(math.pi*(j+1)/12)
            y=5.25+2.2*math.sin(math.pi*j/12)
            y2=5.25+2.2*math.sin(math.pi*(j+1)/12)
            p,q,t,u=polar(a,r,y),polar(b,r,y),polar(b,r2,y2),polar(a,r2,y2)
            n=unit(cross(vec(o.at(*p),o.at(*u)),vec(o.at(*p),o.at(*q))))
            o.m.quad(o.at(*p),o.at(*q),o.at(*t),o.at(*u),n if n[1]>0 else scale(n,-1),'725944',STEEL)
            if not i%2:o.beam(p,u,.047,'b89766',STEEL,o.f,5)
    o.beam((x,4.93,z),(x,5.247,z),4.268,'d5bf99',STEEL,n=20)
    o.beam((x,7.353,z),(x,8.2,z),.214,'ae8e51',STEEL,n=8,r2=.05)
    o.light(x,4.71,z,1)
    o.bake.meta['park_walk'].append([pt(o.pt(x,61.1)),pt(o.pt(x,49.1)),pt(o.pt(x,27.3)),pt(o.pt(24.,10.2))])

