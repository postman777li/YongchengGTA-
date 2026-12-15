"""Facade placement and roof structures. CNBH-inferred floors stay editable in the ledger."""
from paths import *
from mesh import *
from shapely.ops import split
from shapely.geometry import LineString,Point
import sys
import residences as homes
PALETTES={
'west':('cabda9','d2cabb','ced0c8','afaca5','c5b7a6','c4b7a1','b69e87','b6b5ad','c3c3bb','e0d8c9','d8d7d1','c1bab0','ada69e'),
'east':('cccbc3','ccc7b9','d5d6d0','c8b9a5','dbdbc9','bcb8b1','ceccbf','d7d6cf'),
'flat':('d6cebc','e2d5bb','cdbfa9','c1bfbb','d1cfbd','dcd5c8','c6bda8','c5b6a6','e0dbd0'),
'tower':('dbcdb5','cbbaa3','d6c2a9','d2cab9','cac4bc','cdceca','d4c7b7','cbc7bf','e1dacb'),
'public':('e7dfcf','ddcdb6','ced0cd','d9d2c2','ceccca'),
'office':('abaeab','d6d6ce','c9c6be','dfdfd6'),
'hall':('c1c5c4','b9b8ab','c3c3ba','bdc3c2','afada7','adb4b7')}
WALLSTYLE={'west':0,'east':1,'flat':1,'tower':2,'office':3,'hall':4,'public':5}
SIGN_COUNT=112
def house_color(b,rng):
    typ=b['kind'];sel=rng.choice(PALETTES[typ])
    if typ in ('tower','flat') and not b['front']:
        pos=b['g'].centroid
        sel=random.Random((int(pos.x//150)*541+int(pos.y//150)*719+int(b['floors']))*930).choice(PALETTES[typ])
    if b['road'] in PAIFANG and b['front']:sel=rng.choice(['c3c6c7','d0cfcd','d0d5d5','b6b5b2','d4d2c9'])
    uid=b['id'][:8]
    if uid in survey.ROW_EAST and b['floors']>6:sel=('dfad77','e3af7b','e9b983','e1b079')[stable_seed(uid)%4]
    if uid in survey.ROW_WEST and b['floors']>6:sel=('cebfa8','dbbb9b','dfb07b','d8c7b4')[stable_seed(uid)%4]
    if uid in survey.ROW_END:sel='f0d099'
    if uid in survey.EDGE:sel=survey.EDGE[uid][1]
    if b['zone']=='E' and typ=='tower' and b['block']!='FAR':sel=homes.finish_colour(b)
    if uid in culture.FACADES:sel=culture.FACADES[uid][1]
    return homes.river_survey.house(b) or sel
RED_TILE=('91533e','a9543f','b16449','935744','a5573c','8e5f4b')
TIN_ROOF=('397eae','5eadd0','82c2cf','618c97','74b7b5','5a93c7')
def west_roof(b):
    rr=random.Random(stable_seed(b['id']+'tile'))
    # W12 00:58. Tile in several states of wear, sheet-metal, weathered grey.
    draw=rr.random()
    if draw<.52:return rr.choice(RED_TILE)
    if draw<.853:return rr.choice(TIN_ROOF)
    return rr.choice(('736f68','646d74','64736e','76706b','786b60'))
def roof_prism(roof,wall,g,top,h,cl,code):
    # A gabled roof split at the ridge, using the actual footprint boundary.
    rect=g.minimum_rotated_rectangle
    if rect.geom_type!='Polygon':return False
    corners=list(rect.exterior.coords)[:-1]
    a,b,c=tuple(corners[:3])
    if math.dist(a,b)<math.dist(b,c):a,b=b,c
    u=twod(a,b);v=right(u)
    mid=rect.centroid.coords[0]
    length=math.dist(a,b)
    depth=rect.area/max(length,.01)
    if depth<2 or g.area<10:return False
    sep=LineString([shift(mid,u,-length),shift(mid,u,length)])
    def y(x,z):
        return max(0.,h*(1.-abs((x-mid[0])*v[0]+(z-mid[1])*v[1])*2./depth))
    try:cut=split(g,sep)
    except Exception:return False
    for p in cut.geoms:
        if p.geom_type!='Polygon' or p.area<.08:continue
        ps,ix=tris2(p)
        if len(ix)<3:continue
        sign=1 if (p.centroid.x-mid[0])*v[0]+(p.centroid.y-mid[1])*v[1]>0 else -1
        n=unit((sign*v[0]*2.*h/depth,1.,sign*v[1]*2.*h/depth))
        index=len(roof.v)//3
        for x,z in ps:
            roof.vert((x,top+y(x,z),z),n,((x*u[0]+z*u[1])/3.3,(x*v[0]+z*v[1])/3.3),(5.,float(code)),rgb(cl))
        roof.ix.extend(i+index for i in ix)
        q=sh.orient_polygons(p)
        pts=list(q.exterior.coords)
        for s,t in zip(pts,pts[1:]):
            step=twod(s,t);out=left(step);hs=y(*s);ht=y(*t)
            if max(hs,ht)<.06 or sep.distance(Point(s))<.001 and sep.distance(Point(t))<.001:continue
            wall.quad(xyz(s,top-.015),xyz(t,top-.015),xyz(t,top+ht),xyz(s,top+hs),(out[0],0.,out[1]),tint(cl,.86))
    # Cut the ridge against the actual outline, including courtyards.
    ridge_color=tint(cl,1.157 if code!=2 else .865)
    for seg in parts(g.intersection(sep),'LineString'):
        if seg.length<1.15:continue
        p,q=seg.coords[0],seg.coords[-1]
        wall.beam(xyz(p,top+h+.015),xyz(q,top+h+.015),.092 if code==1 else .061,ridge_color,(18.,0.) if code!=2 else (1.,0.),6)
    return True
def closeto(w):
    return LineString([(-3108,-344),(-3069,-499),(-3040,-610),(-3016,-700),(-2974,-852),(-2946,-955)]).distance(w)<20
def make(bake,b,road,flag,palette=True):
    if b.get('facade2'):return
    if b['kind'] in ('arena','gov','gate_side'):return
    if b['kind']=='business':
        import cbd_scene
        return cbd_scene.building(bake,b['id'])
    rng=random.Random(stable_seed(b['id']))
    g=b['g'];pos=g.centroid.coords[0];h=b['h'];floors=b['floors'];typ=b['kind']
    cols=house_color(b,rng);color=rgb(cols)
    far=b['block']=='FAR'
    area=g.area
    tall=h>21.5
    outside=not b['front']
    # Rooftops retain distant silhouettes. Near-facing ledges are separately batched.
    cell=bake.cell(pos,0)
    med=bake.cell(pos,2) if not far else None
    walls=cell[2];roof=cell[1];hard=cell[0]
    seed=rng.randrange(1,193)
    rowhome=b['id'][:8] in survey.ROW_FLOORS and tall
    eastern=b['zone']=='E' and not far and (typ=='tower' or (b['id'][:8] in culture.FACADES or b['id'][:8] in homes.river_survey.PLAIN) and typ=='flat')
    style=6 if rowhome else 7 if eastern and typ=='tower' else 8 if eastern else WALLSTYLE[typ]
    ground=-.32
    pitch=b['roof'] and area>=34 and not far
    roofcol=rng.choice(('8b8d88','828684','93897b','979187','878681','a19b8f','9a958f'))
    if pitch:roofcol=rng.choice(('6a7070','777673','736f68','6d6f6d','8e5f4b','646d74','657986','787972'))
    if pitch and typ=='west':roofcol=west_roof(b)
    if typ=='hall':roofcol=rng.choice(('89999d','5c829e','9a9e9e','989e9d','517999','6b8690','758d9d','b0b1aa'))
    if not pitch and typ in ('flat','tower'):roofcol=rng.choice(('98948b','b1ada3','a5a29e','967e6b','8a8983'))
    if b['id'][:8] in survey.BLUE_ROOF:roofcol='64b5cd'
    if b['id'][:8] in ('ac7c57c5','ba598f8d','f6def760','7994ea1c','9e34fbd5','f7669d9e'):roofcol='91533e'
    if pitch and b['zone']=='E' and typ!='hall':roofcol=culture.eastern_roof(b)
    if b['id'][:8] in homes.river_survey.BLUE:roofcol='80a7bc'
    if b['id'][:8] in homes.river_survey.BANK:roofcol='a6b2ae'
    roofcode=culture.tile_code(roofcol) if b['zone']=='E' else 1 if roofcol in RED_TILE else 2 if roofcol in TIN_ROOF else 0
    if not pitch or not roof_prism(roof,hard,g,h,min(2.,max(.70,math.sqrt(area)*.105)),roofcol,roofcode):
        roof.poly(g,h,roofcol,(4.,0.),6.0)
        pitch=False
    hip=homes.has_hips(b) if eastern else False
    if hip:homes.hip_caps(hard,roof,med,b)
    if not pitch and typ in ('tower','flat','office','public') and area>115 and not far:
        notches=[]
        centers=[g.representative_point().coords[0]]
        if g.area>700:centers.append(g.centroid.coords[0])
        for j,pt0 in enumerate(centers):
            radius=Point(pt0).distance(g.boundary)
            if radius<1.15 or j==1 and math.dist(centers[0],centers[1])<8:continue
            d=twod(g.exterior.coords[0],g.exterior.coords[1])
            notches.append((pt0,min(radius,4.33)))
            w=min(radius*1.05,6.7);depth=min(radius*1.05,4.4);height=3.4 if tall else 2.25
            if hip:
                if rng.random()<.78:rng.uniform(.72,1.03)
                continue
            hard.box(xyz(pt0,h+height*.5),w,height,depth,tint(color,.87),d=d,bottom=False)
            med[0].box(xyz(pt0,h+height+.085),w+.4,.19,depth+.4,'847f76',d=d)
            if rng.random()<.78:
                p=off(pt0,d,1,0)
                med.prop('roof_tank',xyz(p,h+height+.2),d,rng.uniform(.72,1.03))
        if typ in ('tower','office','public') or b['zone']=='E' and area>=321 and stable_seed(b['id']+'climate')%4==0:
            if hip:homes.cap_service(hard,med,b,cols)
            else:homes.flat_roof(hard,med,b,cols,notches)
    per=0
    text_id=stable_seed(b['id']+'sign')%SIGN_COUNT
    span=rng.uniform(3.18,4.0) if not typ=='hall' else rng.uniform(4.1,5.7)
    trims=rng.choice(('5d6262','817b70','8f887c','898576','a39885','64676a'))
    proof=flag and road is not None
    portals=[]
    for ringg in (g.exterior,*g.interiors):
        vv=list(ringg.coords)
        for u,v in zip(vv,vv[1:]):
            length=math.dist(u,v)
            if length<.012:continue
            along=twod(u,v);n=left(along)
            mid=((u[0]+v[0])/2,(u[1]+v[1])/2)
            cc=max(1,round(length/span))
            is_shop=False
            if road is not None and b['front'] and length>=3.25 and per<3 and typ not in ('hall','public') and b['land'] not in ('school','hospital','kindergarten'):
                nearest=road['g'].interpolate(road['g'].project(Point(mid))).coords[0]
                diff=twod(mid,nearest);dist=math.dist(mid,nearest)-road['w']*.5
                facing=n[0]*diff[0]+n[1]*diff[1]
                is_shop=facing>.67 and 1.1<dist<16. and not (flag and road['num'] in PAIFANG+[1354,1371,1365,1376,2313,2314,2320,2321,2316,2318])
                if is_shop:per+=1
            if length<1.88 or cc==1 and length<2.30:
                hard.quad(xyz(v,ground),xyz(u,ground),xyz(u,h),xyz(v,h),(n[0],0.,n[1]),color)
                continue
            face_color,flank=homes.facade(hard,med,b,mid,n,length,cc,color) if eastern and typ=='tower' else (color,False)
            shader_code=(9 if flank else style)+(10 if is_shop else 0)
            uv=quad_uv(cc,-(floors+.1),0.,floors)
            walls.quad(xyz(v,ground),xyz(u,ground),xyz(u,h),xyz(v,h),(n[0],0.,n[1]),face_color,(shader_code,seed),uv)
            if far:continue
            outward=shift(mid,n,.04)
            if length>3.2 and not pitch and (tall or area>130):
                # Narrow raised eaves, edge flashings and parapets.
                med[0].box(xyz(mid,h+.10),length+.04,.32,.22,tint(color,.88),d=n,bottom=False)
                if tall:med[0].box(xyz(outward,h-.48),length+.14,.22,.42,trims,d=n)
            if rowhome and length>6.:
                # Rendered as light concrete reveals plus real horizontal eaves.
                for k in range(1,floors):
                    y=(k+.24)*(h+.32)/(floors+.1)-.32
                    med[0].box(xyz(shift(mid,n,.105),y),length+.128,.102,.305,'e4d6bb',d=n,bottom=False)
                for sense in (-1,1):
                    med[0].box(xyz(off(mid,n,sense*(length*.5-.195),.037),h*.51),.347,h*.973,.196,tint(color,.902),d=n,bottom=False)
                if length>9. and abs(n[0])>.81:
                    for j in range(0,cc,3):
                        for k in range(1,floors):
                            if (j+k*3+seed*7)%11<4:continue
                            p=off(mid,n,(j+.918)*length/cc-length*.5,.176)
                            bake.cell(pos,3).prop('aircon',xyz(p,(k+.302)*(h+.32)/(floors+.1)-.25),n,.901)
            if is_shop:
                bays=min(16,max(1,round(length/5.25)))
                bay=length/bays
                for k in range(bays):
                    p=off(mid,n,(k+.5)*bay-length/2,.085)
                    code=(text_id+7*k+13*per)%SIGN_COUNT
                    height=min(3.47,h-.08)
                    med.prop('shopbase',xyz(p,.022),n,(bay/4.8,height/3.45,1.0),rng.choice(('f7ede1','cbbbaa','ccc8b7','bdc4bf','d4d6d2')))
                    portals.append([round(p[0],2),round(p[1],2),round(n[0],4),round(n[1],4),round(bay,3),code,round(height,2)])
                    med[3].face(shift(p,n,.28),n,bay-.065,height-.87,.81,'ffffff',(1.,0.),atlas_uv(code))
                    if rng.random()<.42:
                        q=off(p,n,0,.27)
                        bake.cell(pos,3).prop('blind' if code%6==0 else 'awning',xyz(q,height-.9),n,(bay/4.8,1.,1.),rng.choice(('637c6c','906256','b6976e','863735','737b6d','805048')))
                    if rng.random()<.19 and h>5:
                        q=off(p,n,bay*.32,.12)
                        bake.cell(pos,3).prop('aircon',xyz(q,3.92),n)
            if outside and length>5 and h>6 and not typ=='hall' and rng.random()<.24:
                p=off(mid,n,(rng.random()-.5)*length*.36,.15)
                bake.cell(pos,3).prop('aircon',xyz(p,rng.choice([3.6,4.1,4.6])),n)
            if flank:
                homes.shoulder(hard,med,b,mid,n,length)
            elif eastern:
                homes.edge(hard,med,bake.cell(pos,3),b,mid,n,length,cc,cols,seed)
            if not eastern and not rowhome and length>8.5 and typ in ('flat','tower','public','office') and (tall or b['front'] or rng.random()<.48):
                # Shallow slab balconies along the long faces. Do not blanket every facade.
                if abs(n[1])>.67 and typ!='office':
                    for j in range(0,cc,3 if tall else 4):
                        w=length/cc
                        p=off(mid,n,(j+.5)*w-length*.5,.26)
                        if tall:
                            med[0].box(xyz(p,h*.53),min(.34,w*.12),h*.91,.50,tint(color,.84),d=n,bottom=False)
                        if j+1<cc and rng.random()<.58:
                            num=min(10,floors-1)
                            other=off(p,n,w,.21)
                            for k in range(1,num+1):
                                y=k*h/floors
                                med.prop('balcony',xyz(other,y+.02),n,(w/3.8,1.,.92),tint(color,1.02))
                if tall and length>9:
                    for level in (3, floors-2):
                        if level<floors:
                            med[0].box(xyz(outward,level*h/floors),length+.18,.17,.47,trims,d=n)
    if portals:bake.meta['shops'].append([b['id'],portals])
def atlas_uv(idx):
    # 8 by 32 bands, 512 by 128 pixels, 4px inset.
    x=(idx%8)*.125+.00075;y=(idx//8)/32+.00075
    return quad_uv(.1235,1./32-.0015,x,y)
def run():
    d=worlddata()
    bake=Bake('houses')
    groups=defaultdict(list)
    roads={r['num']:r for r in d['roads']}
    for b in d['buildings']:groups[keypos(b['g'].centroid.coords[0])].append(b)
    p0=LineString([(-3160,-522),(-3069,-499),(-3040,-610),(-3016,-700),(-2974,-852),(-2946,-955),(-3022,-995)])
    p1=LineString([(4000,-19),(4257,20),(4510,59)])
    test='--test' in sys.argv
    for i,(k,bs) in enumerate(sorted(groups.items())):
        if test and not (-13<=k[0]<=-11 and -5<=k[1]<=-1 or 14<=k[0]<=18 and -3<=k[1]<=1):continue
        for b in bs:
            flag=b['g'].distance(p0)<185. or b['g'].distance(p1)<182.
            make(bake,b,roads.get(b['road']),flag)
        bake.flush()
        if i%100==0:print(i,'/',len(groups),round(time.time()-bake.start,1))
    bake.finish()
if __name__=='__main__':run()
