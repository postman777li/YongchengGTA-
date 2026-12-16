"""Resample public CMU-BVH capture for the project rig.
BVH conversion by Bruce Hahne (2010 release).
The data used in this project was obtained from mocap.cs.cmu.edu.
The database was created with funding from NSF EIA-0196217.
"""
from citizen_mesh import *
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.signal import find_peaks
from functools import lru_cache
from math import pi
def vec(r,v):
    return (r@np.array(v)[...,None])[...,0]
def invert(r):return np.swapaxes(r,-1,-2)
def power(r,t):
    return Rot.from_rotvec(Rot.from_matrix(r).as_rotvec()*np.array(t)[...,None]).as_matrix()
def axisrotate(axis,angles):
    return Rot.from_euler(axis,np.asarray(angles)[...,None]).as_matrix()
def yaw(r):return np.unwrap(np.arctan2(r[:,0,2],r[:,2,2]))
def from_to(a,b):
    a,b=norm(np.asarray(a)),norm(np.asarray(b))
    c=np.cross(a,b)
    dot=np.sum(a*b,axis=-1)
    return Rot.from_rotvec(norm(c)*np.arccos(dot.clip(-1,1))[...,None]).as_matrix()
def read_clip(id):
    source=WORK/'dl'/(id+'.bvh')
    text=source.read_text('ascii')
    hdr,samples=text.split('MOTION')
    parent={};offset={};bones=[];stack=[]
    for l in hdr.strip().splitlines():
        w=l.split()
        if not w:continue
        if w[0] in ('ROOT','JOINT','End'):
            name=w[1] if w[0]!='End' else stack[-1]+':end'
            if w[0]!='End':bones.append(name)
            parent[name]=stack[-1] if stack else ''
        elif w[0]=='{':stack.append(name)
        elif w[0]=='}':stack.pop()
        elif w[0]=='OFFSET':offset[stack[-1]]=np.array(w[1:],float)
        elif w[0]=='CHANNELS':
            assert ' '.join(w[-3:])=='Zrotation Yrotation Xrotation'
    samples=samples.strip().splitlines()
    fps=round(1./float(samples[1].split()[-1]))
    data=np.fromstring(' '.join(samples[2:]),sep=' ',dtype=float).reshape(int(samples[0].split()[-1]),-1)
    assert fps==120
    rot,world={},{}
    local=Rot.from_euler('ZYX',data[:,3:].reshape(-1,3),degrees=True).as_matrix().reshape(len(data),-1,3,3)
    for n,k in parent.items():
        q=local[:,bones.index(n)] if n in bones else np.eye(3)
        rot[n]=rot[k]@q if k else q
        world[n]=world[k]+vec(rot[k],offset[n]) if k else data[:,:3]
    # Calibrate per performer from two leg chains, not the noisy root track.
    l=np.mean([sum(np.linalg.norm(offset[s+b]) for b in ('Leg','Foot')) for s in ('Left','Right')])
    for k in world:world[k]*=.874/l
    return world,rot,offset
def motion(id):
    w,r,off=read_clip(id)
    root=w['Hips'][1:].copy()
    t=np.arange(len(root))/120.
    heading=smooth(yaw(r['Hips'][1:]),11)
    vel=smooth(np.gradient(root,axis=0)*120.,4,axis=0)
    pace=np.linalg.norm(vel[:,[0,2]],axis=1)
    foot={}
    for s in ('Left','Right'):
        heel=w[s+'Foot'][1:]
        toe=w[s+'ToeBase:end'][1:]
        sp=np.minimum(*[np.linalg.norm(smooth(np.gradient(x,axis=0)*120.,2,axis=0),axis=1) for x in (heel,toe)])
        h=np.minimum(heel[:,1]-np.percentile(heel[:,1],4),toe[:,1]-np.percentile(toe[:,1],4))
        stick=np.clip(1.34-h/.075,0,1)*np.clip(1.38-sp/1.05,0,1)
        local=vec(axisrotate('y',-heading),heel-root)
        foot[s]=dict(local=local,stick=smooth(stick,1.6),speed=sp,h=h)
    return w,r,off,root,heading,pace,foot
def info(id):
    w,r,o,root,h,v,f=motion(id)
    idx=list(range(0,len(h),max(1,min(120,len(h)//7))))[:11]
    data=[np.round(v[idx].mean(),1)]
    deg=np.rad2deg(h)
    s=' '.join('%2d:%s' % (int(round(x*10)),int(round(y))) for x,y in zip(v[idx],deg[idx]))
    rows=[]
    for k in f:
        frame=find_peaks(f[k]['local'][:,2],distance=47,prominence=.26)[0]
        rows.append(','.join(map(str,frame[:7])))
    print(id,len(h),('v%.1f'%np.median(v)),s,' + '.join(rows))
if __name__=='__main__':
    for p in sys.argv[1:] or [x.stem for x in (WORK/'dl').glob('*.bvh')]:info(p)
