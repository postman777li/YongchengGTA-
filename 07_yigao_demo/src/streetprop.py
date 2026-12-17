"""Reusable city details. Run in Blender background after the plant atlas.
The unique signs and overlays already live in the main facade meshes.
This pass restores their shopfronts, poles, joinery and street furnishings.
"""
from pathlib import Path
import sys, json, math
from collections import defaultdict,Counter
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import worldmesh as w
from treecity_instances import zone,protected

A=w.A
G=w.G
cm=w.cm
BOOKS=('streets','quarter','district','promenade','houses','northhomes','southhomes','trees','alleys','extras')
SKIP=set(('plane0 plane1 plane2 poplar0 poplar1 cedar0 cedar1 willow flowers groundcover '
          'reed shrub hedge bedgreen mini wagon estate commuter cycle runabout shuttle moped').split())
DENSE=set(('lamp lamp_old lamp_bus signal0 signal1 railing circle_guard street_post concrete_post '
           'lantern banner shopbase awning blind canopy0 canopy1 canopy2 canopy3 shop_wires '
           'street_bulb0 street_bulb1 street_bulb2 door_lamp lamp_drop garden_rail '
           'bin manhole bollard street_board bike_rack newspaper ring_stand').split())
BLOCK=set(('lamp lamp_old lamp_bus signal0 signal1 railing circle_guard street_post concrete_post '
           'garden_rail bin bollard park_lamp beach_lamp beach_board bench seat citybench plaza_seat '
           'slatbench planter rackjars rackbags rackbooks rackbread rackcloth rackflowers patisserie '
           'register fruit basket tea_table cooler stool noodle_cart griddle syrup street_post '
           'court_wall0 court_wall1 court_sign court_shelter0 court_shelter1 court_fitness0 court_fitness1 '
           'newspaper ring_stand bike_rack shopbase').split())
# Probabilities near landmarks, facing a main street, in town, peripheral.
RATE={}
def rates(group,focus,street,urban,outer):
    for key in group.split():RATE[key]=(focus,street,urban,outer)
rates('aircon',.321,.071,.017,.006)
rates('windowsill',.159,.013,.003,.001)
rates('entryboard',.964,.791,.337,.113)
rates('security window_cage stone_reveal',.224,.042,.007,.003)
rates('drain_drop drain_knee airloop',.279,.061,.007,.002)
rates('clothesline rail_dryer raincap porchgreen',.31,.061,.006,.002)
rates('signal_box water_meter wall_hank wall_vent toolbox',.534,.128,.069,.011)
rates('roofhut roofvent pv_set solar heatpump aerial turbine',.346,.066,.031,.013)
rates('roof_tank lift_room',.924,.449,.246,.077)
rates('court0 court1 court2',.716,.332,.139,.057)
rates('court_wall0 court_wall1 court_border0',.829,.273,.083,.039)
rates('lobby0 lobby1',.831,.397,.164,.098)
rates('park_lamp',.956,.629,.335,.171)
rates('balcony balcony_glazed1 balcony_glazed3',.831,.471,.223,.114)
rates('tower_fin tower_grilles',1.,.928,.459,.261)
rates('seat plaza_seat citybench slatbench',.951,.679,.347,.193)
rates('court_sign court_fitness0 court_fitness1 court_shelter0 court_shelter1',.994,.693,.451,.215)
rates('treewell',.75,.176,.066,.017)
rates('duct',.926,.431,.201,.072)
CULL={}
def reach(names,metres):
    for k in names.split():CULL[k]=metres
reach('lamp signal0 signal1 concrete_post street_post',337)
reach('lamp_old shopbase lamp_bus banner court_sign',243)
reach('railing circle_guard garden_rail park_lamp newspaper beach_board',189)
reach('balcony balcony_glazed1 balcony_glazed3 tower_grilles tower_fin',217)
reach('roofhut roofvent pv_set solar heatpump aerial turbine roof_tank lift_room',154)
reach('awning blind canopy0 canopy1 canopy2 canopy3 lantern court_wall0 court_wall1',163)
reach('court0 court1 court2 lobby0 lobby1 court_shelter0 court_shelter1',137)
reach('windowsill security rail_dryer drain_drop drain_knee raincap airloop window_cage water_meter',81)
reach('stool lamp_drop door_lamp manhole duct treewell porchgreen planter bin bollard',78)

def road_mask():
    # A simple distance-to-carriageway raster. Use the original directional
    # routes. The pedestrian alleys are not equivalent to arterial frontages.
    mask=np.zeros((1024,1024),'?')
    lines=json.loads((G/'life.yc').read_text('utf8'))['lines']
    for k,_,_,pts,_,variant in lines:
        if k>1 or variant!=0:continue
        xy=np.asarray(pts)
        for a,b in zip(xy[:-1],xy[1:]):
            n=max(1,int(np.linalg.norm(a-b)/9)+1)
            q=np.floor(np.linspace(a,b,n+1)/16.).astype('i')+512
            mask[q[:,0],q[:,1]]=True
    expanded=np.zeros_like(mask)
    for i in range(-2,3):
        for j in range(-2,3):
            expanded|=np.roll(mask,(i,j),axis=(0,1))
    return expanded

def seeds(t,coherent=False):
    # A shared horizontal seed keeps vertical runs of balcony panels, drain
    # pipes and window rails coherent across all floors of a facade.
    x,z=t[:,3].astype('d'),t[:,11].astype('d')
    q=np.round(x*5)*12.729+np.round(z*5)*37.723
    if not coherent:q+=t[:,7].astype('d')*5.22471
    return np.mod(np.sin(q)*27175.3451,1.)

def choose():
    streets=road_mask()
    forest=json.loads((A/'forest.json').read_text('utf8'))
    trees={(round(x,1),round(n,1)) for name,items in forest.items()
           if name.endswith(('Plane','Poplar','Willow')) for x,n,*_ in items}
    del forest
    seen=defaultdict(set)
    result=defaultdict(list)
    before=Counter()
    for src in BOOKS:
        by_type=defaultdict(list)
        with cm.Geometry(G/(src+'.yc')) as file:
            for rec in file:
                x,z,layer=map(int,rec.split(','))
                if layer not in (2,3,6) or not (-25<=x<=30 and -22<=z<=13):continue
                _,inst=file.read(rec)
                for k,t in inst.items():
                    if k not in SKIP and not k.startswith('far_'):by_type[k].append(t.copy())
        for k,parts in by_type.items():
            t=np.concatenate(parts)
            before[k]+=len(t)
            e,n,h=t[:,3],-t[:,11],t[:,7]
            keep=~protected(e,n)&~w.school(t[:,[3,7,11]])
            if k not in DENSE and k in RATE and (src not in ('quarter','district','promenade') or k=='aircon'):
                r=zone(e,n)
                road=streets[np.floor(e/16).astype('i')+512,np.floor(-n/16).astype('i')+512]
                tier=np.where(r==0,0,np.where(road,1,r+1))
                chance=np.asarray(RATE[k])[tier]
                if k in ('windowsill','security','aircon','porchgreen','stone_reveal'):
                    chance*=np.where(h<5.6,1.236,np.where(h>18.,.552,.93))
                coherent=k.startswith(('balcony','drain_','tower','court_wall','windowsill'))
                keep&=seeds(t,coherent)<chance
            t=t[keep]
            if not len(t):continue
            m=t[:,:12].reshape(-1,3,4)
            su,sz,sv=np.linalg.norm(m[:,:,:3],axis=1).T
            yaw=np.rad2deg(np.arctan2(-m[:,2,0],m[:,0,0]))
            for i,b in enumerate(t):
                x,n,z=round(float(b[3]),3),round(-float(b[11]),3),round(float(b[7]),3)
                if k=='treewell' and (round(x,1),round(n,1)) not in trees:continue
                a,d,h=round(float(su[i]),4),round(float(sv[i]),4),round(float(sz[i]),4)
                if min(a,d,h)<=0.:continue
                model=k
                if k=='awning':
                    model='awning_fern' if b[13]>b[12] else ('awning_sand' if b[12]>.631 else 'awning_rust')
                ang=round(float(yaw[i]),3)
                identity=(x,n,z,ang)
                if identity in seen[model]:continue
                seen[model].add(identity)
                result[model].append([x,n,z,a,d,h,ang])
    print('PROP SOURCE',sum(before.values()),'SELECTED',sum(map(len,result.values())),flush=True)
    return result

class Panels:
    """Additional door stickers, stiles, louvers and cast aluminium accents.
    Geometry is expressed in the same +Z storefront frame as props.yc."""
    def __init__(self):
        self.v=[];self.ctl=[];self.col=[];self.f=[]
    def rect(self,x,y,z,width,height,tone,angle=0.,tag=0):
        n=len(self.v)
        c,s=math.cos(angle),math.sin(angle)
        for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)):
            u,v=i*.5*width,j*.5*height
            self.v.append((x+c*u-s*v,y+s*u+c*v,z))
            self.col.append(tuple(int(tone[i:i+2],16)/255. for i in (0,2,4))+(1.,))
            self.ctl.append((tag,0.))
        self.f.extend([(n,n+2,n+1),(n,n+3,n+2)])
    def stroke(self,x,y,z,scale,ink,points,thick=.073):
        for a,b in zip(points,points[1:]):
            i,j=a;u,v=b
            self.rect(x+(i+u)*scale*.5,y+(j+v)*scale*.5,z,
                      scale*(math.hypot(i-u,j-v)+thick*.48),scale*thick,ink,math.atan2(v-j,u-i))
    def baked(self):
        if not self.v:return []
        q=len(self.v)
        return [(0,np.array(self.v,'f'),np.tile([0.,0.,1.],(q,1)).astype('f'),
                 np.zeros((q,2),'f'),np.array(self.ctl,'f'),np.array(self.col,'f'),np.array(self.f,'i'))]

def joinery(k):
    p=Panels()
    if k=='blind':
        for i in range(28):
            y=-.014-i*.073
            p.rect(0.,y,.098,4.419,.009,'646b68',tag=1)
            p.rect(0.,y-.011,.099,4.413,.005,'ece9dc')
        for s in (-1.,1.):
            p.rect(2.203*s,-.977,.107,.066,2.17,'565e5e',tag=1)
            p.rect(2.177*s,-.976,.111,.018,2.168,'a8b0aa',tag=1)
        p.rect(0.,-1.893,.11,.217,.119,'484d4f',tag=1)
        p.rect(0.,-1.894,.112,.169,.054,'b8b3a8',tag=1)
    elif k=='shopbase':
        # The main tenant label belongs to houses.yc. Do not cover it.
        for side in (-1.,1.):
            x=-.787+.401*side
            p.rect(x,1.502,.171,.173,.192,'a52719')
            p.rect(x,1.502,.174,.148,.169,'eee9d9')
            x-=.058;y=1.442
            def draw(points):p.stroke(x,y,.176,.117,'a4241b',points,.0625)
            draw([(.029,.72),(.355,.72)])
            draw([(.199,.956),(.199,.054),(.117,.079)])
            draw([(.044,.347),(.333,.49)])
            if side>0: # 拉
                draw([(.612,.962),(.683,.814)])
                draw([(.383,.746),(.958,.746)])
                draw([(.431,.609),(.525,.196)])
                draw([(.849,.63),(.741,.174)])
                draw([(.331,.104),(.981,.104)])
            else: # 推
                draw([(.55,.95),(.315,.522)])
                draw([(.454,.755),(.454,.031)])
                draw([(.661,.958),(.731,.815)])
                draw([(.713,.746),(.713,.132)])
                for j in range(4):draw([(.461,.761-j*.216),(.963,.761-j*.216)])
        p.rect(1.888,1.079,.165,.418,.612,'f3ead8')
        p.rect(1.888,1.289,.167,.359,.084,'8e382a')
        for j in range(6):p.rect(1.871,1.179-j*.061,.167,.283-(j%3)*.043,.016,'77736a')
    elif k=='entryboard':
        p.rect(0.,.638,.16,.798,.176,'1f4a54')
        # A small metal bulletin board header, 公示栏.
        segments=(
            [[(.354,.945),(.038,.525)],[(.64,.96),(.961,.54)],[(.473,.628),(.134,.102),(.824,.167)],[(.661,.381),(.907,.044)]],
            [[(.184,.873),(.824,.873)],[(.05,.631),(.95,.631)],[(.5,.623),(.5,.068),(.355,.088)],[(.238,.444),(.066,.175)],[(.751,.454),(.93,.172)]],
            [[(.035,.685),(.397,.685)],[(.219,.956),(.219,.052)],[(.188,.621),(.03,.279)],[(.255,.598),(.403,.401)],[(.499,.944),(.571,.748)],[(.863,.952),(.775,.758)],[(.425,.717),(.931,.717)],[(.474,.446),(.899,.446)],[(.389,.112),(.965,.112)]])
        for j,s in enumerate(segments):
            for line in s:p.stroke(-.275+j*.217,.576,.162,.124,'f4efdd',line)
    return p.baked()

TINT={'awning_fern':(.395,.504,.424),'awning_sand':(.701,.571,.427),'awning_rust':(.529,.222,.192)}
def prepare(batches,key):
    out=[]
    for layer,p,n,uv,ctrl,colors,tri in batches:
        if layer==5:continue
        if layer!=0:
            out.append((layer,p,n,uv,ctrl,colors,tri));continue
        ctrl=ctrl.copy();colors=colors.copy()
        tags=ctrl[:,0].round().astype('i')
        ctrl[np.isin(tags,(17,18,19)),0]=0.
        glass=tags==2
        colors[glass,:3]=colors[glass,:3]*.212+[.672,.69,.704]
        if key in TINT:
            colors[tags!=1,:3]*=TINT[key]
        if key in ('signal0','signal1'):
            # The traffic head and the pedestrian head have complementary
            # phase bits in the archive. Inactive lenses retain a dark tint.
            active=((tags==9)&(ctrl[:,1]<.5))|((tags==11)&(ctrl[:,1]>.5))
            idle=np.isin(tags,(9,10,11))&~active
            colors[idle,:3]*=.178
            ctrl[idle,0]=0.;ctrl[active,0]=25.
        if key=='griddle':
            # Collapse sub-centimetre decorations on food portions only. The
            # frame, stovetop, handles, menu texture and wheel rings stay intact.
            p=p.copy()
            fine=(p[:,1]>.992)&(p[:,1]<1.63)&(np.abs(p[:,0])<.886)&(np.abs(p[:,2])<.491)
            p[fine]=np.round(p[fine]*27.)/27.
            a,b,c=p[tri].transpose(1,0,2)
            tri=tri[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-7]
        out.append((layer,p,n,uv,ctrl,colors,tri))
    return out+joinery(key)

def run():
    w.models={};w.instances=[]
    w.m('YC_SignalGlow',1.,.289,.03,emit=1176.)
    w.names.append('YC_SignalGlow')
    w.args.append('redo')
    selection=choose()
    output={}
    with cm.Geometry(G/'props.yc') as library:
        for k,entries in sorted(selection.items()):
            name='SM_Prop_'+k
            raw='awning' if k in TINT else k
            batches,_=library.read(raw)
            items=[]
            w.add(prepare(batches,k),items,'props',2,'Prop',mask_school=False)
            if k in ('signal0','signal1'):
                for *_,tags in items:
                    tags[tags==w.names.index('YC_Lightbox')]=w.names.index('YC_SignalGlow')
            assert items
            w.export(name,items,0.,0.,'Prop')
            meta=w.models[name]
            meta.update(block=raw in BLOCK,cull_m=CULL.get(raw,109))
            entries.sort(key=lambda p:(math.floor(p[0]/256),math.floor(p[1]/256),round(p[0]),p[1]))
            arr=np.asarray(entries)
            assert len(entries)>0 and arr.shape[1]==7 and np.isfinite(arr).all()
            output[name]=entries
    assert not w.instances and set(output)==set(w.models)
    used={k for m in w.models.values() for k in m['slots']}
    w.mats={k:v for k,v in w.mats.items() if k in used}
    w.write('Prop')
    out=A/'props.json'
    out.write_text(json.dumps(output,ensure_ascii=False,allow_nan=False,separators=(',',':')),'utf8')
    print('PROP DONE',len(output),'models',len(used),'materials',sum(map(len,output.values())),'instances',flush=True)
    print('COUNTS',dict(sorted(((k[8:],len(p)) for k,p in output.items()),key=lambda v:-v[1])),flush=True)
if __name__=='__main__':run()
