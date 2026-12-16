"""Retarget, clean and phase-align CMU captures. Output root-local motion
with shoe contacts and future trajectory descriptors at 60Hz. World motion
remains under the collision controller. No CMU source files are packed.
"""
from perform import *
from scipy.ndimage import minimum_filter1d
from collections import OrderedDict
HAND={'Left':6,'Right':14}
def get_rig(key='lin'):
    b=(WORLD/('walker_'+key+'.yc')).read_bytes()
    return json.loads(b[4:4+int.from_bytes(b[:4],'little')])
RIG=get_rig()
REST=np.array(RIG['rest'])[:22]
PARENT=RIG['parent'][:22]
def fk(q,p):
    coords=[p]
    for j,i in enumerate(PARENT[1:],1):coords.append(coords[i]+vec(q[i],REST[j]-REST[i]))
    return coords
def fit_rot(s,t):
    return from_to(REST[t+1]-REST[t],s)
@lru_cache(None)
def support_mesh():
    # Weighted coefficients for the vertical coordinate of each dressed
    # vertex. Include the hair, back, elbow and fingers in floor support.
    from scipy.sparse import csr_matrix
    rest,parents,parts=person('lin')
    group=np.arange(len(rest))
    for j in range(22,len(rest)):group[j]=group[parents[j]]
    cloud=[]
    for part in parts:
        p,_,_,_,b,w,_,_=channels(part)
        m=np.zeros((len(p),22,4),'f')
        for j in range(4):
            idx=group[b[:,j]]
            m[np.arange(len(p)),idx]+=np.c_[p-rest[idx],np.ones(len(p))]*w[:,j,None]
        cloud.append(m.reshape(len(p),-1))
    return csr_matrix(np.concatenate(cloud))
def floor_track(q,coords):
    t=np.concatenate((np.stack(q,1)[:,:,1],np.stack(coords,1)[:,:,1:2]),axis=2).reshape(len(q[0]),-1)
    return -np.concatenate([(support_mesh()@block.T).min(axis=0) for block in np.array_split(t,10)])
def retarget(name):
    w,r,o,root,heading,v,feet=motion(name)
    n=len(root)
    # Separate facing from the hip's side-to-side swing. Weight feet and forward
    # velocity for straight paths. Keep facing for stops and tight pivots.
    ground_take=name in ('90_18','140_08','140_09')
    if ground_take:
        ref_slice=slice(0,40) if name=='90_18' else slice(-50,None)
        face=np.full(n,np.median(heading[ref_slice]))
    elif name in ('38_04','69_17','69_18','16_17','16_19','16_41','16_43','16_51','16_53','16_52','16_54','69_13'):
        face=smooth(heading,8)
    elif name=='13_17':
        face=smooth(heading,24)
    else:face=np.full(n,np.median(heading))
    base=axisrotate('y',-face)
    def ref(k):return base@r[k][1:]@r[k][0].T
    q=[None]*22
    hips=ref('Hips')
    q[0]=hips
    q[1]=ref('LowerBack')
    q[2]=ref('Spine')
    q[3]=ref('Spine1')
    q[4]=ref('Neck')
    q[5]=ref('Head')
    # Per-performer T poses carry a sizeable neck / shoulder offset. Use the
    # original dynamic head movement around a neutral level gaze. In the
    # standing take the performer looks around the studio almost 90 degrees.
    for j in ([] if ground_take else [3,4,5]):
        angles=np.unwrap(Rot.from_matrix(q[j]).as_euler('YXZ'),axis=0)
        angles-=np.round(angles.mean(0)/(2*pi))*(2*pi)
        if name=='82_08':
            strength=np.array([.105,.16,.22]) if j!=3 else np.array([.42,.62,.58])
            angles=(angles-np.median(angles,axis=0))*strength
            angles[:,1]+=(-.008,.008,.024)[j-3]
        elif name!='13_17':
            bias=np.median(angles,axis=0)
            is_curve=name in ('38_04','16_17','16_19','16_41','16_43','69_17','69_18')
            angles[:,0]-=bias[0]*(.43 if is_curve else .88)
            angles[:,2]-=bias[2]*(.39 if is_curve else .96)
            if j==5:
                angles[:,1]=.70*(angles[:,1]-bias[1])+.043+.13*abs(bias[1])
                angles[:,2]*=.58
            if j==4:angles[:,1]=.85*angles[:,1]+.03
        q[j]=Rot.from_euler('YXZ',angles).as_matrix()
    for side,j in HAND.items():
        sign=1 if j==6 else -1
        for d,idx in [('UpLeg',j),('Leg',j+1)]:
            k=side+d
            # T pose suggests shin spacing narrower than the game actor.
            # Rotate its normal to the source segment and offset it slightly
            # for the target hip socket and sole width.
            goal=vec(base,w[side+('Leg' if d=='UpLeg' else 'Foot')][1:]-w[k][1:])
            goal[:,0]+=sign*(.006 if d=='UpLeg' else .001)
            current=ref(k)
            q[idx]=from_to(vec(current,REST[idx+1]-REST[idx]),goal)@current
        a=ref(side+'Foot')
        # BVH shoe alignment varies between performers. Fit the sole normal
        # to level only at a genuinely stationary, planted foot.
        stick=feet[side]['stick']
        toes=vec(base,w[side+'ToeBase'][1:]-w[side+'Foot'][1:])
        pitch=np.arctan2(-toes[:,1],np.hypot(toes[:,0],toes[:,2]))
        quiet=(stick>.6)&(feet[side]['speed']<.32)
        if quiet.sum()<4:quiet=stick>.4
        normal_pitch=np.percentile(pitch[quiet],36) if quiet.any() else .294
        tilt=(pitch-np.clip(normal_pitch,.20,.52)).clip(-.51,1.54)
        turn=np.arctan2(toes[:,0],toes[:,2])
        turn=np.arctan2(np.sin(turn),np.cos(turn)).clip(-1.28,1.28)
        q[j+2]=axisrotate('y',turn*.84+sign*.037)@axisrotate('x',tilt)
        q[j+3]=q[j+2]@axisrotate('x',np.minimum(0,-tilt)*(.60*stick))
        if ground_take:
            static=Rot.from_matrix(a[ref_slice]).mean().as_matrix()
            q[j+2]=a@static.T@axisrotate('y',np.full(n,sign*.115))
            q[j+3]=q[j+2]
        # Shoulder blades, not only the elbows, drive arm motion.
        q[j+4]=power(ref(side+'Shoulder')@invert(q[3]),.68)@q[3]
        for d,child,idx in [('Arm','ForeArm',j+5),('ForeArm','Hand',j+6)]:
            k=side+d
            goal=vec(base,w[side+child][1:]-w[k][1:])
            # Help the arm clear the hip on this wider rig.
            goal[:,0]+=sign*(.024 if d=='Arm' else .003)
            if name=='82_08':
                goal[:,2]-=.051 if d=='Arm' else .023
            if name in ('16_15','16_21','07_01','08_04'):
                goal[:,0]-=.012*sign
            orient=base@r[k][1:]@fit_rot(o[side+child],idx)
            q[idx]=from_to(vec(orient,REST[idx+1]-REST[idx]),goal)@orient
        q[j+7]=axisrotate('x',np.full(n,.125))@q[j+6]@axisrotate('z',sign*.038)
    # World root motion around an approximately straight local path. Retain
    # lateral weight shifts. Body height follows the lower shoe, with free flight
    # using the capture, so running and jumping do not become a grounded walk.
    local=vec(base,root-smooth(root,22,axis=0))
    local[:,0]*=.90
    local[:,2]*=.34
    local[:,1]=0
    pos=fk(q,local)
    soles=[]
    for side,j in HAND.items():
        ankle=pos[j+2]
        sole=np.minimum((ankle+vec(q[j+2],[0,-.089,-.044]))[:,1],(pos[j+3]+vec(q[j+3],[0,-.023,.052]))[:,1])
        soles.append(sole)
    height=-np.min(soles,axis=0)
    fixed=np.maximum(feet['Left']['stick'],feet['Right']['stick'])
    y=root[:,1].copy()
    bias=np.median((height-y)[fixed>.52]) if (fixed>.52).any() else np.median(height-y)
    y+=bias
    ground=np.maximum(fixed,.09)
    local[:,1]=smooth(np.maximum(height,(1-ground)*y+ground*height),2.4)
    for i,a in enumerate(q):
        q[i]=Rot.from_matrix(smooth(a,1.1,axis=0)).as_matrix()
    if ground_take:
        local[:,1]=0.
        raw=floor_track(q,fk(q,local))
        if name=='90_18':
            # Feet can leave the ground while falling. Preserve ballistic
            # travel above the highest minimum support position.
            normy=(root[:,1]-np.median(root[-40:,1]))/np.ptp(root[:,1])
            raw=np.maximum(raw,np.median(raw[-40:])+normy*(np.median(raw[:40])-np.median(raw[-40:]))-.009)
            progress=np.clip((np.arange(n)-69)/85,0.,1.)
            local[:,2]=-.595*(progress*progress*(3-2*progress))
        else:
            displacement=vec(base,root-np.median(root[-90:],axis=0))
            local[:,[0,2]]=displacement[:,[0,2]]*[.64,.80]
        local[:,1]=smooth(raw,2.75)-.003
    p=fk(q,local)
    rel=np.stack([invert(q[parent])@q[i] if parent>=0 else q[i] for i,parent in enumerate(PARENT)],axis=1)
    l,r0=feet['Left']['stick'],feet['Right']['stick']
    if name in ['82_08','16_01','16_05']:
        l=np.maximum(l,(feet['Left']['h']<.021)*.85)
        r0=np.maximum(r0,(feet['Right']['h']<.021)*.85)
    features=np.c_[local,l,r0,v,face,p[8]-local,p[16]-local,p[13]-local,p[21]-local]
    return rel,features
# Per-cycle timing is normalized to a left foot strike at phase 0.
# name, source, first frame, last frame (included), phase offset
LIST=[
 ('idle','82_08',52,976,-1),
 ('slow','16_15',132,270,0),
 ('walk','16_21',37,155,0),
 ('amble','07_01',57,187,0),
 ('casual','08_04',36,194,0),
 ('jog','16_35',3,101,0),
 ('run','16_45',13,99,.5),
 ('dash','16_55',105,177,0),
 ('launch','16_55',2,122,-1),
 ('start','16_31',28,204,-1),
 ('start_b','16_32',76,242,-1),
 ('halt','16_33',86,264,-1),
 ('halt_b','16_34',106,318,-1),
 ('brake','16_08',32,216,-1),
 ('brake_b','16_57',46,252,-1),
 ('left','16_17',192,414,-1),
 ('right','16_19',140,322,-1),
 ('cut_l','16_41',6,154,-1),
 ('cut_r','16_43',12,194,-1),
 ('pivot','38_04',246,468,-1),
 ('pivot_b','38_04',716,948,-1),
 ('in_l','69_17',98,260,-1),
 ('in_r','69_18',118,302,-1),
 ('jump','16_05',85,241,-1),
 ('hop','16_01',71,227,-1),
 ('punch','13_17',206,274,-1),
 ('jab','13_17',334,384,-1),
 ('wave','141_16',6,258,-1),
 ('fall','90_18',56,218,-1),
 ('rise','140_08',12,718,-1),
 ('rise_b','140_09',24,644,-1),
]
def cyclic_pose(q,d,offset,mode):
    if offset<0 and mode!='idle':return q,d
    # Distribute residual loop mismatch across both margins.
    n=len(q)-1
    width=min(n//4,35 if mode=='idle' else 12)
    averages=Rot.from_matrix(q[0]).as_quat()
    other=Rot.from_matrix(q[-1]).as_quat()
    dest=Rot.from_quat(averages+other*np.where((averages*other).sum(-1,keepdims=True)<0,-1,1)).as_matrix()
    mid=(d[0]+d[-1])*.5
    for end,direction in [(0,1),(n,-1)]:
        diff=Rot.from_matrix(dest@invert(q[end])).as_rotvec()
        delta=mid-d[end]
        for i in range(width):
            w=.5+.5*np.cos(i*pi/width)
            q[end+direction*i]=Rot.from_rotvec(w*diff).as_matrix()@q[end+direction*i]
            d[end+direction*i]+=w*delta
    if offset>0:
        q[:-1]=np.roll(q[:-1],int(n*offset),axis=0);q[-1]=q[0]
        d[:-1]=np.roll(d[:-1],int(n*offset),axis=0);d[-1]=d[0]
    return q,d
def bank():
    data={};binary=bytearray()
    prev={};frames=0
    for key,name,a,b,offset in LIST:
        if name not in prev:
            prev[name]=retarget(name)
        q,d=prev[name]
        assert b<len(q),(key,len(q))
        q=q[a:b+1].copy();d=d[a:b+1].copy()
        q,d=cyclic_pose(q,d,offset,key)
        d[:,6]-=d[0,6]
        quat=Rot.from_matrix(q[::2].reshape(-1,3,3)).as_quat().reshape(-1,88)
        values=np.c_[d[::2],quat].astype('<f4')
        assert np.isfinite(values).all()
        data[key]={'take':name,'begin':a,'end':b,'offset':frames,'count':len(values),'speed':round(float(d[:,5].mean()),5),'arc':float(d[-1,6])}
        binary.extend(values.tobytes());frames+=len(values)
        print(key,values.shape,np.round(d[:,1].min(),3),np.round(d[:,1].max(),3),round(np.rad2deg(d[-1,6])))
    meta=json.dumps(dict(rate=60,stride=values.shape[1],clips=data),separators=(',',':')).encode('ascii')
    (WORLD/'performance.yc').write_bytes(struct.pack('<I',len(meta))+meta+binary)
    (WORK/'performance.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':bank()
