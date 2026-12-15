"""Generate reusable alpha silhouettes of four procedurally-grown branch tips."""
from geo import GAME
from PIL import Image,ImageDraw
from math import sin,cos,pi,hypot
import random
def main():
    size=1024
    atlas=Image.new('RGBA',(size*2,size*2),(177,192,139,0))
    for theme in range(4):
        ix=theme%2;iz=theme//2
        d=ImageDraw.Draw(atlas)
        r=random.Random(105+theme)
        def p(x,y):
            return (round(min(.997,max(.003,x))*size+ix*size),round(min(.997,max(.003,y))*size+iz*size))
        def leaf(x,z,a,k,hue):
            length=r.uniform(.031,.074)*k
            width=length*r.uniform(*[(.19,.36),(.25,.454),(.054,.137),(.20,.37)][theme])
            if theme==2:length*=2.3
            u,v=sin(a),-cos(a)
            green=min(253,int(r.uniform(186,270)*hue))
            c=(int(green*r.uniform(.75,1.)),green,int(green*r.uniform(.53,.91)),255)
            center=x+u*length*.48,z+v*length*.48
            end=(x+u*length,z+v*length)
            corners=[p(x,z),p(x+u*length*.3+v*width*.79,z+v*length*.3-u*width*.79),p(center[0]+v*width,center[1]-u*width),
             p(x+u*length*.77+v*width*.55,z+v*length*.77-u*width*.55),p(*end),p(center[0]-v*width,center[1]+u*width),p(x+u*length*.21-v*width*.56,z+v*length*.21+u*width*.56)]
            d.polygon(corners,fill=c)
            d.polygon([corners[0],corners[4],corners[5],corners[6]],fill=(int(c[0]*.87),int(c[1]*.92),int(c[2]*.86),255))
            if k>.78:d.line([corners[0],corners[4]],fill=(min(c[0]+20,253),min(c[1]+14,254),c[2]+12,235),width=1)
        def branch(x,z,a,l,depth):
            x2=x+sin(a)*l;z2=z-cos(a)*l
            d.line([p(x,z),p(x2,z2)],fill=(122,107,75,255),width=depth*3+1)
            if depth<2:
                for j in range(10 if theme!=2 else 23):
                    f=r.uniform(.10,1.08)
                    da=(1 if j%2 else -1)*r.uniform(.2,1.54)
                    leaf(x+(x2-x)*f,z+(z2-z)*f,a+da if theme!=2 else pi+da*.47,r.uniform(.73,1.21),1-z2*.26)
            if depth:
                for j,m in enumerate((.5,.71,.86,1.)):
                    q=a+(1 if j%2 else -1)*r.uniform(.38,1.12) if j<3 else a+r.uniform(-.35,.35)
                    branch(x+(x2-x)*m,z+(z2-z)*m,q,l*r.uniform(.49,.78),depth-1)
        if theme==2:
            for i in range(6):branch(.5,.05,pi+r.uniform(-.53,.53),r.uniform(.32,.48),2)
        else:
            branch(.5,.99,r.uniform(-.12,.12),.339,3)
            for s in (1,-1):branch(.5,.84,s*r.uniform(.78,1.17),.238,2)
    atlas.save(GAME/'assets/leaves.png',compress_level=5)
if __name__=='__main__':main()
