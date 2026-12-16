"""Street-level detail, approximate settings and night lighting for v3.
Runs against the original city survey. These are exterior design estimates.
No replacement database or changes to the footprint records are required.
"""
from architecture import *
import cbd_site
from posters import print_on
import random,shutil,json
from math import hypot,cos,sin,pi,floor
import shapely as sh
from shapely.geometry import Point, Polygon
PORCELAIN=(19.,.0)
BRUSHED=(1.,.0)
RIB=(6.,15.)
WOOD=(7.,.0)
METAL='373f43'
BRONZE='997650'
BRASS='c3a57f'
LIT=(3.,1.87)
DIM=(3.,.86)
COLD='d4efff'
HOT='ffd799'
CENTRE=(5326.48,-2741.65)
FACING=(.619644,.784883)
def walk(x,z):return off(CENTRE,FACING,x,-z)
def shop(o,x,w,k,wood,tone,product):
    # The floor, shelving, merchandise, lighting and signs sit at different
    # depths. At a shallow angle the door jambs reveal the returns.
    detail=o.detail
    for y,depth in [(.094,1.48),(3.27,1.54)]:
        o.block(x,y,.79,w,.184,depth,'42372e' if y>.5 else '9b9790',PORCELAIN)
    o.block(x,1.79,.194,w,3.29,.179,'292725',(25.,tone))
    o.block(x,3.956,.93,w,.986,1.586,wood,BRUSHED)
    o.block(x,3.495,1.762,w,.084,.074,BRASS,BRUSHED)
    o.block(x,3.354,1.792,w-.21,.055,.076,HOT,DIM)
    o.board(k,x,3.983,1.735,w-.294,.798,1,1.)
    for s in (-1,1):
        o.block(x+s*(w*.5-.13),2.22,.903,.218,4.6,1.845,wood,PORCELAIN)
        o.block(x+s*(w*.5-.13),1.829,1.834,.079,3.34,.096,BRASS,BRUSHED)
        for r in range(3):
            o.block(x+s*(w*.5-.068)-r*.052,3.93,1.845,.032,.932,.146,BRASS,BRUSHED,b=detail)
    pitch=(w-.34)/4.
    for j in range(4):
        u=x+(j-1.5)*pitch
        o.block(u-pitch*.5,1.708,1.511,.057,3.198,.14,'2b3334',BRUSHED)
        o.block(u,.393,1.521,pitch-.04,.291,.125,wood,BRUSHED)
        o.block(u,2.81,1.52,pitch-.055,.049,.084,BRASS,BRUSHED,b=detail)
        o.base[7].face(o.pt(u,1.524),o.d,pitch-.046,.203,2.94,'7e9aa9',(1.,.72))
        if j in (1,2):
            side=1 if j==1 else -1
            o.block(u+side*pitch*.402,1.311,1.652,.042,.743,.04,'c2bdac',BRUSHED,b=detail)
            for y in (.989,1.656):o.block(u+side*pitch*.402,y,1.579,.041,.055,.149,'a5a19a',BRUSHED,b=detail)
        else:
            o.block(u,.498,1.067,pitch*.88,.671,.625,'776146',WOOD,b=o.f)
            o.block(u,.838,1.067,pitch*.945,.046,.698,'c2b795',PORCELAIN,b=o.f)
            for y in (1.3,1.82,2.35):
                o.block(u,y,.674,pitch*.92,.042,.387,'886c4d',BRUSHED,b=detail)
            for row in range(2):
                for h in [-1.,0.,1.]:
                    xx=u+h*.23
                    col=['dd8e4b','5a7365','dac399','683e31','efe3b4','66452f','223f4d','eab7a4'][(k+row*3+int(h))%8]
                    yy=1.334+row*.52
                    o.block(xx,yy+.125,.703,.158,.251,.239,col,WOOD,b=detail)
                    o.block(xx,yy+.14,.833,.096,.087,.022,'f6e4c9',PORCELAIN,b=detail)
            o.prop(product,u,1.02,.86,.35,rank=3)
        o.beam((u,3.178,.976),(u,2.861,.976),.009,'26221c',BRUSHED,detail)
        o.beam((u,2.87,.976),(u,2.77,.976),.08,wood,BRUSHED,detail,10,.149)
        o.beam((u,2.776,.976),(u,2.738,.976),.118,HOT,LIT,detail,10)
    o.block(x,1.06,1.544,w-.25,.022,.033,'f3ebe0',BRUSHED,b=detail)
    o.block(x,4.591,1.001,w,.188,2.241,'3b3a3b',BRUSHED)
    o.block(x,4.613,2.141,w,.108,.097,HOT,DIM)
    o.light(x,2.3,2.1,6 if k%2 else 7)
    o.coll_box(x,1.029,w,1.272,3.98)

def display_edge(bake,a,b,h,normal,shopset,screen=False):
    w=math.dist(a,b)
    o=Place(bake,mix(a,b,.5),normal,2)
    for i,(k,col,product) in enumerate(shopset):
        shop(o,(i-(len(shopset)-1)*.5)*w/len(shopset),w/len(shopset)-.041,k,col,(i+.612)/len(shopset),product)
    for height in [4.92,9.1,13.71,h-.844]:
        o.block(.0,height,.211,w+.24,.168,.509,'988d79',BRUSHED)
        o.block(.0,height-.058,.493,w+.124,.042,.064,COLD if height>6. else HOT,LIT)
    for s in [-1,1]:
        for j in range(4):
            x=s*(w*.5-.196-.155*j)
            o.block(x,(h+4.9)*.5,.345,.099,h-4.883,.338,'877c6c',BRUSHED)
            o.block(x,(h+4.9)*.5,.52,.057,h-4.92,.057,HOT,DIM)
    if screen:
        width=w*.638
        o.block(.0,9.53,.491,width+.465,8.11,.57,'282b32',BRUSHED)
        o.base[0].face(o.pt(.0,.806),normal,width,5.703,7.626,'ffffff',(24.,.51))
        for s in (-1,1):
            o.block(s*(width*.5+.165),9.53,.824,.054,7.859,.054,'fff0cb',LIT)
            for j in range(5):
                x=s*(w*.5-1.043-.244*j)
                o.block(x,9.39,.492,.165,8.91,.403,'968676',BRUSHED)
                o.block(x,9.39,.721,.045,8.64,.092,HOT,DIM)
        o.light(.0,6.22,3.46,8)
    else:
        for j in range(-2,3):
            x=j*w/5.2
            o.block(x,8.18,.361,.148,6.532,.273,'bcb8a8',BRUSHED)
            o.block(x,8.18,.521,.057,6.174,.078,'e7e6df',DIM)
            if j in (-2,2):
                o.block(x,7.68,.648,2.623,4.91,.367,'352e2a',BRUSHED)
                print_on(o.base,82 if j>0 else 94,o.at(x,7.68,.856),normal,2.464,4.681,.94)

def bed(o,tree=False,seat=True,sx=3.84,sz=1.47,ground=-.057,seed=3):
    rng=random.Random(seed)
    y=ground
    o.block(.0,y+.147,.0,sx-.131,.324,sz-.134,'454342',PORCELAIN)
    o.block(.0,y+.342,.0,sx,.313,sz,'b0a89c',PORCELAIN)
    o.block(.0,y+.521,.0,sx-.143,.081,sz-.13,'504b3b',(0.,.0))
    for sg in (-1,1):
        o.block(.0,y+.175,sg*(sz*.5-.044),sx-.21,.035,.038,HOT,DIM)
        o.block(.0,y+.499,sg*(sz*.5-.019),sx+.033,.085,.177,'bebbb4',PORCELAIN)
        o.block(sg*(sx*.5-.025),y+.499,.0,.153,.085,sz-.151,'bebbb4',PORCELAIN)
        if seat:
            o.block(.0,y+.388,sg*(sz*.5+.169),sx-.33,.134,.33,'3f4648',BRUSHED,b=o.f)
            for j in range(5):
                o.block(.0,y+.469,sg*(sz*.5+.077*j+.02),sx-.242,.045,.069,'856441',WOOD,b=o.f)
    n=int(sx/.68)
    for j in range(n):
        x=sx*((.5+j)/n-.5)*.91
        o.prop('shrub',x,rng.uniform(-.26,.26),y+.451,rng.uniform(.546,.966))
        if seed%3!=1:
            o.prop('flowers',x,rng.uniform(-.35,.35),y+.388,rng.uniform(.48,.878),rank=3)
    if tree:
        o.prop('canopy'+str(seed%4),.0,.0,y+.394,rng.uniform(.667,.857))
    o.coll_box(.0,.0,sx,sz+(.423 if seat else .0),y+.696)
    if tree:o.coll_box(.0,.0,.32,.32,4.63)

def column(o,y=-.063,high=4.476):
    top=y+high
    o.beam((0.,y,0.),(0.,top,.0),.071,'34353a',BRUSHED,None,12,.045)
    o.beam((0.,y,0.),(0.,y+.334,.0),.134,'1e2124',BRUSHED,o.f,12,.086)
    for j in [-1,1]:
        o.beam((.0,top-.615,.0),(.522*j,top-.087,.0),.022,'765a41',BRUSHED,o.f)
        o.block(.423*j,top-.027,.0,.887,.125,.156,METAL,BRUSHED)
        o.block(.478*j,top-.106,.0,.687,.048,.121,'ffe2b1',LIT)
    o.block(.0,top-.055,.0,.173,.264,.179,'b2926d',BRUSHED)
    o.light(.0,top-.246,.0,6)
    o.coll_box(0.,0.,.183,.183,high)

def mall(bake,world):
    # The two exposed retail faces and the long approach sit inside the site
    # boundary at Zhongyuan North Road. Keep a continuous 12 m central walk.
    artwork=Polygon([(5277.92,-2726.7),(5304.09,-2818.54),(5346.7,-2813.26),(5330.2,-2712.86),(5268.4,-2717.6)])
    building=[r['g'] for r in world['buildings'] if r['g'].intersects(artwork.buffer(8))]
    paved=artwork.difference(sh.union_all(building).buffer(.056)).difference(world['surface']['bed'])
    mat=bake.cell(CENTRE,1)[1]
    mat.poly(paved,-.052,'bdbbb4',(15.,.0),uvscale=3.43)
    for x in [-18.,-9.8,-8.781,-6.296,.0,6.296,8.781,9.8,18.]:
        lane=Polygon([walk(x+u,z) for u,z in [(-.136,-13.),(.136,-13.),(.136,98.),(-.136,98.)]])
        mat.poly(paved.intersection(lane),-.045,'6d6d6c',(15.,1.),uvscale=2.3)
    for z in [-3.,13.4,29.8,46.2,62.6,79.0]:
        stripe=Polygon([walk(x,z+u) for x,u in [(-47.,-.201),(47.,-.201),(47.,.201),(-47.,.201)]])
        mat.poly(paved.intersection(stripe),-.041,'807972',(15.,1.),uvscale=2.6)
    for j in range(5):
        p=(5328.-j*3.69,-2728.-j*4.718)
        if paved.contains(Point(p)):
            o=Place(bake,p,FACING,2)
            o.beam((.0,-.056,.0),(.0,.713,.0),.102,METAL,BRUSHED,None,14,.094)
            o.beam((.0,.615,.0),(.0,.681,.0),.101,HOT,LIT,o.f,14)
            o.coll_box(0.,0.,.212,.212,.737)
    wall_a=(5291.524,-2770.196);wall_b=(5308.501,-2748.581)
    display_edge(bake,wall_a,wall_b,21.89,(.7864,-.6177),
        [(77,'583b35','rackjars'),(21,'2d534a','rackflowers'),(51,'302c2c','rackbags'),(5,'554133','rackbooks')])
    display_edge(bake,(5281.713,-2817.175),(5311.458,-2813.847),19.715,(-.11118,.993799),
        [(102,'293e36','rackflowers'),(69,'842923','rackbread'),(50,'3d4d43','rackjars'),(66,'2e3948','rackbags'),(111,'683e34','rackjars')],True)
    for j in range(5):
        x=8.43 if j<3 else 6.98
        z=7.+j*14.85
        for sign0 in [-1,1]:
            if sign0<0 and j in (1,2,3):continue
            p=walk(sign0*x,z)
            if not paved.covers(Point(p).buffer(2.211)):continue
            o=Place(bake,p,(FACING[1],-FACING[0]),2)
            bed(o,tree=j in (0,2,4),seed=j+4)
            column(Place(bake,walk(sign0*x,z+2.66),FACING,2))
    for j in range(5):
        p=(5328.38+.166*j*14.57,-2755.31-j*14.57)
        if paved.covers(Point(p).buffer(2.33)):
            o=Place(bake,p,(.984,.176),2)
            bed(o,tree=True,sx=4.3,sz=1.86,seed=23+j)
            column(Place(bake,(p[0]+.573,p[1]-3.69),FACING,2),high=5.761)
    for ix,(p,d) in enumerate([((5311.11,-2758.03),FACING),((5325.62,-2764.34),FACING),((5312.64,-2806.783),(-.113,.994)),((5292.37,-2805.5),(-.113,.994))]):
        o=Place(bake,p,d,2)
        o.block(.0,.03,.0,1.884,.21,.812,'443f3b',BRUSHED)
        o.block(.0,1.59,.0,1.673,3.058,.317,'2b3238',BRUSHED)
        for s in (-1,1):
            o.block(s*.804,1.629,.0,.085,3.229,.386,BRASS,BRUSHED)
            o.block(s*.784,1.691,.203,.022,2.907,.03,HOT,LIT)
            o.board(240,.0,2.891,.174*s,1.359,.251,s,1.)
            print_on(o.base,[92,80,87,85][(ix+int(s<0))%4],o.at(.0,1.568,.168*s),o.facing(s),1.36,2.194,1.13)
        o.light(.0,1.61,.667,7)
        o.coll_box(.0,.0,1.847,.552,3.14)
    for col,pt0 in enumerate([(5320.34,-2740.453),(5328.38,-2747.37),(5312.34,-2750.453)]):
        bake.meta['light'].append([*pt0,2.848,6 if col!=1 else 7])

def run():
    w=worlddata();bake=Bake('promenade')
    mall(bake,w)
    bake.finish()
    shutil.copyfile(BAKE/'promenade.yc',GAME/'world/promenade.yc')
    meta=dict(bake.meta)
    out=GAME/'world/promenade_index.yc'
    out.write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')),'utf8')
    print({k:len(v) for k,v in meta.items()})
if __name__=='__main__':run()
