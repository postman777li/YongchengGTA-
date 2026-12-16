"""Five local traffic models. Hand-built meshes, no third party car or game assets.
Dimensions are rounded for this game, with independent cabin and bumper lofts.
Each close model includes separate rolling wheels and a geometric grille badge.
"""
from vehicles import *
# length, half-width, half-wheelbase, radius, peak, belt, nose, tail, roof profile
SPECS={
 'benz':(4.97,.928,1.49,.348,1.49,.942,.825,.88,(-1.73,-1.33,-.90,-.48,.10,.38,.88)),
 'bmw':(5.06,.94,1.5,.351,1.49,.971,.846,.918,(-1.775,-1.415,-1.101,-.62,.09,.351,.941)),
 'audi':(5.04,.942,1.51,.347,1.47,.937,.796,.896,(-1.806,-1.477,-1.124,-.792,.103,.43,1.014)),
 'byd':(4.97,.952,1.46,.345,1.49,.977,.736,.914,(-2.085,-1.68,-1.209,-.772,.04,.472,1.152)),
 'royce':(5.54,.989,1.64,.373,1.576,1.066,1.046,1.016,(-2.051,-1.798,-1.495,-1.136,-.14,.167,.71))}
CH='d8e2e1'
BLACK='10181e'
LED='effbff'
SILVER='e4e7ec'
REDLED='dc1e28'
def frame(m,points,w=.008,c=CH,loop=False,ctrl=STEEL):
    pinstripe(m,points,c,w,ctrl,loop)
def plaque(m,car,x,y,z,face=1,scale0=1.):
    def xyz0(u,v,w=.0):return (x-face*u*scale0,y+v*scale0,z+face*w)
    def rim(u,v,r,t=.005,c=SILVER,h=.013,n=20):
        ring(m,xyz0(u,v,h),(0,0,face),r*scale0,t*scale0,c,STEEL,n,4)
    def ink(points,width=.004,c=SILVER,h=.014):
        frame(m,[xyz0(u,v,h) for u,v in points],width*scale0,c)
    def disc(r,col,h=.005):
        m.beam(xyz0(0,0,h),xyz0(0,0,h+.005),r*scale0,col,STEEL,24)
    if car=='benz':
        r=.103 if face>0 else .062
        disc(r,BLACK)
        rim(0,0,r,.007)
        for a in (pi/2,pi/2+2*pi/3,pi/2-2*pi/3):
            ux,uy=r*cos(a),r*sin(a)
            m.tri(xyz0(ux,uy,.019),xyz0(-.152*uy,.152*ux,.022),xyz0(.152*uy,-.152*ux,.022),(0,0,face),SILVER,STEEL)
            ink([(0,0),(ux,uy)],.004,h=.023)
    if car=='audi':
        for i in (-1.5,-.5,.5,1.5):rim(i*.087,0,.058,.0065,h=.014+(.002 if i<0 else .0))
    if car=='bmw':
        disc(.058,BLACK)
        rim(0,0,.057,.0035);rim(0,0,.041,.002)
        for i in range(24):
            a=i*pi/12;b=a+pi/12
            m.tri(xyz0(0,0,.014),xyz0(.04*cos(a),.04*sin(a),.014),xyz0(.04*cos(b),.04*sin(b),.014),(0,0,face),SILVER if i//6%2 else '258ee1',STEEL)
        for i in (-1,0,1):ink([(i*.019-.004,.045-abs(i)*.004),(i*.019+.004,.045-abs(i)*.004)],.0018)
    if car=='royce':
        m.box(xyz0(0,0,.005),.084,.121,.013,BLACK,STEEL)
        frame(m,[xyz0(u,v,.014) for u,v in [(-.042,-.061),(.042,-.061),(.042,.061),(-.042,.061)]],.004,SILVER,True)
        for du,dv in [(-.009,.009),(.006,-.008)]:
            def line(q):ink([(u+du,v+dv) for u,v in q],.0038,h=.019)
            line([(.014,-.031),(.014,.031),(-.005,.031),(-.016,.021),(-.014,.009),(-.003,.002),(.014,.002)])
            line([(-.002,.002),(-.02,-.031)])
    if car=='byd':
        # Forward and rear letters, oriented as read from outside.
        ink([(.058,.03),(.129,.03),(.129,-.03),(.057,-.03),(.047,-.014),(.056,.0),(.12,.0)],.0065)
        ink([(.058,.03),(.047,.015),(.056,.0)],.0065)
        ink([(.037,.03),(.0,-.002),(-.037,.03)],.0065)
        ink([(.0,-.002),(.0,-.03)],.0065)
        ink([(-.052,.03),(-.106,.03),(-.132,.013),(-.132,-.013),(-.106,-.03),(-.052,-.03),(-.052,.007)],.0065)
def metalwork(m,car,L,H,W,detail):
    z=L+.005
    def fill(xy,d,material=BLACK,outline=True):
        points=[(x,y,z+d) for x,y in xy]
        patch(m,points,(0,0,1),material,STEEL)
        if outline:frame(m,points,.011,CH,True)
    def horizontal(a,b,y,o=.038,w=.008,color=ALLOY):
        m.box(((a+b)/2,y,z+o),b-a,w,.011,color,STEEL)
    if car=='benz':
        fill([(-.471,.702),(-.373,.424),(-.267,.381),(.267,.381),(.373,.424),(.471,.702),(.387,.746),(-.387,.746)],.022)
        for i in range(2 if not detail else 5):
            y=.456+i*(.247/(1 if not detail else 4))
            a=.364+.058*i/(1 if not detail else 4)
            horizontal(-a,a,y)
        horizontal(-.411,.411,.576,.045,.026,CH)
        plaque(m,car,0,.582,z+.05)
    elif car=='bmw':
        for s in (-1,1):
            fill([(s*x,y) for x,y in [(.014,.687),(.067,.743),(.313,.751),(.413,.687),(.393,.492),(.315,.439),(.061,.428),(.014,.479)]],.039)
            for i in range(7):
                x=s*(.046+i*.053)
                m.beam((x*.976,.474,z+.054),(x,.716,z+.048),.007,'78848a',STEEL,4)
        plaque(m,car,0,.789,z+.026)
    elif car=='audi':
        fill([(-.45,.752),(-.596,.651),(-.483,.308),(-.354,.282),(.354,.282),(.483,.308),(.596,.651),(.45,.752)],.028)
        for i in range(7):
            a=min(.556,.446+i*.018) if i<6 else .471
            horizontal(-a,a,.324+i*.065,.046,.009)
        plaque(m,car,0,.637,z+.055)
    elif car=='royce':
        m.box((0,.638,z+.022),.749,.669,.099,BLACK)
        for i in range(-12,13):
            m.box((i*.028,.655,z+.078),.009,.604,.024,'a4aaae' if i%2 else CH,STEEL)
        for s in [-1,1]:m.box((s*.376,.649,z+.057),.041,.678,.073,CH,STEEL)
        m.box((.0,.973,z+.054),.795,.081,.119,CH,STEEL)
        plaque(m,car,0,.957,z+.115)
        m.beam((.0,H,L-.139),(.0,H+.086,L-.11),.009,SILVER,STEEL,7,.016)
        for s in [-1,1]:m.beam((.0,H+.048,L-.11),(s*.044,H+.094,L-.199),.013,SILVER,STEEL,6,.004)
    else:
        fill([(-.733,.673),(-.368,.563),(.368,.563),(.733,.673),(.581,.704),(-.581,.704)],.016,'879398',False)
        horizontal(-.555,.555,.634,.033,.035,CH)
        m.box((0,.63,z+.05),.343,.096,.016,BLACK)
        plaque(m,car,0,.63,z+.062)
        fill([(-.417,.465),(-.588,.256),(.588,.256),(.417,.465)],.018,BLACK,False)
        for i in range(3):horizontal(-.421,.421,.294+i*.037,.03,.011,'374246')
    if car not in ('audi','byd'):
        half=.348 if car=='royce' else .514
        m.box((0,.287,z+.016),half*2,.096,.026,TRIM,(6.,5.))
    for s in (-1,1):
        if car!='royce':
            left=.588 if car=='audi' else (.554 if car=='byd' else .502)
            fill([(s*left,.261),(s*.751,.271),(s*.742,.468),(s*.635,.452)],.009,BLACK,False)
            frame(m,[(s*(left+.025),.291,z+.021),(s*.703,.307,z+.021),(s*.729,.456,z+.023)],.013,ALLOY)
            for row in [.337,.372,.407]:
                m.box((s*.674,row,z+.024),.11,.009,.019,'5c6565',STEEL)
            frame(m,[(s*.545,.249,z+.02),(s*.729,.238,z+.015),(s*(W-.055),.235,z-.296)],.021,BLACK)
        else:
            m.box((s*.561,.337,z+.019),.309,.148,.041,BLACK)
            for x in [.433,.484,.534,.584,.634,.685]:
                m.box((s*x,.339,z+.048),.008,.112,.011,ALLOY,STEEL)
            frame(m,[(s*.414,.242,z+.012),(s*.759,.242,z+.012),(s*(W-.045),.239,z-.321)],.014,CH)
        m.box((s*.644,.382,-L-.012),.186,.026,.026,'9e161d',TAIL)
        if car!='byd':
            m.box((s*.593,.249,-L-.017),.208,.089,.073,ALLOY,STEEL)
            m.box((s*.593,.249,-L-.059),.178,.063,.013,BLACK)
    plaque(m,car,0,.813,-L-.011,-1,.79)
def assets(bake):
    from coachwork import build_models
    build_models(bake)
    for car,(_,w,ax,r,*_) in SPECS.items():
        tire=bake.key(car+'_wheel')
        wheel(tire,r,.224,.092,True,wheel_type=car)
        for sg in (-1,1):
            x=sg*.112
            m=tire[0]
            if car=='royce':m.beam((x*.86,0,0),(x,0,0),r*.59,'9aa5ae',STEEL,24)
            for angle in angles({'royce':22,'benz':10,'audi':10,'byd':7,'bmw':5}[car]):
                alpha=angle+(.175 if car in ('bmw','byd') else .0)
                m.beam((x,r*.183*cos(angle),r*.183*sin(angle)),(x*.967,r*.709*cos(alpha),r*.709*sin(alpha)),.012 if car!='byd' else .019,SILVER,STEEL,5)
        shell=bake.key(car+'_shell')
        static=bake.key(car)
        for layer,b in shell.ms.items():
            if len(b.ix):shift_mesh(static[layer],b)
        axle=bake.key(car+'_axle')
        t=Cell();wheel(t,r,.207,.084,False,wheel_type=car)
        for s in (-1,1):
            shift_mesh(axle[0],t[0],(s*(w-.112),0,0))
            if car=='royce':
                # Polished aero disc and alternating radial spokes.
                for angle in angles(18):
                    x=s*(w-.006)
                    axle[0].beam((x,r*.19*cos(angle),r*.19*sin(angle)),(x,r*.614*cos(angle),r*.614*sin(angle)),.013,SILVER,STEEL,4)
        for z in [-ax,ax]:shift_mesh(static[0],axle[0],(0,r,z))

