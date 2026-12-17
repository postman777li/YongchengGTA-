"""Collect and thin existing third-edition plant transforms for UE foliage.
Run with the workspace's Python. Positions stay on the source distribution.
Only the aggregate tree and planted-bed instance lists are written.
"""
from pathlib import Path
import sys, math, json
from collections import defaultdict, Counter
import numpy as np
sys.dont_write_bytecode=True
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC.parents[1]/'scripts'))
import citymesh as cm
A=SRC.parent/'work'/'art'
MODELS={
    'plane0':'Plane','plane1':'Plane','plane2':'Plane','poplar0':'Poplar','poplar1':'Poplar',
    'cedar0':'Poplar','cedar1':'Poplar','willow':'Willow','far_tree':'Plane',
    'shrub':'Shrub','bedgreen':'Shrub','groundcover':'Shrub','reed':'Shrub',
    'hedge':'Hedge','flowers':'Bloom'
}
# Give the surveys of individual public places precedence over broad scatter.
BOOKS=('landmarks','quarter','district','promenade','trees','streets','extras','alleys')
HERO={'landmarks','quarter','district','promenade'}
AREAS=(
    (-2992.,1140.,251.),(-3065.,515.,227.),(-2712.,907.,206.),
    (2234.,1414.,310.),(4065.,-104.,370.),(5150.,3056.,426.),
    (4214.,-2400.,381.),(3293.,1559.,294.))
random=np.random.default_rng(571497)

class Spacing:
    """Hash accepted trunks rather than generating replacements in a grid."""
    def __init__(self,cell):
        self.cell=cell
        self.buckets=defaultdict(list)
    def allow(self,e,n,distance):
        i=math.floor(e/self.cell)
        j=math.floor(n/self.cell)
        d2=distance*distance
        for a in (i-1,i,i+1):
            for b in (j-1,j,j+1):
                for x,y in self.buckets.get((a,b),()):
                    if (x-e)**2+(y-n)**2<d2:return False
        self.buckets[i,j].append((e,n))
        return True

def protected(e,n):
    dx=e-3293.61
    dy=n-1559.91
    u=np.abs(dx*.9888-dy*.14924)
    v=dx*.14924+dy*.9888
    return (((u<33.0)&(v>-54.8)&(v<21.65))|
            ((u<69.0)&(v>-1.65)&(v<75.3))|
            ((u<20.15)&(v>-89.3)&(v<0.)))

def zone(e,n):
    # 0 individual landmarks and the school/arena corridor, 1 urban core,
    # 2 peripheral neighbourhoods. Keep both bridge landings and river banks.
    core=(((e>1310.)&(e<6070.)&(n>-2500.)&(n<3331.))|
          ((e< -1300.)&(e> -4360.)&(n>-1034.)&(n<1760.)))
    focus=((e>2013.)&(e<4490.)&(np.abs(n-(1459.68-.155*(e-3278.55)))<94.))
    for x,y,r in AREAS:
        focus|=(e-x)**2+(n-y)**2<r*r
    return np.where(focus,0,np.where(core,1,2))

def rules(k,archive):
    # Density and minimum trunk spacing (metres) in each of the three zones.
    if k=='far_tree':return (.26,.22,.19),(8.6,9.,10.85)
    if archive in HERO:
        if k=='flowers':return (.58,.39,.31),(1.16,1.67,1.91)
        if k=='hedge':return (1,1,1),(3.68,3.87,3.98)
        if k=='groundcover':return (.25,.12,.10),(1.43,1.69,1.92)
        if MODELS[k]=='Shrub':return (.87,.68,.52),(1.15,1.39,1.77)
        return (1,1,1),(3.67,4.19,4.41)
    if k=='hedge':return (1,1,1),(3.43,5.03,6.32)
    if k=='willow':return (1.,.932,.866),(3.93,4.96,5.76)
    if k=='flowers':return (.346,.104,.025),(1.36,2.21,2.73)
    if k=='groundcover':return (.174,.051,.014),(1.68,2.37,2.77)
    if k=='bedgreen':return (.235,.056,.018),(1.54,1.94,2.18)
    if k=='reed':return (.542,.411,.31),(1.16,1.49,1.67)
    if k=='shrub':
        if archive=='trees':return (.756,.312,.088),(1.43,2.23,3.91)
        return (.557,.174,.064),(1.39,1.99,2.42)
    if archive=='trees':return (.987,.761,.518),(4.17,5.39,7.54)
    return (.923,.586,.311),(4.63,5.84,7.91)

def batches():
    far=[]
    for archive in BOOKS:
        with cm.Geometry(cm.DATA/(archive+'.yc')) as g:
            for key in g:
                x,z,l=map(int,key.split(','))
                if not (-25<=x<=30 and -22<=z<=13):continue
                if l==1 and archive not in ('trees','extras'):continue
                _,inst=g.read(key)
                for k,t in inst.items():
                    if k not in MODELS:continue
                    # far_plane, far_poplar and far_willow duplicate the near
                    # instances. far_tree is a unique peripheral population.
                    if k=='far_tree':
                        far.append((archive,k,t.copy()))
                    else:yield archive,k,t
    yield from far

def main():
    meta=json.loads((A/'flora.json').read_text('utf8'))['models']
    data={k:[] for k in meta}
    grids={k:Spacing(r) for k,r in [('tree',11.),('hedge',6.46),('bed',4.),('flower',2.91)]}
    counts,source,excluded=Counter(),Counter(),0
    for archive,k,t in batches():
        model=MODELS[k]
        layer={'Shrub':'bed','Hedge':'hedge','Bloom':'flower'}.get(model,'tree')
        e,n,h=t[:,3],-t[:,11],t[:,7]
        protected_area=protected(e,n)
        excluded+=int(protected_area.sum())
        source[layer]+=len(t)
        priority=zone(e,n)
        pct,distance=rules(k,archive)
        use=(~protected_area)&(random.random(len(t))<np.asarray(pct)[priority])
        if layer=='tree':use&=(h>-.69)&(h<1.06)
        elif k!='reed':use&=(h>-.38)&(h<.55)
        if not np.any(use):continue
        m=t[:,:12].reshape(-1,3,4)
        su,sz,sv=np.linalg.norm(m[:,:,:3],axis=1).T
        yaw=np.rad2deg(np.arctan2(-m[:,2,0],m[:,0,0]))
        for i in np.flatnonzero(use):
            x,y,z=float(e[i]),float(n[i]),float(h[i])
            level=int(priority[i])
            a,b,c=float(su[i]),float(sv[i]),float(sz[i])
            if min(a,b,c)<.081:continue
            if not grids[layer].allow(x,y,distance[level]):continue
            if k=='hedge':
                # Keep representative planted run centres and compensate for
                # spacing in the source's own long-axis direction.
                a=min(3.19,a*(1.792,2.525,2.676)[level])
            elif k=='groundcover':a,b,c=a*1.257,b*1.297,c*.381
            elif k=='reed':a,b,c=a*.912,b*.947,c*1.295
            elif k=='plane0':c*=.976
            elif k=='plane1':c*=1.026
            elif k=='plane2':c*=.991
            elif k=='poplar0':c*=.984
            elif k=='poplar1':c*=1.023
            elif k=='cedar0':a,b,c=a*1.395,b*1.394,c*.921
            elif k=='cedar1':a,b,c=a*.912,b*.917,c*.78
            elif k=='far_tree':a,b,c=a*.789,b*.791,c*.898
            data['SM_Flora_'+model].append([round(x,3),round(y,3),round(z,3),
                round(a,3),round(b,3),round(c,3),round(float(yaw[i]),2)])
            counts[layer]+=1
    for name,instances in data.items():
        # Retain spatial locality when the engine adds foliage in batches.
        instances.sort(key=lambda p:(int(p[0]//256),int(p[1]//256),round(p[0]),p[1]))
        arr=np.array(instances)
        assert arr.shape[1]==7 and np.isfinite(arr).all() and np.min(arr[:,3:6])>0.
        assert not np.any(protected(arr[:,0],arr[:,1]))
        print(name,len(arr),'median height',round(float(np.median(arr[:,5])*meta[name]['size'][2]),2))
    print('SOURCE',dict(source),'SCHOOL REGION',excluded,'KEPT',dict(counts),sum(counts.values()))
    p=A/'forest.json'
    p.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')),'utf8')
    print('FOREST',round(p.stat().st_size/1048576,3),'MiB')
if __name__=='__main__':main()
