"""Bake the school frontage into the city coordinate system with Blender.
Only new meshes in this file are exported. The original review map assets,
source scripts, material records, and the world meshes remain unchanged.
"""
from pathlib import Path
import math, sys, json, random
from collections import Counter
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
import yard as y
import campus
from yard import box, pier, tube, orb

X0,N0,H0=3293.61,1559.91,.25
C,S=.9888,.14924
ANGLE=-8.58
rng=random.Random(134021)
def read(key):
    return json.loads((y.A/(key+'.json')).read_text('utf8'))
art,plants,traffic=map(read,('campus','plants','traffic'))
original={k:v for a in (art,plants,traffic) for k,v in a['models'].items()}
def add(name,u=0.,v=0.,z=0.,size=1.,yaw=0.):
    if name not in y.models: y.models[name]=original[name]
    y.put(name,u,v,z,size,yaw)

def slope(u0,u1,v0,v1,level,material='Board'):
    corners=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    rim=[(u,v,-.402) for u,v in corners]+[(u,v,level(u,v)) for u,v in corners]
    y.geo.add(rim,y.cube_faces,material,.837)

def stitch():
    # Land in this part of the city is -0.071 m. The retained south plaza is
    # +0.158 m. The photogrammetry study's walkable slab is at +0.245 m.
    # Only the north end of the existing bridge apron's paving is elevated.
    box('Board',0,-53.911,-.064,38.398,.512,.123,.817)
    slope(-19.199,19.199,-56.27,-54.161,lambda u,v:-.0025+.093*(v+54.161)/2.109,'Paving')
    box('Steel',0,-54.16,-.002,38.398,.043,.011,.763)
    # Keep the real water, canal banks and public road in the city's terrain.
    for u in [-18.95,-13.15,-7.91,-2.64,2.64,7.91,13.15,18.95]:
        box('Plaster',u,-42.31,-.462,.476,19.14,.293,.746)
        box('StoneEdge',u,-42.31,-.636,.552,19.14,.069,.655)
    for v in (-32.77,-51.92):
        box('Board',0,v,-.589,38.32,.64,.613,.742)
    # Courtyard, thresholds at the edges and a narrow margin behind the school.
    box('Board',0,36.982,-.202,132.31,73.964,.394,.91)
    for side in (-1,1):
        x1,x2=sorted([side*66.155,side*68.38])
        slope(x1,x2,0,74.47,lambda u,v:-.005-.323*(abs(u)-66.155)/2.225)
    slope(-66.155,66.155,73.964,74.47,lambda u,v:-.005-.323*(v-73.964)/.506)
    for side in (-1,1):
        # Forecourt on either side of the sentry booth and gate. Taper to the
        # underlying world, clear of the true canal silhouette at v=-35..-49.
        def strip(a,b,v1,v2,z1,z2,k):
            lo,hi=sorted((a*side,b*side))
            slope(lo,hi,v1,v2,lambda u,v:z1+(z2-z1)*(v-v1)/(v2-v1),k)
        strip(19.19,31.992,-30.15,-.01,-.124,-.091,'Grass')
        strip(19.19,31.992,-33.0,-30.15,-.33,-.124,'Grass')
        strip(19.19,31.992,-.01,.04,-.091,-.006,'Board')
        box('StoneEdge',side*19.267,-15.361,-.137,.196,30.722,.318,.898)
        box('StoneEdge',side*31.907,-15.01,-.238,.17,30.02,.287,.821)
        # Piers connecting the retained V3 side signs to the tall new gate.
        x=side*28.067
        box('RedStone',x,-.184,1.981,.938,2.926,4.111,.844)
        box('Ivory',x,-.184,4.089,1.026,3.012,.114,.981)
        box('Board',side*29.878,-.612,-.185,3.922,1.629,.397,.871)
        # The open paths and beds run parallel to the parking rows.
        for a,b in ((6.75,26.1),(30.29,49.36)):
            v=(a+b)/2
            box('Grass',side*25.586,v,.021,10.662,b-a,.089,.761)
            for dx in (-5.36,5.36):
                box('StoneEdge',side*(25.586+dx),v,.042,.128,b-a+.101,.118,.915)
            for dv in (a,b):box('StoneEdge',side*25.586,dv,.042,10.612,.112,.119,.928)
        for j in range(13):
            box('Paving',side*33.829,2.18+4.166*j,-.001,4.879,4.153,.016,rng.uniform(.86,.983))

def wings():
    # The review model's 292-m perimeter wall overlaps the street archive.
    # Keep only its four courtyard wings. Pull the corners apart so the main
    # teaching block has a walkable side passage on each side.
    for side in (-1,1):
        x=side*51.671
        for v in (15.75,44.37):
            box('Wall',x,v,7.107,26.43,23.65,14.327,.956)
            box('Plaster',x,v,14.364,26.94,24.01,.233,.815)
            for d in (-1,1):
                for orient in (0,1):
                    def detail(k,p,z,depth,w,h,t=.97):
                        if orient:
                            box(k,x+d*(13.215+depth),v+p,z,.146,w,h,t)
                        else:
                            box(k,x+p,v+d*(11.825+depth),z,w,.146,h,t)
                    for j in range(4):
                        z=1.77+j*3.526
                        detail('Wall',0,z+1.349,.171,23.91 if orient else 26.772,.582)
                        for i in range(-5,6):
                            p=i*(2.049 if orient else 2.278)
                            if j==0 and abs(i)<=1 and d==-side and orient:
                                detail('Band',p,1.526,.115,2.032,3.054)
                                detail('GlassDark',p,1.448,.215,1.882,2.896)
                                detail('Steel',p,1.448,.296,.042,2.896)
                            else:
                                detail('Glass',p,z,.067,1.778,2.096,rng.uniform(.562,.972))
                                detail('Ivory',p,z,.15,.051,2.106)
                                detail('Ivory',p,z+.589,.15,1.785,.058)
                            if i in (-5,5):detail('Band',p*1.097,z,.132,.57,3.521)
                    detail('Alu',0,14.719,.122,23.789 if orient else 26.625,.199)
            for j in range(6):
                xx=x-10+4*j
                box('Glass',xx,v-5.6,14.972,2.943,1.983,.132,.79,rx=.689)
                tube('Ivory',(xx-1.5,v-4.9,15.687),(xx+1.5,v-4.9,15.687),.227,12)
            box('Wall',x-side*14.553,v,3.177,2.948,7.771,.234,.839)
            for p in (-3.32,3.32):pier('Steel',x-side*15.64,v+p,-.01,3.12,.106,10)
    y.flush('SM_SchoolWings',True)

def wave():
    # campus imports 'geo' by name. Each flush rebinds yard.geo, so keep the
    # active object linked for the original fabric surface too.
    starts=set()
    for f,k in zip(y.geo.f,y.geo.slot):
        if k=='Fabric': starts.update(f)
    assert len(starts)==14*28,'Missing cloth in the source geometry'
    points=np.asarray([y.geo.v[j] for j in sorted(starts)]).reshape(14,28,3)
    y.geo=y.Geometry()
    y.mat('SchoolSilk',[.781,.009,.015],.663,.011)
    y.mats['SchoolSilk']['double']=True
    # Resample the original folds. A continuous two-sided cloth uses a single
    # set of triangles. The field and the stars follow the same UV surface.
    def pos(u,v):
        a=min(u*.9,26.999999)
        b=min(v*.65,12.999999)
        i,j=math.floor(a),math.floor(b)
        a-=i;b-=j
        return (points[j,i]*(1-a)+points[j,i+1]*a)*(1-b)+(points[j+1,i]*(1-a)+points[j+1,i+1]*a)*b
    stars=[(5.,5.,3.,-math.pi/2)]+[(a,b,1.,math.atan2(5.-b,5.-a)) for a,b in ((10.,2.),(12.,4.),(12.,7.),(10.,9.))]
    polygons=[]
    for x,z,r,theta in stars:
        ring=[]
        for i in range(10):
            a=theta+i*math.pi/5
            rr=r if i%2==0 else r*.381966011
            ring.append((x+math.cos(a)*rr,z+math.sin(a)*rr))
        polygons.append((x,z,r,ring))
    def star(u,v):
        for x,z,r,ring in polygons:
            if abs(x-u)>r or abs(z-v)>r:continue
            inside=False
            for i,(a,b) in enumerate(ring):
                c,d=ring[i-1]
                if (b>v)!=(d>v) and u < (c-a)*(v-b)/(d-b)+a:inside=not inside
            if inside:return True
        return False
    # Adaptive grid near the five small emblems to keep silhouette and cost
    # independent of the dimensions of the other four-fifths of the cloth.
    us=sorted(set([i*30/27 for i in range(28)]+[i/9 for i in range(14*9)]))
    vs=sorted(set([i*20/13 for i in range(14)]+[i/9 for i in range(11*9)]))
    us=[u for i,u in enumerate(us) if i==0 or u-us[i-1]>.0001]
    vs=[v for i,v in enumerate(vs) if i==0 or v-vs[i-1]>.0001]
    p=[pos(u,v).tolist() for v in vs for u in us]
    fs=[];tints=[]
    for j,v in enumerate(vs[:-1]):
        for i,u in enumerate(us[:-1]):
            a=j*len(us)+i
            fs.append((a,a+len(us),a+len(us)+1,a+1))
            yellow=star((u+us[i+1])*.5,(v+vs[j+1])*.5)
            tints.extend([(.999,.732,.019,1.) if yellow else (.791,.008,.019,1.)]*4)
    y.mats['SchoolSilk']['c']=[1.,1.,1.]
    y.geo.add(p,fs,'SchoolSilk',s=True,axis=(0,2))
    y.geo.col=tints
    y.flush('SM_SchoolFlag',False)

def school():
    # Generate the local studies in memory. Existing meshes are referenced
    # directly. Only the changed sections are given new names and exported.
    section=['begin']
    def filtered_box(k,x,v,z,w,d,h,*args,**opts):
        if section[0]=='SM_Nameplate':
            if abs(x)+w*.5>19.221 or v+d*.5>0.005 or v-d*.5 < -54.14:return
        if section[0]=='SM_BridgeDeck':
            if abs(x)+w*.5>19.31 or v-d*.5 < -54.152:return
        box(k,x,v,z,w,d,h,*args,**opts)
    def flush(key,*args,**opts):
        section[0]=key
        if key=='SM_BridgeDeck':
            stitch()
            y.flush('SM_SchoolDeck',True)
        elif key=='SM_BridgePaint':
            y.flush('SM_SchoolPaint',False)
        elif key=='SM_GateDetail':
            # Steel runners retract toward the pillars on both sides. This
            # retains mesh collision and two walkable openings in the gate.
            for i,(u,v,z) in enumerate(y.geo.v):
                if 4.033<abs(u)<10.996 and -.012<v<.641 and z<1.773:
                    y.geo.v[i]=(math.copysign(10.866-(10.866-abs(u))*.294,u),v,z)
            y.flush('SM_SchoolGateDetail',True)
        else:
            add(key)
            if key=='SM_Court':wave()
        y.geo=y.Geometry()
        campus.geo=y.geo
    campus.flush=flush
    campus.box=filtered_box
    campus.geo=y.geo
    campus.run()
    campus.school()

def vegetation():
    crowns=[]
    bushes=[]
    for name,u,v,z,scale,yaw in plants['instances']:
        if name=='SM_Crown':
            x=abs(u)
            # Open up views through the bridge lamps, school sign, flag and
            # main facade. No trees in the water, roof or false backdrop.
            if v<-22. or v>50. or x>31. or abs(v)<3.9: continue
            if v>0 and x<20:
                if min(abs(v-t) for t in (10.65,18.98,27.30,35.63,43.96))>.13:continue
                u=math.copysign(17.293+rng.uniform(-.37,.49),u)
            if v>0 and x>=20:
                if v<7. or 25.8<v<30.35:continue
            if any(math.hypot(u-a,v-b)<5.95 for a,b in crowns): continue
            crowns.append((u,v))
            inside=v>0
            base=-.005 if inside else -.11
            if x>=20 and inside:base=.062
            h=max(.353,min(.679,scale[2]*.894))
            add(name,u,v,base-.081,(h*.766,h*.831,h),yaw)
            # Only the woody core blocks motion. Leaves and shadow cards do not.
            pier('Bark',u,v,base-.113,base+2.715,h*.319,10,.867,h*.24)
            pier('Plaster',u,v,base-.022,base+1.152,h*.332,10,.786,h*.301)
            if inside and x<20:
                box('Plaster',u,v,.059,1.592,1.584,.125,.796)
                box('Ground',u,v,.126,1.439,1.436,.024)
        elif name=='SM_Bush':
            if abs(u)>19.67 and -22.<v<-4.:bushes.append((name,u,v,-.14,scale,yaw))
            if v>5. and v<50. and abs(u)<20.:bushes.append((name,u,v,-.032,scale,yaw))
        elif name=='SM_Shrub':
            add(name,u,v,z,[scale[0]*.963,scale[1]*.767,scale[2]*.761],yaw)
        elif name=='SM_Flower':
            if rng.random()>.14:add(name,u,v,.664,[s*.732 for s in scale],yaw)
        elif name=='SM_Weed' and rng.random()<.48:
            add(name,u,v,z,[s*.82 for s in scale],yaw)
    for name,u,v,z,scale,yaw in bushes:
        if rng.random()>.492:continue
        add(name,u,v,z,[s*.582 for s in scale],yaw)
    y.flush('SM_SchoolPlanting',True)
    print('School canopy',len(crowns),'trees')

def vehicles():
    for name,u,v,z,scale,yaw in traffic['instances']:
        if v < -83.:
            # North footway, elevation +0.155 on the original map.
            v=-87.379-.00484*u;z=.154-H0
        elif v < -70.:
            v=-109.618-.0041*u;z=.018-H0
        elif v < -54.:
            v=-91.931-.00487*u;z=.018-H0
        add(name,u,v,z,scale,yaw)

def manifest():
    allinst=[]
    for k,u,v,z,scale,yaw in y.instances:
        allinst.append([k,X0+u*C+v*S,N0-u*S+v*C,H0+z,scale,ANGLE+yaw])
    keys={k for m in y.models.values() for k in m['slots']}
    mats={k:y.mats[k] for k in sorted(keys)}
    assert all((y.A/(name+'.fbx')).is_file() for name in y.models)
    assert set(y.models)=={i[0] for i in allinst}
    assert not {'SM_BridgeDeck','SM_BridgePaint','SM_GateDetail','SM_TrunkGuards','SM_CampusWings','SM_ResidencesA','SM_ResidencesB'}&set(y.models)
    assert y.models['SM_SchoolDeck']['size'][1]<137
    assert y.models['SM_SchoolPaint']['size'][1]<39
    bundle=dict(models=y.models,mats=mats,instances=allinst)
    path=y.A/'school.json'
    path.write_text(json.dumps(bundle,ensure_ascii=False,allow_nan=False),'utf8')
    print('SCHOOL',len(y.models),len(keys),len(allinst))
    print('NEW',[k for k in y.models if k not in original])
    print('INSTANCES',Counter(i[0] for i in allinst))
if __name__=='__main__':
    school()
    wings()
    vegetation()
    vehicles()
    manifest()
