"""Yongcheng school entrance. Coordinate convention in metres, x east, y into campus, z up.
The entry wing profiles and bridge layout are proportioned from the publicly visible street
and aerial views. Dimensions for the study are inferred, not surveyed."""
from pathlib import Path
import sys,os,bpy,math,random,json
import numpy as np
from math import sin,cos,pi,sqrt,radians
from mathutils import Vector,Matrix
D=Path(__file__).resolve().parents[1]
W=D/'work'; A=W/'art';A.mkdir(parents=True,exist_ok=True)
L=D.parent/'01_reference/library'
H=D.parent/'work/v3/dl'
rng=random.Random(31095)
mats={}
models={}
instances=[]
def mat(m,color,rough=.7,metal=0,albedo='',normal='',alpha='',uv=1,emit=0,leaf=False):
    mats[m]=dict(name=m,c=color,r=rough,met=metal,tex=str(albedo),norm=str(normal),alpha=str(alpha),uv=uv,emit=emit,leaf=leaf)
def pbr(key,base,tint=.75,r=.76,uv=1.7,n=True):
    p=next(iter(L.glob(base+'_diff*jpg')))
    no=next(iter(L.glob(base+'_nor_gl*jpg'))) if n else ''
    mat(key,[tint]*3 if isinstance(tint,(int,float)) else tint,r,0,p,no,uv=uv)
def palette():
    pbr('Paving','brushed_concrete',[2.26,2.32,2.81],.69,2.4)
    pbr('Board','granular_concrete',[2.04,2.235,2.704],.64,2.31)
    pbr('Plaster','white_plaster_02',[1.85,2.02,2.47],.66,1.72)
    pbr('RedStone','concrete_tile_facade',[8.68,3.254,2.36],.432,2.47)
    pbr('Wall','concrete_tile_facade',[14.92,14.32,12.14],.52,1.84)
    pbr('Roof','brushed_concrete',[.43,.47,.52],.63,1.5)
    pbr('Road','asphalt_02',[.85,.85,.84],.83,5.4)
    pbr('Grass','leafy_grass',[.385,.67,.43],.86,1.95)
    pbr('Ground','park_dirt',.7,.88,3.1)
    pbr('Paint','brushed_concrete',[4.69,5.14,5.88],.71,1.5)
    pbr('Bark','tree_bark_03',[.49,.46,.52],.89,1.84)
    mat('Ivory',[.64,.635,.599],.47,.12)
    mat('White',[.76,.77,.76],.42,.18)
    mat('Charcoal',[.034,.041,.05],.52,.24)
    mat('Steel',[.29,.318,.34],.285,.78)
    mat('Alu',[.605,.621,.639],.28,.68)
    mat('Band',[.238,.065,.047],.51,.05)
    mat('DarkRed',[.201,.029,.015],.39,.16)
    mat('Brick',[.375,.085,.052],.71,.02)
    mat('Worn',[.245,.247,.255],.88,.02)
    mat('StoneEdge',[.43,.34,.305],.68,.014)
    mat('Glass',[.036,.075,.107],.129,.587)
    mat('GlassDark',[.018,.038,.061],.162,.501)
    mat('GlassGrey',[.059,.096,.137],.122,.475)
    mat('Black',[.012,.014,.018],.79)
    mat('Gold',[.895,.503,.137],.28,.74)
    mat('Scarlet',[.71,.021,.013],.57,.03,emit=.031)
    mat('Traffic',[.88,.515,.033],.46,.1)
    mat('Orange',[.776,.145,.025],.55,.04)
    mat('Blue',[.031,.128,.362],.46,.04)
    mat('Signal',[.015,.205,.172],.44,.07)
    mat('Water',[.043,.111,.096],.14,.36)
    mat('Screen',[.465,.063,.013],.51,.03,emit=.24)
    mat('Lamp',[.86,.826,.765],.42,.09,emit=.04)
    mat('Hedge',[.048,.118,.022],.9)
    mat('DeepLeaf',[.031,.088,.013],.89)
    mat('Leaf',[.118,.223,.032],.8)
    mat('Tire',[.012,.014,.015],.83)
    mat('Pearl',[.671,.687,.723],.235,.296)
    mat('BlueAuto',[.026,.071,.126],.226,.41)
    mat('Graphite',[.052,.059,.073],.215,.52)
    mat('Frost',[.278,.412,.393],.28,.3)
    mat('Retro',[.568,.023,.013],.232,.3,emit=.02)
    for slug,label in [('shrub_03','Shrub'),('shrub_02','Bush'),('grass_medium_02','Weeds'),('flower_gazania','Flower'),('jacaranda_tree_leaves','Foliage')]:
        c=[.92,.99,.75] if label!='Foliage' else [1.41,2.25,1.17]
        mat(label,c,.704,.0,next(H.glob(slug+'_diff*.jpg')),next(H.glob(slug+'_nor_gl*.jpg')),next(H.glob(slug+'_alpha*.jpg')),uv=1,leaf=True)
    mat('Trunk',[.72,.64,.51],.86,0,H/'jacaranda_tree_trunk_diff_2k.jpg',uv=1)
    mat('Fabric',[.61,.02,.014],.76)
    mat('Ink',[.128,.162,.195],.64)
    mat('Paper',[.535,.58,.647],.53)
    mat('Amber',[.652,.413,.215],.65)
palette()
def clamp(a,l,h):return max(l,min(h,a))
def rot(p):x,y,z=p;return (y,-x,z)
def put(m,x=0,y=0,z=0,scale=1,yaw=0):
    instances.append([m,x,y,z,[scale]*3 if isinstance(scale,(float,int)) else list(scale),yaw])
def flush(name,block=True,bev=0,place=True,nanite=False):
    global geo
    if not geo.v:return
    verts=geo.v;faces=geo.f
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([rot(p) for p in verts],[],faces)
    mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
    keys=list(dict.fromkeys(geo.slot))
    for k in keys:
        if k not in mats:raise ValueError(k)
        b=bpy.data.materials.get(k)
        if b is None:
            b=bpy.data.materials.new(k);b.diffuse_color=(*[min(1,f) for f in mats[k]['c']],1)
        mesh.materials.append(b)
    idx={v:i for i,v in enumerate(keys)}
    mesh.polygons.foreach_set('material_index',np.asarray([idx[i] for i in geo.slot],dtype=np.int32))
    mesh.polygons.foreach_set('use_smooth',np.asarray(geo.smooth,dtype=np.bool_))
    uv=mesh.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv',np.ascontiguousarray(geo.uv,dtype='f').ravel())
    color=mesh.color_attributes.new(name='Patina',type='BYTE_COLOR',domain='CORNER')
    color.data.foreach_set('color',np.ascontiguousarray(geo.col,dtype='f').ravel())
    bpy.context.view_layer.objects.active=ob
    if bev:
        mod=ob.modifiers.new('Soft construction edges','BEVEL')
        mod.width=bev;mod.segments=2 if bev>.012 else 1;mod.harden_normals=True
        mod.use_clamp_overlap=False
        mod.limit_method='ANGLE';mod.angle_limit=.54
        wn=ob.modifiers.new('Weighted','WEIGHTED_NORMAL');wn.keep_sharp=True
    save(ob,name,block,nanite,keys)
    if place:put(name)
    geo=Geometry()
def save(ob,name,block,nanite,keys):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.context.view_layer.update()
    mn=np.min(np.array([tuple(ob.matrix_world@Vector(p)) for p in ob.bound_box]),0)
    mx=np.max(np.array([tuple(ob.matrix_world@Vector(p)) for p in ob.bound_box]),0)
    models[name]=dict(slots=keys,block=block,nanite=nanite,center=((mn+mx)/2).tolist(),size=(mx-mn).tolist())
    p=A/(name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(p),use_selection=True,global_scale=1.,apply_unit_scale=True,axis_forward='-Z',axis_up='Y',object_types={'MESH'},mesh_smooth_type='FACE',use_mesh_modifiers=True,colors_type='SRGB',bake_anim=False,add_leaf_bones=False,path_mode='STRIP')
    print('ART',name,len(ob.data.polygons),keys,flush=True)
    mesh=ob.data
    bpy.data.objects.remove(ob,do_unlink=True)
    if not mesh.users:bpy.data.meshes.remove(mesh)
class Geometry:
    def __init__(self):
        self.v=[];self.f=[];self.slot=[];self.smooth=[];self.uv=[];self.col=[]
    def add(self,vs,fs,k,t=1,uv=None,s=False,axis=None):
        b=len(self.v);self.v.extend(vs)
        freq=mats[k].get('uv',1)
        col=(t,t,t,1) if isinstance(t,(float,int)) else (*t,1)
        for i,f in enumerate(fs):
            self.f.append(tuple(b+j for j in f));self.smooth.append(s)
            self.slot.append(k);self.col.extend([col]*len(f))
            if uv is not None:self.uv.extend(uv[i]);continue
            vec=axis
            if not vec:
                a0,a1,a2=[vs[j] for j in f[:3]]
                ux,uy,uz=[a1[j]-a0[j] for j in range(3)]
                vx,vy,vz=[a2[j]-a0[j] for j in range(3)]
                nx=abs(uy*vz-uz*vy);ny=abs(uz*vx-ux*vz);nz=abs(ux*vy-uy*vx)
                vec=(0,1) if nz>=max(nx,ny) else ((1,2) if nx>ny else (0,2))
            self.uv.extend([(vs[j][vec[0]]/freq,vs[j][vec[1]]/freq) for j in f])
geo=Geometry()
cube_faces=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def box(k,x,y,z,l,d,h,t=1,ang=0,rx=0,ry=0):
    a,b,c=l*.5,d*.5,h*.5
    v=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
    if rx:v=[(i,j*cos(rx)-u*sin(rx),j*sin(rx)+u*cos(rx)) for i,j,u in v]
    if ry:v=[(i*cos(ry)+u*sin(ry),j,u*cos(ry)-i*sin(ry)) for i,j,u in v]
    if ang:v=[(i*cos(ang)-j*sin(ang),j*cos(ang)+i*sin(ang),u) for i,j,u in v]
    geo.add([(a+x,b+y,c+z) for a,b,c in v],cube_faces,k,t)
def plane(k,v,t=1,uv=None):
    geo.add(v,[tuple(range(len(v)))],k,t,None if uv is None else [uv])
def tube(k,a,b,r,n=10,t=1,r2=None,caps=True):
    p=Vector(a);q=Vector(b);z=(q-p).normalized()
    if z.length<.1:return
    x=z.cross(Vector((0,0,1)) if abs(z.z)<.9 else Vector((0,1,0))).normalized()
    y=z.cross(x)
    alt=r2 if r2 is not None else r
    vs=[tuple(o+(x*cos(i*2*pi/n)+y*sin(i*2*pi/n))*rad) for o,rad in ((p,r),(q,alt)) for i in range(n)]
    side=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    geo.add(vs,side,k,t,s=True)
    if caps:
        geo.add(vs,[tuple(reversed(range(n))),tuple(range(n,2*n))],k,t)
def line(k,pts,r,n=8,t=1):
    for a,b in zip(pts,pts[1:]):tube(k,a,b,r,n,t,caps=False)
def pier(k,x,y,z,top,r,n=10,t=1,r2=None):tube(k,(x,y,z),(x,y,top),r,n,t,r2)
def orb(k,x,y,z,sx,sy,sz,t=1,u=9,v=6):
    vs=[];fs=[]
    for j in range(v+1):
        a=(j/v-.5)*pi*.994
        for i in range(u):
            q=i*2*pi/u
            vs.append((x+sx*cos(q)*cos(a),y+sy*sin(q)*cos(a),z+sz*sin(a)))
    for j in range(v):
        for i in range(u):
            a=j*u+i;b=j*u+(i+1)%u;fs.append((a,b,b+u,a+u))
    geo.add(vs,fs,k,t,s=True)
fonts={}
def letters(words,k,x,y,z,size,spacing=1.08,extrude=.028,font='hei',normal=0,tilt=0):
    path={'hei':'C:/Windows/Fonts/simhei.ttf','song':'C:/Windows/Fonts/simsun.ttc','ma':str(L/'MaShanZheng-Regular.ttf')}[font]
    if path not in fonts:fonts[path]=bpy.data.fonts.load(path)
    data=bpy.data.curves.new('glyph','FONT')
    data.font=fonts[path];data.body=words;data.align_x='CENTER';data.align_y='CENTER'
    data.space_character=spacing;data.size=size;data.resolution_u=4
    data.extrude=extrude;data.fill_mode='BOTH'
    o=bpy.data.objects.new('Glyphs',data);bpy.context.scene.collection.objects.link(o)
    o.rotation_euler=(pi/2,tilt,normal)
    bpy.context.view_layer.update()
    mo=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=mo.to_mesh();mesh.calc_loop_triangles()
    if mesh.vertices:
        geo.add([tuple(o.matrix_world@v.co+Vector((x,y,z))) for v in mesh.vertices],[tuple(f.vertices) for f in mesh.loop_triangles],k,1,axis=(0,2))
    mo.to_mesh_clear();bpy.data.objects.remove(o,do_unlink=True)
def manifest(name):
    (A/(name+'.json')).write_text(json.dumps(dict(mats=mats,models=models,instances=instances),ensure_ascii=False),'utf8')
    print('ASSEMBLY',name,len(models),len(instances))
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    box('White',1,5,1,2,10,2)
    box('Steel',.5,1,2.2,.7,.46,.4)
    flush('SM_Reference',True,.008)
    manifest('probe')
