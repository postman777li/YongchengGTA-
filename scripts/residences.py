"""East district housing. Street-view volumes, residential bays, canopies, roof rooms.
Components are kept indexed for the geometry node and MultiMesh instances.
The façade behind each projecting bay remains the source of the interior light.
"""
from mesh import *
from mesh import unit as unit_vector
import math
import east_survey as culture
import river_survey
from shapely.geometry import Point,Polygon,LineString
from geo import parts
STONE=(0.,0.);METAL=(1.,0.);GLASS=(2.,0.)
COVER='dcdcd6';LIP='9c9b92'
def assets(b):
    # Unit width and height correspond to one UV cell (local x = right, z = out).
    # Face edges reach into the wall, not through the texture glass on the wall.
    for n in (1,3):
        m=b.key('balcony_glazed'+str(n))[0]
        for left in (-1.,1.):
            m.box((left*.428,(n+.16)*.5,.194),.064,n-.095,.476,'e4ded5',bottom=False,shade=True)
        for k in range(n):
            m.box((0.,.18+k,.258),.925,.092,.633,'ede8e0',bottom=False,shade=True)
            m.box((0.,.155+k,.592),.93,.031,.055,LIP,METAL,bottom=False)
            m.box((0.,.231+k,.292),.773,.024,.526,'585e5c',bottom=False)
            m.box((0.,.887+k,.3),.85,.028,.550,'5c6563',METAL,bottom=False)
            m.box((0.,.559+k,.517),.025,.631,.046,'757d7a',METAL,bottom=False)
            m.box((0.,.723+k,.532),.845,.022,.041,'888d88',METAL,bottom=False)
            # Reflected narrow side panes. The centre uses the recessed UV window.
            for sign in (-1.,1.):
                x=sign*.407
                m.quad((x,.247+k,.008),(x,.247+k,.467),(x,.857+k,.467),(x,.857+k,.008),(sign,0.,0.),'5b747a',GLASS)
                m.box((sign*.404,k+.56,.502),.026,.65,.039,'696f6b',METAL,bottom=False)
        m.box((.0,n+.027,.237),.929,.124,.623,COVER,shade=True)
    m=b.key('tower_fin')[0]
    m.box((.0,.5,.01),.22,1.,.32,'88827b',bottom=False)
    m.box((.0,.5,.214),.276,1.,.512,'f3eee6',bottom=False,shade=True)
    m.box((.0,.5,.474),.131,1.,.054,'cdc9c4',bottom=False)
    m=b.key('tower_grilles')[0]
    m.box((0.,.5,.075),.71,1.,.231,'454d4c',METAL,bottom=False)
    for j in range(5):
        m.box((0.,.181+j*.148,.212),.677,.045,.115,'858985',METAL,bottom=False)
    m=b.key('heatpump')[0]
    m.box((0.,.146,.0),2.11,.281,1.30,'8a837a',shade=True)
    m.box((0.,.814,.0),2.05,1.138,1.21,'bdbfba',METAL,bottom=False)
    m.box((0.,.83,.605),1.931,.824,.035,'6d7270',METAL,bottom=False)
    for j in range(8):m.box((0.,.52+j*.092,.662),1.96,.038,.074,'b7bab5',METAL,bottom=False)
    for x in (-.46,.46):
        m.pole(x,.0,1.375,.132,.418,'969a96',METAL,10)
        m.pole(x,.0,1.492,.027,.362,'535957',METAL,10)
        m.pole(x,.0,1.513,.042,.09,'adaea7',METAL,7)
    m=b.key('lift_room')[0]
    m.box((.0,1.494,.0),4.6,3.09,3.37,'f1e9df',bottom=False,shade=True)
    m.box((.0,3.1,.0),4.911,.23,3.66,'8b8a84',bottom=False)
    m.box((.0,3.224,.0),4.69,.064,3.48,'a8a7a0',bottom=False)
    m.box((1.04,1.22,1.706),1.23,2.43,.077,'485050',METAL,bottom=False)
    m.box((1.04,1.196,1.764),1.154,2.344,.065,'828886',METAL,bottom=False)
    m.box((-1.056,2.07,1.711),1.481,.706,.047,'4e5550',bottom=False)
    for j in range(6):m.box((-1.056,1.742+j*.119,1.784),1.48,.054,.071,'939385',METAL,bottom=False)
    for sign in (-1.,1.):
        m.box((sign*2.321,2.138,.0),.135,.785,2.063,'606968',METAL,bottom=False)
        for j in range(6):m.box((sign*2.396,1.845+j*.114,.0),.086,.064,2.033,'a5a9a5',METAL,bottom=False)
    m.pole(-1.62,1.231,3.24,1.78,.047,'595f5e',METAL,6,.025)
def flat_roof(hard,med,b,colour,notches):
    g=b['g'];height=b['h']
    a,b0,c=list(g.minimum_rotated_rectangle.exterior.coords[:3])
    if math.dist(a,b0)<math.dist(b0,c):a,b0=b0,c
    line=twod(a,b0);d=right(line)
    span=math.dist(a,b0);thick=g.minimum_rotated_rectangle.area/span
    if span<10. or thick<4.:return
    middle=g.minimum_rotated_rectangle.centroid.coords[0]
    spaced=list(notches)
    def free(u,v,r):
        p=off(middle,d,u,v)
        return g.contains(Point(p).buffer(r,quad_segs=3)) and all(math.dist(c0,p)>r+r0+.30 for c0,r0 in spaced)
    def pos(u,v,r):
        p=off(middle,d,u,v);spaced.append((p,r));return p
    seed=stable_seed(b['id']+'roof')
    rng=random.Random(seed)
    if b['kind']=='tower' and height>=32:
        parts0=max(2,round(span/21))
        for i in range(parts0):
            u=span*((i+.5)/parts0-.5);v=thick*(.092 if i%2 else -.092)
            if free(u,v,3.02):
                p=pos(u,v,3.02)
                med.prop('lift_room',xyz(p,height-.015),d,(1.,1.03,1.),tint(colour,1.08))
                if seed%4==2:
                    hard.box(xyz(p,height+1.14),3.974,2.426,2.65,tint(colour,.854),d=d,bottom=False)
    for u in np.arange(-span*.42,span*.443,rng.uniform(5.62,9.936)):
        for v in (-thick*.279,thick*.3):
            if not free(u,v,1.64) or rng.random()<.385:continue
            p=pos(u,v,1.62)
            med.prop('heatpump',xyz(p,height-.012),d,(1.,rng.uniform(.796,1.092),1.))
def edge(hard,med,near,b,mid,n,l,cc,co,k0):
    """Use the same span and UV rise as the shader at every level."""
    f=b['floors'];height=b['h']
    if cc<2 or l<7.39 or f<6:return
    seed=stable_seed(b['id']+'row')%237
    hi=f>=10
    ob=b['id'][:8] in culture.FACADES
    if not hi and not ob:return
    bay=l/cc;unit=(height+.32)/(f+.1)
    tint0=rgb(co)
    ceiling=height-1.86
    if hi:
        light=seed%5
        bright=tint(tint0,1.084)
        lip=rgb('decbb2') if light==0 else rgb('d6d1c6') if light==1 else tint(tint0,.846)
        if l>=13.2:
            top=shift(mid,n,.09)
            hard.box(xyz(top,height+.481),l+.18,1.024,.37,lip,d=n,bottom=False)
            hard.box(xyz(top,height+1.035),l+.328,.24,.63,tint(tint0,.739),d=n,bottom=False)
            exposure=abs(n[1])>.68 and cc>=4
            if exposure and seed%3!=0 and not has_hips(b):
                shade='9d7464' if seed%4==0 else tint(tint0,.989)
                # A partly open corona on end bays rather than the same cap for every slab.
                for j in [0,cc-2] if cc>5 else [cc//2-1]:
                    p=off(mid,n,(j+1-cc*.5)*bay,-.033)
                    for sd in (-1.,1.):
                        hard.box(xyz(off(p,n,sd*(bay-.28),.0),height+1.626),.631,2.732,.73,shade,d=n,bottom=False)
                    hard.box(xyz(p,height+2.72),2.*bay+.25,.591,1.172,shade,d=n,bottom=False)
                    med[0].box(xyz(shift(p,n,.023),height+3.026),2.*bay+.42,.136,1.35,tint(shade,.84),d=n,bottom=False)
        if l>10.23:
            for j in [0,cc]:
                p=off(mid,n,(j-cc*.5)*bay+(.281 if not j else -.281),.036)
                med.prop('tower_fin',xyz(p,3.52),n,(1.41,max(1.,height-3.72),1.11),bright)
    if f<8 and abs(n[1])<.66 and not ob:return
    if not hi and cc>14:count=4
    else:count=(3 if hi else 4) if cc>=3 else 2
    for j in range(seed%2,cc,count):
        if j==cc-1 and not hi:continue
        start=2 if hi else 1
        x=(j+.5-cc*.5)*bay
        p=off(mid,n,x,.005)
        k=start
        while k<f:
            run=3 if f-k>=3 else 1
            med.prop('balcony_glazed'+str(run),xyz(p,k*unit+.1*unit-.32),n,(bay,unit,1.02 if hi else 1.35),tint('fffcf1' if seed%3 else co,1.02))
            k+=run
        if not hi:continue
        if j+1<cc:
            p=off(p,n,bay*.513,-.02)
            med.prop('tower_fin',xyz(p,3.55),n,(1.126,height-3.642,.963),tint(co,1.017))
            if ob and j%2:
                q=off(p,n,-bay*.136,.089)
                for i in range(max(2,start),f):
                    near.prop('tower_grilles',xyz(q,i*unit+.105*unit-.32),n,(.74,unit,.93))

# E11 00:25, 00:36, 00:51, 01:02, 01:10. Repeated *types* within one
# estate. Not a claim to have identified the cladding of any one address.
ESTATE=(
    ('b77e63','dbc6ae','825448','cec7b8'),
    ('af8a75','e5ded2','876153','eee8d7'),
    ('c6b197','d6c9b7','815d4e','e9e1ce'),
    ('ddd2bd','ece3d4','996854','e8e4d9'),
    ('b59f90','e4dfd7','795e54','dcd4bf'),
    ('cecabd','f0ede5','6c6d6d','eae9e4'),
    ('dacac3','e4e2db','9d5f50','e6e6e2'),
    ('d0b183','e6dcc6','874c42','ddc3a4'),
    ('cccbc6','e9e5e1','777571','e4e5df'),
    ('b79271','e5d9cf','745747','dcd8c1'),
    ('b8bab7','dedfde','5a6671','e5e8e9'),
    ('cfbda9','ebe5d9','9e7e6b','e3dacf'))
def palette(b):
    special=river_survey.palette(b['id'][:8])
    if special:return special[0],12+special[1]
    idx=stable_seed('YC11'+b['block'])%len(ESTATE)
    return ESTATE[idx],idx
def finish_colour(b):
    v,_=palette(b)
    return tint(v[0],.957+.011*(stable_seed(b['id']+'render')%9))
def facade(hard,med,b,mid,n,l,columns,colour):
    """Return the cladding and the orientation style. Use a contrasting
    gable, slope cap, vertical pier seams and the plinth on longer elevations.
    """
    (base,highlight,accent,flank),estate=palette(b)
    h,f=b['h'],b['floors']
    if b['id'][:8] in culture.FACADES:
        highlight=tint(colour,1.17)
        accent=tint(colour,.765)
        flank=tint(colour,1.09)
    floor=(h+.32)/(f+.1)
    k=stable_seed(b['block']+'frame')
    side=abs(n[0])>.84 and 4.2<l<27.1 and (k%4!=3 or l>11.6)
    if l<4.:return colour,False
    u=l/columns
    # Gable wall colours, weather strip on roof edge and stepped entrance.
    # All geometric returns are above the walkable height.
    if side:
        if l>8.8 and f>=10:
            for sd in [-1,1]:
                p=off(mid,n,sd*(l*.5-.376),.06)
                hard.box(xyz(p,h*.5+1.52),.665,h-2.72,.225,accent,d=n,bottom=False)
            med[0].box(xyz(shift(mid,n,.066),h-.332),l+.132,.367,.18,highlight,d=n,bottom=False)
        return rgb(flank),True
    if l<=10 or f<10:return colour,False
    if k%3 or f>=15:
        for j in range(0,columns+1,3 if columns<10 else 4):
            if j==columns-1:continue
            x=(j-columns*.5)*u+(.281 if j==0 else -.281 if j==columns else .0)
            p=off(mid,n,x,.048)
            w=min(u*.218,.663)
            hard.box(xyz(p,(h+3.74)*.5),w,h-3.03,.212,accent,d=n,bottom=False)
            med[0].box(xyz(shift(p,n,.148),h*.5+1.89),w*.36,h-3.23,.303,highlight,d=n,bottom=False)
    for level in sorted({3 if f<16 else 4,f-1 if k%2 else f-2}):
        y=(level+.1)*floor-.32
        p=shift(mid,n,.154)
        med[0].box(xyz(p,y),l+.08,.287,.438,accent,d=n,bottom=False)
        med[0].box(xyz(shift(p,n,.046),y+.164),l+.16,.087,.593,highlight,d=n,bottom=False)
    return colour,False
def shoulder(hard,med,b,mid,n,l):
    if l<9.1:return
    h=b['h']
    (_,highlight,accent,_),k=palette(b)
    for s in [-1,1]:
        a=off(mid,n,s*(l*.5-.74),.135)
        med[0].box(xyz(a,h*.5+1.94),.312,h-3.7,.402,highlight,d=n,bottom=False)
        med[0].box(xyz(off(a,n,-s*.232,.014),h*.5+1.91),.063,h-3.824,.396,accent,d=n,bottom=False)
    if k in (0,3,5,7,9) and h>=43 and l>12.:
        # Recessed windowless service band over stair/lift return.
        c=shift(mid,n,.105)
        med[0].box(xyz(c,h*.5+1.915),.774,h-3.764,.315,tint(accent,.91),d=n,bottom=False)
        med[0].box(xyz(shift(c,n,.08),h*.5+1.907),.444,h-3.784,.332,tint(highlight,.793),d=n,bottom=False)


def has_hips(b):
    if b['guess'].startswith('E18'):return False
    if b['zone']!='E' or b['kind']!='tower' or b['block']=='FAR' or b['id'][:8] in culture.FACADES:return False
    if not 9<=b['floors']<=21 or b['g'].area<324:return False
    g=b['g'];r=g.minimum_rotated_rectangle
    if g.area/r.area<.734:return False
    a,c,d=r.exterior.coords[:3]
    narrow,span=sorted([math.dist(a,c),math.dist(c,d)])
    if not 10.1<=narrow<23.2 or span<25.5:return False
    return palette(b)[1] in (1,4,7,8,10)
def hip_caps(hard,roof,med,b):
    """E13. Grouped four-pitch graphite end roofs with a central open well.
    Roof shapes are clipped to the adopted polygon. A small returning wall
    closes every clipped edge so incomplete footprint ends never float.
    """
    from shapely.geometry import LineString
    from shapely import orient_polygons
    g=b['g'];r=g.minimum_rotated_rectangle
    a,c,e=r.exterior.coords[:3]
    if math.dist(a,c)<math.dist(c,e):a,c=c,e
    vector=twod(a,c);n=right(vector);centre=r.centroid.coords[0]
    length=math.dist(a,c)
    thick=r.area/length
    top=b['h']
    unit=(length-7.25)*.5
    count=max(1,round(unit/15.64))
    span=unit/count
    skin=('5a646b','585c65','615e60','696869','6f7379')[stable_seed(b['block'])%5]
    for sd in (-1,1):
        for j in range(count):
            p=off(centre,n,sd*(3.625+(j+.5)*span),.0)
            reach1=span*.5-.069
            reach2=thick*.5
            # Parameterise a hipped rectangle in its local axes. Split into
            # four planar trapezoids where all the corner ridges meet.
            xaxis,yaxis=(reach1,reach2)
            half=min(xaxis,yaxis)
            rise=min(3.819,half*.576)
            lift=top+.638
            def pos(x,y):return off(p,n,x,y)
            def level(q):
                d=q[0]-p[0],q[1]-p[1]
                dx=abs(d[0]*vector[0]+d[1]*vector[1]);dz=abs(d[0]*n[0]+d[1]*n[1])
                return lift+max(.0,min(xaxis-dx,yaxis-dz))*(rise/half)
            pts=[(-xaxis,-yaxis),(xaxis,-yaxis),(xaxis,yaxis),(-xaxis,yaxis)]
            peak=[(math.copysign(xaxis-half,x),math.copysign(yaxis-half,y)) for x,y in pts]
            q=Polygon([pos(*r0) for r0 in pts])
            if g.intersection(q).area<.32*q.area:continue
            def ridge(v,w,d,co):
                if math.dist(v,w)<.09:return
                for l in parts(LineString((v,w)).intersection(g),'LineString'):
                    start,end=l.coords[0],l.coords[-1]
                    if math.dist(start,end)>.073:hard.beam(xyz(start,level(start)+.052),xyz(end,level(end)+.052),d,co,METAL,6)
            contour=list(dict.fromkeys(peak))
            if len(contour)>1:ridge(pos(*contour[0]),pos(*contour[-1]),.097,'95979a')
            for i,r0 in enumerate(pts):
                k=(i+1)%4
                section=Polygon([pos(*pair) for pair in (pts[i],pts[k],peak[k],peak[i])])
                edge=pos(*r0);summit=pos(*peak[i])
                ridge(edge,summit,.063,'a8aaab')
                out=left(twod(edge,pos(*pts[k])))
                normal=unit_vector((out[0]*rise/half,1.,out[1]*rise/half))
                for cut in parts(section.intersection(g)):
                    if cut.area<.024:continue
                    shape=orient_polygons(cut)
                    coords,indices=tris2(shape)
                    start=len(roof.v)//3
                    for x,z in coords:
                        u,v=x-p[0],z-p[1]
                        uv=((u*out[1]-v*out[0])/3.15,(u*out[0]+v*out[1])/3.15)
                        roof.vert((x,level((x,z)),z),normal,uv,(5.,.0),rgb(skin))
                    roof.ix.extend(i0+start for i0 in indices)
                    for ringx in [shape.exterior,*shape.interiors]:
                        for x,z in zip(ringx.coords,list(ringx.coords)[1:]):
                            if math.dist(x,z)<.025:continue
                            mid=(.5*(x[0]+z[0]),.5*(x[1]+z[1]))
                            if g.boundary.distance(Point(mid))>.003 and q.boundary.distance(Point(mid))>.003:continue
                            d=left(twod(x,z))
                            hard.quad(xyz(z,top-.01),xyz(x,top-.01),xyz(x,level(x)),xyz(z,level(z)),(d[0],.0,d[1]),'d1d1ce')
                            if math.dist(x,z)>.351:
                                med[0].beam(xyz(x,level(x)+.01),xyz(z,level(z)+.01),.104,'858684',METAL,6)
            # Paired exhausts, placed only when both are supported by the roof.
            for j0 in (-1,1):
                q0=pos(j0*.27*xaxis,.52*yaxis)
                if not g.contains(Point(q0).buffer(.73,quad_segs=3)):continue
                h=level(q0)
                med[0].box(xyz(q0,h+.368),.786,1.4,.737,'c7c4bd',d=n,bottom=False)
                med[0].box(xyz(q0,h+1.029),.812,.328,.8,'565856',METAL,d=n,bottom=False)
                med[0].box(xyz(q0,h+1.237),.997,.159,.957,'acaead',d=n,bottom=False)


def cap_service(hard,med,b,colour):
    g=b['g'];r=g.minimum_rotated_rectangle
    a,c,e=r.exterior.coords[:3]
    if math.dist(a,c)<math.dist(c,e):a,c=c,e
    axis=twod(a,c)
    n=right(axis)
    centre=r.centroid.coords[0]
    for u in (.0,-2.4,2.4,-4.45,4.45):
        p=shift(centre,n,u)
        if not g.contains(Point(p).buffer(3.238,quad_segs=3)):continue
        med.prop('lift_room',xyz(p,b['h']+.01),n,(1.02,1.02,1.),tint(colour,1.09))
        hard.box(xyz(p,b['h']+1.385),4.29,2.85,3.193,tint(colour,.943),d=n,bottom=False)
        break

