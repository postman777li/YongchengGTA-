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
        xx=.577 if car=='audi' else .454
        ht=.728 if car=='royce' else (.604 if car=='byd' else .612)
        width=.879 if car=='royce' else .837
        t=.129 if car in ('benz','royce') else .103
        lamps=[(s*xx,ht-.012,z+.036),(s*(width-.062),ht+.008,z+.016),(s*width,ht+t+.068,z-.108),(s*(xx-.013),ht+t,z+.049)]
        m.quad(*lamps,(s*.4,.0,.94),BLACK,STEEL)
        m.quad(lamps[1],(s*(W-.027),ht+.113,z-.377),(s*(W-.043),ht+.201,z-.387),lamps[2],(s,.1,.3),'354252',STEEL)
        frame(m,lamps,.009,'858e91',True)
        frame(m,[(s*(xx+.008),ht+t-.014,z+.058),(s*(width-.061),ht+t+.025,z+.016),(s*width,ht+t+.051,z-.132)],.013,LED,False,HEAD)
        if car=='bmw':
            for u in [.52,.671]:
                frame(m,[(s*u,ht+.084,z+.049),(s*(u+.014),ht+.027,z+.041),(s*(u+.105),ht+.031,z+.012)],.012,LED,False,HEAD)
        elif car=='audi':
            for i in range(4):m.box((s*(.587+.052*i),.653,z+.047-.014*i),.028,.032,.011,'ecf9fe',HEAD)
        elif car=='byd':
            frame(m,[(s*.49,.632,z+.055),(s*.715,.684,z+.037),(s*.799,.727,z-.05)],.009,LED,False,HEAD)
        else:
            for u in [.535,.676]:
                m.beam((s*u,ht+.056,z-.013),(s*u,ht+.056,z+.035),.035,'d9e1e4',HEAD,9)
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
        # Machine cut tail lenses, specific rear signatures.
        low=.73 if car=='royce' else .691
        start=.70 if car=='royce' else (.41 if car=='bmw' else .352)
        m.box((s*(start+.788)/2,low,-L-.026),.808-start,.18 if car=='royce' else .126,.056,'63191e',TAIL)
        end=.05 if car in ('byd','audi') else start
        frame(m,[(s*end,low+.052,-L-.061),(s*.742,low+.047,-L-.06),(s*.822,low+.061,-L+.088),(s*(W-.025),low+.124,-L+.349)],.017,'f52b23',False,TAIL)
        if car=='byd':
            for i in range(5):
                frame(m,[(s*(.416+i*.06),low-.047,-L-.061),(s*(.473+i*.06),low+.015,-L-.062)],.008,REDLED,False,TAIL)
        else:frame(m,[(s*start,low-.039,-L-.059),(s*.778,low-.023,-L-.059)],.012,REDLED,False,TAIL)
        m.box((s*.668,.387,-L-.03),.188,.038,.02,'a8201c',TAIL)
        if car!='byd':
            m.box((s*.611,.249,-L-.017),.208,.089,.073,ALLOY,STEEL)
            m.box((s*.611,.249,-L-.059),.178,.063,.013,BLACK)
    plaque(m,car,0,.813,-L-.047,-1,.79)
def body(c,car,detail):
    length,w,ax,r,peak,belt,nose,tail,roof=SPECS[car]
    m=c[0];L=length*.5
    zs=[-L,-L+.104,-L+.38,-ax,-ax+.51,-.445,.516,ax-.47,ax,L-.453,L-.146,L]
    for a in [-ax,ax]:
        zs.extend(a+(r+.043)*cos(pi*i/10.) for i in range(11))
    zs=sorted(set(round(z,5) for z in zs))
    shell=[]
    for z in zs:
        t=max(0,(abs(z)-(L-.511))/.511)
        W=w-t*t*{'benz':.208,'byd':.213,'royce':.135,'bmw':.144,'audi':.169}[car]
        # Differently shaped shoulders, waist, wheel blisters and haunches.
        W+=max(.0,1.-(abs(abs(z)-ax)/.758)**2)**2*{'benz':.013,'byd':.018,'bmw':.027,'audi':.023,'royce':.01}[car]
        h=belt-(belt-(nose if z>0 else tail))*min(1.,max(.0,(abs(z)-.73)/(L-.73)))**1.44
        dz=min(abs(z-ax),abs(z+ax))
        sill=.182 if dz>r+.042 else r+sqrt(max(0,(r+.044)**2-dz**2))
        sill=min(sill,h-.076)
        shoulder={'royce':.059,'byd':.136,'audi':.087,'benz':.096,'bmw':.116}[car]
        peak0={'royce':.017,'byd':.036,'audi':.023,'benz':.031,'bmw':.027}[car]
        profile=[(W*.858,.18),(W-.043,sill),(W-.004,sill+.067),(W*.999,max(sill+.081,h-shoulder)),(W*.95,h-.04),(W*.806,h-.006),(W*.412,h+peak0)]
        shell.append([(u*s,y,z) for s in [-1,1] for u,y in (profile if s==-1 else profile[::-1])])
    for ring_id,(lo,hi) in enumerate(zip(shell,shell[1:])):
        for i in range(13):
            p,q,b,a=lo[i],lo[i+1],hi[i+1],hi[i]
            n=unit(cross(vec(p,a),vec(p,q)))
            side=(-1 if i<5 else 1 if i>7 else 0)
            if dot(n,(side,1. if 4<=i<=8 else 0.,.0))<0:n=scale(n,-1)
            satin=car=='royce' and i in (5,6,7) and p[2]>.706
            trim=i in (0,12)
            m.quad(p,q,b,a,n,TRIM if trim else 'b0b2b2' if satin else PAINT,(.0,.0) if trim else STEEL if satin else SHINE)
            if not trim and i in (2,3,4,5,7,8,9,10):
                # Normal interpolation over the arch and longitudinal panels.
                # Retain sharp creases along the shoulder.
                for k,(zid,j) in enumerate(((ring_id,i),(ring_id,i+1),(ring_id+1,i+1),(ring_id+1,i))):
                    tangent=vec(shell[max(0,zid-1)][j],shell[min(zid+1,len(shell)-1)][j])
                    across=vec(shell[zid][max(j-1,2)],shell[zid][min(13,j+1)])
                    blended=unit(cross(tangent,across))
                    if dot(n,blended)<0:blended=scale(blended,-1.)
                    smooth=unit(mix(n,blended,.574 if i in (3,9) else .819))
                    for dim in range(3):m.n[-12+3*k+dim]=smooth[dim]
    for row,sg in [(shell[0],-1),(shell[-1],1)]:
        patch(m,row,(0.,0.,sg),PAINT,SHINE)
    m.box((0,.191,0),1.558,.101,length-.32,TRIM)
    cabin=[]
    heights={'royce':[.0,.64,.932,1.,1.,.887,.0],'byd':[0,.32,.69,.953,1.,.892,.0],'bmw':[.0,.377,.796,.97,1.,.922,.0]}.get(car,[.0,.421,.797,.977,1.,.904,.0])
    for i,(z,k) in enumerate(zip(roof,heights)):
        wb=w*(.851 if i in [0,6] else .9)
        top=w*{'benz':.699,'bmw':.722,'audi':.715,'byd':.667,'royce':.764}[car]
        h=belt-.047-.052*max(.0,abs(z)-1.)
        y=belt+(peak-belt)*k-.009
        cabin.append([(-wb,h,z),(-top-.034,y-.037,z),(-top,y,z),(-top*.512,y+.018,z),(top*.512,y+.018,z),(top,y,z),(top+.034,y-.037,z),(wb,h,z)])
    for i in range(1,7):
        a,b=cabin[i-1],cabin[i]
        for j in range(7):
            glass=(j in [0,6] and i not in [1]) or (1<j<5 and i in [1,2,6])
            n=unit(((-1. if j<2 else 1.) if j in [0,1,5,6] else .0,.17 if j in [0,6] else 1.,-1. if i<=2 else 1. if i==6 else .0))
            if glass:
                def pane(pos):
                    x,y,z=pos
                    return (x/(top*2)+.5 if j not in (0,6) else (z-roof[0])/(roof[-1]-roof[0]),(y-belt+.04)/(peak-belt+.054))
                corners=[a[j],b[j],b[j+1],a[j+1]]
                plane=unit(cross(vec(corners[0],corners[1]),vec(corners[0],corners[3])))
                if dot(plane,n)<0:plane=scale(plane,-1.)
                m.quad(*corners,plane,'14202d',(26.,2. if j in (0,6) else 1. if i==6 else 0.),[pane(pos) for pos in corners])
            else:
                m.quad(a[j],b[j],b[j+1],a[j+1],n,PAINT,SHINE)
    for s in (-1,1):
        a=0 if s<0 else 7;b=1 if s<0 else 6
        # Lower and upper reveals, two different rear-quarter cuts and pane dividers.
        edge=[row[a] for row in cabin]
        frame(m,edge,.014,CH)
        frame(m,[(s*(w*.904),belt-.065,roof[1]),(s*(w*.92),belt-.045,.51),(s*(w*.87),belt-.045,roof[6])],.01,ALLOY)
        if car=='royce':
            frame(m,[(s*w*.791,belt+.203,roof[1]-.018),(s*w*.724,peak-.071,roof[2]),(s*w*.724,peak-.051,roof[5])],.022,CH)
        if car=='bmw':
            frame(m,[(s*w*.9,belt-.02,roof[2]),(s*w*.869,belt+.045,roof[2]-.092),(s*w*.811,belt+.232,roof[2]+.036)],.018,TRIM)
        frame(m,[row[b] for row in cabin],.017,'171e24' if car=='byd' else CH)
        for i in (1,6):
            m.beam(cabin[i][a],cabin[i][b],.027,PAINT,SHINE,5)
        x0=w*.907
        for z in (roof[2],-.181):
            m.beam((s*x0,belt-.046,z),(s*(w*.727+.038),peak-.072 if z>-.6 else peak-.146,z-.024),.032,BLACK,STEEL,4)
        for z in (-ax+.17,-.191,.821):
            frame(m,[(s*w*.998,belt-.085,z),(s*(w+.002),.638,z-.027),(s*(w+.002),.248,z+.013)],.0044,'3c464c')
        for z in ([-.91,.071] if car!='royce' else [-.342,-.084]):
            m.box((s*(w+.012),belt-.166,z),.031,.028,.187,'3b454a' if car=='byd' else CH,STEEL)
        offset=.692 if car!='royce' else .501
        m.beam((s*w*.877,belt+.025,offset),(s*(w+.105),belt+.097,offset),.031,BLACK,sides=5)
        m.sphere((s*(w+.14),belt+.114,offset),.132,.066,.07,PAINT,SHINE,10,4)
        m.box((s*(w+.141),belt+.105,offset-.054),.197,.083,.011,GLASS,WINDOW)
        m.box((s*(w-.018),.228,0),.052,.095,ax*2-.89,PAINT,SHINE)
        m.box((s*(w+.012),.243,0),.014,.017,ax*2-.901,ALLOY,STEEL)
        if detail:
            frame(m,[(s*(w-.014),belt-.094,z) for z in (-ax,-.672,.422,ax)],.004,'777d7c')
            for z in (ax,-ax):
                m.beam((s*.52,r,z),(s*(w-.146),r,z),r+.037,TRIM,sides=18)
                frame(m,[(s*(w-.023),r+(r+.035)*sin(pi*i/13),z+(r+.035)*cos(pi*i/13)) for i in range(14)],.009,'777d7c')
    if car in ('byd','bmw','audi'):m.box((0.,peak+.003,roof[3]*.44),w*1.103,.027,.35,GLASS,WINDOW)
    if detail:m.sphere((0.,peak+.027,roof[3]),.037,.051,.112,PAINT,SHINE,8,4)
    # Bonnet seams, valance, upper shoulder and rear deck return.
    for side in (-1,1):
        run=[]
        for zz in (.94,1.16,ax,L-.446,L-.232,L-.031):
            h=belt-(belt-nose)*min(1.,max(0.,(zz-.73)/(L-.73)))**1.44
            run.append((side*(.742-.142*(zz-.94)),h+.005,zz))
        frame(m,run,.004,'6f777a')
        frame(m,[(side*.009,.192,L+.027),(side*.662,.193,L+.024),(side*(w-.053),.20,L-.379)],.022,TRIM)
        frame(m,[(side*.009,.196,-L-.029),(side*.71,.196,-L-.023),(side*(w-.041),.214,-L+.389)],.021,TRIM)
        if car=='royce':
            frame(m,[(side*(w+.003),.882,-ax),(side*(w+.003),.885,0.),(side*(w+.002),.881,ax)],.006,ALLOY)
        if car in ('audi','byd','bmw'):
            frame(m,[(side*.022,tail+.009,-L-.042),(side*.671,tail+.016,-L-.04),(side*.802,tail+.021,-L+.128)],.026,BLACK if car=='byd' else PAINT,False,STEEL if car=='byd' else SHINE)
        if car=='audi':
            frame(m,[(side*w,.741,-ax+.25),(side*(w+.009),.769,.43),(side*w,.782,ax-.05)],.009,ALLOY)
        if car=='benz':
            frame(m,[(side*(w-.006),.288,-ax+.41),(side*(w+.012),.301,-.15),(side*(w+.012),.336,ax-.395)],.013,CH)
        if car=='bmw':
            frame(m,[(side*w,.348,-ax+.411),(side*(w+.009),.303,-.4),(side*(w+.009),.256,ax-.39)],.022,TRIM)
        if car=='byd':
            frame(m,[(side*w,.719,-ax+.292),(side*(w+.012),.674,-.23),(side*(w+.009),.694,ax-.374)],.009,ALLOY)
        if detail:
            m.beam((side*.617,belt+.044,roof[-1]-.041),(side*.087,belt+.053,roof[-1]-.048),.011,TRIM,STEEL,5)
            m.box((side*(w+.152),belt+.126,offset+.067),.184,.017,.013,'e7e2c1',HEAD)
    metalwork(m,car,L,nose,w,detail)
    for s in (-1.,1.):
        y=.406 if s>0 else .529
        m.box((0.,y,s*(L+.092)),.464,.153,.024,'1f342e' if car=='byd' else TRIM)
        sign(c,253,0.,y,s*(L+.107),.43,.128,.0,(0.,s))
def assets(bake):
    for car,(_,w,ax,r,*_) in SPECS.items():
        body(bake.key(car+'_body'),car,True)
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
        body(shell,car,False)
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

