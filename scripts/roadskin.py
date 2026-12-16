"""Track-local weathering coordinates, stone kerbs, service covers, leaves
and grates. The geometry follows actual street centrelines and polygon edges.
Spacing and incidental details are deliberately artistic estimates.
"""
from streets import *
from canopy import twig
import shutil

def assets(bake):
    # Kerb gully, open slots across the fall line, iron lip flush with paint.
    c=bake.key("drain3")
    m=c[0]
    m.box((0,.001,0),.421,.004,.683,'252623',(1.,.0),bottom=False)
    for s in [-1,1]:
        m.box((s*.197,.005,0),.027,.01,.684,'565549',(1.,.0),bottom=False)
        m.box((0,.005,.325*s),.406,.01,.027,'605f57',(1.,.0),bottom=False)
    for j in range(-6,7):
        m.box((0,.005,j*.047),.375,.009,.022,'625f53' if j%3 else '565449',(1.,.0),bottom=False)
    m.box((0,.005,0),.021,.007,.638,'53534d',(1.,.0),bottom=False)
    for j in range(2):
        c=bake.key("cover3_"+str(j))
        m=c[0]
        m.pole(0.,0.,.0,.003,.436,'2e302d',sides=24)
        m.pole(0.,0.,.003,.003,.414,'56544d',(1.,1.),24)
        m.pole(0.,0.,.006,.002,.396,'242a28',sides=24)
        m.pole(0.,0.,.008,.002,.367,'454640' if j==0 else '554d44',(1.,.0),24)
        for n in range(-6,7):
            l=sqrt(max(0,.345**2-(n*.05)**2))
            m.box((.0,.011,n*.05),2*l,.004,.008,'696963' if not j else '73655a',(1.,.0),bottom=False)
            if j:m.box((n*.05,.011,0.),.008,.004,2*l,'756959',(1.,.0),bottom=False)
        m.box((0,.014,0.),.283,.006,.116,'383932',(1.,.0),bottom=False)
        for s in [-1,1]:m.box((.282*s,.012,0.),.014,.003,.091,'191a15',bottom=False)
    # Dry leaves are a feather-light understorey. Each has its own fold.
    for j in range(3):
        c=bake.key("fallen3_"+str(j));r=random.Random(508+j)
        for i in range(r.randint(7,19)):
            x=r.uniform(-.185,.186);z=r.uniform(-1.,1.)
            a=r.uniform(0,TAU);d=(cos(a),sin(a));s=right(d)
            w=r.uniform(.016,.034);h=w*2.
            p=(x,z);origin=xyz(p,r.uniform(.002,.007))
            one=xyz(shift(p,d,-h*.91),.005);tip=xyz(shift(p,d,h*1.34),.013)
            color=r.choice(['765735','756337','826636','59402a','765d2d','a47838','897235'])
            for sign0 in [-1,1]:
                a=xyz(shift(p,s,sign0*w),.0085)
                b=xyz(shift(shift(p,s,sign0*w*.59),d,-h*.84),.008)
                c[0].quad(one,b,a,tip,UP,tint(color,.97+.12*sign0))
        for i in range(4):
            x=r.uniform(-.159,.15);z=r.uniform(-.8,.8)
            c[0].beam((x,.002,z),(x+.048,.002,z+.102),.0034,'554130',sides=3)

def run():
    world=worlddata()
    roads=survey.street_sections(world['roads'])
    adj=junctions(roads)
    road=world['surface']['asphalt']
    sidewalk=world['surface']['pave']
    sh.prepare(road);sh.prepare(sidewalk)
    bake=Bake('roadskin')
    for item in roads:
        g=item['g']; width=float(item['w']);length=g.length
        if item['walk'] or length<11. or width<3.6 or item['num'] in ROUND_IDS:continue
        rng=random.Random(498+int(item['num']))
        start=max(2.1,approach(item,False,adj)[0]+.45)
        end=length-max(2.1,approach(item,True,adj)[0]+.45)
        if end-start<3.:continue
        half=width*.5
        # Add distance samples only along longer straight sections. At bends
        # the two segments share a bisector to prevent overlapping triangles.
        steps=max(1,ceil((end-start)/10.))
        path=[start+(end-start)*j/steps for j in range(steps+1)]
        dist=.0
        for a,b in zip(g.coords,list(g.coords)[1:]):
            dist+=math.dist(a,b)
            if start+.25<dist<end-.25 and all(abs(f-dist)>.23 for f in path):path.append(dist)
        last=None
        for along in sorted(path):
            p=point_line(g,along)
            n=right(dirat(g,along))
            left=shift(p,n,-half+.028);rightp=shift(p,n,half-.028)
            if last:
                p0,a,b,t=last
                at=mix(p0,p,.5)
                if road.covers(Point(at)) and not BRIDGE_BOX.contains(Point(at)):
                    ys=.0264+float(item['num']%9)*.000273
                    bake.cell(at,2)[1].quad(xyz(a,ys),xyz(b,ys),xyz(rightp,ys),xyz(left,ys),UP,'ffffff',(12.,half),((-half,t),(half,t),(half,along),(-half,along)))
                    # Kerbs are linked to pavements, not to the edges of every
                    # separate way through a junction.
                    for sign0,aa,bb in [(-1,a,left),(1,b,rightp)]:
                        edge=mix(aa,bb,.5);offset=(n[0]*sign0,n[1]*sign0)
                        corner=shift(edge,offset,.19)
                        if not sidewalk.covers(Point(corner)) or road.covers(Point(corner)):continue
                        if angle_clash(aa,bb,p0,p):continue
                        a0=shift(aa,offset,.021);b0=shift(bb,offset,.021)
                        a1=shift(aa,offset,.207);b1=shift(bb,offset,.207)
                        h=.174
                        c=bake.cell(edge,2)
                        uv=quad_uv(.186,along-t,.0,-along)
                        c[1].quad(xyz(a0,h),xyz(a1,h),xyz(b1,h),xyz(b0,h),UP,'a69e90',(13.,0.),uv)
                        c[1].quad(xyz(a0,.021),xyz(b0,.021),xyz(b0,h),xyz(a0,h),xyz(rev(offset),0.),'968e83',(13.,1.),quad_uv(along-t,.153,t,.0))
                        if width>5.7 and rng.random()<.282:
                            d=dirat(g,t)
                            c.prop('drain3',xyz(shift(edge,offset,-.257),.03),d)
                        if rng.random()<.402:
                            off=shift(edge,offset,-rng.uniform(.228,.534))
                            bake.cell(off,3).prop('fallen3_'+str(rng.randrange(3)),xyz(off,.031),dirat(g,t))
            last=(p,left,rightp,along)
        if width>=5.6:
            v=start+rng.uniform(4.,26.)
            while v<end-4.:
                centre=point_line(g,v);d=dirat(g,v)
                pt0=shift(centre,right(d),(.23 if rng.random()<.46 else -.29)*width)
                if road.covers(Point(pt0)) and not BRIDGE_BOX.contains(Point(pt0)):
                    bake.cell(pt0,3).prop("cover3_"+str(rng.randrange(2)),xyz(pt0,.03),d,rng.uniform(.86,1.065))
                v+=rng.uniform(33.,69.)
    bake.finish()
    shutil.copy2(BAKE/'roadskin.yc',GAME/'world/roadskin.yc')

def angle_clash(a,b,p,q):
    return math.dist(a,b)>math.dist(p,q)+1.48 or math.dist(a,b)<.528
if __name__=='__main__':run()

