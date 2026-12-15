"""Local engineering decisions. West / East limits follow contiguous footprints and roads,
not administrative limits. Assumptions live here and are not labelled field-verified."""
from geo import *
from shapely.geometry import Polygon,LineString
# Traces in the local metre grid. +z points south.
WEST=Polygon([
 (-5250,-2190),(-4400,-2200),(-4040,-2260),(-3410,-2220),(-2860,-2150),(-2210,-2040),(-1780,-1900),
 (-1450,-1640),(-1280,-1240),(-750,-1210),(-1080,-690),(-1660,-455),(-1720,182),(-2030,245),
 (-2070,790),(-2680,918),(-3010,715),(-3330,653),(-3480,754),(-4150,533),(-4180,104),(-4540,-161),
 (-4950,-256),(-5540,-608),(-5575,-1069),(-5160,-1020),(-5070,-1280),(-5310,-1610)])
EAST=Polygon([
 (865,-2350),(1340,-2670),(1380,-3470),(1890,-3530),(2230,-3810),(2910,-3840),(3300,-3700),
 (3760,-3950),(4040,-4510),(4790,-4730),(5330,-4680),(5630,-5140),(6130,-5180),(6560,-5310),
 (6920,-5060),(7140,-4250),(6960,-3150),(6840,-1900),(6760,-1200),(6610,-550),(6580,300),
 (6440,1180),(6210,1860),(6010,2640),(5840,3200),(5290,3960),(4540,3950),(3740,3670),(2990,3340),
 (2410,3150),(1710,3030),(1670,2480),(2000,1720),(1510,1190),(1420,700),(1320,370),(1560,-470),
 (1780,-1280),(860,-1400)])
LINK_LINE=LineString([(-2110,-31),(-1760,-35),(-1598,-125),(-1090,-700),(-749,-1098),(-436,-1422),(-265,-1609),(-117,-1789),(550,-1763),(1340,-1730),(2310,-1610)])
LINK_AREA=LINK_LINE.buffer(212,quad_segs=6).union(Polygon([(-1780,265),(-1800,-428),(-700,-1280),(150,-990),(96,-335),(-963,-87)]))
LIMIT=sh.union_all([WEST,EAST,LINK_AREA])
# Game limits include graded backdrop beyond the last intersections.
CONTEXT=LIMIT.buffer(310,quad_segs=4)
PARK=Polygon([(-3000,-1203),(-2964,-1199),(-2957,-1172),(-2959,-1118),(-2980,-1098),(-2989,-1000),(-3018,-1010),(-3008,-1094),(-3016,-1134)])
TOWER=(-2992.7,-1140.2)
TOWER_ENTRY=(-3003.5,-983.0)
# A second, different landmark, photographed by the entrance to Zhongshan St.
# The centre from the two bank paths and parapet ends is an estimate.
EAST_MOAT=(-2686.600,-901.970)
EAST_OUT=(.97960670585,.20092461733)
DONG_GATE=(EAST_MOAT[0]-10.656*EAST_OUT[0],EAST_MOAT[1]-10.656*EAST_OUT[1])
GATE_IDS=('26fc3266-0935-45ac-88ba-15989a651897','449b103f-d91d-4791-9e6a-98ecb073600c')
SQUARE=next(r['g'] for r in records('land_use') if r['name']=='人民广场')
GOV=next(r['g'] for r in records('building') if r['name']=='永城市人民政府')
# Theme-specific, independently replaceable local overrides are keyed by stable release row index.
# The below names are an inference from public references. Street direction and segment geometry come from Overture.
PAIFANG=[1368,1370,1369,1373,1374,1375]
OLD_NAMES={'牌坊街':PAIFANG,'淮海路':[114,120,1337,1346,1354,1371,1363,1320,1311],'中山街':[1376,1365],
           '堤顶路':[109,1394,1382,1298],'健康路':[1353,1361]}
# Use the opposite carriageway's name only when alignment and junctions agree.
CULTURE_PAIR=[2152,2154,2160,2162,2172,2176,2179,2182,2433,2443]
PAIRS={'文化路':CULTURE_PAIR,'东方大道':[2320,2208,2185,2173],'欧亚路':[434,851,740,735,695,2295,2267,2233,2518,2156],'沱河大桥 · 连栾线':[]}
EXCLUDE={'motorway','motorway_link'}
ROUND_IDS={1147,1148,1149,1150,1152,1153,1155}
ROUND_CENTER=(-118,-1790)
MAIN_BRIDGES={1202,1156}
SAMPLE_OLD=(1368,1370,1369,1373)
SAMPLE_NEW=(2314,2313,2316,2318,2320,2321)
OLD_HUB=(-3027,-662)
EAST_HUB=(4257,19.5)
# Width estimates include carriageway only. One-way links are treated separately.
def region(x,z):
    if x<-1610 or (x<-760 and z<-1090):return 'W'
    if x>1490 or (x>835 and z<-2010):return 'E'
    return 'L'
def width(idx,c,oneway,zone,name):
    if idx in ROUND_IDS:return 10.4
    if idx in PAIFANG:return 6.25 if idx in (1368,1370,1369,1373) else 8.5
    if idx in (1376,1365,1392):return 10.0
    if name=='淮海路':return 10.2
    if idx in (1193,1194,1202,1156,1154,1281,1282,1206,1273,1272):return 10.4
    if idx in (434,435):return 10.5
    if idx in CULTURE_PAIR or idx==2173:return 8.1
    if name=='东方大道' or idx in (2208,2185,2320):return 9.5 if oneway else 18.5
    if name=='雪枫路':return 8.6 if oneway else 16.2
    if name=='永兴街':return 13.8
    if name=='文化路':return 8.8 if oneway else 16
    if c in ('trunk','primary'):return 9.0 if oneway else 16.6
    if c=='secondary':return 8.1 if oneway else 11.4 if zone=='W' else 15.6
    if c=='tertiary':return 6.8 if oneway else 8.6 if zone=='W' else 11
    if c in ('footway','pedestrian','track','cycleway'):return 3.1
    if c=='service':return 4.5
    return 6.6 if zone=='E' else 5.3
def sidewalk(idx,c,zone,name):
    if idx in PAIFANG:return 2.45
    if idx in ROUND_IDS:return 1.15
    if c in ('trunk','primary','secondary'):return 2.35 if zone=='W' else 4.35 if zone=='E' else 2.6
    if c=='tertiary':return 1.55 if zone=='W' else 2.85
    if c in ('service','pedestrian','footway','cycleway'):return .32
    return 1.2
# Elevated river spans are separate from the landing surface. Cross-section shared with game.
def river_profile(x,z):
    # Horizontal alignment from two Overture bridge subsegments.
    dx=x+355.6;dz=z+1513.6
    t=dx*.6703-dz*.7421
    s=dx*.7421+dz*.6703
    if abs(s)>31 or abs(t)>200:return 0.
    u=max(0.,min(1.,(183-abs(t))/123))
    v=max(0.,min(1.,(31-abs(s))/8))
    return (3.1*u*u*(3-2*u)+.46*max(0.,1-(t/172)**2))*v
def zone_desc(zone):return {'W':'老城','E':'新城','L':'联络路'}[zone]

