"""Locally oriented architectural modules, shared by the hand-authored districts
and their landmarks. X goes across a facade, Z points towards its viewer."""
from surfaces import *
from sculpt import *
from props import sign
from streets import rev,rail
STONE='b9b2a5'
STEEL=(1.,0.)
BRICK=(13.,0.)
LAMP=(3.,1.4)
CLOUD='cdc7bd'
LEAD='555758'
class Place:
    def __init__(self,bake,p,d=(0.,1.),far=5):
        self.p,self.d,self.bake=p,d,bake
        self.base=bake.cell(p,far)
        self.mid=bake.cell(p,2)
        self.near=bake.cell(p,3)
        self.m=self.base[0]
        self.f=self.mid[0]
        self.detail=self.near[0]
    def pt(self,x,z=0.):return off(self.p,self.d,x,z)
    def at(self,x,y,z=0.):return xyz(self.pt(x,z),y)
    def facing(self,side=1):return self.d if side==1 else rev(self.d)
    def block(self,x,y,z,w,h,l,c,t=(0.,0.),b=None):
        (b or self.m).box(self.at(x,y,z),w,h,l,c,t,d=self.d,shade=True)
    def beam(self,a,b,r,c,tag=(0.,0.),m=None,n=7,r2=None):
        (m or self.m).beam(self.at(*a),self.at(*b),r,c,tag,n,r2)
    def board(self,k,x,y,z,w,h,side=1,lit=0.):
        sign(self.base,k,*self.at(x,y,z),w,h,lit,self.facing(side))
    def coll_box(self,x,z,w,l,h,category='solid'):
        pts=[self.pt(x+i*w/2,z+j*l/2) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]
        for a,b in zip(pts,pts[1:]+pts[:1]):self.bake.wall(a,b,h,category)
    def step(self,x,z,w,l,y,floor0=-.099,c=STONE):
        self.block(x,(floor0+y)/2,z,w,y-floor0,l,c)
        self.bake.meta['steps'].append([*pt(self.pt(x,z),3),*pt(self.d,6),w*.5,l*.5,round(y,3)])
    def light(self,x,y,z,t=1):self.bake.meta['light'].append([*pt(self.pt(x,z)),round(y,3),t])
    def prop(self,name,x,z,y=-.064,size=1.,q=1,col='fff',rank=2):
        self.bake.cell(self.pt(x,z),rank).prop(name,self.at(x,y,z),self.facing(q),size,col)
    def slab(self,x,y,z,w,l,c,k=1,scale=2.8):
        self.base[1].rect(self.pt(x,z),self.d,w,l,y,c,(float(k),0.),quad_uv(w/scale,l/scale))
def band(m,p,r0,r1,y0,y1,col,tag=(0.,0.),count=8):
    for j in range(count):
        t=j*TAU/count
        n=(sin(t),.0,cos(t))
        def a(r,y,x):return (p[0]+sin(x)*r,y,p[1]+cos(x)*r)
        coords=[a(r,y,t+pi/count*s) for s,r,y in [(-1,r0,y0),(1,r0,y0),(1,r1,y1),(-1,r1,y1)]]
        dir0=unit(add(scale(n,y1-y0),scale(UP,r0-r1)))
        m.quad(*coords,dir0,col,tag,quad_uv(math.dist(coords[0],coords[1]),math.dist(coords[0],coords[3])))
def turned(m,p,values,count=8):
    for a,b in zip(values,values[1:]):
        r,y=a[:2];r2,y2=b[:2]
        if abs(r-r2)+abs(y-y2)>.00001:band(m,p,r,r2,y,y2,a[2],a[3] if len(a)>3 else (0.,0.),count)

