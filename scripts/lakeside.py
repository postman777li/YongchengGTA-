"""Shallow segmental arch windows, stone returns and glazed stair halls.
The local X axis of every bay follows its surveyed street edge."""
from streetfront import *

SAND='d5bea0'
LIMESTONE='e0d0b6'
COPING='ebe0cd'
SHADE='a58c71'
METAL='393630'
SLATE='565951'

def arch_window(o,x,base,z,w,h,glass,dense):
    # A glazed stair bay spans two storeys. The voussoirs are individually
    # projected above the springing. The vertical side reveals turn inwards.
    spring=base+h-.139*w
    face=o.f
    support=o.detail
    n=(o.d[0],0.,o.d[1])
    d=z+.025
    face.face(o.pt(x,d),o.d,w,base,spring-base,'333231')
    face.face(o.pt(x,d+.018),o.d,w-.128,base+.085,spring-base-.085,glass,GLASS)
    for s in (-1,1):
        o.block(x+s*(w*.5+.073),base+h*.5-.073*w,d+.049,.159,h-.144*w,.21,LIMESTONE,b=face)
        o.block(x+s*(w*.5-.024),base+h*.5-.073*w,d+.019,.064,h-.14*w,.103,METAL,STEEL,b=face)
    def arc(i,r,offset):
        t=(i-5.)*.2
        return o.at(x+t*(w*.5+r*.21),spring+w*.139*(1.-t*t)+r*.195,d+offset)
    for i in range(10):
        face.tri(o.at(x,spring,d+.017),arc(i,0,.018),arc(i+1,0,.018),n,glass,GLASS)
        face.quad(arc(i,0,.093),arc(i+1,0,.093),arc(i+1,1.,.093),arc(i,1.,.093),n,LIMESTONE)
        face.quad(arc(i,0,.01),arc(i+1,0,.01),arc(i+1,0,.093),arc(i,0,.093),DOWN,SHADE)
        face.quad(arc(i,0,.045),arc(i+1,0,.045),arc(i+1,.28,.056),arc(i,.28,.056),n,METAL,STEEL)
    for i in (-1,0,1):
        y=w*.139*(1.-.25*i*i)
        face.face(o.pt(x+i*.249*w,d+.067),o.d,.058,base,spring-base+y,METAL,STEEL)
    for t in ([.173,.422,.69,.88] if dense else [.47,.763]):
        face.face(o.pt(x,d+.069),o.d,w,base+h*t,.063,METAL,STEEL)
    o.block(x,base-.126,d+.025,w+.412,.193,.385,'b29778',b=face)
    o.block(x,base-.026,d+.086,w+.367,.078,.389,COPING,b=support)
    if dense:
        for k in range(12):
            support.face(o.pt(x+w*(k-5.5)/12.,d+.116),o.d,.016,base+.072,.932,METAL)
        o.block(x,base+1.01,d+.119,w,.065,.072,METAL,STEEL,b=support)

def frontage(o,width,height,levels,seed,south,low):
    # Continuous stone joints and the small domestic windows live on the
    # facade material. Replace only selected double-height bays with geometry.
    story=height/levels
    count=max(1,round(width/(3.63 if low else 3.34)))
    pitch=width/count
    c='e2d1b6' if not low else 'ddc7a5'
    if abs(o.d[0])>.8:c='c4b093'
    o.base[2].face(o.p,o.d,width,-.276,height+.276,c,(26.,seed),quad_uv(count,-levels-.276/story,0,levels))
    if width<3.1:return
    for y,w,h,depth,color in [(.423,.133,.994,.311,SHADE),(.971,.152,.088,.36,LIMESTONE),
            (height-.561,.56,.183,.683,SHADE),(height-.278,.84,.276,.862,LIMESTONE),
            (height+.022,1.17,.263,1.15,COPING),(height+.198,1.34,.109,1.32,SLATE)]:
        o.block(0,y,.012,width+w,h,depth,color,b=o.m if y>=height or y<.7 else o.f)
    if width<6.9:return
    for t in (2,levels-1):
        if t>=levels or (levels<=3 and t==2):continue
        o.block(0,t*story-.142,.127,width+.213,.174,.368,'b7a083',b=o.f)
        o.block(0,t*story,.178,width+.318,.167,.423,'ebe0cb',b=o.f)
    for i in range(count+1):
        end=i==0 or i==count
        if not end and i%3==0:continue
        x=pitch*i-width*.5
        if end:x+=.186 if i==0 else -.186
        w=.492 if end else .328
        o.block(x,height*.499,.106,w,height,.458,SAND if end else LIMESTONE,b=o.f)
        for y in (1.13,height-.732):
            o.block(x,y,.178,w+.133,.214,.536,COPING,b=o.f)
        if south:
            for j in range(1,levels*4):
                o.detail.face(o.pt(x,.342),o.d,w,j*story*.25,.013,'90795e')
    if not south and abs(o.d[0])<.71:return
    for j in range(count):
        x=(j+.5)*pitch-width*.5
        if j%4 not in ([0,3] if low else [0]) or pitch<2.87:continue
        bay_w=pitch*.954
        o.block(x,height*.496,.211,bay_w,height-.168,.751,LIMESTONE,b=o.f)
        for s in (-1,1):
            o.block(x+s*(bay_w*.5-.097),height*.5,.574,.236,height,.343,SAND,b=o.f)
        glass=['395362','455c67','334d5c','46606d'][(j+seed)%4]
        for f in range(0,levels,2):
            stories=min(2,levels-f)
            y=f*story
            arch_window(o,x,y+.726,.601,pitch*.632,stories*story-1.266,glass,stories==2)
            o.block(x,y+.24,.565,bay_w,.18,.46,'ceb897',b=o.f)
        for y,w,h,dep,col in [(height-.12,.228,.24,.87,SHADE),(height+.05,.579,.185,1.24,COPING),
                              (height+.215,.633,.156,1.29,SLATE)]:
            o.block(x,y,.531,bay_w+w,h,dep,col,b=o.f)
    # Ground floor low balusters and a shelf below every other parapet.
    if low:
        for j in range(1,count,4):
            x=(j+.5)*pitch-width*.5
            o.block(x,1.018,.388,pitch*.895,.126,.771,LIMESTONE,b=o.f)
            o.block(x,1.914,.675,pitch*.84,.062,.063,METAL,STEEL,b=o.f)
            for k in range(13):o.block(x+(k-6)*pitch*.07,1.469,.675,.035,.885,.036,METAL,STEEL,b=o.detail)

def lantern(o,x,z):
    # Three dark brass lanterns with bevels, hipped caps and frosted lamps.
    o.beam((x,.133,z),(x,.818,z),.186,METAL,STEEL,n=9,r2=.121)
    o.beam((x,.681,z),(x,3.586,z),.093,METAL,STEEL,n=8,r2=.065)
    for y in (.255,.709,.889,2.789,3.174):
        o.beam((x,y,z),(x,y+.077,z),.168,METAL,STEEL,n=8,r2=.15)
    for side in [-1,0,1]:
        xx=x+side*.634
        y=3.121 if side else 3.672
        if side:
            for i in range(6):
                def stem(t):return (x+side*.634*(2.*t-t*t),2.69+.43*t*t,z)
                o.beam(stem(i/6),stem((i+1)/6),.045,METAL,STEEL,o.f)
        for bottom,h,r,r2,col,mat in [(-.13,.17,.067,.172,METAL,STEEL),(.038,.447,.166,.224,'ffedc6',LIT),
             (.481,.044,.287,.293,METAL,STEEL),(.518,.227,.273,.031,METAL,STEEL),(.72,.091,.042,.015,METAL,STEEL)]:
            o.beam((xx,y+bottom,z),(xx,y+bottom+h,z),r,col,mat,o.f,6,r2)
        for s in (-1,1):
            for t in (-1,1):o.beam((xx+s*.108,y+.015,z+t*.108),(xx+s*.155,y+.501,z+t*.155),.019,METAL,STEEL,o.detail,5)
    o.bake.coll(o.pt(x,z),.147,3.62)
    o.light(x,3.185,z,2)

def urn(o,x,z):
    for bottom,h,r,r2 in [(.15,.25,.416,.408),(.4,.082,.516,.517),(.482,.311,.223,.307),(.786,.335,.307,.617),(1.121,.081,.66,.667)]:
        o.beam((x,bottom,z),(x,bottom+h,z),r,LIMESTONE,n=10,r2=r2)
    o.prop('shrub',x,z,1.09,.542)
    o.prop('flowers',x,z,1.24,.91,rank=3)
    o.bake.coll(o.pt(x,z),.456,1.33)


def lake_garden(bake):
    # A winding path through the measured gaps between the south-west homes.
    # Width varies to keep the villas walkable on both sides of the path.
    from avenue_plan import D,LAKE
    path=[off(LAKE,D,0,-.4),(2538.193,-1670.41),(2538.362,-1689.528),(2540.66,-1709.35),
          (2546.53,-1724.2),(2538.25,-1752.34),(2538.1,-1773.52),(2555.71,-1791.37),
          (2555.42,-1816.56),(2559.42,-1852.75),(2560.32,-1879.23),(2566.6,-1887.36)]
    for a,b in zip(path,path[1:]):
        v=twod(a,b);p=mix(a,b,.5);l=math.dist(a,b);o=Place(bake,p,v,1)
        w=4.6 if p[1]>-1780 else 5.236
        o.slab(.0,.123,.0,w,l+1.05,'c3ac92')
        for s in [-1,1]:o.slab((w*.5-.158)*s,.129,.0,.155,l+.63,'85775f')
    for x,z in [(2541.83,-1683.),(2537.,-1707.),(2545.36,-1739.64),(2535.66,-1775.),(2552.04,-1811.57),(2563.,-1851.17),(2556.125,-1877.25)]:
        lantern(Place(bake,(x,z),D,2),0.,0.)
    o=Place(bake,(2571.,-1904.),D,1)
    for r,y,col,k in [(22.6,.116,'9aab72',3),(20.78,.126,'bbab95',1),(17.88,.137,'877361',1)]:
        o.base[1].poly(Point(o.p).buffer(r,quad_segs=26),y,col,(float(k),0.),3.11)
    # Shallow decorative water feature with spray. Geometry is a closed basin.
    o.beam((0.,.021,0.),(0.,.361,0.),15.31,'807865',n=52)
    o.beam((0.,.364,0.),(0.,.384,0.),15.00,'476a69',(22.,.17),n=52)
    for j in range(72):
        a=j*TAU/72
        r=14.894+.61*sin(7.771*j)
        x,z=r*sin(a),r*cos(a)
        o.f.sphere(o.at(x,.392,z),.971+.3*sin(j*7.),.311+.204*cos(j*.81),.913,['90836b','958469','bbaa90','695f55'][j%4],sides=6,rings=4)
        if j%6==1:
            o.prop('shrub',17.1*sin(a),17.1*cos(a),.191,.977)
        if j%6==2:
            plant(o,21.63*sin(a),21.63*cos(a),.817,.148,'poplar' if j%3 else 'willow')
        if j%3==0:
            a1=a+TAU/24
            bake.wall(o.pt(15.071*sin(a),15.071*cos(a)),o.pt(15.071*sin(a1),15.071*cos(a1)),.897,'rail')
    for j in range(23):
        t=j*TAU/23
        height=2.61+.784*sin(j*4.981)+.456*cos(j*7.13)
        def jet(s):
            r=3.41-2.343*s
            return (r*cos(t),.403+4.*s*(1.-s)*height,r*sin(t))
        for k in range(8):o.beam(jet(k/8),jet((k+1)/8),.039,'d9e5dd',(22.,6.24),o.f,4)
    for i in range(7):
        q=i*TAU/7
        o.beam((.112*cos(q),.38,.112*sin(q)),(.336*cos(q),4.763+.746*sin(3.*q),.346*sin(q)),.083,'d5e3eb',(22.,6.42),o.f,5,.025)
    # Open-sided hip cap and vertical stone inscription in the landscape photo.
    f=Place(bake,(2562.8,-1922.16),D,1)
    f.block(0,6.436,0.,3.367,13.06,3.28,'b4a58c')
    for side in (-1,1):
        f.block(side*1.528,6.447,1.691,.284,13.062,.262,'d5c8b4')
        for s in (-1,1):f.block(side*1.37,13.754,1.4*s,.235,2.279,.228,METAL,STEEL)
    for j,ch in enumerate('观湖壹号'):
        words(f,ch,0.,10.763-j*2.147,1.702,1.636,1.864,'514335',.963,1)
    f.block(0.,12.873,0.,3.938,.397,3.876,'615956')
    solid_roof(f,14.912,0.,5.651,5.477,'505765',1.741)
    f.beam((0.,16.421,.0),(0.,18.65,.0),.091,METAL,STEEL,n=7,r2=.021)
    f.coll_box(0.,.0,3.371,3.346,13.05)
    f.light(0,13.657,.0,2)

