"""Street-facing details belonging to named places, all in local metres.
Original lettering and architectural components. Do not embed photographs."""
from architecture import *
from signs import label as render_label
from PIL import Image,ImageDraw
import random

GLASS=(2.,0.)
LIT=(3.,.83)
STONE_W='dbd7cd'
ZINC='7c8585'
GOLDEN='dec080'
SEAL='b7261e'
GLAZE='36505c'
LEAF='567437'
FONT_INDEX={}
def index(text,style=0):
    key=(text,style)
    if key not in FONT_INDEX:FONT_INDEX[key]=len(FONT_INDEX)
    k=FONT_INDEX[key]
    assert k<512
    return quad_uv(500/4096,116/8192,(k%8*512+6)/4096,(k//8*128+6)/8192)
def lettering():
    # White mask. Materials carry the colours and emission of individual signs.
    art=Image.new('L',(4096,8192),0)
    pen=ImageDraw.Draw(art)
    for (s,style),k in FONT_INDEX.items():
        x=k%8*512+256;y=k//8*128+64
        render_label(pen,x,y,494,108,s,255,style,96)
    art.save(GAME/'assets'/'facade_type.png',compress_level=8)
    dump(BAKE/'facade_type.json',[[text,i,k] for (text,i),k in FONT_INDEX.items()])
    print('nameplates',len(FONT_INDEX))
def words(o,s,x,y,z,w,h,col='fffcf0',lit=.88,style=0,side=1):
    # The UV is cropped to the text aspect rather than stretching short words.
    uv=index(s,style)
    count=sum(.57 if ord(ch)<129 else 1. for ch in s)
    aspect=max(.5,min(4.31,count*.985))
    k=aspect/4.31
    uv=[((u-uv[0][0]-.5*500/4096)*k+uv[0][0]+.5*500/4096,v) for u,v in uv]
    if count>4.5:
        f=min(1.,4.48/count*1.15)
        uv=[(u,(v-uv[2][1]-.5*116/8192)*f+uv[2][1]+.5*116/8192) for u,v in uv]
    o.base[3].face(o.pt(x,z),o.facing(side),w,y-h*.5,h,col,(lit,1.),uv)
def panel(o,s,x,y,z,w,h,base='26373a',letters='f5e4bb',glow=1.,style=0):
    o.block(x,y,z,w+.18,h+.21,.247,'383935',STEEL)
    o.block(x,y,z+.112,w,h,.092,base,STEEL)
    words(o,s,x,y,z+.171,min(w*.938,h*.953*len(s)),h*.818,letters,glow,style)
def box2(p,d,w,l):
    return sh.orient_polygons(Polygon([off(p,d,x*w/2,z*l/2) for x,z in ((-1,-1),(1,-1),(1,1),(-1,1))]))
def line(a,b):
    v=twod(a,b)
    return mix(a,b,.5),(-v[1],v[0]),math.dist(a,b)
def span(bake,a,b):
    p,d,w=line(a,b)
    return Place(bake,p,d),w
def solid_roof(o,y,z,w,l,color='666f78',h=2.16,x=0):
    # Double hipped blue-slate roof with a real ridge and four copper seams.
    m=o.m
    o.block(x,y-.16,z,w,.32,l,'d3ccba')
    o.block(x,y+.04,z,w+.19,.19,l+.23,'55534e',STEEL)
    r=max(0.,w/2-l*.455)
    for side in (-1,1):
        a=o.at(x-w/2,y+.1,z+side*l/2);b=o.at(x+w/2,y+.1,z+side*l/2)
        c=o.at(x+r,y+h,z);d=o.at(x-r,y+h,z)
        n=unit((side*o.d[0]*h,l/2,side*o.d[1]*h))
        m.quad(a,b,c,d,n,color,(0.,0.))
        for i in range(max(2,int(w/.42))):
            t=i/max(2,int(w/.42))
            o.f.beam(mix(a,b,t),mix(d,c,t),.029,'73818d',STEEL,4)
        a=o.at(x+side*w/2,y+.1,z-l/2);b=o.at(x+side*w/2,y+.1,z+l/2);c=o.at(x+side*r,y+h,z)
        m.tri(a,b,c,unit((side*o.d[1]*h,l/2,-side*o.d[0]*h)),color)
        for p in (a,b):m.beam(p,c,.132,'75838c',STEEL,6)
    if r>.05:o.beam((x-r,y+h,z),(x+r,y+h,z),.194,'536073',STEEL)
def paving(o,x,z,w,l,color='b9b6af',h=.158,bridge=False,code=1):
    o.slab(x,h,z,w,l,color,code)
    g=box2(o.pt(x,z),o.d,w,l)
    o.bake.meta['entrance_deck' if bridge else 'forecourt'].append([pt(p,3) for p in g.exterior.coords])
    if bridge:o.block(x,h-.277,z,w,.545,l,'a5a39a')
def pedbridge(o,x,z,w=32,l=20):
    paving(o,x,z,w,l,'c6c1b9',.162,True)
    for side in [-1,1]:
        xx=x+side*(w*.5-.27)
        o.block(xx,.254,z,.54,.26,l,'bebdb3')
        o.block(xx,1.13,z,.268,.145,l,'edeadb')
        o.block(xx,.53,z,.148,.129,l,'e0dcd1')
        for i in range(1+round(l/1.95)):
            zz=z-l*.5+l*i/round(l/1.95)
            o.block(xx,.848,zz,.295,1.126,.295,'d1cec1')
            o.block(xx,1.376,zz,.375,.173,.375,'dfddd2')
            o.f.sphere(o.at(xx,1.52,zz),.128,.14,.128,'d7d2c9',sides=7,rings=4)
        for i in range(round(l/.344)):
            zz=z-l*.5+l*(i+.5)/round(l/.344)
            o.block(xx,.823,zz,.086,.567,.088,'d7d6cb',b=o.f)
        o.bake.wall(o.pt(xx,z-l/2),o.pt(xx,z+l/2),1.365,'rail')
        o.block(xx,.014,z,1.01,.91,l,'aaa899')
def garden(o,x,z,w,l,trees=0,green='839c5c',y=.16,flowers=False):
    o.block(x,y-.034,z,w,.418,l,'ada99b')
    o.block(x,y+.102,z,w-.29,.24,l-.29,green)
    o.slab(x,y+.23,z,w-.34,l-.34,green,3)
    if w>1.2 and l>1.2:
        length=max(w,l)-.75
        for i in range(max(1,round(length/1.64))):
            s=length*((i+.5)/max(1,round(length/1.64))-.5)
            o.prop('shrub',x+(s if w>=l else 0),z+(s if w<l else 0),y+.22,.81,rank=2)
            if flowers and i%2==0:o.prop('flowers',x+(s if w>=l else .52),z+(s if w<l else .52),y+.216,.865,rank=3)
        for i in range(trees):
            s=length*((i+.5)/trees-.5)
            plant(o,x+(s if w>=l else 0),z+(s if w<l else 0),.91+i%3*.051,y+.18)
def plant(o,x,z,size=.9,y=.148,kind='plane'):
    id0=stable_seed(str(pt(o.pt(x,z))))
    k=kind+str(id0%(3 if kind=='plane' else 2)) if kind in ('plane','poplar') else kind
    o.prop(k,x,z,y,size,rank=6)
    o.bake.coll(o.pt(x,z),size*.235,4.8,'tree')
def handrail(o,x,z,w,high=1.87,base=.151,stone='b0a797',iron='343939',thick=.38):
    if w<.6:return
    n=max(1,round(w/3.95))
    o.block(x,base+.162,z,w,.4,thick,stone)
    o.block(x,base+.376,z,w,.098,thick+.076,STONE_W)
    for y in (base+.54,base+high-.21):o.block(x,y,z,w,.067,.066,iron,STEEL,b=o.f)
    for j in range(n+1):
        pos=x-w*.5+j*w/n
        o.block(pos,base+high*.5,z,thick,high,thick,stone)
        o.block(pos,base+high,z,thick+.16,.154,thick+.16,STONE_W)
    for j in range(round(w/.247)):
        pos=x-w*.5+(j+.5)*w/round(w/.247)
        o.block(pos,base+(high+.43)*.5,z,.042,high-.43,.042,iron,STEEL,b=o.f)
    o.bake.wall(o.pt(x-w/2,z),o.pt(x+w/2,z),high+base,'rail')
def shutter(o,x,z,w,compact=False):
    if w<1.1:return
    n=max(1,round(w/(.29 if compact else .65)))
    for y in (.5,1.15):o.block(x,y,z,w,.061,.119,'c1c5c5',STEEL,b=o.f)
    for j in range(n+1):
        xx=x-w/2+w*j/n
        for side in [-1,1]:
            o.block(xx,.849,z+side*.096,.054,1.343,.057,'b9c0bf',STEEL,b=o.f)
        o.block(xx,1.49,z,.05,.05,.26,'a8b7ba',STEEL,b=o.f)
        if j==n:continue
        for s in (1,-1):
            o.beam((xx,.481 if s==1 else 1.188,z),(xx+w/n,1.188 if s==1 else .481,z),.0215,'c1c5c0',STEEL,o.detail,5)
        o.beam((xx,.267,z-.135),(xx,.267,z+.135),.118,'242321',STEEL,o.f,7)
    o.block(x+w*.5,.861,z,.325,1.449,.438,'8d9393',STEEL)
    o.block(x+w*.5,1.129,z+.239,.268,.507,.044,'303331',STEEL)
    o.bake.wall(o.pt(x-w/2,z),o.pt(x+w/2,z),1.51,'rail')
def flags(o,x,z,y=.155):
    for i in range(3):o.block(x,y+i*.161+.072,z,5.4-i*.61,.161,2.65-i*.36,'aba494')
    for i in [-1,0,1]:
        a=x+i*1.54
        top=11.7-abs(i)*1.1
        o.beam((a,y,z),(a,top,z),.084,'c4c7c4',STEEL,n=9,r2=.051)
        o.m.sphere(o.at(a,top,z),.124,.124,.124,GOLDEN,STEEL,8,4)
        if i==0:
            for j in range(9):
                t=j/9;v=(j+1)/9
                def p(s,h):return o.at(a-s*2.24,top-.32-s*.28+h, z+.211*sin(s*7.13))
                a0=p(t,-1.48);b=p(v,-1.48);c=p(v,0.);d=p(t,0.)
                f=(o.d[0],0.,o.d[1])
                o.m.quad(a0,b,c,d,f,'ba1717',(8.,0.))
                o.m.quad(a0,b,c,d,scale(f,-1.),'b81615',(8.,0.))
            for u,h,r0 in [(.165,-.37,.147),(.278,-.087,.044),(.336,-.222,.044),(.336,-.429,.044),(.276,-.61,.044)]:
                o.f.sphere(p(u,h),r0,r0,.039,'ffcf4d',sides=6,rings=3,d=o.d)
    o.coll_box(x,z,4.85,2.19,.765)
def unit_ac(o,x,y,z):
    o.block(x,y,z,.88,.57,.38,'cfcbc3',STEEL,b=o.f)
    o.block(x+.28,y,z+.196,.19,.426,.026,'a2a6a0',STEEL,b=o.detail)
    o.beam((x-.108,y,z+.185),(x-.108,y,z+.217),.216,'565d5b',STEEL,o.detail,10)
    for k in range(-2,3):o.block(x-.108,y+k*.063,z+.224,.36,.015,.017,'c5c6bb',STEEL,b=o.detail)
    for s in (-1,1):o.block(x+.311*s,y-.313,z,.061,.055,.548,'545858',STEEL,b=o.detail)
def entrance(o,x,z,w=5.44,y=.145,awning=True):
    o.block(x,y+1.57,z+.082,w,3.14,.185,'272f33',STEEL)
    for i in range(4):
        xx=x+w*((i+.5)/4-.5)
        o.block(xx,y+1.33,z+.191,w/4-.086,2.547,.068,'35515a',GLASS)
        for height in [.793,1.192]:o.block(xx,y+height,z+.232,w/4-.108,.043,.018,'b3b4a7',STEEL,b=o.detail)
        if i in (1,2):o.block(x+(.158 if i==2 else -.158),y+1.22,z+.27,.043,.775,.062,'c6c1aa',STEEL,b=o.detail)
    o.block(x,y+2.854,z+.194,w-.148,.376,.062,'5a747e',GLASS)
    if awning:
        o.block(x,y+3.269,z+1.125,w+1.13,.198,2.71,'72797a',STEEL)
        for s in (-1,1):o.beam((x+s*w*.417,y+4.19,z),(x+s*w*.417,y+3.373,z+2.29),.037,'646865',STEEL,o.f)
        o.block(x,y+3.156,z+2.391,w+.96,.046,.053,'eedaac',LIT,b=o.f)
    o.block(x,y+.01,z+.87,w+.3,.18,1.71,'ada79c')
    o.block(x,y-.021,z+1.891,w+.71,.134,.42,'99938c')
