"""Short-wheelbase electric and utility van, plus axle meshes for traffic.
Vehicles are fictional. Dimensions vary with wheelbase and track width.
"""
from vehicles import *
DARK='24282b'
def high_roof(c,van):
    body=c[0]
    W,L,A,R=((.859,2.213,1.347,.313) if van else (.775,1.573,.964,.268))
    B=.793 if van else .689
    H=1.897 if van else 1.598
    ybelt=.911 if van else .921
    zr=-L+.104
    zf=L-.379
    floor=.203 if van else .161
    U=R+.043
    # Form the sill and the wheel wells from the same sweep so that there
    # are no floating half tyres or hidden gaps behind the trim.
    stations=[-L,-L+.034,-L+.095,-L+.183,-L+.323,-L+.461,-A*.631,-A*.306,0,A*.421,A*.683,L-.487,L-.31,L-.161,L-.066,L-.022,L]
    arc=sorted(set(stations+[q*A+v*(U+e) for q in (-1,1) for v in (-1,1) for e in (.008,.0)]+[q*A+U*math.cos(j*math.pi/10) for q in (-1,1) for j in range(1,10)]))
    def zsect(z):
        curve=max(0.,min(1.,(abs(z)-(L-.471))/.471))
        taper=.189*(curve**3.96)+.03*curve**2
        top=ybelt-max(0.,z-zf)*.239
        return W-taper,top
    rows=[]
    for z in arc:
        w,top=zsect(z)
        dist=abs(abs(z)-A)
        foot=R+math.sqrt(max(0.,U*U-dist*dist)) if dist<U+.001 else floor
        side=[(w-.041,foot,z),(w-.006,foot+.026,z),(w-.003,(foot+top)*.5,z),(w,top-.073,z),(w-.025,top,z)]
        rows.append([(-x,y,z) for x,y,z in side]+[(0.,top+.021,z)]+side[::-1])
    for i,row in enumerate(rows[1:],1):
        for j in range(10):
            ps=[(i-1,j),(i-1,j+1),(i,j+1),(i,j)]
            verts=[rows[k][l] for k,l in ps]
            expect=(-1 if j<=3 else 1 if j>=6 else 0,1 if j in (4,5) else .017,0)
            norms=[soft_normal(rows[k][max(l-1,0)],rows[k][min(l+1,10)],rows[max(k-1,0)][l],rows[min(k+1,len(rows)-1)][l],expect) for k,l in ps]
            smquad(body,*verts,norms,DARK if j in (0,9) else PAINT,(0.,0.) if j in (0,9) else SHINE)
    patch(body,rows[0],(0.,0.,-1.),PAINT,SHINE)
    patch(body,rows[-1],(0.,0.,1.),PAINT,SHINE)
    body.box((.0,floor+.09,.0),W*1.39,.174,L*1.9,TRIM)
    for s in (-1.,1.):
        for a in (-A,A):
            path=[]
            for j in range(11):
                z=a+U*math.cos(j*math.pi/10)
                y=R+.024+U*math.sin(j*math.pi/10)
                path.append(((zsect(z)[0]-.01)*s,y,z))
            tube(body,path,.021 if van else .033,DARK,sides=5)
            body.beam((s*(W-.281),R,a),(s*(W-.195),R,a),U,DARK,sides=12)
        body.box((s*(W-.003),floor+.061,0.),.047,.1,2*(A-U)-.01,TRIM)
    # Belt and glazing: slope the windscreen and side windows independently.
    k1=zr+.165
    k2=zf-(.678 if van else .58)
    if van:
        glass_rows=[(zr,ybelt,W-.143),(zr+.097,H-.36,W-.123),(k1,H-.128,W-.128),(k1+.217,H-.054,W-.118),(-1.11,H-.037,W-.109),(-.182,H-.044,W-.105),(.591,H-.05,W-.123),(k2,H-.088,W-.112),(k2+.101,H-.138,W-.116),(zf-.093,ybelt+.18,W-.063),(zf,ybelt,W-.086)]
    else:
        glass_rows=[(zr,ybelt,W-.177),(zr+.064,H-.325,W-.107),(k1,H-.133,W-.133),(k1+.17,H-.059,W-.109),(-.7,H-.035,W-.106),(-.264,H-.031,W-.084),(.03,H-.048,W-.093),(k2,H-.089,W-.099),(k2+.073,H-.129,W-.103),(zf-.096,ybelt+.112,W-.066),(zf,ybelt,W-.079)]
    glass=[]
    for z,h,w in glass_rows:
        ww,ys=zsect(z)
        glass.append([(-ww+.02,ys-.043,z),(-w-.04,h-.035,z),(-w,h,z),(-w*.79,h+.022,z),(w*.79,h+.022,z),(w,h,z),(w+.04,h-.035,z),(ww-.02,ys-.043,z)])
    for i in range(1,len(glass)):
        for j in range(7):
            a,b,e,d=glass[i-1][j],glass[i-1][j+1],glass[i][j+1],glass[i][j]
            glass0=j in (0,6) and i in (3,4,5,6,7,8,9) or 1<j<5 and i in (1,2,9,10)
            target=(-1.,.2,.0) if j==0 else (1.,.2,.0) if j==6 else (.0,1.,.0)
            n=unit(cross(vec(a,d),vec(a,b)))
            if dot(n,target)<0:n=scale(n,-1.)
            roof_dark=not van and (j not in (0,6) and i>2 and i<9)
            body.quad(a,b,e,d,n,GLASS if glass0 else DARK if roof_dark else PAINT,WINDOW if glass0 else STEEL if roof_dark else SHINE)
    for s in (-1.,1.):
        # Sliding door rail on the van and dark pillars on the EV.
        for j in ([4,5,7] if van else [4,5]):
            i=0 if s<0 else 7
            d=1 if s<0 else 6
            tube(body,[add(glass[j][i],(.014*s,0.,0.)),add(glass[j][d],(.017*s,0.,0.))],.034 if j!=5 else .051,DARK,sides=5)
        if van:
            body.box((s*(W+.006),.78,-.935),.031,.043,1.965,ALLOY,STEEL)
            body.box((s*(W+.009),.751,-.937),.032,.021,1.947,DARK)
            for z in (-1.245,-.143,.956):
                body.box((s*W,.744,z),.024,.064,.153,DARK)
            for k in (-.73,.73):
                body.box((s*W*.477,H-.062,k),.08,.051,1.418,PAINT,SHINE)
        else:
            body.box((s*W,.78,-.26),.031,.039,.164,TRIM)
            body.box((s*(W+.012),.775,-.26),.027,.018,.148,PAINT,SHINE)
            body.box((s*W,.575,-.093),.016,.021,1.033,TRIM)
        mirror=(s*(W+.109),ybelt+.135,zf-.322)
        body.beam((s*(W-.064),ybelt+.043,zf-.315),mirror,.022,DARK,sides=6)
        body.sphere(mirror,.099,.075,.102,DARK,STEEL,7,4)
        body.sphere((mirror[0],mirror[1],mirror[2]-.061),.084,.056,.044,'8296a0',WINDOW,6,4)
    for s in (-1.,1.):
        body.box((.0,floor+.117,s*(L-.023)),W*1.581,.179,.156,DARK)
        body.box((.0,.446,s*(L+.009)),.478,.169,.073,TRIM,STEEL)
        sign(c,253,.0,.445,s*(L+.057),.437,.123,.0,(.0,s))
    if van:
        body.box((0.,.641,L+.005),.78,.151,.034,TRIM,(6.,5.))
        body.box((0.,.701,L+.025),.752,.025,.019,ALLOY,STEEL)
        body.box((0.,.791,-L-.006),.257,.058,.041,TRIM)
        body.box((0.,.893,-L+.018),1.13,.055,.059,DARK)
        body.box((0.,H-.075,zr+.155),1.251,.071,.121,PAINT,SHINE)
    else:
        body.box((0.,.693,L+.006),1.017,.138,.029,DARK)
        body.box((0.,.738,L+.02),.738,.022,.031,LIGHT,(3.,.84))
        body.box((0.,.741,-L-.005),1.099,.137,.027,DARK)
        body.box((0.,.749,-L-.021),.878,.021,.023,'c63725',TAIL)
        body.box((0.,H-.051,zr+.224),1.272,.067,.224,DARK)
    for s in (-1.,1.):
        body.sphere((s*.514,.696,L-.007),.157,.097,.051,'d7d9d5',WINDOW,8,4)
        body.sphere((s*.512,.68,L+.019),.107,.05,.046,LIGHT,HEAD,8,4)
        body.box((s*.511,floor+.151,L+.072),.103,.043,.026,'f5dfad',HEAD)
        body.sphere((s*(W-.205),.713,-L+.015),.085 if van else .107,.158 if van else .079,.061,'ad251f',TAIL,8,4)
        body.box((s*(W-.205),.706,-L-.039),.127,.031,.027,'e78e63',TAIL)
    body.box((0.,H-.109,k1-.009),.441,.027,.046,'ba4432',TAIL)
def parked_lod(c,key):
    """A distant model keeps the exact stance and wheelbase. Used only on
    static parked cars, with the same paint custom data as the close model."""
    m=c[0]
    # length and width are half extents. Last four Z values define the
    # base of the rear glass, both ends of the roof and the windscreen.
    W,L,A,R,H,B,S,Z,K,F={
        'commuter':(.925,2.32,1.365,.335,1.491,.956,-1.65,-.817,.359,.955),
        'estate':(.925,2.32,1.365,.335,1.517,.953,-1.99,-1.717,.359,.955),
        'mini':(.775,1.573,.964,.268,1.598,.914,-1.475,-1.225,.545,1.185),
        'wagon':(.859,2.213,1.347,.313,1.897,.911,-2.11,-1.929,1.312,1.829)
    }[key]
    is_van=key in ('mini','wagon')
    lo=.168 if key=='mini' else .198
    def rim(z,b,h,low):
        return [(-b*.94,lo,z),(-b,low,z),(-b*.88,h,z),(b*.88,h,z),(b,low,z),(b*.94,lo,z)]
    rows=[rim(-L,W*.84,B-.105,B-.25),rim(-L+.255,W,B,B-.078),rim(L-.46,W,B-.077,B-.159),rim(L,W*.81,B-.197,B-.27)]
    def face(a,b,c0,d,expect,col=PAINT,ctrl=SHINE):
        n=unit(cross(vec(a,b),vec(a,d)))
        if dot(n,expect)<0:n=scale(n,-1.)
        m.quad(a,b,c0,d,n,col,ctrl)
    for k in range(len(rows)-1):
        for j in range(5):
            face(rows[k][j],rows[k][j+1],rows[k+1][j+1],rows[k+1][j],(-1.,.3,0.) if j<2 else (1.,.3,0.) if j>2 else UP)
    for s,row in [(-1,rows[0]),(1,rows[-1])]:
        normal=(0.,0.,s)
        for j in [0,1]:
            m.quad(row[j],row[j+1],row[4-j],row[5-j],normal,PAINT,SHINE)
        for a in [-1,1]:
            m.face((W*.549*a,s*(L+.004)),(0.,s),.345,B-.406,.119,LIGHT if s==1 else 'a22319',HEAD if s==1 else TAIL)
        m.face((0.,s*(L+.008)),(0.,s),.431,B-.544,.13,'35576e')
        m.face((0.,s*(L+.006)),(0.,s),W*1.36,lo+.045,.104,TRIM)
    # Four sloped windows, one roof and narrow, solid pillars.
    p0,p1=.88*W,(.77 if is_van else .716)*W
    def top(a,h,t0,t1):return [(-a,h,t0),(a,h,t0),(a,h,t1),(-a,h,t1)]
    low=top(p0,B-.092,S,F)
    high=top(p1,H,Z,K)
    m.quad(*high,UP,PAINT,SHINE)
    for i,n in enumerate([(0.,.48,-1.),(1.,.13,0.),(0.,.46,1.),(-1.,.13,0.)]):
        j=(i+1)%4
        face(low[i],low[j],high[j],high[i],n,GLASS,WINDOW)
        m.beam(low[i],high[i],.041,PAINT,SHINE,4,cap=False)
        if i%2==1:
            s=n[0]
            m.beam((s*p0,B-.044,(Z+K)*.5),(s*p1,H,(Z+K)*.5),.038,TRIM,sides=4,cap=False)
    # Tires are circular even when seen in profile. Keep hubs only outside.
    for s in (-1,1):
        for z in (-A,A):
            x=s*(W-.012)
            m.beam((x-s*.191,R,z),(x+s*.023,R,z),R,RUBBER,sides=10)
            m.beam((x+s*.024,R,z),(x+s*.034,R,z),R*.572,ALLOY,STEEL,8)

def assets(bake):
    for name in ('commuter','estate','wagon','mini'):
        parked_lod(bake.key('parked_lod_'+name),name)
    axle=bake.key('sedan_axle')
    w=Cell();wheel(w,detail=False)
    for x in [-.806,.806]:shift_mesh(axle[0],w[0],(x,.0,.0))
    for m0 in ('commuter','estate'):
        car_body(bake.key(m0+'_shell'),False,m0=='estate')
    for van0,k,x,z,r in [(False,'mini',.685,.964,.268),(True,'wagon',.769,1.347,.313)]:
        c=bake.key(k+'_shell')
        high_roof(c,van0)
        axle=bake.key(k+'_axle')
        m=Cell();wheel(m,r,.185 if van0 else .167,.082 if van0 else .071,False)
        for d in [-x,x]:shift_mesh(axle[0],m[0],(d,.0,.0))
        parked=bake.key(k)
        for layer,part in c.ms.items():
            if len(part.ix):shift_mesh(parked[layer],part)
        for a in (-z,z):shift_mesh(parked[0],axle[0],(.0,r,a))

