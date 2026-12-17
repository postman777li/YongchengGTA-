"""Contemporary step-through commuter e-bikes, a hub-motor cycle and sit-down scooters."""
from traffic_shapes import *
def basket(y0,z0,style):
    # Tapered wire basket with a heavier crimped lip and steel mounts.
    def point(i,j,v):
        return (i*(.156+.049*v),y0+j*(.113+.022*v)+.005*v,z0+.218*v)
    for v in (0,.42,.963,1):
        r=.007 if v in (0,1) else .003
        corners=[point(i,j,v) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        spline(P,corners,r,INK,5,True)
    box(K,0,y0,z0,.316,.233,.012,.78)
    for side in [-1,1]:
        for j in range(8):
            t=j*.25-1.
            tube(K,point(side,t,0),point(side,t,1),.0029,4,.88,caps=False)
        for j in range(11):
            t=j*2/11.-1
            tube(K,point(t,side,0),point(t,side,1),.003,4,1.,caps=False)
        tube(A,(side*.073,y0-.223,z0-.16),(side*.123,y0+.072,z0-.013),.008,5,.49)
    box(P,0,y0-.11,z0+.089,.208,.033,.16,INK)
    box(P,0,y0+.133,z0+.132,.135,.018,.063,style)
    box(A,0,y0+.143,z0+.132,.087,.004,.015,.71)
def cap(cy,cz,c):
    # Open face helmet hanging from the rack, with a smoked visor and ear fastener.
    skin(P,[(cz,cy-.031,.108,.107),(cz+.047,cy-.021,.121,.127),(cz+.12,cy,.125,.146),(cz+.171,cy,.097,.118),(cz+.199,cy,.056,.067),(cz+.206,cy,.024,.033)],c,e=.88)
    orb(G,0,cy+.075,cz+.073,.118,.091,.084,.85,u=12,v=6)
    orb(P,0,cy+.114,cz+.149,.128,.084,.013,c,u=12,v=4)
    for s in (-1,1):
        tube(A,(s*.11,cy+.024,cz+.074),(s*.127,cy+.024,cz+.074),.016,9,.45)
        spline(K,[(s*.09,cy-.047,cz+.007),(s*.098,cy+.04,cz-.05),(0,cy+.1,cz-.072)],.008,.74,4)
def quilt(color,trim):
    # A padded, windproof leg apron draped over the footboard. Stitched panels,
    # fold breaks and insulated cuffs are visible from the road and the sidewalk.
    def p(u,v):
        edge=abs(u)
        w=.337+.016*cos(v*2*pi)-.08*v
        x=w*u+.009*sin(u*6-v*11)
        y=.317-.143*v-.326*v*v-.181*edge**2+.017*sin(9*u+v*2)-.011*cos(21*u-v*3)
        z=1.079-.761*v+.084*sin(v*pi)-.037*edge**2+.021*sin(6*u+4*v)
        return (x,y,z)
    grid=[[p(i/10.-1,j/13.) for i in range(21)] for j in range(14)]
    # Both sides, seam piping, reflective bands.
    shell(P,grid,color,closed=False)
    shell(K,[[(x0,y0-.006,z0-.003) for x0,y0,z0 in row] for row in grid],.87,rev=True,closed=False)
    for row in [grid[0],grid[-1],[row[0] for row in grid],[row[-1] for row in grid]]:
        spline(P,row,.009,trim,5)
    for v in (.24,.53,.8):
        spline(P,[p(i/8.-1,v) for i in range(17)],.003,tint(color,.65),4)
    for u in (-.68,.68):
        spline(P,[p(u,j/10) for j in range(11)],.004,trim,4)
    for s in (-1,1):
        orb(P,s*.275,.23,1.042,.123,.161,.08,color,u=10,v=6)
        orb(K,s*.288,.097,1.037,.088,.037,.058,.89)
        stripe=[p(s*(.08+j*.091),.354) for j in range(8)]
        spline(A,stripe,.009,.726,5)
def bike(name,c,style='scooter',wind=(),extra='box',tilt=0):
    cycle=style=='cycle'
    slim=style=='lite'
    step=slim or cycle
    r=.251 if cycle else (.209 if slim else .222)
    w=.049 if cycle else (.074 if slim else .095)
    rear=-.509 if step else -.59
    fore=.506 if step else .592
    for y0 in (fore,rear):
        wheel(0,y0,r,r,w,r-(.051 if cycle else .077),disk=y0<0,wire=cycle)
        a,b=(.531,2.823) if y0>0 else (-.28,3.263)
        shellmat=P if not cycle else A
        ring(shellmat,0,y0,r,[(-w*.77,r+.009),(-w*.708,r+.04),(-w*.367,r+.047),(w*.367,r+.047),(w*.708,r+.04),(w*.77,r+.009)],c if y0>0 or step else INK,17,a,b)
    # Swing arm, shocks, footboard, stand and centre rails.
    for s in (-1,1):
        spline(P,[(s*.061,rear,r),(s*.093,rear+.186,r-.016),(s*.085,-.158,.235)],.026,INK,7)
        tube(A,(s*.078,rear+.055,r),(s*.109,rear+.173,.579),.019,8,.676)
        tube(K,(s*.078,rear+.082,r+.074),(s*.109,rear+.15,.512),.027,8,.916)
        for j in range(5):
            f=.085+j*.036
            tube(A,(s*.09,rear+.06+.32*f,r+f),(s*.09,rear+.065+.32*f,r+f+.016),.03,8,.4)
        if not cycle:
            box(K,s*.164,-.241,.243,.071,.136,.034,.72,ang=s*.38)
            box(A,s*.164,-.241,.261,.06,.109,.005,.47,ang=s*.38)
        tube(K,(s*.062,-.254,.216),(s*.104,-.334,.019),.013,6,.731)
        box(K,s*.104,-.338,.015,.056,.062,.014,.71)
    tube(P,(-.105,-.326,.057),(.105,-.326,.057),.01,6,INK)
    if step:
        # Pressed frame, detachable battery housing and sprung saddle.
        spline(P,[(0,rear,r),(0,-.189,.24),(0,.18,.246),(0,.269,.294),(0,.367,.512),(0,.384,.741)],.043,c,10)
        tube(P,(0,-.199,.245),(0,-.258,.647),.043,9,c)
        tube(A,(0,-.244,.618),(0,-.263,.727),.024,8,.748)
        skin(P,[(.289,-.214,.097,.112),(.36,-.202,.107,.134),(.588,-.24,.103,.119),(.649,-.241,.083,.108)],INK)
        skin(P,[(.341,-.203,.109,.136),(.489,-.219,.111,.13),(.507,-.225,.1,.109)],c)
        skin(K,[(.686,-.264,.103,.131),(.722,-.232,.153,.18),(.756,-.224,.151,.176),(.782,-.23,.128,.153)],.84,e=.78)
        if not cycle:
            skin(P,[(.171,.059,.094,.267),(.217,.061,.157,.286),(.261,.057,.161,.287),(.284,.054,.147,.244)],c)
            box(K,0,.058,.288,.251,.402,.021,.742)
            for i in range(7):box(K,0,-.114+.053*i,.302,.218,.014,.007)
        else:
            tube(A,(-.142,-.168,.237),(.142,-.168,.237),.028,9,.631)
            for s in [-1,1]:
                tube(A,(s*.135,-.168,.237),(s*.135,-.163+.109*s,.237+.061*s),.014,7,.531)
                box(K,s*.171,-.163+.109*s,.237+.061*s,.097,.055,.029)
        box(P,0,rear-.031,.598,.243,.348,.053,c)
        box(K,0,rear-.041,.644,.239,.329,.058,.814)
        for s in [-1,1]:
            spline(A,[(s*.079,rear,r),(s*.115,rear-.101,.577),(s*.115,-.372,.592),(s*.077,-.238,.391)],.012,.384,6)
    else:
        # Painted battery floor, fully faired tail, saddle and front cowl.
        skin(P,[(.159,-.017,.139,.378),(.202,-.018,.195,.426),(.291,-.007,.202,.409),(.314,-.007,.181,.383)],c)
        skin(K,[(.296,-.011,.181,.302),(.317,-.008,.178,.303),(.337,-.012,.165,.271)],.76)
        for j in range(9):box(K,0,-.198+.045*j,.338,.316,.012,.01)
        skin(P,[(.245,-.199,.13,.119),(.337,-.219,.173,.168),(.48,-.307,.184,.229),(.55,-.452,.189,.35),(.656,-.456,.206,.369),(.716,-.459,.197,.369),(.752,-.459,.169,.322)],c,n=20)
        skin(K,[(.707,-.412,.176,.321),(.741,-.423,.191,.344),(.791,-.462,.18,.343),(.812,-.522,.166,.287),(.827,-.563,.141,.208)],.812,n=20)
        for s in [-1,1]:
            spline(A,[(s*.159,-.579,.72),(s*.194,-.71,.772),(s*.162,-.856,.777),(0,-.888,.778)],.015,.61,7)
            spline(P,[(s*.19,-.686,.639),(s*.207,-.535,.623),(s*.194,-.411,.599),(s*.185,-.239,.482)],.009,INK,5)
            tube(A,(s*.185,-.363,.602),(s*.191,-.279,.61),.009,5,.784)
        skin(P,[(.211,.306,.134,.095),(.321,.349,.194,.114),(.442,.383,.179,.108),(.526,.466,.183,.153),(.663,.474,.208,.163),(.797,.436,.211,.156),(.899,.407,.174,.114),(.933,.391,.111,.083)],c,n=20,e=.81)
        skin(P,[(.632,.599,.125,.046),(.663,.606,.155,.056),(.794,.577,.172,.04),(.816,.563,.132,.029)],INK,n=14)
        orb(L,0,.636,.711,.129,.033,.064,LIGHT,12,6)
        for s in (-1,1):
            spline(P,[(s*.17,.512,.57),(s*.205,.491,.714),(s*.211,.449,.786),(s*.173,.393,.883)],.009,INK,5)
            orb(P,s*.164,.559,.72,.018,.03,.047,AMBER)
    # Forks and steering column.
    stem=.305 if step else .339
    for s in (-1,1):
        x=s*.059 if step else s*.078
        tube(P,(x,fore,r),(x,fore-.094,.516),.024,7,INK)
        tube(A,(x,fore-.078,.429),(x,.387 if step else .473,.683),.017,7,.859)
        if cycle:tube(A,(x,fore,r),(s*.041,fore+.157,r+.211),.006,5,.757)
    tube(P,(-.081,fore-.099,.533),(.081,fore-.099,.533),.025,8,INK)
    tube(P,(0,.391 if step else .452,.547),(0,stem,1.032),.039 if step else .052,9,c)
    tube(A,(0,stem+.022,.871),(0,stem,1.06),.023,8,.71)
    # Bent bars, rubber grips, dial, lever pivots, exposed brake cables, stems and mirrored backs.
    spline(A,[(-.327,.196,1.038),(-.173,.248,1.03),(-.112,stem,1.014),(0,stem,1.013),(.112,stem,1.014),(.173,.248,1.03),(.327,.196,1.038)],.015,.801,7)
    orb(P,0,stem,1.043,.132,.104,.071,c,u=12)
    orb(G,0,stem-.057,1.08,.107,.061,.032,1,u=10,v=5)
    if not step:
        orb(P,0,stem+.057,1.043,.152,.049,.056,INK)
        orb(L,0,stem+.087,1.043,.111,.024,.041,LIGHT)
    for s in [-1,1]:
        tube(K,(s*.214,.234,1.03),(s*.347,.184,1.043),.023,9,.861)
        tube(A,(s*.346,.184,1.043),(s*.358,.179,1.044),.02,9,.86)
        tube(P,(s*.172,.248,1.03),(s*.218,.233,1.032),.032,8,INK)
        spline(A,[(s*.19,.252,1.021),(s*.212,.298,1.012),(s*.241,.292,1.008),(s*.329,.257,1.006)],.006,.704,5)
        spline(K,[(s*.191,.277,1.022),(s*.138,.384,.922),(s*.103,.4,.832),(s*.039,.419,.814)],.005,.643,5)
        if not cycle or s<0:
            spline(P,[(s*.183,.276,1.04),(s*.191,.293,1.128),(s*.282,.324,1.229),(s*.296,.329,1.254)],.009,INK,6)
            orb(P,s*.306,.335,1.264,.071,.033,.05,INK,u=10,v=5)
            orb(A,s*.306,.314,1.264,.063,.017,.043,(.34,.5,.615),u=10,v=5)
    if step:
        basket(.561,.664,c)
        tube(P,(0,.369,.592),(0,.631,.588),.048,12,INK)
        tube(A,(0,.628,.588),(0,.662,.588),.053,12,.787)
        tube(L,(0,.661,.588),(0,.676,.588),.044,12,LIGHT)
    if wind:quilt(*wind)
    # Tail lens, small green registration panel, grab bar and accessory variants.
    ty=rear-(.182 if step else .224)
    h=.574 if step else .661
    orb(P,0,ty-.013,h,.134,.04,.049,INK,u=10,v=5)
    orb(P,0,ty-.029,h,.116,.038,.034,TAIL,u=10,v=4)
    for s in (-1,1):
        orb(P,s*.103,ty-.04,h,.032,.019,.023,AMBER)
    box(K,0,ty-.006,h-.103,.214,.022,.158,.815,rx=-.27)
    box(P,0,ty-.026,h-.106,.173,.017,.102,(.118,.46,.193),rx=-.27)
    for i in range(6):
        box(L,-.061+i*.024,ty-.039,h-.11,.009,.006,.029,.672,rx=-.27)
    if extra=='box':
        yy=rear-.126
        ht=.856 if not step else .738
        for s in (-1,1):
            tube(A,(s*.123,rear+.045,ht-.128),(s*.112,yy-.038,ht-.018),.014,6,.501)
        skin(P,[(ht-.047,yy,.161,.136),(ht+.031,yy-.033,.196,.164),(ht+.127,yy-.043,.215,.185),(ht+.192,yy-.044,.211,.181),(ht+.238,yy-.049,.176,.151),(ht+.251,yy-.061,.13,.119)],c,n=16)
        skin(P,[(ht+.091,yy-.041,.214,.19),(ht+.122,yy-.042,.219,.193),(ht+.143,yy-.046,.215,.19)],INK)
        box(P,0,yy-.237,ht+.109,.276,.02,.046,TAIL)
        box(A,0,yy-.251,ht+.101,.057,.011,.048,.481)
    elif extra=='cap':
        cap(rear-.02,.657 if step else .816,(.839,.325,.032) if step else (.766,.721,.66))
    elif extra=='rail':
        spline(P,[(-.121,rear-.079,h),(-.139,rear-.204,h+.271),(0,rear-.228,h+.279),(.139,rear-.204,h+.271),(.121,rear-.079,h)],.018,INK,6)
        orb(K,0,rear-.183,h+.26,.151,.048,.074,.829)
    if tilt:
        y.geo.v=[(x*cos(tilt)+z*sin(tilt),dy,z*cos(tilt)-x*sin(tilt)) for x,dy,z in y.geo.v]
    return finish('SM_YC_'+name)
