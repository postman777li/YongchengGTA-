"""永城两条样板街。公共临街外观是基于街道尺度的猜测，门牌、商品和店名为虚构。
A detailed facade is an editable outer layer in front of the adopted footprint.
The rear edge of each extension is clipped against the mapped footprint. All coordinates are metres."""
from architecture import *
from signs import ALL_SIGNS
from posters import print_on,SLATS
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import nearest_points
from pathlib import Path
import csv
import re
import math
import numpy as np
ZD=(.0,1.)
CEMENT=(18.,.0)
ENAMEL=(19.,.0)
WOOD=(7.,.0)
WINDOW=(2.,.0)
RICH=(21.,0.)
METAL=(1.,0.)
DARK='3c4444'
BLACK='242c2f'
ZINC='979e9d'
BEIGE='ddd5c1'
BRASS='ca9b5c'
LIMESTONE='b9b5a9'
TILE_GREY=['b6b6b0','c8c8c4','c2c1b5','c4c5bf','d2d3c8','c3bdae','a3a5a1','b9bab5']
RUBBLE=['afa69c','a39b8a','a4a29e','b6aca0','888982','9a9690']
TRIM=['607279','78604e','4f5354','665449','665044','5a6868','737c77']
VEHICLE_COLOURS=['d8b9a4','e9dfce','bdd3d0','cd312e','65696c','64788a','4e6e68','c17548','784a43','63768f','edb258','f3f3e9']
CAR_COLOURS=['ded7c6','16354c','e7ebf1','666e74','c4c8c7','b42126','999690','5c7086','2c353a','f9f9f8','9fa59c','eceeee','585d60','b4b8b8','34454d']
FLAVOURS=[
 ('花|绿植',16,14,'rackflowers'),('照相|冲印|放映',2,13,'rackbooks'),('文具|书|文印',9,10,'rackbooks'),
 ('焙|蛋糕|面包',10,15,'rackbread'),('水煎|煎包',0,0,'rackbread'),('手工馍|烧饼|馍|栗|红薯|火烧',5,8,'rackbread'),
 ('凉皮|面皮|凉菜',7,2,'rackjars'),('茶|咖啡',34,3,'rackjars'),('冰|豆浆|冷饮|豆花|零食',30,3,'rackjars'),
 ('鲜|果|蔬',32,9,'rackflowers'),('眼镜|鞋|衣|服|裁缝|窗帘|家纺|布艺|童装|棉麻|洗衣',11,11,'rackbags'),
 ('车|五金|杂货|日杂|粮|米|油',4,10,'rackbags'),('汤',18,1,'rackjars'),('理发|美发|发屋',15,13,'rackjars'),
 ('馄饨|水饺',14,12,'rackjars'),('麻辣烫|炒|鱼|烤鸭|家常菜|饭馆|小馆|锅鸡',13,6,'rackjars'),
 ('烩面|面馆|汤面|饼铺',28,7,'rackjars'),('早点|早餐|豆腐',1,4,'rackbread')]
def flavour(index):
    word=ALL_SIGNS[index]
    for pattern,lamp,food,rack in FLAVOURS:
        if re.search(pattern,word):return lamp,food,rack
    return 12,index%16,'rackbags'
def rect(p,n,w,l):return Polygon([off(p,n,x*w/2,z*l/2) for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]])
def polar(d,a):return (cos(a)*d[0]-sin(a)*d[1],sin(a)*d[0]+cos(a)*d[1])
def sidewall(c,p,n,w,y,h,col,ctrl=(0.,0.)):
    c[0].face(p,n,w,y,h,col,ctrl)
def with_colour(c,a=.42):return (*rgb(c)[:3],a)
def axis(a,b):return twod(a,b)
def slide(d,f):return (d[0]*f,d[1]*f)
def access(o,u,v,w,l,t=.158,k=1,col='b0b0ac',base=-.098,steps=True):
    # Lift the stone into a thin slab and retain a walkable top.
    middle=o.pt(u,v)
    o.block(u,(t+base)/2-.009,v,w,t-base-.018,l,tint(col,.837),CEMENT,b=o.f)
    o.mid[1].rect(middle,o.d,w,l,t,col,(float(k),0.),quad_uv(w/3.35,l/3.35))
    if steps:o.bake.meta['steps'].append([*pt(middle,3),*pt(o.d,6),round(w*.5,3),round(l*.5,3),round(t,3)])
def wrap_physical(bake,p,d,l,w,model,y=.159,col='fff',high=.89,group='solid',size=1.,layer=3,vehicle=False):
    c=bake.cell(p,layer)
    c.prop(model,xyz(p,y),d,size,with_colour(col) if vehicle else col)
    delta=max(.01,l*.5-w*.47)
    if l>w*1.34:
        for s in ((-.913,.0,.913) if vehicle and l>1.76 else (-.674,.674)):bake.coll(shift(p,d,s*delta),min(l*.475,w*.52),high+y,group)
    elif w>l*1.32:
        for s in [-.29,.29]:bake.coll(off(p,d,s*w),min(l*.53,w*.41),high+y,group)
    else:bake.coll(p,min(w,l)*.53,high+y,group)
def placard(o,x,y,z,code,rt=.48):
    q=Place(o.bake,o.pt(x,z),o.d)
    q.near.prop('fold_card',xyz(q.p,y),q.d,rt/.536)
    k=rt/.536
    print_on(q.near,code,q.at(.0,y+.69*k,.245*k),q.d,.552*k,.883*k,.14,incline=-.203*k)
    o.bake.coll(q.p,.27*k,y+1.17*k)
def festoon(bake,a,b,drop=.5,spacing=1.85,lanterns=False,colour='3f3b36',thick=.013):
    p,q=xz(a),xz(b)
    m=bake.cell(mix(p,q,.5),2)
    n=max(3,round(math.dist(a,b)/spacing))
    prev=a
    for j in range(1,n+1):
        t=j/n
        point=add(mix(a,b,t),(0.,-drop*4*t*(1.-t),.0))
        m[0].beam(prev,point,thick,colour,sides=5,cap=False)
        if j<n:
            if lanterns:
                m.prop('lantern',add(point,(.0,-.362,.0)),ZD,.701,'fff')
            else:m.prop('street_bulb'+str(j%3),point,ZD,1.12)
        prev=point
def lead(bake,a,b,drop,r=.011,color='262928',n=8,layer=2):
    m=bake.cell(xz(mix(a,b,.5)),layer)[0]
    prev=a
    for k in range(1,n+1):
        t=k/n
        q=add(mix(a,b,t),(0.,-drop*4*t*(1-t),0.))
        m.beam(prev,q,r,color,sides=4,cap=False)
        prev=q

class Frontage:
    def __init__(self,bake,w):
        self.bake=bake;self.world=w
        self.houses=[b['g'] for b in w['buildings']]
        self.index=STRtree(self.houses)
        self.blocks=STRtree([b['g'] for b in w['blocks']])
        self.solid=[]
        self.forbid=w['surface']['asphalt']
        self.foot=w['surface']['foot']
        self.green=w['water']
        for g in (self.forbid,self.foot,self.green,w['surface']['pave']):sh.prepare(g)
        self.items=[]
        self.grid=defaultdict(list)
        self.bays=[]
        self.results=[]
        self.lots=[]
        self.spares=[]
        self.hooks=[]
        for k in ['streets','trees','landmarks']:
            for x,z,r,_,_ in load(BAKE/(k+'.json')).get('posts',[]):self.occupy((x,z),r+.17)
        for b in BOOK:self.occupy(b['spawn'],1.05)
        self.occupy(CAR,2.92)
        self.occupy(BIKE,1.83)
    def occupy(self,p,r):
        self.grid[floor(p[0]/6.),floor(p[1]/6.)].append((p,r))
    def free(self,p,r,avoid=True,special=False):
        x,z=p;k=floor(x/6);j=floor(z/6)
        if sh.contains_xy(self.forbid,x,z) or not special and sh.contains_xy(self.green,x,z):return False
        if avoid and len(self.index.query(Point(p),predicate='dwithin',distance=r+.04)):return False
        for a in range(k-1,k+2):
            for b in range(j-1,j+2):
                if any(math.dist(p,v)<r+t for v,t in self.grid.get((a,b),[])):return False
        return True
    def id_block(self,p):
        i=self.blocks.nearest(Point(p))
        return self.world['blocks'][i]['id']
    def support(self,o,w,l):
        g=rect(o.pt(0,-l*.5),o.d,w,l)
        hits=self.index.query(g,predicate='intersects')
        if len(hits):
            for h in hits:g=g.difference(self.houses[h])
        for s in self.solid[-80:]:
            if g.intersects(s) and g.intersection(s).area>.0004:g=g.difference(s)
        if self.green.intersects(g):g=g.difference(self.green.buffer(.2))
        if self.forbid.intersects(g):g=g.difference(self.forbid.buffer(.14))
        ref=Point(o.pt(0,-.025))
        return max((v for v in parts(g) if v.distance(ref)<.20),key=lambda a:a.area,default=Polygon())
    def available(self,p,n,width,limit=13.):
        # Test a whole frontage, not a single ray. A sole corner of a slanted house may be the limit.
        ref=LineString([off(p,n,-width*.496),off(p,n,width*.496)])
        possible=rect(shift(p,n,-limit*.5),n,width,limit)
        index=self.index.query(possible,predicate='intersects')
        d=limit
        for i in index:
            v=possible.intersection(self.houses[i])
            d=min(d,v.distance(ref))
        return d
    def emit(self,row,side,p,n,width,offset,required,depth,preferred,height,palette,code,idx,corner=0,modern=False,extra=None):
        # Distance, setback, row width and style are separate inputs so a future survey can replace one bay.
        stamp='YC-'+row+('-A' if side<0 else '-B')+'-%03d'%idx
        rng=random.Random(stable_seed(stamp))
        if stamp in ('YC-PF-B-001','YC-HH-A-022'):
            corner=0
            palette='c6c5bb'
            if stamp=='YC-HH-A-022':code=113
            extra=dict(extra or {},awning=False,closed=False,merch=False,apron=False)
        reserve=self.available(p,n,width,offset+depth+.05)
        set0=min(offset,max(required-.02,reserve-preferred))
        q=shift(p,n,-set0)
        clean=reserve-set0
        bay=Place(self.bake,q,n,6)
        g=self.support(bay,width-.01,depth)
        anchor=self.id_block(bay.pt(0,-1.7))
        obj={'id':stamp,'group':row,'block':anchor,'side':side,'p':pt(q,3),'n':pt(n,6),'w':round(width,3),
            'storeys':height,'offset':round(set0,2),'sign':code,'letter':ALL_SIGNS[code],'wall':palette,'corner':corner,'ref':('E03' if modern else 'W03 W04 W05'),'status':'估算开间，原创店名','modern':modern}
        if clean<.38 or g.area<.32*width:
            self.spares.append([stamp,row,pt(p),round(clean,2),'临近原轮廓，保留现有墙线'])
            return None
        self.solid.append(g)
        self.bays.append(obj)
        obj['area']=round(g.area,3)
        obj['depth']=round(clean,2)
        best=min(2.36 if modern else 1.54,clean-.15)
        tall=4.85+(height-1)*3.82 if modern else 3.86+(height-1)*rng.uniform(2.88,3.25)
        if extra and 'h' in extra:tall=extra['h']
        obj['h']=round(tall,3)
        obj['footprint']=line(g.exterior)
        self.bulk(bay,g,width,tall,palette,rng,modern,corner,height,best,code)
        self.shop(bay,width,tall,rng,modern,code,best,corner,obj,extra or {})
        if modern:self.east_windows(bay,width,tall,rng,palette,height,obj,extra or {})
        else:self.west_windows(bay,width,tall,rng,palette,height,obj,best,corner)
        return bay
    def bulk(self,o,g,width,top,palette,rng,modern,corner,stories,depth,code):
        # Closed upper volume. The front has a real inset display window beneath the lintel.
        z0=4.72 if modern else 3.74
        m=o.m
        w=width
        c=tint(palette,.96)
        q=sh.orient_polygons(g)
        o.base[1].poly(q,top,'7d7f7a',(4.,0.),4.27)
        for r in [q.exterior,*q.interiors]:
            for a,b in zip(r.coords,r.coords[1:]):
                seg=math.dist(a,b)
                if seg<.006:continue
                n=left(twod(a,b))
                u,v=mix(a,b,.5);dist=(u-o.p[0])*o.d[0]+(v-o.p[1])*o.d[1]
                expose=n[0]*o.d[0]+n[1]*o.d[1]
                at_front=dist>-.01 and expose>.996
                base=z0-.742 if at_front else -.127
                fill=palette if at_front else tint(palette,.94) if abs(expose)<.05 else tint(c,.916)
                tag=(0.,0.) if modern else ENAMEL
                if top>base:
                    m.quad(xyz(a,base),xyz(b,base),xyz(b,top),xyz(a,top),(n[0],0.,n[1]),fill,tag,quad_uv(seg,top-base))
                self.bake.wall(a,b,top,'wall')
                if not at_front:
                    if seg>1.7:
                        mid=mix(a,b,.5)
                        o.f.box(xyz(mid,top+.072),seg,.206,.141,tint(c,.87),d=n)
                        # Secondary casements in the end walls, respecting party walls.
                        if seg>3.1 and abs(expose)<.64:
                            cols=max(1,round(seg/3.42))
                            for i in range(cols):
                                x=off(mid,n,((i+.5)/cols-.5)*seg,.043)
                                if len(self.index.query(Point(x),predicate='dwithin',distance=.90)):continue
                                for j in range(1,stories):
                                    dy=(top-z0)/(stories-1)
                                    y=z0+(j-.50)*dy
                                    wide=min(1.72,seg/cols*.66)
                                    o.mid[0].box(xyz(x,y),wide+.19,1.88,.125,'5a6664',d=n)
                                    o.mid[0].face(shift(x,n,.068),n,wide,y-.839,1.715,'425d68',(20.,rng.uniform(.15,1.43)))
                                    o.mid[0].box(xyz(shift(x,n,.083),y),.057,1.763,.079,ZINC,METAL,d=n)
        # Back wall, thin returns and ceiling of the window reveal.
        sill=.213
        reveal=min(depth,2.26)
        o.block(0,(sill+z0)/2,-reveal,w,.0+z0-sill,.068,'63544b' if not modern else '4c4a43',b=m)
        for sg in (-1,1):
            o.block(sg*(w*.5-.092),1.49,-reveal/2,.148,3.288,reveal,'c5beb0',b=m)
        o.block(0.,.047,-reveal*.48,w,.29,reveal*1.11,'948c79',b=m)
        o.block(0.,z0-.76,-reveal*.48,w,.116,reveal*1.11,'735943',b=m)
        if corner:
            # Return the fascia over the display glazing of an exposed gable only.
            n=left(o.d) if corner==1 else right(o.d)
            length=.0
            for v in np.arange(.04,10.,.105):
                pp=off(o.p,o.d,corner*(w*.5-.037),-v)
                if not g.contains(Point(pp)):break
                length=v
            if length>1.1:
                length=min(6.853,float(length)-.17)
                turn=Place(o.bake,o.pt(corner*(w*.5+.02),-length*.5),n,2)
                facing='403738' if code%2 else '524740'
                panel=min(5.781,length-.061)
                turn.block(.0,z0-.511,.106,length,.921,.254,facing)
                turn.block(.0,z0-.03,.108,length+.082,.074,.401,ZINC,METAL)
                turn.block(.0,z0-.995,.122,length,.087,.346,tint(palette,.78))
                sign(turn.mid,code if panel>2.511 else 192 if code%2 else 193,*turn.at(.0,z0-.509,.25),panel,.863 if panel>3.05 else .633,.962,n)
                if length>2.488:
                    wid=length-.281
                    turn.block(.0,1.542,.037,wid,2.176,.126,facing)
                    turn.block(.0,1.533,.116,wid-.127,2.017,.046,'233942',WINDOW)
                    turn.block(.0,.485,.142,wid+.074,.266,.261,tint(palette,.839))
                    howmany=max(2,round(wid/1.345))
                    for k in range(1,howmany):turn.block((k/howmany-.5)*wid,1.534,.145,.051,2.051,.075,facing,METAL)
                    turn.block(0.,2.144,.143,wid,.054,.075,facing,METAL)
                    for k in range(howmany):
                        x=wid*((k+.5)/howmany-.5)
                        if k%2==1:print_on(turn.near,64+(code*7+k)%32,turn.at(x,1.44,.171),n,min(.63,wid/howmany*.79),1.238,.42)
                        else:turn.block(x,1.433,.151,wid/howmany-.105,.039,.024,'d7b482')
                    turn.block(.0,.272,.029,wid+.17,.466,.18,'71675b')
                    if not modern:
                        turn.prop('aircon',-(length*.5-.657),.131,z0+.432,.935)
                        turn.prop('water_meter',corner*(length*.5-.164),.115,.119,.625)
                    if length>=3.801 and not modern:
                        turn.prop('canopy'+str((code+1)%4),.0,.055,2.77,(min(1.39,length/4.67),.845,.67),rank=2)
                        turn.light(.0,2.401,.646,3) 
    def shop(self,o,w,top,rng,modern,code,depth,corner,obj,extra):
        nr=o.near;med=o.mid
        edge=w/2
        h=4.67 if modern else 3.68
        entry=3.43 if modern else 2.643
        trim=rng.choice(('303837','4a4036','6e593f','736d63','615953','5e706b')) if not modern else rng.choice(('4a5559','5a5149','26383c','364141'))
        post=rng.choice(['dbd6cc','c1c4bd','c4bdac','7b8080','a39b8c','e3dacb']) if not modern else '8b8980'
        lamp,food,rack=flavour(code)
        variation=rng.random()
        closed=extra.get('closed',variation<.084 and not corner)
        glazing=depth>.61 and not closed
        display=depth>1.055 and not closed
        leftside=rng.choice((-1.,1.))
        doorw=min(1.76 if modern else 1.604,w*.39)
        if doorw<1.153:doorw=min(w*.55,1.23)
        centre=leftside*(edge-.292-doorw*.5)
        panel=-leftside*doorw*.5
        panelw=w-doorw-.518
        glassclr=['5b7378','5d7179','576d66','35494f','3d5359'][code%5]
        shade=extra.get('awning',not modern and (corner!=0 or rng.random()<.56) and not closed)
        mark=rng.choice(['f0d3a4','ffd386','efae6e'])
        if extra.get('apron',True):
            length=extra.get('apron_len',2.75)
            access(o,0,.5*length-.16,w-.012,length,.164+(int(obj['id'][-1])%3)*.002,1 if not modern else 2,'b6b1a8' if not modern else 'd1c8b5')
        if depth>.51:
            step_w=doorw+.345
            o.step(centre,.246,step_w,.501,.271,.157,'a6a095')
            o.detail.box(o.at(centre,.277,.391),step_w-.105,.013,.062,'d0ccc2',METAL,d=o.d)
            o.detail.box(o.at(centre,.281,.172),step_w-.412,.022,.197,'654332' if not modern else '3d5053',d=o.d)
        o.block(0.,.219,.014,w-.104,.183,.191,'a6a498',b=o.f)
        o.block(0,entry+.132,.091,w-.052,.171,.344,trim,b=o.f)
        for sg in (-1,1):
            x=sg*(edge-.128)
            o.block(x,(entry+.257)/2,.012,.245,entry+.224,.32,post,CEMENT,b=o.f)
            o.block(x,.431,.15,.257,.538,.136,tint(trim,1.22),b=o.f)
            o.block(x,entry/2+.208,.195,.047,entry-.026,.092,ZINC if modern else tint(trim,1.24),METAL,b=o.detail)
        # The glazed door, mullions, transom and pull bars all sit in front of the display.
        if glazing:
            med[7].face(o.pt(.0,-.019),o.d,w-.306,.258,entry-.163,glassclr,(0.,.31 if modern else .64))
        else:
            o.block(.0,(entry+.245)/2,-.041,w-.375,entry-.19,.047,'33454b',WINDOW,b=o.f)
        if closed:
            o.block(.0,(entry+.241)/2,.014,w-.462,entry-.232,.084,rng.choice(['9c988a','7b9288','a9b2b5','8c938a']),(6.,43.),b=o.f)
            for y in (.217,.311):o.block(0,y,.084,w-.46,.039,.086,'626861',METAL,b=o.f)
            print_on(nr,99,o.at(-.533,1.598,.069),o.d,.216,.423,.0)
        else:
            max_y=2.311 if not modern else 2.624
            for x in (centre-doorw*.5,centre+doorw*.5,centre):
                o.block(x,entry*.5+.17,.037,.052 if x==centre else .078,entry-.135,.11,trim,METAL,b=o.f)
            n=max(1,round(panelw/(1.291 if modern else 1.036)))
            for j in range(1,n):
                x=panel+((j/n)-.5)*panelw
                o.block(x,(entry+.32)*.5,.031,.049,entry-.206,.108,trim,METAL,b=o.f)
            for y in (.316,max_y,entry+.031):
                o.block(0.,y,.041,w-.381,.065,.101,trim,METAL,b=o.f)
            for s in (-1,1):
                x=centre+s*.119
                for y in (.904,1.421):o.beam((x,y,.022),(x,y,.144),.021,BRASS,METAL,m=o.detail,n=6)
                o.beam((x,.847,.149),(x,1.478,.149),.022,BRASS,METAL,m=o.detail,n=7)
                print_on(nr,96+(0 if s>0 else 1),o.at(centre+s*.273,1.315,.066),o.d,.074,.147,.12)
            o.block(panel,.523,.027,panelw,.309,.116,trim,b=o.f)
            o.block(panel,1.189,.018,panelw,.055,.024,rng.choice(['d7ba79','e3dac7','a88b62','cd5d36']),b=o.detail)
            o.block(panel,1.102,.018,panelw,.017,.026,'d0c9bb',b=o.detail)
            if rng.random()<.80:
                x=panel+(panelw*.5-.398)*(-leftside)
                print_on(nr,48+food if food not in (13,10,11) else rng.randrange(64,96),o.at(x,1.427,.046),o.d,.435,.826,.36)
            if rng.random()<.56:
                print_on(nr,98,o.at(centre-.384,1.81,.032),o.d,.159,.317,.286)
            if display:
                # A shallow scenic display, only the public street is playable.
                y=.243
                if modern:
                    o.block(.0,entry-.222,-depth*.48,w-.283,.081,depth*.91,'d5b98d',b=o.f)
                    for j in range(4):
                        x=w*(j-1.5)*.211
                        o.prop('lamp_drop',x,-depth*.47,entry-.811,.985,rank=3)
                elif code%3:
                    o.prop('lamp_drop',panel,-depth*.52,entry-.554,.938,rank=3)
                if panelw>1.328:
                    o.prop(rack,panel,-depth+.329,y,(min(1.46,panelw/1.671),1.146 if modern else 1.,.88),rank=3)
                    o.block(panel,entry-.282,-depth+.168,panelw-.18,.05,.178,'ffdeaa',(3.,1.86),b=o.f)
                o.prop('register' if food not in (0,15,8,3) else 'patisserie',centre,-depth+.441,y,(.86,.915,.893),rank=3)
                o.block(centre,entry-.41,-depth+.117,doorw*.73,.029,.05,'ffcd7e',(3.,1.12),b=o.f)
            elif glazing:
                print_on(nr,64+code%32,o.at(panel,1.379,-depth+.094),o.d,.734,1.467,.374)
            if not closed and rng.random()<(1. if corner else .63):
                o.light(panel,entry-.17,.468,2 if not modern else 1)
        # Fascia backplate, edge strip and an original Chinese sign.
        hh=1.016 if modern else .883
        yc=h-hh*.5
        o.block(.0,yc,.227,w-.016,hh+.103,.398,trim,b=o.f)
        o.block(.0,h+.068,.19,w+.026,.087,.618,ZINC if modern else tint(post,.84),METAL,b=o.f)
        o.block(.0,h-hh-.046,.277,w-.061,.044,.296,'ecc895',(3.,.971),b=o.f)
        if w>6.56:
            length=min(w-.21,hh*5.915)
            o.block(.0,yc,.433,length+.17,hh-.024,.032,'544637',b=o.f)
        else:length=w-.097
        sign(med,code,*o.at(0.,yc,.462),length,hh-.025,1.164 if not closed else .056,o.d)
        if shade:
            style=extra.get('awning_type',rng.randrange(4))
            o.prop('canopy'+str(style),0,.162,entry+.203,((w-.16)/4.60,.879,1.),rank=2)
        if not modern and (corner or rng.random()<.45):
            x=(edge-.218)*(-1 if not corner and code%2 or corner<0 else 1)
            size=rng.uniform(.55,.76)
            y=h+.296-(.089 if shade else .318)
            if not shade:y-=.133
            z=.934 if not shade else 1.273
            for dz in (-.417,.419):
                o.block(x,y+dz*size*2.,z*.47,.074,.062,z,'484143',METAL,b=o.f)
            o.block(x,y,z,.136,size*2.+.093,size+.076,'493d35',b=o.f)
            for s in (-1,1):
                n=left(o.d) if s>0 else right(o.d)
                print_on(med,lamp,o.at(x+s*.081,y,z),n,size,2.*size,1.12)
        if not modern and (code%5==0 or corner) and not closed:
            for j in [-1,1]:
                x=j*(edge-.487)
                o.block(x,entry-.06,.443,.044,.044,.885,'484139',METAL,b=o.f)
                o.prop('lantern',x,.83,entry-.327,.61,rank=2)
        if not modern and rng.random()<.32:o.prop('water_meter',leftside*(edge-.194),.187,.168,.712,rank=3)
        if extra.get('merch',True):
            self.dressing(o,w,food,rack,modern,panel,leftside,closed,rng,code)
        obj.update(doors=1,shutter=int(closed),display=int(display),awning=int(shade),trim=trim)

    def dressing(self,o,w,food,rack,modern,panel,s,closed,rng,code):
        def scatter(place,offset,z,dims,heading0=0.,col='fff',height=.17,scale0=1.,level=3,avoid=True):
            p=o.pt(offset,z)
            dist=max(dims[0],dims[1])*.493
            if not self.free(p,dist,avoid):return
            self.occupy(p,dist)
            wrap_physical(self.bake,p,polar(o.d,heading0),dims[1],dims[0],place,height,col,dims[2],size=scale0,layer=level)
        if not closed:
            if food in (10,11,13):
                if rng.random()<.45:scatter('rackcloth',panel,.81,(1.58,.714,1.63),rng.uniform(-.13,.09))
                else:scatter('ceramic',panel-s*.52,.558,(.494,.494,.64),scale0=rng.uniform(.73,1.124))
            elif food in [3,9,14] or code in [19,34,35,78]:
                if food==9:scatter('fruit',panel,.949,(1.799,.941,1.05),rng.uniform(-.122,.166))
                elif food==14:
                    for ix in (-1,0,1):
                        scatter('ceramic',panel+.666*ix,.794+rng.uniform(-.097,.132),(.497,.497,.63),scale0=rng.uniform(.67,1.26))
                else:scatter('cooler',panel,.77,(1.15,.778,.92),rng.uniform(-.06,.08))
            elif rng.random()<.58:
                x=panel-s*.331
                p=o.pt(x,1.072)
                if self.free(p,.484):
                    self.occupy(p,.484)
                    placard(o,x,.171,1.072,48+food,rng.uniform(.442,.612))
            if not modern and rng.random()<.34:scatter('stool',panel+s*.684,.832,(.316,.316,.48),rng.uniform(-.72,.6),rng.choice(['b42821','3083bc','ac7843','be3326']))
            if rng.random()<.36:scatter('ceramic',-s*(w/2-.49),.58,(.474,.466,.66),scale0=rng.uniform(.71,1.13))
        else:
            if rng.random()<.56:scatter('dustpan',s*(w/2-.127),.45,(.257,.312,.72),.0)
        if not modern and rng.random()<.25:
            for j in range(rng.randint(1,3)):
                p=o.pt(-s*(w/2-.47),1.24)
                if j==0 and not self.free(p,.414):break
                self.occupy(p,.414)
                o.prop('basket',-s*(w/2-.47),1.24,.17+j*.253,.97,col=rng.choice(('_','3b6a50','9f402a','4d6878')).replace('_','ce873b'),rank=3)
                self.bake.coll(p,.214,.17+(j+1)*.263)
    def west_windows(self,o,w,top,rng,palette,stories,obj,depth,corner):
        wall=tint(palette,.87)
        mat=rng.choice(TRIM)
        frame=rng.choice(('808587','c3c6bc','838982','446365','d2d0c1','a5adae','354449'))
        glass=rng.choice(('3c535f','34525b','485a65','324d53','4e5a5a','4b595e'))
        count=1 if w<4.5 else 2 if w<7.59 else 3
        step=(top-3.742)/max(stories-1,1)
        ac=0
        shade=0
        cable=(rng.random()<.77)
        wd=min(2.383,w/count*rng.uniform(.59,.798))
        if count==1 and w>3.91:wd=min(w*.723,2.913)
        for j in range(1,stories):
            cy=3.75+(j-.5)*step
            hh=min(1.978,step*.63)
            o.block(.0,cy-step*.51,.08,w-.036,.091,.168,wall,b=o.f)
            for k in range(count):
                x=((k+.5)/count-.5)*w
                fy=cy-hh*.5
                o.block(x,cy,.034,wd+.189,hh+.21,.083,tint(palette,.63),CEMENT,b=o.f)
                o.block(x,cy,.079,wd+.091,hh+.102,.048,frame,METAL,b=o.f)
                # Recessed glass, glazed transom and steel channel.
                value=rng.uniform(.10,1.87)
                o.mid[0].face(o.pt(x,.107),o.d,wd,fy,hh,tint(glass,rng.uniform(.819,1.06)),(20.,value))
                o.block(x,fy-.079,.119,wd+.315,.119,.328,'bcbab3',CEMENT,b=o.f)
                o.block(x,cy+hh*.51+.053,.117,wd+.29,.094,.282,wall,b=o.f)
                ng=3 if wd>2.22 or wd>1.57 and rng.random()<.61 else 2
                yy=cy+.246*hh
                for c in range(1,ng):
                    xx=x+wd*(c/ng-.5)
                    o.block(xx,cy,.137,.047,hh+.03,.066,frame,METAL,b=o.f)
                o.block(x,yy,.136,wd+.048,.061,.069,frame,METAL,b=o.f)
                if rng.random()<.28:
                    # Offsetting one sash gives individual flats a different read from the street.
                    dx=x+wd*(.5-.5/ng)
                    skew=polar(o.d,rng.choice([-.282,.247]))
                    lo=off(o.p,o.d,dx,.19)
                    o.near[0].box(xyz(lo,(fy+yy)/2),wd/ng-.018,yy-fy,.068,frame,METAL,d=skew)
                    o.near[0].face(shift(lo,skew,.044),skew,wd/ng-.101,fy+.038,yy-fy-.076,'253938',WINDOW)
                grille=rng.random()<( .64 if j==1 else .26 )
                if grille:
                    o.prop('security',x,.229,cy,((wd+.251)/1.92,(hh+.169)/1.9,1.),rank=3)
                elif rng.random()<.14 and j>1:
                    o.prop('clothesline',x,.183,cy+.577,(min(1.,wd/2.16),1.,1.),rank=3)
                    shade+=1
                if (rng.random()<.50 or corner and k==0) and step>2.716:
                    # An external unit sits under a sill with a short insulated loop and drain.
                    ux=x+(wd-.82)*rng.choice([-.412,.396])
                    uy=fy-.53
                    if uy>4.028 or j>1:
                        o.prop('aircon',ux,.163,uy,rng.uniform(.913,1.084),rank=2)
                        tube(o.detail,[o.at(ux+.335,uy-.132,.404),o.at(ux+.516,uy-.276,.308),o.at(ux+.583,uy-.178,.111),o.at(ux+.582,fy+.29,.026)],.026,'d2cbbb',sides=5)
                        ac+=1
                if rng.random()<.107 and j>=1:
                    o.prop('balcony',x,.569,fy-.095,((wd+.382)/3.16,.91,.81),col='d6c8b2',rank=2)
        # Cast parapet, coping, side drain and grouped cables.
        if stories>1:
            o.block(.0,top+.167,-.047,w-.012,.431,.264,tint(palette,.99),ENAMEL,b=o.f)
            o.block(.0,top+.413,.0,w+.067,.118,.431,tint(wall,.809),CEMENT,b=o.f)
            f0=rng.choice([.36,.47,.58,.744])
            o.block(.0,top-.112,.109,w+.029,.223,f0,wall,CEMENT,b=o.f)
            o.block(.0,top-.253,.175,w-.029,.068,f0+.062,mat,METAL,b=o.f)
            if rng.random()<.52:
                x=(w/2-.139)*rng.choice([-1,1])
                o.beam((x,3.859,.18),(x,top+.041,.18),.051,'cfcfbe',m=o.f,n=8)
                o.beam((x,3.832,.171),(x,3.519,.01),.046,'c9cbb8',m=o.f,n=6)
                for i in range(stories):o.block(x,3.92+step*i,.092,.12,.046,.26,'777c77',METAL,b=o.detail)
            if depth>1.23 and rng.random()<.252:
                o.prop('solar',.0,-1.092,top+.013,.739,rank=2)
            if rng.random()<.081:
                x=w*.18
                o.beam((x,top,-.217),(x,top+2.161,-.217),.027,ZINC,METAL,m=o.f,n=6)
                for i in range(5):
                    y=top+1.372+i*.165
                    o.beam((x-.46+i*.065,y,-.217),(x+.461-i*.065,y,-.217),.016,ZINC,METAL,m=o.detail,n=5)
        if cable:o.prop('shop_wires',0,.152,3.909,(w/5.,1.,1.),rank=2)
        if rng.random()<.62:
            for x in [-w*.304,w*.304]:
                o.prop('door_lamp',x,.231,3.681,.634,rank=3)
        obj.update(window_columns=count,ac=ac,clothes=shade)
    def east_windows(self,o,w,top,rng,palette,stories,obj,extra):
        frame=extra.get('metal','474b49')
        fcol=extra.get('cap','898681')
        glass=extra.get('glazing','405660')
        warm=extra.get('warm','ffd68e')
        pp=int(extra.get('j',0))
        n=max(3,round((w-.428)/1.553))
        div=(w-.513)/n
        dh=(top-4.78)/max(stories-1,1)
        seam=.081
        shade=extra.get('louvres',True)
        chunks=extra.get('var',0)
        for j in range(1,stories):
            bottom=4.78+dh*(j-1)
            window=dh-.86
            y=bottom+.473+window*.5
            o.block(0.,y,.073,w-.327,window+.236,.117,frame,METAL,b=o.f)
            phase=rng.uniform(.22,1.64)
            for i in range(n):
                x=(i-(n-1)/2)*div
                c=tint(glass,rng.uniform(.898,1.119))
                o.mid[0].face(o.pt(x,.139),o.d,div-.05,y-window*.5,window,c,(20.,phase if rng.random()>.19 else 1.37))
                o.block(x-div/2,y,.15,.077,window+.161,.149,frame,METAL,b=o.f)
                if (i+pp)%3==0:
                    o.block(x,y+.029,.166,.052,window,.111,frame,METAL,b=o.f)
                if i%2:
                    o.block(x,bottom+window*.31,.151,div,.057,.118,frame,METAL,b=o.f)
                if shade and i in (0,n-1) and (pp+j)%4!=1:
                    for k in range(4):
                        xx=x+div*((k+.5)/4-.5)
                        o.block(xx,y,.332,.082,window+.251,.401,fcol,METAL,b=o.f)
            o.block(.0,y+window*.228,.196,w-.511,.057,.127,frame,METAL,b=o.f)
            o.block(.0,bottom+.198,.14,w-.036,.376,.443,palette,CEMENT,b=o.f)
            o.block(0.,bottom+.388,.207,w-.066,.081,.519,fcol,METAL,b=o.f)
            if pp%4!=2:
                o.block(0.,bottom+.317,.428,w-.121,.044,.068,warm,(3.,1.26),b=o.f)
            if chunks==1:
                for k in range(5):
                    o.block(.0,bottom-.07+.093*k,.302,w,.047,.262,frame,METAL,b=o.f)
            for sg in (-1,1):
                x=(w/2-.135)*sg
                o.block(x,y,.228,.269,dh+.188,.561,tint(palette,.85),CEMENT,b=o.f)
                o.block(x,y,.521,.089,dh+.044,.113,fcol,METAL,b=o.f)
                for k in range(4):
                    o.block(x,bottom+.233+k*.899,.53,.248,.024,.034,frame,METAL,b=o.detail)
        edge=w*.5
        # Edge fascia and a supported laminated-glass entrance canopy.
        o.block(.0,top+.084,.266,w+.043,.385,1.118,fcol,METAL,b=o.f)
        o.block(.0,top-.185,.367,w-.072,.079,.496,frame,METAL,b=o.f)
        o.block(.0,top-.223,.617,w-.117,.042,.063,warm,(3.,1.35),b=o.f)
        o.block(.0,top+.452,-.117,w-.047,.464,.318,palette,CEMENT,b=o.f)
        o.block(.0,top+.695,-.058,w+.042,.077,.445,frame,METAL,b=o.f)
        if extra.get('roof_box',False) and obj['depth']>=3.6:
            x=0.
            o.block(x,top+.794,-2.24,w*.57,1.585,1.99,'8c928d',CEMENT,b=o.f)
            o.block(x,top+1.618,-2.24,w*.62,.121,2.127,frame,METAL,b=o.f)
            o.block(x,top+.871,-1.207,w*.502,1.03,.095,'3d504f',(6.,18.),b=o.f)
        dep=2.339 if pp%4!=3 else 2.017
        o.block(.0,3.522,.201,w,.185,.38,frame,METAL,b=o.f)
        for sg in [-1,1]:
            x=sg*(edge-.254)
            o.block(x,1.868,.143,.32,3.612,.47,palette,CEMENT,b=o.f)
            for y in [.456,1.338,2.22,3.102]:o.block(x,y,.381,.306,.023,.026,frame,METAL,b=o.detail)
            if extra.get('pillar',False) and sg==1:
                o.block(x,1.819,dep-.374,.394,3.64,.417,palette,CEMENT,b=o.f)
                o.block(x,.432,dep-.374,.444,.53,.471,fcol,METAL,b=o.f)
                self.bake.coll(o.pt(x,dep-.374),.264,3.61)
                self.occupy(o.pt(x,dep-.374),.442)
            else:
                o.beam((x,4.143,.342),(x,3.56,dep-.166),.019,frame,METAL,m=o.f,n=6)
        for j in range(n+1):
            x=(w-.21)*(j/n-.5)
            o.block(x,3.516,dep*.5,.085,.151,dep,frame,METAL,b=o.f)
            if j==n:continue
            dx=(w-.21)/n
            o.mid[7].rect(o.pt(x+dx*.5,dep*.51),o.d,dx,dep,3.591,'577b7d',(0.,.982))
            o.block(x+dx*.5,3.499,.661,dx-.223,.032,.042,'ffdc9c',(3.,1.38),b=o.f)
        o.block(.0,3.533,dep,w-.047,.232,.155,frame,METAL,b=o.f)
        o.block(.0,3.473,dep+.081,w-.182,.056,.026,warm,(3.,1.14),b=o.f)
        obj.update(window_columns=n,ac=int(extra.get('roof_box',False) and obj['depth']>=3.6),clothes=0,awning=1)

    def finish(self):
        from shop_backs import backfill
        backfill(self)
        out=CITY/'edition01'
        self.bake.meta['shops_detail']=self.bays
        self.bake.meta['issues']=self.spares
        fmt=[
         ('编号','id'),('路段','group'),('街区','block'),('方位组','side'),('门面中心米','p'),('法向东南','n'),
         ('宽米','w'),('至路轴米','offset'),('进深余量米','depth'),('面积平方米','area'),('檐高米','h'),('层数','storeys'),
         ('入口组','doors'),('上层窗列','window_columns'),('墙色HEX','wall'),('门框色HEX','trim'),('外机或屋面设备','ac'),
         ('雨棚','awning'),('卷帘放下','shutter'),('挂衣','clothes'),('浅橱窗','display'),('招牌号','sign'),('原创招牌','letter'),
         ('背墙段','rear_walls'),('背后门','rear_service'),('后窗','rear_panes'),('背后外机','rear_units'),('背后管道','rear_drains'),
         ('端头','corner'),('参考代号','ref'),('状态','status')]
        with (out/'样板开间.csv').open('w',encoding='utf-8-sig',newline='') as f:
            wr=csv.writer(f);wr.writerow([k for k,v in fmt])
            for item in self.bays:wr.writerow([item[v] for k,v in fmt])
        with (out/'样板避让.csv').open('w',encoding='utf-8-sig',newline='') as f:
            wr=csv.writer(f);wr.writerow(['候选号','路段','轴线点','余量米','处理']);wr.writerows(self.spares)
        savegeo(out/'frontage.geojson',[dict(g=Polygon(a['footprint']),id=a['id'],block=a['block'],h=a['h'],status=a['status']) for a in self.bays])
        print('开间统计',Counter(e['group'] for e in self.bays),'未放',len(self.spares),'橱窗',sum(e['display'] for e in self.bays))

class Track:
    def __init__(self,start,end):
        self.a,self.b=start,end
        self.len=math.dist(start,end)
        self.d=twod(start,end)
        self.n=right(self.d)
    def pt(self,u,v=0.):return off(self.a,self.n,u,v)
    def row(self,bake,u,v,side=-1,rank=6):
        return Place(bake,self.pt(u,v),slide(self.n,-side),rank)
    def pair(self,p):
        a,b=p[0]-self.a[0],p[1]-self.a[1]
        return a*self.d[0]+b*self.d[1],a*self.n[0]+b*self.n[1]
    def bar(self,bake,a,b,v,w,h,c,code=(9.,.0),rank=2):
        p=self.pt((a+b)*.5,v);bake.cell(p,rank)[1].rect(p,self.n,b-a,w,h,c,code,quad_uv((b-a)/2.,w*.5))
    def occupy(self,f,u,v,r):
        p=self.pt(u,v)
        if f.free(p,r):
            f.occupy(p,r);return True
        return False

class Rows:
    def __init__(self,f,key,pool,modern=False):
        self.f,self.key,self.pool,self.modern=f,key,pool,modern
        self.rng=random.Random(stable_seed('front'+key))
        self.num={1:0,-1:0}
        self.assigned=[]
    def part(self,t,side,a,b,storeys=2,n=None,offset=6.91,required=5.48,depth=7.6,front=1.41,signs=None,settings=None,wrap=0):
        rng=self.rng;f=self.f
        sizes=[]
        if isinstance(n,list):
            sizes=[v*(b-a)/sum(n) for v in n];n=len(sizes)
        if n is None:n=round((b-a)/(6.75 if self.modern else 5.27))
        if not sizes:
            sizes=[(b-a)/n]*n
            if not self.modern:
                for j in range(1,n):
                    dy=rng.uniform(-.436,.451)
                    sizes[j-1]-=dy;sizes[j]+=dy
        prev=a;col=rng.choice(TILE_GREY)
        out=[]
        story=storeys if type(storeys)==int else rng.choice(storeys)
        for j,width in enumerate(sizes):
            first=prev;end=prev+width;u=(first+end)*.5
            if not j%3:
                if not self.modern:col=rng.choice(TILE_GREY)
                if not isinstance(storeys,int):story=rng.choice(storeys)
            corner= (side if j==0 else -side if j==n-1 else 0) if not wrap else wrap
            center=t.pt(u)
            normal=slide(t.n,-side)
            settings0=(settings or {}).copy()
            if signs is not None and j<len(signs):code=signs[j]
            else:
                code=rng.choice(self.pool)
                repeat=0
                while code in self.assigned[-16:] and repeat<25:
                    code=rng.choice(self.pool);repeat+=1
            if self.modern:
                col=settings0.get('stone','cec6b6')
                settings0['j']=j
                settings0['roof_box']=(j%5==2)
                settings0['pillar']=j%2==0
                settings0['apron_len']=3.67
                settings0['merch']=j%2!=0 or code%4==0
            else:
                if not settings0.get('market',False):offset0=rng.uniform(-.213,.26)
                else:offset0=rng.uniform(-.118,.086)
                if j in (0,n-1) and not settings0.get('market'):settings0['awning_type']=code%4
                settings0['h']=3.821+(story-1)*(2.943+.064*((self.num[side]//3)%7))
            self.num[side]+=1
            o=f.emit(self.key,side,center,normal,width,offset+(0 if self.modern else offset0),required,depth,front,story,col,code,self.num[side],corner,self.modern,settings0)
            if o:
                self.assigned.append(code)
                out.append(o)
            prev=end
        return out
A0=(-3068.79,-499.32)
A1=(-3039.88,-610.07)
A2=(-3015.99,-700.17)
A3=(-2974.57,-852.41)
A4=(-2945.83,-955.14)
ARCH_TRACKS=[Track(a,b) for a,b in [(A0,A1),(A1,A2),(A2,A3),(A3,A4)]]
HHW=Track(A0,(-3352.79,-571.68))
HHE=Track(A0,(-2863.2,-443.21))
SHOP_W=[0,1,2,3,4,6,7,8,9,10,12,13,14,15,16,17,18,19,20,21,22,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,56,57,58,59,60,62,63,64,65,66,68,69,70,71,73,74,77,79,83,84,86,87,88,89,91,93,95,97,98,99,103,106,108,109,112,113,114,115,116,117,118,119,120,121,122,123,124,126,127]
SHOP_E=[4,5,8,10,11,12,16,19,21,22,26,28,32,35,40,41,42,45,46,50,51,52,54,55,56,57,58,59,62,65,66,67,68,69,72,74,75,76,77,78,79,80,81,82,85,86,89,90,91,94,95,96,99,100,101,102,103,104,110,111,119,120,126,127]
def old_fronts(f):
    bake=f.bake
    r=Rows(f,'PF',SHOP_W)
    t,p,u,v=ARCH_TRACKS
    print('主街',t.len,p.len,u.len,v.len)
    # At the gate leave an apron and let the serrated line of facades reveal the side openings gradually.
    r.part(t,-1,10.48,21.08,2,[5.5,5.1],offset=7.92,signs=[119,118])
    r.part(t,-1,21.14,46.49,3,[4.81,5.76,4.62,5.1,5.06],offset=6.47,signs=[117,29,113,63,4])
    r.part(t,-1,46.88,65.27,2,4,offset=6.66,signs=[25,8,42,21])
    r.part(t,-1,70.37,106.32,[2,3],7,offset=6.19,signs=[120,10,121,35,50,53,114])
    r.part(t,1,12.82,21.13,2,[3.70,4.61],offset=7.76,signs=[116,35])
    r.part(t,1,21.31,49.52,2,[5.18,4.32,5.04,4.76,4.42,4.49],offset=6.35,signs=[123,41,14,12,124,64])
    r.part(t,1,54.87,77.17,3,4,offset=6.57,signs=[112,21,28,17])
    r.part(t,1,77.29,106.05,[2,3],6,offset=6.48,signs=[11,65,115,30,68,35])
    # The small moat bridge must stay open, including the gap between the railings.
    for sd in [-1,1]:
        r.part(p,sd,8.94,31.03,[2,2,3],4,offset=6.43)
        r.part(p,sd,31.37,48.83,2,3,offset=6.08)
        r.part(p,sd,68.35,86.36,2,3,offset=6.75)
        for a,b,nn in [(7.18,20.69,3),(21.01,48.74,5),(54.08,79.18,5),(79.31,109.62,6),(109.91,148.2,7)]:
            r.part(u,sd,a,b,[2,2,3],nn,offset=6.07 if a>20. else 6.41,required=5.26)
        for a,b,nn in [(9.16,38.,6),(38.1,53.42,3),(58.12,80.13,4),(80.23,96.98,3)]:
            r.part(v,sd,a,b,[2,3],nn,offset=6.23,required=5.14,front=.877)
    r=Rows(f,'HH',SHOP_W)
    # 淮海路 west. Allow for roadside stalls between the kerb and the recessed shop front.
    r.part(HHW,1,14.66,38.79,[2,3],5,offset=8.6,required=7.21,depth=5.73,signs=[14,13,51,23,119],settings={'market':True,'merch':False})
    r.part(HHW,1,47.85,87.99,[2,3],8,offset=10.817,required=9.18,depth=5.9,front=.754,signs=[31,17,112,29,114,88,121,48],settings={'market':True,'merch':False,'apron_len':3.56})
    r.part(HHW,-1,10.78,30.57,[2,3],4,offset=9.67,required=7.71,depth=7.,signs=[8,116,120,118],settings={'market':True,'merch':False})
    r.part(HHW,-1,30.74,54.67,2,5,offset=9.35,required=7.11,depth=6.5,signs=[0,1,56,36,7],settings={'market':True,'merch':False})
    r.part(HHW,-1,65.13,91.3,2,5,offset=10.497,required=8.99,depth=7.,signs=[19,33,66,112,53],settings={'market':True,'merch':False})
    for sd in (-1,1):
        r.part(HHW,sd,94.08,120.12,2,5,offset=8.026,required=6.16,depth=6.21,front=.85,settings={'merch':False,'apron_len':1.69})
        r.part(HHW,sd,121.13,132.28,3,2,offset=8.632,required=6.61,front=.65,settings={'merch':False,'apron_len':1.76})
        r.part(HHE,sd,13.231,36.213,2,4,offset=8.742,required=7.346,front=1.237)
        r.part(HHE,sd,36.514,76.943,[2,3],8,offset=8.23,required=7.34,front=1.333)
    return r
def run():
    w=worlddata();bake=Bake('district')
    f=Frontage(bake,w)
    old_fronts(f)
    old_street(f)
    import paifang_north
    paifang_north.build(f)
    night_market(f)
    east_street(f);northeast(f)
    import xing
    xing.build(f)
    riverside(f)
    f.finish();bake.finish()


def seating(f,p,n,col='b83928',y=.167):
    if not f.free(p,.92):return
    f.occupy(p,.91)
    wrap_physical(f.bake,p,n,.86,.86,'tea_table',y,'fff',.795)
    for x,d in ((-.676,.38),(.689,-.25)):
        q=off(p,n,x,.045)
        wrap_physical(f.bake,q,polar(n,d),.303,.303,'stool',y,col,.452)

def park_bikes(f,t,side,u,v,n=3,rng=None,diagonal=.25,y=.163,rack=False,space=1.025):
    bake=f.bake
    if not rng:rng=random.Random(stable_seed(f'bikes{u},{v}'))
    norm=slide(t.n,side)
    for j in range(n):
        s=u+(j-(n-1)/2)*space+rng.uniform(-.061,.06)
        p=t.pt(s,side*v+rng.uniform(-.065,.085))
        if not f.free(p,.461):continue
        d=polar(norm,diagonal+rng.uniform(-.138,.19)+rng.choice([0.,0.,pi] if not rack else [0.]))
        sol='cycle' if rng.random()<(.54 if rack else .222) else 'moped'
        size0=rng.uniform(.882,1.102)
        wrap_physical(bake,p,d,1.552,.617,sol,y,rng.choice(VEHICLE_COLOURS),1.18,size=size0,layer=3,vehicle=True)
        f.occupy(p,.463)
        if sol=='moped' and rng.random()<.39:
            b=off(p,d,.0,-.69*size0)
            bake.cell(b,3).prop('basket',xyz(b,y+.858*size0),d,(.665,.743,.925),rng.choice(['676961','487269','822121','a52f29']))
    if rack and n>=3:
        for i in range(round(n/3)):
            p=t.pt(u+3*space*(i-(round(n/3)-1)/2),side*(v+.5))
            bake.cell(p,3).prop('bike_rack',xyz(p,y),norm,(space/.75,1.,1.))
def gate_steles(f,t,u,direction):
    # A pair of neighbourhood information markers to one side rather than blocking the arch.
    for k in [-1,1]:
        n=slide(t.d,direction*-1)
        p=t.pt(u,k*5.884)
        if not f.free(p,.397):continue
        o=Place(f.bake,p,n,2)
        o.block(.0,.187,.0,.856,.35,.673,'696450',CEMENT)
        o.block(.0,1.31,.0,.691,2.245,.229,'574438',WOOD)
        o.block(.0,2.471,.0,.839,.083,.409,'504238',WOOD)
        o.block(.0,2.514,.0,.924,.051,.479,'404347',METAL)
        for sg in [-1,1]:
            x=sg*.311
            o.block(x,1.418,.116,.044,2.163,.034,'c89e63',METAL)
        code=112 if direction==1 else 113
        print_on(o.base,code if k<0 else 124,o.at(.0,1.655,.129),o.d,.54,1.219,.356)
        print_on(o.base,124 if k<0 else code,o.at(.0,1.655,-.129),rev(o.d),.54,1.219,.32)
        o.board(175,0.,.755,.133,.595,.179,lit=.79)
        o.coll_box(0,0,.651,.388,2.44);f.occupy(p,.48)
def corner_board(bake,p,n,idx=254):
    o=Place(bake,p,n,2)
    o.block(0.,2.582,.0,1.127,.425,.209,'493c37',WOOD)
    o.board(idx,0.,2.586,.11,1.05,.361,lit=.68)
    for x in [-.443,.443]:o.block(x,2.836,0.,.038,.329,.062,'554330',METAL)
    o.block(0.,3.044,.0,1.333,.07,.129,'513f33',WOOD)
    o.block(0.,3.122,.0,1.485,.094,.546,'3c4546',CEMENT)
    o.block(0.,3.194,.0,1.461,.106,.116,'464c4c',CEMENT)
def alley(f):
    # A continuous small lane found between the actual house polygons, with two right turns.
    t=ARCH_TRACKS[0];bake=f.bake
    ctrl=[(68.58,1.4),(68.96,9.06),(69.35,25.11),(69.45,33.07),(60,33.18),(50,33.62),(38.59,33.91),(37.52,41.97),(22.62,42.3),(8.14,42.73),(4.,42.66)]
    path=[t.pt(a,-b) for a,b in ctrl];g=LineString(path)
    bake.meta['lane'].append(line(g))
    bake.meta['event'].append(['alley',*pt(path[1]),'转身进巷','两边是贴着老墙的院门。顺青石小路拐两个弯，便能回到淮海路夜市。'])
    bake.meta['event'].append(['lane_exit',*pt(path[-2]),'夜市旁的巷口','顺着巷子逆着走，沿院墙拐到北头，右手边就是牌坊街。'])
    border=g.buffer(1.747,join_style='round',cap_style='flat')
    line0=g.buffer(1.435,join_style='round',cap_style='flat')
    c=bake.cell(path[5],2)
    c[1].poly(border,-.051,'91897a',(4.,0.),3.5)
    c[1].poly(line0,-.039,'a5a298',(1.,0.),3.6)
    m=bake.cell(path[5],3)
    rng=random.Random(3368)
    for i in range(14):
        a=g.interpolate(7+i*6.23).coords[0];v=g.interpolate(7.6+i*6.23).coords[0]
        if i%3==1:m.prop('manhole',xyz(a,-.049),twod(a,v),.87,'d4cabc')
    shs=f.index.query(g,predicate='dwithin',distance=6.)
    processed=0
    for ix in shs:
        house=f.world['buildings'][ix]
        poly=sh.orient_polygons(house['g'])
        coords=poly.exterior.coords
        for a,b in zip(coords,coords[1:]):
            d=twod(a,b);n=left(d);length=math.dist(a,b)
            if length<3.06:continue
            p=mix(a,b,.5)
            target=g.interpolate(g.project(Point(p))).coords[0]
            if math.dist(p,target)>4.27:continue
            face=twod(p,target)
            if np.dot(face,n)<.79:continue
            o=Place(bake,shift(p,n,.033),n,2)
            o.block(0,.349,.0,length-.028,.873,.172,'8f8982',BRICK)
            o.block(.0,.784,.026,length-.013,.077,.183,'b3b0a9',CEMENT)
            dx=min(rng.uniform(-.36,.34)*length,length/2-1.)
            width=min(1.966,length-.496)
            wood=rng.choice(('6c3926','56716d','56453b','8a4130','3c4548'))
            o.block(dx,1.222,.071,width+.332,2.692,.186,'67645b',CEMENT)
            o.block(dx,1.146,.153,width,2.391,.111,wood,WOOD)
            for j in range(11):o.block(dx+width*(j-5)/11,1.169,.217,.016,2.276,.029,tint(wood,.64),WOOD,b=o.detail)
            o.block(dx,1.167,.226,.042,2.291,.093,'33261d',WOOD)
            for dy in (.358,1.925):
                o.block(dx,dy,.215,width+.099,.081,.048,'463b35',METAL,b=o.detail)
                for i in range(9):o.detail.sphere(o.at(dx+width*(i-4)/9,dy,.249),.018,.018,.018,'b18b5b',METAL,6,3)
            for s in (-1,1):
                x=dx+s*.144
                ring(o.detail,o.at(x,1.088,.317),xyz(n,0.),.084,.011,'a38352',METAL,12,5)
                o.block(x,1.164,.247,.139,.164,.083,'69563d',METAL,b=o.detail)
                o.block(dx+s*(width*.5+.125),1.272,.19,.164,2.486,.141,'a7a198',BRICK)
                if processed%3==1:o.block(dx+s*(width*.5+.125),1.42,.271,.102,1.703,.015,'9c2722',b=o.detail)
            o.block(dx,2.526,.219,width+.55,.196,.652,'45443a',CEMENT)
            for j in range(14):
                x=dx+(j-6.5)*(width+.56)/14
                o.beam((x,2.74,.0),(x,2.572,.615),.064,'595652',m=o.f,n=6)
            o.block(dx,2.73,.0,width+.72,.126,.201,'6b6b66',CEMENT)
            o.step(dx,.307,width+.281,.491,.097)
            o.block(dx+.674,2.309,.272,.362,.202,.079,'2f5971')
            sign(o.near,253,*o.at(dx+.674,2.312,.318),.326,.153,.0,n)
            o.prop('door_lamp',dx,.28,2.322,.675)
            if processed%2==1:o.light(dx,2.312,.728,3)
            if length>4.5:
                x=dx-1.44 if dx>0 else dx+1.44
                o.prop('water_meter',x,.137,.0,.89)
                o.prop('aircon',x,.088,3.28,.95)
                if f.free(o.pt(x,.613),.33) and g.distance(Point(o.pt(x,.613)))>1.071:
                    o.prop('ceramic',x,.63,-.05,.82);bake.coll(o.pt(x,.63),.21,.601)
            o.coll_box(dx,.16,width+.284,.283,2.53)
            processed+=1
    for p,n in [(t.pt(67.57,-6.612),t.n),(t.pt(7.528,-41.48),rev(t.d))]:
        corner_board(bake,p,n)
    for a,b in zip(path[1:-2],path[2:-1]):
        d=twod(a,b);normal=left(d)
        for i in range(3):
            lead(bake,xyz(shift(a,normal,.92),4.38+i*.122),xyz(shift(b,normal,.92),4.38+i*.122),.381+.041*i,.011)
    for x,z,n in [(68.,24.464,1),(52.09,32.11,-1),(33.271,43.51,-1),(19.89,41.,1)]:
        p=t.pt(x,-z)
        if not f.free(p,.39):continue
        if g.distance(Point(p))<.836:continue
        d=t.d if z>=30 else t.n
        wrap_physical(bake,p,d,1.558,.54,'moped' if n>0 else 'cycle',-.048,'d4b89a',1.15,vehicle=True)
    print('巷子',round(g.length,1),'m',processed,'户门模型')
def old_street(f):
    bake=f.bake
    rng=random.Random(85842)
    a,b,c,d=ARCH_TRACKS
    gate_steles(f,a,8.751,1)
    gate_steles(f,d,d.len-8.882,-1)
    for t in ARCH_TRACKS:
        for side in [-1,1]:
            # Access strips restore the continuous apron between porch and kerb.
            for valid in [(8.8,t.len-8.2)] if t!=b else [(8.8,49.1),(67.9,t.len-7.98)]:
                u,v=valid
                o=t.row(bake,(u+v)*.5,4.934*side,side,2)
                access(o,0.,-.323,v-u,1.972,.159,1,'b5b6ae')
            for i in range(7,int(t.len)-7,7):
                if t==b and 45<i<71:continue
                p=t.pt(i,side*3.273)
                if rng.random()<.43:bake.cell(p,3).prop('duct',xyz(p,.151),t.n,.79,'ded9d2')
            for i in range(12,int(t.len)-7,23):
                if t==b and 45<i<71:continue
                p=t.pt(i,side*2.465+rng.uniform(-.31,.349))
                if rng.random()<.56:bake.cell(p,3).prop('manhole',xyz(p,.044),t.n,.86,'bebcae')
    # Parked e-bikes stay out of the centre strip. A changing mix of small groups instead of a continuous row.
    for t,series in [(a,[(-1,24.681,4),(1,31.66,5),(-1,48.19,3),(1,60.949,2),(-1,79.87,5),(1,84.21,2),(-1,99.62,4)]),
        (b,[(-1,13.19,4),(1,29.75,4),(1,74.32,3)]),
        (c,[(-1,17.68,4),(1,27.97,2),(-1,33.65,5),(-1,66.14,2),(1,84.38,5),(-1,94.24,3),(1,119.41,4),(-1,143.25,2)]),
        (d,[(1,17.52,3),(-1,31.92,2),(1,72.846,4)])]:
        for side,u,n in series:
            park_bikes(f,t,side,u,4.077,n,rng,rng.uniform(-.31,.28),.161,False,1.049)
    for side in [-1,1]:
        o=Place(bake,a.pt(8.334,side*11.21),a.d,2)
        access(o,0.,0.,11.053,4.90,.16,1,'b5b3af')
        park_bikes(f,a,side,9.201,8.855,2,rng,.21,.162,False,1.14)
    # Cropped wall-to-wall light strings and a few overhead service lines.
    for t,positions in [(a,[22.27,45.65,70.22,99.54]),(b,[13.5,76.32]),(c,[13.23,55.56,92.47,127.18]),(d,[19.,76.87])]:
        for i,u in enumerate(positions):
            v=t.pt(u,-6.61);w=t.pt(u+rng.uniform(-1.,1.),6.8)
            festoon(bake,xyz(v,5.23),xyz(w,5.11),drop=rng.uniform(.323,.763),spacing=1.46 if i%2 else .98,lanterns=i%2==1)
        for s in [-1,1]:
            # Small fixed lamps and planting on the pedestrian margins.
            for u in range(13,int(t.len-8),15):
                x=u+1.32*s
                if t==b and 45<u<70:continue
                if t==a and 9<u<20 or t==d and u>80:continue
                p=t.pt(x,s*3.551)
                if not f.free(p,.519):continue
                if rng.random()<.34:
                    bake.cell(p,2).prop('park_lamp',xyz(p,.163),t.d,.864)
                    bake.coll(p,.126,3.42);bake.meta['light'].append([*pt(p),2.833,1])
                elif rng.random()>.47:
                    bake.cell(p,2).prop('bin',xyz(p,.155),slide(t.n,-s),.931)
                    bake.coll(p,.386,1.053)
                else:
                    bake.cell(p,2).prop('ceramic',xyz(p,.156),t.d,1.209)
                    bake.coll(p,.31,.883)
                f.occupy(p,.517)
    for t,side,runs in [(a,-1,[21.66,68.9,104.31]),(a,1,[43.6,77.74,102.1]),(c,1,[20.,52.,91.,144.]),(d,-1,[11.6,47.2,80.4])]:
        old=None
        for u in runs:
            q=t.pt(u,side*4.677)
            if not f.free(q,.312):continue
            c0=bake.cell(q,2)
            c0.prop('street_post',xyz(q,.158),t.n,.892)
            bake.coll(q,.119,7.1);f.occupy(q,.385)
            if old:
                for j in [-1,0,1]:
                    lead(bake,xyz(off(old,t.d,j*.44),6.951),xyz(off(q,t.d,j*.44),6.951),.571+.05*j,.013)
                lead(bake,xyz(old,5.859),xyz(q,5.859),.962,.028)
            old=q
    # Old windows and sign blades can be read from right beside the arch.
    alley(f)
    bake.meta['event'].append(['moat',*pt(BOOK[3]['p']),'护城河','这里是跨过护城河的一小段步行桥。沿路向北，过牌坊街北口便靠近中山街。'])


def night_market(f):
    t=HHW;rng=random.Random(985);bake=f.bake
    # Keep the open road here. In the evenings the strip of paved frontage becomes the market.
    for sd in (1,-1):
        for a,b in ([(13.97,41.7),(45.,89.),(89.,132.)] if sd==1 else [(11.,38.),(38.,61.),(63.,93.),(93.,132.)]):
            o=t.row(bake,(a+b)*.5,sd*8.8,sd,2)
            length=7.164 if sd==1 else 6.63
            access(o,0.,-.05,b-a,length,.158,2,'baa991')
        for a,b in [(14.,38.),(46.,87.)]:
            o=Place(bake,t.pt((a+b)*.5,sd*5.642),t.n,2)
            o.block(0,.167,.0,b-a,.021,.067,'716e5c',b=o.detail)
            o.block(0,.166,.103,b-a,.016,.052,'ceb18a',b=o.detail)
    # Independent wheeled carts, front fascia and serving counter. Depth is under 1.1 metres.
    vendors=[(56.622,7.964,1,'syrup'),(61.164,8.175,1,'noodle_cart'),(66.997,8.46,1,'griddle'),
            (73.326,8.537,1,'syrup'),(80.184,8.402,1,'noodle_cart'),
            (33.949,7.687,-1,'griddle'),(24.144,7.914,-1,'noodle_cart'),(16.113,7.89,-1,'syrup')]
    for j,(u,v,sd,name) in enumerate(vendors):
        n=slide(t.n,-sd)
        o=Place(bake,t.pt(u,v*sd),polar(n,rng.uniform(-.046,.048)),2)
        o.prop(name,.0,.0,.168,1.,rank=2)
        o.coll_box(.0,.0,2.159,1.147,1.146)
        f.occupy(o.p,1.32)
        o.prop('lantern',-.959,.53,1.852,.528,rank=2)
        o.light(.0,1.763,.48,4)
        o.prop('basket',1.354,-.114,.161,.927,col='3e6652',rank=3)
        o.prop('basket',1.354,-.114,.399,.927,col='a35d33',rank=3)
        bake.coll(o.pt(1.354,-.114),.31,.64)
        o.prop('stool',-1.352,-.073,.176,.946,col='cf4034' if j%2 else '3b7897',rank=3)
        bake.coll(o.pt(-1.352,-.073),.18,.582)
        if name=='griddle':
            p=o.pt(-.37,.038)
            bake.meta['fx'].append([*pt(p),1.349,'steam',.64])
            if sd==1:
                bake.meta['event'].append(['buns',*pt(o.pt(-.266,1.331)),'薛湖牛肉水煎包','一面焦黄，一面暄软。煎包挤在平底锅里，出锅配碗热汤。'])
            else:bake.meta['event'].append(['second_stove',*pt(o.pt(-.343,1.368)),'早点出摊','支开小桌、摆上塑料凳。街巷里，一锅一锅地开煎。'])
        elif name=='noodle_cart':
            bake.meta['fx'].append([*pt(o.pt(.056,-.196)),1.571,'steam',.423])
        # Vendor clothing, face and movement are chosen anew by the activity system.
        pp=o.pt(.0,-1.002)
        bake.meta['actor'].append([*pt(pp),.165,*pt(o.d,5),'vendor',j])
    for u,sd,n in [(19.74,-1,0),(28.67,-1,1),(57.562,-1,2),(59.004,1,3),(63.834,1,4),(70.353,1,5),(76.574,1,6)]:
        p=t.pt(u,sd*(7.152 if sd<0 else 7.221))
        seating(f,p,t.d,'bd362c' if n%3!=1 else '2876ab')
    for u,v,sd in [(18.544,7.045,1),(22.461,7.091,1),(27.164,7.123,1),(34.116,7.029,1),(74.58,7.21,-1),(81.39,7.31,-1)]:
        p=t.pt(u,v*sd)
        if not f.free(p,.819):continue
        n=slide(t.n,-sd)
        wrap_physical(bake,p,n,.818,1.857,'fruit' if u%4>1 else 'cooler',.163,'fff',1.04,layer=2)
        f.occupy(p,.922)
        q=shift(p,n,-.78)
        bake.meta['actor'].append([*pt(q),.16,*pt(n,5),'shopper',int(u)%8])
    # Pitched strings appear over stalls, never suspended over driving lanes.
    for sd,runs in [(1,[(49.2,6.182),(63.72,6.216),(78.14,6.52),(88.03,6.402)]),(-1,[(12.2,6.77),(22.29,6.265),(37.46,6.33)])]:
        last=None
        for i,(u,v) in enumerate(runs):
            q=t.pt(u,v*sd)
            o=Place(bake,q,slide(t.n,-sd),2)
            o.beam((0.,.11,0.),(0.,3.881,0.),.042,'6d6256',METAL,m=o.f,n=8)
            o.block(.0,.251,.0,.263,.211,.247,'76726c')
            o.block(.0,3.853,.0,.142,.131,.155,'b5864e',METAL)
            o.prop('lantern',.0,.15,3.439,.685)
            bake.coll(q,.092,3.83);f.occupy(q,.266)
            at0=o.at(.0,3.735,.0)
            if last:
                festoon(bake,last,at0,drop=.481,spacing=.621)
                festoon(bake,add(last,(0.,-.014,.0)),add(at0,(0.,-.021,.0)),drop=.188,spacing=2.84,lanterns=True)
            last=at0
    p=t.pt(41.766,8.867);n=rev(t.n)
    o=Place(bake,p,n,2)
    for x in [-1.933,1.933]:
        o.block(x,1.941,.0,.139,3.881,.174,'634125',WOOD)
        o.block(x,.333,.0,.309,.38,.363,'958b77',CEMENT)
        o.prop('lantern',x,.199,2.912,.764,rank=2)
        bake.coll(o.pt(x),.101,3.84)
    o.block(0.,3.819,.0,4.682,.939,.305,'613c2d',WOOD)
    o.block(.0,4.304,.0,4.931,.13,.581,'4b4742',METAL)
    o.block(.0,4.383,.0,4.847,.052,.601,'c39051',METAL)
    for side in [-1,1]:o.board(189,.0,3.838,.164*side,4.467,.88,side,1.2)
    o.light(.0,3.11,.279,1)
    for u in [25.875,29.219,47.489,54.26,87.724,115.24]:
        side=1 if u<40 or u>80 else -1
        if 43<u<60:continue
        park_bikes(f,t,side,u,6.185,2,rng,.331,.17,False,1.026)
    for sd in [-1,1]:
        for u in [18.998,39.176,67.571]:park_bikes(f,HHE,sd,u,6.583,3,rng,-.23,.163,False,1.039)
    bake.meta['event'].append(['market',*pt(t.pt(53.16,6.732)),'淮海路夜市','沿淮海路往西找热锅和灯笼。老城的淮海路，和新城的淮海大道是两条路。'])


AV=Track((4257.35,19.562),(4915.,125.345))
def crosspath(bake,t,start,end,side,offset=16.5):
    # Boundary lines, dashed centre and a stencil-like bicycle, laid on a contrasting two-way cycle path.
    p=t.pt((start+end)/2,offset*side)
    o=Place(bake,p,t.n,2);w=end-start
    o.mid[1].rect(o.p,o.d,w,3.282,.173,'a46351',(4.,0.),quad_uv(w/4.6,.91))
    for s in (-1,1):t.bar(bake,start,end,offset*side+1.481*s,.095,.182,'e5e0c5')
    for x in np.arange(start+.352,end-.986,3.197):
        t.bar(bake,x,x+1.279,offset*side,.064,.186,'e5dfc9')
    m=bake.cell(p,3)[0]
    col='e1dfc9'
    for x in np.arange(start+4.37,end-3.031,33.02):
        for sg in (-1,1):
            origin=t.pt(x+.348*sg,offset*side+sg*.758)
            def place(a,b):return xyz(off(origin,t.n,a*sg,b*sg),.195)
            for s in (-1,1):
                ring(m,place(s*.479,.151),UP,.238,.029,col,sides=17,slices=4)
            for a,b in [((-.479,.151),(-.261,-.18)),((-.261,-.18),(.25,-.18)),((-.479,.151),(.0,.175)),((-.261,-.18),(.0,.175)),((.0,.175),(.25,-.18)),((.469,.148),(.237,-.215)),((.237,-.215),(.332,-.305)),((-.362,-.21),(-.138,-.21))]:
                m.beam(place(*a),place(*b),.026,col,sides=4)
            for a,b in [((1.212,0.),(2.251,.0)),((1.951,-.202),(2.251,0.)),((1.951,.202),(2.251,.0))]:m.beam(place(*a),place(*b),.048,col,sides=4)
def avenue_parking(f,t,start,count,offset,sd,rng,percent=.75):
    bake=f.bake;a=2.879
    m=bake.cell(t.pt(start,offset*sd),2)[1]
    o=Place(bake,t.pt(start+count*a/2,sd*offset),t.n,2)
    m.rect(o.p,t.n,count*a+.261,5.521,.169,'868580',(4.,0.),quad_uv(count*a/3.,2.))
    col='dad6bd'
    for i in range(count+1):
        p=t.pt(start+i*a,sd*offset)
        m.rect(p,t.n,.085,5.248,.181,col,(9.,0.))
        if i==count:break
        j=start+(i+.5)*a
        p=t.pt(j,sd*offset)
        for s in (-1,1):
            q=t.pt(j+.688*s,sd*(offset+1.718))
            c=bake.cell(q,3)
            c[0].box(xyz(q,.246),.767,.131,.192,'4e514b',d=t.n)
            for l in [-1,1]:c[0].box(xyz(off(q,t.n,.225*l),.281),.12,.071,.197,'f5b549',d=t.n)
        if rng.random()>percent or not f.free(p,1.29):continue
        d=slide(t.n,-sd if rng.random()<.69 else sd)
        d=polar(d,rng.uniform(-.042,.054))
        scale0=rng.uniform(.932,1.058)
        col1=rng.choice(CAR_COLOURS)
        model=rng.choice(['commuter','estate','commuter'])
        bake.cell(p,2).prop(model,xyz(p,.185),d,scale0,with_colour(col1))
        for df in [-1.32,.0,1.32]:bake.coll(shift(p,d,df*scale0),.929*scale0,1.53)
        f.occupy(p,1.27)
        bake.meta['parking'].append([*pt(p),*pt(d,4),model,col1])
        # Compact warm contact shadow, limited to the interior of the tyre footprint.
        m.rect(p,d,1.726*scale0,4.063*scale0,.178,'4c4b48',(4.,0.))
    for s in (-1,1):
        m.rect(t.pt(start+count*a*.5,sd*offset+s*2.575),t.n,count*a,.078,.185,col,(9.,0.))
def urban_bed(f,t,u,v,width,depth=1.38,trees=False,shade=1.,chairs=True):
    p=t.pt(u,v);bake=f.bake
    if not f.free(p,min(1.,width*.217)):return
    rng=random.Random(stable_seed(str(int(u*31.8+v*5.2))))
    o=Place(bake,p,t.n,2)
    o.block(.0,.295,.0,width,.309,depth,'8c8981',CEMENT)
    o.block(.0,.465,.0,width+.09,.082,depth+.097,'bcb7a6',CEMENT)
    o.block(.0,.501,.0,width-.262,.034,depth-.235,'78644c')
    o.coll_box(.0,.0,width,depth,.506)
    n=max(1,round(width/1.025))
    for j in range(n):
        x=width*((j+.5)/n-.5)
        o.prop('shrub' if j%3!=1 else 'flowers',x,.083 if j%2 else -.064,.488,(.948,shade*rng.uniform(.68,1.23),.853),rank=2)
        f.occupy(o.pt(x),.527)
    if trees:
        count=max(1,round(width/6.961))
        for j in range(count):
            x=width*((j+.5)/count-.5)
            o.prop(rng.choice(['plane2','plane0','poplar1','plane1']),x,0.,.432,rng.uniform(.741,.956))
            bake.coll(o.pt(x),.186,6.,'tree')
    if chairs and width>4.72:
        for s in (-1,1):
            x=s*(width*.5-1.284)
            for zz in range(4):
                o.block(x,.524,depth*.5-.111*zz,1.989,.077,.096,'a97a4c',WOOD,b=o.detail)
def post_gate(f,t,u,v,sd,label=178):
    n=slide(t.n,-sd);o=Place(f.bake,t.pt(u,v*sd),n,2)
    for x in (-1.322,1.322):
        o.block(x,1.953,.0,.262,3.94,.378,'5c615f',METAL)
        o.block(x,.391,.0,.35,.468,.448,'a6a392')
        f.bake.coll(o.pt(x),.173,3.95);f.occupy(o.pt(x),.258)
    o.block(.0,3.822,.0,3.61,.894,.351,'393c3a',METAL)
    o.block(.0,4.293,.0,3.761,.112,.452,'a59367',METAL)
    o.board(label,.0,3.829,.186,3.354,.738,lit=1.18)
    o.block(.0,3.332,.0,3.04,.052,.117,'ffdfae',(3.,1.11))
    o.light(.0,3.16,.193,1)
def mall_corner(f):
    # An original two-storey reading room on a chamfered corner. Wide eaves, glazed stair bay and stone returns.
    t=AV;bake=f.bake
    n=twod(t.pt(31.,30.),t.pt(11.,11.))
    o=Place(bake,t.pt(30.,30.),n,6)
    w=19.641
    glass='3b585e';slab='dfd6bf';bronze='93714d';metal='515952';gold='c8a170'
    o.block(0.,5.806,-7.01,w,11.938,14.2,'aaa391',CEMENT)
    o.block(.0,5.53,-6.861,w+.627,11.373,14.531,'45626b',WINDOW)
    o.block(.0,11.842,-5.967,w+2.331,.843,17.466,slab,CEMENT)
    o.block(.0,12.347,-6.281,w+1.91,.211,16.263,bronze,METAL)
    o.block(.0,12.543,-6.584,w+1.66,.289,15.769,slab)
    o.block(.0,12.93,-8.633,12.071,1.496,7.04,'a99b86',CEMENT)
    o.block(.0,13.716,-8.633,12.292,.188,7.288,'756750',METAL)
    o.block(.0,6.044,-6.16,w+1.192,.787,16.136,slab,CEMENT)
    o.block(.0,6.467,-6.342,w+1.111,.115,15.821,bronze,METAL)
    o.block(.0,6.557,-6.405,w+1.167,.089,15.824,gold,METAL)
    for y in (5.648,11.431):
        o.block(.0,y,1.436,w+.812,.091,.117,'ffcb72',(3.,1.564))
        for x in range(-9,10):o.block(x,y-.084,1.026,.521,.055,.827,bronze,METAL,b=o.f)
    # Outer walls include a full-height double-skin lattice and setbacks around the entrance.
    for j in range(-9,10):
        x=j*1.066
        o.block(x,5.793,.595,.096,11.56,.253,metal,METAL)
        if j%3==0 or abs(j)>5:
            o.block(x,5.867,.827,.26,11.63,.48,slab,CEMENT)
            o.block(x,6.203,1.10,.081,10.897,.091,bronze,METAL,b=o.f)
        if abs(j)>4:
            for k in [-.353,.353]:
                o.block(x+k,8.916,.954,.06,4.791,.271,gold,METAL,b=o.f)
    for y in [1.522,3.351,4.774,7.639,9.147,10.137]:
        o.block(.0,y,.573,w+.175,.095,.247,metal,METAL,b=o.f)
    for sg in [-1,1]:
        for j in range(12):
            z=-.322-1.144*j
            o.block(sg*(w/2+.43),5.701,z,.352,11.244,.158,bronze,METAL,b=o.f)
            if not j%3:o.block(sg*(w/2+.51),5.768,z,.725,11.606,.329,slab,CEMENT)
        for y in [1.527,3.347,4.77,7.641,9.151,10.139]:
            o.block(sg*(w/2+.356),y,-6.741,.152,.084,14.164,metal,METAL,b=o.f)
        p=o.pt(sg*(w/2+.718),-6.099)
        d=slide(left(o.d),sg)
        o.f.box(xyz(p,6.083),7.268,1.292,.351,'3c453b',d=d)
        sign(o.mid,205,*xyz(shift(p,d,.187),6.084),6.271,1.101,.971,d)
    for j in range(-2,3):
        x=j*1.189
        o.block(x,2.331,1.139,1.169,3.411,.132,'1d3137',WINDOW)
        for ox in [-.557,.557]:o.block(x+ox,2.331,1.216,.052,3.436,.075,'bca780',METAL,b=o.f)
        o.block(x-.397,2.132,1.311,.045,.635,.098,BRASS,METAL,b=o.f)
    for sg in [-1.,1.]:
        for j in range(3):
            x=sg*(4.002+j*1.94)
            o.block(x,2.89,1.143,1.498,2.68,.146,bronze,METAL)
            print_on(o.mid,64+(j*4+(18 if sg>0 else 2))%32,o.at(x,2.872,1.223),o.d,1.271,2.471,.842)
        for x0 in [3.236,8.84]:
            x=x0*sg
            o.m.pole(*o.pt(x,3.311),.654,4.264,.179,bronze,METAL,14)
            bake.coll(o.pt(x,3.311),.194,4.96)
        o.light(sg*3.267,4.196,2.715,5)
    o.block(.0,4.943,2.299,w+.091,.389,4.339,'71634e',METAL)
    o.block(.0,5.238,2.196,w-.102,.298,4.337,'392e27')
    o.block(.0,4.727,4.214,w-.221,.061,.074,'ffe1a7',(3.,1.26))
    o.block(.0,5.514,4.347,9.631,1.819,.229,'423832',WOOD)
    o.board(205,.0,5.498,4.474,8.319,1.656,lit=1.21)
    o.step(.0,2.149,w+.117,4.354,.69,c='b2ada1')
    for j in range(4):
        o.step(.0,4.528+.391*j,w+.342+j*.221,.403,.626-.13*j,c='bfb9ac')
        o.block(.0,.572-.13*j,4.724+.391*j,w-.143+j*.221,.03,.024,'f8d690',(3.,1.25),b=o.f)
    for sg in [-1,1]:
        for x0 in [5.61,7.42]:
            o.prop('planter',sg*x0,3.47,.704,1.117)
            bake.coll(o.pt(sg*x0,3.47),.46,1.38)
    o.coll_box(.0,-6.868,w+.685,14.587,12.74,'wall')
    bake.wall(o.pt(-8.911,1.16),o.pt(8.911,1.16),5.003,'wall')
    bake.meta['event'].append(['reading',*pt(o.pt(0.,6.133)),'街角书屋','这是一处原创街角门厅。沿东方大道往西过雪枫路，就是人民广场。'])
    bake.meta['feature'].append(['reading',*pt(o.p),'原创街角书屋 · 非实景地标'])
    f.solid.append(rect(o.pt(0.,-6.87),o.d,w+.68,14.52))
def planter_row(f,t,side,uu,v):
    for u in uu:
        p=t.pt(u,v*side)
        if not f.free(p,.441):continue
        wrap_physical(f.bake,p,t.n,.64,1.241,'planter',.165,'fff',.778)
        f.occupy(p,.641)
def east_street(f):
    bake=f.bake;t=AV
    rng=random.Random(47192)
    sets=[dict(stone='cabca3',glazing='355762',metal='3b464c',cap='9c7c5c',var=0),
        dict(stone='c6c2b8',glazing='394d52',metal='425352',cap='636966',var=1,louvres=False),
        dict(stone='ded5c3',glazing='415e6a',metal='343f42',cap='846c52',var=0),
        dict(stone='b8b2a5',glazing='324956',metal='6f6559',cap='9f8b66',var=1),
        dict(stone='b39379',glazing='394849',metal='525555',cap='54554b',var=0,louvres=False)]
    shop=Rows(f,'DF',SHOP_E,True)
    mall_corner(f)
    for side,a,b,cnt,h,off,sty,indices in [
     (-1,22.941,61.385,5,3,29.1,2,[11,55,21,67,82]),
     (-1,61.561,109.21,7,2,29.1,1,[78,80,28,57,72,119,5]),
     (-1,119.48,164.514,6,3,29.54,0,[52,62,35,40,77,103]),
     (-1,165.16,219.46,8,3,29.54,0,None),
     (-1,219.55,246.81,4,2,30.6,3,None),
     (-1,264.29,307.83,6,3,31.12,4,None),
     (-1,308.02,342.67,5,2,31.12,3,None),
     (-1,351.12,398.69,7,3,30.38,2,None),
     (1,49.731,91.44,6,3,29.86,1,[4,54,81,95,32,75]),
     (1,99.671,134.691,5,2,28.69,4,[65,111,57,123,35]),
     (1,150.962,190.91,6,3,29.68,3,None),
     (1,191.22,228.937,5,2,29.68,2,None),
     (1,238.413,282.16,6,2,28.71,2,None),
     (1,282.36,302.79,3,3,28.71,0,None),
     (1,321.09,358.99,5,3,29.34,3,None),
     (1,359.19,401.852,6,3,29.34,4,None)]:
        shop.part(t,side,a,b,h,cnt,off,22.881,14.06,2.45,indices,sets[sty])
    # Match the orientation of 雪枫路 on either side of the central crossing.
    spurs=[Track((4257.35,19.562),(4234.65,169.59)),Track((4257.35,19.562),(4280.68,-118.53))]
    for k,line0 in enumerate(spurs):
        side=-1 if k==0 else 1
        shop.part(line0,side,49.441,88.294,3,5,24.48,18.598,13.03,2.234,settings=sets[2*k+1])
        shop.part(line0,side,95.37,123.217,2,4,23.461,18.483,12.1,2.231,settings=sets[k*2])
        o=line0.row(bake,85.186,19.57*side,side)
        access(o,.0,.0,82.447,15.934,.159,1,'c6c5bc')
        crosspath(bake,line0,32.134,122.514,side,14.22)
        for j in [56.,76.,102.]:urban_bed(f,line0,j,side*17.86,7.32,1.321,True)
        park_bikes(f,line0,side,65.67,17.825,5,rng,.153,.169,True,1.091)
    # Soft plaza connection, retaining the actual signal posts and swept paths of moving vehicles.
    for side in [-1,1]:
        o=t.row(bake,211.69,23.341*side,side)
        access(o,.0,0.,391.384,19.036,.161,1,'bfb9aa')
        o=t.row(bake,18.414,21.511*side,side)
        access(o,0,.0,13.718,15.193,.166,1,'d0cabe')
        o=t.row(bake,28.591,34.525*side,side)
        access(o,0,.0,32.812,12.91,.166,1,'c5beb0')
        crosspath(bake,t,16.418,405.8,side,16.811)
        for x in np.arange(17.,400.,5.66):
            t.bar(bake,x,x+.111,13.867*side,1.322,.179,'a19881')
        for s in (-1,1):
            t.bar(bake,17.,405.02,side*13.72+s*.142,.066,.175,'c3a56e')
        for start,howmany in [(66.,8),(124.,6),(203.,8),(276.,6),(354.,7)] if side<0 else [(76.,5),(107.,8),(177.,7),(248.,6),(329.,6),(373.66,7)]:
            avenue_parking(f,t,start,howmany,21.754,side,rng,.703)
        for j in ([43.77,62.27,92.2,111.26,146.,191.11,233.,261.,304.,344.,382.] if side<0 else [44.,66.,99.39,137.,166.,203.,237.,273.,312.,356.,401.]):
            urban_bed(f,t,j,side*20.284,5.416 if j<80 else 7.737,1.816,True,.84)
        for u in ([24.842,52.15,97.52,153.7,172.,249.02,318.,326.] if side<0 else [29.022,55.,147.,219.,288.,300.,365.54]):
            n=slide(t.n,-side);p=t.pt(u,side*20.422)
            if not f.free(p,.711):continue
            wrap_physical(bake,p,n,.65,1.698,'seat',.172,'fff',.922,layer=2);f.occupy(p,.838)
            for dx in [-1.79,1.79]:
                pp=t.pt(u+dx,side*20.441)
                if not f.free(pp,.563):continue
                wrap_physical(bake,pp,n,.62,1.27,'planter',.17,'eee',.641);f.occupy(pp,.62)
        for u in ([34.85,104.21,160.,183.,241.48,332.434,397.36] if side<0 else [58.55,143.15,213.96,228.07,294.18,365.16]):
            park_bikes(f,t,side,u,20.677,6,rng,.07,.166,True,1.)
        planter_row(f,t,side,[23.,61.,92.,97.,132.,178.,218.,230.,330.,377.,386.],25.46)
        for u in ([59.17,154.12,272.39,347.58] if side>0 else [47.069,117.,194.036,289.,389.03]):
            q=t.pt(u,13.31*side)
            if not f.free(q,.737):continue
            o=Place(bake,q,slide(t.n,-side),2)
            o.prop('banner',0.,.0,.158,.796)
            bake.coll(q,.092,3.524);f.occupy(q,.341)
        for u in ([105.1,261.3] if side<0 else [50.862,308.02]):
            p=t.pt(u,12.768*side)
            o=Place(bake,p,slide(t.n,-side),2)
            o.prop('lamp_bus',.0,.0,.168,.982)
            bake.wall(o.pt(-3.326,-.618),o.pt(3.326,-.618),2.92)
            bake.wall(o.pt(-1.7,-.122),o.pt(1.7,-.122),.642)
            o.light(0,2.69,.2,1)
    # The cycle path continues toward the public square. Only driveable areas on the adopted road are kept.
    for u,side in [(112.9,-1),(144.,1),(314.,1),(252.,-1)]:post_gate(f,t,u,29.71,side)
    t2=Track((4257.356,19.551),(3745.,-57.4))
    for sd in [-1,1]:
        n=slide(t2.n,-sd)
        for a,b in [(17.91,144.8),(147.,257.)]:
            o=t2.row(bake,(a+b)/2,17.51*sd,sd)
            access(o,0.,0.,b-a,6.398,.157,1,'bbb7ab')
            crosspath(bake,t2,a,b,sd,16.433)
        for u in [28.,55.,96.,115.,168.,220.]:
            pp=t2.pt(u,19.61*sd)
            if not f.free(pp,.651):continue
            urban_bed(f,t2,u,19.66*sd,9.617,1.37,u%2==0,.652)
        for u in [42.,85.,142.,237.]:park_bikes(f,t2,sd,u,19.622,4,rng,-.21,.166,False,1.10)
    bake.meta['event'].append(['avenue',*pt(t.pt(25.,12.62)),'东方大道  ·  雪枫路','东方大道双向分幅。轿车停在路口东南侧，向东经文化路、永兴街可以绕街区一圈。'])


def northeast(f):
    # The open setback between the municipal complex and the junction. Parterres
    # and an original bus plaza are approximate replacements for unrecorded ground treatments.
    bake=f.bake;t=AV
    rng=random.Random(921)
    n=t.n
    p=t.pt(-69.,-68.)
    o=Place(bake,p,n,6)
    access(o,.0,.0,111.23,93.48,-.013,1,'b7b2a9')
    for i,(u,v,w,h) in enumerate([(-42.,-38.,48.,19.72),(-90.6,-37.54,31.8,19.54),(-35.2,-72.6,29.7,32.7),(-83.,-72.,44.61,30.1),(-37.,-101.4,35.,12.),(-86.5,-101.5,44.57,12.)]):
        b=Place(bake,t.pt(u,v),t.n,2)
        access(b,.0,.0,w,h,.073,3,'a4b36a')
        for s in (-1,1):
            b.block(s*w*.5,.034,.0,.244,.167,h+.291,'b2aa97',CEMENT)
            b.block(.0,.034,s*h*.5,w+.216,.167,.267,'c7bda7',CEMENT)
            for j in range(ceil(w/2.05)):
                x=(j-.5*(ceil(w/2.05)-1))*1.972
                b.prop('hedge',x,s*(h/2-.575),.097,(1.,.72,.973),1,col='cfdb96' if (j//5)%2==1 else 'ebddc2')
                b.prop('flowers',x,s*(h/2-.328),.193,1.,rank=3)
        for j in range(ceil(w/8.45)):
            x=(j-.5*(ceil(w/8.45)-1))*7.93
            for z in [h/2-3.,-h/2+3.]:
                p0=b.pt(x,z)
                if not f.free(p0,1.19):continue
                f.occupy(p0,1.75)
                b.prop(rng.choice(['poplar0','poplar1','plane1','plane2']),x,z,.061,rng.uniform(.893,1.173))
                bake.coll(p0,.209,7.21,'tree')
        for j in range(34):
            x,z=rng.uniform(-w*.477,w*.477),rng.uniform(-h*.37,h*.37)
            b.prop('groundcover',x,z,.052,rng.uniform(.713,1.51),rank=2)
    for u in (-101.45,-87.67,-79.71,-63.718,-50.29,-37.74,-26.48):
        q=t.pt(u,-24.4)
        if not f.free(q,1.27):continue
        wrap_physical(bake,q,t.n,.552,1.952,'slatbench',.003,'fff',.53,layer=2)
        q=t.pt(u-.94,-25.272)
        wrap_physical(bake,q,t.n,.212,.212,'park_lamp',-.023,'fff',3.691,layer=2)
        bake.meta['light'].append([*pt(q),3.627,1])
    o=Place(bake,t.pt(-69.96,-45.1),n,6)
    for a in np.arange(-1.,1.1,.5):
        o.block(a*1.015,.689,.0,1.006,1.37,.725,'837765',(18.,0.))
    o.block(.0,1.403,.0,5.232,.114,.876,'635d55')
    o.board(195,.0,.716,.372,4.857,1.079,lit=.944)
    o.coll_box(.0,.0,5.13,.851,1.463)
    # A cluster of three wrought wheat stems on the public garden marker.
    for j in range(3):
        u=j-1
        theta=-u*.24
        stem=(cos(theta),sin(theta))
        def wheat(x,y,z):
            return (.66*u+x*stem[0]-y*stem[1],1.386+y*stem[0]+x*stem[1],z-.117*u)
        h=4.86 if j==1 else 4.02
        o.beam(wheat(0.,.0,.0),wheat(0.,h,.0),.063,'c19347',METAL,n=9,r2=.021)
        for k in range(7):
            for sg in [-1,1]:
                a=wheat(.0,h-2.21+.281*k,.0)
                b=wheat(sg*(.45-.031*k),h-1.72+.281*k,.0)
                o.beam(a,b,.148,'ce9b50',METAL,n=10,r2=.034)
        for side in [-1,1]:
            start=wheat(0.,.412,.0)
            end=wheat(side*.675,1.746,.0)
            o.beam(start,end,.082,'b78438',METAL,n=7,r2=.021)
    o.light(.0,1.732,1.52,2)
    bake.meta['feature'].append(['wheat',*pt(o.p),'原创麦穗小品 · 非实景地标'])
    for u in np.arange(-159.,-18.,8.):
        p=t.pt(u,30.64)
        if f.free(p,.55):
            o=Place(bake,p,t.n,2)
            access(o,.0,.0,8.024,12.36,.006,3,'9eac63')
            o.prop('poplar1',0.,2.47,.01,rng.uniform(.87,1.19));bake.coll(o.pt(0.,2.47),.192,6.86,'tree')
            for x in [-2.88,-1.01,1.02,2.84]:
                o.prop('flowers',x,-4.1,.013,1.153)
                o.prop('shrub',x,-3.21,.013,1.123,col='e9baa8')

def pier_pergola(f,u,v):
    p=beach_pt(u,v);o=Place(f.bake,p,BEACH_NORMAL,2)
    o.step(.0,.0,9.85,6.22,.162,-.142,c='85654b')
    for i in range(36):
        x=-4.791+.2738*i
        o.block(x,.174,.0,.263,.042,6.18,'a47b56',WOOD,b=o.detail)
    for x in [-4.2,.0,4.2]:
        for z in [-2.434,2.434]:
            o.block(x,1.927,z,.251,3.564,.238,'674a31',WOOD)
            o.block(x,.496,z,.314,.752,.302,'47443a',METAL)
            f.bake.coll(o.pt(x,z),.145,3.73)
        o.block(x,3.671,.0,.214,.221,6.84,'503927',WOOD)
    for z in [-2.433,2.433]:
        o.block(.0,3.507,z,10.22,.283,.221,'59452d',WOOD)
        o.block(.0,3.359,z,9.6,.073,.151,'ffce92',(3.,1.12))
    for j in range(20):
        x=(j-9.5)*.507
        o.block(x,3.886,.0,.285,.262,6.936,'82603f',WOOD)
    for x in (-2.3,2.3):
        wrap_physical(f.bake,o.pt(x,-1.69),BEACH_NORMAL,.62,2.06,'slatbench',.203,'fff',.53,layer=2)
        o.light(x,3.051,.45,1)
def riverside(f):
    from streets import rail
    bake=f.bake;t=Track(BEACH_ORIGIN,BEACH_END);n=t.n
    rng=random.Random(44621)
    # Walking path across the fictitious game-only beach. Two clear ramps at u=39 and u=93.
    deck=Place(bake,t.pt(73.,-10.41),n,6)
    access(deck,0,.0,112.11,9.648,.024,8,'9b7049')
    for s in (-1,1):
        deck.block(.0,.031,4.77*s,112.05,.093,.136,'604935',WOOD,b=deck.f)
    for i in range(400):
        x=-55.866+.28*i
        deck.block(x,.045,.0,.273,.042,9.445,tint('a77853',rng.uniform(.853,1.136)),WOOD,b=deck.detail)
        if i%8==0:
            for j in (-4.228,-2.226,.0,2.13,4.274):
                deck.detail.pole(*deck.pt(x,j),.062,.01,.019,'5c5344',METAL,5)
    for u1,u2 in [(20.,27.),(50.,62.),(73.,82.),(108.,124.)]:
        a=t.pt(u1,-6.057);b=t.pt(u2,-6.057)
        rail(bake,a,b,model='railing',step=2.44,ybase=.068,block=True)
    for pos in (29.44,48.321,63.58,79.57,106.014,118.8):
        o=Place(bake,t.pt(pos,-7.024),n,2)
        o.prop('ring_stand',.0,.0,.074,.895,q=-1)
        bake.coll(o.p,.277,1.94)
    for pos in (20.,28.71,49.,61.,75.,81.,108.,123.5):
        o=Place(bake,t.pt(pos,-6.188),n,2)
        o.prop('beach_lamp',.0,.0,.064)
        o.light(.0,1.093,.0,3)
        bake.coll(o.p,.145,1.117)
    for u in (23.,31.,50.,59.,73.,78.,108.,119.4):
        p=t.pt(u,-13.392)
        wrap_physical(bake,p,n,.586,2.138,'slatbench',.069,'fff',.502,layer=2)
        for s in [-1,1]:wrap_physical(bake,t.pt(u+1.74*s,-13.39),n,.656,1.19,'planter',.068,'fff',.746)
    for u in [16.177,36.,70.,96.593,126.26]:
        p=t.pt(u,-14.162)
        o=Place(bake,p,n,2)
        o.prop('beach_board',.0,.0,.066,1.)
        bake.wall(o.pt(-.83,.0),o.pt(.83,.0),2.346)
        o.light(.0,2.256,-.862,3)
    # The top of the swim plane sits at the same elevation as the river. Buoys mark its playable limit.
    for i in range(49):
        q=t.pt(25.+i*2.,28.745)
        o=Place(bake,q,n,2)
        o.prop('swim_float',0.,0.,WATER_LEVEL+.013,1.132 if i%3 else 1.406,rank=2)
        if i<48:o.beam((0.,WATER_LEVEL+.034,0.),(2.,WATER_LEVEL+.034,0.),.014,'d89938',m=o.f,n=5)
    for x in (25.,121.):
        for i in range(13):
            q=t.pt(x,2.74+i*2)
            o=Place(bake,q,n,2)
            o.prop('swim_float',0.,0.,WATER_LEVEL+.029,1.13,rank=2)
            o.beam((0.,WATER_LEVEL+.021,0.),(.0,WATER_LEVEL+.021,2.),.011,'b89e76',m=o.f,n=5)
    for x in (9.01,17.02,23.66,121.93,127.81):
        for j in range(4):
            pp=t.pt(x+rng.uniform(-1.22,1.41),rng.uniform(.21,.948))
            bake.cell(pp,2).prop('reed',xyz(pp,WATER_LEVEL-.03),t.n,rng.uniform(.791,1.421))
    # Join the greenway path to the promenade with two short stone walks.
    land=Place(bake,t.pt(72.,-33.15),n,6)
    land.slab(.0,-.055,.0,141.5,36.611,'96ab6f',3)
    land.slab(.0,-.013,-.51,142.317,4.21,'ad644c',4)
    for v in [-2.417,1.397]:land.slab(.0,-.004,v,142.33,.1,'dbdec9',4)
    for u in (39.,91.4):
        o=Place(bake,t.pt(u,-30.58),n,2)
        access(o,0.,.0,5.516,33.838,.021,1,'bcae9e')
        for x in (-2.37,2.37):o.slab(x,.029,0.,.091,33.74,'726c5a',2)
        for s in (-1,1):
            for j in (7.04,13.98):
                p=o.pt(2.218*s,j)
                o.prop('beach_lamp',2.218*s,j,.026,.873)
                bake.coll(p,.102,1.011)
    for u in (17.6,64.3,119.4):
        pier_pergola(f,u,-20.633)
    for u in np.arange(7.,136.,8.6):
        if min(abs(u-91.4),abs(u-39.))<4.:continue
        p=t.pt(u,-27.84)
        if not f.free(p,1.338):continue
        o=Place(bake,p,n,2)
        o.prop('willow' if u<26. or u>100. else 'plane1',0.,0.,-.056,rng.uniform(.862,1.307))
        bake.coll(p,.264,6.41,'tree')
        for j in [-1.561,1.606]:o.prop('shrub',j,.317,-.065,1.387)
        if u%2.46>=1.02:
            pp=o.pt(2.941,-1.865)
            wrap_physical(bake,pp,n,.304,.306,'park_lamp',-.056,'fff',3.721,layer=2)
            bake.meta['light'].append([*pt(pp),3.391,1])
        for zz in [10.53,-12.214]:
            p=o.pt(1.316,zz)
            if min(abs(beach_uv(p)[0]-u0) for u0 in [17.6,64.3,119.4])<5.421 and zz>0.:continue
            if f.free(p,1.05):
                o.prop('plane2' if zz<0. else 'willow',1.316,zz,-.061,rng.uniform(.742,1.113))
                bake.coll(p,.223,6.142,'tree')
    for j in range(180):
        u=rng.uniform(2.,139.19);v=rng.choice((rng.uniform(-42.,-36.9),rng.uniform(-30.,-26.),rng.uniform(-17.2,-15.75)))
        if min(abs(u-91.4),abs(u-39.0))<3.42:continue
        x=t.pt(u,v)
        bake.cell(x,2).prop(rng.choice(('groundcover','groundcover','flowers','bedgreen')),xyz(x,-.046),t.n,rng.uniform(.782,1.315))
    bake.meta['event'].append(['shore',*pt(t.pt(91.4,-14.1)),'沱滨水岸','沿木栈道走下沙滩。水中的浮球圈出虚构游泳区，现实中请遵守水域管理规定。'])
    bake.meta['event'].append(['shore2',*pt(t.pt(39.,-13.7)),'西侧缓坡','向水中走会自动漂浮。按住 Shift 加速，按 R 返回岸上。'])
    bake.meta['feature'].append(['beach',*pt(t.pt(72.,-11.)),'游戏虚构亲水点'])
    bake.meta['swimzone'].append([*pt(BEACH_ORIGIN),*pt(n,7),24.8,121.3,-5.7,29.])
if __name__=='__main__':run()
