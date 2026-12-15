"""Street cross sections, actual water polygons, riverbanks, raised bridge decks and ramps.
A half-metre terrain mask is sampled by the vehicle/walk system, separate from polygon walls.
"""
from paths import *
from mesh import *
from rasterio import features
from affine import Affine
from shapely.geometry import box,Polygon,LineString
from shapely import STRtree
from shapely.ops import nearest_points
import warnings
warnings.filterwarnings('ignore',category=rasterio.errors.NotGeoreferencedWarning)
# Unit outward normal for the game beach. Origin is on the Overture bank, the sea-side normal points into the water.
BEACH_ORIGIN=(3616.7033051,1585.9058377)
BEACH_END=(3746.1572474,1615.0521468)
BEACH_DIR=twod(BEACH_ORIGIN,BEACH_END)
BEACH_NORMAL=right(BEACH_DIR)
def beach_pt(u,v):return off(BEACH_ORIGIN,BEACH_NORMAL,u,v)
def beach_uv(p):
    a=p[0]-BEACH_ORIGIN[0];b=p[1]-BEACH_ORIGIN[1]
    return (a*BEACH_DIR[0]+b*BEACH_DIR[1],a*BEACH_NORMAL[0]+b*BEACH_NORMAL[1])
def beach_rect(umin,umax,vmin,vmax):return Polygon([beach_pt(i,j) for i,j in [(umin,vmin),(umax,vmin),(umax,vmax),(umin,vmax)]])
CUT_BEACH=beach_rect(24,122,-5.8,9.)
CUT_BEACH_FULL=beach_rect(21,125,-7.,9.5)
BRIDGE_BOX=box(-528,-1702,-161,-1320)
BEND=Point(-355.6,-1513.6).buffer(212)
DIRECTION=(.6703,-.7421)
WATER_LEVEL=-.74
TILE=256
def clip(g,x,z,s=TILE):
    if not g or g.is_empty:return Polygon()
    a,b,c,d=g.bounds
    if a>=x+s or b>=z+s or c<=x or d<=z:return Polygon()
    if a>=x and b>=z and c<=x+s and d<=z+s:return g
    p=sh.clip_by_rect(g,x,z,x+s,z+s)
    if not p.is_empty and not p.is_valid:p=p.buffer(0)
    return p
def edge_faces(batch,g,top,bottom,color,x,z,ctrl=(0.,0.),warp=False,maxstep=36):
    if g.is_empty:return
    for p in parts(g):
        if p.area<.008:continue
        p=sh.orient_polygons(p)
        for r in (p.exterior,*p.interiors):
            vs=list(r.coords)
            for a,b in zip(vs,vs[1:]):
                if abs(a[0]-b[0])<.00002 and min(abs(x-a[0]),abs(x+TILE-a[0]))<.0002 or abs(a[1]-b[1])<.00002 and min(abs(z-a[1]),abs(z+TILE-a[1]))<.0002:continue
                length=math.dist(a,b)
                if length<.009:continue
                d=twod(a,b);n=left(d);N=(n[0],0.,n[1])
                div=ceil(length/maxstep) if warp else 1
                prev=a
                for i in range(1,div+1):
                    q=b if i==div else mix(a,b,i/div)
                    dh1=river_profile(*prev) if warp else 0.
                    dh2=river_profile(*q) if warp else 0.
                    batch.quad(xyz(prev,bottom+dh1),xyz(q,bottom+dh2),xyz(q,top+dh2),xyz(prev,top+dh1),N,color,ctrl,quad_uv(length/div,max(.05,abs(top-bottom))))
                    prev=q
def draw_flat(cell,g,y,col,ctrl,scale,x,z,warp=False,shadows=True):
    if g.is_empty:return
    surf=cell[1]
    if not warp:
        surf.poly(g,y,col,ctrl,scale)
    else:
        # Cross-clip the deck in small subtiles to produce real elevation changes.
        xs,zs,xe,ze=g.bounds
        for dx in range(int((xs-x)//8)*8,math.ceil(xe-x),8):
            for dz in range(int((zs-z)//8)*8,math.ceil(ze-z),8):
                p=clip(g,x+dx,z+dz,8)
                if not p.is_empty:surf.poly(p,y,col,ctrl,scale,warp=river_profile)
def tileset():
    xmin,zmin,xmax,zmax=CONTEXT.bounds
    for i in range(math.floor((xmin-650)/256),math.ceil((xmax+650)/256)):
        for j in range(math.floor((zmin-650)/256),math.ceil((zmax+650)/256)):
            g=box(i*256,j*256,(i+1)*256,(j+1)*256)
            if CONTEXT.intersects(g) or g.distance(CONTEXT)<620:yield i,j
def landprep(w):
    water=w['water']
    parks=[r['g'] for r in w['land'] if r['class'] in ('grass','park','garden','greenfield','meadow','forest','recreation_ground')]
    parks+=[PARK.buffer(2),sh.affinity.scale(SQUARE,1.06,1.06),Point(*STADIUM).buffer(130,quad_segs=10),Point(*ROUND_CENTER).buffer(34,quad_segs=18)]
    green=sh.union_all(parks).buffer(.01)
    schools=sh.union_all([r['g'] for r in w['land'] if r['class'] in ('school','hospital','kindergarten')])
    tracks=sh.union_all([r['g'] for r in w['land'] if r['class'] in ('pitch','track')])
    sites=sh.union_all([r['g'] for r in w['land'] if r['class'] in ('industrial','commercial','construction','retail')])
    return green,schools,tracks,sites
def beach(bake):
    g=bake.cell(BEACH,1)
    for s0,s1 in [(21.,24.),(24.,122.),(122.,125.)]:
        for v0,v1,y0,y1 in [(-7,-5.7,-.066,-.065),(-5.7,0,-.065,-.74),(0,8,-.74,-2.39),(8,10,-2.39,-2.65)]:
            a,b,c,d=beach_pt(s0,v0),beach_pt(s1,v0),beach_pt(s1,v1),beach_pt(s0,v1)
            g[1].quad(xyz(a,y0),xyz(b,y0),xyz(c,y1),xyz(d,y1),UP,'e8c395',(7,0),quad_uv((s1-s0)*.25,(v1-v0)*.25))
    # Little stone borders close the two lateral faces beneath the surface
    for s in (24.,122.):
        a,b=beach_pt(s,-6),beach_pt(s,2)
        tangent=BEACH_DIR if s>60 else (-BEACH_DIR[0],-BEACH_DIR[1])
        g[0].quad(xyz(a,-1.8),xyz(b,-1.8),xyz(b,-.06),xyz(a,-.06),(tangent[0],0.,tangent[1]),'a5947b')
    bake.meta['beach']=[list(BEACH_ORIGIN),list(BEACH_DIR),24,122]
def run():
    w=worlddata()
    bake=Bake('land')
    mask=Archive(BAKE/'terrain.base')
    green,schools,tracks,sites=landprep(w)
    from lots import Courts
    courts=Courts(w)
    from civic import layout,pedestrian_links
    import boulevards
    islands,median_edge=boulevards.kerbs(bake,w)
    civic_paths=layout(w)[4]
    plaza_links=pedestrian_links()
    sh.prepare(civic_paths);sh.prepare(plaza_links)
    sh.prepare(CONTEXT);sh.prepare(LIMIT)
    water=w['water']
    asphalt=w['surface']['asphalt']
    bed=w['surface']['bed']
    cover=w['surface']['pave']
    foot=w['surface']['foot']
    urban=sh.union_all([WEST,EAST]).buffer(55)
    old=sh.union_all([LineString(list(r['g'].coords)).buffer(21) for r in w['roads'] if r['num'] in (1368,1369,1370,1373)])
    # Keep the old city arcades and market edges on granite setts.
    paved=sh.union_all([old,Point(*STADIUM).buffer(71),PLAZA.buffer(-24)])
    areas=[water,asphalt,bed,cover,foot,urban,green,schools,tracks,sites,paved]
    for a in areas:sh.prepare(a)
    num=0
    for tx,tz in tileset():
        x,z=tx*TILE,tz*TILE
        rect=box(x,z,x+TILE,z+TILE);p=(x+128,z+128);data=[]
        core=CONTEXT.intersects(rect)
        ramp=BRIDGE_BOX.intersects(rect)
        shore=CUT_BEACH.intersects(rect)
        base=bake.cell(p,1)
        ground=rect
        shapes=[clip(a,x,z) if sh.intersects(a,rect) else Polygon() for a in areas]
        pool,road,street,side,walk,city,park,school,track,site,flag=shapes
        # Surface order is explicit and mutually exclusive. Empty patches keep their low-detail landscape.
        if not pool.is_empty:ground=ground.difference(pool)
        if shore:ground=ground.difference(CUT_BEACH)
        # Exclude asphalt underneath to avoid floating fragments at a shallow camera angle.
        if not street.is_empty and not ramp:ground=ground.difference(street.buffer(-.09))
        cuts=[(flag,'abaead',1.,3.5),(track,'6e9570',7.,6.),(park,'88a453',3.,3.),(site,'afa794',4.,8.),(school,'a6aa9b',4.,9.),(city,'aea897',4.,7.5)]
        for g,col,t,s in cuts:
            if g.is_empty or ground.is_empty:continue
            patch=ground.intersection(g)
            if patch.area>.01:
                if g is city:courts.make(base[1],rect,patch)
                else:base[1].poly(patch,-.071,col,(t,0.),s)
                ground=ground.difference(g)
        if not ground.is_empty:base[1].poly(ground,-.071,'93a36c',(3.,1.),5.)
        if not pool.is_empty:
            base[4].poly(pool,WATER_LEVEL+.012,'587f7d',(0.,0.),11.)
            base[1].poly(pool,-2.86,'3d5a52',(7.,0.),5.)
            # Bank faces must point back into the pond. A wall around the land has the opposite winding.
            for land in parts(rect.difference(pool).difference(CUT_BEACH) if shore else rect.difference(pool)):
                edge_faces(base[1],land,-.06,-1.5,'918779',x,z,(6.,.6))
        if not street.is_empty:
            draw_flat(base,road,.018,'fff',(0.,0.),3.2,x,z,ramp)
            draw_flat(base,walk,.047,'b4b7b4',(1.,1.),3.5,x,z,ramp)
            draw_flat(base,side,.155,'c1bdb3',(2.,0.),3.25,x,z,ramp)
            edge_faces(base[0],side,.154,-.08,'9c9b94',x,z,warp=ramp,maxstep=3.8)
            edge_faces(base[0],street,.01,-.46,'948e81',x,z,warp=ramp,maxstep=4.)
            if ramp:edge_faces(base[0],road,.016,-.38,'958e81',x,z,warp=True,maxstep=4.)
        if core:
            # Terrain classification 0 land,1 carriageway,2 pavement,3 water,4 bank walk,
            # 5 pedestrian space,6 outside,7 footbridge,8 bridge. Water may be below a deck.
            if not LIMIT.contains(rect):data.append((rect.difference(LIMIT),6))
            if not pool.is_empty:data.append((pool,3))
            if not street.is_empty:
                data.extend([(street,2),(walk,5),(road,1)])
                if not pool.is_empty:
                    data.extend([(street.intersection(pool),7),(road.intersection(pool),8)])
            # Plaza entrances and the two added, pedestrian-only wood bridges.
            if islands.intersects(rect):
                spot=clip(islands,x,z)
                if spot.area>.002:
                    base[1].poly(spot,.216,'6a8542',(3.,.0),3.26)
                    base[1].poly(clip(median_edge,x,z),.237,'b5b3a7',(4.,.0),2.86)
                    edge_faces(base[0],spot,.236,-.089,'999b92',x,z)
                    data.append((spot,11))
            if civic_paths.intersects(rect):data.append((clip(civic_paths,x,z),10))
            if plaza_links.intersects(rect):data.append((clip(plaza_links,x,z),9))
            data=[(g,i) for g,i in data if not g.is_empty and g.area>.002]
            if data:
                arr=features.rasterize(data,out_shape=(512,512),transform=Affine(.5,0,x,0,.5,z),fill=0,dtype='uint8')
                mask.store(f'{tx},{tz}',arr.tobytes())
        if (tx,tz)==keypos(BEACH):beach(bake)
        num+=1
        if num%48==0:bake.flush()
        if num%400==0:print('terrain',num,round(time.time()-bake.start,1))
    # Below the entire renderable district a shallow final layer stops
    # aerial views from showing the sky behind distant houses. This includes
    # no playable or named lots and never participates in ground queries.
    for tx in range(-32,38):
        for tz in range(-31,25):
            centre=(tx*256+128,tz*256+128)
            if CONTEXT.distance(Point(centre))>3040:continue
            bake.cell(centre,5)[1].rect(centre,(0.,1.),256.,256.,-4.75,'798657',(3.,3.),quad_uv(10.,10.,tx*10,tz*10))
    bake.meta['water_y']=[WATER_LEVEL+.012]
    mask.finish()
    bake.finish()
if __name__=='__main__':run()
