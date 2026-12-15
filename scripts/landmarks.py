
"""Public landmarks for 永城. Surveyed dimensions in W01, other proportions estimated."""
from architecture import *
import tower_garden as tw
from east_gate import wall_gate
from eastern import sports_centre,municipal,plaza
def tower_window(bake,p,n,y,width,height,deep,colour,rng,index):
    h=Place(bake,p,n)
    m=h.m if index<3 else h.f
    stone=(17.,1.)
    half=width*.5
    y1=y+height*.79
    ni=(n[0],0.,n[1])
    base='2a2925' if deep else '564b3d'
    a,b,c,d,e=[h.at(x,t,.024) for x,t in [(-half,y),(half,y),(half,y1),(.0,y+height),(-half,y1)]]
    patch(m,[a,b,c,d,e],ni,base)
    for sg in [-1,1]:
        h.block(sg*(half+.067),y+(y1-y)*.5,.068,.134,y1-y+.05,.132,colour,stone,m)
        h.block(sg*(half-.019),y+(y1-y)*.5,.093,.043,y1-y,.087,'786854',stone,m)
        h.beam((sg*(half+.09),y1,.071),(0.,y+height+.082,.071),.088,colour,stone,m,6)
        h.beam((sg*half,y1-.012,.086),(.0,y+height,.086),.033,'685c4e',stone,m,6)
    h.block(.0,y-.031,.074,width+.305,.115,.241,colour,stone,m)
    if not deep:
        nstruts=7 if height>.74 else 5
        for x in np.linspace(-half*.84,half*.84,nstruts):
            h.block(x,y+height*.407,.053,.032,height*.814,.063,'a7957c',stone,m)
        for h0 in (.21,.72):h.block(.0,y+height*h0,.057,width,.023,.074,'82755f',stone,m)
    elif index==0:
        for x in np.linspace(-half*.9,half*.9,12):
            h.block(x,y+height*.395,.058,.014,height*.79,.029,'4f4640',STEEL,h.detail)
        for t in [.12,.38,.73]:h.block(0.,y+height*t,.074,width,.033,.033,'554c44',STEEL,h.f)

def old_park(bake,w):
    rng=random.Random(8901)
    p=TOWER
    land=sh.union_all([PARK,Point(p).buffer(13),LineString([(-3005,-1005),(-3001,-986)]).buffer(5.9)])
    paths=[LineString([(-3001,-981),(-2996.7,-1013),(-2996.9,-1055),(-2992.4,-1097),(-2992.7,-1130)]).buffer(2.22),
            tw.hardscape(p),Point(p).buffer(15.874,quad_segs=12),Point(p).buffer(17.85).difference(Point(p).buffer(15.74)),
            LineString([(-3002,-1014),(-3008,-1048),(-3005,-1076),(-3006,-1102),(-3003,-1125)]).buffer(.83),
            LineString([(-2993,-1115),(-2975,-1113),(-2968,-1131),(-2967,-1178),(-2979,-1189),(-2990,-1181),(-2993,-1150)]).buffer(1.31)]
    path=sh.union_all(paths).intersection(land).difference(w['surface']['bed'])
    ground=bake.cell(p,1)[1]
    ground.poly(path,-.033,'aaaba7',(1.,0.),3.21)
    ground.poly(path.buffer(.213).difference(path),-.045,'757363',(4.,0.),3.2)
    # Glazed tile colours pick up the two-tone path around the tower.
    for i,k in enumerate((6.2,7.64,11.62)):
        loop=Point(*p).buffer(k+.22,quad_segs=2).difference(Point(*p).buffer(k,quad_segs=2))
        ground.poly(loop,-.018,'817468',(1.,0.),2.4)
    tw.tile_band(ground,p)
    tree_lots=tw.furn(bake,land)
    building=STRtree([x['g'] for x in w['buildings'] if x['g'].distance(land)<12])
    for v in range(980):
        q=(rng.uniform(-3018,-2957),rng.uniform(-1199,-1006))
        g=Point(q)
        if not land.contains(g) or path.distance(g)<1.41 or building.geometries[building.nearest(g)].distance(g)<2.7:continue
        if any(math.dist(q,r)<4.86 for r in tree_lots):continue
        if q[1]>-1119 and abs(q[0]+2993)<4.8:continue
        tree_lots.append(q)
        key=rng.choice(('plane0','plane1','plane2','cedar0','cedar0','cedar1','poplar0','willow'))
        bake.cell(q,2).prop(key,xyz(q,-.07),rng.uniform(0,TAU),rng.uniform(.68,1.14),rng.choice(('f8f4d3','f4ebc7','cadaad')))
        bake.coll(q,.17,4,'tree')
        for t in range(5):
            r=shift(q,(sin(t*1.32),cos(t*1.32)),rng.uniform(.51,1.28))
            if path.distance(Point(r))>.3:bake.cell(r,3).prop('shrub',xyz(r,-.065),t,rng.uniform(.66,.92))
    # Stand-alone interpretation board, not a reconstruction of the vanished temple.
    post=Place(bake,(-2988.7,-1129.7),(-.355,.9348),2)
    for x in [-.716,.716]:post.block(x,.83,0.,.077,1.84,.103,'605246',(7.,0.))
    post.block(0,1.41,0.,1.74,.78,.109,'544535',(7.,0.))
    post.block(0,1.41,.062,1.58,.643,.024,'d3c7a8')
    post.board(186,0,1.56,.079,1.29,.254)
    for j in range(4):post.block(-.09,1.342-.064*j,.08,1.12-.024*(j%3),.012,.009,'776b58')
    post.coll_box(0.,0.,1.59,.114,1.8)
    bake.meta['event'].append(['tower',-2990.35,-1127.7,'崇法寺塔','这座北宋砖塔高 34.6 米，八角九层，往上逐层收窄。崇法寺已不存，檐下还能看见风铎。'])


TOWER_EAVES=(5.36,9.71,13.77,17.35,20.54,23.33,25.81,27.99,30.06)
BASE_R=24./(16.*sin(pi/8))
def pagoda(bake):
    stone=(17.,1.)
    p=TOWER
    block=Place(bake,p)
    m,f,d=block.m,block.f,block.detail
    pale='b19e81';warm='9f8c70';edge='847766';black='493f36'
    rng=random.Random(7712)
    r=BASE_R
    turned(m,p,[(r,-.21,edge,stone),(r,.176,warm,stone),(r-.126,.276,warm,stone),(r-.126,1.343,pale,stone),(r-.034,1.416,edge,stone),(r,1.561,edge,stone),(r,1.60,warm,stone),(r-.26,1.60,warm)])
    corners=[]
    for i,t in enumerate(angles(8)):
        q=shift(p,(sin(t+pi/8),cos(t+pi/8)),r)
        corners.append(q)
    for a,b in zip(corners,corners[1:]+corners[:1]):
        bake.wall(a,b,30.1,'wall')
    prev=1.60
    corner_roofs=[]
    for level,y in enumerate(TOWER_EAVES):
        H=y-prev
        radius=(3.698,3.549,3.306,3.062,2.775,2.52,2.267,2.023,1.83)[level]
        rbase=radius+.045
        top=radius-.017
        half=radius*sin(pi/8)
        dep=radius*cos(pi/8)
        final=level==8
        eave=radius+(.69-.019*level)
        entab=clamp_height=min(1.25,H*.385)
        tall=min(.99,H*.324) if level>0 else .0
        y1=prev+tall
        y2=y-entab
        turned(m,p,[(rbase,prev-.067,warm,stone),(top,y2+.06,pale,stone)])
        if level:
            lip=rbase+min(.284,H*.072)
            vals=[(rbase-.056,prev-.063,edge,stone),(rbase+.033,prev+.027,pale,stone),(rbase+.043,prev+tall*.20,warm,stone),(lip-.158,prev+tall*.31,pale,stone),(lip-.052,prev+tall*.68,warm,stone),(lip,prev+tall*.807,edge,stone),(lip,prev+tall*.942,pale,stone),(rbase,prev+tall,edge,stone)]
            turned(m,p,vals)
        # Ten distinct courses of corbelled brick, ending in a raised tile drip.
        turned(m,p,[(top,y2-.09,edge,stone),(radius+.055,y2+.029,pale,stone),(radius+.066,y2+entab*.11,warm,stone),(radius+.134,y2+entab*.157,edge,stone),(radius+.124,y2+entab*.3,warm,stone),(radius+.29,y2+entab*.517,warm,stone),(eave-.065,y-.271,edge,stone),(eave-.051,y-.187,black),(eave+.015,y-.114,'615644',stone),(eave-.038,y-.05,'514842'),(radius-.05,y+.083,edge,stone)])
        corners_level=[]
        for j,t in enumerate(angles(8)):
            n=sin(t),cos(t)
            h=Place(bake,shift(p,n,dep),n)
            all_width=half*2.
            col=rng.choice(('b09d83','afa084','a79279','ac987c'))
            if level:
                # Closely spaced brick lotus brackets between storeys.
                ct=max(5,9-level//2)
                bw=(2.*half)/ct
                for k in range(ct):
                    x=bw*(k+.5-ct*.5)
                    yy=prev+tall*.48
                    h.block(x,yy,.227,bw*.455,tall*.421,.19,col,stone,f)
                    h.block(x,yy+tall*.183,.272,bw*.714,tall*.105,.221,pale,stone,f)
                    h.block(x,yy-tall*.156,.223,bw*.33,tall*.22,.22,warm,stone,f)
                    if level<5:
                        for sg in [-1,1]:h.beam((x,yy,.316),(x+sg*bw*.312,yy+tall*.181,.355),.036,col,stone,d,5)
            # Engaged posts flanking each face and imitation grilles on alternate sides.
            for x in (-half+.073,half-.072):
                h.block(x,(y1+y2)*.5,.035,.135,y2-y1,.114,col,stone,m)
                h.block(x,y2-.118,.052,.206,.19,.187,pale,stone,f)
                h.block(x,y1+.069,.052,.175,.166,.138,warm,stone,f)
            hh=(y2-y1)
            if level<7 or j%2==0:
                if j%2==0:
                    height=hh*(.884 if level==0 else .739)
                    width=min(all_width*.325,height*.652)
                    tower_window(bake,h.p,n,y1+.039*hh,width,height,True,col,rng,level)
                    if level==0:
                        for sg in (-1,1):
                            for dy in (.434,.857):h.block(sg*half*.704,y1+dy*hh,.039,.067,.059,.027,'544836',stone,f)
                    if level in (1,2):
                        for sg in (-1,1):
                            for k in range(2):
                                z=.045
                                h.block(sg*half*.594,y1+(.293+k*.304)*hh,z,half*.223,hh*.206,.07,'69583f',stone,f)
                                for x in (-.051,.051):h.block(sg*half*.594+x,y1+(.293+k*.304)*hh,z+.036,.026,hh*.211,.037,pale,stone,f)
                elif level<4:
                    if level<2:
                        tw.blind(h,y1+.306*hh,half*.859,.292*hh,col,level==0)
                    else:
                        for k in range(5):
                            h.block((k-2)*half*.321,y1+hh*.53,.043,.14,hh*.204,.06,edge,stone,f)
            h.block(0.,y1+.044,.072,2*half,.067,.132,pale,stone,f)
            # Staggered tooth courses create a diamond pattern under each eave.
            n0=max(7,17-level)
            for a in range(4):
                z=.166+.095*a
                u=(half+.092+z*.383)
                bw=2.*u/n0
                for k in range(n0):
                    x=(k+.5-n0*.5+.38*(a%2))*bw
                    h.block(x,y2+entab*(.257+a*.134),z,bw*.61,entab*.136,.181,col if (k+a)%4 else warm,stone,f)
            for k in range(max(8,14-level)):
                nr=max(8,14-level)
                x=(k+.5)/nr*2.-1.
                h.beam((x*half,y+.066,-.04),(x*(half+.233),y-.038,(eave-radius)*.94),.031,'534d40',stone,f,6)
            angle=t+pi/8
            ray=(sin(angle),cos(angle))
            tip=shift(p,ray,eave+.038)
            corners_level.append(tip)
            # Corner ridges and small hanging iron wind chimes
            m.beam(xyz(shift(p,ray,radius-.035),y+.075),xyz(tip,y+.114),.061,'60554a',stone,7,.048)
            f.beam(xyz(tip,y-.026),xyz(tip,y-.36),.012,'594638',STEEL,5)
            f.pole(*tip,y-.42,.154,.079,'574735',STEEL,8,.038)
            f.pole(*tip,y-.444,.031,.103,'78664b',STEEL,9)
            f.sphere(xyz(tip,y-.49),.026,.054,.025,'3b322d',STEEL,6,4)
            if level<5:
                h.block(0.,prev+.018,.324,half*.83,.04,.062,'f3ad64',(3.,.22),d)
        prev=y
        corner_roofs=corners_level
    turned(m,p,[(2.328,29.99,'564e43',stone),(1.28,30.425,'635b51',stone),(.71,30.71,'5c5244'),(.593,30.9,'766958'),(.26,31.07,black),(.228,31.16,black)])
    # Cast iron finial with eight stay chains. Uppermost point 34.600 m.
    iron='4d4032'
    m.pole(*p,30.974,3.60,.124,iron,STEEL,16,.041)
    for k in range(6):
        y=31.24+k*.338
        r=.582-.048*k
        m.pole(*p,y,.056,r,iron,STEEL,17)
        m.pole(*p,y+.056,.167,r,'64503c',STEEL,17,r*.51)
        m.pole(*p,y+.22,.117,r*.45,'3d372e',STEEL,16,r*.55)
    ring(m,xyz(p,33.508),UP,.755,.053,iron,STEEL,26,7)
    for t,corner in zip(angles(8),corner_roofs):
        n=sin(t+pi/8),cos(t+pi/8)
        s=shift(p,n,.766)
        m.beam(xyz(p,33.34),xyz(s,33.508),.031,iron,STEEL)
        pts=[]
        for j in range(11):
            a=j/10
            q=mix(s,corner,a)
            pts.append(xyz(q,33.508*(1.-a)+30.16*a-.437*4.*a*(1.-a)))
        tube(m,pts,.021,'574641',STEEL,6)
        for j in range(0,10,2):f.sphere(pts[j],.036,.058,.036,'6c5947',STEEL,6,4)
    m.sphere(xyz(p,33.766),.198,.213,.198,'725a39',STEEL,13,8)
    m.pole(*p,33.966,.634,.087,iron,STEEL,12,.008)
    bake.meta['tower']=[dict(total=34.6,base=1.6,base_circumference=round(BASE_R*16*sin(pi/8),6),sides=8,eaves=TOWER_EAVES,source="W01,W02,W13,W14")]


GRANITE=(18.,1.)
PINK='ad8973'
REDSTONE='996f5f'
HONEY='c7ac8b'
RELIEF='bcab92'
ROOF='4c4c4a'
def pat_rail(z,x0,yy,w,h,g,b):
    # Carved stone continuous fret band. Units are mirrored in adjacent bays.
    n=max(3,round(w/(h*1.28)))
    a=w/n
    for j in range(n):
        x=x0+(j+.5-n*.5)*a
        g.block(x-a*.48,yy,z,a*.049,h,.14,PINK,GRANITE,b)
        for i in range(4):
            t=i*pi*.5
            def at(xx,dy):return (x+a*(xx*cos(t)-dy*sin(t)),yy+h*(dy*cos(t)+xx*sin(t)),z)
            seq=[at(-.36,.36),at(.19,.36),at(.19,.157),at(.014,.157),at(.014,.245)]
            for k,(p,q) in enumerate(zip(seq,seq[1:])):g.beam(p,q,.016 if k>1 else .024,RELIEF,GRANITE,b,5)
        g.detail.sphere(g.at(x,yy,z),.055,.055,.043,RELIEF,GRANITE,8,5)
def lattice(g,x0,y0,width,height,z,pitch=.31,color=RELIEF):
    # Real holes between diagonal members, not a transparent texture.
    box0=box(x0-width/2,y0-height/2,x0+width/2,y0+height/2)
    for direction in (-1,1):
        for j in range(-ceil((width+height)*.5/pitch),ceil((width+height)*.5/pitch)+1):
            side=width+height
            l=LineString([(x0-side,y0+direction*side+j*pitch),(x0+side,y0-direction*side+j*pitch)]).intersection(box0)
            if l.length<.071:continue
            a,b=l.coords[0],l.coords[-1]
            g.beam((a[0],a[1],z),(b[0],b[1],z),.042,color,GRANITE,g.m,5)
            if l.length>.44:
                for k in np.arange(.24,l.length-.057,.416):
                    p=l.interpolate(k).coords[0]
                    g.detail.sphere(g.at(*p,z),.047,.047,.066,color,GRANITE,7,5)
    for x in (-.5,.5):g.block(x0+width*x,y0,z,.076,height,.208,PINK,GRANITE)
    for r in (-.5,.5):g.block(x0,y0+height*r,z,width,.078,.237,PINK,GRANITE)
def arch_roof(g,x0,y,w,dep,ss=1.):
    t=g.m;f=g.f
    g.block(x0,y-.217,0.,w-.18,.176,dep*.73,'7b6253',GRANITE)
    g.block(x0,y-.112,0.,w-.063,.098,dep*.94,'635548',GRANITE)
    for sg in [-1,1]:
        n=g.facing(sg)
        rows=[]
        div=max(16,round(w/.135))
        for j in range(div+1):
            u=j/div*2.-1.
            lift=.13*ss*abs(u)**7+.093*ss*abs(u)**19
            row=[]
            for k in range(5):
                v=k/4.
                x=x0+u*(w*.5-.144*(1.-v))
                z=sg*dep*v*.5
                h=y+ss*(.312*(1.-v)**1.65)+lift*v
                row.append(g.at(x,h,z))
            rows.append(row)
        for j in range(1,len(rows)):
            for k in range(4):
                a,b,c,d=rows[j-1][k],rows[j][k],rows[j][k+1],rows[j-1][k+1]
                normal=unit((n[0]*(.8-k*.192),1.,n[1]*(.8-k*.192)))
                t.quad(a,b,c,d,normal,ROOF)
                sub=[add(p,(0.,-.083,0.)) for p in (a,b,c,d)]
                t.quad(*sub,scale(normal,-1.),'51463c')
            row=rows[j]
            t.beam(rows[j-1][4],row[4],.046,'5a5651',sides=5)
            for k in range(4):f.beam(row[k],row[k+1],.036*ss,'63615b',GRANITE,7)
            f.sphere(row[4],.051,.059,.048,'80766a',GRANITE,8,5)
        for j in range(max(4,int(w/.226))):
            ct=max(4,int(w/.226))
            x=x0+((j+.5)/ct-.5)*(w-.32)
            g.beam((x,y-.223,.125*sg),(x,y-.125,sg*(dep*.51)),.054,'806857',GRANITE,f,6)
    g.block(x0,y+.31*ss,0.,w-.249,.096,.13,'69645e',GRANITE)
    for sg in (-1,1):
        x=x0+sg*(w*.5-.271)
        g.beam((x-sg*.133,y+.35*ss,0.),(x+.072*sg,y+.589*ss,0.),.118,'796e60',GRANITE,g.m,8,.023)
        f.sphere(g.at(x-.078*sg,y+.461*ss,.0),.079,.069,.086,'6e655c',GRANITE,8,5)
def entrance(bake,centre,d,north=False):
    g=Place(bake,centre,d,6)
    m,gf,detail=g.m,g.f,g.detail
    # Four full-height piers. Central span is slightly more than 4 m clear.
    for x,h in [(-4.94,6.73),(-2.41,9.03),(2.41,9.03),(4.94,6.73)]:
        g.block(x,.266,.0,.838,.692,1.915,'87756c',GRANITE)
        g.block(x,.663,.0,.769,.128,1.81,'a48975',GRANITE)
        g.block(x,.981,.0,.702,.511,1.732,'a98c79',GRANITE)
        g.block(x,1.265,0.,.745,.096,1.746,'b49d88',GRANITE)
        g.block(x,(h+1.197)*.5,.0,.535,h-1.197,.532,PINK,GRANITE)
        g.block(x,h,.0,.642,.237,.696,REDSTONE,GRANITE)
        for y in [5.39,6.483,7.77,8.89]:
            if y>h:continue
            g.block(x,y,.0,.566,.222,.568,REDSTONE,GRANITE)
        for sg in [-1,1]:
            # Side scrolls and carved support knees above the pedestal.
            def curve(y):return .274+.463*(1.-y**1.39)**.77
            for j in range(8):
                u=j/8.;v=(j+1)/8.
                q=g.at(x,1.26+u*2.19,sg*curve(u))
                s=g.at(x,1.26+v*2.19,sg*curve(v))
                g.f.beam(q,s,.105,'b49d86',GRANITE,7,.075)
                g.block(x,1.275+(u+v)*1.095,sg*(.27+(curve(u)-.27)*.5),.175,.285,max(.027,curve(u)-.27),'ad917a',GRANITE,gf)
            for i in range(4):
                z=.672-.064*i
                g.detail.sphere(g.at(x,1.61+i*.416,sg*z),.164,.201,.129,RELIEF,GRANITE,9,7,d=d)
            for sx in (-1,1):
                g.block(x+sx*.23,3.191,sg*.269,.026,3.672,.016,'916b59',GRANITE,gf)
            if abs(x)<3.:g.light(x,5.049,sg*1.079,2)
        g.coll_box(x,0.,.806,1.623,h)
    # Base relief beams, spaced carved flowers and dragons on the projecting edge.
    for x0,w,h in [(0.,4.356,5.63),(-3.665,2.05,4.821),(3.665,2.05,4.821)]:
        g.block(x0,h,.0,w,.538,.414,'937b68',GRANITE)
        for y in (-.268,.268):g.block(x0,h+y,.0,w+.09,.078,.527,'b8997d',GRANITE)
        for sg in (-1,1):
            n=g.facing(sg)
            if x0==.0:
                for i in range(2):
                    pts=[]
                    for k in range(121):
                        u=k/120.
                        x=w*(u-.5)
                        y=h+.124*sin(u*TAU*4.+i*pi)+.025*sin(u*TAU*12.)
                        z=sg*(.241+.027*cos(u*TAU*5.))
                        pts.append(g.at(x,y,z))
                    tube(detail,pts,.036,RELIEF,GRANITE,5)
                for k in range(11):
                    x=x0+(k-5)*.385
                    p=g.at(x,h,sg*.253)
                    ring(g.f,p,(n[0],0.,n[1]),.117,.035,'c4ae99',GRANITE,9,4)
                    g.detail.sphere(p,.066,.064,.056,'d1b9a0',GRANITE,7,5)
            else:pat_rail(sg*.239,x0,h,w,.394,g,detail)
        for sg in (-1,1):
            x=x0+sg*(w*.5-.161)
            g.block(x,h-.359,.0,.359,.199,.374,PINK,GRANITE)
            g.block(x+.08*sg,h-.527,.0,.244,.147,.347,'a5846c',GRANITE)
        if x0!=.0:
            lattice(g,x0,5.302,w-.023,.389,.0,.265)
            g.block(x0,5.755,.0,w,.382,.445,'ab8974',GRANITE)
            g.block(x0,5.981,.0,w+.22,.127,.63,PINK,GRANITE)
            for sg in [-1,1]:pat_rail(sg*.236,x0,5.76,w,.337,g,gf)
    g.block(.0,6.174,.0,4.314,.661,.329,'796553',GRANITE)
    g.block(.0,6.536,.0,4.342,.14,.471,REDSTONE,GRANITE)
    g.block(.0,7.09,.0,4.36,1.027,.422,HONEY,GRANITE)
    g.block(.0,7.675,.0,4.49,.169,.531,'947060',GRANITE)
    for sg in [-1,1]:
        g.board(185 if north else 184,0.,7.207,sg*.233,3.477,.641,sg,.0)
        for j in [-1,1]:
            x=j*1.951
            g.block(x,7.171,sg*.213,.407,.727,.134,'a5826e',GRANITE,gf)
            for yy in (6.993,7.226,7.419):
                k=g.at(x,yy,sg*.295)
                ring(detail,k,xyz(g.facing(sg),0),.102,.029,RELIEF,GRANITE,10,5)
        pat_rail(sg*.225,0.,6.752,4.273,.339,g,gf)
        for k in range(10):
            x=(k-4.5)*.427
            g.block(x,6.226,.17*sg,.211,.431,.133,PINK,GRANITE,gf)
            g.block(x,6.263,.239*sg,.077,.156,.046,'716150',GRANITE,detail)
    # The stepped skyline and pierced spandrels are the street's distinctive silhouette.
    for sg in [-1,1]:
        x=sg*3.404
        g.block(x,6.881,.0,.287,1.63,.36,'9b7963',GRANITE)
        lattice(g,sg*2.928,6.825,.681,1.158,.0,.236)
        g.block(sg*3.003,7.639,.0,1.474,.232,.478,PINK,GRANITE)
        for x1 in (sg*3.5,sg*4.924):g.block(x1,6.353,.0,.286,.904,.337,PINK,GRANITE)
        arch_roof(g,sg*4.186,6.879,2.85,1.218,.78)
        arch_roof(g,sg*2.99,8.232,1.968,1.142,.816)
        lattice(g,sg*1.387,8.346,1.429,1.08,.0,.337)
        g.block(sg*.524,8.411,.0,.283,1.286,.364,'957662',GRANITE)
    g.block(.0,8.379,.0,.827,1.183,.245,HONEY,GRANITE)
    for sg in [-1,1]:
        g.block(.0,8.401,sg*.146,.691,.945,.063,'b78d71',GRANITE,gf)
        for x in [-.33,.33]:g.block(x,8.402,sg*.198,.059,.954,.132,RELIEF,GRANITE,gf)
        for j in range(4):g.block(.0,8.091+j*.217,sg*.181,.197,.049,.021,'946853',GRANITE,detail)
    g.block(.0,9.079,.0,5.242,.264,.622,PINK,GRANITE)
    for x in [-2.252,-.78,.78,2.252]:
        g.block(x,9.477,.0,.306,.688,.419,'9d7861',GRANITE)
        g.block(x,9.662,.0,.472,.137,.541,'aa8b76',GRANITE)
    arch_roof(g,0.,9.98,5.902,1.416)
    for i,r in enumerate((.182,.143,.113,.062)):
        m.pole(*centre,10.266+i*.141,.127,r,'a69278',GRANITE,9,r*.883)
        m.pole(*centre,10.412+i*.141,.045,r*1.08,'7a6254',GRANITE,9)
    for sg in [-1.,1.]:
        x=sg*(3.584 if not north else 3.49)
        for pos in (1.73,):
            u=g.pt(x,pos)
            m.pole(*u,-.086,.227,.318,'938b81',GRANITE,16,.357)
            m.pole(*u,.141,.137,.357,'918479',GRANITE,16,.276)
            m.pole(*u,.276,.05,.276,'7a766e',GRANITE,16,.211)
            bake.coll(u,.326,.388)
    # Three physically passable pedestrian entrances, no vehicle shortcut.
    bake.wall(g.pt(-5.43),g.pt(5.43),.98,'car')
    bake.meta['event'].append(['arch_n' if north else 'arch_s',*pt(g.pt(0.,1.69)),'牌坊街北口' if north else '牌坊街南口','花格向上逐层收拢，匾额上的“牌坊街”从右往左读。步行街的两端都与老城街巷相接。'])
    bake.meta['gate'].append(dict(p=centre,height=10.88,source='W03,W05',verified='入口形制',estimated='外形比例、北口雕饰、位置'))


def run():
    w=worlddata()
    bake=Bake('landmarks')
    pagoda(bake)
    old_park(bake,w)
    wall_gate(bake,w)
    entrance(bake,SOUTH_GATE,twod((-3039.88,-610.07),(-3068.79,-499.32)))
    entrance(bake,NORTH_GATE,twod((-2974.57,-852.41),(-2945.83,-955.14)),True)
    if 'sports_centre' in globals():sports_centre(bake,w)
    if 'municipal' in globals():municipal(bake,w)
    if 'plaza' in globals():plaza(bake,w)
    from cbd_plaza import square,stars
    square(bake,w)
    stars(bake,w)
    from river_scene import gardens
    gardens(bake,w)
    bake.finish()
if __name__=='__main__':run()

