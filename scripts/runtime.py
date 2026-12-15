"""Cook walkable space, vehicle/camera obstacles, intersections and route graph.
All metadata stays tied to the same metre grid as the artist's geometry.
Re-run after changing the environment, independently of the game scripts."""
from surfaces import *
from PIL import Image,ImageDraw
from collections import defaultdict
from shapely.geometry import LineString
import shutil,sys
RUNTIME=GAME/'world'
GRAIN=32
DATA=['houses','land','streets','trees','alleys','district','landmarks','extras','quarter','northhomes','southhomes']
def metadata():
    meta=defaultdict(list)
    for n in DATA:
        p=BAKE/(n+'.json')
        if p.exists():
            for k,v in load(p).items():meta[k].extend(v)
    return meta
def divide(p,q,slack=2.):
    x0,z0=p;x1,z1=q
    for x in range(floor((min(x0,x1)-slack)/GRAIN),floor((max(x0,x1)+slack)/GRAIN)+1):
        for z in range(floor((min(z0,z1)-slack)/GRAIN),floor((max(z0,z1)+slack)/GRAIN)+1):
            yield (x,z)
FLAG={'solid':0.,'tree':1.,'rail':2.,'car':3.,'wall':4.,'camera':5.,'soft':6.,'fleet':7.}
def blocks(w,meta):
    cells=defaultdict(lambda:array('f'))
    flags=Counter()
    def wall(a,b,h,kind='solid',radius=0.0):
        # obstacle as a capsule in XZ, top height, thickness and category
        x,z=a;u,v=b
        flags[kind]+=1
        data=(x,z,u-x,v-z,1./max(.00001,(u-x)**2+(v-z)**2),float(h),radius,FLAG[kind])
        for key in divide(a,b,2.12+radius):
            cells[key].extend(data)
    sh.prepare(LIMIT)
    for b in w['buildings']:
        if b['kind'] in ('arena','gov','gate_side'):continue
        if b['block']=='FAR' and not LIMIT.intersects(b['g']):continue
        for r in [b['g'].exterior,*b['g'].interiors]:
            pts=r.coords[:]
            for a,c in zip(pts,pts[1:]):
                wall(a,c,b['h']+.16,'wall',.027)
    for x,z,x2,z2,h,k in meta['walls']:wall((x,z),(x2,z2),h,k,.075)
    for x,z,r,h,k in meta['posts']:wall((x,z),(x,z),h,k,r)
    park_ids=set()
    for i,j,dx,dz,a,r,h,k in meta['fleet']:
        x,z=i*.01,j*.01
        if (i,j) in park_ids:raise ValueError(('duplicate parked vehicle',i,j,k))
        park_ids.add((i,j))
        wall((x-a*dx,z-a*dz),(x+a*dx,z+a*dz),h,'fleet',r)
    print('Driveable parking',dict(Counter(v[-1] for v in meta['fleet'])))
    # Keep a reliable edge even where an arterial extends beyond the chosen urban extent.
    for poly in parts(LIMIT):
        for r in [poly.exterior,*poly.interiors]:
            p=sh.segmentize(r,31.).coords[:]
            for a,b in zip(p,p[1:]):wall(a,b,1.0,'rail',.21)
    packed=defaultdict(list)
    for (i,j),v in cells.items():packed[(i//8,j//8)].append((i,j,v))
    out=Archive(BAKE/'collisions.yc')
    for k,vs in packed.items():
        data=[struct.pack('<I',len(vs))]
        for i,j,x in vs:
            data.append(struct.pack('<ii',i,j))
            data.append(var(32,len(x),x.tobytes()))
        out.store('%s,%s'%k,b''.join(data))
    out.finish()
    print('碰撞',len(cells),'clusters',dict(flags))
    return flags
def cook_graph(w,meta):
    roads=w['roads']
    trips,cg=routes(w)
    names=['']
    for r in roads:
        if r['name'] not in names:names.append(r['name'])
    nodes=list(cg.nodes)
    ix={p:i for i,p in enumerate(nodes)}
    links=[]
    for a,b,attr in cg.edges(data=True):
        r=roads[attr['idx']]
        lane=0. if r['one'] or r['w']<6.5 or r['num'] in (1193,1194,1281,1282,1206) else min(2.1,r['w']*.2)
        links.append([ix[a],ix[b],names.index(r['name']),r['num'],round(lane,2)])
    local_segments=defaultdict(list)
    for r in roads:
        if not r['name']:continue
        coords=r['g'].coords
        for a,b in zip(coords,coords[1:]):
            for i in range(floor((min(a[0],b[0])-70)/256),floor((max(a[0],b[0])+70)/256)+1):
                for j in range(floor((min(a[1],b[1])-70)/256),floor((max(a[1],b[1])+70)/256)+1):
                    if box(i*256,j*256,(i+1)*256,(j+1)*256).distance(LineString([a,b]))<70:
                        local_segments[f'{i},{j}'].append([*pt(a),*pt(b),names.index(r['name'])])
    # Keep the lightweight map, navigation and cached road descriptions separate from 3D assets.
    lamps=defaultdict(list);effects=defaultdict(list)
    for x,z,y,t in meta['light']:lamps['%s,%s'%keypos((x,z))].append([x,z,y,t])
    for v in meta['fx']:effects['%s,%s'%keypos(v[:2])].append(v)
    graphfile=dict(nodes=nodes,edges=links,names=names,places=BOOK,segments=local_segments,signals=meta['signals'],vaults=meta['arch_void'],
        spawns=[[*BIKE,-74.82],[*CAR,98.76]],beach=meta['beach'],lights=lamps,effects=effects,
        trails={k:line(g) for k,(g,_) in trips.items()},steps=meta['steps'],event=meta['event'],actors=meta['actor'],lanes=meta['lane'])
    dump(BAKE/'guide.yc',graphfile)
    print('导航',len(nodes),len(links),len(names),len(lamps),'stations',len(meta['signals']))
def atlas(w):
    # Rasterized from our local ledger. No third-party rendered map tiles or labels.
    S=4096
    ratio=S/14336.
    img=Image.new('RGB',(S,3072),'#d6d4c9')
    draw=ImageDraw.Draw(img)
    def coords(g):return [((x+6656)*ratio,(z+5888)*ratio) for x,z in g.coords]
    def shape(g,f,outline=None):
        for q in parts(g):
            draw.polygon(coords(q.exterior),f,outline,width=2)
    shape(LIMIT.buffer(390),'#cfcec1')
    shape(LIMIT,'#ede8dc','#a6b9b0')
    for r in w['land']:
        g=r['g']
        if not g.intersects(LIMIT):continue
        if r['class'] in ('garden','grass','park','pitch','recreation_ground','forest','greenfield','meadow'):
            shape(g,'#acbf99')
        elif r['class'] in ('industrial','commercial','school','hospital'):shape(g,'#dbd5c8')
    for g in (PLAZA,PARK):shape(g,'#a1b996')
    shape(w['water'],'#7db0b9')
    for b in w['buildings']:
        if b['block']!='FAR':shape(b['g'],'#c7c2b2' if b['h']<26 else '#b7b3a4')
    for j in [0,1]:
        for r in w['roads']:
            if j==0:
                color='#cbc7ba';width=max(2,round(r['w']*ratio)+2)
            else:
                color='#f9fbf8' if r['w']<8 else '#fffdf7'
                if r['num'] in PAIFANG[:4]:color='#d39268'
                width=max(1,round(r['w']*ratio))
            draw.line(coords(r['g']),color,width,joint='curve')
    img.save(GAME/'assets'/'chart.png',compress_level=7)
def copy():
    for p in BAKE.glob('*.yc'):
        if p.stem not in DATA+['atlas_detail','footways','backdrop','props','guide','terrain','collisions','life','addresses']:continue
        shutil.copy2(p,RUNTIME/p.name)
if __name__=='__main__':
    w=worlddata();m=metadata()
    from yard_ground import cook
    cook(m)
    blocks(w,m)
    cook_graph(w,m)
    if '--map' in sys.argv or not (GAME/'assets'/'chart.png').exists():atlas(w)
    copy()

