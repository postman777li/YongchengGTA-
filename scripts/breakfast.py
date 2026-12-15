"""Steam, breakfast cookware and paper parcels, modelled for the Huaihai stalls.
W15, approximately 00:21, informs the pan, the colour of the dough and the tray.
Shop, folding patterns, sign and packages are otherwise original designs.
"""
from sculpt import *
from props import sign
S=(1.,0.)
W=(7.,0.)
def bun(m,px,pz,y,rng,done=False,mini=1.):
    rad=rng.uniform(.048,.056)*mini
    h=rng.uniform(.058,.076)*mini
    off0=rng.random()*2.*pi
    n=18 if mini>.85 else 12
    waves=6 if mini>.85 else 5
    flour=rng.choice(('ead9af','f7e8c5','f0dfbf','f1deba','f6e7ca','f4e6d2'))
    golden=rng.choice(('e5b465','e6b15f','cd883f','d3924c'))
    def hue(i,j):
        if i==0:return 'cc873e' if done else 'd79f5a'
        if i==1:return golden if done else 'e6c18a'
        if i==2 and done:return 'e8c580'
        return tint(flour,.89 if j%3==0 and i>=3 else 1.)
    def shape(p,t,i):
        if i<2:return p
        a=(i-2)/4.
        dim=1.+(.03+a*.139)*sin(t*waves+a*1.349+off0)
        x,hy,z=p
        return px+(x-px)*dim,hy+.005*a*cos(t*waves+a+off0),pz+(z-pz)*dim
    profile(m,[(y+h*t,rad*s,rad*s*.953,pz,px) for t,s in [(0.,.78),(.085,.94),(.23,.997),(.53,1.03),(.838,.889),(.982,.489),(1.,.157)]],
            hue,n=n,k=.83,deform=shape,soft=True)
    if rng.random()>.416:
        m.sphere((px+.013,y+h*.961,pz+.008),.007,.004,.004,'557132',sides=4,rings=3)
def tray(m):
    # Worktop to the right of the flat griddle, folded rim, prepared dough.
    m.box((.581,1.001,.0),.825,.048,.99,'9a693f',W)
    m.box((.566,1.03,-.115),.641,.017,.626,'9c9d91',S)
    m.box((.564,1.043,-.115),.582,.015,.592,'c8c6b7',S)
    for sg in (-1.,1.):
        m.box((.57,1.066,-.115+sg*.302),.654,.072,.018,'ccccbe',S)
        m.box((.566+sg*.313,1.066,-.115),.017,.072,.609,'b6b8ae',S)
    rng=random.Random(441)
    for x in range(5):
        for z in range(5):
            if x+z>6:continue
            bun(m,.342+x*.109,-.34+.112*z,1.052,rng,x==2,.823)
    for k in range(5):
        m.pole(.331,.355,1.026+k*.021,.034,.091,'e0d5c2',sides=12,r2=.102)
        ring(m,(.331,1.061+k*.021,.355),UP,.104,.004,'6b827e',sides=16,slices=4)
    # A spare round lid rests upright against the rear bar.
    m.beam((.524,1.414,-.586),(.524,1.464,-.491),.401,'9fa297',S,30,.149)
    ring(m,(.524,1.414,-.586),(.0,.46,.89),.406,.013,'b6b7ac',S,32,6)
    m.beam((.524,1.461,-.491),(.524,1.486,-.447),.066,'2c302d',S,14,.041)
    m.beam((.524,1.486,-.447),(.524,1.499,-.426),.049,'45352c',W,13,.058)
    m.box((.534,1.03,-.512),.655,.046,.036,'806349',W)
    # Paddle at the side of the board.
    m.beam((.924,1.039,-.132),(.924,1.039,.165),.019,'8c5a39',W,9)
    m.beam((.924,1.039,-.368),(.924,1.039,-.126),.026,'c19b6f',W,9)
    m.box((.924,1.043,.267),.076,.017,.19,'babfb4',S)
def assets(bake):
    c=bake.key('parcel')
    m=c[0]
    # Origin at the top of the handles. Weight hangs below a moving wrist.
    m.box((0.,-.221,.0),.161,.23,.238,'d8b078')
    for side in [-1.,1.]:
        m.box((side*.078,-.221,0.),.011,.23,.253,'f0cf99')
        m.box((side*.085,-.319,-.003),.008,.023,.242,'a54a2b')
        m.box((side*.085,-.135,-.003),.009,.012,.242,'b05033')
        m.box((.0,-.217,side*.119),.154,.221,.016,'ddb27b')
        m.box((.0,-.316,side*.129),.142,.018,.007,'ae542c')
        sign(c,233,side*.087,-.226,.0,.15,.067,.0,(side,.0))
        sign(c,233,.0,-.219,side*.131,.11,.046,.0,(.0,side))
        pts=[(side*.06,-.129,-.072),(side*.047,-.048,-.067),(side*.014,-.006,-.032),(side*.011,.0,.036),(side*.051,-.06,.076),(side*.062,-.129,.081)]
        tube(m,pts,.0051,'763b25',sides=6)
    m.box((.0,-.105,.0),.165,.018,.247,'e1c48e')
    m.box((.0,-.098,.0),.061,.012,.251,'ae422d')

