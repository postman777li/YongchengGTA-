"""Courtyard surfaces for both urban areas.
Retain road and water priority. Frontages get hardstanding, then draining
lanes, grass and planting beds. These are appearance estimates, not rights of way.
"""
from geo import *
from east_survey import at
from districts import *
from shapely import STRtree
import zlib
def quad(x1,x2,s1,s2):
    return Polygon([at(x1,s1),at(x2,s1),at(x2,s2),at(x1,s2)])
CULTURE_FIELD=quad(24.,195.,682.,900.)
CULTURE_RED=quad(83.,147.,194.,274.)
CULTURE_WEST=quad(-106.,-41.,67.,125.)
CULTURE_SPINE=quad(-244.,222.,386.,425.)
WALK_FRAME=quad(21.,44.,-370.,-154.)
class Courts:
    def __init__(self,w):
        self.g=STRtree([b['g'] for b in w['buildings']])
        self.b=w['buildings']
        self.centres=sh.get_coordinates(sh.centroid(self.g.geometries))
        self.buffer=np.array([(11.5 if b['kind'] in ('hall','office') else 4.01 if b['kind']=='west' else 6.21 if b['front'] else 4.74 if b['kind'] in ('east','flat') else 6.1) for b in self.b])
        self.streets=STRtree([r['g'] for r in w['roads']])
        self.w0=np.array([r['w']*.5+r['side']+(3.18 if r['zone']=='E' else 1.97) for r in w['roads']])
        self.detail=sh.union_all([Point((-3047.,-626.)).buffer(202.),Point((-2993.,-866.)).buffer(133.),
                               Point(STADIUM if 'STADIUM' in globals() else (2234.,-1414.)).buffer(149.),SQUARE.buffer(14.),
                               box(3545.,1460.,3820.,1633.),box(3800.,-90.,4600.,103.),
                               quad(-22.,23.,-149.,145.),quad(-157.,180.,-24.,24.),CULTURE_RED])
        self.custom=sh.union_all([CULTURE_FIELD,CULTURE_WEST,CULTURE_SPINE,WALK_FRAME])
        self.reserves=[]
    def make(self,base,rect,inset):
        if inset.area<=.15:return
        # Limit expensive differences to the current 256m block. Compute buffers
        # with the complete footprints, then clip, so corners match across cells.
        gs=self.g.query(rect,predicate='dwithin',distance=14.)
        wr=self.streets.query(rect,predicate='dwithin',distance=21.)
        seeds=sh.buffer(self.g.geometries[gs],self.buffer[gs],quad_segs=2,join_style='mitre',mitre_limit=1.69) if gs.size else []
        apron=sh.buffer(self.streets.geometries[wr],self.w0[wr],quad_segs=3,join_style='round') if wr.size else []
        masks=list(seeds)+list(apron)
        if self.detail.intersects(rect):masks.append(self.detail.intersection(rect))
        last=sh.union_all(masks,grid_size=.034) if masks else Polygon()
        pave=clean(inset.intersection(last))
        garden=clean(inset.difference(pave))
        near=Polygon()
        if gs.size and pave.area>.24:
            walls=sh.union_all(sh.buffer(self.g.geometries[gs],.923,quad_segs=2,join_style='mitre',mitre_limit=1.7),grid_size=.032)
            near=clean(pave.intersection(walls))
            pave=clean(pave.difference(walls))
        # Let courtyards stay open. Variation along actual boundaries, never a
        # repeating 256m colour change.
        if garden.area>.04:
            for park in parts(garden):
                if park.area<7 or park.length>park.area*2.4:base.poly(park,-.071,'8b887c',(4.,0.),5.8)
                else:base.poly(park,-.071,'85965b',(3.,2.),3.78)
        if pave.area>.005:base.poly(pave,-.071,'a4a299',(4.,2.),5.39)
        if near.area>.005:base.poly(near,-.071,'77776f',(4.,1.),4.11)
