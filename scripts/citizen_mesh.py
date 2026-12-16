"""Prepare dressed, rigged city characters using the CC0 MakeHuman game rig.
Inputs: MPFB 2.0.6-rc2 data, MakeHuman system assets, see actors_sources.py.
All coordinates are metres (+Y up, +Z forward, +X actor's left).
The runtime format stores a linear-blend skin with up to four influences.
"""
import json,struct,re,shutil,hashlib,gzip,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work/v3'
MH=WORK/'mh'
DATA=MH/'mpfb/data'
GAME=ROOT/'04_game'
BANK=GAME/'assets/people'
WORLD=GAME/'world'
# Stable order for animation layers, retargeting and IK.
NAMES=['pelvis','spine_01','spine_02','spine_03','neck_01','head']
for side in ('l','r'):
    NAMES.extend(s+'_'+side for s in ['thigh','calf','foot','ball','clavicle','upperarm','lowerarm','hand'])
for side in ('l','r'):
    NAMES.extend(f'{f}_0{j}_{side}' for f in ('thumb','index','middle','ring','pinky') for j in range(1,4))
# Body type, outfit, hair, shoes, brows, height, maturity, athletic build, head shaping
LOOKS={
'lin':('male','male_casualsuit01','short01','shoes05','eyebrow009',1.794,.205,.60,{'head-square':.39,'head-rectangular':.21, 'nose-scale-depth-incr':.16, 'chin-prominent-incr':.18,'chin-width-incr':.23,'eyebrows-trans-down':.06,'mouth-lowerlip-height-decr':.17,'nose-width2-decr':.1,'chin-bones-incr':.17}),
'jiang':('male','male_casualsuit05','short02','shoes04','eyebrow003',1.765,.29,.18,{'head-round':.25}),
'chen':('female','female_casualsuit01','ponytail01','shoes05','eyebrow006',1.667,.07,.14,{'head-oval':.18}),
'he':('male','male_casualsuit06','short04','shoes06','eyebrow004',1.744,.04,.28,{'head-oval':.3}),
'yu':('female','female_sportsuit01','bob02','shoes05','eyebrow006',1.626,.25,.04,{'head-round':.23}),
'li':('male','male_casualsuit03','short04','shoes01','eyebrow009',1.713,.64,.09,{'head-fat-incr':.27}),
'merchant':('male','male_worksuit01','short04','shoes04','eyebrow003',1.728,.35,.27,{'head-square':.32}),
'office':('female','female_elegantsuit01','long01','shoes04','eyebrow006',1.674,.30,.12,{'head-rectangular':.12}),
}
def norm(x):return x/np.maximum(1.e-10,np.linalg.norm(x,axis=-1,keepdims=True))
def load(p):return json.loads(p.read_text('utf8'))
@lru_cache(None)
def mesh(p):
    vertices=[];uv=[];groups={};faces=[];g=''
    for l in p.read_text('utf8',errors='replace').splitlines():
        s=l.split()
        if not s:continue
        if s[0]=='v':vertices.append(s[1:4])
        elif s[0]=='vt':uv.append(s[1:3])
        elif s[0]=='g':g=s[1]
        elif s[0]=='f':
            inds=[(int(t.split('/')[0])-1,int(t.split('/')[1])-1) for t in s[1:]]
            groups.setdefault(g,set()).update(i[0] for i in inds)
            if p.stem=='base' and g!='body':continue
            for i in range(1,len(inds)-1):faces.append([inds[0],inds[i],inds[i+1]])
    uv=np.array(uv,float);uv[:,1]=1-uv[:,1]
    return np.asarray(vertices,float),uv,np.asarray(faces,np.int32),{k:sorted(v) for k,v in groups.items()}
@lru_cache(None)
def target(t):
    d=np.zeros_like(mesh(DATA/'3dobjs/base.obj')[0])
    with gzip.open(DATA/'targets'/(t+'.target.gz'),'rt') as f:
        data=[s for s in f if s.strip() and not s.startswith('#')]
        if not data:return d
        rows=np.loadtxt(data)
        if not len(rows):return d
        rows=np.atleast_2d(rows)
        d[rows[:,0].astype(int)]=rows[:,1:4]
    return d
@lru_cache(None)
def standard():
    p,uv,faces,group=mesh(DATA/'3dobjs/base.obj')
    rig=load(DATA/'rigs/standard/rig.game_engine.json')
    weights=load(DATA/'rigs/standard/weights.game_engine.json')['weights']
    w=np.zeros((len(p),len(NAMES)))
    for k,v in weights.items():
        if len(v)==0:continue
        j=NAMES.index(k) if k!='Root' else 0
        pairs=np.array(v)
        w[pairs[:,0].astype(int),j]=pairs[:,1]
    parent=[NAMES.index(rig[k]['parent']) if rig[k]['parent']!='Root' else -1 for k in NAMES]
    assert all(n<j for j,n in enumerate(parent))
    return p,uv,faces,group,rig,w,parent
def person(key):
    sex,clothes,hair,shoes,brows,height,maturity,muscle,extra=LOOKS[key]
    p,uv,faces,group,rig,w,parent=standard()
    v=p.copy()
    for age,mix in [('young',1-maturity),('old',maturity)]:
        v+=target(f'macrodetails/asian-{sex}-{age}')*mix
        for name,amount in [('averagemuscle',1-muscle),('maxmuscle',muscle)]:
            v+=target(f'macrodetails/universal-{sex}-{age}-{name}-averageweight')*mix*amount
    for name,amount in extra.items():v+=target(name.split('-')[0]+'/'+name)*amount
    # A soft expression in the neutral pose and independent eyelid travel.
    v+=target('expression/units/asian/mouth-corner-puller')*.072
    v+=target('expression/units/asian/mouth-compression')*.225
    for side in ('l','r'):
        v+=target(f'eyes/{side}-eye-height2-incr')*(.19 if sex=='female' else .08)
        v+=target(f'cheek/{side}-cheek-bones-incr')*(.15 if sex=='female' else .23)
        v+=target(f'eyes/{side}-eye-bag-incr')*(.12 if sex=='female' else .21)
    blink=sum(target(f'expression/units/asian/eye-{lr}-closure') for lr in ('left','right'))
    pivots=np.array([v[group[rig[k]['head']['cube_name']]].mean(axis=0) for k in NAMES])
    size=height/np.ptp(v[group['body'],1])
    removed=set();parts=[]
    for role,name in [('outfit',clothes),('shoes',shoes),('hair',hair),('brows',brows),('eyes','high-poly')]:
        folder=MH/({'outfit':'clothes','shoes':'clothes','brows':'eyebrows'}.get(role,role))/name
        config=(folder/(name+'.mhclo')).read_text('utf8')
        spec=config.split('verts 0')[-1].split('delete_verts')
        if len(spec)>1:
            for x,y in re.findall(r'(\d+)(?:\s*-\s*(\d+))?',spec[1]):
                removed.update(range(int(x),int(y or x)+1))
        offsets=np.ones(3)
        for axis,a,b,c in re.findall(r'([xyz])_scale\s+(\d+)\s+(\d+)\s+([.0-9]+)',config):
            k='xyz'.index(axis);offsets[k]=abs(v[int(a),k]-v[int(b),k])/float(c)
        vert,tex,f,_=mesh(folder/(name+'.obj'))
        rows=[l.strip().split() for l in spec[0].splitlines() if l.strip() and l.strip()[0].isdigit()]
        assert len(rows)==len(vert),(name,len(rows),len(vert))
        rows=np.asarray([a if len(a)>1 else [a[0],'0','0','1','0','0','0','0','0'] for a in rows],float)
        j=rows[:,:3].astype(int)
        assoc=rows[:,3:6]
        coords=np.einsum('ij,ijk->ik',assoc,v[j])+rows[:,6:9]*offsets
        weights=np.einsum('ij,ijk->ik',assoc,w[j])
        if role in ('eyes','hair','brows'):
            weights[:]=0;weights[:,5]=1.
        if role=='eyes':
            # The high resolution proxy has a transparent outer cornea.
            # Keep the textured inner eyeball. The glass highlight is shaded.
            coat=(tex[f[:,:,1],0]>.87)&(tex[f[:,:,1],1]>.87)
            f=f[~coat.all(axis=1)]
            coords[:,2]+=.00112
        if role=='shoes':
            weights[:]=0
            for hip,sign in [(6,1),(14,-1)]:
                mask=coords[:,0]*sign>0
                heel=pivots[hip+2];toe=pivots[hip+3]
                roll=np.clip((coords[mask,2]-toe[2])*.96+.36,0.,1.)
                sock=np.clip((coords[mask,1]-heel[1]-.31)*.73,0.,.84)
                weights[mask,hip+1]=sock;weights[mask,hip+2]=(1-roll)*(1-sock);weights[mask,hip+3]=roll*(1-sock)
        if role=='outfit':
            # Avoid wrist and finger influences on trouser pockets.
            hand=np.zeros(len(weights),bool)
            for a in [13,21]:hand|=np.linalg.norm(coords-pivots[a],axis=1)*size<.15
            weights[~hand,22:]=0
        colour=folder/(name+'_diffuse.png')
        if role=='eyes':colour=MH/'eyes/materials/brown_eye.png'
        elif role=='brows':colour=folder/(name+'.png')
        assert colour.is_file(),colour
        extras=[folder/(name+s+'.png') for s in ('_normal','_ao')] if role=='outfit' and key in ('lin','jiang','chen') else []
        parts.append([role,coords,tex,f,weights,[colour]+extras,None])
    # Only include the exposed surface under the costume and no helper meshes.
    keep=~np.isin(faces[:,:,0],list(removed)).all(axis=1)
    skin=next((MH/'skins'/(('young' if maturity<.27 else 'middleage')+'_asian_'+sex)).glob('*_diffuse*.png'))
    parts.append(['skin',v,uv,faces[keep],w,[skin],blink])
    y0=min(a[1][a[3][:,:,0].ravel(),1].min() for a in parts)
    origin=[0,y0,0]
    rest=(pivots-origin)*size
    for item in parts:
        item[1]=(item[1]-origin)*size
        if item[6] is not None:item[6]=item[6]*size
    return rest,parent,parts
def basis_vectors(p,uv,tris):
    # Corner normals and tangents shared at the original OBJ positions.
    f=tris[:,:,0]
    e=p[f[:,1]]-p[f[:,0]];b=p[f[:,2]]-p[f[:,0]]
    n=np.cross(e,b)
    v=np.zeros_like(p)
    for i in range(3):np.add.at(v,f[:,i],n)
    v=norm(v)
    refs,idx=np.unique(tris.reshape(-1,2),axis=0,return_inverse=True)
    index=idx.reshape(-1,3)
    normals=v[refs[:,0]]
    u=uv[refs[:,1]]
    a1=u[index[:,1]]-u[index[:,0]];b1=u[index[:,2]]-u[index[:,0]]
    det=a1[:,0]*b1[:,1]-a1[:,1]*b1[:,0]
    inv=np.divide(1.,det,where=np.abs(det)>1.e-10,out=np.zeros_like(det))[:,None]
    tan=(e*b1[:,1,None]-b*a1[:,1,None])*inv
    bit=(b*a1[:,0,None]-e*b1[:,0,None])*inv
    t=np.zeros_like(normals);s=np.zeros_like(normals)
    for i in range(3):
        np.add.at(t,index[:,i],norm(tan))
        np.add.at(s,index[:,i],norm(bit))
    t=norm(t-np.sum(t*normals,axis=1,keepdims=True)*normals)
    none=np.linalg.norm(t,axis=1)<.5
    t[none]=norm(np.cross(normals[none],np.where((np.abs(normals[none,0])<.89)[:,None],[1.,0,0],[0,1.,0])))
    signs=np.where(np.sum(s*np.cross(normals,t),axis=1)>0,1.,-1.)
    return refs[:,0],u,normals,np.c_[t,signs],index
def channels(part):
    role,v,uv,f,w,tex,blink=part
    ids,u,n,t,index=basis_vectors(v,uv,f)
    w=w[ids].clip(0.,1.)
    bones=np.argsort(-w,axis=1,kind='stable')[:,:4]
    b=np.take_along_axis(w,bones,axis=1)
    faulty=b.sum(axis=1)<1.e-5
    if faulty.any():
        from scipy.spatial import cKDTree
        nn=cKDTree(v[ids[~faulty]]).query(v[ids[faulty]])[1]
        bones[faulty]=bones[~faulty][nn];b[faulty]=b[~faulty][nn]
    b/=b.sum(axis=1,keepdims=True)
    delta=np.zeros_like(n) if blink is None else blink[ids]
    return v[ids],n,t,u,bones,b,index,delta
def ray_bake(key,parts,rest):
    # Soft contact and cavity response on the actual dressed mesh. No
    # lighting is baked into the diffuse map. The red vertex channel is
    # short-range cosine-weighted visibility, the others are skin masks.
    from embreex.rtcore_scene import EmbreeScene
    from embreex.mesh_construction import TriangleMesh
    scene=EmbreeScene()
    objects=[TriangleMesh(scene,v[f[:,:,0]].astype('f')) for role,v,uv,f,*_ in parts if role not in ('brows','hair')]
    def emit(role,p,n,t):
        tangent=t[:,:3]; bitangent=np.cross(n,tangent)
        rays=68 if role=='skin' else 24
        vis=np.zeros(len(p))
        origin=(p+n*(.00087 if role=='skin' else .00155)).astype('f')
        spread=.054 if role=='skin' else .086
        if role not in ('brows','hair','eyes'):
            for i in range(rays):
                a=i*2.3999632;f=(i+.5)/rays
                ray=n*np.sqrt(1-f)+np.sqrt(f)*(tangent*np.sin(a)+bitangent*np.cos(a))
                d=scene.run(origin,ray.astype('f'),query='DISTANCE')
                vis+=np.clip(1-d/spread,0,1)**2
        ao=1-vis/rays
        beard=np.zeros_like(vis);blush=np.zeros_like(vis)
        if role=='skin':
            x,y,z=((p-rest[5])/rest[0,1]*.966).T
            x=abs(x)
            def mask(a,b,c,rx,ry,rz):
                return np.exp(-((x-a)/rx)**2-((y-b)/ry)**2-((z-c)/rz)**2)
            if LOOKS[key][0]=='male':
                chin=mask(.012,-.045,.09,.048,.022,.026)
                side=mask(.041,-.024,.060,.031,.025,.034)
                lip=mask(.009,.002,.10,.018,.006,.022)
                beard=np.clip(chin+side+lip*.73,0,1)*(.85 if key=='lin' else .49)
            blush=mask(.047,.020,.082,.025,.024,.032)
        return np.c_[ao,beard,blush,np.ones_like(vis)]
    return emit
def expression_fields(parts):
    # Four corrective displacements, in the bind pose. Convert to the
    # triangle tangent frame so they follow the skinned head after rotation.
    skin=next(part for part in parts if part[0]=='skin')
    def e(n):return target('expression/units/asian/'+n)
    def pair(n):return e(n.replace('@','left'))+e(n.replace('@','right'))
    close=pair('eye-@-closure')
    size=np.max(abs(skin[6]))/max(1.e-10,np.max(abs(close)))
    smile=e('mouth-corner-puller')*.67+e('mouth-compression')*.11+pair('eye-@-slit')*.23+pair('eyebrows-@-extern-up')*.225
    strain=pair('eyebrows-@-down')*.392+pair('eye-@-slit')*.172+pair('nose-@-dilatation')*.51+e('neck-platysma')*.124
    breath=e('mouth-open')*.133+e('mouth-parling')*.18+pair('nose-@-dilatation')*.22
    return np.stack([close,smile,strain,breath],axis=1)*size,skin[1]
def rig_deltas(part,fields,coords,p,n,t):
    role,v,uv,f,*_=part
    if role=='skin':
        ids=basis_vectors(v,uv,f)[0]
        raw=fields[ids]
    elif role=='brows':
        from scipy.spatial import cKDTree
        _,idx=cKDTree(coords[:13380]).query(p,k=5)
        raw=fields[idx].mean(axis=1)
    elif role=='eyes':
        raw=np.zeros((len(p),4,3))
        for side in [-1,1]:
            mask=side*p[:,0]>.0
            local=p[mask]
            centre=(local.min(0)+local.max(0))*.5
            q=local-centre
            raw[mask,0]=np.cross([0.,1.,0.],q)
            raw[mask,1]=np.cross([1.,0.,0.],q)
    else:return None
    basis=np.stack([t[:,:3],np.cross(n,t[:,:3])*t[:,3:],n],axis=2)
    return np.einsum('nsi,nij->jns',raw,basis).astype('<f4')
def write_character(key):
    rest,parent,parts=person(key)
    fields,coords=expression_fields(parts)
    header=dict(version=4,bones=NAMES,parent=parent,rest=rest.round(7).tolist(),parts=[])
    binary=bytearray()
    bake=ray_bake(key,parts,rest)
    for part in parts:
        role=part[0];textures=[]
        for src in part[5]:
            dest=BANK/src.name
            if not dest.exists():shutil.copyfile(src,dest)
            textures.append(src.name)
        p,n,t,u,b,w,i,blink=channels(part)
        colour=bake(role,p,n,t)
        morph=rig_deltas(part,fields,coords,p,n,t)
        header['parts'].append(dict(role=role,tex=textures,n=len(p),count=i.size,blink=False,expression=morph is not None))
        for array,dt in [(p,'f'),(n,'f'),(t,'f'),(colour,'f'),(u,'f'),(b,'i'),(w,'f'),(i[:,::-1],'i')]:
            assert np.isfinite(array).all()
            binary.extend(array.astype('<'+dt).tobytes())
        if morph is not None:
            assert np.isfinite(morph).all()
            binary.extend(morph.tobytes())
    out=WORLD/('walker_'+key+'.yc')
    meta=json.dumps(header,separators=(',',':')).encode('ascii')
    out.write_bytes(struct.pack('<I',len(meta))+meta+binary)
    print(key,len(binary),sum(v['count']//3 for v in header['parts']),'triangles',flush=True)
    if key=='lin':
        for j,p in enumerate(rest[:22]):print(j,NAMES[j],parent[j],p.round(4))
        for role,v,uv,f,*_ in parts:print(role,v[f[:,:,0].ravel()].min(axis=0).round(4),v[f[:,:,0].ravel()].max(axis=0).round(4))
if __name__=='__main__':
    BANK.mkdir(parents=True,exist_ok=True)
    for key in sys.argv[1:] or LOOKS:write_character(key)
