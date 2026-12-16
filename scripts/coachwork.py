"""Original street saloons for the Yongcheng 3.0 traffic set.
All dimensions are in metres. Front doors and steering rings have a local
pivot; their visual models, interiors and wheel arches are shared by the
parked and moving variants. No external automotive meshes are used.
"""
from marques import *
from scipy.interpolate import PchipInterpolator
import math
RUBBER_DARK='18191b'
LIP=(28.,.0)
CABIN=(30.,.0)
LED_WHITE=(3.,1.24)
AXLE=(1.,.0,.0)
LEFT=(1.,.0,.0)
UP0=(.0,1.,.0)
FRONT=(.0,.0,1.)

def blade(m,pts,col,tag,desired,uv=UV,ns=None):
    raw=cross(vec(pts[0],pts[1]),vec(pts[0],pts[3]))
    if dot(raw,raw)<1e-18:
        raw=cross(vec(pts[1],pts[2]),vec(pts[1],pts[0]))
    n=unit(raw)
    if dot(n,desired)<.0:n=scale(n,-1.)
    if dot(n,n)<.1:n=desired
    m.quad(*pts,n,col,tag,uv)
    if ns:
        for k,v in enumerate(ns):
            if dot(v,n)<0:v=scale(v,-1.)
            smooth=unit(add(scale(v,.96),scale(n,.04)))
            for axis in range(3):m.n[-12+k*3+axis]=smooth[axis]

def skin(m,rows,col,tag,direction,grid=None):
    nr=len(rows);nc=len(rows[0])
    nn=[]
    for i,row in enumerate(rows):
        normals=[]
        for j in range(nc):
            a=vec(rows[max(0,i-1)][j],rows[min(nr-1,i+1)][j])
            b=vec(row[max(0,j-1)],row[min(j+1,nc-1)])
            q=unit(cross(a,b))
            normals.append(q if dot(q,q)>.45 else direction)
        nn.append(normals)
    for i in range(nr-1):
        for j in range(nc-1):
            corners=((i,j),(i+1,j),(i+1,j+1),(i,j+1))
            pts=[rows[u][v] for u,v in corners]
            normals=[nn[u][v] for u,v in corners]
            st=[grid[u][v] for u,v in corners] if grid is not None else UV
            blade(m,pts,col,tag,direction,st,normals)

def spread(a,b,n):
    return [a+(b-a)*j/n for j in range(n+1)]

def line(m,pts,size,col,ctrl=STEEL,n=5):
    for a,b in zip(pts,pts[1:]):
        if dot(vec(a,b),vec(a,b))>1.e-8:m.beam(a,b,size,col,ctrl,n,cap=False)

def cushions(m,p,w,h,d,color,tilt=.0,n=14):
    # Superellipse upholstery, compressed corners and contrasting piping.
    x,y,z=p
    def power(v):return math.copysign(abs(v)**.48,v)
    rows=[]
    for t,r in [(-.5,.62),(-.47,.91),(-.36,1.),(.29,.984),(.436,.91),(.497,.64)]:
        row=[]
        for angle in spread(.0,TAU,n):
            u=w*r*power(math.sin(angle))*.5;v=h*t;q=d*r*power(math.cos(angle))*.5
            row.append((x+u,y+v,z+q-tilt*v))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for j in range(n):
            direction=unit((a[j][0]-x,0.,a[j][2]-z))
            blade(m,[a[j],a[j+1],b[j+1],b[j]],color,CABIN,direction)
    for rr,s in ((rows[0],-1.),(rows[-1],1.)):
        for j in range(n):m.tri((x,rr[0][1],z-tilt*s*.5*h),rr[j],rr[j+1],(0,s,0),color,CABIN)
    return rows

def cockpit(c,width,peak,detail,brand):
    m=c[0]
    # The console is a real mesh. Cockpit cameras see the dashboard,
    # steering column, mirror, front pillars and both front seats.
    leather={'byd':'524240','royce':'a38863','audi':'302d2b','benz':'684636','bmw':'393334'}[brand]
    dark='202529';stitch='b49576'
    m.box((.0,.244,-.22),width*1.76,.109,2.877,dark,CABIN)
    m.box((.0,.545,-1.15),width*1.652,.549,.272,dark,CABIN)
    m.box((.0,.496,.99),width*1.754,.531,.164,dark,CABIN)
    m.box((.0,.726,.794),width*1.751,.283,.506,'2b2c2b',CABIN)
    m.box((0,.847,.791),width*1.742,.087,.574,'1b2226',CABIN)
    # Rear quarter trim, parcel shelf, sculpted centre console.
    if detail:
        m.box((0.,.82,-1.232),width*1.55,.124,.679,'26292e',CABIN)
        m.box((.0,.294,-.229),1.557,.047,2.145,'191d20',CABIN)
        for sg in (-1,1):
            m.box((sg*(width-.107),.714,-.889),.082,.372,.939,'30302e',CABIN)
            m.box((sg*(width-.127),.874,.609),.075,.06,.961,'171c21',CABIN)
            m.box((sg*(width-.116),.494,.923),.076,.575,.291,'252c2e',CABIN)
    m.box((0,.791,.498),width*1.59,.053,.024,'6c6660',STEEL)
    if detail:
        m.box((0,.796,.484),width*1.55,.009,.006,'86d8ea',(3.,.96))
        for side in (-1,1):
            m.box((side*.62,.816,.48),.192,.066,.018,BLACK)
            for k in (-1,0,1):m.box((side*.62,.816+.015*k,.47),.179,.005,.009,'8c9390',STEEL)
        m.box((.0,.436,.183),.204,.202,1.173,leather,CABIN)
        m.box((.0,.549,.222),.196,.062,.713,'191c20',STEEL)
        cushions(m,(0.,.606,-.137),.236,.131,.424,leather,n=10)
        m.beam((.0,.552,.181),(.0,.654,.18),.02,TRIM,STEEL)
        m.sphere((.0,.662,.18),.034,.046,.034,'3d444b',sides=12,rings=6)
        m.box((.0,.835,.458),.349,.21,.033,BLACK,STEEL)
        m.box((.0,.835,.438),.318,.174,.009,'10181c',(31.,.0))
        m.box((.384,.946,.454),.354,.142,.014,'142329',(31.,1.))
        m.beam((.384,.657,.611),(.384,.795,.392),.068,'24282e',CABIN,16)
        m.beam((.0,peak-.084,.391),(.0,peak-.231,.477),.014,TRIM,sides=8)
        cushions(m,(.0,peak-.085,.401),.107,.115,.137,'202126',tilt=.18,n=10)
        m.box((.0,peak-.228,.443),.256,.092,.04,TRIM,STEEL)
        m.box((.0,peak-.226,.42),.226,.068,.007,'789097',STEEL)
        for k in [-1,1]:
            cushions(m,(k*.39,peak-.092,.196),.39,.037,.167,'625e59',n=14)
            line(m,[(k*.172,.905,.749),(k*.205,.901,.721),(k*.542,.904,.721),(k*.574,.905,.749)],.006,TRIM,CABIN)
            for u in range(6):
                m.box((k*.39,.909,.727+u*.011),.298,.009,.006,'161819',CABIN)
        # Rolled dash top, a leather binnacle over the instruments and the
        # HVAC controls underneath. Small contact surfaces retain real depth.
        cushions(m,(.384,.931,.547),.454,.204,.144,'171c21',n=18)
        for j in (-1,1):
            m.beam((j*.134,.653,.494),(j*.134,.653,.456),.028,TRIM,STEEL,16)
            ring(m,(j*.134,.653,.454),FRONT,.026,.003,'a3a7a4',STEEL,20,5)
            m.box((j*.134,.672,.453),.003,.008,.003,'bbd6e0',LED_WHITE)
            for i in range(3):m.box((j*(.02+.033*i),.653,.481),.023,.017,.015,'48484a',STEEL)
        line(m,[(-width*.799,.871,.499),(-.345,.882,.491),(.118,.882,.49),(.671,.876,.496)],.0035,stitch,CABIN,4)
        for z in (.405,.438):
            m.box((.0,.622,z),.177,.017,.014,'80796f',STEEL)
        m.box((.0,.941,.463),.349,.007,.027,'686e76',STEEL)
        m.box((.0,.729,.446),.328,.004,.008,'7abcb8',LED_WHITE)
    for sg in (-1,1):
        x=sg*.384
        if detail:
            cushions(m,(x,.407,.006),.562,.179,.51,leather)
            cushions(m,(x,.76,-.27),.557,.718,.163,leather,.197)
            for a in (-1,1):
                cushions(m,(x+a*.221,.775,-.224),.106,.542,.181,leather,.192,10)
                line(m,[(x+a*.159,.542,-.104),(x+a*.153,.747,-.151),(x+a*.15,.954,-.192)],.0036,stitch,CABIN)
                m.beam((x+a*.072,1.045,-.342),(x+a*.072,1.21,-.344),.009,CHROME,STEEL)
                m.box((x+a*.321,.535,-.09),.062,.091,.071,TRIM)
            cushions(m,(x,1.171,-.333),.314,.218,.157,leather,.083)
            cushions(m,(x,.476,-.79),.577,.159,.471,leather,n=9)
            cushions(m,(x,.729,-1.076),.602,.536,.138,leather,.29,10)
            cushions(m,(x,1.025,-1.107),.263,.201,.14,leather,.121,9)
            m.box((sg*(width-.103),.647,-.775),.061,.466,.812,dark,CABIN)
        else:
            m.box((x,.639,-.262),.515,.673,.163,'342f2b',CABIN)
            m.box((x,1.094,-.319),.287,.223,.148,leather,CABIN)
            m.box((x,1.0,-1.123),.306,.181,.112,leather,CABIN)

def steering(c,brand):
    m=c[0]
    ring(m,(0.,0.,0.),FRONT,.172,.018,'22272c',CABIN,42,9)
    ring(m,(0.,0.,-.013),FRONT,.151,.0034,'736858',STEEL,42,4)
    for a in [-.22,pi+.22,pi*1.5]:
        st=(.04*cos(a),.04*sin(a),.0);end=(.168*cos(a),.168*sin(a),0.)
        m.beam(st,end,.023,TRIM,CABIN,6,.017)
        line(m,[add(st,(0.,-.013,-.017)),add(end,(0.,-.013,-.017))],.006,'a3abb0')
    m.sphere((.0,.0,.0),.076,.062,.032,TRIM,sides=15,rings=7)
    plaque(m,brand,.0,.0,-.037,-1,.187)

class Saloon:
    def __init__(self,brand,detail,cell,doors):
        self.brand=brand;self.detail=detail
        self.c=cell;self.doors=doors
        length,self.w,self.ax,self.R,self.H,self.belt,self.nose,self.tail,self.roof=SPECS[brand]
        self.L=length*.5
        self.forward=min(.949,self.ax-self.R-.089)
        self.rear=-.362
        self.hinge=.919
        self.a=self.roof[0];self.b=self.roof[-1]
        profile={'royce':[0.,.634,.908,.991,1.,.854,0.],
                 'byd':[0.,.39,.728,.951,1.,.884,.0],
                 'bmw':[0.,.423,.782,.972,1.,.871,.0]}.get(brand,[0.,.423,.77,.962,1.,.887,.0])
        self.curve=PchipInterpolator(self.roof,profile)
        self.tight={'byd':.197,'audi':.148,'benz':.165,'bmw':.164,'royce':.125}[brand]
        self.middle=self.w*.887
        self.positions=[-self.L,self.L,self.rear,self.forward,self.a,self.b]
        for v in [-self.ax,self.ax]:
            rad=self.R+.044
            self.positions.extend(v+rad*cos(pi*i/(24 if detail else 10)) for i in range((24 if detail else 10)+1))
        self.positions+=spread(-self.L,self.L,44 if detail else 17)
        self.positions+=self.cabin_z()
        self.positions=sorted(set(self.positions))
    def cabin_z(self):
        values=[self.rear,self.forward]
        for start,end in zip(self.roof,self.roof[1:]):values.extend(spread(start,end,6 if self.detail else 2))
        return sorted(set(v for v in values if self.a<=v<=self.b))
    def width(self,z):
        k=max(.0,(abs(z)-(self.L-.496))/.496)
        w=self.w-(.149 if self.brand!='royce' else .113)*k*k*k
        flare=max(.0,1.-(abs(abs(z)-self.ax)/.68)**2)**2
        return w+(.016 if self.brand!='bmw' else .025)*flare
    def belt_y(self,z):
        return self.belt-(self.belt-(self.nose if z>.0 else self.tail))*max(.0,(abs(z)-.731)/(self.L-.731))**1.59
    def lower(self,z):
        delta=abs(abs(z)-self.ax)
        rad=self.R+.044
        return .177 if delta>rad+.00001 else min(self.belt_y(z)-.121,self.R+sqrt(max(.0,rad**2-delta**2)))
    def width_at(self,z,y):
        t=min(1.,max(0.,(self.belt_y(z)-y)/(self.belt_y(z)-.177)))
        a=math.exp(-((t-.225)/.111)**2)
        b=math.exp(-((t-.63)/.237)**2)
        return self.width(z)-.113*self.w*math.exp(-t*12.7)-.046*t**4+.012*a-.013*b
    def flank(self,s,z,y,x=.0):
        return (s*(self.width_at(z,y)+x),y,z)
    def side(self,s):
        m=self.c[0]
        side=scale(LEFT,s)
        z0,z1=self.rear,self.forward
        fractions=[0,.031,.083,.144,.215,.283,.38,.524,.678,.798,.882,.959,1.] if self.detail else [0.,.106,.23,.49,.83,1.]
        ranges=[(-self.L,z0),(z0,z1),(z1,self.L)]
        for lo,hi in ranges:
            panel=self.doors[s][0] if lo==z0 else m
            rows=[]
            for z in sorted(set([lo,hi]+[x for x in self.positions if lo<x<hi])):
                h=self.belt_y(z);y=self.lower(z)
                rows.append([self.flank(s,z,h-f*(h-y)) for f in fractions])
            skin(panel,rows,PAINT,SHINE,side)
        # Recessed wheel wells, rolled lips, sill, panels and continuous door
        # lines around the rear arches (no seams through the visible tyre).
        for pos in [-self.ax,self.ax]:
            outer=[];inner=[]
            for a in spread(0.,pi,28 if self.detail else 12):
                z=pos+cos(a)*(self.R+.044);y=self.lower(z)
                outer.append(self.flank(s,z,y,.002))
                inner.append((s*(self.w-.247),y,z))
            for u,v,a,b in zip(outer,outer[1:],inner,inner[1:]):
                blade(m,[u,v,b,a],RUBBER_DARK,CABIN,(0.,-1.,0.))
            if self.detail:line(m,outer,.0076,'727579',SHINE)
            m.beam((s*(self.w-.258),self.R,pos),(s*(self.w-.241),self.R,pos),self.R+.016,'111619',CABIN,28)
        lo=-self.ax+self.R+.049;hi=-lo
        m.box((s*(self.w-.086),.169,.0),.125,.067,hi-lo,'22252a',CABIN)
        if self.detail:
            line(m,[self.flank(s,z,.211,.003) for z in spread(lo,hi,15)],.009,ALLOY)
        for z in (z0,z1):
            line(m,[self.flank(s,z,y,.003) for y in spread(.19,self.belt_y(z)-.009,9 if self.detail else 4)],.0054 if self.detail else .007,RUBBER_DARK,CABIN,4)
        rear_curve=[]
        for t in spread(.0,1.,14 if self.detail else 6):
            z=lo+.035-max(.0,t-.19)**2*.195
            y=max(self.lower(z)+.013,.223+t*(self.belt_y(z)-.235))
            rear_curve.append(self.flank(s,z,y,.004))
        line(m,rear_curve,.0048,TRIM,CABIN,4)
        for z in (-.947,-.16):
            q=self.doors[s][0] if z>z0 else m
            y=self.belt_y(z)-.151
            x=self.width_at(z,y)
            q.box((s*(x+.002),y,z),.015,.032,.19,'202329',CABIN)
            q.box((s*(x+.015),y+.004,z),.021,.025,.169,'a4a8aa' if self.brand in ('benz','royce') else 'dadada',STEEL if self.brand in ('benz','royce') else SHINE)
            if self.detail:q.box((s*(x+.027),y+.006,z-.05),.003,.006,.024,'494c4e',CABIN)
        # The hinge and door card are visible from a low seated camera too.
        if self.detail:
            dm=self.doors[s][0]
            x=s*(self.w-.086)
            dm.box((x,.539,(z1+z0)*.5),.082,.648,z1-z0-.01,'242932',CABIN)
            # Inner door cap bridges the sill and the base of the window.
            ys=spread(z0,z1,8)
            def inside(z):
                a=self.width_at(z,self.belt_y(z))
                return [(s*(self.w-.154),.375,z),(s*(self.w-.151),self.belt_y(z)-.066,z),(s*(a-.034),self.belt_y(z)+.006,z),(s*a,self.belt_y(z)+.01,z)]
            q=[inside(z) for z in ys]
            for one,two in zip(q,q[1:]):
                for k in range(3):blade(dm,[one[k],two[k],two[k+1],one[k+1]],'22282b',CABIN,(-s,.4 if k else .0,.0) if k<2 else UP0)
            dm.box((s*(self.w-.147),.747,.28),.042,.071,1.024,'4f443b',CABIN)
            dm.box((s*(self.w-.168),.748,.316),.01,.009,1.015,'a6a8a7',STEEL)
            dm.box((s*(self.w-.169),.812,.394),.023,.026,.18,CHROME,STEEL)
            dm.box((s*(self.w-.182),.582,.112),.089,.082,.542,'383636',CABIN)
            for z in (z0+.01,z1-.012):
                dm.box((s*(self.w-.082),.506,z),.123,.607,.019,'5e6161',SHINE)
        # Body coloured mirror and reflective backing on the door.
        dm=self.doors[s][0]
        y=self.belt_y(z1)+.081;z=min(z1,self.b)-.135
        dm.beam((s*(self.w-.117),y-.095,z-.03),(s*(self.w+.079),y-.009,z),.031,TRIM,CABIN,7)
        dm.sphere((s*(self.w+.101),y,z),.144,.071,.086,PAINT,SHINE,sides=14 if self.detail else 8,rings=7 if self.detail else 4)
        dm.sphere((s*(self.w+.105),y,z-.063),.119,.059,.034,'758387',STEEL,sides=14,rings=6)
        if self.detail:dm.box((s*(self.w+.142),y-.017,z+.063),.156,.012,.009,'e8dfbd',LED_WHITE)
    def lid(self,z,s,t):
        # Side windows have a slight curve and taper. Cross section rolls
        # into the rubber roof seal instead of a faceted flat canopy.
        rise=max(.0,float(self.curve(z)))
        y=self.belt_y(z);h=(self.H-self.belt)*rise+.009
        a=self.width_at(z,y)
        x=a-self.tight*rise*(t*.793+t*t*.207)
        return (s*x,y+t*h,z)
    def roof_pt(self,z,t):
        x,y,_=self.lid(z,1.,1.)
        k=max(.0,float(self.curve(z)))
        return (x*t,y+(.023+.015*k)*(1.-t*t),z)
    def canopy(self):
        c=self.c;m=c[0]
        coords=self.cabin_z()
        for s in (-1,1):
            face=unit((s,.25,0.))
            for lo,hi in [(self.a,self.rear),(self.rear,min(self.forward,self.b)),(min(self.forward,self.b),self.b)]:
                if lo+.001>=hi:continue
                shell=self.doors[s] if lo==self.rear else c
                zs=sorted(set([lo,hi]+[z for z in coords if lo<z<hi]))
                lower=[self.lid(z,s,.009) for z in zs]
                upper=[self.lid(z,s,1.) for z in zs]
                line(shell[0],lower,.018 if self.detail else .014,'17212b',CABIN)
                if self.detail:line(shell[0],[add(x,(s*.012,.005,.0)) for x in lower],.0051,CHROME)
                line(shell[0],upper,.029,'141d23',CABIN)
                if self.detail:line(shell[0],[add(x,(s*.021,.014,.0)) for x in upper],.007,CHROME)
                for a,b in zip(zs,zs[1:]):
                    if b-a<.00001:continue
                    pillar=(a+b)*.5<self.roof[1]+.092
                    if pillar:
                        rows=[[self.lid(z,s,t) for t in (0.,.44,1.)] for z in (a,b)]
                        skin(shell[0],rows,PAINT,SHINE,face)
                    else:
                        rows=[[self.lid(z,s,t) for t in (0.,.52,1.)] for z in (a,b)]
                        if self.detail:
                            skin(shell[7],rows,'2c4652',(3.,.75 if b<=self.rear else .47),face)
                        else:
                            grid=[[(.5+(z+.19)/2.8,t) for t in (0.,.52,1.)] for z in [a,b]]
                            skin(shell[0],rows,'132029',(26.,2.),face,grid)
                if hi==self.rear:
                    for off in (0.,-.042):
                        line(m,[self.lid(hi+off,s,t) for t in (0.,.55,1.)],.03,BLACK,CABIN,6)
            for pos in (self.roof[1]+.092,self.roof[2]+.07):
                line(m,[self.lid(pos,s,t) for t in (0.,.55,1.)],.021,TRIM,CABIN)
            line(self.doors[s][0],[self.lid(self.rear+.019,s,t) for t in (0.,.55,1.)],.023,TRIM,CABIN)
            line(m,[self.lid(z,s,1.) for z in coords],.037,PAINT,SHINE,6)
        for lo,hi,glass in [(self.a,self.roof[2],-1),(self.roof[2],self.roof[5],0),(self.roof[5],self.b,1)]:
            zs=sorted(set([lo,hi]+[z for z in coords if lo<z<hi]))
            ts=spread(-1.,1.,14 if self.detail else 6)
            rows=[[self.roof_pt(z,x) for x in ts] for z in zs]
            face=unit((0.,1.,float(glass)*.61))
            if glass:
                if self.detail:
                    grid=[[(self.roof_pt(z,t)[0],(hi-z)/(hi-lo)) for t in ts] for z in zs]
                    skin(c[7],rows,'2d4953',(4. if glass>0 else 3.,.356 if glass>0 else .59),face,grid)
                else:
                    grid=[[(x*.5+.5,(z-lo)/(hi-lo) if glass<0 else (hi-z)/(hi-lo)) for x in ts] for z in zs]
                    skin(m,rows,'15232c',(26.,float(glass>0)),face,grid)
                for e in (rows[0],rows[-1]):line(m,e,.016,'132023',CABIN,4)
                if self.detail and glass<0:
                    for z in spread(lo+.117,hi-.177,8):line(m,[self.roof_pt(z,x*.927) for x in ts],.0019,'755e4d',STEEL,3)
            else:
                skin(m,rows,PAINT,SHINE,UP0)
                if self.detail:
                    skin(m,[[add(p,(.0,-.037,.0)) for p in row] for row in rows],'827f77',CABIN,(0.,-1.,0.))
        if self.detail:
            # Seal the upper dashboard and front pillars against the glass.
            zs=spread(.48,self.b,9)
            vals=spread(-1.,1.,12)
            def lip(z,x):
                u=(z-.48)/(self.b-.48)
                H=self.roof_pt(self.b,x)[1]
                y=.874+u*(H-.877)+.027*math.sin(u*pi)
                return (x*self.width_at(self.b,self.belt_y(self.b)),y,z)
            skin(m,[[lip(z,t) for t in vals] for z in zs],'1e2327',CABIN,UP0)
            for s in [-1.,1.]:
                coords0=spread(self.roof[-2]-.154,self.b,21)
                line(m,[add(self.roof_pt(z,s),(-s*.034,-.033,.0)) for z in coords0],.052,'494846',CABIN,10)
                line(m,[add(self.roof_pt(z,s),(-s*.024,-.013,.0)) for z in coords0],.038,'161b21',CABIN,8)
                line(m,[add(self.lid(z,s,.01),(-s*.037,-.019,.0)) for z in spread(self.roof[-2],self.b,7)],.045,'1f2122',CABIN,8)
                cushions(m,add(self.roof_pt(self.roof[-2],s),(-s*.038,-.024,-.059)),.144,.105,.183,'43413c',n=14)
            for z,dz in [(self.b,-.036),(self.roof[-2],.025)]:
                rows=[[add(self.roof_pt(z+k*dz,t),(.0,-.013,0.)) for t in vals] for k in (0.,.52,1.)]
                skin(m,rows,'191f23',CABIN,(0.,-1.,-1.))
                line(m,rows[0],.021,'171e22',CABIN,8)
                line(m,[add(self.lid(z,s,.017),(-s*.028,-.022,0.)) for z in spread(self.rear,self.b,12)],.022,'202629',CABIN,8)
        if self.detail:
            for s in (-1.,1.):
                line(m,[add(self.roof_pt(z,s*.889),(0.,.003,.0)) for z in coords if self.roof[2]<=z<=self.roof[-2]],.005,'22282a',CABIN)
        if self.brand in ('byd','bmw','audi'):
            lo=self.roof[3];hi=self.roof[4]
            vals=spread(-.81,.81,8)
            skin(m,[[add(self.roof_pt(z,x),(0.,.006,.0)) for x in vals] for z in spread(lo,hi,5)],'18242a',(26.,2.),UP0)
        m.sphere(add(self.roof_pt(self.roof[3]-.072,.0),(0.,.014,0.)),.047,.043,.117,PAINT,SHINE,sides=10,rings=5)

    def bonnet(self,sign0):
        lo=self.b if sign0>0 else -self.L
        hi=self.L if sign0>0 else self.a
        m=self.c[0]
        ts=spread(-1.,1.,22 if self.detail else 8)
        zs=sorted(set([lo,hi]+[z for z in self.positions if lo<z<hi]))
        def point(z,t):
            y=self.belt_y(z);x=self.width_at(z,y)*t
            u=(z-lo)/(hi-lo)
            arch=(.027+.008*(1.-u))*(1.-t*t)
            sculpt=.013*math.exp(-((abs(t)-.713)/.103)**2) if sign0>0 else .0
            return (x,y+arch+sculpt+.003,z)
        color='a8b4b5' if self.brand=='royce' and sign0>0 else PAINT
        skin(m,[[point(z,t) for t in ts] for z in zs],color,STEEL if color!=PAINT else SHINE,UP0)
        if self.detail:
            for side in (-1.,1.):
                line(m,[add(point(z,side*(.785+.14*((z-lo)/(hi-lo)))),(0,.002,0)) for z in zs],.0039,'2a3030',CABIN,4)
        z=self.L*sign0
        h=self.belt_y(z)
        levels=[.169,.205,.252,.289,.364,h-.251,h-.142,h-.059,h-.01]
        levels=sorted(set(round(t,4) for t in levels))
        rows=[]
        for y in levels:
            x=self.width_at(z,y)
            dy=-.031*(1.-smoothstep0(.18,.32,y))
            rows.append([(t*x,y,sign0*(self.L+dy+.011*(1-t*t))) for t in ts])
        rows.append([point(z,t) for t in ts])
        face=(0.,.0,sign0)
        skin(m,rows,PAINT,SHINE,face)
        line(m,rows[1],.017,TRIM,CABIN)
        if sign0<0:
            lip=point(-self.L+.035,.0)
            line(m,[point(-self.L+.035,t) for t in ts],.014,'d2d2d2',SHINE)
            m.box((.0,.268,-self.L-.009),1.544,.11,.042,'1c2226',CABIN)
            if self.detail:
                for i in range(-6,7):m.box((i*.061,.235,-self.L-.042),.014,.077,.085,'343736',STEEL)
        else:m.box((.0,.198,self.L-.022),1.49,.054,.107,TRIM,CABIN)

    def lamps(self,sg,rear):
        # The backing and lenses follow the same bumper and side sections
        # as the body so the light pipes continue around the corners.
        m=self.c[0]
        face=-1. if rear else 1.
        car=self.brand
        width={'royce':.45,'audi':.562,'bmw':.442,'benz':.451,'byd':.446}[car]
        start=(.598 if car=='royce' else (.43 if car=='bmw' else .349)) if rear else width
        rise=(self.tail-.213 if rear else self.nose-(.133 if car=='byd' else .175))
        depth={'royce':.162,'audi':.108,'bmw':.115,'benz':.131,'byd':.084}[car]
        if rear:depth=.207 if car=='royce' else .115
        def lens(t,v,gap=.0):
            wrap=max(0.,t-1.)
            ext=wrap*(.173 if car=='royce' else .365)
            lift=.017*t*t+.024*wrap
            y=rise+lift+v*depth*(.89+.23*min(t,1.)-.499*wrap)
            z=(self.L-ext)*face
            w=self.width_at(z,y)
            if t<=1.:
                x=start+(w-start)*t
                z+=face*(.011*(1.-(x/w)**2)+.009+gap)
            else:
                x=w+.009+gap
            return (sg*x,y,z)
        dark='5e141c' if rear else '151f2a'
        for lo,hi,direction in [(0.,1.,(0.,.0,face)),(1.,1.94,(sg,.16,.0))]:
            uv=spread(lo,hi,9 if self.detail else 4)
            rows=[[lens(t,v) for v in [-.5,.0,.5]] for t in uv]
            skin(m,rows,dark,STEEL,direction)
            for sign0 in [-1.,1.]:
                chain0=[lens(t,.51*sign0) for t in uv]
                inset=(.0,.0,-face*.036) if hi==1. else (-sg*.036,.0,.0)
                lip=[[x,add(x,inset)] for x in chain0]
                skin(m,lip,'252932',CABIN,(.0,sign0,.0))
                if self.detail:line(m,chain0,.004,'282926',STEEL,4)
        for t in (.0,1.94):
            line(m,[lens(t,v) for v in (-.51,.0,.51)],.006,TRIM,CABIN,5)
        if rear:
            pts=[lens(t,.42,.005) for t in spread(.0,1.91,15 if self.detail else 6)]
            line(m,pts,.0105,'eb2025',TAIL)
            if car=='byd':
                line(m,[(.0,rise+depth*.382,-self.L-.022),pts[0]],.012,'cd1220',TAIL)
                for t in spread(.14,.8,5):line(m,[lens(t,-.36,.006),lens(t+.132,.18,.006)],.008,REDLED,TAIL)
            else:
                line(m,[lens(t,-.31,.007) for t in spread(.14,1.01,5)],.01,'d51c23',TAIL)
                line(m,[lens(.14,-.31,.007),lens(.014,.37,.006)],.009,'e0382c',TAIL)
            if self.detail:
                line(m,[lens(t,-.02,.006) for t in spread(.51,1.43,9)],.008,'aa7469',STEEL)
                for t in spread(1.31,1.82,5):
                    line(m,[lens(t,-.38,.004),lens(t,.247,.004)],.007,'d62a2b',TAIL)
        else:
            ts=spread(.0,1.87,20 if self.detail else 7)
            line(m,[lens(t,.34,.009) for t in ts],.009,LED,HEAD,6)
            if car=='bmw':
                for t in [.024,.534]:
                    line(m,[lens(t,.17,.012),lens(t+.085,-.279,.012),lens(t+.364,-.271,.012),lens(t+.422,.12,.012)],.0085,LED,HEAD)
            elif car=='audi':
                for t in spread(.1,.76,3):line(m,[lens(t,-.199,.011),lens(t+.142,.25,.011)],.009,LED,HEAD)
            elif car=='byd':
                line(m,[lens(.0,-.322,.01),lens(.53,-.323,.01),lens(1.,.24,.01)],.008,'d7ebff',HEAD)
            for t in [.256,.731]:
                x,y,z=lens(t,-.057,.009)
                r=min(.034,depth*.263)
                m.beam((x,y,z-.012),(x,y,z+.014),r,'c5d2d6',HEAD,12)
                if self.detail:
                    ring(m,(x,y,z+.014),FRONT,r,.005,'5b6872',STEEL,18,5)
                    m.sphere((x,y,z+.012),r*.814,r*.814,.009,'b7d1dd',HEAD,sides=12,rings=6)
            if self.detail:line(m,[lens(t,.019,.011) for t in spread(1.43,1.79,6)],.006,'ffb13a',LED_WHITE)
    def build(self):
        m=self.c[0]
        for s in (-1,1):self.side(s)
        self.canopy()
        for sign0 in (-1,1):self.bonnet(sign0)
        m.box((.0,.173,.0),1.504,.068,self.L*2.-.35,'15161b',CABIN)
        cockpit(self.c,self.w,self.H,self.detail,self.brand)
        metalwork(m,self.brand,self.L,self.nose,self.w,self.detail)
        for sg in (-1.,1.):
            for rear in (False,True):self.lamps(sg,rear)
        for s in (-1.,1.):
            y=.401 if s>0 else .513
            depth=.086 if s>0. else .031
            m.box((0.,y,s*(self.L+depth*.55)),.458,.157,depth*.98,TRIM,CABIN)
            m.box((0.,y,s*(self.L+depth)),.464,.155,.026,'182a26' if self.brand=='byd' else TRIM)
            sign(self.c,253,0.,y,s*(self.L+depth+.017),.431,.128,.0,(0.,s))

def smoothstep0(a,b,t):
    v=min(1.,max(0.,(t-a)/(b-a)))
    return v*v*(3.-2.*v)

def rim_detail(cell,r,brand):
    m=cell[0]
    for sign0 in [-1.,1.]:
        for i in range(5):
            a=TAU*i/5.
            y,z=cos(a)*.039,sin(a)*.039
            m.beam((sign0*.112,y,z),(sign0*.121,y,z),.0074,'9e9e9b',STEEL,6)
        # Milled spokes sit in front of a darker barrel. Holes in the vented
        # rotor, index line and shoulder grooves stay fixed in wheel space.
        for a in angles(28):
            for dx in [.169,.185]:
                m.beam((sign0*.09,cos(a)*dx,sin(a)*dx),(sign0*.092,cos(a)*dx,sin(a)*dx),.0041,'181b1e',CABIN,4)
        for i in range(53):
            a=TAU*i/53
            m.beam((sign0*.041,cos(a)*r,sin(a)*r),(sign0*.088,cos(a+.029)*(r-.009),sin(a+.029)*(r-.009)),.0031,'18191a',CABIN,3)
        for j in [-.062,-.021,.021,.062]:
            ring(m,(j,.0,.0),AXLE,r-.0013,.0031,'15171b',CABIN,42,4)
        ring(m,(sign0*.115,.0,.0),AXLE,r-.092,.006,'7c858c',STEEL,42,4)
        ring(m,(sign0*.112,.0,.0),AXLE,r-.072,.0028,'494a47',CABIN,42,4)
        ring(m,(sign0*.112,.0,.0),AXLE,.057,.0023,'d0d0c9',STEEL,24,5)
        m.beam((sign0*.105,0.,0.),(sign0*.118,0.,0.),.028,'253038',STEEL,18)

def build_models(bake):
    for car,(_,w,ax,r,*_) in SPECS.items():
        high=bake.key(car+'_body')
        doors={1:Cell(),-1:Cell()}
        obj=Saloon(car,True,high,doors)
        obj.build()
        for side in (-1,1):
            target=bake.key(car+('_door_l' if side==1 else '_door_r'))
            for layer,m in doors[side].ms.items():
                if len(m.ix):shift_mesh(target[layer],m,(-side*(w-.033),.0,-obj.hinge))
        steering(bake.key(car+'_steering'),car)
        wipers=bake.key(car+'_wipers')[0]
        line(wipers,[(.0,.0,.0),(.051,.006,-.017),(.299,.009,-.038)],.008,'1d2323',CABIN)
        line(wipers,[(.066,.005,-.071),(.321,.009,-.054),(.605,.004,-.052)],.007,'171a1c',CABIN)
        line(wipers,[(.081,.011,-.067),(.301,.017,-.05),(.594,.011,-.05)],.0032,'383e3e',CABIN)
        rim_detail(bake.key(car+'_wheel'),r,car)
        shell=bake.key(car+'_shell')
        Saloon(car,False,shell,{1:shell,-1:shell}).build()

