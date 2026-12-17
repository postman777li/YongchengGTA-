"""Two original four-door shells, curved sheet metal, cut wheel wells and interior trim."""
from traffic_shapes import *
def mix(a,b,t):return a+(b-a)*t
def profile(a,x):
    for i in range(1,len(a)):
        b,c=a[i-1],a[i]
        if x<=c[0]:return mix(b[1],c[1],max(0.,(x-b[0])/(c[0]-b[0])))
    return a[-1][1]
def rect(key,xmin,xmax,y,zmin,zmax,t=1,reverse=False):
    face(key,[(xmin,y,zmin),(xmax,y,zmin),(xmax,y,zmax),(xmin,y,zmax)],t,reverse)
def plate(centre_y,z,sign,green):
    # Synthetic traffic-plate markings avoid using real registrations.
    dy=centre_y
    def plane3(key,x,off,h,w,v,c):box(key,x,dy+off*sign,h,w,.007,v,c)
    box(K,0,dy,z,.471,.031,.166,.701)
    plane3(P,0,.017,z,.443,.145,(.162,.638,.33) if green else (.031,.174,.665))
    tone=INK if green else (.857,.944,.976)
    for s in (-1,1):
        plane3(P,0,.021,z+s*.067,.426,.004,tone)
        plane3(P,s*.211,.022,z,.004,.134,tone)
        plane3(A,s*.158,.024,z+.056,.014,.009,.53)
    for j in range(7):
        x=-.178+j*.057+(.016 if j>1 else 0.)
        plane3(P,x-.014,.024,z,.006,.074,tone)
        plane3(P,x+.012,.024,z,.007,.059,tone)
        plane3(P,x,.024,z+(.034 if j%2 else -.019),.027,.006,tone)
        if j in (0,3,5):plane3(P,x,.024,z+.009,.029,.007,tone)
    plane3(P,-.081,.024,z-.003,.008,.013,tone)
def car(name,paint,suv=False,ev=False):
    r=.361 if suv else .336
    hub=.248 if suv else .231
    half=.954 if suv else .918
    wb=1.402 if suv else 1.418
    nose=2.329 if suv else 2.391
    tail=-2.286 if suv else -2.405
    ledge=.984 if suv else .9
    arch=r+.052
    clearance=.22 if suv else .154
    roofz=1.694 if suv else 1.453
    # Longitudinal spline sections are sampled more densely at the corners
    # and over the wheel arches, so no tyre geometry intersects the body skin.
    heights=[(tail,ledge-.077),(tail+.047,ledge-.035),(tail+.215,ledge+.037),(-1.846,ledge+.041),(-.621,ledge+.044),(.827,ledge+.019),(1.257,ledge+.019),(1.56,ledge+.002),(1.976,ledge-.046),(nose-.112,ledge-.083),(nose-.031,ledge-.111),(nose,ledge-.151)]
    widths=[(tail,.754),(tail+.056,.849),(tail+.17,.935),(tail+.363,.982),(-1.483,1.),(-.943,.998),(-.131,.985),(1.379,1.),(1.848,.974),(nose-.243,.943),(nose-.118,.891),(nose-.043,.808),(nose,.727)]
    def width(yy):return half*profile(widths,yy)
    def height(yy):return profile(heights,yy)
    def floor(yy):
        q=abs(abs(yy)-wb)
        if q<=arch:return r+sqrt(max(0.,arch*arch-q*q))
        if q<arch+.041:return mix(r,clearance,(q-arch)/.041)
        return clearance
    def sect(yy):
        w=width(yy);h=height(yy);b=floor(yy)
        # Rocker taper, undercut, belt highlight, rolled shoulder, crown.
        items=[(.674,0.),(.934,.006),(.967,.055),(.98,.166),(.99,.236),(.992,.271),(.985,.319),(.988,.624),(1.,.715),(.999,.748),(.983,.814),(.94,.899),(.868,.958),(.739,.99),(.433,.998)]
        a=[(w*i,yy,mix(b,h,g)) for i,g in items]
        return a+[(0,yy,h)]+[(-x,q,z) for x,q,z in a[::-1]]+[(0,yy,b)]
    sample=[tail,tail+.023,tail+.072,tail+.169,tail+.31,-.769,-.398,0.,.397,.754,nose-.307,nose-.148,nose-.059,nose-.018,nose]
    for d in (-wb,wb):
        sample.extend([d+arch*cos(i*pi/20) for i in range(21)])
        sample.extend([d-arch-.047,d+arch+.047])
    sections=[sect(v) for v in sorted(set(round(v,7) for v in sample))]
    shell(P,sections,paint,rev=True)
    face(P,sections[0],paint)
    face(P,sections[-1],paint,True)
    # Wheels, flared lips, arch liners and restrained lower cladding.
    for k in [-1,1]:
        for d in (-wb,wb):
            centre=k*(half-.126)
            wheel(centre,d,r,r,.228,hub,auto_side=k)
            lining=[]
            for i in range(19):
                a=i*pi/18.
                yy=d+arch*cos(a);zz=r+arch*sin(a)
                lining.append((k*(width(yy)*.964+.002),yy,zz+.002))
            start=lining[0];end=lining[-1]
            archline=[(start[0],start[1]+.045,clearance+.02)]+lining+[(end[0],end[1]-.045,clearance+.02)]
            spline(K,archline,.027 if suv else .014,.747,6)
            spline(P,[(x+k*.012,y0,z+.015) for x,y0,z in lining],.011,tint(paint,.791),5)
            ring(K,k*(half-.234),d,r,[(-.143,arch-.004),(.143,arch-.004)],.51,19,0.,pi)
        spline(P,[(k*.869,-.963,clearance+.05),(k*.893,-.824,clearance+.028),(k*.893,.836,clearance+.028),(k*.864,.961,clearance+.066)],.032,INK if suv else tint(paint,.72),7)
        spline(A,[(k*.892,-.878,clearance+.038),(k*.907,-.66,clearance+.032),(k*.907,.77,clearance+.032),(k*.883,.883,clearance+.042)],.008,.64 if suv else .37,5)
        # Surface-height dependent door lines sit just on the painted side skins.
        def side(yy,z):
            h=height(yy);b=floor(yy)
            frac=(z-b)/max(.01,h-b)
            rr=profile([(0,.96),(.166,.98),(.257,.995),(.319,.988),(.624,.989),(.739,1.),(.835,.98),(.902,.945),(.955,.874),(.994,.747)],frac)
            return k*(width(yy)*rr+.004)
        for j,track in enumerate([[(-1.387,ledge-.009),(-1.279,ledge-.093),(-1.115,r+arch+.019),(-.971,r+.266),(-.899,.387),(-.803,clearance+.095)], [(-.146,ledge-.01),(-.174,ledge-.231),(-.199,clearance+.26),(-.229,clearance+.089)],[(1.032,ledge-.063),(.927,ledge-.226),(.91,clearance+.291),(.881,clearance+.109)]]):
            pts=[(side(q,z),q,z) for q,z in track]
            spline(K,pts,.005,.62,4)
        z=ledge-.163
        for q in (-.877,.051):
            xx=side(q,z)
            orb(K,xx,q,z,.015,.104,.032,.56,u=9,v=4)
            orb(P,xx+k*.017,q,z+.008,.016,.107,.013,paint,u=10,v=5)
            if not ev:tube(A,(xx+k*.03,q-.076,z+.005),(xx+k*.03,q+.077,z+.005),.006,5,.62)
        # Bright shoulder line on each side.
        pts=[]
        for i in range(29):
            q=-1.817+i*3.687/28
            h=height(q);z=h-.107+max(-.046,.018*q)
            pts.append((side(q,z),q,z))
        spline(P,pts,.007,tint(paint,1.041),5)
    # Cabin, thick glass borders and matching B/C pillars. A dark inner roof
    # is separated from the body-colour painted upper rim.
    rearroof=-1.51 if suv else -.962
    lowerrear=-2.028 if suv else -1.793
    frontroof=.386 if suv else .288
    lowerfront=1.156 if suv else 1.209
    roofwidth=.715 if suv else .667
    basewidth=.841 if suv else .801
    roofkey=INK if suv else paint
    def window(yval):
        if yval<rearroof:
            v=(yval-lowerrear)/(rearroof-lowerrear)
            top=ledge+.002+(roofz-ledge)*max(.018,min(.946,v*1.074))
        elif yval>frontroof:
            v=(lowerfront-yval)/(lowerfront-frontroof)
            top=ledge+.002+(roofz-ledge)*max(.022,min(.932,v*.968))
        else:
            v=(yval-rearroof)/(frontroof-rearroof)
            top=roofz-(.019+.011*v+.09*(v-.5)**2)
        t=(top-ledge)/(roofz-ledge)
        wr=mix(basewidth*.938,roofwidth,t)
        h=height(yval)-.047
        return wr,max(top,h+.052),h
    def cabinloop(yval):
        wr,top,belt=window(yval)
        sects=[(basewidth*.945,belt-.073),(basewidth,belt),(basewidth-.007,belt+.014),(wr+.018,top-.056),(wr+.005,top-.021),(wr*.965,top-.011),(wr*.786,top+.009),(wr*.358,top+.023)]
        return [(i,yval,z) for i,z in sects]+[(0,yval,top+.026)]+[(-i,yval,z) for i,z in sects[::-1]]
    pts=sorted(set([lowerrear,lowerrear+.056,mix(lowerrear,rearroof,.38),mix(lowerrear,rearroof,.76),rearroof-.078,rearroof,rearroof+.08,mix(rearroof,frontroof,.34),mix(rearroof,frontroof,.64),frontroof-.097,frontroof,frontroof+.042,mix(frontroof,lowerfront,.4),mix(frontroof,lowerfront,.79),lowerfront-.053,lowerfront]))
    roofs=[cabinloop(v) for v in pts]
    shell(G,roofs,.918,rev=True)
    face(G,roofs[0],.78)
    face(G,roofs[-1],.78,True)
    # Roof skin and shallow arch over the side windows.
    lvl=[]
    for i in range(11):
        v=i/10
        yy=mix(rearroof-.044,frontroof+.011,v)
        top=roofz-.016-.094*(v-.46)**2
        w=roofwidth+.018*sin(v*pi)
        lvl.append([(a*w,yy,top+.029-.066*a*a) for a in (-1.017,-.961,-.812,-.454,0,.454,.812,.961,1.017)])
    shell(P,lvl,roofkey,rev=False,closed=False)
    for s in (-1,1):
        upper=[(s*(abs(row[-1][0])+.002),row[-1][1],row[-1][2]) for row in lvl]
        spline(P,upper,.027,roofkey,8)
        # A/C pillar sweeps and satin chrome glass surround.
        def border(q,off=.0):
            w,h,b=window(q)
            return (s*(w+.013+off),q,h-.047)
        for out,inside,a in [(lowerrear,rearroof,.059 if suv else .053),(lowerfront,frontroof,.034)]:
            spline(P,[(s*basewidth,out,ledge-.036)]+[border(mix(out,inside,i/7.)) for i in range(1,8)],a,paint,8)
        spline(A,[(s*(basewidth+.003),v,height(v)-.041) for v in pts],.009,.644,5)
        for yg in ([-1.208,-.284] if suv else [-.331]):
            w,top,bot=window(yg)
            a1=(s*(w+.017),yg,top-.035)
            b1=(s*(basewidth+.006),yg-.073,bot+.01)
            spline(P,[a1,b1],.038,INK,7)
            spline(K,[(x,q+.043,z) for x,q,z in [a1,b1]],.012,.615,5)
        # Body-colour wing mirrors with conductive glass, blinkers and support.
        tube(P,(s*(basewidth-.026),.862,ledge+.047),(s*(half+.054),.788,ledge+.101),.029,8,INK)
        orb(P,s*(half+.055),.777,ledge+.126,.106,.121,.064,paint,u=12,v=6)
        orb(G,s*(half+.055),.697,ledge+.125,.097,.052,.057,.89,u=12,v=5)
        orb(A,s*(half+.053),.676,ledge+.127,.09,.042,.045,(.285,.416,.529),u=12,v=6)
        orb(L,s*(half+.069),.86,ledge+.134,.092,.032,.011,.843,u=10,v=4)
        if suv:
            spline(A,[(s*.621,-1.415,roofz-.038),(s*.621,-1.249,roofz+.048),(s*.621,-.611,roofz+.066),(s*.621,.114,roofz+.052),(s*.621,.283,roofz-.032)],.024,.765,7)
            for yy in (-1.252,.107):pier(K,s*.621,yy,roofz-.036,roofz+.034,.029,7)
    orb(P,0,rearroof+.237,roofz+.028,.042,.121,.036,paint,u=8,v=5)
    # Cowl seam, wipers and a rear curtain brake light.
    for s in (-1,1):
        pts=[(s*.571,1.179,height(1.179)+.014),(s*.594,1.464,height(1.464)+.005),(s*.587,1.879,height(1.879)+.009),(s*.551,nose-.252,height(nose-.252)+.017)]
        spline(P,pts,.007,tint(paint,.643),5)
    for i in range(2):
        spline(K,[(-.601+i*.689,lowerfront-.127,ledge+.09),(-.443+i*.684,lowerfront-.107,ledge+.098),(-.036+i*.663,lowerfront-.114,ledge+.115)],.009,.937,5)
    if suv:
        box(P,0,lowerrear+.405,roofz-.062,1.423,.226,.046,INK,rx=.021)
        box(P,0,lowerrear+.286,roofz-.072,.434,.024,.026,TAIL)
    # Curved headlamp strips, bright lenses and rear signature inlay.
    for sign in (-1,1):
        back=sign<0
        end=tail if back else nose
        level=ledge-(.14 if back else .207)
        for s in (-1,1):
            def pos(i,dz=0.,dy=0.):
                u=i/7.
                xx=mix(.343,half*.918,u)
                yy=end-sign*(.009*max(0,u-.021)+.117*max(0.,u-.504)**2*4)+sign*(.023+dy)
                return (s*xx,yy,level+u*.041+dz)
            if sign>0:
                bulb=(.536,.794,.985) if ev else (.854,.918,.968)
                spline(P,[pos(i,0,-.009) for i in range(8)],.052,INK,9)
                spline(A,[pos(i,0,.02) for i in range(8)],.034,.668,8)
                spline(L,[pos(i,.021,.041) for i in range(8)],.013,bulb,6)
                for k in range(3):
                    x0,y0,z0=pos(k+2,-.013,.043)
                    orb(L,x0,y0,z0,.023,.019,.024,bulb,u=8,v=4)
                spline(P,[pos(7,-.006,.018),pos(6,-.029,.017)],.013,AMBER,6)
            else:
                spline(P,[pos(i,0,-.012) for i in range(8)],.056,INK,8)
                spline(P,[pos(i,0,.016) for i in range(8)],.039,TAIL,7)
                for z0 in (-.02,.016):
                    spline(P,[pos(i,z0,.048) for i in range(8)],.009,(.983,.049,.015),5)
                spline(L,[pos(4,.0,.051),pos(5,.0,.046)],.007,LIGHT,5)
        h=.458 if suv else .406
        if sign>0:
            box(K,0,end+.011,h-.053,1.176,.067,.181,.71)
            for j in range(6):
                box(P,0,end+.049,h-.152+j*.032,1.046-.014*j,.019,.009,DARK)
            if not ev:
                box(P,0,end+.022,h+.159,.688,.052,.142,INK)
                for j in range(11):box(A,-.295+.059*j,end+.051,h+.164,.01,.022,.107,.43)
            else:
                box(L,0,end+.029,level+.013,.703,.021,.016,LIGHT)
            for s in (-1,1):
                box(P,s*.634,end+.009,h,.173,.047,.178,INK,ang=-s*.23)
                box(L,s*.634,end+.037,h+.029,.118,.029,.026,LIGHT,ang=-s*.23)
            plate(end+.067,h+.04,1,ev)
        else:
            if ev or suv:box(P,0,end-.053,level+.004,.722,.034,.024,TAIL)
            else:box(A,0,end-.046,level+.003,.71,.032,.017,.695)
            box(K,0,end-.014,clearance+.077,1.283,.073,.144,.737)
            plate(end-.035,level-.186,-1,ev)
            for s in (-1,1):
                box(P,s*.529,end-.056,clearance+.151,.173,.018,.023,TAIL)
                if not ev:
                    tube(A,(s*.497,end+.065,clearance+.048),(s*.497,end-.077,clearance+.048),.045,11,.62)
                    tube(K,(s*.497,end-.065,clearance+.048),(s*.497,end-.082,clearance+.048),.033,11,.56)
        box(A,0,end+sign*.031,level+.075,.091,.014,.023,.704)
    return finish('SM_YC_'+name)
