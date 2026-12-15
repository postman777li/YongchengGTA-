"""Reconstruction of the open courts visible around 00:19 in the public
Yongcheng senior high flight. Approximate extents, no interior floor plans."""
from streetfront import *
from avenue_plan import SCHOOL,D

def sports_wing(bake,b):
    g=sh.orient_polygons(b['g'])
    h=b['h'];key=b['id'][:8];stand=b['facade2']=='stand'
    high=key=='db3ffadc'
    c=g.centroid.coords[0]
    o=Place(bake,c,D,0)
    o.base[1].poly(g,h,'d7d2c8' if not stand else 'bfb5a5',(4.,0.),3.2)
    for a,e in zip(g.exterior.coords,g.exterior.coords[1:]):
        l=math.dist(a,e)
        # spans are local along the wall. Orient them outward even on returns.
        k=Place(bake,mix(a,e,.5),left(twod(a,e)),0)
        if l<.011:continue
        if stand:
            k.m.face(k.p,k.d,l,-.248,h+.248,'aa5d46')
            k.block(0,h-.173,.032,l+.115,.36,.29,'e5dccb')
            if k.d[0]>-.8 or l<8.:continue
            for j in range(6):
                y=.204+j*.271
                k.block(0,y*.5,2.93-j*.514,l,y+.05,.561,'c4bdb2')
                if j in (2,4):
                    for t in range(max(1,round(l/7.))):
                        x=(t+.5)*l/round(l/7.)-l*.5
                        k.block(x,y+.119,2.966-j*.514,l/round(l/7.)-.554,.19,.44,'d0a277' if t%2 else 'a85644',b=k.f)
            k.bake.wall(k.pt(-l*.5,3.13),k.pt(l*.5,3.13),1.745,'rail')
            if key=='da92cd9e':continue
            k.block(0,4.682,1.728,l+.42,.304,6.63,'e4e0d5')
            k.block(0,4.951,4.952,l+.432,.56,.142,'ae4038')
            k.block(0,4.514,4.882,l+.44,.115,.314,'f2eff0')
            for j in range(round(l/6.)+1):
                x=l*(j/round(l/6.)-.5)
                k.block(x,3.249,.034,.217,2.954,.261,'ece1cf')
                k.beam((x,3.17,.035),(x,4.44,3.236),.084,'d0d2d2',STEEL,k.f)
                k.block(x,4.393,2.19,.129,.158,5.264,'aa3c2f',b=k.f)
            continue
        k.m.face(k.p,k.d,l,-.26,h+.26,'af4332',BRICK)
        k.block(0,h,.04,l+.44,.326,.658,'edeae3')
        k.block(0,.523,.042,l+.246,1.213,.333,'615f61')
        for y in (h*.33,h*.667,h-.945):k.block(0,y,.164,l,.175,.386,'e1d9cc')
        if l<7.:continue
        if k.d[0]>.8 or (high and k.d[1]>.78):
            n=max(3,round(l/1.845))
            w=l/n; stories=3 if high else 2
            low=1.58 if high else .94
            for i in range(1,n-1):
                x=-l*.5+(i+.5)*w
                for j in range(stories):
                    f=(h-low-.774)/stories
                    k.m.face(k.pt(x,.486),k.d,w,low+f*j,f,'344d67',(23.,.0 if j%2 else .34))
                k.block(x-w*.5,h*.5+.3,.59,.145,h-1.16,.39,'adbfcb',STEEL,b=k.f)
            for side in (-1,1):
                x=(l*.5-w-.043)*side
                k.block(x,h*.5,.59,.375,h,1.346,'b0382c')
                k.block(x,h-.505,.649,.667,1.166,1.51,'dfdedb')
            k.block(0,h-.89,.65,l,.398,1.433,'c95b4c')
            if l>18.:entrance(k,0,.63,8.793)
        else:
            r=max(2,round(l/3.1))
            for i in range(r):
                x=l*((i+.5)/r-.5)
                for t in range(2):
                    y=(t+.5)*h*.454+.332
                    k.m.face(k.pt(x,.081),k.d,l/r*.64,y-h*.092,h*.198,'355063',GLASS)
                    k.block(x,y,.152,.073,h*.209,.065,'c7d1cd',b=k.f)
    if not stand:
        # A pale barrel roof (the sports building) and a near flat sheet with
        # a raised roof light above the blue-glazed end of the taller block.
        d=(-.19,.9818) if not high else (-.12,.99277)
        o=Place(bake,c,d,0)
        shape=g.minimum_rotated_rectangle
        a,b=sorted(math.dist(s,t) for s,t in zip(shape.exterior.coords,shape.exterior.coords[1:]))[1:3]
        half=a*.47; length=b*.925
        rise=.89 if high else 3.47
        def edge(t,side):return o.at(t*half,h+.201+rise*(1.-t*t),side*length*.5)
        for j in range(32):
            t=j/16.-1.;u=(j+1)/16.-1.
            normal=unit((d[1]*rise*t*2,half,-d[0]*rise*t*2))
            o.m.quad(edge(t,-1),edge(t,1),edge(u,1),edge(u,-1),normal,'cbd3d6',STEEL)
            o.f.beam(edge(t,-1),edge(t,1),.039,'f4f4ed',STEEL,5)
            for s in (-1,1):
                p=o.at(t*half,h,s*length*.5);q=o.at(u*half,h,s*length*.5)
                o.m.quad(p,q,edge(u,s),edge(t,s),(s*d[0],0.,s*d[1]),'dedad2')
def circle(bake):
    # Large cross paths around an open annular lawn. Low ground is retained
    # beyond the paved sectors so a player can walk straight through.
    o=Place(bake,off(SCHOOL,D,7.28,-247.21),D,0)
    ground=o.base[1]
    p=Point(o.p)
    def disc(r,y,c,mat=1):ground.poly(p.buffer(r,quad_segs=36),y,c,(float(mat),0.),3.69)
    disc(36.5,.112,'aca69b')
    disc(31.6,.121,'738446',3)
    disc(22.14,.131,'ded2ba')
    disc(18.94,.139,'596e37',3)
    for rot in (False,True):
        o.slab(0,.144,0,72.5 if rot else 4.41,4.41 if rot else 72.51,'d5cab7')
        o.slab(0,.147,0,27.1 if rot else 4.563,4.563 if rot else 27.1,'974d40')
    for r,y,c in [(12.216,.153,'9b5e45'),(11.783,.157,'ddcaaa'),(8.129,.163,'9e6c58'),(7.946,.166,'e7d8bf')]:
        disc(r,y,c)
    for r,h,c in [(4.731,.277,'9e7a62'),(4.426,.376,'d0bfad'),(4.041,.562,'bea588'),(3.66,.676,'dbcfb9')]:
        o.beam((0.,.107,0.),(0.,h,0.),r,c,n=32)
    for y,w,h,c in [(.91,3.781,.551,'b2aca0'),(1.292,3.272,.216,'7d7775'),(2.143,2.619,1.61,'c0bfb5'),(3.144,2.997,.416,'767778')]:
        o.block(0,y,0.,w,h,w,c)
    # Original silver spindle and orbit in the silhouette of the centrepiece.
    for side in [-1,1]:
        o.beam((.767*side,3.321,-.323*side),(-.553*side,8.52,.252*side),.29,'a6b6c5',STEEL,o.m,9,.144)
        for j in range(18):
            def arc(t):
                a=pi*(t-.49)
                return side*1.536*cos(a),7.2+1.82*sin(a),side*.54*sin(a)
            o.beam(arc(j/18),arc((j+1)/18),.131,'97aab7',STEEL,n=7)
    o.m.sphere(o.at(0,7.863,0),.726,.733,.719,'8798ab',STEEL,12,7)
    o.bake.coll(o.p,3.66,3.3)
    for j in range(32):
        t=(j+.5)*TAU/32
        if j%8 in (0,7):continue
        x,z=30.97*sin(t),30.97*cos(t)
        for a in range(-3,4):
            u=t+a*.026
            o.prop('shrub',31.4*sin(u),31.4*cos(u),.137,.79)
        if j%2==0:plant(o,34.6*sin(t),34.6*cos(t),.784,.02)
        if j%4==1:
            o.light(x,2.825,z,2)
            o.prop('lamp',x,z,.112,.51,rank=6)
            o.bake.coll(o.pt(x,z),.103,3.68)
    for i in (-1,1):
        for k in range(3):
            x=-23.+i*5.421
            z=-46.-k*11.726
            plant(o,x,z,.911,.031,'poplar')

