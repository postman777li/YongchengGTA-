"""Short-distance coach with paired folding doors and a separate axle rig."""
from vehicles import *
def assets(bake):
    shell=bake.key('shuttle_shell')
    m=shell[0]
    def block(x,y,z,w,h,l,c,tag=STEEL):
        m.box((x,y,z),w,h,l,c,tag,shade=True)
    # 6.35 m short coach, sculpted front and shoulder strip. The red
    # moulding and luggage roof are independent of the player's body paint.
    red='ac2d29'
    block(0,.891,-.042,2.122,.67,6.141,PAINT,SHINE)
    block(0,.452,0,1.59,.426,6.237,TRIM)
    block(0,.434,0,2.109,.404,2.531,PAINT,SHINE)
    block(0,1.844,-.137,2.079,1.322,5.883,TRIM)
    block(0,2.491,-.129,2.059,.162,5.901,red)
    block(0,2.588,-.168,1.966,.106,5.717,'ba3830')
    block(0,2.68,.73,1.646,.185,3.573,'b5302a')
    block(0,2.79,1.645,1.453,.106,1.442,'c64535')
    for j in range(6):block(0,2.847,1.107+j*.196,1.126,.022,.082,'4e3536')
    for j in range(8):block((j-3.5)*.157,2.686,2.522,.088,.094,.022,'4b272b')
    # Raked wraparound windscreen, straight centre and chamfered returns.
    rings=[(.237,3.022,.795),(.306,3.105,.867),(.627,3.152,.918),
           (.901,3.138,.933),(1.161,3.11,.943),(1.275,3.103,.951),
           (2.281,2.893,.926),(2.41,2.853,.898),(2.528,2.815,.824),(2.585,2.706,.805)]
    def row(i):
        y,z,w=rings[i]
        return [(-1.039,y,min(2.813,z-.052)),(-w,y,z-.052),(0,y,z),(w,y,z-.052),(1.039,y,min(2.813,z-.052))]
    for k in range(len(rings)-1):
        a,b=row(k),row(k+1)
        for j in range(4):
            tag,c=(SHINE,PAINT) if k<4 else ((STEEL,TRIM) if k in (4,6) else ((WINDOW,'203340') if k==5 else (STEEL,red)))
            n=unit(cross(vec(a[j],a[j+1]),vec(a[j],b[j])))
            m.quad(a[j],a[j+1],b[j+1],b[j],n,c,tag)
    for sd in (-1,1):
        x=1.039*sd
        block(0,.437,2.741*sd,2.086,.421,.687,PAINT,SHINE)
        block(x,1.057,-.081,.063,.038,6.046,red)
        block(x,1.139,-.081,.063,.014,6.045,'87302b')
        block(x,1.238,-.106,.062,.074,5.986,TRIM)
        for i in range(6):
            z=(i-2.5)*.957-.146
            block(x,1.852,z,.064,1.106,.903,'1f3341' if i%3 else '273e4a',WINDOW)
            block(x,2.209,z,.078,.032,.926,TRIM)
            if i in (0,2,3,4):
                block(x,.828,z-.463,.066,.693,.013,'8e7c66')
                block(x,.981,z,.071,.043,.166,'614f3f')
        block(x,1.822,-3.019,.088,1.298,.138,PAINT,SHINE)
        m.tri((x*1.033,1.287,-2.966),(x*1.033,1.636,-2.966),(x*1.033,1.287,-2.087),(sd,0,0),PAINT,SHINE)
        m.beam((x*1.037,1.601,-2.965),(x*1.037,1.259,-2.08),.021,red,STEEL,5)
        m.beam((x,1.191,3.014),(x*.952,2.424,2.786),.046,TRIM,STEEL,6)
        m.beam((x,1.41,2.86),(sd*1.226,1.605,3.011),.033,TRIM,STEEL,6)
        block(sd*1.222,1.737,3.016,.157,.315,.119,TRIM)
        block(sd*1.222,1.737,2.95,.133,.281,.026,'426478',WINDOW)
        for z in [-1.838,1.838]:
            for i in range(16):
                a=i*pi/16;b=(i+1)*pi/16
                m.beam((x,.394+.456*sin(a),z+.456*cos(a)),(x,.394+.456*sin(b),z+.456*cos(b)),.025,TRIM,STEEL,5)
        for z in (-2.544,-.32,2.611):block(sd*1.078,.545,z,.018,.056,.166,'d6882c',HEAD)
        block(sd*.794,.628,3.109,.352,.182,.056,'3d4547')
        for offs in (.699,.836):m.beam((sd*offs,.634,3.142),(sd*offs,.634,3.16),.07,'e9f6ff',HEAD,10)
        block(sd*.933,.618,3.134,.049,.147,.028,'eba247',HEAD)
        block(sd*.814,.388,3.111,.25,.099,.04,TRIM)
        block(sd*.899,.388,3.133,.054,.073,.017,'f7efca',HEAD)
        block(sd*.904,.843,-3.12,.123,.561,.065,'de3531',TAIL)
        block(sd*.904,.89,-3.155,.101,.071,.023,'ffd897',HEAD)
        block(.0,.388,sd*3.12,.447,.147,.044,'bf8634')
        sign(shell,253,0.,.388,sd*3.151,.417,.125,.0,(0.,sd))
        m.beam((sd*.491,.484,3.159),(sd*.585,.762,3.149),.018,CHROME,STEEL,5)
        m.beam((sd*.817,1.249,3.097),(sd*.195,1.398,3.091),.017,TRIM,STEEL,5)
    block(0.,.615,3.143,1.047,.268,.024,TRIM)
    for i in range(5):block(0,.501+i*.059,3.164,1.+i*.047,.021,.018,'c1c5c1')
    m.beam((.0,.615,3.169),(.0,.615,3.191),.075,CHROME,STEEL,14)
    block(0.,2.18,2.937,1.622,.249,.032,'245693')
    sign(shell,185,.0,2.174,2.959,1.59,.235,.31)
    block(.0,1.878,-3.083,1.869,1.061,.061,'243845',WINDOW)
    block(.0,2.429,-3.107,.637,.057,.046,'bf302e',TAIL)
    block(.0,1.14,-3.124,1.883,.037,.03,red)
    block(.0,.472,-3.14,2.112,.111,.097,'71665f')
    for zi in [2.551]:
        block(-1.074,1.311,zi,.058,2.179,.722,TRIM)
        for k in [-1,1]:block(-1.109,1.65,zi+k*.167,.028,1.339,.287,'2e4352',WINDOW)
        block(-1.113,.481,zi,.022,.062,.68,'e0c062')
    axle=bake.key('shuttle_axle')
    tire=Cell()
    wheel(tire,.397,.237,.119,True)
    for sd in (-1.,1.):shift_mesh(axle[0],tire[0],(sd*.941,.0,.0))
    fixed=bake.key('shuttle')
    for layer,v in shell.ms.items():
        if len(v.ix):shift_mesh(fixed[layer],v)
    for z in [-1.838,1.838]:shift_mesh(fixed[0],axle[0],(0,.397,z))
