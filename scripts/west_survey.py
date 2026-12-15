"""Observations W12. Keep the inference outside the read-only Overture data.
Identity of buildings and the present finishes are not known. No addresses.
"""
from geo import *
# Storeys are a visual estimate for the GROUP only, then applied to the aligned
# outlines. In December 2022 the western group was still being built.
ROW_WEST={'46975d4b':3,'8f8cc740':9,'29c97909':10,'7202b893':10,
          '01edf776':11,'12a6df05':9,'55e7abe4':10}
ROW_EAST={'14e75827':4,'bf6d6f9d':10,'b1e2f7ce':11,'2250f995':11,'57f6d389':11,
          'd8081665':11,'bfabeacf':10,'3576d68c':9}
ROW_END={'a15e734a':6,'733e9f59':5,'688b9d5b':2}
ROW_FLOORS=ROW_WEST|ROW_EAST|ROW_END
# Approximate relationship of red field surface, pale blocks, low tile,
# and photovoltaic canopy in W12/01:50 to 02:05. No institutional identity.
EDGE={
    'a506e687':(2,'cac6bc','west'),'a12b38f2':(6,'e4b266','flat'),
    'f7669d9e':(2,'e3d6ba','west'),'9e34fbd5':(2,'c6a997','west'),
    'c5017e82':(6,'c5e1d5','public'),'6f31fa38':(6,'d1e6d9','public'),
    '13e43fd1':(6,'b9dbce','public'),'24c7dc8d':(5,'d0c1b1','public'),
    '6f75105d':(5,'c25941','public'),'6b77e88d':(6,'b85040','public'),
    'c88bcc30':(5,'cce0ba','flat'),'29bb90df':(1,'ded8ce','west'),
    '63a3085c':(6,'c16851','public')}
BLUE_ROOF={'c5017e82','6f31fa38','13e43fd1'}
TRACK=LineString([(-2724.,-1544.),(-2724.,-1460.)]).buffer(31.1,quad_segs=25)
NO=9001
def north_link(roads):
    start=next(r['g'].coords[-1] for r in roads if r['num']==1368)
    target=next(r for r in roads if r['num']==1380)
    g=target['g']
    # The observed T is west of the thin lane along the field. Keep the
    # offset. Insert a vertex without displacing the original through road.
    s=g.project(Point(-2851.55,-1277.83))
    end=g.interpolate(s).coords[0]
    target['g']=LineString(list(substring(g,0,s).coords)+list(substring(g,s,g.length).coords)[1:])
    road=LineString([start,(-2938.55,-975.24),(-2924.81,-1016.09),(-2866.28,-1215.84),end])
    lane=LineString([end,(-2850.08,-1296),(-2850.12,-1337),(-2849.74,-1366)])
    roads.append(dict(g=lane,num=NO+1,part=0,fid='YC-W12-02',name='',source='W12 对街窄巷，尽头待核',
             kind='footway',zone='W',one=0,walk=1,w=1.68,side=.073,bridges=[]))
    roads.append(dict(g=road,num=NO,part=0,fid='YC-W12-01',name='',source='W12 航拍与轮廓间隙推断，街名待核',
             kind='residential',zone='W',one=0,walk=0,w=8.1,side=2.00,bridges=[]))
def street_sections(roads):
    # Split just for signals / crosswalks. Keep original street numbers and
    # complete geometries for source ledger, navigation and nearest-side lookup.
    out=[]
    g0=next(r['g'] for r in roads if r['num']==NO)
    for r in roads:
        if r['num']!=1380:out.append(r);continue
        g=r['g']
        s=g.project(Point(g0.coords[-1]))
        out.extend([dict(r,g=substring(g,0,s)),dict(r,g=substring(g,s,g.length))])
    return out
def roof_type(ref,typ,floors,rng,zone,breadth):
    if ref[:8] in ROW_FLOORS or ref[:8] in EDGE:return int(ref[:8] in ('f7669d9e','9e34fbd5'))
    if ref[:8] in ('ac7c57c5','ba598f8d','f6def760','7994ea1c'):return 1
    if zone=='W' and typ=='west' and breadth>2.9:
        return int(rng.random()<({1:.773,2:.686,3:.432,4:.192}.get(floors,.14)))
    return int(typ in ('east','west','hall') and (floors<3 and rng.random()<.59 or typ=='hall' and rng.random()<.58))

