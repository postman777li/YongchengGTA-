import unreal as u,json,sys,os,math,traceback,time
from pathlib import Path
D=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
W=D/'work';A=W/'art'
V=u.Vector;R=u.Rotator;C=u.LinearColor
path='/Game/Yigao'
ed=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools()
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
es=u.get_editor_subsystem(u.UnrealEditorSubsystem)
mel=u.MaterialEditingLibrary
def log(*a):
    s=' '.join(str(i) for i in a)
    u.log('YG | '+s)
    with (W/'progress.txt').open('a',encoding='utf8') as f:f.write(s+'\n')
def setv(obj,**kw):
    for k,v in kw.items():obj.set_editor_property(k,v)
    return obj
def gv(obj,k):return obj.get_editor_property(k)
def load(p):return ed.load_asset(p) if ed.does_asset_exist(p) else None
def save(a):return ed.save_loaded_asset(a,only_if_is_dirty=False)
def save_level(world,name):
    log('MAP SAVED',name,u.EditorLoadingAndSavingUtils.save_map(world,path+'/'+name))
def fresh():
    return u.EditorLoadingAndSavingUtils.new_blank_map(False)
def spawn(c,p=(0.,0.,0.),rot=(0.,0.,0.),title=None,folder=None):
    o=actors.spawn_actor_from_class(c,V(*p),R(roll=rot[0],pitch=rot[1],yaw=rot[2]),False)
    if title:o.set_actor_label(title)
    if folder:o.set_folder_path(folder)
    return o
def task(file,sub,name,fbx=False,skel=None,nan=False):
    t=u.AssetImportTask()
    setv(t,filename=str(file),destination_path=path+'/'+sub,destination_name=name,automated=True,replace_existing=True,replace_existing_settings=True,save=False)
    if fbx:
        opt=u.FbxImportUI()
        itype=u.FBXImportType.FBXIT_SKELETAL_MESH if skel else u.FBXImportType.FBXIT_STATIC_MESH
        setv(opt,automated_import_should_detect_type=False,original_import_type=itype,mesh_type_to_import=itype,import_mesh=True,import_as_skeletal=bool(skel),import_animations=False,import_materials=False,import_textures=False,create_physics_asset=False,override_full_name=True)
        if skel:
            setv(opt,skeleton=skel)
            data=gv(opt,'skeletal_mesh_import_data')
            setv(data,vertex_color_import_option=u.VertexColorImportOption.REPLACE,update_skeleton_reference_pose=False,import_morph_targets=False,use_t0_as_ref_pose=False)
        else:
            data=gv(opt,'static_mesh_import_data')
            setv(data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,distance_field_resolution_scale=.51,build_nanite=nan,remove_degenerates=True,vertex_color_import_option=u.VertexColorImportOption.REPLACE)
        setv(data,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,import_mesh_lods=False)
        setv(t,options=opt,factory=u.FbxFactory())
    return t
def run(ts):
    if not ts:return []
    tools.import_asset_tasks(ts)
    assets=[]
    for t in ts:
        res=t.get_objects()
        if not len(res):raise RuntimeError('Failed to import '+str(t.filename))
        assets.append(res[0])
    return assets
def import_tex(fname,mode='',force=False):
    p=Path(fname);n='T_'+p.stem.replace('-','_')+'_'+(mode or 'C')
    key=path+'/Surfaces/'+n
    tex=load(key)
    if tex and not force:return tex
    tex=run([task(p,'Surfaces',n)])[0]
    if mode=='N':
        setv(tex,compression_settings=u.TextureCompressionSettings.TC_NORMALMAP,srgb=False,flip_green_channel='_gl' in p.name)
    elif mode=='A':setv(tex,compression_settings=u.TextureCompressionSettings.TC_MASKS,srgb=False)
    elif mode=='HDR':setv(tex,compression_settings=u.TextureCompressionSettings.TC_HDR,srgb=False)
    else:setv(tex,compression_settings=u.TextureCompressionSettings.TC_DEFAULT,srgb=True)
    save(tex);log('TEX',tex.get_name(),tex.get_class().get_name())
    return tex
def make_mat(name,meta,force=False):
    m=load(path+'/Materials/M_'+name)
    if m and not force:return m
    if not m:m=tools.create_asset('M_'+name,path+'/Materials',u.Material,u.MaterialFactoryNew())
    else:mel.delete_all_material_expressions(m)
    def expr(n,x,y,**v):
        e=mel.create_material_expression(m,getattr(u,'MaterialExpression'+n),x,y)
        return setv(e,**v)
    def link(a,b,pin='',out=''):
        assert mel.connect_material_expressions(a,out,b,pin),str((a,b,pin))
    def prop(a,what,out=''):
        assert mel.connect_material_property(a,out,getattr(u.MaterialProperty,'MP_'+what)),str((name,what))
    def mul(a,b,x,y):
        e=expr('Multiply',x,y);link(a,e,'A');link(b,e,'B');return e
    def sample(filename,y,mode,force=False):
        tex=import_tex(filename,mode,force)
        typ={'':'COLOR','N':'NORMAL','A':'MASKS','HDR':'LINEAR_COLOR'}[mode]
        return expr('TextureSample',-1050,y,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+typ))
    leaf=meta.get('leaf');alpha=meta.get('alpha')
    if alpha:setv(m,blend_mode=u.BlendMode.BLEND_MASKED,two_sided=True,opacity_mask_clip_value=.41)
    if leaf:setv(m,shading_model=u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE,two_sided=True)
    if meta.get('double'):setv(m,two_sided=True)
    base=expr('Constant3Vector',-1310,-280,constant=C(*meta['c'],1.))
    if meta.get('vc',True):
        v=expr('VertexColor',-1300,-100)
        base=mul(base,v,-965,-115)
    if meta.get('tex'):base=mul(base,sample(meta['tex'],-490,'',meta.get('refresh',False)),-611,-166)
    if leaf:
        floor=expr('Constant3Vector',-610,45,constant=C(.042,.108,.016,1.) if name=='Foliage' else C(.026,.064,.013,1.))
        partial=expr('Add',-454,-61)
        link(base,partial,'A');link(floor,partial,'B')
        base=partial
    if meta.get('facade'):
        # The original building UV is measured in bays (U) and actual floors (V).
        # Use glass and mullion masks even on the far buildings in both districts.
        style=int(meta['facade'])
        node=expr('Custom',-240,-385)
        txt=(D/'src'/'facades.ush').read_text('utf8').replace('STYLE_VALUE',str(style))
        inputs=[]
        for key in ['TileUV','Paint','Albedo','Cam','NormalWS']:
            ip=u.CustomInput()
            setv(ip,input_name=key);inputs.append(ip)
        setv(node,code=txt,inputs=inputs,output_type=u.CustomMaterialOutputType.CMOT_FLOAT4)
        link(expr('TextureCoordinate',-806,-846),node,'TileUV')
        link(expr('VertexColor',-965,-635),node,'Paint')
        link(base,node,'Albedo')
        link(expr('CameraVectorWS',-738,-996),node,'Cam')
        link(expr('VertexNormalWS',-735,-1192),node,'NormalWS')
        rgb=expr('ComponentMask',35,-300,r=True,g=True,b=True,a=False)
        link(node,rgb);base=rgb
        surface=expr('ComponentMask',-180,243,r=False,g=False,b=False,a=True)
        link(node,surface);prop(surface,'ROUGHNESS')
    prop(base,'BASE_COLOR')
    if leaf:
        sub=mul(base,expr('Constant',-643,-314,r=.63),-310,-194)
        prop(sub,'SUBSURFACE_COLOR')
    if meta.get('emit',0):prop(mul(base,expr('Constant',-600,-540,r=meta['emit']),-322,-375),'EMISSIVE_COLOR')
    if not meta.get('facade'):prop(expr('Constant',-330,185,r=meta['r']),'ROUGHNESS')
    if meta.get('met'):prop(expr('Constant',-330,79,r=meta['met']),'METALLIC')
    if meta.get('norm'):prop(sample(meta['norm'],187,'N'),'NORMAL')
    if alpha:prop(sample(alpha,513,'A'),'OPACITY_MASK','R')
    mel.recompile_material(m);save(m)
    log('MAT',name)
    return m
def import_mesh(key,data,ma,force=False):
    mesh=load(path+'/Architecture/'+key)
    if mesh and not force and all(s.get_editor_property('material_interface') and s.get_editor_property('material_interface').get_path_name().startswith('/Game/Yigao/Materials/') for s in gv(mesh,'static_materials')):return mesh
    if force or not mesh:mesh=run([task(A/(key+'.fbx'),'Architecture',key,True,nan=data.get('nanite',False))])[0]
    if not isinstance(mesh,u.StaticMesh):raise ValueError(str(mesh))
    slots=gv(mesh,'static_materials')
    names=[str(gv(x,'material_slot_name')) for x in slots]
    for j,name in enumerate(names):
        if name not in ma:name=data['slots'][j]
        mesh.set_material(j,ma[name])
    assert all(gv(m,'material_interface') and gv(m,'material_interface').get_path_name().startswith('/Game/Yigao/Materials/') for m in gv(mesh,'static_materials')),str(key)
    body=gv(mesh,'body_setup')
    if body and data['block']:setv(body,collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    save(mesh);log('MESH',key,names,str(mesh.get_bounds()),'expected',data['center'],data['size'])
    return mesh
def place(mesh,inst,block=True):
    name,x,y,z,sc,yaw=inst
    o=spawn(u.StaticMeshActor,(100*y,100*x,100*z),(0,0,-yaw),name,'Yongcheng/'+name[3:])
    cmp=gv(o,'static_mesh_component')
    cmp.set_mobility(u.ComponentMobility.STATIC)
    cmp.set_static_mesh(mesh)
    o.set_actor_scale3d(V(sc[1],sc[0],sc[2]))
    if not block:cmp.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    else:cmp.set_collision_profile_name('BlockAll')
    return o
def contents(bunch,force=False,refresh=False):
    models={};instances=[];spec={}
    for src in bunch:
        info=json.loads((A/(src+'.json')).read_text('utf8'))
        models.update(info['models']);instances+=info['instances'];spec.update(info['mats'])
    keys=sorted(set(k for item in models.values() for k in item['slots']))
    selected=os.environ.get('YG_MATLIST','').split(',')
    mats={k:make_mat(k,spec[k],refresh or k in selected) for k in keys}
    meshes={}
    for k,item in models.items():
        meshes[k]=import_mesh(k,item,mats,force or k in os.environ.get("YG_MESHLIST","").split(","))
    return models,meshes,instances
def main():
    (W/'progress.txt').write_text('','utf8')
    mode=os.environ.get('YG_SCENE','probe')
    sources=mode.split(',')
    m,me,ins=contents(sources,os.environ.get('YG_REIMPORT')=='1',os.environ.get('YG_REMAT')=='1')
    if os.environ.get('YG_ONLY'):return
    world=fresh()
    log('WORLD',world)
    for i in ins:place(me[i[0]],i,m[i[0]]['block'])
    log('placed',len(ins))
    if mode!='probe':
        sys.path.insert(0,str(D/'src'))
        from daylight import stage
        stage(world,globals())
    else:
        spawn(u.PlayerStart,(222.,84.,350.))
    save_level(world,'Probe' if mode=='probe' else 'Yigao')
    log('OK')
if __name__=='__main__' or Path(str(globals().get('__file__',''))).name=='construct.py' and __name__!='construct':
    try:main()
    except:
        log(traceback.format_exc())
        raise

