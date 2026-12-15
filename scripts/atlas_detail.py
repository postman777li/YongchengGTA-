"""A graphic map compiled directly from the local scene. No third-party tiles.
Each 256 m tile is an indexed 2D triangle mesh in game coordinates, with a
small set of text anchors following the nearby road centre lines.
"""
from runtime import *
from athletics import SPIRAL
import struct,time
import numpy as np
import shapely as sh
import shapely.affinity as aff
from collections import defaultdict
from shapely import STRtree
from shapely.geometry import Polygon,Point,box,LineString
from shapely.errors import GEOSException
import json
class Sheet:
    def __init__(self):
        self.v=array('f')
        self.clr=array('f')
        self.inds=array('i')
    def surface(self,points,idx,col):
        n=len(self.v)//2
        self.v.extend([v for pt0 in points for v in pt0])
        self.clr.extend(rgb(col)*len(points))
        self.inds.extend([k+n for k in idx])
    def shape(self,g,c):
        if g.is_empty or g.area<.035:return
        if g.geom_type!='Polygon':
            for part0 in getattr(g,'geoms',[]):self.shape(part0,c)
            return
        ps,idx=tris2(g)
        if idx:self.surface(ps,idx,c)
    def output(self,labels):
        raw=json.dumps(labels,ensure_ascii=False,separators=(',',':')).encode('utf8')
        return b''.join([var(35,len(self.v)//2,self.v.tobytes()),var(37,len(self.clr)//4,self.clr.tobytes()),var(30,len(self.inds),self.inds.tobytes()),struct.pack('<I',len(raw)),raw])
class Tiles:
    def __init__(self,items):
        self.colors=[v for g,v in items]
        self.idx=STRtree([g for g,v in items])
    def rect(self,rect):
        for k in self.idx.query(rect,predicate='intersects'):
            g=self.idx.geometries[k]
            yield g,self.colors[k]
    def draw(self,sheet,rect,off=0,solid='',shrink=0.):
        for g,c in self.rect(rect.buffer(off) if off else rect):
            col=solid or c
            if off:g=aff.translate(g,off*.8,off)
            if shrink:g=g.buffer(-shrink,join_style=2)
            if not rect.covers(g):
                try:g=g.intersection(rect)
                except GEOSException:g=sh.make_valid(g).intersection(rect)
            sheet.shape(g,col)

def local(w,meta):
    road=w['surface']['asphalt']
    facing=w['surface']['bed']
    foot=w['surface']['foot']
    parkcolour='b9cead'
    h=Point(*TOWER)
    tracks=LineString([(-3001,-981),(-2996.7,-1013),(-2996.9,-1055),(-2992.4,-1097),(-2992.7,-1130)]).buffer(2.24)
    items=[(g,parkcolour) for g in (PLAZA,PARK,h.buffer(18.),Point(SPIRAL).buffer(143.8))]
    items+=[(Point(STADIUM).buffer(99.),'dcdac6')]
    for record in w['land']:
        if record['class'] in ('garden','grass','park','forest','meadow','recreation_ground'):items.append((record['g'].simplify(.426),parkcolour))
        elif record['class']=='pitch':items.append((record['g'],'9bbead'))
        elif record['class'] in ('school','hospital'):items.append((record['g'],'dfd7c6'))
    water=Tiles([(g.simplify(.199),'86b8c0') for g in parts(w['water'])])
    parks=Tiles(items)
    roads=Tiles([(g.simplify(.148),'fffdf6') for g in parts(road)])
    sizes=Tiles([(g.simplify(.117),'ded7ca') for g in parts(facing)])
    walks=Tiles([(g.simplify(.127),'edc392') for g in parts(foot)])
    trees=Tiles([(Point(x,y),'9db690' if (int(x*6.4)^int(y))&1 else 'a8bf9c') for x,y,r,h,k in meta['posts'] if k=='tree' and r>.08])
    homes=[]
    for b in w['buildings']:
        if (b['block']=='FAR' and not LIMIT.intersects(b['g'])) or b['kind'] in ('gov','arena','gate_side'):continue
        colors=['d6cdbc','d1c7b6','d9cebd','d1c7ba'] if b['zone']=='W' else ['d6cdbc','d9cebc','c9c5b9'] if b['h']<26. else ['b7c0b9','bdc2bd','c4c4bc']
        homes.append((b['g'].simplify(.108),colors[stable_seed(b['id'])%len(colors)]))
    homes+=[(GOV,'aaafa9'),(Point(STADIUM).buffer(59.04,quad_segs=14),'b6bdbe')]
    hb=Tiles(homes)
    lanes=[(tracks,'fff9dc'),(h.buffer(15.61,quad_segs=4),'e5deca'),(h.buffer(6.42,quad_segs=2),'d0c0a5')]
    lanes+=[(LineString(x).buffer(1.357,quad_segs=2),'fffbea') for x in meta['park_walk']+meta['gate_walk'] if len(x)>=2]
    lanes+=[(LineString(x).buffer(1.678,quad_segs=2),'fff4db') for x in meta['lane']]
    q=Point(*STADIUM)
    lanes.append((q.buffer(27.,quad_segs=15),'e6e3da'))
    import civic
    civic_paths=civic.layout(w)[4]
    lanes.extend([(civic_paths.simplify(.181),'f4ead3'),(civic.pedestrian_links(),'eabf86')])
    for records in meta.get('court_pave',[]):
        if len(records[0])<3:continue
        g=Polygon(records[0],[x for x in records[1:] if len(x)>3])
        if g.area<19.:continue
        lanes.append((g.buffer(.0).simplify(.287),'e2dbca'))
    detail=Tiles(lanes)
    special=[(h.buffer(4.12,quad_segs=2),'a67956')]
    special.extend((Polygon(p).buffer(.0),'a7be91') for p,*_ in meta.get('islands',[]))
    for p in (SOUTH_GATE,NORTH_GATE):special.append((LineString([off(p,(-.263,.964),u) for u in (-5.42,5.42)]).buffer(.876,quad_segs=2),'aa6747'))
    for rings in meta.get('runner_track',[]):special.append((Polygon(rings[0],rings[1:]).buffer(.0),'ce9377'))
    for pit in meta['pitches']:
        a,b=pit['size']
        special.append((Polygon([off(pit['p'],pit['d'],a*i*.5,b*j*.5) for i,j in [(-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.)]]),'8ab7a4'))
    for x,z,a,b,_,_ in meta['parking']:
        special.append((Polygon([off((x,z),(a,b),i*.94,j*2.016) for i,j in [(-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.)]]),'bbb1a1'))
    special.extend([(civic.span(*pool),'6fa9b8') for pool in civic.POOLS])
    special.append((civic.span(.0,143.04,43.85,8.03),'b88169'))
    special=Tiles(special)
    return parks,water,roads,sizes,walks,trees,hb,detail,special

def text_layer(w,m):
    out=defaultdict(list)
    have=defaultdict(list)
    for road in sorted(w['roads'],key=lambda q:-q['g'].length):
        if not road['name'] or road['g'].length<31.:continue
        line=road['g']
        count=max(1,round(line.length/148.))
        name=road['name']
        for i in range(count):
            s=(i+.5)/count*line.length
            p=line.interpolate(s).coords[0]
            if any(math.dist(p,q)<69. for q in have[name]):continue
            a=line.interpolate(max(0.,s-14.)).coords[0]
            b=line.interpolate(min(line.length,s+14.)).coords[0]
            t=math.atan2(b[1]-a[1],b[0]-a[0])
            if t>1.571:t-=pi
            if t<-1.571:t+=pi
            out[keypos(p)].append([*pt(p),name,round(t,4),round(road['w'],2)])
            have[name].append(p)
    for lane in m['lane'][:1]:
        a,b=lane[1:3]
        p=mix(a,b,.61)
        out[keypos(p)].append([*pt(p),'青石巷',.2841,3.44])
    return out

def main():
    st=time.time()
    w=worlddata()
    info=metadata()
    names=text_layer(w,info)
    parks,water,roads,base,walks,trees,houses,detail,special=local(w,info)
    print('layer index',round(time.time()-st,2))
    arc=Archive(BAKE/'atlas_detail.yc')
    ax,az,bx,bz=LIMIT.bounds
    count=0;tri=0
    sh.prepare(LIMIT)
    stars=[(cos(t)*1.531,sin(t)*1.531) for t in angles(6)]
    for tx in range(floor(ax/256),ceil(bx/256)):
        for tz in range(floor(az/256),ceil(bz/256)):
            x=tx*256;z=tz*256
            rect=box(x,z,x+256,z+256)
            if not LIMIT.intersects(rect):continue
            sheet=Sheet()
            if LIMIT.covers(rect):shape=rect
            else:shape=LIMIT.intersection(rect).simplify(.14)
            sheet.shape(shape,'efe9da')
            parks.draw(sheet,rect)
            water.draw(sheet,rect)
            base.draw(sheet,rect)
            walks.draw(sheet,rect)
            roads.draw(sheet,rect)
            houses.draw(sheet,rect,off=.983,solid='b8b3a7')
            houses.draw(sheet,rect)
            detail.draw(sheet,rect)
            special.draw(sheet,rect)
            for g,c in trees.rect(rect):
                u,v=g.coords[0]
                if min(u-x,v-z,x+256-u,z+256-v)<1.524:continue
                sheet.surface([(u+dx,v+dz) for dx,dz in stars],[0,1,2,2,3,4,0,2,4,4,5,0],c)
            if not LIMIT.covers(rect):sheet.shape(rect.difference(LIMIT).simplify(.14),'d5d4c7')
            if len(sheet.inds)>2:
                arc.store(f'{tx},{tz}',sheet.output(names[(tx,tz)]))
                tri+=len(sheet.inds)//3
            count+=1
            if count%200==0:print('baked',count,tri,round(time.time()-st,2))
    arc.finish()
    shutil.copy2(arc.path,RUNTIME/arc.path.name)
    print('world chart',count,tri,sum(map(len,names.values())),round(arc.path.stat().st_size/2**20,2),'MiB',round(time.time()-st,2))
if __name__=='__main__':main()

