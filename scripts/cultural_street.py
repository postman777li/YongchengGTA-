"""E07. Culture Road's linked junctions and fields are a visual reconstruction.
We do not infer the operation of the high crossing or invent a waterway there.
"""
from district import *
from east_survey import cross_pos,at,UPSTREET,RIGHT
from streets import approach,junctions,dirat,point_line,paint
from alleys import EmptyArea
from lots import quad
import athletics
CROSS=405.5
AXIS=tuple(-UPSTREET)
R=tuple(RIGHT)
F=tuple(UPSTREET)
PLANTS=('6a863a','627d31','6a8631','7f9046','527437','92a143')
def station(f,u,s):return Place(f.bake,at(u,s),AXIS,1)
def underpass(b,w):
    aim=Place(b,at(3.,CROSS),AXIS,5)
    # Silhouette estimated at E07 01:04. The fascia is yellow only over the
    # opening. No sign text is legible. The structure is only scenery.
    r=aim
    for i in (-1.,1.):
        x=i*18.33
        for j in (-1.,1.):
            r.block(x,2.846,j*1.55,1.352,6.01,1.28,'9a927b')
            r.block(x,.338,j*1.55,1.741,.837,1.656,'827e6e',b=r.f)
            r.block(x,5.365,j*1.55,1.576,.861,1.498,'ad995e',b=r.f)
            r.block(x,.711,j*2.236,.625,1.147,.063,'dec055',b=r.f)
            for a in range(4):
                r.beam((x-.291,.21+a*.251,j*2.277),(x+.291,.41+a*.251,j*2.277),.055,'252b2c',m=r.detail,n=4)
            r.coll_box(x,j*1.55,1.741,1.656,6.45)
        r.block(x,5.65,.0,2.12,.668,6.113,'a8956d')
        r.block(i*56.06,6.272,.0,75.28,.931,5.176,'b0a17e')
        for j in range(4):
            t=i*(37.4+18.65*j)
            r.block(t,2.846,.0,1.071,5.924,3.52,'9e9785')
            r.block(t,5.726,.0,1.862,.589,5.081,'858471')
            r.coll_box(t,0.,1.06,3.52,6.0)
    r.block(.0,6.297,.0,37.62,.915,5.18,'a69572')
    for j in (-1.,1.):
        r.block(.0,6.177,j*2.555,37.619,1.315,.274,'dcaf36',STEEL)
        r.block(.0,6.813,j*2.593,37.713,.116,.383,'dcba59',STEEL)
        r.block(.0,5.575,j*2.6,37.72,.152,.375,'84632a',STEEL)
        for k in range(-8,9):
            r.block(k*2.135,6.201,j*2.7,.081,1.171,.073,'bf892a',STEEL,b=r.f)
        for k in range(-35,36):
            p=k*2.618
            r.block(p,7.214,j*2.45,.074,.991,.065,'969d94',STEEL,b=r.f)
        for h in (7.111,7.682):
            r.block(.0,h,2.45*j,186.983,.067,.065,'b3b7b1',STEEL,b=r.f)
    for z in (-1.75,-.575,.575,1.75):
        r.block(.0,5.782,z,36.372,.639,.521,'665e4d',STEEL,b=r.f)
        r.block(.0,5.429,z,36.328,.122,.627,'887450',STEEL,b=r.f)
    for i in (-1.,1.):
        r.block(i*6.738,5.346,0.,1.697,.096,.469,'f9e6af',(3.,.854),b=r.f)
        r.light(i*6.738,5.253,.0,5)
    for z in (-1.72,-.54,.54,1.72):
        r.block(.0,6.805,z,187.071,.062,.125,'765636',STEEL)
    for s in (-1.,1.):
        for i in range(11):
            x=20.68+i*6.895
            r.block(s*x,6.795,.0,.116,.042,4.592,'4f5753',STEEL,b=r.f)
    b.meta['facilities'].append(['E07 跨路构筑物',*pt(aim.p),5.29,'01:04 横梁，净空和用途均估计'])
def stripe(bake,a,b,width,y,col='ebe8dc'):
    d=twod(a,b);p=mix(a,b,.5)
    bake.cell(p,2)[1].rect(p,d,width,math.dist(a,b),y,col,(9.,0.),quad_uv(width,math.dist(a,b)))
def planted_belt(bake,w):
    road=w['roads'];adj=junctions(road)
    sides=[r for r in road if r['name']=='文化路' and r['one'] and -1300.<cross_pos(*r['g'].centroid.coords[0])[1]<1490.]
    lefts=[r for r in sides if dirat(r['g'],.0)[1]>.60]
    opposite=[r for r in sides if dirat(r['g'],.0)[1]<-.6]
    tree=STRtree([r['g'] for r in opposite])
    asphalt=w['surface']['asphalt'];sh.prepare(asphalt)
    rng=random.Random(36053)
    made=0
    for row in lefts:
        g=row['g'];l=g.length
        if l<41.:continue
        start=approach(row,False,adj)[0];end=l-approach(row,True,adj)[0]
        margin=8.33 if l>78. else 6.7
        first=start+margin;last=end-margin
        if last<first+3.7:continue
        prev=None;allpts=[];dist=0
        for s in np.linspace(first,last,2+int((last-first)/1.82)):
            p=point_line(g,s);d=dirat(g,s);n=left(d)
            a=g.interpolate(s)
            rightlane=opposite[int(tree.nearest(a))]
            neck=rightlane['g']
            q=neck.interpolate(neck.project(a)).coords[0]
            gap=math.dist(p,q)
            if gap<9.45 or gap>17.:prev=None;continue
            u=max(1.,gap-row['w']*.5-rightlane['w']*.5-.12)
            length=min(s-first,last-s)
            tw=min(1.,.091+length/9.53)
            edge1=shift(p,n,row['w']*.5+.076)
            edge2=shift(q,n,-rightlane['w']*.5-.076)
            mid=mix(edge1,edge2,.5)
            width=math.dist(edge1,edge2)
            a=shift(mid,n,-width*.5*tw)
            b=shift(mid,n,width*.5*tw)
            if asphalt.contains(Point(a)) or asphalt.contains(Point(b)) or asphalt.contains(Point(mid)):
                prev=None;continue
            if prev:
                lasta,lastb,centre=prev
                if math.dist(centre,mid)>3.:prev=None;continue
                cell=bake.cell(mid,1)
                cell[1].quad(xyz(lasta,.236),xyz(lastb,.236),xyz(b,.236),xyz(a,.236),UP,'67853d' if min(s-first,last-s)>9 else 'ababa3',(3.,0.) if length>9 else (4.,0.),quad_uv(width*.25,.61))
                for x,y in ((lasta,a),(lastb,b)):
                    c=mix(x,y,.5)
                    cell[0].box(xyz(c,.229),.137,.164,math.dist(x,y)+.031,'b4afa0',d=twod(x,y))
                if length>9.613:
                    p=mix(mid,centre,.5)
                    # median follows the measured line separation; not two
                    # disconnected rows of hedge in the same opening.
                    hs=max(1,round(width/1.8))
                    for i in range(hs):
                        j=shift(p,n,((i+.5)/hs-.5)*width*.842)
                        bake.cell(j,2).prop('hedge',xyz(j,.226),n,(math.dist(mid,centre)/2.04,rng.uniform(.453,.816),max(.34,width/hs-.216)),rng.choice(('bed6ad','d5daa5','ccdaa9','bdcf92')))
                    if made%6==0:
                        bake.cell(p,2).prop('shrub',xyz(p,.22),rng.random()*TAU,.739,'c3c581' if made%18 else 'c9987a')
                    made+=1
                else:
                    if width*tw>.5:
                        stripe(bake,shift(a,d,.534),shift(b,d,-.534),.196,.249)
            prev=a,b,mid
    print('文化路 · 中分带',made)
def rectangle_field(bake,test,rng):
    # E07 01:20–01:25, a green field and a low blue screen north of a thin drive.
    for i in range(9):
        for k in range(4):
            xa=51.5+15.672*i;ya=683.5+k*52.68
            width=15.677;length=50.461
            p=at(xa+width/2,ya+length/2)
            area=quad(xa+.41,xa+width-.335,ya+.721,ya+length-.47)
            if test.index.query(area,predicate='intersects').size:continue
            if area.intersects(test.road):continue
            m=bake.cell(p,1)[1]
            m.poly(area,-.052,rng.choice(('708f3e','687c3a','72823a','598141','618647','749542')),(3.,1.),3.54)
            for j in range(10):
                q=at(xa+1.5*j+1.14,ya+length*.5)
                m.rect(q,AXIS,.156,length-1.45,-.046,'8c9068',(3.,0.),quad_uv(.12,5.24))
    for start,z,n in [(55.,693.11,33),(58.,895.21,31)]:
        for i in range(n):
            p=at(start+4.08*i,z)
            if not test.isfree(p,1.86):continue
            m=bake.cell(p,2)[0]
            m.box(xyz(p,1.01),4.057,2.087,.116,'5d95bb',(1.,0.),d=AXIS)
            m.box(xyz(p,2.106),4.094,.111,.148,'b3c0c2',d=AXIS)
            m.box(xyz(off(p,AXIS,-1.992),1.05),.131,2.26,.213,'b1b8b8',d=AXIS)
            bake.wall(off(p,AXIS,-2.03),off(p,AXIS,2.03),2.18)
def central_court(bake,test,rng):
    # Planting allotments within the open-sided courts in E07 00:58.
    for u0,u1,a,b in [(-101.,-47.,78.,119.),(-104.,-51.,191.,245.)]:
        for k in range(5):
            for t in range(3):
                x0=u0+(u1-u0)*k*.2+1.013;x1=u0+(u1-u0)*(k+1)*.2-.461
                y0=a+(b-a)*t/3+.733;y1=a+(b-a)*(t+1)/3-.64
                g=quad(x0,x1,y0,y1);p=at((x0+x1)*.5,(y0+y1)*.5)
                if test.index.query(g,predicate='intersects').size:continue
                cell=bake.cell(p,1)
                cell[1].poly(g,-.05,rng.choice(('687833','65813c','637d38','667544','887652')),(3.,1.),3.)
                d=(x1-x0)/6
                for i in range(6):
                    q=at(x0+(i+.5)*d,(y0+y1)*.5)
                    cell[1].rect(q,AXIS,d*.745,y1-y0,.002,rng.choice(PLANTS),(3.,0.),quad_uv(d*.3,5.33))
                    if (i+k+t)%3:
                        for dz in np.arange(y0+.41,y1,.715):
                            x=at(x0+(i+.5)*d,dz)
                            bake.cell(x,3).prop('bedgreen',xyz(x,.0),rng.random()*TAU,rng.uniform(.191,.318),rng.choice(('dde984','c3d788','e2ca84','acca9c')))
                for c,d in [(at(x0,y0),at(x1,y0)),(at(x1,y0),at(x1,y1))]:
                    m=bake.cell(c,2)[0]
                    m.box(xyz(mix(c,d,.5),.019),.214,.135,math.dist(c,d),'938b73',d=twod(c,d))
    # Court layout in the red wall group is illustrative. No school name or interior.
    for u,s in [(104.13,229.28),(104.13,258.5)]:
        ctr=at(u,s)
        span=rect(ctr,AXIS,17.8,27.74)
        if test.index.query(span,predicate='intersects').size:continue
        g=Place(bake,ctr,AXIS,1)
        g.slab(.0,-.049,.0,17.8,27.74,'a65747',9,5.)
        athletics.court(g)
        for k in (-1.,1.):
            for y in (12.3,):test.occupy(at(u,s+y*k),1.21)
def cars(bake,test,rng):
    car_count=0;slots=0
    for u,s,n,d in [(-45.,70.,19,-1),(-48.,186.,19,-1),(-105.2,77.,14,1),
           (-26.7,-382.,9,1),(38.,-211.,13,1),(63.91,-123.,20,-1),
           (24.8,-755.,45,-1),(24.9,-552.,16,-1),(23.3,155.,45,1),
           (-22.,-555.,27,-1),(23.9,528.,24,-1),(22.4,97.,10,-1),
           (-42.,674.,27,1),(21.3,953.,42,1)]:
        for k in range(n):
            p=at(u,s+2.871*k)
            if not test.isfree(p,2.421):continue
            if abs(cross_pos(*p)[1])<129. and abs(u)<37.:continue
            dd=R if d>0 else rev(R)
            static=bake.cell(p,2)
            static[1].rect(p,dd,2.875,5.603,-.046,'918d85',(4.,0.),quad_uv(1.19,2.42))
            for x in [-1.376,1.376]:
                static[1].rect(off(p,dd,x,.0),dd,.081,5.214,-.028,'d8d2bc',(9.,0.))
            slots+=1
            if rng.random()<.71:
                model=rng.choice(['estate','commuter','commuter'])
                vol=rng.uniform(.91,1.061)
                f=polar(dd,rng.uniform(-.034,.034))
                body=rng.choice(CAR_COLOURS+['eceeef','ecedee','f3f3f3'])
                # Keep both end caps away from authored wall faces.
                if not test.isfree(shift(p,f,1.414),1.03) or not test.isfree(shift(p,f,-1.414),1.03):continue
                static.prop(model,xyz(p,-.026),f,vol,with_colour(body))
                for j in (-1.251,0.,1.251):bake.coll(shift(p,f,j),.925*vol,1.582)
                test.occupy(p,.669);car_count+=1
                bake.meta['parking'].append([*pt(p),*pt(f,4),model,body])
    print('文化路 · 车位 / 停放',slots,car_count)
def build(bake,w):
    test=EmptyArea(w,('alleys',))
    rng=random.Random(47089)
    planted_belt(bake,w)
    underpass(bake,w)
    central_court(bake,test,rng)
    rectangle_field(bake,test,rng)
    cars(bake,test,rng)
