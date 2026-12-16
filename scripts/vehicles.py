"""Original four-door, roadster, bicycles and step-through electric scooters.
All controls reference measurements here. Brand-specific lofts and grille geometry are built separately in marques.py."""
from sculpt import *
from props import sign
RUBBER='252729'
TRIM='181f23'
LIGHT='e6e0cc'
CHROME='c5cbcb'
ALLOY='929b9e'
GLASS='15242a'
BLUE='304f61'
BIKE='b94027'
PAINT='ffffff'
STEEL=(1.,0.)
SHINE=(12.,0.)
WINDOW=(2.,0.)
TAIL=(14.,0.)
HEAD=(3.,2.15)
def wheel(c,R=.335,w=.212,t=.089,detail=True,bike=False,wheel_type=''):
    m=c[0]
    a=(1.,0.,0.)
    N=46 if detail else 18
    p=(0.,0.,0.)
    W=w*.5
    sections=[(-W*.76,R-t),(-W,R-t*.67),(-W*.99,R-t*.39),(-W*.73,R-t*.069),(0.,R),(W*.73,R-t*.069),(W*.99,R-t*.39),(W,R-t*.67),(W*.76,R-t)]
    if bike:
        sections=[(-W*.72,R-t),(-W,R-.047),(-W*.85,R-.025),(0.,R),(W*.85,R-.025),(W,R-.047),(W*.72,R-t)]
    radial(m,p,a,sections,RUBBER,sides=N)
    m.beam((-W*.64,0,0),(W*.64,0,0),R-t+.005,'363c3b' if not bike else '242827',STEEL,N,cap=not bike)
    if detail:
        for i in (-1,1):
            ring(m,(i*W*.994,0,0),a,R-t*.58,.0032,'3a3a39',sides=N,slices=4)
            ring(m,(i*W*.48,0,0),a,R-.004,.003,'141617',sides=N,slices=4)
    for sg in (-1,1):
        normal=(sg,0.,0.)
        inner=(W-.012)*sg
        b=(R-t)*.76
        rimcolor=CHROME if not bike else '777b78'
        if detail:
            ring(m,(inner,.0,.0),a,R-t,.012,rimcolor,STEEL,N,6)
            ring(m,(inner+.008*sg,.0,.0),a,R-t+.019,.005,'191c20',STEEL,N,5)
        else:
            radial(m,p,normal,[(W*.63,R-t-.028),(W*.83,R-t-.014),(W*.71,R-t)],rimcolor,STEEL,N)
        x=inner*.79
        m.beam((x-.004,0,0),(x+.004,0,0),b,ALLOY,STEEL,N)
        if detail:
            m.beam((x-.006,0,0),(x+.006,0,0),b*.72,'515756',STEEL,16)
            ring(m,(x+.006*sg,0,0),a,b*.88,.0035,'414647',STEEL,23,4)
            for t0 in angles(10):
                m.beam((x,cos(t0)*b*.79,sin(t0)*b*.79),(x+.008*sg,cos(t0)*b*.79,sin(t0)*b*.79),.007,'333a39',sides=5)
        num={'benz':5,'bmw':5,'audi':10,'byd':7,'royce':20}.get(wheel_type,6 if bike else 5)
        for i,t0 in enumerate(angles(num)):
            for side in (-1,1) if detail and wheel_type not in ('byd','royce','audi') else (0,):
                vs=[]
                for j,aa in enumerate([-.25,.25,.082,-.035]):
                    radius=.036 if j<2 else R-t-.001
                    angle0={'benz':.058,'bmw':.167}.get(wheel_type,.17)
                    bias={'byd':.174,'audi':.038,'bmw':.073,'royce':.012}.get(wheel_type,.0)
                    ww={'royce':.498,'byd':1.55,'audi':.731,'benz':.861}.get(wheel_type,1.)
                    rad=t0+aa*ww+(side*angle0+bias if j>=2 else .0)
                    vs.append((inner+sg*(.009 if j<2 else -.004),radius*cos(rad),radius*sin(rad)))
                m.quad(*vs,normal,'a1a8a4' if bike else 'a4adb2',STEEL)
                if detail:
                    for k in (0,2):
                        u=vs[k];v=vs[(k-1)%4]
                        ofs=(-sg*.017,0.,0.)
                        m.quad(u,v,add(v,ofs),add(u,ofs),None,'6e7675',STEEL)
        m.beam((0.,0.,0.),(sg*(W+.003),0.,0.),.057,ALLOY,STEEL,12)
        m.beam((sg*W,0.,0.),(sg*(W+.008),0.,0.),.032,TRIM,STEEL,12)
        if detail:
            m.beam((sg*W,0.,0.),(sg*(W+.01),0.,0.),.018,'bcc8c9',STEEL,10)
            for t0 in angles(5):
                y,z=cos(t0)*.043,sin(t0)*.043
                m.beam((sg*W,y,z),(sg*(W+.009),y,z),.006,'454c4b',STEEL,6)
def car_body(c,detail=True,station=False):
    m=c[0]
    # Z, half-width, head height of shoulder, crown y, crown width, corner shrink
    belt=[(-2.316,.655,.703,.759,.63),(-2.25,.784,.788,.857,.713),(-2.072,.873,.88,.955,.761),(-1.78,.904,.919,.97,.78),(-1.56,.919,.93,.984,.78),
            (-1.28,.921,.949,.997,.781),(-.88,.925,.958,1.003,.79),(-.32,.925,.943,1.005,.792),
            (.49,.921,.913,.983,.8),(.965,.915,.888,.955,.799),(1.38,.918,.866,.92,.78),(1.755,.905,.833,.885,.76),
            (1.98,.873,.798,.832,.722),(2.19,.809,.721,.798,.705),(2.302,.684,.642,.745,.621),(2.327,.542,.602,.696,.489)]
    front=1.365;rear=-1.365
    zs=sorted(set([l[0] for l in belt]+[z0+(.376*cos(pi*j/(12 if detail else 7))) for z0 in (front,rear) for j in range((13 if detail else 8))]))
    def dims(z):
        for a,b in zip(belt,belt[1:]):
            if a[0]<=z<=b[0]:return mix(a,b,(z-a[0])/(b[0]-a[0]))
        return belt[-1]
    rows=[]
    for z in zs:
        _,w,h,y,r=dims(z)
        wheel0=min(abs(z-front),abs(z-rear))
        arc=wheel0<=.37601
        low=.328+sqrt(max(0.,.376**2-wheel0**2)) if arc else .185+.068*max(0.,(abs(z)-1.78)*2.)
        h0=.5*(h-low)
        w0=w-(.028 if not arc else .0)
        half=[(w0-.073,low,z),(w0,low+.034,z),(w-.007,low+h0*.61,z),(w,low+h0*1.6,z),(w-.015,h,z),(r,y,z),(.4*r,y+.024,z)]
        rows.append([(-x,a,b) for x,a,b in half]+[(x,a,b) for x,a,b in reversed(half)])
    for i in range(1,len(rows)):
        for j in range(len(rows[0])-1):
            a,b,e,d=rows[i-1][j],rows[i-1][j+1],rows[i][j+1],rows[i][j]
            tc='34393a' if j in (0,12) else PAINT
            n=unit(cross(vec(a,d),vec(a,b)))
            expected=(-1 if j<5 else 1 if j>7 else 0,1 if j in range(4,9) else 0,0)
            if dot(n,expected)<0:n=scale(n,-1.)
            children=[]
            for which,k in [(i-1,j),(i-1,j+1),(i,j+1),(i,j)]:
                left0=max(k-1,0);right0=min(k+1,13)
                norm=soft_normal(rows[which][left0],rows[which][right0],rows[max(0,which-1)][k],rows[min(len(zs)-1,which+1)][k],n)
                children.append(unit(add(scale(n,.58),scale(norm,.42))))
            smquad(m,a,b,e,d,children,tc,SHINE if tc==PAINT else (0.,0.))
    for row,n in [(rows[0],(0.,0.,-1.)),(rows[-1],(0.,0.,1.))]:patch(m,row,n,PAINT,SHINE)
    m.box((0.,.287,0.),1.493,.202,4.32,TRIM)
    for sg in (-1,1):
        for z0 in [front,rear]:
            # Wheel arches are hollow. The well encloses the axle, not the rotating tyre.
            n1=(sg,0.,0.)
            radial(m,(0.,.328,z0),n1,[(.66,.356),(.874,.367),(.91,.377),(.921,.399)],lambda i:TRIM if i<2 else PAINT,lambda i:SHINE if i==2 else (0.,0.),16 if detail else 8,True,start=0 if sg<0 else 0,sweep=pi)
            # fill interior liner
            m.beam((sg*.53,.335,z0),(sg*.681,.335,z0),.367,'1c1f20',sides=20)
        m.box((sg*.881,.217,0),.061,.094,1.98,PAINT,SHINE)
        m.box((sg*.915,.236,0),.012,.027,1.949,ALLOY,STEEL)
    # Separate glasshouse loft. A/B/C pillars, lower chrome trim and independent roof rails.
    top=[(-1.683,.763,.952,.988,.699),(-1.48,.794,.966,1.102,.703),(-1.061,.816,.974,1.345,.681),(-.862,.817,.986,1.416,.675),(-.574,.824,.986,1.46,.658),(-.06,.825,.976,1.467,.645),(.289,.826,.97,1.433,.654),(.455,.826,.957,1.374,.68),(.858,.818,.925,1.018,.778),(.962,.79,.918,.954,.782)]
    if station:
        top=[(-1.999,.752,.897,.996,.708),(-1.896,.789,.913,1.301,.67),(-1.657,.804,.936,1.475,.661),(-.97,.818,.967,1.502,.664)]+top[4:]
    cr=[]
    for j,(z,w,h,y,t) in enumerate(top):
        row=[(-w,h,z),(-t-.055,y-.04,z),(-t,y,z),(-t*.5,y+.035,z),(t*.5,y+.035,z),(t,y,z),(t+.055,y-.04,z),(w,h,z)]
        cr.append(row)
    for i in range(1,len(cr)):
        for j in range(7):
            a,b,e,d=cr[i-1][j],cr[i-1][j+1],cr[i][j+1],cr[i][j]
            expect=(-1.,.36,0.) if j==0 else (1.,.36,.0) if j==6 else (0.,1.,0.)
            n=unit(cross(vec(a,d),vec(a,b)))
            if dot(n,expect)<0:n=scale(n,-1.)
            glass=(j in (0,6) and i not in [1,9]) or (1<j<5 and (i<=(2 if station else 3) or i>=7))
            m.quad(a,b,e,d,n,GLASS if glass else PAINT,WINDOW if glass else SHINE)
    for sg in (-1.,1.):
        ix=0 if sg<0 else 7
        jx=1 if sg<0 else 6
        patch(m,[cr[1][ix],cr[1][jx],cr[3][jx],cr[2][ix]],(sg,0.,0.),PAINT,SHINE)
        for k0,k1 in [(1,3),(6,9)]:
            tube(m,[row[jx] for row in cr[k0:k1+1]],.027,PAINT,SHINE,6)
        a=(-.2 if station else -.168)
        m.quad((sg*.837,.939,a-.071),(sg*.837,.939,a+.056),(sg*.719,1.441,a+.056),(sg*.719,1.441,a-.071),(sg,.19,0.),TRIM)
        pinstripe(m,[(sg*(w+.015),h-.011,z) for z,w,h,y,t in top],CHROME,.014)
        mirror=(sg*.991,1.026,.647)
        m.beam((sg*.793,.943,.688),mirror,.032,TRIM,sides=6,r2=.052)
        m.sphere(mirror,.119,.071,.103,PAINT,SHINE,sides=12 if detail else 6,rings=6 if detail else 4)
        m.sphere((mirror[0],1.026,.567),.097,.052,.033,'8195a2',WINDOW,sides=10 if detail else 6,rings=4)
        if detail:
            for a in (-.875,-.142,.857):
                f=lambda y,x:(sg*x,y,a)
                pinstripe(m,[f(.284,.892),f(.571,.928),f(.828,.924),f(.94,.863)],'2b3033',.005)
            for z in [-.766,.015]:
                m.sphere((sg*.922,.829,z),.013,.032,.116,'424545',sides=12,rings=4)
                m.sphere((sg*.938,.835,z),.019,.017,.089,CHROME,STEEL,sides=12,rings=4)
            pinstripe(m,[(sg*(w+.002),h-.054,z) for z,w,h,y,t in belt[3:-4]],'b9c2c2',.004,SHINE)
            for id0 in [1.98,-2.04]:
                rr=sg*(1 if id0>0 else -1)
                m.sphere((sg*.86,.697,id0),.017,.058,.128,'ee8d3b' if id0>0 else 'b33323',TAIL,10,4)
    # Front bumper, projector modules and running lights.
    m.box((0.,.361,2.308),1.147,.195,.074,TRIM,(6.,7.))
    m.box((0.,.578,2.319),.816,.197,.055,'262b31',(6.,9.))
    m.box((0.,.678,2.35),.817,.024,.018,ALLOY,STEEL)
    for z in [2.344]:
        m.beam((.0,.59,z),(.0,.59,z+.018),.057,CHROME,STEEL,16)
        m.beam((.0,.59,z+.018),(.0,.59,z+.024),.042,TRIM,STEEL,16)
    for x in (-.34,-.271,-.202,-.133,.133,.202,.271,.34):m.box((x,.589,2.348),.012,.152,.014,ALLOY,STEEL)
    for sg in (-1.,1.):
        n=(sg*.38,.093,.925)
        pts=[(sg*.415,.526,2.357),(sg*.72,.551,2.323),(sg*.82,.726,2.219),(sg*.481,.701,2.355)]
        m.quad(*pts,n,'535b62',WINDOW)
        pinstripe(m,pts,TRIM,.014,loop=True)
        pinstripe(m,[(sg*.43,.552,2.372),(sg*.706,.573,2.345),(sg*.806,.69,2.247)],'ecf8ff',.014,HEAD)
        if detail:
            for xx,zz in [(.504,2.35),(.636,2.339)]:
                p=(sg*xx,.631,zz)
                m.beam(p,add(p,scale(n,.018)),.057,'eff4f6',HEAD,14)
                ring(m,add(p,scale(n,.021)),n,.058,.006,ALLOY,STEEL,14,4)
        m.box((sg*.667,.358,2.302),.171,.096,.046,TRIM,d=(sg*.47,.882))
        m.box((sg*.669,.346,2.33),.148,.014,.023,'eae1c7',HEAD,d=(sg*.47,.882))
        # Rear wraparound lamps and bumper.
        pts=[(sg*.323,.664,-2.344),(sg*.741,.589,-2.324),(sg*.805,.779,-2.256),(sg*.47,.82,-2.34)]
        m.quad(*pts,(sg*.28,0,-.96),'911c18',TAIL)
        pinstripe(m,pts,'501d1c',.016,loop=True)
        pinstripe(m,[(sg*.354,.736,-2.362),(sg*.718,.682,-2.34),(sg*.792,.767,-2.273)],'f22e22',.024,TAIL)
        pinstripe(m,[(sg*.365,.693,-2.36),(sg*.598,.663,-2.349)],'e1dbd3',.012,STEEL)
        m.box((sg*.624,.336,-2.312),.16,.034,.027,'b52219',TAIL)
        m.beam((sg*.585,.229,-2.06),(sg*.585,.229,-2.28),.058,'828482',STEEL,10)
        m.beam((sg*.585,.229,-2.279),(sg*.585,.229,-2.288),.048,TRIM,sides=10)
    m.box((0.,.648,-2.334),.735,.026,.024,CHROME,STEEL)
    for sg in (-1,1):
        z=sg*(2.359 if sg==1 else 2.334)
        m.box((0.,.487,z),.48,.165,.027,TRIM,STEEL)
        sign(c,253,0.,.487,z+sg*.015,.43,.128,.0,(0.,sg))
    if detail:
        m.box((0.,1.471,-.23),.984,.029,.588,GLASS,WINDOW)
        m.sphere((0.,1.478,-.7),.04,.058,.119,PAINT,SHINE,12,5)
        for x in (-.26,.3):m.beam((x-.32,.999,.901),(x+.21,1.004,.906),.014,TRIM,sides=6)
def sedan(bake):
    car_body(bake.key('sedan'))
    wheel(bake.key('sedan_wheel'))
    farwheel=Cell();wheel(farwheel,detail=False)
    for name,station in [('commuter',False),('estate',True)]:
        c=bake.key(name);car_body(c,False,station)
        for z in [-1.365,1.365]:
            for x in [-.806,.806]:shift_mesh(c[0],farwheel[0],(x,.335,z))

def motorbike(bake):
    wheel(bake.key('moto_front'),.307,.125,.064,bike=True)
    wheel(bake.key('moto_rear'),.313,.164,.071,bike=True)
    c=bake.key('roadster')
    m=c[0]
    frame='282d30';red=BIKE
    # Engine cases, intersecting cylinder heads and cooling fins.
    m.box((0.,.416,.033),.336,.314,.397,frame,STEEL)
    for s in (-1,1):
        ax=(s,0.,0.)
        for z,diameter in [(.03,.134),(-.142,.085)]:
            p=(s*.156,.417,z)
            d=(s*.199,.417,z)
            m.beam(p,d,diameter,'505659',STEEL,20)
            ring(m,d,ax,diameter-.015,.008,'717877',STEEL,18,4)
            m.beam(d,add(d,(s*.007,0.,0.)),diameter*.58,'363d3d',STEEL,14)
            for t in angles(7):
                q=add(d,(0.,cos(t)*diameter*.91,sin(t)*diameter*.91))
                m.beam(q,add(q,(s*.006,0.,0.)),.007,CHROME,STEEL,5)
        pinstripe(m,[(s*.141,.295,.164),(s*.137,.57,.308),(s*.11,.88,.431),(s*.156,.681,-.166),(s*.106,.852,-.683)],frame,.032)
        pinstripe(m,[(s*.126,.874,-.735),(s*.117,.635,-.447),(s*.139,.46,-.226),(s*.144,.316,.152)],ALLOY,.024)
        m.beam((s*.104,.313,-.704),(s*.128,.443,-.155),.045,frame,STEEL,7)
        m.beam((s*.144,.313,-.704),(s*.145,.313,-.704),.052,ALLOY,STEEL,9)
        m.beam((s*.137,.36,-.634),(s*.12,.774,-.362),.031,'858681',STEEL,9)
        for k in range(9):
            q=mix((s*.137,.36,-.634),(s*.12,.774,-.362),.21+.074*k)
            ring(m,q,(0.,.83,.55),.042,.006,'a1392b',STEEL,9,4)
        m.beam((s*.074,.694,.509),(s*.074,.307,.703),.04,'61696d',STEEL,12)
        m.beam((s*.078,.954,.379),(s*.078,.626,.553),.029,'e5be7e',STEEL,12)
        m.beam((s*.088,.628,.551),(s*.088,.848,.441),.04,'44484b',STEEL,10)
        m.beam((s*.077,.307,.703),(s*.13,.307,.703),.032,'777a79',STEEL,10)
        m.beam((s*.138,.377,-.123),(s*.275,.377,-.123),.024,TRIM,sides=8)
        m.beam((s*.132,.532,-.436),(s*.242,.532,-.436),.023,TRIM,sides=7)
        m.beam((s*.069,.897,.368),(s*.209,.828,.28),.057,red,SHINE,8,.117)
        # Short muffler and twin pipes.
        pipe=[(s*.061,.57,.19),(s*.087,.498,.313),(s*.098,.267,.272),(s*.105,.189,.169),(s*.163,.184,-.148),(s*.186,.25,-.271)]
        tube(m,pipe,.023,'978777',STEEL,10)
        if s<0:
            a=(s*.211,.259,-.274);b=(s*.205,.477,-.856)
            m.beam(a,b,.076,'696e6d',STEEL,12,.091,True,True)
            m.beam(b,add(b,(0,.014,-.043)),.066,TRIM,STEEL,10,.041)
            for i in (.12,.82):ring(m,mix(a,b,i),vec(a,b),.087,.009,CHROME,STEEL,13,5)
        else:
            ring(m,(.101,.312,-.707),ax,.106,.016,ALLOY,STEEL,26)
            m.beam((.102,.411,-.707),(.125,.448,-.157),.015,TRIM,sides=5)
            m.beam((.102,.21,-.707),(.127,.344,-.157),.011,TRIM,sides=5)
            m.box((.12,.456,-.515),.052,.043,.372,'313839')
    m.beam((0.,.384,.119),(0.,.648,.217),.134,'434c4d',STEEL,10)
    for j in range(7):
        z=.154+.009*j
        m.box((0.,.5+j*.023,z),.337,.014,.193,'96928a',STEEL)
    m.box((0.,.663,.325),.292,.246,.082,TRIM,(6.,14.))
    profile(m,[(.643,.137,.167,.155),(.705,.184,.239,.154),(.819,.216,.268,.166),(.909,.195,.249,.164),(.956,.152,.221,.164),(.982,.079,.095,.19)],red,SHINE,n=22,k=.83)
    m.pole(0.,.201,.979,.012,.068,ALLOY,STEEL,14)
    m.pole(0.,.201,.992,.004,.048,TRIM,STEEL,14)
    m.sphere((0.,.787,-.24),.176,.058,.247,'2f2c29',(8.,0.),18,8)
    m.sphere((0.,.853,-.536),.171,.063,.222,'2e302e',(8.,0.),18,7)
    m.sphere((0.,.722,-.297),.17,.105,.298,red,SHINE,18,7)
    m.sphere((0.,.804,-.639),.172,.074,.235,red,SHINE,16,6)
    m.sphere((0.,.824,-.801),.153,.061,.083,'da3224',TAIL,15,6)
    for s in (-1,1):
        tube(m,[(s*.14,.769,-.445),(s*.187,.897,-.604),(s*.131,.903,-.766)],.015,ALLOY,STEEL,7)
        m.beam((s*.099,.751,-.707),(s*.196,.733,-.792),.014,TRIM,sides=8)
        m.sphere((s*.205,.734,-.79),.051,.026,.043,'f89d31',TAIL,11,5)
        m.beam((s*.118,.868,.487),(s*.228,.849,.516),.014,TRIM,sides=8)
        m.sphere((s*.231,.849,.524),.045,.027,.034,'f6a53c',TAIL,11,5)
    # Round headlight, screen and instruments.
    m.beam((0.,.873,.423),(0.,.873,.619),.116,'3e4445',STEEL,20,.144)
    m.beam((0.,.873,.616),(0.,.873,.638),.13,'fff6db',HEAD,24)
    ring(m,(0.,.873,.637),(0.,0.,1.),.131,.011,CHROME,STEEL,26,7)
    m.box((0.,.872,.64),.244,.011,.014,'7c8586',STEEL)
    m.box((0.,1.009,.416),.251,.1,.152,TRIM)
    m.box((0.,1.03,.333),.201,.055,.017,'9fd5c4',(4.,.4))
    for s in (-1.,1.):
        a=(s*.295,1.038,.267)
        tube(m,[(0.,.941,.372),(s*.156,.958,.339),a,(s*.382,1.038,.263)],.014,ALLOY,STEEL,8)
        m.beam((s*.244,1.038,.269),(s*.383,1.038,.266),.022,TRIM,sides=9)
        m.beam((s*.228,1.055,.288),(s*.371,1.052,.331),.009,CHROME,STEEL,6)
        tube(m,[(s*.253,1.04,.292),(s*.284,1.167,.319),(s*.368,1.224,.351)],.009,TRIM,STEEL,7)
        m.sphere((s*.386,1.214,.349),.079,.049,.033,TRIM,sides=13,rings=6)
        m.sphere((s*.386,1.214,.337),.075,.043,.029,'75949d',WINDOW,sides=13,rings=6)
    # Mudguards with real thickness
    for z,c0,r,a0,b0,w in [(.703,red,.353,.51,2.94,.089),(-.704,TRIM,.365,.18,2.94,.106)]:
        radial(m,(0.,.313,z),(1.,0.,0.),[(-w*.98,r-.057),(-w,r-.019),(-w*.74,r),(.0,r+.009),(w*.74,r),(w,r-.019),(w*.98,r-.057)],c0,SHINE if z>0 else (0.,0.),18,True,start=a0,sweep=b0-a0)
    m.beam((0.,.744,-.742),(0.,.608,-.975),.022,TRIM,sides=6)
    m.box((0.,.638,-.989),.253,.14,.019,'565e60')
    sign(c,253,0.,.636,-1.001,.236,.113,.0,(0.,-1.))
def cycles(bake,split=False):
    for step in (False,True):
        k='moped' if step else 'cycle'
        c=bake.key(k+'_frame' if split else k);m=c[0]
        x0=.564 if step else .541
        R=.235 if step else .322
        for anchor in (-x0,x0):
            z=0. if split else anchor
            R=.235 if step else .322
            if split:
                m=bake.key(k+'_wheel')[0] if anchor<0 else Cell()[0]
                R0=R
                # Use a temporary local mesh and recenter it on the axle below.
            ring(m,(0.,R,z),(1.,0.,0.),R-(.048 if step else .025),.048 if step else .025,RUBBER,sides=17,slices=5)
            ring(m,(.0,R,z),(1.,0.,0.),R-(.091 if step else .049),.019 if step else .013,ALLOY,STEEL,16,4)
            m.beam((-.085,R,z),(.085,R,z),.063 if step else .034,'686969',STEEL,8)
            for t in angles(6 if step else 8):
                m.beam((.0,R,z),(.0,R+(R-.058)*sin(t),z+(R-.058)*cos(t)),.022 if step else .006,ALLOY,STEEL,4,cap=False)
            if split:
                if anchor<0:
                    result=bake.key(k+'_wheel')
                    old=result.ms.pop(0)
                    shift_mesh(result[0],old,(0.,-R0,0.))
                m=c[0]
                z=anchor
            for sg in [-1.,1.]:
                m.beam((sg*.067,R,z),(sg*.034,.741,.395 if z>0 else -.273),.019,'fbfcfa',SHINE,5)
            radial(m,(0.,R,z),(1.,0.,0.),[(-.073,R+.016),(0.,R+.046),(.073,R+.016)],'838b8b' if step else 'c7cdcf',STEEL,7,True,.24,2.357)
        m.beam((0.,R,-x0),(0.,.248,-.08),.023,TRIM,sides=6)
        m.beam((0.,.292,-.064),(0.,.799,-.256),.026,'8f9895',STEEL,6)
        m.beam((0.,.668,.416),(.0,1.055,.296),.032,ALLOY,STEEL,6)
        m.beam((-.3,1.045,.289),(.3,1.045,.289),.018,ALLOY,STEEL,6)
        for sg in (-1,1):
            m.beam((sg*.208,1.045,.289),(sg*.323,1.045,.285),.024,TRIM,sides=7)
        if step:
            m.box((0.,.216,.068),.38,.11,.561,TRIM)
            profile(m,[(.232,.128,.176,-.333),(.37,.191,.299,-.372),(.606,.185,.316,-.394),(.648,.147,.283,-.381)],'ffffff',SHINE,n=10,k=.62)
            m.sphere((.0,.672,-.391),.191,.066,.321,'393336',sides=10,rings=4)
            m.beam((0.,.249,.266),(0.,.756,.393),.138,'ffffff',SHINE,9,.204)
            m.box((.0,.931,.361),.303,.127,.176,'fcfdfd',SHINE)
            m.box((0.,.944,.455),.203,.088,.019,'f7efda',HEAD)
            m.box((0.,.56,-.713),.24,.061,.018,'c72d25',TAIL)
            m.box((.0,.833,-.671),.281,.238,.068,TRIM)
            for sg in [-1,1]:
                m.beam((sg*.177,.974,.336),(sg*.247,1.217,.357),.012,ALLOY,STEEL,5)
                m.sphere((sg*.247,1.217,.363),.065,.043,.038,TRIM,sides=7,rings=4)
        else:
            m.sphere((.0,.844,-.206),.108,.05,.148,TRIM,sides=10,rings=4)
            tube(m,[(0.,.254,-.087),(0.,.315,.081),(0.,.677,.422)],.028,'ffffff',SHINE,6)
            m.beam((0.,.666,-.184),(0.,.699,.397),.022,'ffffff',SHINE,6)
            ring(m,(-.07,.302,-.079),(1.,0.,0.),.091,.012,TRIM,sides=10,slices=4)
            if split:m=bake.key('crank')[0]
            for sg in [-1,1]:
                m.beam((sg*.069,.306,-.079),(sg*.088,.306+sg*.144,-.079),.016,TRIM,sides=5)
                m.box((sg*.125,.306+sg*.144,-.079),.113,.024,.081,TRIM)
            if split:
                crank=bake.key('crank')
                old=crank.ms.pop(0)
                shift_mesh(crank[0],old,(0.,-.306,.079))
                m=c[0]
            m.box((0.,.723,-.529),.18,.024,.312,ALLOY,STEEL)
        m.box((0.,.793,.604),.321,.144,.26,'4b5152',(6.,7.))
        m.box((0.,.872,.604),.337,.018,.287,TRIM)
        m.box((0.,.884,.604),.292,.008,.23,'252b2c')
def assets(bake):
    sedan(bake)
    motorbike(bake)
    cycles(bake)
    cycles(bake,True)

