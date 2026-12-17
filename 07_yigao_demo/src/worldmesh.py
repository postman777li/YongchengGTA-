"""Convert the original two districts into geographically aligned static cells.
Keep the source axes on disk. FBX is exported in Blender's metric system."""
import numpy as np, sys, os, math, time, json, bpy
from pathlib import Path
from collections import defaultdict,Counter
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'src'),str(D.parent/'scripts')]
import citymesh as cm, yard
A=yard.A;L=yard.L;H=cm.ASSETS;G=cm.DATA
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
def m(name,c,r,met=0.,tx='',**extra):
    v=dict(name=name,c=[c]*3 if type(c)!=list else c,r=r,met=met,vc=True)
    if tx:
        v['tex']=str(next(L.glob(tx+'_diff*jpg')))
        v['norm']=str(next(L.glob(tx+'_nor_gl*jpg')))
    v.update(extra)
    mats[name]=v
mats={}
m('YC_Cement',[4.31,4.72,5.4],.78,0,'white_plaster_02')
m('YC_Rock',[5.6,6.26,7.11],.735,0,'granular_concrete')
m('YC_Tops',[3.32,4.1,5.61],.722,0,'ceramic_roof_01')
m('YC_Tar',[.88,.875,.907],.782,0,'asphalt_02',vc=False)
m('YC_Walk',[3.891,4.343,5.19],.726,0,'concrete_pavement_02')
m('YC_Grass',[.762,1.12,.653],.847,0,'leafy_grass',vc=False)
m('YC_Lines',1.02,.686)
m('YC_Brick',[4.1,4.73,6.18],.772,0,'concrete_brick_wall_001')
m('YC_Water',[.06,.125,.129],.171,.27,vc=False,double=True)
m('YC_CoatCity',.898,.634,.031)
m('YC_Glaze',[.095,.155,.237],.156,.626)
m('YC_Metal',.912,.334,.527)
m('YC_Lamps',1.09,.38,.14,emit=.18)
m('YC_Graphic',1.,.58,0,tex=str(H/'lettering.png'),double=True)
m('YC_Label',1.05,.52,0,alpha=str(H/'facade_type.png'),double=True)
m('YC_Poster',1.,.63,0,tex=str(H/'posters.png'),double=True)
m('YC_Lightbox',1.085,.372,.24,emit=.091)
m('YC_Wood',[2.77,3.51,5.96],.762,0,'rough_wood')
m('YC_Office',.97,.55,.1,'white_plaster_02',facade=2)
m('YC_Home',.951,.658,0,'white_plaster_02',facade=1)
m('YC_Lane',.883,.716,0,'concrete_brick_wall_001',facade=3)
m('YC_Shop',.927,.526,0,'white_plaster_02',facade=4)
names=list(mats)
def map_tree(l,c,uv):
    u=c[:,0].round().astype(np.int32);w=c[:,1];idx=np.zeros(len(c),np.int16)
    def setm(key,test):idx[test]=names.index(key)
    if l==0:
        idx[:]=names.index('YC_CoatCity')
        setm('YC_Metal',u==1); setm('YC_Glaze',(u==2)|(u==18))
        setm('YC_Lamps',(u==3)|(u==4)|(u==9)|(u==10)|(u==11))
        setm('YC_Wood',(u==7)|(u==5))
        setm('YC_Lightbox',(u==23)|(u==25))
    elif l==1:
        idx[:]=names.index('YC_Rock')
        setm('YC_Tar',u==0);setm('YC_Walk',(u==2)|(u==1))
        setm('YC_Cement',(u==4)|(u==8));setm('YC_Brick',u==6)
        setm('YC_Tops',u==5);setm('YC_Grass',u==3)
        setm('YC_Lines',u==9)
    elif l==2:
        idx[:]=names.index('YC_Home')
        setm('YC_Lane',u==0);setm('YC_Office',(u==3)|(u==5))
        setm('YC_Shop',(u==6)|(u==4))
    elif l==3:
        idx[:]=names.index('YC_Graphic');setm('YC_Label',w>.5)
    elif l==4:idx[:]=names.index('YC_Water')
    elif l==6:idx[:]=names.index('YC_Poster')
    elif l==7:idx[:]=names.index('YC_Glaze')
    else:idx[:]=names.index('YC_CoatCity')
    return idx
def school(v):
    xx=v[:,0]-3293.61; zz=v[:,2]+1559.91
    ew=xx*.9888+zz*.14924; ns=xx*.14924-zz*.9888
    return ((np.abs(ew)<32.)&(ns>-54.05)&(ns<21.1))|((np.abs(ew)<68.4)&(ns>0)&(ns<74.5))
def add(batches,store,archive,part,classid,mask_school=True):
    for l,v,nrm,tex,ctrl,col,idx in batches:
        if not len(idx):continue
        face=idx[:,[0,2,1]]
        keep=np.ones(len(idx),np.bool_)
        if mask_school and archive not in ('land','streets') and (v[:,0].min()<3410 and v[:,0].max()>3188 and v[:,2].min()<-1460. and v[:,2].max()>-1670.):
            keep&=~school(v[face].mean(1))
        u=ctrl[:,0].round().astype('i')
        if l==1:
            keep&=(u[face[:,0]]!=13)&(u[face[:,0]]!=12)
        if archive in ['extras','alleys','southhomes','northhomes','quarter','district','houses'] and (part==3 or (archive=='extras' and part in [1,2])) and l!=3:
            # Discard very small occluded screw and plate faces outside of the walkable corridors.
            p,q,r=v[face[:,0]],v[face[:,1]],v[face[:,2]]
            area=np.linalg.norm(np.cross(q-p,r-p),axis=1)
            keep&=(area>(.163 if part==3 else .089))
        if not keep.any():continue
        face=face[keep]
        used,fn=np.unique(face,return_inverse=True)
        f=fn.reshape(-1,3).astype(np.int32)
        xyz=v[used]; c=ctrl[used];uv=tex[used].copy();colors=col[used,:3].copy()
        if l in [0,1] and archive!='props':
            if l==1:
                # UV phase shared by adjacent cells, including rotated roads.
                mask=(u[used]==0)
                uv[mask]=xyz[mask][:,[0,2]]*.315
                mask=(u[used]==3)
                uv[mask]=xyz[mask][:,[0,2]]*.269
            elif l==0:
                mask=(u[used]==5)|(u[used]==7)
                uv[mask]*=.73
        if l==2:
            # Preserve encoded bay x storey UVs. These buildings get an individual window shader.
            uv[:,0]+=12.*(c[:,1]%64)
        uv[:,1]=1.-uv[:,1]
        codes=map_tree(l,c,uv)[f[:,0]]
        clr=np.clip(colors*255.+.5,0.,255.).astype(np.uint8)
        store.append((xyz,f,uv,clr,codes))
def export(key,items,ox,oz,group,big=True):
    if not items:return
    n=0;tri=[]
    for xyz,f,*rest in items:tri.append(f+n);n+=len(xyz)
    F=np.concatenate(tri);p=np.vstack([b[0] for b in items])
    v=np.stack([oz-p[:,2],ox-p[:,0],p[:,1]],axis=1)
    tx=np.concatenate([b[2] for b in items])
    color=np.concatenate([b[3] for b in items])
    layers=np.concatenate([b[4] for b in items])
    ids,index=np.unique(layers,return_inverse=True)
    keys=[names[i] for i in ids]
    models[key]=dict(block=group!='Trim',slots=keys,nanite=False,cell=True,triangles=len(F),group=group)
    if group!='Prop':instances.append([key,ox,-oz,0,[1,1,1],0])
    path=A/(key+'.fbx')
    if path.exists() and 'redo' not in args:return
    me=bpy.data.meshes.new(key)
    me.vertices.add(len(v));me.vertices.foreach_set('co',np.ascontiguousarray(v,dtype='f').ravel())
    me.loops.add(F.size);me.loops.foreach_set('vertex_index',np.ascontiguousarray(F,dtype='i').ravel())
    me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i'))
    me.update(calc_edges=True)
    for k in keys:
        mm=bpy.data.materials.get(k) or bpy.data.materials.new(k)
        me.materials.append(mm)
    me.polygons.foreach_set('material_index',np.ascontiguousarray(index,dtype='i').ravel())
    uv=me.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv',np.ascontiguousarray(tx[F],dtype='f').ravel())
    cc=me.color_attributes.new(name='Base',type='BYTE_COLOR',domain='POINT')
    cc.data.foreach_set('color_srgb',np.ascontiguousarray(np.c_[color.astype('f')/255.,np.ones(len(v),'f')],dtype='f').ravel())
    obj=bpy.data.objects.new(key,me);bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,apply_unit_scale=True,axis_forward='-Z',axis_up='Y',object_types={'MESH'},mesh_smooth_type='FACE',use_mesh_modifiers=False,colors_type='SRGB',bake_anim=False,add_leaf_bones=False,path_mode='STRIP')
    bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(me)
def pack(group,chosen,size,amount):
    global models,instances
    models={};instances=[]
    books={k:cm.Geometry(G/(k+'.yc')) for k in chosen}
    tiles=defaultdict(list)
    for k,g in books.items():
        for rec in g:
            a,b,l=map(int,rec.split(','))
            if l not in chosen[k] or a>30 or a< -25 or b< -22 or b>13:continue
            tiles[a//size,b//size].append((k,rec,l))
    def order(ij):
        x,z=[(v+.5)*size*256. for v in ij]
        return min((x-a)**2+(z-b)**2 for a,b in ((3293,-1559),(2234,-1414),(-3064,-516),(5221,-2895)))
    for (i,j) in sorted(tiles,key=order):
        ox,oz=[(v+.5)*size*256. for v in (i,j)]
        store=[];part=0;nf=0
        def flush():
            nonlocal store,part,nf
            key='SM_V4_%s_%02d_%02d_%d'%(group,i+40,j+40,part)
            export(key,store,ox,oz,group)
            part+=1;nf=0;store=[]
        for k,rec,l in tiles[i,j]:
            batches,transforms=books[k].read(rec)
            ln=len(store)
            add(batches,store,k,l,group)
            nf+=sum(len(a[1]) for a in store[ln:])
            if nf>=amount:flush()
        if nf:flush()
        if len(models)%5==0:write(group)
    write(group)
    print('PHASE',group,len(models),'models',sum(a['triangles'] for a in models.values()),'triangles',flush=True)
def write(group):
    tmp=A/('v4'+group+'.tmp')
    tmp.write_text(json.dumps(dict(mats=mats,models=models,instances=instances),ensure_ascii=False),'utf8')
    tmp.replace(A/('v4'+group+'.json'))
if __name__=='__main__':
    if not args or 'Main' in args:
        pack('Main',{'land':[1,5],'streets':[0,1,2,3],'houses':[0,1],'quarter':[0,1],'northhomes':[0,1],'southhomes':[0,1]},5,107000)
    if not args or 'Front' in args:
        pack('Front',{'houses':[2,3],'quarter':[2,3,6],'northhomes':[2,3],'southhomes':[2,3],'district':[2,3,6]},4,108000)
    if not args or 'Trim' in args:
        pack('Trim',{'extras':[1,2,3,5,6],'alleys':[2,3],'promenade':[1,2,3]},4,116000)

