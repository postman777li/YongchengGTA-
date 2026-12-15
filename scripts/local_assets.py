"""Small details informed by public street imagery E06.
Dimensions and lettering are original estimates. No video frames are used.
"""
from sculpt import *
from props import sign
import random
METAL=(1.,.0)
LIGHT=(3.,1.15)
GREEN='376454'
CREST='929898'
SMOKE='565a5b'
FOOT='414341'
SLATE='6a726f'
GOLD='c69748'
HEATHER='a8aca7'
def dividing_rail(m):
    # Circular centre boss welded between brushed rails and two pressed U profiles.
    m.box((-1.497,.502,.0),.097,.923,.109,'989f9b',METAL)
    m.box((-1.497,.051,.0),.292,.096,.293,FOOT)
    m.box((-1.497,.132,.0),.175,.093,.184,SMOKE)
    m.box((-1.497,.928,.0),.141,.177,.146,'c19340',METAL)
    m.box((-1.497,1.034,.0),.155,.087,.154,HEATHER,METAL)
    m.pole(-1.497,0.,1.071,.045,.074,CREST,METAL,7,.026)
    m.box((.0,.936,.0),2.969,.051,.063,HEATHER,METAL)
    for s in (-1.,1.):
        m.box((s*.905,.731,.0),1.115,.046,.049,CREST,METAL)
        m.box((s*.893,.287,.0),1.124,.046,.049,CREST,METAL)
        m.box((s*.806,.14,.0),1.313,.045,.052,SLATE,METAL)
        profile=[(s*x,y,0.) for x,y in [(.367,.731),(.272,.745),(.168,.818),(.071,.854),(.0,.864)]]
        tube(m,profile,.027,CREST,METAL,5)
        profile=[(s*x,y,0.) for x,y in [(.37,.287),(.247,.261),(.177,.197),(.133,.139)]]
        tube(m,profile,.028,CREST,METAL,5)
    ring=[(.167*cos(a),.546+.183*sin(a),0.) for a in angles(14)]
    tube(m,ring+[ring[0]],.025,HEATHER,METAL,6)
    m.box((.0,.262,.0),.049,.208,.051,SLATE,METAL)
def park_bar(m):
    # E06 07:12. Vertical painted bars with pale tips.
    for y in (.174,.553):m.box((0.,y,.0),2.015,.036,.041,GREEN,METAL)
    for j in range(14):
        x=j/7.-1.
        m.box((x,.382,.0),.029,.626,.029,'286450',METAL)
        m.pole(x,0.,.692,.074,.024,'d6c785',METAL,5,.009)
    m.box((-1.,.372,.0),.056,.804,.056,GREEN,METAL)
    m.box((-1.,.793,.0),.076,.057,.076,'dbc982',METAL)
def city_reading(c):
    m=c[0];rng=random.Random(428)
    for side in (-1.,1.):
        m.box((side*1.574,1.028,.0),.167,2.073,.151,'586562',METAL)
        m.box((side*1.574,.176,.0),.221,.369,.234,'828480')
        m.box((side*1.574,1.836,.0),.217,.128,.231,GOLD,METAL)
        m.box((side*1.574,2.051,.0),.377,.093,.356,SLATE,METAL)
    m.box((.0,1.348,.0),3.132,1.345,.151,'7e8a82',METAL)
    m.box((.0,1.313,.081),2.936,1.184,.061,'e0dac5')
    m.box((.0,1.934,.0),3.454,.156,.342,GREEN,METAL)
    m.box((.0,2.103,.0),3.681,.233,.465,'406456',METAL)
    m.box((.0,2.242,.0),3.876,.102,.634,SMOKE,METAL)
    m.box((.0,1.977,.242),2.141,.345,.154,GREEN,METAL)
    sign(c,251,0.,1.972,.329,1.219,.318)
    sign(c,196,0.,1.432,-.085,2.744,.946,d=(.0,-1.))
    m.box((.0,1.785,.191),2.856,.041,.029,'ffd59c',LIGHT)
    for k in range(6):
        x=(k-2.5)*.461
        m.box((x,1.289,.124),.437,.99,.022,rng.choice(('e6ded0','c3cdc3','eae3c4','c2d5db','f1edd9')))
        m.box((x,1.719,.138),.322,.073,.009,rng.choice(('8c3e34','3b5c63','484a47','b74c3a')))
        for j in range(13):
            if k%2==1 and j<4:continue
            w=.312*rng.uniform(.5,1.19)
            m.box((x+w*.5-.177,1.626-.061*j,.139),w,.012,.009,SLATE)
        if k%2==1:m.box((x,1.533,.139),.338,.225,.01,rng.choice(('7e996e','5695a8','dc9844')))
def seats(bake):
    c=bake.key('citybench');m=c[0]
    for s in (-1,1):
        x=.856*s
        m.box((x,.201,.0),.139,.436,.372,SLATE,METAL)
        m.box((x,.053,.0),.214,.117,.542,FOOT,METAL)
        m.box((x,.409,.0),.157,.076,.577,SLATE,METAL)
        m.beam((x,.389,-.23),(x,.924,-.35),.06,SLATE,METAL,7)
        m.beam((x,.379,.141),(x,.694,.163),.039,SLATE,METAL,7)
        m.beam((x,.694,.163),(x,.724,-.295),.039,SLATE,METAL,7)
    for i in range(5):m.box((.0,.471,i*.113-.212),2.095,.063,.089,'ad835e',(7.,.0))
    for i in range(3):m.box((.0,.605+i*.133,-.194-i*.034),2.11,.101,.059,'a67950',(7.,.0))
def assets(bake):
    dividing_rail(bake.key('circle_guard')[0])
    park_bar(bake.key('garden_rail')[0])
    city_reading(bake.key('newspaper'))
    seats(bake)
    shell_trike(bake.key('runabout'))


def shell_trike(c):
    """Original electric runabout parked outside neighbourhood shops. Forward +Z."""
    mat=(12.,.0);rubber='2b2a29'
    m=c[0];clear=c[7]
    xrear=.391;base=.222
    for x,z in ((.0,.757),(-xrear,-.579),(xrear,-.579)):
        ring(m,(x,base,z),(1.,.0,.0),.169,.052,rubber,sides=17,slices=5)
        m.beam((x-.035,base,z),(x+.035,base,z),.128,'4f5551',METAL,16)
        for s in (-1.,1.):
            m.beam((x+s*.037,base,z),(x+s*.057,base,z),.061,HEATHER,METAL,10)
            for a in angles(5):
                m.beam((x+s*.038,base,z),(x+s*.036,base+.123*cos(a),z+.123*sin(a)),.015,HEATHER,METAL,5)
        radial(m,(x,base,z),(1.,.0,.0),[(-.092,.241),(.0,.262),(.092,.241)],'fefdf9',mat,11,True,.11,2.96)
    m.box((.0,.192,-.147),.694,.153,1.414,'333639',METAL)
    profile(m,[(.192,.316,.756,-.139),(.235,.371,.777,-.137),(.307,.371,.769,-.146),(.342,.351,.725,-.173)],'fcfafa',mat,16,.43)
    m.box((.0,.348,.11),.701,.033,.815,SMOKE)
    for i in range(7):
        m.box(((i-3)*.086,.372,.082),.036,.011,.731,'393939')
    for s in (-1.,1.):
        m.beam((s*.086,base,.757),(s*.087,.684,.57),.026,SMOKE,METAL,6)
        m.box((s*.394,.298,.075),.041,.072,.844,'fafaf9',mat)
        m.box((s*.407,.257,-.042),.037,.026,.714,'e0ddbf',METAL)
    profile(m,[(.246,.302,.227,.556),(.471,.349,.162,.637),(.686,.391,.15,.656),(.793,.413,.144,.64),(.841,.379,.115,.63)],'fefafa',mat,16,.56)
    m.box((.0,.552,.811),.281,.147,.052,'4c4b3e',METAL)
    m.box((.0,.553,.844),.237,.118,.026,'f3efd7',(3.,.52))
    m.box((.0,.349,.821),.178,.073,.039,'3b6574')
    tube(m,[(-.331,.903,.459),(-.168,.887,.427),(.0,.984,.562),(.184,.886,.427),(.322,.904,.465)],.025,FOOT,METAL,6)
    m.box((.0,.948,.565),.221,.104,.092,'363638')
    for s in (-1.,1.):
        m.beam((s*.305,.781,.661),(s*.528,1.007,.734),.017,SLATE,METAL,5)
        m.sphere((s*.526,1.017,.731),.084,.046,.052,FOOT,sides=7,rings=5)
        m.box((s*.299,.697,.764),.139,.043,.041,'eda842',(3.,.23))
    # Full-width rear bench and carrier.
    profile(m,[(.37,.363,.278,-.579),(.529,.442,.287,-.584),(.65,.427,.28,-.585)],'fff',mat,n=14,k=.33)
    profile(m,[(.648,.406,.223,-.496),(.692,.407,.226,-.49),(.744,.377,.211,-.484)],'393333',n=16,k=.52)
    m.box((.0,.846,-.74),.746,.387,.117,'3b3730')
    m.box((.0,.928,-.733),.728,.152,.16,'464238')
    for j in (-1.,1.):
        m.box((j*.287,.54,-.872),.167,.109,.056,'bc3224',(14.,.0))
        m.box((j*.293,.489,-.875),.135,.021,.061,'efd38d',METAL)
        m.box((j*.41,.784,-.511),.038,.217,.402,'fff',mat)
        m.box((j*.413,.912,-.506),.058,.039,.417,'2f3334')
        m.box((j*.422,.632,-.548),.047,.068,.513,'e1dbbf',METAL)
    # Light canvas on five sprung ribs. A real transparent windshield wraps the corners.
    def profile_hood(x,z):
        return (x,1.774-.397*x*x-.206*z*z,.99*z-.023)
    col='66818f'
    for s in (-1.,1.):
        pts=[(s*.391,.705,-.794),(s*.446,1.026,-.779),profile_hood(s*.436,-.714),profile_hood(s*.438,.588),(s*.419,.884,.77),(s*.341,.646,.646)]
        tube(m,pts,.019,FOOT,METAL,7)
        for z in (-.705,.451):
            m.beam((s*.421,.761,z),profile_hood(s*.435,z),.016,HEATHER,METAL,6)
        clear.quad((s*.41,.904,-.733),(s*.407,.879,.732),profile_hood(s*.433,.596),profile_hood(s*.442,-.686),(s,.0,.0),'8bacae',(.0,.47))
        m.beam((s*.427,1.559,-.671),(s*.428,1.621,.519),.038,col,(8.,.0),6)
        m.beam((s*.432,.907,-.72),(s*.433,.876,.747),.018,col,METAL,6)
        m.beam((s*.43,1.61,.58),(s*.421,.872,.766),.019,col,(8.,.0),6)
    clear.quad((-.409,.829,.771),(.409,.829,.771),profile_hood(.432,.598),profile_hood(-.432,.598),unit((0.,.273,1.)),'b0c6c9',(.0,.61))
    clear.quad((.417,.932,-.775),(-.417,.932,-.775),profile_hood(-.44,-.736),profile_hood(.44,-.736),(.0,.0,-1.),'9bb1b5',(.0,.74))
    for j in range(8):
        x=-.475+.95*j/8.;nx=x+.95/8.
        for i in range(11):
            z=-.821+1.558*i/11;nz=z+1.558/11.
            q=[profile_hood(a,b) for a,b in ((x,z),(nx,z),(nx,nz),(x,nz))]
            nm=unit((x*.794,1.,z*.411))
            m.quad(*q,nm,'5c8294' if i%4!=1 else '647889',(8.,.0))
            m.quad(*[add(v,(.0,-.021,.0)) for v in q],scale(nm,-1.),'948f85',(8.,.0))
            if i in (0,3,6,10):
                m.beam(q[0],q[1],.016,col,(8.,.0),5)
            if j in (0,7):
                n1,n2=(q[0],q[3]) if j==0 else (q[1],q[2])
                m.beam(n1,n2,.019,'7e909e',(8.,.0),6)
    m.beam((-.36,.861,.782),(.19,1.123,.715),.008,FOOT,METAL,4)
    m.beam((.017,1.024,.746),(.30,1.198,.694),.014,FOOT,METAL,4)
    for i in (-1,1):
        m.beam((i*.455,1.051,-.761),(i*.458,1.428,-.739),.024,col,(8.,.0),6)

