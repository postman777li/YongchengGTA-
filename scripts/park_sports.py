"""Playing fields on mapped recreation polygons. No institution names, no
game spawn at a school. Pitch size and linework constrained to usable ground.
"""
from athletics import *
from garden_layout import outline,TRACK_OUT
from shapely import affinity

CHALK='ecead8'
def field_net(g,z,span,height=2.44):
    s=1 if z>0 else -1
    m=g.f
    back=z+s*1.43
    cord='ece8d6'
    for side in (-1.,1.):
        x=span*.5*side
        g.beam((x,-.058,z),(x,height,z),.069,'d7ddd8',METAL,m)
        g.beam((x,-.048,back),(x,-.048,z),.042,'9fa9a5',METAL,m)
        g.beam((x,height*.918,z),(x,height*.918,z+.615*s),.033,CHALK,METAL,m)
        g.beam((x,height*.918,z+.615*s),(x,-.036,back),.029,'babab1',METAL,m)
        g.bake.coll(g.pt(x,z),.096,height)
        g.bake.wall(g.pt(x,z),g.pt(x,back),height*.87,'rail')
    g.beam((-span*.5,height,z),(span*.5,height,z),.068,'dfe5da',METAL,m,n=10)
    g.beam((-span*.5,.012,back),(span*.5,.012,back),.043,'afb8b7',METAL,m)
    g.bake.wall(g.pt(-span*.5,back),g.pt(span*.5,back),height*.8,'rail')
    # Thin diamonds on the back and top surface. Keep them at near LOD.
    n=max(5,round(span/.185))
    def rear(u,t):return u*span,height*(.918-.904*t),z+s*(.615+.815*t+.145*sin(t*pi))
    for j in range(n+1):
        u=j/n-.5
        g.beam((u*span,height,z),rear(u,0.),.009,cord,TEXTILE,g.detail,n=4)
        for k in (0,1,2):
            g.beam(rear(u,k/3),rear(u,(k+1)/3),.009,cord,TEXTILE,g.detail,n=4)
    for k in range(12):
        g.beam(rear(-.5,k/12),rear(.5,k/12),.009,cord,TEXTILE,g.detail,n=4)
        for u in (-.5,.5):
            g.beam((u*span,height*(.918-.904*k/12),z),rear(u,k/12),.009,cord,TEXTILE,g.detail,n=4)
def football(g,width,length,small=False):
    w,l=(min(65.6,width-4.46),min(102.8,length-6.32)) if not small else (min(38.,width-4.06),min(61.6,length-6.07))
    k=min(1.,l/94.,w/60.)
    lanes=10 if not small else 8
    for j in range(lanes):
        t=l/lanes
        g.slab(0.,-.044,(j-(lanes-1)*.5)*t,w+.647,t,'5e9465' if j%2 else '669a65',3,3.79)
    g.slab(0.,-.029,.0,w,.119,CHALK,9)
    arc(g.base[1],g.p,9.15*k,.125,-.028,CHALK)
    arc(g.base[1],g.p,.257,.18,-.026,CHALK)
    for s in (-1.,1.):
        g.slab(.0,-.028,s*l*.5,w+.12,.12,CHALK,9)
        g.slab(s*w*.5,-.027,.0,.12,l,CHALK,9)
        for area,depth in ((40.32,16.5),(18.32,5.5)):
            area*=k;depth*=k
            g.slab(0.,-.027,(l*.5-depth)*s,area+.12,.119,CHALK,9)
            for side in (-1.,1.):
                g.slab(area*.5*side,-.028,(l-depth)*.5*s,.119,depth,CHALK,9)
        u=heading(g.d) if s<0 else heading(g.d)+pi
        arc(g.base[1],g.pt(.0,(l*.5-11.*k)*s),9.15*k,.112,-.026,CHALK,u-.928,u+.928,14)
        arc(g.base[1],g.pt(.0,(l*.5-11.*k)*s),.156,.189,-.026,CHALK,count=12)
        for side in (-1,1):
            p=g.pt(side*w*.5,s*l*.5)
            g.f.pole(*p,-.041,1.51,.022,'efe6d7',METAL,6)
            g.block(side*(w*.5+.19),1.232,s*l*.5,.38,.255,.022,'e16533',TEXTILE,b=g.f)
        field_net(g,s*l*.5,7.32 if not small else 4.662,2.44 if not small else 1.981)
    return w,l
def inner_oval(w):
    yard=next(r for r in w['land'] if r['id'].startswith('fafb86d9'))
    o,width,length,d=outline(yard['g'])
    # Preserve the small building on the eastern edge. Project the interior
    # onto a slightly narrower envelope with six lanes clear of its footprint.
    pos=off(o,d,-6.32,2.28)
    footprint=rect(pos,d,66.03,148.51)
    oval=footprint.buffer(-27.61).buffer(27.6,quad_segs=20)
    return pos,d,oval
def track(bake,w):
    outlines=sorted([g for g in w['land'] if g['class']=='track' and not g['id'].startswith('s2oval-')],key=lambda g:-g['g'].area)
    if len(outlines)!=2 or not outlines[0]['id'].startswith(TRACK_OUT):return
    outer=outlines[0]['g'];pos,d,core=inner_oval(w)
    # The original track has short straight kinks and a turnout at the finish.
    # Draw the entire irregular outer apron, with a smoother inner racing line.
    g=Place(bake,pos,d,1)
    m=g.base[1]
    m.poly(outer,-.061,'a45442',(9.,0.),3.)
    m.poly(core,-.054,'638c5c',(3.,0.),4.6)
    assert outer.covers(core.centroid)
    safer=outer.buffer(-.112)
    smoothed=core
    for i in range(7):
        oval=smoothed.buffer(.147+i*1.108,quad_segs=6)
        white=oval.boundary.buffer(.049,quad_segs=2).intersection(safer.difference(core))
        m.poly(white,-.036,CHALK,(9.,0.),3.)

    for side in (-1,1):
        for j in range(6):
            start=(32.18-2.89*j)*side
            lin=LineString([g.pt(x*side,start) for x in (33.13+j*1.108,34.22+j*1.108)])
            m.poly(lin.buffer(.082,quad_segs=2).intersection(outer.difference(core)),-.029,'eecc79',(9.,0.))
        last=LineString([g.pt(x*side,34.6*side) for x in (33.,39.75)])
        m.poly(last.buffer(.103,quad_segs=2).intersection(outer.difference(core)),-.027,'fff5dd',(9.,0.))
    bake.meta['court_pave'].append([line(outer.exterior),line(core.exterior)])
    bake.meta['runner_track'].append([line(outer.exterior),line(core.exterior)])
def choices(bake,w):
    hulls=STRtree([b['g'] for b in w['buildings']])
    totals=Counter()
    track(bake,w)
    from river_scene import sports
    sports(bake,w)
    import season_fields
    integrated=season_fields.render(bake,w)
    for item in w['land']:
        if item['class']!='pitch':continue
        if item['id'][:8] in integrated:continue
        if item['id'].startswith('e3512826'):continue
        polygon=item['g']
        if polygon.distance(Point(STADIUM))<240:continue
        if not LIMIT.covers(polygon.centroid):continue
        fixes=hulls.geometries.take(hulls.query(polygon,predicate='dwithin',distance=1.5))
        shape0=polygon
        for a in fixes:shape0=shape0.difference(a.buffer(1.61))
        usable=mainpart(shape0)
        ctr,width,length,d=outline(usable)
        adjustment=''
        if item['id'].startswith('fafb86d9'):
            ctr,d,oval=inner_oval(w)
            width,length=61.2,97.3
            usable=rect(ctr,d,width,length)
            adjustment='跑道东缘与一小栋楼重叠，保留楼体并西移内圈和场心。'
        elif len(fixes):
            # One pitch straddles a mapped classroom block. Keep the building,
            # fit smaller courts to a residual rectangle.
            options=[]
            for x in range(-10,11,2):
                for y in range(-21,22,3):
                    p=off(ctr,d,x,y)
                    for a,b in ((18.62,27.01),(20.,30.),(26.,36.),(29.,38.),(31.,40.),(33.,41.)):
                        if a<width and b<length and usable.covers(rect(p,d,a,b)):
                            options.append((a*b,p,a,b))
            if not options:
                totals['重叠待核']+=1
                continue
            _,ctr,width,length=max(options)
            adjustment='与楼体冲突，保留原楼，场地缩入剩余空地。'
        g=Place(bake,ctr,d,1)
        is_big=width>58. and length>84.
        is_mid=width>33. and length>54. and not is_big
        color='538b61' if is_mid or is_big else '527d65'
        g.base[1].poly(usable,-.05,color,(3. if is_big or is_mid else 9.,.0),4.)
        code=item['id'][:8]
        if code=='s2court-':
            adjustment='多时相西侧红绿铺装估绘的临时布局。'
            g.base[1].poly(usable,-.042,'a45444',(9.,0.),3.5)
        if is_big or is_mid:
            size=football(g,width,length,is_mid)
            application='足球场' if is_big else '小足球场'
        else:
            application='多功能球场'
            n=max(1,int(width/17.78))
            rows=max(1,int(length/25.67))
            for j in range(n):
                for k in range(rows):
                    q=g.pt(width*((j+.5)/n-.5),length*((k+.5)/rows-.5))
                    local=Place(bake,q,d,1)
                    if (j+k+stable_seed(code))%4==2 and length/rows>28:
                        tennis(local)
                        totals['网球']+=1
                    else:
                        court(local)
                        totals['篮球']+=1
            size=(width,length)
            for ar in parts(usable):
                bake.meta['court_pave'].append([line(ar.exterior),*[line(j) for j in ar.interiors]])
        for s in (-1,1):
            for t in (-1,1):
                x,z=s*(width*.5-1.04),t*length*.268
                if not usable.buffer(-.413).covers(Point(g.pt(x,z))):continue
                if is_big or is_mid or s*t>0:court_lights(g,x,z,s)
            if width>24:
                for sign0 in (-1,1):
                    p=g.pt(sign0*(width*.5-1.143),s*length*.082)
                    if usable.covers(Point(p).buffer(1.018)):
                        stand_bench(bake,p,right(d) if sign0==1 else left(d))
        bake.meta['pitches'].append(dict(p=pt(ctr),d=pt(d,6),size=pt((width,length)),striping=pt(size),
                application=application,source=item['id'],note=adjustment+'场地面来自土地利用图层，用途、划线、场灯、球架和凳子为推测。'))
        totals[application]+=1
    print('其余球场',totals)

