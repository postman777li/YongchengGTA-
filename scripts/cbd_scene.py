"""Hand-built public exteriors for the northern business district.
Dimensions are estimates from the field notes in cbd_site.py. The tower
curtain wall, crown, canopy and arcade can all be edited in Blender.
"""
from architecture import *
import cbd_site as site
import random
from shapely.affinity import scale as scale_geom
from collections import Counter
from shapely.ops import substring
from math import pi,sin,cos,atan2
from shapely import STRtree
import functools
SKYLINE='345374'
GLAZE='23374a'
MULLION='41596a'
RIM='8aa4b5'
ALU='becad1'
DEEP='273742'
GLASS=(2.,0.)
METAL=(1.,0.)
GLOW=(3.,1.15)
NIGHT=(3.,.64)
PORC=(19.,0.)
def perimeter(poly):
    return sh.orient_polygons(poly).exterior.coords[:]
def pairs(g):
    pts=perimeter(g)
    for a,b in zip(pts,pts[1:]):
        length=math.dist(a,b)
        if length<.022:continue
        n=left(twod(a,b))
        yield a,b,n,length
def moved(g,d):
    return sh.affinity.translate(g,xoff=d[0],yoff=d[1])
def size(g,f,at):
    return scale_geom(g,xfact=f,yfact=f,origin=at)
def sideface(mesh,a,b,n,y0,y1,colour,tag=(0.,0.),y2=None,y3=None):
    if y2 is None:y2=y1
    if y3 is None:y3=y0
    mesh.quad(xyz(a,y0),xyz(b,y3),xyz(b,y2),xyz(a,y1),(n[0],.0,n[1]),colour,tag,quad_uv(math.dist(a,b),y1-y0))
def wall(m,g,y,h,col,tag=(0.,0.),cap=False):
    for a,b,n,dist in pairs(g):sideface(m,a,b,n,y,y+h,col,tag)
    if cap:m.poly(g,y+h,col,tag)
def apron(m,g,low,high,col,ctrl=METAL,under=True):
    wall(m,g,low,high-low,col,ctrl,True)
    if under:m.poly(g,low,tint(col,.675),ctrl,flip=True)
def offset(g,x):
    return mainpart(g.buffer(x,join_style='mitre',mitre_limit=2.))
def ledge(m,g,level,depth,col,c=METAL):
    wall(m,g,level,depth,col,c)
def points(a,b,f):
    return (a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
def span(g,dx=2.12,minimum=1):
    for a,b,n,L in pairs(g):
        count=max(minimum,round(L/dx))
        for i in range(count):yield points(a,b,i/count),points(a,b,(i+1)/count),n,L/count

def glasshouse(g,mesh,mid,base,top,count,seed,cool='29425b',post=MULLION,pitch=2.03,columns=.126,rim=.135,lit=.183):
    """Dark spandrels, independent floors and evening occupancy. The outer
    mullions are geometry; tinted windows retain their recess at eye level."""
    rng=random.Random(stable_seed(seed))
    floor=(top-base)/count
    panels=list(span(g,pitch))
    # Leave every panel individually tinted and often visible through the
    # vertical ribs. This avoids a solid pale top when looking down the tower.
    for i,(a,b,n,width) in enumerate(panels):
        shift0=shift(a,n,.038)
        if width>.28:
            mesh.box(xyz(shift0,(base+top)*.5),columns*1.28 if i%5==0 else columns,top-base,.172,tint(post,1.22 if i%5==0 else .95),METAL,d=n,bottom=False)
        tone=tint(cool,rng.uniform(.926,1.088))
        for level in range(count):
            ya=base+level*floor;yb=ya+floor
            light=rng.random()
            if light<lit and level!=count-1 and level!=count//2:
                tag=(23.,rng.uniform(.145,.981))
            else:tag=(23.,0.)
            cap=rim*(1.95 if level%11==0 else 1.)
            # Framing is geometric in the silhouette and subdivided per pane.
            mesh.quad(xyz(a,ya),xyz(b,ya),xyz(b,yb-cap),xyz(a,yb-cap),(n[0],.0,n[1]),
                tint(tone,.86+.135*level/count+rng.uniform(-.091,.132)),tag)
            sideface(mesh,a,b,n,yb-cap,yb,post,METAL)
            if level<7 and width>.6:
                sideface(mid,shift(a,n,.047),shift(b,n,.047),n,ya+.132*floor,ya+.185*floor,DEEP,METAL)
            if level==0 and width>1.1:
                mesh.face(shift(points(a,b,.5),n,.022),n,width*.88,ya+.131,.302,DEEP,METAL)
        if width>1.:
            mid.box(xyz(shift(points(a,b,.5),n,.01),base+.317),width,.095,.108,'69818b',METAL,d=n)
def cap_details(m,g,centre,h,k=1.):
    # Service floor screens, ventilation grilles and condenser wall.
    c=g.representative_point().coords[0] if not g.contains(Point(centre)) else centre
    for a,b,n,L in pairs(g):
        m.box(xyz(points(a,b,.5),h+.22),L+.01,.43,.213,'62717b',METAL,d=n)
    for j in [-1,1]:
        m.box(xyz(site.at(2.54*j,0,c),h+.875),4.43*k,1.75,6.5*k,'78818a',METAL,d=site.D)
        for l in range(5):
            m.box(xyz(site.at(2.54*j,3.34*k,c),h+.4+l*.25),4.*k,.092,.16,'3b464e',METAL,d=site.D)
        m.box(xyz(site.at(2.54*j,0.,c),h+1.84),4.73*k,.18,6.67*k,'abb3b5',METAL,d=site.D)
def entrance(g,m,mid,detail,rng,max_ports=2):
    fronts=sorted(pairs(g),key=lambda v:-v[3])
    done=0
    for a,b,n,L in fronts:
        if L<9. or done>=max_ports:break
        centre=points(a,b,.54)
        d=left(n)
        # Avoid separate walk-blocking columns. A deep canopy and bracket
        # read correctly from the road and remain clear to walk below.
        k=min(L*.77,12.2)
        m.box(xyz(shift(centre,n,1.78),4.965),k+.39,.39,4.27,'6b8190',METAL,d=n)
        m.box(xyz(shift(centre,n,3.896),4.98),k+.45,.092,.101,'ffdca0',NIGHT,d=n)
        m.box(xyz(shift(centre,n,1.71),4.739),k-.103,.091,3.9,'ae9b80',METAL,d=n)
        for i in range(-2,3):
            pos=off(centre,n,i*1.485,.153)
            m.face(pos,n,1.477,.006,4.615,'314652',GLASS if abs(i)!=1 else (20.,.6))
            mid.box(xyz(shift(off(pos,n,.721),n,.038),2.19),.086,4.38,.124,'a4afb0',METAL,d=n)
            mid.box(xyz(shift(pos,n,.019),3.38),1.475,.099,.057,'9facae',METAL,d=n)
            mid.box(xyz(shift(pos,n,.021),.255),1.475,.512,.064,'4c5860',METAL,d=n)
            mid.box(xyz(shift(pos,n,2.9),4.68),.55,.027,.27,'f2c07c',GLOW,d=n)
            for s in (-1.,1.):
                p=off(pos,n,s*.452,.113)
                detail.pole(*p,.884,1.37,.026,'b4afa0',METAL,sides=6)
            if i in (-2,2):
                mid.beam(xyz(shift(pos,n,.297),7.23),xyz(shift(pos,n,3.52),5.18),.058,'697581',METAL,sides=6)
        for s in (-1,1):
            p=off(centre,n,3.85*s,.138)
            m.box(xyz(p,2.291),.322,4.657,.398,'8d999d',METAL,d=n)
        done+=1

def twin(bake,spec,item):
    m=bake.cell(item['centre'],0)[0]
    mid=bake.cell(item['centre'],2)[0]
    det=bake.cell(item['centre'],3)[0]
    c=item['centre'];h=item['h']
    west=item['style']=='west'
    g=item['g'];f=item['f']
    main=site.silhouette(spec)
    ramp=13.83 if west else 10.73
    steel='3a515f' if west else '354756'
    glass='243c58' if west else '233551'
    # A reflective curved podium with two lobby levels, metal eaves, and
    # a setback balustrade. Construction status of the lower floors is an estimate.
    glasshouse(g,m,mid,-.24,ramp,3 if west else 2,spec+'_base','314453',steel,2.43,.176,.172,.216)
    apron(m,offset(g,.326),ramp-.186,ramp+.292,'a1a8ac',METAL)
    ledge(m,offset(g,.067),.0,.46,'565b60')
    for i in range(1,3 if west else 2):
        ledge(m,offset(g,.08),ramp*i/(3 if west else 2),.161,'8597a5')
    entrance(g,m,mid,det,random.Random(100))
    # Two open, bent lattices connect the straight facades to the podium.
    # Flight lines and exposed braces follow E20 rather than a solid infill.
    sign=1. if west else -1.
    v=item['w']*.5
    for axis in (0,1):
        def node(t,q):
            pos=v+(12.9 if west else 6.)*(1.-t)**1.55
            lat=-v*.72+q*v*.895
            a,b=((pos*sign,lat) if axis==0 else (lat*sign,pos))
            return xyz(site.at(a,b,c),ramp+.4+t*(24.3 if west else 13.8))
        for i in range(12):
            for j in range(7):
                p=node(i/11.,j/6.)
                if i<11:mid.beam(p,node((i+1.)/11.,j/6.),.119,'849395',METAL,5)
                if j<6:mid.beam(p,node(i/11.,(j+1.)/6.),.092,'758998',METAL,5)
                if i<11 and j<6 and (i+j)%3==0:mid.beam(p,node((i+1.)/11.,(j+1.)/6.),.049,'4f646b',METAL,4)
    # Tower crown, outward vertical fins, equipment and opening to the sky.
    crown_h=9.6 if west else 6.7
    top=h-crown_h
    glasshouse(main,m,mid,ramp+.293,top,f-(3 if west else 2),spec,glass,steel,1.8,.083,.162,.116)
    for rel in [.036,.412,.746,.975]:
        y=ramp+(top-ramp)*rel
        ledge(m,offset(main,.072),y,.296,'5f7281' if rel<.8 else '8299a4')
    m.poly(main,top,'3d4955',METAL)
    cap_details(m,offset(main,-1.09),c,top,.887)
    # The crown's clear corner between the two pale parapets is visible
    # from the lake. Each plate has its own inside face and cap.
    crown=offset(main,.062)
    def crest(p):
        a,b=site.uz(p,c);a*=sign
        outer=min(a+v,b+v)
        fold=min(1.,max(0.,(a+b+2*v)/v*.64))
        if outer<2.45:return top+1.18+fold*(crown_h-1.18)
        return top+crown_h*(.672+.328*abs(a-b)/max(1.,v*1.86))
    for i,(a,b,n,L) in enumerate(span(crown,1.36)):
        u,v0=site.uz(points(a,b,.5),c)
        edge=min(u*sign+v,v0+v)<2.45
        ha=min(h,crest(a));hb=min(h,crest(b))
        if edge:
            inside=rev(n)
            sideface(m,a,b,n,top,ha,'94aab9' if i%2 else '8198aa',METAL,hb)
            sideface(m,shift(b,n,-.18),shift(a,n,-.18),inside,top,hb,'5c6f7a',METAL,ha)
            m.box(xyz(a,(ha+top)*.5),.143,ha-top,.148,'a0abba',METAL,d=n)
        else:
            m.beam(xyz(a,top),xyz(a,ha),.133,DEEP,METAL,5)
            m.beam(xyz(a,(top+ha)*.5),xyz(b,(top+hb)*.5),.172,'31434d',METAL,6)
            if i%3==0:m.beam(xyz(a,top+.2),xyz(b,hb-.03),.054,'465865',METAL,5)
        m.beam(xyz(a,ha-.078),xyz(b,hb-.078),.095,'c2d2de',METAL,6)
        m.beam(xyz(a,ha-.539),xyz(b,hb-.539),.067,'bfd9f2',NIGHT,5)
    for i,(a,b,n,dist) in enumerate(pairs(main)):
        if i%3==0 or dist>18.:
            q=shift(a,n,.13)
            m.box(xyz(q,(ramp+top)*.5),.18,top-ramp,.166,'7791a4',METAL,d=n)
            mid.box(xyz(shift(q,n,.101),(ramp+top)*.5),.07,top-ramp,.047,'add3e4',(3.,.411),d=n)
    # An open service rail sits below the visible crown.
    for a,b,n,L in pairs(offset(main,-1.29)):
        mid.beam(xyz(a,top+1.06),xyz(b,top+1.06),.07,'86929a',METAL,6)

def street_lobby(bake,spec,item,m,mid,det,top):
    """Original low floors. E19 resolves only the shape of the upper walls.
    Keep all geometry except the canopy in a narrow band along the collider.
    """
    g=item['g'];c=item['centre'];arc=item['style']=='arc'
    count=2
    glasshouse(g,m,mid,-.227,top,count,spec+'-low','455769','596d76',2.17,.141,.14,.32)
    ledge(m,offset(g,.041),-.222,.6,'6e7173')
    ledge(m,offset(g,.075),top*.49,.197,'9e8f75')
    ledge(m,offset(g,.031),top*.49+.2,.16,'54493d')
    # Recessed display glazing, a brass skirting board and lateral reveal.
    for i,(a,b,n,L) in enumerate(span(g,3.4)):
        if L<.92:continue
        q=points(a,b,.5)
        mid.box(xyz(shift(q,n,.047),1.02),L-.061,.064,.081,'b29d78',METAL,d=n)
        mid.box(xyz(shift(q,n,.063),2.81),L-.035,.112,.082,'7b8790',METAL,d=n)
        mid.box(xyz(shift(q,n,.09),.383),L-.049,.092,.152,'c3c6bd',METAL,d=n)
        if i%3==1:
            mid.box(xyz(shift(a,n,.139),1.648),.19,3.241,.261,'a48965',METAL,d=n)
            det.box(xyz(shift(a,n,.269),1.974),.091,.72,.052,'fff4de',NIGHT,d=n)
        if i%4==1:
            mid.box(xyz(shift(q,n,.143),2.1),L*.36,1.06,.133,'9e8762',METAL,d=n)
            det.box(xyz(shift(q,n,.222),2.1),L*.31,.919,.034,'e1dabf',PORC,d=n)
            for j in range(3):
                det.box(xyz(shift(q,n,.256),1.924+.124*j),L*(.142+.048*j),.041,.014,'4a6d60',METAL,d=n)
    # Build each door around a point on the analytic curve. The end panes
    # return to the glass wall in short jambs, avoiding a floating tangent.
    fronts=[(.0,-1.),(.0,1.)] if arc else [(.0,-1.),(-1.,.0)]
    for k,(xx,zz) in enumerate(fronts):
        n=site.D if zz>0 else rev(site.D) if zz<0 else rev(site.E)
        x=xx*item['w']*.5;z=zz*item['d']*.5
        q=site.at(x,z,c)
        o=Place(bake,q,n,1)
        canopy=4.53 if arc else 4.27
        h=4.02 if arc else 3.37
        for side in (-1.,1.):
            o.block(side*3.573,1.706,-.133,.561,3.64,.875,'b2ac9c',METAL,b=mid)
            o.block(side*3.575,1.697,.328,.258,3.431,.072,'7b694d',METAL,b=mid)
            o.block(side*3.578,1.892,.384,.075,1.064,.068,'fff3ca',NIGHT,b=det)
            o.block(side*2.934,1.406,.216,.216,2.988,.072,'73838b',METAL,b=mid)
            o.block(side*1.53,1.401,.191,2.78,2.854,.072,'30434f',(23.,.13),b=mid)
            for j in (-1,1):
                a=side*(1.533+j*1.331)
                o.block(a,1.398,.28,.068,2.875,.117,'c1b397',METAL,b=mid)
                o.block(a,1.237,.419,.05,.783,.068,'d2c2a3',METAL,b=det)
                for y in (.88,1.594):o.block(a,y,.349,.052,.061,.142,'927956',METAL,b=det)
            for j in (.088,.991,2.773):
                o.block(1.514*side,j,.246,2.8,.117,.092,'baa581',METAL,b=mid)
            o.beam((3.371*side,h+1.37,-.18),(side*4.98,h+.116,3.452),.047,'96a0a1',METAL,mid)
        o.block(0.,3.107,.163,7.349,.39,.315,'83694f',METAL,b=mid)
        o.block(0.,h-.114,1.71,11.882,.281,canopy,'5d6c70',METAL)
        o.block(0.,h+.034,1.71,12.04,.091,canopy+.082,'b6b9b3',METAL)
        o.block(0.,h-.166,1.71+canopy*.5,11.956,.086,.082,'ffcd8d',NIGHT)
        for i in range(-8,9):
            o.block(i*.663,h-.29,1.585,.141,.104,canopy-.22,'b4976a',METAL,b=mid)
            if i%3==0:o.block(i*.663,h-.351,2.582,.13,.032,.54,'ffd998',GLOW,b=det)
        for i in range(5):
            o.block(0.,-.046,.619+i*.208,5.6,.043,.113,'564f46',METAL,b=det)
        o.light(0.,h-.487,2.289,1)
def citystar(bake,spec,item):
    g=item['g'];c=item['centre'];h=item['h'];f=item['f']
    m=bake.cell(c,0)[0];mid=bake.cell(c,2)[0];det=bake.cell(c,3)[0]
    arc=item['style']=='arc'
    plinth=9.71 if arc else 6.76
    street_lobby(bake,spec,item,m,mid,det,plinth)
    apron(m,offset(g,.377),plinth-.46,plinth,ALU)
    curtain=offset(g,-.185)
    glasshouse(curtain,m,mid,plinth,h-3.,f-2,spec,'354554' if arc else '28384b','677e8b',2.54,.118,.149,.131)
    for i in range(f-1):
        yy=plinth+(h-3.-plinth)*i/(f-2)
        if arc:ledge(m,offset(curtain,.176),yy,.294,'c7d0d4')
        elif i%6==0:ledge(m,offset(curtain,.12),yy,.114,'adbdc1')
    apron(m,offset(g,.197),h-3.,h-2.42,'cbd3d3')
    if not arc:
        pts=perimeter(offset(g,.069))
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            m.beam(xyz(a,h-.216),xyz(b,h-.216),.273,'c9d6dd',METAL,7)
            m.beam(xyz(a,h-1.15),xyz(b,h-1.15),.121,'e8deda',GLOW,6)
            if i%2==0:
                m.pole(*a,plinth,h-plinth-.152,.257,'c1d0d5',METAL,7)
                mid.pole(*a,plinth,h-plinth-.25,.269,'d4e5f6',(3.,.54),5)
        for i in range(2):ledge(m,g,plinth*.44+i*2.13,.154,'859098')
    else:
        wall(m,offset(g,-1.35),h-2.42,2.42,'b5bfc1',METAL,True)
        for a,b,n,L in pairs(g):
            if L<9:continue
            m.box(xyz(shift(a,n,.2),h*.5),.55,h-.06,.371,'d4dedc',METAL,d=n)
    cap_details(m,offset(g,-2.42),c,h-2.42,.669)
def terraces(bake,spec,item):
    c=item['centre'];m=bake.cell(c,0)[0];mid=bake.cell(c,2)[0];det=bake.cell(c,3)[0]
    g=item['g'];f=item['f'];h=item['h']
    terrace=offset(g,.664);outer=offset(g,.528)
    # Pale overhanging slabs and dark, deeply set window walls. The balcony
    # lines carry around the corners on three faces, ending at the stair shaft.
    module=(h-1.27)/f
    glasshouse(g,m,mid,-.148,h-1.27,f,spec,'334654','303a42',2.16,.104,.16,.205)
    for i in range(1,f+1):
        y=module*i
        apron(m,terrace,y-.158,y+.116,'d7d9d6',METAL)
        if i<f:
            ledge(mid,outer,y+.116,1.01,'415461',GLASS)
            ledge(mid,outer,y+1.093,.066,'b1b8b9')
            for a,b,n,length in span(outer,2.134):
                mid.pole(*a,y+.085,1.054,.041,'767879',METAL,sides=4)
    y=h-1.27
    apron(m,offset(g,-1.35),y+.12,y+.253,'9da2a2',METAL)
    wall(m,offset(g,-.25),y+.11,.915,'b8c1c1',METAL)
    for j in [-1.,1.]:
        q=site.at(4.35*j,1.6,c)
        m.box(xyz(q,y+1.48),4.84,2.67,6.71,'939a98',d=site.D)
        m.box(xyz(q,y+2.866),5.15,.172,7.071,'dee1dd',METAL,d=site.D)
    p=site.at(0.,-item['d']*.5,c)
    m.box(xyz(p,1.458),5.7,2.914,.458,'4c5b63',GLASS,d=site.D)
    mid.box(xyz(site.at(0.,-.96,p),2.97),6.46,.19,2.54,'eae6d9',METAL,d=site.D)
    for x in (-2.61,2.61):
        mid.box(xyz(site.at(x,-.31,p),1.432),.555,2.84,.431,'aea79a',d=site.D)
        det.box(xyz(site.at(x,-.56,p),1.758),.167,.58,.129,'edcb95',GLOW,d=site.D)
def building(bake,uid):
    item=site.lookup(uid)
    if not item:raise KeyError(uid)
    k=item['style']
    if k in ('west','east'):twin(bake,uid,item)
    elif k=='court':terraces(bake,uid,item)
    else:citystar(bake,uid,item)
def group(bake,kinds):
    for uid,item in site.ALL.items():
        if item['style'] in kinds:building(bake,uid)
if __name__=='__main__':
    b=Bake('cbdspec')
    group(b,['east','west','round_s','round_n','arc','court'])
    b.finish()

