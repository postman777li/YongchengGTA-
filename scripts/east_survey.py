"""E07 文化路。观察航拍中的街廓和相对顺序，归到本地横断面坐标。
All locations are local to the open city grid. No geolocation correction of imagery.
"""
from geo import *
CENTER=np.array([5708.68,-148.47])
RIGHT=np.array([.98848,.15135]);RIGHT/=np.linalg.norm(RIGHT)
UPSTREET=np.array([RIGHT[1],-RIGHT[0]])
def cross_pos(x,z):
    return ((x-CENTER[0])*RIGHT[0]+(z-CENTER[1])*RIGHT[1],
            (x-CENTER[0])*UPSTREET[0]+(z-CENTER[1])*UPSTREET[1])
def at(u,s):return tuple(CENTER+RIGHT*u+UPSTREET*s)
def rect(g):
    a=np.asarray(g.exterior.coords)-CENTER
    u,s=a@RIGHT,a@UPSTREET
    return u.min(),s.min(),u.max(),s.max()
def sketch(start=-1200,end=2500,spread=280,width=536,name='cultural',labels=False,grid=100):
    from cartography import Sheet
    from plan import worlddata
    w=worlddata()
    frame=Sheet((-spread,-end,spread,-start),width)
    region=Polygon([at(d,s) for d,s in ((-spread,start),(spread,start),(spread,end),(-spread,end))])
    def local(g):return sh.transform(g,lambda t:(t-CENTER)@np.stack([RIGHT,-UPSTREET],axis=-1))
    for g in parts(w['water'].intersection(region)):frame.path(local(g),'#a1cff3')
    for r in w['roads']:
        g=r['g']
        if region.intersects(g):
            frame.path(local(g.buffer(r['w']*.5)),'#d6b781','#bca680')
            if r['name'] and r['name']!='文化路':
                a=g.intersection(region)
                if a.length>88:
                    c=local(a).centroid
                    frame.label((c.x,c.y),r['name'],size=13)
    for b in w['buildings']:
        if not region.intersects(b['g']):continue
        g=local(b['g']);f=b['floors']
        frame.path(g,'#8a362f' if f>=20 else '#dc7354' if f>=11 else '#d6a084' if f>=7 else '#91a5b0' if f>=4 else '#c8ced0','#859094')
        x,y=g.centroid.coords[0]
        if g.area>68 and labels:
            frame.label((x,y),b['id'][:4],size=10,outline='#e5e3d7',st=1)
        elif g.area>260 and f>=9:frame.label((x,y),str(f),size=10,st=1)
    frame.grid(grid)
    frame.save(ROOT/'work/shots'/(name+'.png'))
if __name__=='__main__':
    sketch(-1400,600,320,671,'whsouth')
    sketch(600,2600,320,671,'whnorth')

# Shape identifiers from the current Overture snapshot. They are checked against
# source geometry, not used as addresses. A video observation of a group never
# establishes the number of homes, shop names, a floor count or a measured height.
# Values are (floors to model, exterior colour, roof colour, inference timecode).
FACADES={}
def register(ids,storeys,wall,roof,frame):
    for j,uid in enumerate(ids.split()):
        if uid in FACADES:raise ValueError(uid)
        FACADES[uid]=(storeys if isinstance(storeys,int) else storeys[j],wall,roof,frame)
register('4aed6188 1e5a6954',4,'dddcd4','ad6351','00:20')
register('1f9fee3c 9c4ddac3 6896f0a7',3,'ebc985','b4694f','00:20')
register('6188b5a3 6adb27cb f56eecb7',3,'d2cebc','55aedb','00:24')
# North of 东方大道. The red/pink and yellow-tile groups have a distinct
# massing. Long returns are handled separately by the roof builder.
register('17920509 0c11dcbe 0a1da394 9ddcf623 90232c7b 2aaa86c8',6,'e3d5c4','ae4f6f','00:24–00:36')
register('52e8571b 47b16108 0be17702',(5,4,3),'c8bba3','','00:24')
register('2af6f1fe 6771a8d6 5024538e',(5,5,4),'d8d9d1','','00:36')
register('feb2be52 7bdc3d7d c1b92c47 b9409a73 0bd91b19',5,'d6d8d6','a3453c','00:36')
register('dedb4d67',5,'99755c','','00:42')
register('3f10dc3d fe605913 259543d0',5,'ceb0a4','af6551','00:42')
register('7077a37b db746e2e',(25,24),'a85b51','','00:42–00:46')
# 永兴街 to the crossing near 294 m, with two enclosed courts on the
# west, a row of tall warm-ochre homes, then a low coral group on the east.
register('f13c68c9 0d12301c 9235bae2 77b05046 c651f7da 298fb078',(16,18,18,17,17,16),'c59968','','00:46–00:51')
register('4b1b8fb6 c4c162ef 61a2b296 093d4841',(22,22,22,23),'a6675c','','00:51')
register('3548820d',2,'cf9f61','549dd4','00:46')
register('0460e891 da1483ae 9c90cd1b 4d7cc5cf 6c7cf215 e2db79df 73498871',(4,4,4,4,4,3,4),'ba7769','','00:58')
register('29e35322 c7b2cd49 d947cdcd ae0fa1b4 709a15bf 5b2bb5fe 843a7673 5a23c9ac 0264f220',(6,6,6,6,6,6,6,6,6),'d6d5cd','ad6a52','00:51–00:58')
# Near the visible crossing structure. The two parallel wings of the
# pale/red slab behind the commercial podium share the same impression.
register('25377303 92086472 c965b577 22708f96',6,'b4896d','','01:04')
register('eb3b2a23 4b5feb46 b2408a64',18,'b48576','','01:04')
register('7a20cdbc b2f3df40 f3f2cecc fad8a64e',5,'d3d6d4','ac6950','01:04')
register('b4d3783d 715e8b42',6,'b57866','9f5f49','01:08')
register('a9fe2a37',26,'e6e9e9','','01:08–01:13')
register('8ebdd822 aa509968 226862f9 a1da4f7b',6,'cdbeb0','a45f49','01:13')
register('cc6deb54 9cf7ace0',(19,20),'c6b1a8','','01:13')
register('497de736 65fbb949 14493a45 3e0f0613',6,'dbdad3','a25a45','01:13–01:20')
register('646c687b 0893b021',(3,4),'9e795f','8e453a','01:20')
register('1774e33c 138c6f1f',(1,1),'d2e2e7','6fc0e7','01:25')
register('4151f316 6dc1cbfc',(24,23),'dae0df','','01:25')
register('22a8d1fe 0da287d4',(21,21),'d0b393','','01:25')
register('96b1cb61 af7b3b65 75bc0cb3 a7d1c2b6 40d2b370',(21,24,24,23,25),'cfd8df','','01:25')
register('2fd43401 eedf7137 dfbda32e 0d1e3f4d 6389a02c 2bd4d9f6',(23,25,23,26,26,25),'977154','','01:25')
MIDRISER={'E262','E268','E242','E230','E220','E277','E281','E208'}
def adjust(ref,typ,zone,block,floors,h,g,land,front,source,roof):
    if zone!='E' or typ in ('arena','gov','gate_side'):return typ,floors,h,front,source,roof
    uid=ref[:8]
    if uid in FACADES:
        floors,col,top,tm=FACADES[uid]
        typ='tower' if floors>=9 else 'flat' if floors>=4 else 'east'
        if uid in ('52e8571b','47b16108','0be17702','6c7cf215','0460e891','9c90cd1b','da1483ae','4d7cc5cf','e2db79df','73498871'):typ='public'
        h=round(floors*(3.42 if typ=='public' else 3.055)+(1.16 if front else .78),2)
        if floors==1:h=4.31
        return typ,floors,h,front and floors<9 and typ!='public' and block not in ('E262','E268','E242','E248'),f'E07 {tm} 楼群估算',int(bool(top))
    if (typ in ('east','flat') and floors<=7 and g.area>44 and land not in ('construction','industrial') and (g.area<3800 or block in MIDRISER)):
        # The public views support the pattern, NOT the color of each address.
        u,s=cross_pos(*g.centroid.coords[0]);around=abs(u)<600 and -1570<s<880
        import zlib
        sample=zlib.crc32((ref+'facets').encode())%1000
        large=sh.minimum_rotated_rectangle(g);p,q,r=large.exterior.coords[:3]
        narrow=min(math.dist(p,q),math.dist(q,r))
        ratio=g.area/large.area
        cutoff=878 if block in MIDRISER else 747 if around else 539 if floors>=4 else 675
        if ratio>.5 and narrow<26.75 and sample<cutoff:roof=1
    return typ,floors,h,front,source,roof
def eastern_roof(b):
    import zlib,random
    uid=b['id'][:8]
    if uid in FACADES and FACADES[uid][2]:return FACADES[uid][2]
    x,z=b['g'].centroid.coords[0]
    # Nearby long slab groups often share a roof colour, interrupted by re-roofed
    # portions of a block. Large industrial buildings keep their own palettes.
    rr=random.Random(zlib.crc32(('estate'+b['block']+str(int(b['floors']>3))).encode()))
    rd=random.Random(zlib.crc32(('upper'+b['id']).encode()))
    u,s=cross_pos(x,z)
    tint=rr.random()*.72+rd.random()*.28
    colour=rd.choice(('924d39','a55a45','965741','ab6246','b37152','a55b43','a86149','9c5540'))
    if b['block'] in MIDRISER or (-1260.<s<750. and abs(u)<380.):
        if b['floors']<4 and rd.random()<.208:return rd.choice(('5d98b8','5592b6','659db5','4582ad'))
        return colour
    if tint<.18:return rd.choice(('636666','626974','61747a','687887','707378'))
    if tint>.8 and b['floors']<5:return rd.choice(('56839e','558499','608588'))
    if tint>.9:return '96504d'
    return colour
def tile_code(c):
    r,g,b=map(lambda j:int(c[j:j+2],16),(0,2,4))
    return 1 if r>1.18*b and r>g*1.21 else 2 if b>1.24*r else 0
def ledger(rows):
    import csv
    dest=CITY/'edition01'/'文化路观察.csv'
    with dest.open('w',encoding='utf-8-sig',newline='') as fp:
        cw=csv.writer(fp)
        cw.writerow(['编号','街区','路右向米','沿路北向米','视频时码','取用层数','CNBH参照','建模墙高','配色','顶面','依据'])
        matched=set()
        for b in sorted(rows,key=lambda b:-cross_pos(*b['g'].centroid.coords[0])[1]):
            uid=b['id'][:8]
            if uid not in FACADES:continue
            matched.add(uid);n,c,t,tm=FACADES[uid]
            cw.writerow([b['id'],b['block'],*pt(cross_pos(*b['g'].centroid.coords[0])),tm,n,b['cnbh'],b['h'],c,t or '平屋顶','E07 分组估算，未逐栋核实'])
        if set(FACADES)-matched:raise RuntimeError('E07 unknown ids '+str(set(FACADES)-matched))
    print('E07 matched blocks',len(matched))

# Supplemental volumes are independent of the source snapshot. Two groups
# are missing from the old footprint release, while one retained outline
# from the East Asian Buildings dataset is partly over the next road.
register('e07a0001 e07a0002',(24,22),'ab6054','','00:36–00:42')
register('e07a0003 e07a0004',(17,21),'b48573','','01:08–01:13')
register('e07b0001',21,'b56a5c','','01:08')
def supplemental(primary):
    from get_eastasia import subset
    ids,gs=subset()
    candidate=gs[ids==1613671]
    if len(candidate)!=1:raise ValueError('Check version of Shangqiu.shp')
    models=[]
    tree=sh.STRtree([r['g'] for r in primary])
    for uid,u,s,w,d in [('e07a0001',-39.,-161.,29.,18.),('e07a0002',-39.,-236.8,26.,16.9),
                               ('e07a0003',40.4,557.5,21.,20.2),('e07a0004',126.4,589.6,32.2,17.)]:
        # Small bays on a single grouped slab, recess for the stair housing.
        outline=[(-.50,-.41),(-.26,-.41),(-.26,-.50),(.26,-.50),(.26,-.41),(.5,-.41),(.5,.32),(.35,.32),(.35,.405),(.114,.405),(.114,.5),(-.114,.5),(-.114,.405),(-.35,.405),(-.35,.32),(-.50,.32)]
        g=Polygon([at(u+x*w,s+y*d) for x,y in outline])
        for j in tree.query(g.buffer(.42),predicate='intersects'):
            g=mainpart(clean(g.difference(tree.geometries[j].buffer(.44,quad_segs=2))))
        if g.area<.76*w*d:raise ValueError('Refine survey volume '+uid)
        models.append(dict(id=uid+'-E07-visual-group',g=g,name='',**{'class':'building'}))
    models.append(dict(id='e07b0001-EAB-Shangqiu-1613671',g=candidate[0],name='',**{'class':'building'}))
    return models
