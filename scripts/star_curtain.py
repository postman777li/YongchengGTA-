"""Elevation model from the daytime + night photographs published June 2023.
True curved panels and struts, separate silhouettes at the two tower heads."""
from streetfront import *
import cbd_site
def body(bake,spec,item,m,mid,detail,base):
    c=item['centre'];sx=item['w']*.5;sz=item['d']*.5
    north=item['style']=='round_n'
    floors=item['f']-2;top=item['h']-4.913
    rng=random.Random(stable_seed(spec))
    def radius(t):
        if north:return 1.-.094*sin(t*pi)-.061*t+.115*t**4
        return 1.+.134*sin(t*pi)-.067*t
    def vertex(t,v,extra=0):
        u=TAU*t
        return xyz(off(c,cbd_site.D,(sx*radius(v)+extra)*cos(u),(sz*radius(v)+extra)*sin(u)),base+(top-base)*v)
    def high(t,y,extra=.0):
        p=vertex(t,1.,extra)
        return p[0],y,p[2]
    def radial(t):
        u=TAU*t
        return (cos(u)*cbd_site.D[1]+sin(u)*cbd_site.D[0],.0,-cos(u)*cbd_site.D[0]+sin(u)*cbd_site.D[1])
    segs=48
    for j in range(segs):
        a=j/segs;b=(j+1)/segs
        norm=radial((a+b)*.5)
        for i in range(floors):
            u=i/floors;v=(i+1)/floors
            p=vertex(a,u);q=vertex(b,u);r=vertex(b,v);s=vertex(a,v)
            normal=unit(cross(vec(p,s),vec(p,q)))
            if dot(normal,norm)<0:normal=scale(normal,-1.)
            tone=tint('2b455f' if north else '354d64',rng.uniform(.886,1.109))
            m.quad(p,q,r,s,normal,tone,(23.,rng.uniform(.15,.92) if rng.random()<.184 else .0))
            # Mullions follow the taper of each storey. The north face is
            # articulated with diagonal fins, the southern one with rings.
            if j%2==0:
                m.beam(vertex(a,u,.092),vertex(a,v,.092),.101 if north else .119,'9eabb3',STEEL,5,cap=False)
                if i%6!=1:
                    col=('aea6de','dbc19c','8d9ce0','a6d9f2')[(j//2)%4]
                    mid.beam(vertex(a,u,.226),vertex(a,v,.226),.059,col,(3.,.912),4,cap=False)
            if not north or i%4==3:m.beam(vertex(a,v,.071),vertex(b,v,.071),.121 if not north else .084,'a0aeb6',STEEL,5,cap=False)
        for vv in [.0,1.]:m.beam(vertex(a,vv,.187),vertex(b,vv,.187),.222,'c4ccd0',STEEL,6)
        # Inverted V's form an open lattice around the visible plant floor.
        for y in [top+.24,top+4.67]:
            m.beam(high(a,y,.37),high(b,y,.37),.143,'c1c5c2',STEEL,6)
        y=top+4.58 if j%2 else top+.31
        z=top+.31 if j%2 else top+4.58
        m.beam(high(a,y,.42),high(b,z,.42),.174,'d0d2ce',STEEL,6)
        m.beam(high(a,y,.613),high(b,z,.613),.079,'f4e6bd' if north else 'e2e9f5',(3.,1.389),5)
        m.quad(high(a,top,-1.27),high(b,top,-1.27),high(b,top+2.86,-1.27),high(a,top+2.86,-1.27),norm,'303f4d',(6.,17.))
    if north:
        for k in range(8):
            for i in range(floors):
                def helical(t):return vertex(k/8.+t*.153,t,.352)
                m.beam(helical(i/floors),helical((i+1)/floors),.222,'bcc2c7',STEEL,6,cap=False)
    p=Polygon([xz(high(j/48,top)) for j in range(48)])
    m.poly(p,top+.02,'909497')
    m.poly(p.buffer(-1.22),top+2.92,'adada9')
    for j in range(4):
        m.box(xyz(off(c,cbd_site.D,-5.1+3.43*j),top+3.468),2.83,1.118,4.04,'767b7c',(6.,12.),d=cbd_site.D)
    for j in range(2):
        m.beam(vertex(j*.5,.023,.39),vertex(j*.5,.034,.39),.054,'ad9c75',STEEL,6)
