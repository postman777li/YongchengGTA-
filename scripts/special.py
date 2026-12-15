"""Original modules for the two main building families and public spaces.

All entrances are ornamental exterior skins. No names, street numbers or
invented private rooms are copied from residents. Coordinates face +Z, in m.
"""
from mesh import *
from props import sign
from sculpt import ring,tube,patch
METAL=(1.,0.)
GLASS=(2.,0.)
MAT=(0.,0.)
PAINT=(12.,0.)
EMBER=(3.,1.38)
TIMBER=(7.,0.)
STONE=(18.,0.)
TILE=(19.,0.)
GRILLE=(6.,15.)
HUE=(16.,0.)
IRON='3b4242'
SNOW='d8d5c8'
SLATE='606768'
BRASS='bb9359'
CLAY='803931'
OAK='a36d42'
NIGHT='263237'
def oblong(m,x,y,z,w,h,l,color,code=MAT):
    m.box((x,y,z),w,h,l,color,code)
def panel(m,x,y,z,w,h,color,code=MAT):
    m.face((x,z),(0.,1.),w,y-h*.5,h,color,code)
def lintel(m,w,h,y,z,d,c,tag=STONE):
    m.box((.0,y,z),w,h,d,c,tag,shade=True)
def plaque(m,x,y,z):
    panel(m,x,y,z,.292,.165,'e0e2e0',METAL)
    panel(m,x,y,z+.003,.281,.151,'1a496a')
    for j in range(4):
        panel(m,x+(j-1.5)*.047,y+.035,z+.006,.036,.023,'ddd9c0')
    for j in range(2):
        panel(m,x+(j-.5)*.05,y-.02,z+.006,.024,.043,'eee9d9')
def court(bake,which):
    """Older double-leaf gates. A separate accent tint varies the steel doors."""
    c=bake.key('court'+str(which));m=c[0]
    stone=['a8a79f','c6bbab','b3b4b1'][which]
    door=PAINT
    oblong(m,0,1.292,.035,2.49,2.836,.139,stone,STONE)
    panel(m,0,1.269,.108,2.131,2.56,'38342b')
    oblong(m,0,.003,.173,2.37,.189,.382,'969382',STONE)
    for s in (-1.,1.):
        oblong(m,s*1.146,1.305,.184,.221,2.73,.34,stone,TILE if which==2 else STONE)
        oblong(m,s*1.146,.144,.197,.256,.448,.395,'6a6d69',STONE)
        oblong(m,s*1.012,1.261,.167,.073,2.532,.117,NIGHT,METAL)
        oblong(m,s*.483,1.15,.15,.947,2.136,.070,'f8f4ee',door)
        oblong(m,s*.484,.234,.189,.915,.154,.016,'b0a7a1',door)
        oblong(m,s*.484,2.327,.154,.925,.225,.082,'304145',GLASS)
        oblong(m,s*.468,2.188,.212,.954,.092,.114,'e3dbd3',door)
        for j in (-1,0,1):
            oblong(m,s*.478+j*.233,2.347,.204,.031,.211,.038,'d3d2c7',door)
        if which==1:
            for k in range(4):
                x=s*(.132+k*.232)
                oblong(m,x,1.223,.192,.128,1.762,.025,'bac1c3',door)
            for y in (.484,1.973):
                oblong(m,s*.486,y,.216,.926,.063,.055,'c9c0b6',door)
        else:
            for y in (.751,1.644):
                oblong(m,s*.489,y,.19,.759,.761,.024,'bdb6ab',door)
                panel(m,s*.489,y,.205,.685,.693,'e8ddd2',door)
                if which==0:
                    x=s*.489;z=.21;r=.251
                    m.quad((x-r,y,z),(x,y-r,z),(x+r,y,z),(x,y+r,z),(.0,.0,1.),'af2a1a')
                    panel(m,x,y,.213,.113,.121,'deb460',METAL)
        oblong(m,s*.088,1.142,.219,.084,.246,.04,BRASS if which==0 else IRON,METAL)
        m.beam((s*.093,1.195,.265),(s*.093,1.053,.265),.014,'d7ba77' if which==0 else 'a1a4a2',METAL,6)
        if which==0:
            panel(m,s*1.155,1.441,.358,.156,1.866,'a72016')
            for j in range(7):panel(m,s*1.155,2.232-j*.247,.364,.083,.098,'e4ae5b')
    lintel(m,2.596,.207,2.586,.179,.347,stone)
    if which==0:
        lintel(m,2.747,.145,2.781,.256,.563,'777672')
        for k in range(17):
            x=(k-8)*.156
            m.beam((x,2.927,-.031),(x,2.778,.653),.054,'606266',MAT,7)
        lintel(m,2.64,.087,2.935,.022,.177,SLATE)
        panel(m,.0,2.588,.362,.672,.147,'bd2918')
    elif which==1:
        # Light steel and polycarbonate canopy. Positive face points outward.
        lintel(m,2.678,.092,2.789,.383,.876,'597573',METAL)
        lintel(m,2.71,.103,2.761,.826,.066,IRON,METAL)
        for x in (-1.138,1.138):
            m.beam((x,2.37,.294),(x,2.727,.764),.027,'58817a',METAL,6)
    else:
        lintel(m,2.718,.173,2.76,.256,.604,'858781')
        lintel(m,2.767,.045,2.851,.263,.643,'d1cbc0')
    plaque(m,.775,2.575,.359)
def lobby(bake,kind):
    c=bake.key('lobby'+str(kind));m=c[0]
    dark='2a393d' if kind==0 else '463f39'
    pale='cac8bc' if kind==0 else 'c3b8a6'
    oblong(m,0,1.377,.004,3.18,3.1,.181,pale,STONE)
    oblong(m,.0,1.444,.106,2.763,2.91,.051,'152731',GLASS)
    oblong(m,.0,.026,.202,3.1,.202,.471,'8a8b85',STONE)
    for s in (-1.,1.):
        oblong(m,s*1.437,1.44,.211,.305,3.134,.421,dark,STONE)
        oblong(m,s*1.455,1.642,.426,.084,2.621,.038,'e4e0d4',METAL)
        panel(m,s*1.453,1.631,.451,.039,2.536,'f3cf8a',(3.,1.17))
        oblong(m,s*.963,1.35,.168,.066,2.527,.108,SLATE,METAL)
        oblong(m,s*.041,1.35,.167,.064,2.514,.107,dark,METAL)
        oblong(m,s*.481,1.027,.168,.896,.105,.112,dark,METAL)
        oblong(m,s*.481,.247,.168,.903,.181,.108,SLATE,METAL)
        oblong(m,s*.151,1.26,.281,.028,.817,.057,BRASS if kind==1 else SNOW,METAL)
        oblong(m,s*.151,1.281,.217,.028,.042,.153,BRASS if kind==1 else SNOW,METAL)
        if kind==1:
            for y in (.712,1.849,2.491):
                panel(m,s*1.433,y,.453,.339,.03,IRON)
    lintel(m,2.72,.067,2.522,.174,.124,dark,METAL)
    plaque(m,.0,2.689,.224)
    oblong(m,-1.143,1.502,.218,.168,.362,.116,'424944',METAL)
    panel(m,-1.143,1.587,.28,.138,.079,'70afad',(3.,.44))
    lintel(m,3.48,.119,2.993,.621,1.436,pale)
    lintel(m,3.532,.063,3.07,.65,1.422,dark,METAL)
    lintel(m,2.667,.032,2.919,1.081,.088,'ffe7ba',(3.,1.731))
    if kind==1:
        lintel(m,3.53,.194,3.204,.643,1.426,'8a7c69',STONE)
        lintel(m,3.58,.063,3.302,.639,1.461,'b1a58c',STONE)
def roof(bake):
    # Slanted 3-module solar rack. Separate from the older evacuated-tube heaters.
    c=bake.key('pv_set');m=c[0]
    for x in (-1.28,.0,1.28):
        for z,h in [(-.71,1.004),(.71,.265)]:
            oblong(m,x,h*.48,z,.058,h,.072,'93988f',METAL)
            oblong(m,x,.064,z,.217,.144,.322,'a0a098',STONE)
        m.beam((x,.199,.86),(x,1.094,-.86),.054,'9a9a92',METAL,4)
    for i in [-1,0,1]:
        x=i*1.076
        m.face((x,.90),(.0,1.),1.079,.191,.935,'9ba7a5',METAL,incline=-1.8)
        m.face((x+.001,.876),(.0,1.),1.023,.213,.907,'263d57',(2.,.3),incline=-1.747)
        for j in range(1,4):
            y=.213+j*.227
            z=.876-j*.43675
            oblong(m,x,y+.008,z,1.015,.012,.014,'637a89',METAL)
        m.beam((x,.219,.878),(x,1.118,-.869),.008,'80929b',METAL,4)
    c=bake.key('concrete_post');m=c[0]
    m.pole(0.,0.,-.22,9.014,.166,'8c8f8d',STONE,10,.089)
    for y in [.61,1.932,2.16,3.97,5.733,8.27,8.52]:
        m.pole(0.,0.,y,.069,.182-.0089*y,'545c5e',METAL,9)
    for y,s,k in [(8.44,1.,5),(5.779,.58,3)]:
        oblong(m,0.,y,.0,s*2.22,.089,.111,'605e57',METAL)
        for j in range(k):
            x=(j-(k-1)*.5)*.46
            m.pole(x,.0,y+.041,.196,.037,'4e5756',METAL,5)
            for dh in (.115,.166,.21):m.pole(x,.0,y+dh,.039,.066,'c1d2c5',MAT,6)
        for j in (-1,1):
            m.beam((.0,y-.689,.0),(j*.732*s,y,.0),.021,'575c59',METAL,5)
    oblong(m,0.,2.787,.221,.414,.586,.221,'a4a39a',METAL)
    panel(m,.0,2.805,.337,.351,.474,'b7b7b2',MAT)
    panel(m,0.,2.836,.342,.185,.115,'b07b2d',MAT)
    for x in (-.095,.011,.096):
        oblong(m,x,4.298,.119,.024,2.486,.021,'343d40')
    m.pole(.0,.0,.23,.779,.168,'c8a043',MAT,8)
    for y in (.259,.54,.832):m.pole(0.,0.,y,.125,.171,'343937',MAT,8)
    c=bake.key('roofvent');m=c[0]
    oblong(m,0.,.44,0.,.752,.88,.703,'acada8',STONE)
    oblong(m,0.,.947,0.,.655,.21,.63,'525a56',GRILLE)
    oblong(m,0.,1.087,0.,.892,.1,.867,'969792')
    c=bake.key('turbine');m=c[0]
    m.pole(.0,.0,.0,.263,.193,'55595c',METAL,9)
    m.pole(.0,.0,.26,.346,.298,'8d9088',METAL,9,.234)
    m.pole(.0,.0,.605,.086,.268,'b5babc',METAL,9,.042)
    for t in angles(9):
        m.beam((cos(t)*.31,.261,sin(t)*.31),(cos(t+.34)*.234,.612,sin(t+.34)*.234),.018,'a7a9a7',METAL,4)
    c=bake.key('aerial');m=c[0]
    m.pole(.0,.0,.0,3.757,.026,'767570',METAL,6)
    m.pole(.0,.0,.0,.23,.217,'989181',STONE,7)
    m.beam((-.94,3.613,.0),(.943,3.613,.0),.021,'736f64',METAL,4)
    for j in range(7):
        x=-.796+j*.254;d=.48-j*.033
        oblong(m,x,3.65,0.,.032,.035,2*d,'b2b2a9',METAL)
    c=bake.key('roofhut');m=c[0]
    oblong(m,0.,1.056,.0,2.617,2.135,2.496,'e3dac8',HUE)
    oblong(m,0.,2.19,.0,2.711,.162,2.689,'6d7167',STONE)
    panel(m,-.336,.94,1.252,.872,1.84,'516057',METAL)
    panel(m,.641,1.377,1.252,.486,.562,'3a535f',GLASS)
    panel(m,.641,1.371,1.258,.031,.58,'7b8586')
    oblong(m,.594,2.45,-.431,.421,.476,.461,'838481',GRILLE)
def details(bake):
    c=bake.key('windowsill');m=c[0]
    oblong(m,.0,.0,.069,2.01,.071,.217,'d6d1c6',STONE)
    oblong(m,.0,-.043,.047,1.974,.047,.158,'8b8a80')
    c=bake.key('raincap');m=c[0]
    oblong(m,.0,-.028,.272,2.343,.062,.614,'dad9cf',PAINT)
    oblong(m,.0,-.099,.581,2.37,.125,.059,'b6b5b3',PAINT)
    for x in (-.965,.965):
        m.beam((x,-.436,.006),(x,-.047,.496),.019,IRON,METAL,4)
    c=bake.key('entryboard');m=c[0]
    oblong(m,.0,.0,.089,.78,1.113,.144,'496863',METAL)
    for s in [-1,1]:
        panel(m,s*.18,.0,.167,.328,1.028,'c0bbad')
        for j in range(5):
            panel(m,s*.18,.42-j*.205,.179,.087,.033,'454748')
            panel(m,s*.18,.35-j*.205,.177,.303,.008,'66605b')
    c=bake.key('porchgreen');m=c[0]
    # Glazed urn, twigs and hanging leaves.
    m.pole(.0,.0,.0,.347,.156,'b2633d',MAT,9,.216)
    m.pole(.0,.0,.315,.085,.234,'893d25',MAT,9)
    m.pole(.0,.0,.397,.011,.208,'564c42',MAT,9)
    for i,t in enumerate(angles(6)):
        y=.705+(i%3)*.098
        x,z=.187*cos(t),.187*sin(t)
        m.beam((.0,.365,.0),(x,y,z),.013,'585938',MAT,4)
        for j in range(3):
            u=t+j*2.04;d=(cos(u),sin(u))
            a=(x,y-.081+.061*j,z);b=add(a,(.196*d[0],.108,.196*d[1]))
            h=mix(a,b,.47);r=(d[1]*.075,.037,-d[0]*.075)
            m.quad(a,add(h,r),b,add(h,scale(r,-1.)),unit((-d[0]*.46,1.,-d[1]*.46)),['4f7542','779040','788747'][j])
    c=bake.key('toolbox');m=c[0]
    for j in range(2):
        oblong(m,(j-.5)*.402,.55,.012,.385,1.081,.47,'7c9289',METAL)
        panel(m,(j-.5)*.402,.816,.25,.319,.386,'4b5b58',(6.,8.))
        panel(m,(j-.5)*.402,.376,.25,.254,.144,'bdc0b1')
    oblong(m,0,1.11,0.,.839,.077,.549,'5c7971',METAL)
def assets(bake):
    for i in range(3):court(bake,i)
    for i in range(2):lobby(bake,i)
    roof(bake);details(bake)

