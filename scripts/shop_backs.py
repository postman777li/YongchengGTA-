"""Secondary elevations for marked commercial bays. Only attach to the length
of a rear wall actually exposed to air. End walls are treated at bay creation.
Shared walls stay blank. Do not imply a real shop, resident or door location.
"""
from architecture import *
from shapely.strtree import STRtree
from collections import Counter
import random
MASON=(18.,0.);ALU=(1.,0.);LIT=(20.,0.)
def panes(o,x,y,w,h,rng,modern,grille=False):
    rim=rng.choice(('687874','979f99','798586','526265','99aba9')) if modern else rng.choice(('93a09a','b2b4a8','9ca098','79837e','617475'))
    inset=.059
    o.block(x,y,inset,w+.192,h+.221,.118,'64625c',MASON,b=o.f)
    o.mid[0].face(o.pt(x,.129),o.d,w,y-.5*h,h,'405860',(20.,rng.uniform(.18,1.529)))
    for s in (-1,1):
        o.block(x+s*w*.5,y,.142,.073,h+.137,.069,rim,ALU,b=o.f)
        o.block(x,y+s*h*.5,.142,w+.134,.073,.075,rim,ALU,b=o.f)
    o.block(x,y,.153,.054,h,.066,rim,ALU,b=o.f)
    o.block(x,y+h*.263,.156,w,.052,.069,rim,ALU,b=o.f)
    o.block(x,y-h*.5-.119,.197,w+.342,.109,.429,'adafa4',MASON,b=o.f)
    if grille:
        for k in range(11):
            o.block(x+(k-5)*w*.094,y,.287,.022,h+.064,.024,'8a8e82',ALU,b=o.detail)
        for j in (-1.,1.):
            o.block(x,y+j*h*.471,.281,w+.171,.031,.036,'646c67',ALU,b=o.detail)
    if not modern and rng.random()<.32:
        o.block(x,y+h*.5+.21,.366,w+.411,.064,.806,rng.choice(['57889a','936e5a','677b73','657882']),(1.,.0),o.f)
        for s in (-1.,1.):o.beam((x+w*.4*s,y+h*.5-.117,.09),(x+w*.4*s,y+h*.5+.196,.694),.021,'535e5e',ALU,o.detail,n=5)
def door(o,x,rng,modern):
    frame=rng.choice(('5a655c','695546','515e62','785d47','4b5c67'))
    metal=rng.choice(('657676','778580','738891','7a837a','808381','657183'))
    o.block(x,1.173,.059,1.274,2.596,.166,frame,MASON,b=o.f)
    o.block(x,1.167,.156,1.039,2.427,.087,metal,ALU,b=o.f)
    for z in (-1.,1.):o.block(x+z*.488,1.153,.204,.021,2.276,.029,'a5a395',ALU,b=o.detail)
    o.block(x+.368,1.032,.236,.054,.241,.076,'424747',ALU,b=o.detail)
    o.block(x+.311,1.048,.266,.188,.028,.028,'b6b7aa',ALU,b=o.detail)
    o.block(x,.067,.165,1.519,.083,.351,'979687',MASON,b=o.f)
    o.block(x,1.946,.201,.741,.422,.057,'36464a',(2.,.0),b=o.f)
    for n in [-.211,.0,.211]:o.block(x+n,1.946,.233,.022,.415,.033,metal,ALU,b=o.detail)
    for j in range(6):o.block(x,.284+.051*j,.211,.571,.017,.031,frame,ALU,b=o.detail)
    o.block(x,2.889,.345,1.884,.098,.787,'909187' if modern else '8d8b74',MASON,b=o.f)
    o.block(x,2.817,.293,.484,.046,.128,'ffe5a3',(3.,1.16),b=o.f)
def outlet(o,x,y,h):
    o.block(x,y+.617,.29,.948,.648,.554,'d4d5c8',MASON,b=o.f)
    o.block(x,y+.642,.592,.807,.529,.079,'5d6c6a',ALU,b=o.f)
    for j in range(8):o.block(x,y+.427+j*.059,.651,.812,.031,.068,'acaea6',ALU,b=o.detail)
    for s in [-1.,1.]:
        o.block(x+s*.337,y+.268,.324,.068,.074,.693,'757e78',ALU,b=o.f)
        o.beam((x+s*.337,y-.051,.086),(x+s*.337,y+.29,.48),.032,'757e78',ALU,o.detail,n=5)
    o.beam((x+.484,y+.814,.332),(x+.665,y+.866,.334),.046,'e5e4dd',MASON,o.detail,n=6)
    o.beam((x+.662,y+.866,.334),(x+.711,y+.912,.0),.046,'e5e4dd',MASON,o.detail,n=6)
def backfill(f):
    scene=STRtree([*f.solid,*f.houses])
    totals=Counter()
    for ii,(item,g) in enumerate(zip(f.bays,f.solid)):
        st=Counter()
        rng=random.Random(item['id']+'rear')
        side=tuple(item['n'])
        h=item['h'];modern=item['modern'];levels=item['storeys']
        z0=4.72 if modern else 3.74
        upper=(h-z0)/(levels-1) if levels>1 else 0.
        outline=sh.orient_polygons(g)
        vv=outline.exterior.coords
        for a,b in zip(vv,vv[1:]):
            if math.dist(a,b)<1.64:continue
            n=left(twod(a,b))
            if n[0]*side[0]+n[1]*side[1]>-.625:continue
            wall=LineString([a,b])
            near=[j for j in scene.query(wall,predicate='dwithin',distance=.834) if j!=ii]
            empty=wall if not near else wall.difference(sh.union_all(sh.buffer(scene.geometries.take(near),.781,quad_segs=3)))
            for seg in parts(empty,'LineString'):
                if seg.length<1.233:continue
                p=seg.interpolate(.5,normalized=True).coords[0]
                o=Place(f.bake,p,n,2)
                w=seg.length
                st['rear_walls']+=1
                o.block(0.,.252,.046,w,.646,.129,'838781' if modern else '797970',MASON)
                o.block(0.,h-.137,.037,w+.021,.126,.243,'bebcae',ALU)
                for j in range(1,levels):
                    y=z0+(j-1)*upper
                    o.block(0.,y,.053,w+.024,.151,.253,'bfb9a8',MASON)
                # Downpipe starts just below the flashing and has a real shoe.
                x=-w*.5+.181
                pipe='bec0b5' if modern or rng.random()<.35 else '8d978e'
                o.beam((x,.363,.156),(x,h-.069,.156),.069,pipe,ALU,o.f,n=7)
                o.beam((x,.379,.156),(x,.181,.344),.071,pipe,ALU,o.detail,n=7)
                for j in range(1,int(h-1),2):
                    o.block(x,j+.076,.124,.218,.076,.273,'606762',ALU,b=o.detail)
                st['rear_drains']+=1
                if w<2.21:continue
                count=max(1,int((w-.186)/2.538))
                wide=(w-.382)/count
                serve=0 if w>2.48 and rng.random()<.69 else -1
                for k in range(count):
                    x=(k+.5-count*.5)*wide+.107
                    if k==serve:
                        door(o,x,rng,modern);st['rear_service']+=1
                    else:
                        panes(o,x,1.892,min(wide*.62,1.77),1.319,rng,modern,True);st['rear_panes']+=1
                    for j in range(levels-1):
                        y=z0+(j+.486)*upper
                        panes(o,x,y,min(wide*.602,1.897),1.712 if modern else 1.447,rng,modern)
                        st['rear_panes']+=1
                        if j==0 and modern or rng.random()<.293:
                            outlet(o,x,z0+j*upper-.221,h)
                            st['rear_units']+=1
                    if wide>3.157 and rng.random()<.681:
                        o.prop('wall_vent',x+wide*.392,.117,2.721,.97,rank=3)
        for key in ('rear_walls','rear_drains','rear_panes','rear_units','rear_service'):item[key]=st[key]
        totals.update(st)
    print('后巷外墙',dict(totals),flush=True)

