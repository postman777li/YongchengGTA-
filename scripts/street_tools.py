"""A street kit in metric local space. Authored for the two sample streets.
+Z points out into the street. Assets are scattered as render instances.
Units in metres. All shop names on the graphic sheets are fictional."""
from mesh import *
from sculpt import *
from props import sign
from posters import print_on
import breakfast
from math import radians
METAL=(1.,0.)
GLASS=(2.,0.)
WOOD=(7.,0.)
FABRIC=(8.,0.)
FLAME=(3.,1.32)
GOLD='bf8c54'
ZINC='969a97'
STEEL='c7c6be'
RIM='434648'
VINYL='3d4440'
PINE='91653f'
BRASS='ca9b5c'
def front(bake):
    rng=random.Random(3943)
    # Awnings: materials have independent bright scallops, and actual folding bracket linkages.
    for num in range(4):
        c=bake.key('canopy'+str(num));m=c[0]
        w=(4.6,4.60,4.60,4.60)[num]
        deep=(1.37,1.61,1.16,1.29)[num]
        n=[12,9,12,11][num];s=w/n
        color=['ab3325','306350','a57442','4c6477'][num]
        cord='ecdda9'
        m.box((0,.01,.094),w+.04,.138,.172,'e3d8bb',METAL)
        for j in (-1,1):
            x=j*(w/2-.11)
            tube(m,[(x,-.492,.05),(x,-.22,deep*.56),(x,-.46,deep-.12)],.025,'c9c9bb',METAL,5)
            m.beam((x,-.763,.08),(x,-.46,deep-.08),.016,'9c9d94',METAL,5)
            m.box((x,-.32,.091),.062,.87,.075,'82857f',METAL)
        m.box((0,-.48,deep-.052),w+.015,.066,.077,'c4c9bb',METAL)
        for j in range(n):
            x=-w/2+s*j
            clr=cord if num in (0,1,3) and j%2==1 else tint(color,rng.uniform(.93,1.055))
            for k in range(3):
                u=k/3;t=(k+1)/3
                a,b=.107+u*(deep-.107),.107+t*(deep-.107)
                ya,yb=.04-.494*u-.050*sin(pi*u),.04-.494*t-.05*sin(pi*t)
                n0=unit((0.,b-a,ya-yb))
                m.quad((x,ya,a),(x+s,ya,a),(x+s,yb,b),(x,yb,b),n0,clr,FABRIC)
                m.quad((x,ya-.016,a),(x+s,ya-.016,a),(x+s,yb-.016,b),(x,yb-.016,b),scale(n0,-1),tint(clr,.76),FABRIC)
            for a in range(3):
                u=a/3;v=(a+1)/3
                ya=-.600-.073*math.sin(u*pi);yb=-.600-.073*math.sin(v*pi)
                pts=[(x+s*u,ya,deep),(x+s*v,yb,deep),(x+s*v,-.454,deep),(x+s*u,-.454,deep)]
                for side in [1,-1]:m.quad(*pts,(0,0,side),clr,FABRIC)
                m.beam(pts[0],pts[1],.006,cord,FABRIC,4)
    c=bake.key("security");m=c[0]
    for x in (-.927,.927):
        m.box((x,.0,.097),.027,1.87,.186,'727870',METAL)
    for y in (-.931,-.406,.0,.423,.93):
        m.box((0.,y,.171),1.874,.025,.029,'b8bbb1',METAL)
    for j in range(14):
        x=-.872+j*.134
        m.box((x,.0,.168),.015,1.871,.019,'a2a49a',METAL)
    for i in range(7):
        x=-.806+i*.267
        m.beam((x-.11,-.34,.174),(x+.11,-.092,.174),.006,'bbbcb7',METAL,4)
        m.beam((x+.11,-.34,.174),(x-.11,-.092,.174),.006,'bbbcb7',METAL,4)
    c=bake.key('shop_wires');m=c[0]
    for j in range(5):
        h=rng.uniform(.015,.26)
        tube(m,[(-2.5+5.*i/6,.042*j-.035-h*sin(i*pi/6),.035+.012*j) for i in range(7)],.032 if j==0 else (.017 if j==1 else .009),'3b3830' if j%2 else '25272a',sides=4)
    m.box((-2.449,.04,.05),.122,.35,.157,'655e54')
    m.box((-2.421,.13,.144),.159,.164,.043,'aaa496')
    c=bake.key('water_meter');m=c[0]
    m.box((.0,1.55,.078),.52,.51,.171,'bbbcb4')
    for x in (-.114,.114):
        m.box((x,1.56,.167),.185,.293,.025,'3c4143')
        m.box((x,1.63,.191),.147,.105,.045,'878b83',GLASS)
        m.box((x,1.475,.195),.139,.063,.049,'e1d5ac')
        m.box((x,2.66,.066),.04,1.97,.051,'989789')
        m.beam((x,1.33,.069),(x,.11,.067),.029,'a19f8a',sides=5)
    m.box((0.,1.89,.08),.64,.064,.243,'81867e',METAL)
    m.box((.181,1.178,.068),.15,.224,.113,'8d915e')
    c=bake.key('clothesline');m=c[0]
    m.box((0.,.0,.542),2.26,.029,.029,ZINC,METAL)
    for x in (-1.046,1.046):m.box((x,0,.254),.04,.066,.577,ZINC,METAL)
    for j,col in enumerate(['aa9175','66818c','e0dcd0','b49089']):
        x=(j-1.5)*.51
        for k in [-1,1]:m.beam((x,-.034,.547),(x+.208*k,-.168,.545),.009,ZINC,sides=5)
        m.box((x,-.5,.548),.38,.677,.053,col,FABRIC)
        m.box((x,-.267,.55),.479,.225,.056,col,FABRIC)
    c=bake.key('solar');m=c[0]
    m.beam((-1.,1.41,0),(1.,1.41,0),.238,'d1d1ca',METAL,12)
    for x in [-1.,1.]:
        m.beam((x,1.41,0.),(x*1.05,1.41,0.),.23,'3f6090',METAL,10)
        m.beam((x*.911,.0,-.21),(x*.911,1.39,.0),.039,RIM,METAL,5)
        m.beam((x*.911,.0,1.226),(x*.911,1.39,.0),.038,RIM,METAL,5)
    for j in range(15):
        x=(j-7)*.119
        m.beam((x,.164,1.23),(x,1.392,.0),.047,'1b3354',GLASS,7)
    m.box((0,.133,1.218),1.956,.183,.141,ZINC,METAL)
    c=bake.key('door_lamp');m=c[0]
    m.box((0.,.13,.153),.055,.069,.335,RIM,METAL)
    m.box((0.,.0,.27),.34,.24,.094,RIM,METAL)
    m.box((0.,.0,.321),.301,.206,.035,'ffdc9d',FLAME)
    c=bake.key('lantern');m=c[0]
    def colour(i,j):return 'ffe7ae' if i in [0,7] else ('dd3c1f' if j%2 else 'b71f19')
    profile(m,[(-.316,.121,.121),(-.301,.137,.137),(-.261,.214,.214),(-.16,.282,.282),(0,.319,.319),(.16,.282,.282),(.261,.214,.214),(.30,.132,.132),(.317,.129,.129)],colour,(3.,.99),20,1.)
    for y in [-.323,.289]:m.pole(0.,0.,y,.042,.137,'e2af5a',METAL,12)
    m.pole(0.,0.,-.409,.11,.04,'f1ae57',METAL,8)
    m.pole(0.,0.,-.62,.23,.028,'c73622',FABRIC,7,.042)
    m.pole(0.,0.,.33,.21,.009,'423730',sides=5)
    for angle in angles(10):
        tube(m,[(r*cos(angle),yy,r*sin(angle)) for r,yy in [(.136,-.29),(.287,-.164),(.323,.0),(.287,.164),(.136,.29)]],.005,'832624',sides=4)
    c=bake.key('street_post');m=c[0]
    m.pole(0.,0.,-.13,7.76,.14,'948e82',sides=9,r2=.095)
    for j in range(4):m.pole(0.,0.,.03+j*.209,.104,.144,'bb8733' if j%2 else '282c2a',sides=9)
    for y in (6.1,6.93,7.49):
        m.box((0.,y,.0),1.58,.076,.107,'574d40',METAL)
        for x in (-.641,-.29,.29,.641):
            m.pole(x,0.,y,.192,.049,'6d796f',sides=6)
            m.pole(x,0.,y+.056,.082,.079,'cac8ba',sides=7)
    m.box((.0,3.32,.213),.485,.618,.242,'aaafa4',METAL)
    m.box((0.,3.334,.347),.45,.583,.047,'afb6b0',METAL)
    m.box((.0,3.31,.375),.287,.128,.033,'ba773b')
    for j in range(3):ring(m,(0.,5.83-.09*j,.228),(0.,0.,1.),.235,.032,'262722',sides=14,slices=4)

def sidewalk(bake):
    c=bake.key('ceramic');m=c[0]
    m.pole(0,0,.0,.48,.175,'a2593e',sides=12,r2=.255)
    m.pole(0,0,.399,.073,.274,'b16a4d',sides=12)
    m.pole(0,0,.465,.021,.234,'584236',sides=12)
    rng=random.Random(932)
    for j in range(25):
        a=j*2.4;d=(cos(a),sin(a));h=rng.uniform(.666,1.21);r=rng.uniform(.2,.409)
        size=.074 if j%3 else .11;mid=(d[0]*r*.53,h,d[1]*r*.53)
        p=(d[0]*.123,.46,d[1]*.123)
        q=(d[0]*r,h-.146,d[1]*r)
        p1=(mid[0]+size*d[1],h-.058,mid[2]-size*d[0]);p2=(mid[0]-size*d[1],h-.058,mid[2]+size*d[0])
        col=rng.choice(('335025','5e7630','6e8e3c','50782b','719346'))
        for b in (p1,p2):
            for n in [unit((d[0],.53,d[1])),unit((-d[0],-.53,-d[1]))]:
                m.tri(p,b,mid,n,col);m.tri(b,q,mid,n,col)
    c=bake.key('fold_card');m=c[0]
    for sign0 in (-1,1):
        for x in (-.317,.317):
            m.beam((x,.0,.275*sign0),(x,1.18,.0),.031,'866644',WOOD,5)
        m.face((.0,.235*sign0),(.0,float(sign0)),.614,.21,.934,'564235',incline=-.216)
    m.box((0.,1.187,0),.714,.064,.077,'6a5035',WOOD)
    c=bake.key('stool');m=c[0]
    profile(m,[(.403,.162,.162),(.411,.175,.175),(.46,.176,.176),(.47,.163,.163)],'fff',n=12,k=.28)
    for a in (-1,1):
        for b in (-1,1):
            m.beam((a*.155,.009,b*.155),(a*.122,.423,b*.122),.028,'e4dfdd',sides=5,r2=.045)
        for y in [.147,.325]:
            m.box((0,y,a*.148),.285,.041,.029,'eee')
            m.box((a*.148,y,0),.029,.041,.285,'eee')
    c=bake.key('tea_table');m=c[0]
    m.pole(0.,0.,.691,.059,.486,'a76a35',WOOD,16)
    for s in (-1,1):
        for t in (-1,1):m.beam((s*.27,0,t*.27),(s*.229,.706,t*.229),.026,RIM,METAL,5)
    for j in range(2):
        x=(j-.5)*.39
        radial(m,(x,.752,.117),UP,[(0.,.034),(.053,.077),(.054,.073),(.005,.04)],'d4cfb8',sides=12)
        m.pole(x,.117,.771,.018,.062,'9b6939',sides=11)
        for i in [-1,1]:m.beam((x+.12,.757,.214+i*.013),(x+.132,.758,-.046+i*.013),.005,'56311c',WOOD,5)
    m.pole(.013,-.193,.749,.18,.056,'9f3121',sides=10)
    m.pole(.013,-.193,.929,.018,.059,'d4c7a2',sides=11)
    c=bake.key('basket');m=c[0]
    m.box((.0,.026,.0),.662,.04,.442,'e7e9db')
    for s in (-1,1):
        for y in (.08,.159,.238):
            m.box((0,y,.21*s),.674,.059,.031,'fff')
            m.box((s*.317,y,.0),.035,.058,.416,'fff')
        for j in [-1,0,1]:m.box((j*.284,.144,.21*s),.034,.264,.051,'ededdb')
    c=bake.key('dustpan');m=c[0]
    m.beam((.0,.12,.271),(.12,1.46,.0),.021,PINE,WOOD,7)
    m.box((.011,.136,.258),.31,.254,.128,'988058',FABRIC)
    m.box((.012,.011,.303),.334,.019,.224,'567177')
    c=bake.key('orange_cone');m=c[0]
    m.box((.0,.029,.0),.414,.058,.412,'484848')
    for j in range(5):m.pole(0.,0.,.058+j*.115,.116,.181-j*.029,'e58130' if j%2==0 else 'f8ecde',sides=10,r2=.152-j*.029)
    c=bake.key('rackcloth');m=c[0]
    for x in (-.706,.706):
        m.box((x,.04,.0),.051,.066,.72,STEEL,METAL)
        m.pole(x,.0,.02,1.65,.021,STEEL,METAL,6)
    m.beam((-.74,1.665,.0),(.74,1.665,.0),.021,STEEL,METAL,6)
    for i in range(9):
        x=-.612+i*.151
        clr=rng.choice(('345972','915550','6e7565','8d969a','c7a572','decbad','294b46'))
        for j in (-1,1):m.beam((x,1.661,.0),(x,1.48,j*.212),.009,STEEL,METAL,4)
        m.box((x,1.05,0.),.086,rng.uniform(.83,1.16),.401,clr,FABRIC)
        m.box((x,1.37,0.),.10,.214,.554,clr,FABRIC)
    c=bake.key('cooler');m=c[0]
    m.box((0.,.43,0.),1.14,.867,.686,'e6ddc7')
    m.box((0.,.18,.345),.848,.226,.021,'8b958f',(6.,14.))
    m.box((0.,.625,.348),1.13,.3,.023,'674331')
    sign(c,117,0.,.618,.364,1.092,.267,0)
    m.box((0.,.871,0.),1.168,.063,.702,'6a7977',METAL)
    for x in [-.273,.273]:
        m.box((x,.907,.0),.524,.018,.657,'203943',GLASS)
        m.box((x,.932,.257),.176,.046,.028,STEEL,METAL)
    c=bake.key('awning_table');m=c[0]
    for x in [-.67,.67]:
        for z in (-.286,.286):m.beam((x,.01,z),(x,.76,-z),.025,RIM,METAL,5)
    m.box((0,.789,.0),1.526,.08,.714,'95623d',WOOD)
    m.box((.0,.431,.303),1.55,.696,.026,'8e342a',FABRIC)
    sign(c,214,.0,.498,.322,1.34,.412,0)
def assets(bake):
    front(bake);sidewalk(bake)
    goods(bake);market(bake);waterfront(bake)

def goods(bake):
    rng=random.Random(5921)
    rnd=rng.uniform
    inks=('a13727','d79b49','348682','ebdaae','82a98a','2778a7','a73855','c8ab7f','b7782f','e2d5a8')
    for j,name in enumerate(['rackbooks','rackjars','rackbags','rackbread','rackflowers']):
        c=bake.key(name);m=c[0]
        # Shelf top is 1.92m high. Product silhouettes are independent mesh components.
        timber='85512e' if j in (0,3) else '856d52' if j in (2,4) else '797467'
        m.box((.0,1.02,-.197),1.498,1.812,.051,'554b40',WOOD)
        for v in (-.76,.76):m.box((v,1.,.0),.051,1.971,.446,timber,WOOD)
        for k in range(5):
            y=.137+k*.445
            m.box((.0,y,.0),1.521,.044,.45,timber,WOOD)
            m.box((.0,y+.006,.168),1.367,.022,.06,'ffce89',(3.,.74))
            if k==4:continue
            n=13 if j==0 else 9 if j==1 else 6 if j in (2,3) else 4
            for i in range(n):
                x=((i+.5)/n-.5)*1.414
                co=rng.choice(inks)
                if j==0:
                    h=rnd(.209,.356)
                    m.box((x,y+.02+h*.5,.031),rnd(.081,.11),h,.235,co,(21.,0.))
                    m.box((x,y+.02+h*.81,.151),.068,.026,.013,'e0d5bd')
                elif j==1:
                    h=rnd(.123,.203)
                    m.pole(x,.056,y+.019,h,.064,co,(21.,.0),7)
                    m.pole(x,.056,y+.022+h,.074,.066,'aea790',METAL,6,.028)
                    m.pole(x,.056,y+.094+h,.031,.028,'ba4025',sides=6)
                    m.box((x,y+.112,.118),.071,.062,.01,'f9edce')
                elif j==2:
                    h=rnd(.204,.309)
                    m.box((x,y+.02+h*.5,.052),.207,h,.209,co,(21.,0.))
                    print_on(c,rng.randrange(64,96),(x,y+.022+h*.5,.161),(0.,1.),.173,h*.82,.33)
                elif j==3:
                    m.sphere((x,y+.133,.021),.116,.104,.171,rng.choice(['dc9e50','cc904d','e2ac69']),sides=7,rings=4)
                    m.box((x,y+.08,.16),.215,.141,.03,'dbaf65',WOOD)
                else:
                    m.pole(x,.033,y+.021,.119,.066,'975c46',sides=6,r2=.10)
                    for z in range(4):
                        m.sphere((x+rnd(-.082,.082),y+rnd(.184,.278),rnd(-.052,.106)),.068,.095,.068,rng.choice(('55702f','808d50','7b9c43','456330')),sides=5,rings=3)
        if j in (1,2,3):m.box((.0,1.947,.245),1.56,.04,.065,'e9cf97',(3.,1.))
    c=bake.key('fruit');m=c[0]
    for x in (-.785,.785):
        for z in (-.291,.291):m.beam((x,.04,z),(x,.681,z-.121),.029,RIM,METAL,5)
    m.box((0.,.622,.0),1.791,.112,.91,'576d66')
    for j in range(3):
        x=(j-1)*.581
        m.box((x,.684,.0),.557,.144,.87,'c58345',WOOD)
        for a in [-1,1]:
            m.box((x+a*.268,.787,.0),.032,.101,.868,'e2ae6b',WOOD)
            m.box((x,.804,a*.42),.556,.115,.032,'deab75',WOOD)
        for k in range(15):
            r=rnd(.063,.087)
            m.sphere((x+(k%3-1)*.162+rnd(-.02,.02),.831+rnd(0,.026),(k//3-2)*.165+rnd(-.012,.012)),r,.083,r,tint(['b73822','e49622','9bb744'][j],rnd(.78,1.122)),sides=7,rings=4)
        for k in range(6):
            m.sphere((x+(k%2-.5)*.155,.933,(k//2-1)*.177),.079,.086,.079,tint(['ba2a21','ce8b21','a6b83c'][j],rnd(.92,1.106)),sides=7,rings=4)
    c=bake.key('register');m=c[0]
    m.box((.0,.467,.0),1.391,.916,.56,'71452c',WOOD)
    m.box((.0,.935,.0),1.482,.068,.634,'cdc4b5')
    m.box((.0,.83,.264),1.382,.018,.066,'ffcd8e',(3.,1.3))
    for x in [-.5,-.44,-.38,-.32,-.26,.26,.32,.38,.44,.50]:
        m.box((x,.445,.282),.025,.715,.038,'ac8047',WOOD)
    m.box((-.173,1.145,.0),.068,.334,.071,RIM,METAL)
    m.box((-.173,1.298,.0),.495,.319,.086,'292927')
    m.box((-.173,1.29,.044),.406,.239,.026,'85b0b3',(4.,.52))
    m.box((.338,1.093,.065),.205,.235,.203,'e4ddc6')
    m.box((.336,1.183,.18),.178,.022,.017,'292e30')
    c=bake.key('patisserie');m=c[0]
    m.box((.0,.398,.0),1.476,.768,.644,'876354',WOOD)
    for x in [-.716,.716]:
        for z in (-.303,.303):m.box((x,1.03,z),.038,.8,.046,STEEL,METAL)
    for j in range(3):
        y=.786+j*.316
        m.box((0.,y,.0),1.481,.044,.657,'a5a095',METAL)
        m.box((0.,y-.025,.253),1.396,.021,.026,'ffb761',(3.,1.31))
        if j==2:continue
        for k in range(6):
            x=(k-2.5)*.229
            m.pole(x,.04,y+.024,.103,.091,rng.choice(['9f5932','efe2bc','e4b978']),sides=9)
            m.pole(x,.04,y+.13,.016,.096,'f9eccb',sides=9)
            m.sphere((x,.04+y+.14,.047),.033,.042,.036,'b52d19',sides=6,rings=3)
    c[7].face((0.,.324),(0.,1.),1.431,.783,.647,'a5bfbd')
    c=bake.key('lamp_drop');m=c[0]
    m.pole(0,0,.0,.596,.009,'36312f',sides=5)
    m.pole(0,0,-.101,.105,.192,'b67c33',METAL,10,.057)
    m.sphere((0.,-.127,.0),.116,.099,.116,'ffd07b',(3.,1.68),10,5)
    c=bake.key('lounge_seat');m=c[0]
    m.box((0,.24,0),.586,.40,.566,'864a2f',WOOD)
    m.box((0,.486,.0),.605,.144,.627,'362c2a',FABRIC)
    m.box((0,.84,-.259),.619,.626,.123,'4b3128',FABRIC)
    for j in (-1,1):m.box((.306*j,.656,0.),.058,.316,.545,'393737')

def skillet(m,x,base,z):
    rng=random.Random(374)
    m.pole(x,z,base,.081,.43,'2c2725',METAL,28,.472)
    m.pole(x,z,base+.079,.022,.461,'976738',sides=28)
    ring(m,(x,base+.103,z),UP,.468,.015,'3c3a35',METAL,sides=26,slices=5)
    for j in (-1,1):
        tube(m,[(x+.418*j,base+.056,z-.07),(x+.555*j,base+.129,z-.07),(x+.555*j,base+.129,z+.07),(x+.418*j,base+.056,z+.07)],.016,'292724',METAL,6)
    # Dumplings in three full circles and a small gap for the spatula.
    for n,r in [(1,0.),(7,.124),(13,.241),(19,.374)]:
        for i in range(n):
            a=i*TAU/n+.412*(n%3)
            if r>.3 and 0.<a<.93:continue
            px=x+r*math.cos(a);pz=z+r*math.sin(a)
            breakfast.bun(m,px,pz,base+.101,rng,(i+2*n)%9==1)
    for j in range(137):
        a=j*2.37
        r=rng.uniform(.151,.449)
        p=(x+r*cos(a),base+.103,z+r*sin(a))
        m.sphere(p,.007,.003,.009,rng.choice(['ffe4aa','cc9941','ede0bf']),sides=4,rings=3)
    m.box((x+.267,base+.138,z+.247),.13,.012,.195,'8e9084',METAL)
    m.beam((x+.318,base+.137,z+.298),(x+.434,base+.455,z+.418),.019,'a49e89',METAL,7)
    m.beam((x+.391,base+.331,z+.37),(x+.451,base+.491,z+.439),.029,'634431',WOOD,7)

def market(bake):
    rng=random.Random(5294)
    for typ in range(3):
        c=bake.key(['griddle','syrup','noodle_cart'][typ])
        m=c[0]
        red=['a72d1c','33655c','b47922'][typ]
        dark=['682b1d','304641','6d3c24'][typ]
        # Rolling steel chassis, side handles and small wheels.
        m.box((0.,.526,0.),2.092,.738,1.04,red)
        m.box((0.,.203,.0),2.116,.108,1.071,'4a423a',METAL)
        m.box((0.,.924,.0),2.219,.098,1.123,'bbc0b9',METAL)
        m.box((0.,.558,.528),2.,.579,.037,dark)
        for x in [-.946,.946]:
            for z in (-.436,.436):
                ring(m,(x,.143,z),(1.,0.,0.),.108,.032,'37362f',sides=12,slices=5)
                m.beam((x-.054,.143,z),(x+.054,.143,z),.084,STEEL,METAL,8)
                m.pole(x,z,.25,1.988,.03,ZINC,METAL,7)
            m.box((x,.571,.524),.079,.645,.047,BRASS,METAL)
            tube(m,[(x,.832,-.324),(x*1.257,.901,-.324),(x*1.257,.901,.324),(x,.832,.324)],.021,'826447',METAL,6)
        m.box((0.,2.223,.0),2.408,.081,1.517,dark)
        m.box((.0,2.216,.735),2.451,.553,.09,red)
        m.box((0.,2.51,.721),2.514,.077,.117,BRASS,METAL)
        m.box((0.,1.943,.705),2.521,.073,.149,dark)
        m.box((0.,1.92,.632),2.26,.038,.046,'ffe2aa',(3.,1.54))
        m.box((0.,2.153,.0),1.824,.036,.115,'ffe4af',(3.,1.7))
        for j in range(14):
            x=(j-6.5)*.174
            ink=red if j%2 else 'f5daa2'
            m.quad((x-.087,2.22,-.769),(x+.087,2.22,-.769),(x+.087,2.491,.708),(x-.087,2.491,.708),unit((0.,1.,-.184)),ink,FABRIC)
            m.quad((x-.087,2.214,-.768),(x+.087,2.214,-.768),(x+.087,2.485,.708),(x-.087,2.485,.708),unit((0.,-1.,.184)),ink,FABRIC)
            m.box((x,2.133,-.749),.172,.2,.049,ink,FABRIC)
        sign(c,[112,114,116][typ],0.,2.231,.787,2.36,.476,1)
        sign(c,[188,117,113][typ],0.,.567,.549,1.792,.483,.45)
        if typ==0:
            skillet(m,-.373,.973,.0)
            breakfast.tray(m)
        elif typ==1:
            for i in range(3):
                x=-.636+i*.61
                m.pole(x,-.122,.978,.141,.231,'d2c8a9',sides=12)
                m.pole(x,-.122,1.116,.568,.206,['964221','b72628','e69132'][i],(21.,0.),14)
                m.pole(x,-.122,1.683,.071,.225,'e6dbc2',sides=14)
                m.beam((x,1.23,.075),(x,1.23,.177),.028,ZINC,METAL,7)
                m.box((x,1.21,.189),.048,.105,.049,'57544f')
            for i in range(8):m.pole(-.667+.174*i,.333,.972,.146,.048,'ebdec3',sides=9,r2=.074)
        else:
            for i in range(4):
                x=-.753+i*.491
                m.box((x,1.03,.268),.451,.126,.442,STEEL,METAL)
                m.box((x,1.096,.268),.404,.024,.406,['c4854a','e6d9b0','bdd36b','974127'][i],(21.,0.))
                for k in range(12):
                    m.sphere((x+rng.uniform(-.15,.15),1.116,.267+rng.uniform(-.15,.15)),.04,.024,.046,['daa463','ede5bf','728837','ad4326'][i],sides=5,rings=3)
            for j in range(3):m.pole(.538-j*.49,-.251,.973,.393,.211,'aaa596',METAL,11)
        for i in range(3):m.pole(.535+.109*i,.391,.971,.206,.041,['762722','f8edc4','4b763e'][i],sides=7,r2=.024)
        for j in (-1,1):print_on(c,48+[0,3,2][typ],(.982*j,1.537,.42),(j*1.,0),.332,.673,.74)
    c=bake.key('umbrella');m=c[0]
    m.pole(0,0,0.,.127,.342,'858078',sides=12)
    m.pole(0.,0.,.116,2.487,.039,'80786b',METAL,7)
    for j in range(12):
        a,b=j*pi/6,(j+1)*pi/6
        co='f5e9d1' if j%2 else 'a63827'
        v=(1.497*cos(a),2.12,1.497*sin(a));w=(1.497*cos(b),2.12,1.497*sin(b))
        for n in [1,-1]:
            m.tri(v,w,(.0,2.576,.0),scale(unit((.31*cos(a),1.,.31*sin(a))),n),co,FABRIC)
        m.beam((0.,2.55,.0),v,.013,'cbc7b8',METAL,5)
        m.quad(v,w,add(w,(0.,-.156,.0)),add(v,(0.,-.156,.0)),(cos(a),0.,sin(a)),co,FABRIC)
    for j in (0,1,2):
        c=bake.key('street_bulb'+str(j));m=c[0]
        m.pole(0,0,-.133,.133,.016,'4f453f',sides=6)
        m.pole(0,0,-.18,.056,.031,'413d35',sides=7)
        m.sphere((0.,-.216,.0),.058,.065,.058,['ffbe5e','ffdf96','ff9354'][j],(3.,2.46),sides=8,rings=4)

def waterfront(bake):
    c=bake.key('swim_float');m=c[0]
    m.pole(0.,0.,-.089,.178,.121,'c34b1e',(0.,0.),9)
    for y in (-.091,.052):m.pole(0.,0.,y,.038,.126,'f6debc',sides=9)
    c=bake.key('ring_stand');m=c[0]
    for sign0 in [-1,1]:
        m.pole(sign0*.214,0.,0.,1.94,.041,RIM,METAL,7)
        m.pole(sign0*.214,0.,-.021,.112,.095,ZINC,METAL,9)
    m.box((.0,1.876,.0),.906,.245,.106,'347570')
    sign(c,215,.0,1.879,.058,.848,.204,.5)
    m.box((0.,1.538,.0),.493,.073,.142,ZINC,METAL)
    ring(m,(.0,1.087,.156),(0.,0.,1.),.364,.102,'e35823',sides=20,slices=9)
    for i in range(4):
        a=pi*.5*i+.61
        radial(m,(.0,1.087,.156),(0.,0.,1.),[(.105*sin(t),.364+.105*cos(t)) for t in angles(10)+[.0]],'eee2c7',sides=4,start=a,sweep=.31)
    ring(m,(.0,1.087,.156),(0.,0.,1.),.496,.012,'dddbb6',sides=18,slices=5)
    c=bake.key('slatbench');m=c[0]
    for j in range(7):
        y=j*.085-.26
        m.box((0.,.469,y),2.116,.078,.072,'9f7347',WOOD)
    for x in [-.828,.828]:m.box((x,.23,.0),.143,.454,.515,'575852',METAL)
    c=bake.key('beach_lamp');m=c[0]
    m.pole(0.,0.,.0,.84,.076,'424e4d',METAL,8)
    m.pole(0.,0.,.841,.155,.082,'fff0bf',(3.,1.65),8)
    m.pole(0.,0.,.997,.041,.089,'394645',sides=8)
    c=bake.key('banner');m=c[0]
    m.pole(0,0,-.07,3.86,.047,ZINC,METAL,7,.037)
    m.box((.0,3.722,.0),.878,.039,.053,ZINC,METAL)
    m.box((.0,2.75,.0),.836,1.844,.059,'857257')
    for sg in [-1.,1.]:print_on(c,117,(0.,2.75,.035*sg),(.0,sg),.792,1.795,.46)
    c=bake.key('beach_board');m=c[0]
    for x in (-.839,.839):
        m.box((x,1.166,.0),.119,2.422,.162,'795335',WOOD)
        m.box((x,.161,.0),.168,.335,.227,RIM,METAL)
    m.box((0.,1.49,.0),1.716,1.453,.123,'6b4930',WOOD)
    m.box((0.,2.255,.0),1.975,.144,.459,'835b3c',WOOD)
    m.box((0.,2.334,.0),2.028,.044,.473,RIM,METAL)
    for sg in [-1.,1.]:
        d=(.0,sg)
        sign(c,208,0.,1.963,.068*sg,1.564,.367,1,d=d)
        for j,k in enumerate([78,121,122]):
            print_on(c,k,((j-1)*.513*sg,1.292,.069*sg),d,.487,.887,.24)
    c=bake.key('reed');m=c[0]
    rng=random.Random(37)
    for i in range(13):
        a,b=rng.uniform(-.5,.5),rng.uniform(-.5,.5)
        dx,dz=rng.uniform(-.36,.36),rng.uniform(-.36,.36);u,v=unit((dz,0.,-dx))[::2]
        n=unit((dx,.15,dz))
        h=rng.uniform(.58,1.36)
        for side in (1,-1):
            pts=[(a-u*.026,-.25,b-v*.026),(a+u*.026,-.25,b+v*.026),(a+dx*.45+u*.023,h*.75,b+dz*.45+v*.023),(a+dx*.45-u*.023,h*.75,b+dz*.45-v*.023)]
            m.quad(*pts,scale(n,side),'6d7d33')
            m.tri(pts[2],pts[3],(a+dx,h,b+dz),scale(n,side),'9f9f4d')
        if i%4==0:
            m.beam((a,b*.2,b),(a+dx,h,b+dz),.008,'83803e',sides=4)
            m.beam((a+dx,h-.15,b+dz),(a+dx,h+.125,b+dz),.026,'945b2d',sides=6)

