"""Driving surfaces: paint, road furniture, traffic lights, bridge structures and road labels."""
from surfaces import *
from props import sign
from signs import road_label
import random
PAINT='e0e1d6'
AMBER='e1ad45'
SPECIAL_CORE=Point(*EAST_HUB).buffer(362).union(Point(*SOUTH_GATE).buffer(288))
def rev(k):return (-k[0],-k[1])
def pavement_y(p):return .15+river_profile(*p)
def road_y(p):return .040+river_profile(*p)
def nearpoint(p,q,r):return (q[0]-p[0])**2+(q[1]-p[1])**2<r*r
def dirat(g,t):
    return twod(g.interpolate(max(0,t-.45)).coords[0],g.interpolate(min(t+.45,g.length)).coords[0])
def directional_poly(g,start,end):
    if end<=start:return []
    return list(substring(g,start,end).coords)
def point_line(g,t):return g.interpolate(max(0.,min(t,g.length))).coords[0]
def paint(bake,a,b,w,col,yadd=0,warp=True):
    if math.dist(a,b)<.03:return
    d=twod(a,b);n=right(d)
    p0,p1=shift(a,n,w*.5),shift(a,n,-w*.5)
    p2,p3=shift(b,n,-w*.5),shift(b,n,w*.5)
    center=(a[0]+(b[0]-a[0])*.5,a[1]+(b[1]-a[1])*.5)
    b0=bake.cell(center,1)[1]
    b0.quad(*[xyz(p,(road_y(p) if warp else .041)+yadd) for p in [p0,p1,p2,p3]],UP,col,(9.,0.),quad_uv(w,math.dist(a,b)))
def along(bake,g,a,b,offset,w,col,repeat=0.,length=0.,add=0):
    if a>=b or b-a<.2:return
    if repeat<.1:
        vs=directional_poly(g,a,b)
        for u,v in zip(vs,vs[1:]):
            n=right(twod(u,v));s=shift(u,n,offset);t=shift(v,n,offset)
            if -630<u[0]<50 and -1900<u[1]<-1130 or -660<v[0]<60 and -1910<v[1]<-1130:
                step=ceil(math.dist(u,v)/3.6)
                for j in range(step):paint(bake,mix(s,t,j/step),mix(s,t,(j+1)/step),w,col,yadd=add)
            else:
                for j in range(max(1,ceil(math.dist(s,t)/110))):
                    tot=max(1,ceil(math.dist(s,t)/110));paint(bake,mix(s,t,j/tot),mix(s,t,(j+1)/tot),w,col,yadd=add)
    else:
        s=a+1.0
        while s<b-.5:
            v=min(s+length,b)
            u0=point_line(g,s);v0=point_line(g,v)
            n=right(twod(u0,v0))
            paint(bake,shift(u0,n,offset),shift(v0,n,offset),w,col,yadd=add)
            s+=repeat
def endpoint(p):return (round(p[0],2),round(p[1],2))
def junctions(roads):
    adj=defaultdict(list)
    for r in roads:
        g=r['g']
        adj[endpoint(g.coords[0])].append((r,dirat(g,0),0))
        adj[endpoint(g.coords[-1])].append((r,rev(dirat(g,g.length)),1))
    return adj
def approach(r,side,adj):
    g=r['g'];p=endpoint(g.coords[-1 if side else 0])
    d=dirat(g,0 if not side else g.length)
    links=adj[p]
    crossing=[]
    for other,tangent,k in links:
        if other['num']==r['num'] or other['kind'] in FOOT:continue
        f=abs(d[0]*tangent[1]-d[1]*tangent[0])
        if f<.31:continue
        crossing.append((other,f))
    if len(links)<3 or not crossing:return .14,False,False,''
    maxrad=max((q['w']*.5+.4)/max(.72,f) for q,f in crossing)
    best=max(crossing,key=lambda x:(x[0]['w']+(0.9 if x[0]['name'] else 0)))[0]
    other=best['name']
    zebra=(not r['walk'] and r['w']>7.4 and best['w']>6.9 and r['kind'] not in ('service','unclassified','residential') and r['num'] not in ROUND_IDS)
    signal=zebra and (r['w']>=8.4 and best['w']>=8.25 or r['name']=='东方大道')
    if r['num'] in (1154,1156,434,435,1193,1194,1202,1206,1281,1282,1272,1273,1149,1148,1147) or r['num'] in ROUND_IDS:zebra=signal=False
    if r['num']==survey.NO or any(t['num']==survey.NO for t,f in crossing):signal=False
    # Real, staggered junctions. The eastbound and westbound stop lines
    # live on different ways. Do not put a stop line across the slip at
    # Jiaotong / Ouya, where the residential access only joins one side.
    legs={434:1,816:1,808:1,851:1,741:1,771:0,773:1,735:1,691:1,726:1,731:1,
          2048:0,2120:1,2052:1,2252:1,2254:1,2128:0,2250:1,2253:1}
    if r['num'] in legs:
        owner=r['num']
        main_legs={434:0,816:0,808:0,851:1,741:1,771:1,773:1,735:2,691:2,726:2,731:2}
        if owner in main_legs:
            hub=[(2024,-1645),(2910,-1517),(3447,-1435)][main_legs[owner]]
            if nearpoint(p,hub,36.):
                zebra=signal=True
                if owner==771: maxrad=6.23
                if owner==808: maxrad=5.16
        elif min(math.dist(p,q) for q in ((5390,-2980),(5344,-2698)))<20.:
            zebra=signal=True
    if r['num'] in (850,853) or nearpoint(p,(2453,-1594),17.):signal=False
    return maxrad+1.05,zebra,signal,other
def mark_cross(bake,r,side,info,keep):
    g=r['g'];w=r['w'];margin,zebra,signal,other=info
    if not zebra or g.length<margin+11.5:return
    s=g.length-margin-2.1 if side else margin+2.1
    p=point_line(g,s)
    d=dirat(g,s);d=d if side else rev(d)
    rightward=right(d)
    n=max(3,int((w-.80)/.85))
    es,es0=culture.cross_pos(*p)
    # Red crossing panels observed at the major intersections E07 00:24,
    # 00:46 and 01:25. The scheme may differ today.
    if abs(es)<33. and min(abs(es0-s) for s in (-392.,.0,928.))<32.:
        bake.cell(p,1)[1].rect(p,d,w-.145,3.863,.033,'a85844',(9.,0.),quad_uv(w/3.,1.18))
    for i in range(n):
        q=shift(p,rightward,(i-(n-1)/2)*.865)
        paint(bake,shift(q,d,-1.74),shift(q,d,1.74),.445,'e3e2d8',.007)
    if r['one'] and not side:return
    pt0=shift(p,d,-3.5)
    half=w*.5-.33
    paint(bake,shift(pt0,rightward,-half if r['one'] else .16),shift(pt0,rightward,half),.358,'e5e4df',.012)
    if g.length>=margin+33.:
        lanes=2 if r['one'] or w>=14 else 1
        for k in range(lanes):
            off0=((-w*.5 if r['one'] else 0.)+(k+.5)*(w if r['one'] else w*.5)/lanes)
            arr=shift(shift(pt0,d,-11.8),rightward,off0)
            paint(bake,shift(arr,d,-1.73),shift(arr,d,1.58),.176,PAINT,.009)
            head=shift(arr,d,1.71)
            for l in (-1,1):paint(bake,head,shift(shift(arr,d,.42),rightward,l*.638),.237,PAINT,.009)
            if r['zone']=='E' and lanes>1 and g.length>=51. and r['kind'] in ('secondary','primary'):
                turn=-1. if k==0 else 1.
                elbow=shift(arr,d,-.1)
                point=shift(elbow,rightward,turn*1.073)
                paint(bake,shift(elbow,d,-.791),shift(elbow,rightward,turn*.523),.174,PAINT,.009)
                paint(bake,shift(elbow,rightward,turn*.41),point,.179,PAINT,.008)
                for sd in (-1.,1.):
                    paint(bake,point,shift(shift(point,rightward,-.496*turn),d,sd*.381),.152,PAINT,.008)
    pole_pos=shift(shift(p,d,-.6),rightward,w*.5+.82)
    if not keep(pole_pos,1.15):
        if not signal:return
        options=[shift(shift(pole_pos,d,t),rightward,extra) for t in (-.84,-1.75,-2.43,.78,-3.2) for extra in (.28,.91,1.24)]
        pole_pos=next((q for q in options if keep(q,.552)),None)
        if pole_pos is None:return
    facing=rev(d)
    if signal:
        phase=int(abs(d[0])<abs(d[1]))
        bake.cell(pole_pos,2).prop('signal'+str(phase),xyz(pole_pos,pavement_y(pole_pos)),facing)
        bake.coll(pole_pos,.155,5.8)
        bake.meta['signals'].append([*pt(pt0),*pt(d,3),phase,r['num']])
        if (1822<p[0]<6200 and abs(p[1]+1645.-(p[0]-2025.)*.151)<75. or 5030<p[0]<5470 and -3060<p[1]<-1740):
            from junctions_east import overarm
            overarm(bake,pole_pos,facing,phase,w,r['one'],r['num'])
    if other and other!='连栾线' and other!=r['name'] and w>=8:
        q=shift(pole_pos,d,-3.2)
        if keep(q,.7) and road_label(other)!=165:
            road_sign(bake,q,facing,road_label(other),1.94 if r['zone']=='W' else 2.1)
def road_sign(bake,p,n,idx,width=2.4,y0=None):
    c=bake.cell(p,2)
    y=pavement_y(p) if y0 is None else y0
    c[0].pole(p[0],p[1],y-.155,3.32,.052,'afb5b2',(1.,0.),7)
    c[0].box(xyz(p,y+2.864),width,.59,.09,'9ea9a9',(1.,0.),n)
    for side in (1,-1):
        d=n if side>0 else rev(n)
        q=shift(p,d,.047)
        sign(c,idx,q[0],y+2.865,q[1],width-.02,.574,.0,d)
    bake.coll(p,.093,3.12)
def gantry(bake,p,d,idx):
    n=right(d);post=shift(p,n,6.1);cell=bake.cell(p,2);b=cell[0]
    y=river_profile(*p)
    b.pole(post[0],post[1],y-.28,8.73,.148,'879497',(1.,0.),8)
    for z in (6.54,7.81):b.beam(xyz(post,y+z),xyz(shift(p,n,-3.36),y+z),.106,'96a29f',(1.,0.),7)
    q=shift(p,d,-.22)
    b.box(xyz(q,y+7.17),6.87,1.95,.18,'819da0',(1.,0.),rev(d))
    q=shift(q,d,-.099)
    sign(cell,idx,q[0],y+7.17,q[1],6.85,1.91,0.,rev(d))
    bake.coll(post,.2,8.24)
def rail(bake,a,b,model='railing',step=2.5,ybase=.16,block=True):
    total=math.dist(a,b);n=twod(a,b);d=right(n)
    pieces=max(1,round(total/step))
    if total<.25:return
    for i in range(pieces):
        q=mix(a,b,(i+.5)/pieces)
        bake.cell(q,2).prop(model,xyz(q,ybase+river_profile(*q)),d,(total/(pieces*step),1.,1.))
    if block:bake.wall(a,b,1.12,'rail')
def bridges(bake,roads,w):
    water=w['water']
    # Parapets stop clear of the through carriageway. In the west some
    # mapped ditches follow roads for a long distance before meeting a
    # transversal bridge. Keep the source stream below the pavement.
    carriage=w['surface']['asphalt'].buffer(.44,quad_segs=3)
    sh.prepare(carriage)
    for r in roads:
        g=r['g']
        if r['num'] in MAIN_BRIDGES:
            bit=LineString(r['bridges'][0])
            a,b=bit.coords[0],bit.coords[-1]
            fwd=twod(a,b);n=right(fwd)
            a=shift(a,fwd,-12);b=shift(b,fwd,12)
            l=math.dist(a,b)
            for k in (-1,1):
                edge=r['w']*.5+r['side']-.25
                start=shift(a,n,edge*k);end=shift(b,n,edge*k)
                rail(bake,start,end)
                c=bake.cell(start,1)
                for j in range(32):
                    u=mix(start,end,j/32);v=mix(start,end,(j+1)/32)
                    top=river_profile(*u)+.14;top2=river_profile(*v)+.14
                    c[1].quad(xyz(u,top-1.0),xyz(v,top2-1.0),xyz(v,top2),xyz(u,top),(n[0]*k,0.,n[1]*k),'9e9c91',(6.,.22),quad_uv(math.dist(u,v)*.21,.42))
            for at in (.165,.376,.603,.835):
                p=mix(a,b,at)
                top=river_profile(*p)-.62
                b0=bake.cell(p,1)[0]
                b0.box(xyz(p,top-.22),14.9,.83,1.629,'8b8a83',d=fwd)
                for dx in (-4.25,4.25):
                    q=shift(p,n,dx)
                    b0.pole(q[0],q[1],-2.7,top+2.5,.76,'a6a498',sides=9)
            p=shift(a,n,r['w']/2+1.15)
            road_sign(bake,p,rev(fwd),168,2.8)
            bake.meta['bridge_spans'].append([r['num'],pt(a),pt(b),15.6])
            continue
        if r['walk'] and r['kind'] in FOOT:continue
        if r['num']==1365:continue # both stone parapets are built in gate_banks
        if not water.intersects(g):continue
        for seg in parts(water.intersection(g),'LineString'):
            if seg.length<1.25:continue
            s0=g.project(Point(seg.coords[0]));s1=g.project(Point(seg.coords[-1]))
            if s1<s0:s0,s1=s1,s0
            s0=max(.05,s0-1.25);s1=min(g.length-.05,s1+1.25)
            if s1<=s0:continue
            for sign0 in (-1,1):
                if r['one'] and sign0==-1 and r['w']>7.0:continue
                x=(r['w']*.5+r['side']-.24)*sign0
                curve=directional_poly(g,s0,s1)
                for a,b in zip(curve,curve[1:]):
                    if math.dist(a,b)<.34:continue
                    n=right(twod(a,b))
                    edge=LineString([shift(a,n,x),shift(b,n,x)])
                    kept=edge.difference(carriage) if carriage.intersects(edge) else edge
                    if kept.length<edge.length-.081:bake.meta['bridge_trim'].append([r['num'],pt(a),pt(b),round(edge.length-kept.length,3)])
                    for piece in parts(kept,'LineString'):
                        if piece.length>.419:rail(bake,piece.coords[0],piece.coords[-1])
            if seg.length>=30 and r['num']!=1335:
                num=round(seg.length/22)
                for j in range(num):
                    p=point_line(g,s0+(s1-s0)*(j+.5)/num)
                    b0=bake.cell(p,1)[0];d=dirat(g,s0)
                    b0.box(xyz(p,-.41),r['w']+2*r['side']-.22,.57,1.4,'948e80',d=d)
                    b0.pole(p[0],p[1],-3.,2.77,.8,'a7a697',sides=8)
    # The actual paired ring is modelled in the release rather than inferred from a dot.
    p=(-118.827,-1789.41)
    box0=bake.cell(p,2)
    box0[0].pole(*p,-.04,.373,30.84,'7a8478',sides=52)
    box0[0].pole(*p,.33,.19,30.21,'61753b',sides=52)
    box0[0].pole(*p,.53,.47,20.73,'536a34',sides=43)
    for j in range(42):
        a=TAU*j/42
        q=(p[0]+22.95*cos(a),p[1]+22.95*sin(a))
        box0.prop('hedge',xyz(q,.34),(cos(a),sin(a)),(1.83,.96,1.7),('d7b17e' if j%3==0 else 'c7d8bc'))
    bake.coll(p,30.45,1.2,'rail')
def run():
    w=worlddata();bake=Bake('streets')
    roads=survey.street_sections(w['roads']);adj=junctions(roads)
    water=w['water'];paving=w['surface']['pave']
    network=w['surface']['asphalt'].buffer(.205)
    sh.prepare(network);sh.prepare(water);sh.prepare(paving)
    obstacles=STRtree([b['g'] for b in w['buildings']])
    posts=defaultdict(list)
    for p in [BIKE,CAR,*[x['spawn'] for x in BOOK]]:posts[(int(p[0]//7),int(p[1]//7))].append(p)
    def keep(p,space=.7):
        pt0=Point(p);x,z=int(p[0]//7),int(p[1]//7)
        if network.contains(pt0):return False
        if water.contains(pt0) and not paving.covers(pt0):return False
        if not LIMIT.covers(pt0):return False
        if not paving.contains(pt0) and obstacles.query(pt0,predicate="dwithin",distance=.46).size:return False
        for i in range(x-1,x+2):
            for j in range(z-1,z+2):
                if any(nearpoint(p,q,space) for q in posts.get((i,j),[])):return False
        posts[(x,z)].append(p)
        return True
    for r in roads:
        i=r['num'];g=r['g'];w0=r['w'];l=g.length
        if r['walk']:continue
        if l<4.5:continue
        start=approach(r,False,adj);end=approach(r,True,adj)
        if l<34.2 and i not in ROUND_IDS and r['zone']=='E':
            # Keep zebra crossings on the perimeter of a combined junction,
            # away from short islands inside the lines of flowing traffic.
            nodes=[adj[endpoint(g.coords[k])] for k in [0,-1]]
            if all(len(a)>=3 and any(s['one'] for s,d,k in a) for a in nodes):
                bake.meta['internal_edges'].append([i,round(l,3),pt(g.centroid.coords[0])])
                continue
        mark_cross(bake,r,False,start,keep)
        mark_cross(bake,r,True,end,keep)
        a=start[0]+(5.65 if start[1] else 0.)
        b=l-end[0]-(5.65 if end[1] else 0.)
        if b-a<4:continue
        if i in ROUND_IDS:
            along(bake,g,.28,l-.28,0,.138,PAINT,5.,2.36)
            continue
        if i==survey.NO:
            # The 2022 high view shows an unstriped service street. Keep
            # turning clearance at each end. Only mark the parking bays.
            continue
        if w0>=7. or r['name'] in ('雪枫路','东方大道'):
            for side in [-1,1]:
                if r['one'] and side==-1:
                    color=AMBER if r['kind'] in ('primary','trunk') else PAINT
                else:color=PAINT
                along(bake,g,a,b,side*(w0/2-.305),.118,color)
            if not r['one']:
                if w0>=12.2:
                    for side in [-1,1]:
                        along(bake,g,a,b,side*.115,.125,AMBER)
                        along(bake,g,a,b,side*(w0/4),.122,PAINT,8.,3.65)
                elif i in (1374,1375):along(bake,g,a,b,0.,.164,'df9436')
                elif w0>9.2:along(bake,g,a,b,0.,.148,AMBER)
                else:along(bake,g,a,b,0.,.133,AMBER,6.6,3.53)
            elif w0>=10.2 and r['kind'] in ('primary','trunk'):
                for side in (-1,1):along(bake,g,a,b,side*w0/6,.125,PAINT,10.,4.15)
            elif w0>=7.:along(bake,g,a,b,0.,.122,PAINT,8.7,3.56)
        if i in (434,435,1282,1281,1193,1156,2313,2321,2272,1202,734,695) and l>149:
            ids={434:161,435:164,1282:160,1281:169,1193:170,1156:164,2313:162,2321:162,2272:166,1202:161,734:160,695:161}
            t=b-min(100.,l*.36);d=dirat(g,t)
            if i not in MAIN_BRIDGES:gantry(bake,point_line(g,t),d,ids[i])
    # Place lamps, bus furniture, litter bins, tactile lines and manhole covers. Street masks
    # eliminate posts that an offset curve would have put inside a side road.
    for r in roads:
        i=r['num'];g=r['g'];l=g.length
        if l<25 or r['kind'] in FOOT or i in ROUND_IDS:continue
        rng=random.Random(stable_seed('lamps'+r['fid']))
        w0=r['w'];is_arterial=r['kind'] in ('trunk','primary','secondary')
        is_west=r['zone']=='W';is_walk=r['walk']
        if is_walk:continue
        if r['kind'] in ('unclassified','service','residential','living_street'):continue
        a,b=approach(r,False,adj)[0],l-approach(r,True,adj)[0]
        if b-a<10:continue
        side_range=[1] if r['one'] else [-1,1] if is_arterial or w0>10 else [1 if i%2 else -1]
        for side in side_range:
            step=rng.uniform(31.,40.) if not is_west else rng.uniform(29.,39.)
            sep=w0*.5+min(r['side']*.52,1.03)
            pos=a+5+rng.random()*8
            while pos<b-1.3:
                if (1376==i or i in (1354,1371,2313,2314,2320,2321)) and pos<4:pos+=step;continue
                p=point_line(g,pos);d=dirat(g,pos);n=right(d)
                q=shift(p,n,side*sep)
                if keep(q,2.05) and not nearpoint(q,DONG_GATE,18.75):
                    facing=n if side==-1 else rev(n)
                    y=pavement_y(q)
                    model='lamp_old' if is_west and r['kind']!='trunk' else 'lamp'
                    bake.cell(q,2).prop(model,xyz(q,y),facing)
                    bake.coll(q,.131,6.)
                    bake.meta['light'].append([*pt(shift(q,facing,1.9)),round(y+(5.31 if model=='lamp_old' else 8.83),2),0])
                    if is_arterial and r['zone']=='E' and rng.random()<.24:
                        q1=shift(q,d,2.3)
                        if keep(q1,1.):
                            bake.cell(q1,3).prop('bin',xyz(q1,y),facing)
                            bake.coll(q1,.37,1.)
                if is_arterial and r['zone']=='E':
                    q2=shift(p,n,side*(w0*.5-.19))
                    if g.length>68:bake.cell(q2,3).prop('duct',xyz(q2,.021+river_profile(*q2)),d)
                pos+=step
            if is_arterial and r['zone']=='E' and not r['one'] and b-a>98 and r['side']>3.5:
                if rng.random()<.32 or i in (2316,2303,2272,582):
                    s=a+(b-a)*rng.uniform(.29,.73);d=dirat(g,s);n=right(d)
                    q=shift(point_line(g,s),n,side*(w0*.5+2.68))
                    if keep(q,3.1):
                        direction=n if side<0 else rev(n)
                        bake.cell(q,2).prop('lamp_bus',xyz(q,.157),direction)
                        bake.wall(off(q,direction,-3.3,-.66),off(q,direction,3.3,-.66),2.8)
                        bake.meta['light'].append([*pt(q),2.58,1])
                        bake.meta['busstop'].append([*pt(q),*pt(direction,4),r['name']])
        if is_arterial:
            s=a+15
            while s<b-8:
                q=edgeline(g,s,w0*.32)
                if not water.covers(Point(q)):bake.cell(q,3).prop('manhole',xyz(q,.018+river_profile(*q)),dirat(g,s))
                s+=rng.uniform(67,98)
        # Medians with railings along two-way, undivided city boulevards.
        if w0>=15.7 and not r['one'] and r['zone']=='E' and b-a>114:
            s=a+18
            while s<b-19:
                end=min(s+48,b-13)
                if end>s+5:
                    pa=point_line(g,s);pb=point_line(g,end)
                    if LineString([pa,pb]).hausdorff_distance(substring(g,s,end))<.5:
                        # A 50 degree bend on Xuefeng Road needs a break in
                        # the centre barrier for the rear axle to clear it.
                        near_bend=Point(4223.25,244.89).buffer(12.2)
                        run=LineString([pa,pb])
                        if i==2315:run=run.difference(near_bend)
                        for bit in parts(run,'LineString'):
                            if bit.length>2.4:rail(bake,bit.coords[0],bit.coords[-1],'circle_guard' if r['kind']!='trunk' else 'fence',3.,.025,True)
                s=end+14
    bridges(bake,roads,w)
    bake.meta['event'].append(['span',-346.,-1496.,'在桥上看沱河','两幅桥面向东北伸去，过了河，眼前就是环岛。沿欧亚路向东可以看到体育馆。'])
    print('Signals',len(bake.meta['signals']),'lights',len(bake.meta['light']),'stations',len(bake.meta['busstop']))
    bake.finish()
if __name__=='__main__':run()
