"""Bake the existing player FBX into three rigid two-wheel rider poses, in metres.
Blender -b -t 2 -P rider_export.py. Only work/rider is written.
"""
from pathlib import Path
import bpy, math, json, numpy as np
from mathutils import Vector, Matrix

D=Path(__file__).resolve().parents[1]
W=D/'work'/'rider'
W.mkdir(parents=True,exist_ok=True)
src=D/'work/rig/SK_YC_Face.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(src),use_anim=False,automatic_bone_orientation=False,use_prepost_rot=True,ignore_leaf_bones=False,use_custom_normals=False)
bpy.context.view_layer.update()
arm=next(a for a in bpy.context.scene.objects if a.type=='ARMATURE')
base=next(a for a in bpy.context.scene.objects if a.type=='MESH')
bones={b.name:np.array(arm.matrix_world@b.head_local,dtype=float) for b in arm.data.bones}
p=np.empty((len(base.data.vertices),3),'f')
base.data.vertices.foreach_get('co',p.ravel())
M=np.array(base.matrix_world)
p=p@M[:3,:3].T+M[:3,3]
assert 1.59<bones['head'][2]<1.67 and 1.7<float(p[:,2].max())<2.04
groups=[g.name for g in base.vertex_groups]
ids=np.zeros((len(p),4),dtype=np.int32)
weights=np.zeros_like(ids,dtype=float)
for v in base.data.vertices:
    pairs=sorted(((g.weight,g.group) for g in v.groups if g.weight>0),reverse=True)[:4]
    for col,(w,i) in enumerate(pairs):weights[v.index,col]=w;ids[v.index,col]=i
assert weights[:,0].min()>0
for mat in base.data.materials:
    if mat:mat.name=mat.name.split('.')[0]
def unit(x):
    a=np.asarray(x,float)
    return a/max(1.e-10,np.linalg.norm(a))
def frame(f,l):
    f=unit(f)
    up=unit(np.cross(f,l))
    return np.column_stack([f,np.cross(up,f),up])
def rx(degrees):
    return np.array(Matrix.Rotation(math.radians(degrees),3,'X'))
def point(T,p):
    R,t=T
    return R@p+t
def transform(a,b,R):
    return R,b-R@a
def aim(a,b,c,d):
    return transform(a,c,np.array(Vector(b-a).rotation_difference(Vector(d-c)).to_matrix()))
def ik(a,b,c,A,C,pole):
    # Law of cosines on the actual two-bone lengths, preserving the elbow/knee plane.
    upper=np.linalg.norm(b-a);lower=np.linalg.norm(c-b)
    axis=unit(C-A)
    front=unit(pole-np.dot(axis,pole)*axis)
    D=np.linalg.norm(C-A)
    assert abs(upper-lower)<D<upper+lower+.001,(a,b,c,A,C,D,upper+lower)
    t=(upper*upper-lower*lower+D*D)/(2*D)
    return A+t*axis+math.sqrt(max(0.,upper*upper-t*t))*front
def mul(a,b):
    a=np.asarray(a);b=np.asarray(b)
    return np.concatenate([a[...,:1]*b[...,:1]-np.sum(a[...,1:]*b[...,1:],axis=-1,keepdims=True),
                           a[...,:1]*b[...,1:]+a[...,1:]*b[...,:1]+np.cross(a[...,1:],b[...,1:])],axis=-1)
def skin(mapping):
    # Dual quaternions preserve sleeve volume around the tucked elbows and knees.
    R=np.zeros((len(groups),4));D=np.zeros_like(R)
    for i,n in enumerate(groups):
        mat,offset=mapping[n]
        R[i]=np.array(Matrix(mat.tolist()).to_quaternion())
        D[i]=.5*mul(np.r_[0.,offset],R[i])
    signs=np.where(np.sum(R[ids]*R[ids[:,0:1]],axis=-1)<0,-1.,1.)
    w=(weights*signs)[...,None]
    q=(R[ids]*w).sum(1)
    norm=np.linalg.norm(q,axis=-1,keepdims=True)
    q/=norm
    dual=(D[ids]*w).sum(1)/norm
    conj=q*np.array([1.,-1.,-1.,-1.])
    rotated=mul(mul(q,np.c_[np.zeros(len(p)),p]),conj)
    return (rotated+2*mul(dual,conj))[:,1:]
def pose(style):
    cycle=style=='Cycle';scooter=style=='Scooter'
    hips=np.array([0.,.334 if scooter else .238,.932 if scooter else .913])
    pitch=19. if scooter else (17. if cycle else 12.5)
    trunk=transform(bones['pelvis'],hips,rx(pitch))
    T={k:trunk for k in groups}
    T['pelvis']=transform(bones['pelvis'],hips,rx(6.))
    neck=bones['neck_01']
    for k in ('neck_01','neck_02','head'):
        T[k]=transform(neck,point(trunk,neck),rx(3.2))
    data={}
    for s,side in [(1.,'l'),(-1.,'r')]:
        def key(name):return name+'_'+side
        def b(name):return bones[key(name)]
        # Work in the original FBX frame: +X is anatomical left, -Y is forward.
        # Vehicle station and saddle dimensions come from traffic_bikes.py.
        hip=point(T['pelvis'],b('thigh'))
        if cycle:
            # Unequal crank angles; contact is beneath the ball of the foot.
            pedal=np.array([.171*s,.163+.109*s,.237-.061*s+.0145])
            ankle=pedal-(b('ball')-b('foot'))
        else:
            board=.343 if scooter else .305
            ankle=np.array([(.105 if scooter else .089)*s,.027 if scooter else .009,board+b('foot')[2]-.004])
        knee=ik(b('thigh'),b('calf'),b('foot'),hip,ankle,np.array([s*(.27 if cycle else .375),-1.,.13]))
        T[key('thigh')]=aim(b('thigh'),b('calf'),hip,knee)
        T[key('calf')]=aim(b('calf'),b('foot'),knee,ankle)
        T[key('foot')]=T[key('ball')]=transform(b('foot'),ankle,np.eye(3))
        # Bar axis runs from its brake housing toward the end cap. Each phalanx
        # has its own transform around the 23 mm rubber grip.
        grip=np.array([.278*s,-.210,1.036])
        U=unit([.133*s,.05,.013]);F=unit(np.cross(U,[0.,0.,s]));N=s*np.cross(F,U)
        wrist=grip-.062*F+.041*N
        shoulder=point(trunk,b('upperarm'))
        elbow=ik(b('upperarm'),b('lowerarm'),b('hand'),shoulder,wrist,np.array([s*.58,.88,-.77]))
        T[key('upperarm')]=aim(b('upperarm'),b('lowerarm'),shoulder,elbow)
        T[key('lowerarm')]=aim(b('lowerarm'),b('hand'),elbow,wrist)
        for name in ('lowerarm_twist_01','lowerarm_twist_02'):T[key(name)]=T[key('lowerarm')]
        tips=['index','middle','ring','pinky']
        met=np.stack([b(k+'_01') for k in tips])
        line=frame(met.mean(0)-b('hand'),met[-1]-met[0])
        hand=transform(b('hand'),wrist,frame(F-.119*N,U)@line.T)
        T[key('hand')]=hand
        for finger in tips+['thumb']:
            joints=[b(finger+'_0'+str(i)) for i in (1,2,3)]
            pos=point(hand,joints[0])
            u=float((pos-grip)@U)
            if finger=='thumb':
                next_pos=[grip-.038*U-.038*F+.001*N,grip-.036*U-.018*F-.027*N,grip-.026*U+.008*F-.032*N]
            else:
                origin=grip+u*U
                next_pos=[origin+.031*F-.008*N,origin+.014*F-.029*N,origin-.008*F-.032*N]
            for i,dest in enumerate(next_pos):
                src=joints[i]
                tail=joints[i+1] if i<2 else src+(src-joints[1])
                T[key(finger+'_0'+str(i+1))]=aim(src,tail,pos,dest)
                pos=dest
        data[side]=dict(ankle=ankle.tolist(),knee=knee.tolist(),elbow=elbow.tolist(),grip=grip.tolist())
    verts=skin(T)
    # Match the road meshes' local +X forward, +Y left, +Z up. The vehicle's
    # parked lean is applied by the Blueprint to both grips at once.
    v=np.c_[-verts[:,1],verts[:,0],verts[:,2]]
    assert np.isfinite(v).all() and 1.51<v[:,2].max()<1.96 and v[:,2].min()>.104
    name='SM_YCRider_'+style
    me=base.data.copy()
    me.name=name
    me.vertices.foreach_set('co',np.ascontiguousarray(v,dtype='f').ravel())
    me.update()
    ride=bpy.data.objects.new(name,me)
    bpy.context.scene.collection.objects.link(ride)
    bpy.ops.object.select_all(action='DESELECT')
    ride.select_set(True)
    bpy.context.view_layer.objects.active=ride
    bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=str(W/(name+'.fbx')),use_selection=True,global_scale=1.,apply_unit_scale=True,axis_forward='-Z',axis_up='Y',object_types={'MESH'},mesh_smooth_type='FACE',use_mesh_modifiers=False,colors_type='SRGB',bake_anim=False,path_mode='STRIP',embed_textures=False)
    data['bounds']=[v.min(0).tolist(),v.max(0).tolist()]
    data['slots']=[mat.name for mat in me.materials]
    print(name,data['bounds'],len(me.vertices),flush=True)
    bpy.data.objects.remove(ride,do_unlink=True)
    bpy.data.meshes.remove(me)
    return data
report={k:pose(k) for k in ('Step','Scooter','Cycle')}
(W/'poses.json').write_text(json.dumps(report,indent=2),'utf8')

