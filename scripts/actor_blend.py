"""Blender 4.5 LTS, --background --factory-startup --python scripts/actor_blend.py
Read the released, fully dressed player mesh, shape keys and 60 Hz animation bank.
All source data is included with the game. No add-ons or network required.
"""
from pathlib import Path
import json
import bpy
import numpy as np
from mathutils import Vector, Matrix, Quaternion

ROOT=Path(__file__).resolve().parents[1]
GAME=ROOT/'04_game'
OUTPUT=ROOT/'03_blender/3.0.0/街头人物与动作.blend'
C=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
def xyz(v):
    return np.asarray(v) @ np.array(C,dtype='f').T
def read(stem):
    data=(GAME/'world'/(stem+'.yc')).read_bytes()
    end=4+int.from_bytes(data[:4],'little')
    return json.loads(data[4:end]),memoryview(data)[end:]
def texture(part):
    role=part['role']
    mat=bpy.data.materials.new('Lin · '+role)
    mat.use_nodes=True
    tree=mat.node_tree
    shader=tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value={'skin':.51,'hair':.55,'eyes':.24}.get(role,.76)
    def tex(n,y):
        t=tree.nodes.new('ShaderNodeTexImage')
        t.image=bpy.data.images.load(str(GAME/'assets/people'/part['tex'][n]),check_existing=True)
        t.location=(-760,y)
        if n:t.image.colorspace_settings.name='Non-Color'
        if not t.image.packed_file:t.image.pack()
        return t
    base=tex(0,360)
    rgb=base.outputs['Color']
    if role in ('brows','hair'):
        tree.links.new(base.outputs['Alpha'],shader.inputs['Alpha'])
        mat.surface_render_method='DITHERED'
    if len(part['tex'])>1:
        nm=tree.nodes.new('ShaderNodeNormalMap')
        nm.location=(-300,-350)
        nm.inputs['Strength'].default_value=.58
        tree.links.new(tex(1,-300).outputs['Color'],nm.inputs['Color'])
        tree.links.new(nm.outputs[0],shader.inputs['Normal'])
        mix=tree.nodes.new('ShaderNodeMixRGB')
        mix.location=(-300,220)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=.55
        tree.links.new(rgb,mix.inputs[1])
        tree.links.new(tex(2,30).outputs[0],mix.inputs[2])
        rgb=mix.outputs[0]
    tree.links.new(rgb,shader.inputs['Base Color'])
    return mat

def skeleton(meta):
    arm=bpy.data.armatures.new('永城 · 52 骨骼')
    rig=bpy.data.objects.new('Lin · 角色骨架',arm)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    arm.display_type='STICK'
    bpy.ops.object.mode_set(mode='EDIT')
    rest=[Vector(row) for row in xyz(meta['rest'])]
    parents=meta['parent']
    bones=[]
    for j,name in enumerate(meta['bones']):
        b=arm.edit_bones.new(name)
        b.head=rest[j]
        child=next((k for k,p in enumerate(parents) if p==j),None)
        if j in (13,21):child=meta['bones'].index('middle_01_'+name[-1])
        if child is not None:b.tail=rest[child]
        elif j==5:b.tail=b.head+Vector((0,0,.19))
        else:b.tail=b.head+(b.head-rest[parents[j]]).normalized()*(.075 if j<22 else .025)
        if parents[j]>=0:b.parent=bones[parents[j]]
        bones.append(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    return rig

def dress(rig,meta,raw):
    offset=0
    def read_array(n,m,dtype='<f4'):
        nonlocal offset
        a=np.frombuffer(raw,dtype=dtype,count=n*m,offset=offset).reshape(n,m)
        offset+=a.nbytes
        return a
    for part in meta['parts']:
        role=part['role'];n=part['n']
        pos=read_array(n,3);normal=read_array(n,3);tan=read_array(n,4)
        baked=read_array(n,4);uv=read_array(n,2).copy();uv[:,1]=1-uv[:,1]
        joints=read_array(n,4,'<i4');weights=read_array(n,4)
        faces=read_array(part['count']//3,3,'<i4')[:,::-1]
        mesh=bpy.data.meshes.new(role)
        mesh.from_pydata(xyz(pos).tolist(),[],faces.tolist())
        mesh.update()
        mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        mesh.normals_split_custom_set_from_vertices(xyz(normal).tolist())
        mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.ascontiguousarray(uv[faces].ravel()))
        mesh.color_attributes.new(name='AO_Masks',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',baked.ravel())
        mesh.materials.append(texture(part))
        obj=bpy.data.objects.new('Lin · '+role,mesh)
        bpy.context.collection.objects.link(obj)
        obj.parent=rig
        groups=[obj.vertex_groups.new(name=name) for name in meta['bones']]
        for i,j in zip(*np.where(weights>1.e-7)):
            groups[joints[i,j]].add([int(i)],float(weights[i,j]),'REPLACE')
        mod=obj.modifiers.new('Lin · Skin','ARMATURE');mod.object=rig
        if part.get('expression'):
            # Game displacements are stored component first, in tangent space.
            delta=read_array(3*n,4).reshape(3,n,4)
            basis=np.stack((tan[:,:3],np.cross(normal,tan[:,:3])*tan[:,3:],normal),axis=0)
            offsets=np.einsum('jns,jni->sni',delta,basis)
            names=['Look L-R','Look U-D'] if role=='eyes' else ['Blink','Smile','Strain','Breath']
            obj.shape_key_add(name='Basis')
            for i,name in enumerate(names):
                key=obj.shape_key_add(name=name,from_mix=False)
                if role=='eyes':key.slider_min=-1
                key.data.foreach_set('co',np.ascontiguousarray(xyz(pos+offsets[i]).ravel()))
    assert offset==len(raw)

def animate(rig,meta):
    bank,raw=read('performance')
    frames=np.frombuffer(raw,dtype='<f4').reshape(-1,bank['stride'])
    assert frames.shape[1]==107
    names=meta['bones'][:22]
    # In each bone's own rest basis, relative to the already posed parent.
    bases=[rig.data.bones[k].matrix_local.to_3x3().inverted() @ C for k in names]
    for name in names:rig.pose.bones[name].rotation_mode='QUATERNION'
    anim=rig.animation_data_create()
    for key,clip in bank['clips'].items():
        act=bpy.data.actions.new(key)
        act.use_fake_user=True
        act['CMU take']=clip['take']
        act['Mean speed m_s']=clip['speed']
        count=clip['count']
        rows=frames[clip['offset']:clip['offset']+count]
        def write(k,prop,values):
            for j,values_j in enumerate(np.asarray(values).T):
                fc=act.fcurves.new('pose.bones["'+k+'"].'+prop,index=j,action_group=k)
                fc.keyframe_points.add(count)
                fc.keyframe_points.foreach_set('co',np.column_stack([np.arange(1,count+1),values_j]).astype('f').ravel())
                for point in fc.keyframe_points:point.interpolation='LINEAR'
                fc.update()
        write(names[0],'location',(rows[:,:3]-np.asarray(meta['rest'][0]))@np.array(bases[0]).T)
        for j,k in enumerate(names):
            b=bases[j].to_quaternion()
            vals=[]
            for x,y,z,w in rows[:,19+j*4:23+j*4]:
                q=b @ Quaternion((w,x,y,z)) @ b.inverted()
                if vals and q.dot(vals[-1])<0:q.negate()
                vals.append(q)
            write(k,'rotation_quaternion',vals)
    anim.action=bpy.data.actions['walk']
    if len(anim.action.slots):anim.action_slot=anim.action.slots[0]
    sc=bpy.context.scene
    sc.render.fps=int(bank['rate'])
    sc.frame_start=1;sc.frame_end=bank['clips']['walk']['count']-1
    sc.frame_set(12)
    return len(bank['clips'])

def main():
    if OUTPUT.exists():raise FileExistsError(OUTPUT)
    OUTPUT.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meta,raw=read('walker_lin')
    rig=skeleton(meta)
    dress(rig,meta,raw)
    count=animate(rig,meta)
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'
    sc.world=bpy.data.worlds.new('Neutral')
    sc.world.color=(.2,.215,.24)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.shading.type='SOLID';v.shading.color_type='TEXTURE'
            v.overlay.show_overlays=False
            v.region_3d.view_distance=3.28
            v.region_3d.view_location=(0,0,.93)
            v.region_3d.view_rotation=Vector((2.1,4.6,-.53)).to_track_quat('-Z','Y')
    bpy.data.texts.new('开始 · README').write(
        '空格播放，视口右上角可切换叠加显示。\n'
        '选中 Lin 骨架，在动作编辑器里选 walk、run、dash、jump、wave 等动作。帧率为 60，切换后按动作长度修改结束帧。\n'
        '这是局部空间动捕片段。游戏运行时再处理位移、落脚、握把和表情。\n'
        'MakeHuman Community / MPFB · CC0. BVH conversion by Bruce Hahne.\n'
        'The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.')
    assert len(rig.data.bones)==52 and count==31 and rig.animation_data.action.name=='walk'
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT),compress=True)
    print('SAVED',OUTPUT,count,'actions',OUTPUT.stat().st_size)

if __name__=='__main__':main()
