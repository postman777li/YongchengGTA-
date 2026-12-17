"""Build the navigation HUD as an ordinary cooked Blueprint. No Python needed at runtime.
Camera, character mesh and animation assets are intentionally untouched.
Run locomotion_mapdata.py first. Then . ./src/env.ps1 and Invoke-YigaoEditor locomotion_map Atlas.
"""
from pathlib import Path
import os,math,struct,traceback,shutil,sys
import unreal as u
D=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()
assert D.name=='Yigao' and D.parent.name=='07_yigao_demo'
W=D.parent/'work';N=W/'navigation'
import json
spec=json.loads((N/'spec.json').read_text('utf8'))
ns='/Game/ThirdPerson/Nav'
GM='/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode'
ed=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
editor=u.BlueprintEditorLibrary
logfile=(W/'locomotion_map.log').open('w',encoding='utf8')
def log(*a):
    print(*a,file=logfile,flush=True)
    u.log('NAV '+' '.join(map(str,a))[:400])
def backup(asset):
    p=Path(asset.removeprefix('/Game/')+'.uasset')
    dest=W/'locomotion_backup'/p
    if not dest.exists():
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(D/'Content'/p,dest)
def gv(o,k):return o.get_editor_property(k)
def setv(o,**kw):
    for k,v in kw.items():o.set_editor_property(k,v)
    return o
def save(o):
    assert ed.save_loaded_asset(o,only_if_is_dirty=False),o
    log('Saved',o.get_path_name())
def load(name):
    p=ns+'/'+name
    return ed.load_asset(p) if ed.does_asset_exist(p) else None
def import_assets():
    files=sorted(N.glob('T_Map*.png'))+sorted(N.glob('S_Map*.wav'))+[N/'T_CityAtlas.png']
    out={}
    for p in files:
        a=load(p.stem)
        if not a or os.getenv('YG_MAP_REFRESH'):
            t=setv(u.AssetImportTask(),filename=str(p),destination_path=ns,destination_name=p.stem,automated=True,replace_existing=True,save=False)
            tools.import_asset_tasks([t])
            a=t.get_objects()[0]
            if p.suffix=='.png':
                setv(a,srgb=True,never_stream=True,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON)
                try:setv(a,lod_group=u.TextureGroup.TEXTUREGROUP_UI)
                except:pass
            save(a)
        out[p.stem]=a
    data=load('C_RoadGrid')
    if not data or os.getenv('YG_ROAD_REFRESH'):
        if not data:data=tools.create_asset('C_RoadGrid',ns,u.CurveVector,u.CurveVectorFactory())
        data.modify()
        raw=memoryview((N/'road_grid.bin').read_bytes()).cast('f')
        cols=list(gv(data,'float_curves'))
        size=spec['nx']*spec['ny']
        assert len(raw)==size*3
        for j,c in enumerate(cols):
            log('Loading road grid column',j,size)
            keys=[u.RichCurveKey(time=float(i),value=raw[3*i+j]) for i in range(size)]
            c.set_keys(keys);del keys
        setv(data,float_curves=cols)
        for idx in (0,99153,size-1):
            p=data.get_vector_value(float(idx))
            assert abs(p.x-raw[3*idx])<.25 and abs(p.y-raw[3*idx+1])<.25,(idx,p)
        save(data)
    out['C_RoadGrid']=data
    return out

class Port:
    def __init__(self,node,name):self.n=node;self.k=name
    def pin(self):
        p=self.n.find_output_pin(self.k)
        if not p or not p.is_valid():raise RuntimeError('No output '+self.k+' on '+self.n.get_name()+' '+str([str(l.get_pin_name()) for l in self.n.list_all_pins()]))
        return p
def feed(n,k,v):
    p=n.find_input_pin(k)
    if not p or not p.is_valid():raise RuntimeError('No input '+k+' on '+n.get_name()+' '+str([str(l.get_pin_name()) for l in n.list_all_pins()]))
    if isinstance(v,Port):
        q=v.pin()
        if not q.try_create_connection(p):raise RuntimeError('Cannot wire '+v.n.get_name()+'.'+v.k+' to '+n.get_name()+'.'+k+' '+str(q.can_create_connection(p)))
    elif isinstance(v,list):
        for e in v:feed(n,k,e)
    else:
        text=v.get_path_name() if isinstance(v,u.Object) else str(v).lower() if isinstance(v,bool) else str(v)
        if not p.set_pin_value(text):raise RuntimeError('Cannot set '+n.get_name()+'.'+k+' to '+text)
        if isinstance(v,u.Object) and not p.get_pin_value():raise RuntimeError('Empty asset reference '+v.get_path_name())
def out(n,k='ReturnValue'):return Port(n,k)
class Builder:
    def __init__(self,bp,art):
        self.art=art;self.bp=bp
        self.g=u.BlueprintGraphEditor.get_graph_editor_by_name(bp,'EventGraph')
        self.bank={};self.page=0;self.col=0
    def tile(self,n):
        if not n:raise RuntimeError('Node creation failed, '+self.last)
        i=self.col;self.col+=1
        n.set_node_pos(u.IntPoint(-8400+(i%12)*525,self.page*3450+(i//12)*477))
        return n
    def section(self,s):
        self.page+=1;self.col=0
        log('Phase',s)
    def call(self,/,name,**kw):
        self.last=name
        if ':' not in name:name='KismetMathLibrary:'+name
        if not name.startswith('/'):name='/Script/Engine.'+name
        n=self.tile(self.g.add_call_function_node(name))
        for k,v in kw.items():
            if isinstance(v,Port) or isinstance(v,list):feed(n,k,v)
        for k,v in kw.items():
            if not isinstance(v,Port) and not isinstance(v,list):feed(n,k,v)
        return n
    def val(self,/,name,**kw):return out(self.call(name,**kw))
    def cmd(self,/,exe,name,**kw):
        n=self.call(name,execute=exe,**kw)
        return out(n,'then')
    def get(self,k):
        if k not in self.bank:
            self.last='read '+k
            self.bank[k]=out(self.tile(self.g.add_get_member_variable_node(k)),k)
        return self.bank[k]
    def put(self,exe,k,v):
        self.last='write '+k
        n=self.tile(self.g.add_set_member_variable_node(k))
        feed(n,'execute',exe);feed(n,k,v)
        return out(n,'then')
    def use(self,exe,k,v):return self.put(exe,k,v),self.get(k)
    def split(self,exe,c):
        self.last='branch'
        n=self.tile(self.g.add_branch_node());feed(n,'Condition',c);feed(n,'execute',exe)
        return out(n,'then'),out(n,'else')
    def math(self,f,a,b):return self.val(f,A=a,B=b)
    def add(self,a,b):return self.math('Add_DoubleDouble',a,b)
    def sub(self,a,b):return self.math('Subtract_DoubleDouble',a,b)
    def mul(self,a,b):return self.val('Lerp',A=0.,B=a,Alpha=b)
    def div(self,a,b):return self.math('Divide_DoubleDouble',a,b)
    def lo(self,a,b):return self.math('Less_DoubleDouble',a,b)
    def hi(self,a,b):return self.math('Greater_DoubleDouble',a,b)
    def any(self,*v):
        x=v[0]
        for a in v[1:]:x=self.math('BooleanOR',x,a)
        return x
    def all(self,*v):
        x=v[0]
        for a in v[1:]:x=self.math('BooleanAND',x,a)
        return x
    def not_(self,p):return self.val('Not_PreBool',A=p)
    def clamp(self,v,a=0.,b=1.):return self.val('FClamp',Value=v,Min=a,Max=b)
    def choose(self,c,t,f):return self.val('SelectFloat',A=t,B=f,bPickA=c)
    def vector(self,x,y,z):return self.val('MakeVector',X=x,Y=y,Z=z)
    def rot(self,v):return self.val('MakeRotator',Yaw=v)
    def float(self,k):return self.val('Conv_IntToDouble',InInt=k)
    def xy(self,p):
        n=self.call('BreakVector',InVec=p)
        return [out(n,k) for k in ('X','Y','Z')]
    def key(self,k,held=False):
        fn='PlayerController:'+('IsInputKeyDown' if held else 'WasInputKeyJustPressed')
        return self.val(fn,**{'self':self.pc,'Key':k})
    def keyany(self,*a,held=False):return self.any(*(self.key(i,held) for i in a))
    def audio(self,exe,kind,amp=.62):
        return self.cmd(exe,'GameplayStatics:PlaySound2D',Sound=self.art['S_Map'+kind],VolumeMultiplier=amp,bIsUISound=True)
    def pointer(self,exe,enabled):
        n=self.tile(self.g.add_set_member_variable_node('bShowMouseCursor','/Script/Engine.PlayerController'))
        feed(n,'execute',exe);feed(n,'self',self.pc);feed(n,'bShowMouseCursor',enabled)
        exe=out(n,'then')
        for item in ('Look','Move'):
            exe=self.cmd(exe,'Controller:SetIgnore'+item+'Input',**{'self':self.pc,'bNew'+item+'Input':enabled})
        if enabled:
            return self.cmd(exe,'/Script/UMG.WidgetBlueprintLibrary:SetInputMode_GameAndUIEx',PlayerController=self.pc,bHideCursorDuringCapture=False)
        return self.cmd(exe,'/Script/UMG.WidgetBlueprintLibrary:SetInputMode_GameOnly',PlayerController=self.pc,bFlushInput=True)
    def tex(self,exe,name,x,y,w,h,**kwargs):
        return self.cmd(exe,'HUD:DrawTexture',Texture=self.art[name],ScreenX=x,ScreenY=y,ScreenW=w,ScreenH=h,TextureUWidth=1.,TextureVHeight=1.,**kwargs)
    def rect(self,exe,c,x,y,w,h):
        return self.cmd(exe,'HUD:DrawRect',RectColor='(R=%s,G=%s,B=%s,A=%s)'%c,ScreenX=x,ScreenY=y,ScreenW=w,ScreenH=h)
    def build(self):
        # "self" must be passed as an Unreal pin, so the helper signatures use positional-only self.
        self.last=''
        for k,t,d in [('CityMapVisible','bool',bool(os.getenv('YG_MAP_OPEN'))),('NavZoom','real',1.),('NavTarget','real',1.),
                ('NavMidU','real',.5),('NavMidV','real',.5),('PrevX','real',0.),('PrevY','real',0.),('DragWasDown','bool',False),
                ('ViewW','real',1.),('ViewH','real',1.),('WestEdge','real',1.),('NorthEdge','real',1.),('LocationU','real',.5),
                ('LocationV','real',.5),('NavCursorX','real',0.),('NavCursorY','real',0.),('IndexRow','real',-1.),('IndexHover','bool',False),
                ('QuickKey','real',-1.),('MapFade','real',0.)]:
            assert self.g.add_member_variable(k,editor.get_basic_type_by_name(t),str(d).lower()),k
        assert editor.compile_blueprint(self.bp)
        self.g=u.BlueprintGraphEditor.get_graph_editor_by_name(self.bp,'EventGraph')
        draw=self.tile(self.g.create_node_from_name('AddEvent|EventReceiveDrawHUD',u.Vector2D(-9000,0),[]))
        self.pc=self.val('HUD:GetOwningPlayerController')
        pawn=self.val('GameplayStatics:GetPlayerPawn')
        w=self.float(out(draw,'SizeX'));h=self.float(out(draw,'SizeY'));dt=self.val('GameplayStatics:GetWorldDeltaSeconds')
        self.section('Switch between game and city input')
        trigger=self.keyany('M','Gamepad_Special_Right')
        tog,same=self.split(out(draw,'then'),trigger)
        exit_now,enter=self.split(tog,self.get('CityMapVisible'))
        active,_=self.split(same,self.get('CityMapVisible'))
        enter=self.put(enter,'CityMapVisible',True)
        enter=self.put(enter,'MapFade',0.)
        enter=self.put(enter,'DragWasDown',False)
        enter=self.pointer(enter,True)
        enter=self.audio(enter,'Open')
        cancel,active=self.split(active,self.keyany('BackSpace','Gamepad_FaceButton_Right'))
        self.section('Screen to world transform, wheel and drag')
        reset,regular=self.split(active,self.keyany('R','Gamepad_FaceButton_Top'))
        for k,v in [('NavMidU',.5),('NavMidV',.5),('NavZoom',1.),('NavTarget',1.)]:reset=self.put(reset,k,v)
        reset=self.audio(reset,'Zoom')
        fade=self.val('FInterpTo',Current=self.get('MapFade'),Target=1.,DeltaTime=dt,InterpSpeed=14.)
        exe,fade=self.use([enter,reset,regular],'MapFade',fade)
        plus=self.keyany('MouseScrollUp','Equals','Gamepad_RightShoulder')
        minus=self.keyany('MouseScrollDown','Hyphen','Gamepad_LeftShoulder')
        whistle,nozoom=self.split(exe,self.any(plus,minus))
        whistle=self.audio(whistle,'Zoom',.51)
        target=self.mul(self.get('NavTarget'),self.choose(plus,1.38,self.choose(minus,1/1.38,1.)))
        exe,target=self.use([whistle,nozoom],'NavTarget',self.clamp(target,1.,14.))
        smooth=self.val('FInterpTo',Current=self.get('NavZoom'),Target=target,DeltaTime=dt,InterpSpeed=17.4)
        exe,zoom=self.use(exe,'NavZoom',smooth)
        width=self.math('FMin',self.mul(w,.892),self.mul(h,1.183))
        exe,vw=self.use(exe,'ViewW',self.mul(width,zoom))
        exe,vh=self.use(exe,'ViewH',self.mul(vw,.75))
        halfw=self.mul(w,.5);halfh=self.mul(h,.5)
        mouse=self.call('PlayerController:GetMousePosition',**{'self':self.pc})
        px=out(mouse,'LocationX');py=out(mouse,'LocationY')
        drag=self.key('LeftMouseButton',True)
        ongoing=self.all(drag,self.get('DragWasDown'))
        def shift(flow,axis,neg,pos,prev,point,vsize,mid):
            pad=self.val('PlayerController:GetInputAnalogKeyState',**{'self':self.pc,'Key':axis})
            keydelta=self.choose(self.key(neg,True),-1.,self.choose(self.key(pos,True),1.,0.))
            direct=self.add(keydelta,self.mul(pad,-1. if axis=='Gamepad_LeftY' else 1.))
            delta=self.add(self.mul(self.mul(direct,dt),self.mul(h,.732)),self.choose(ongoing,self.sub(self.get(prev),point),0.))
            flow=self.put(flow,mid,self.clamp(self.add(self.get(mid),self.div(delta,vsize))))
            return self.put(flow,prev,point)
        exe=shift(exe,'Gamepad_LeftX','Left','Right','PrevX',px,vw,'NavMidU')
        exe=shift(exe,'Gamepad_LeftY','Up','Down','PrevY',py,vh,'NavMidV')
        exe=self.put(exe,'DragWasDown',drag)
        exe,left=self.use(exe,'WestEdge',self.sub(halfw,self.mul(vw,self.get('NavMidU'))))
        exe,top=self.use(exe,'NorthEdge',self.sub(halfh,self.mul(vh,self.get('NavMidV'))))
        self.section('Cursor, keyboard focus and destinations')
        keyboard=self.keyany('Enter','Gamepad_FaceButton_Bottom')
        exe,mx=self.use(exe,'NavCursorX',self.choose(keyboard,halfw,px))
        exe,my=self.use(exe,'NavCursorY',self.choose(keyboard,halfh,py))
        exe,mouseU=self.use(exe,'LocationU',self.div(self.sub(mx,left),vw))
        exe,mouseV=self.use(exe,'LocationV',self.div(self.sub(my,top),vh))
        inside=self.all(self.hi(mouseU,0.),self.lo(mouseU,1.),self.hi(mouseV,0.),self.lo(mouseV,1.),self.hi(my,self.mul(h,.086)),self.lo(my,self.mul(h,.911)))
        indexh=self.mul(h,.774);indexw=self.mul(indexh,404/1168);indexy=self.mul(h,.114)
        rowheight=self.mul(indexh,91/1168)
        row=self.div(self.sub(self.div(self.sub(my,indexy),rowheight),222/91),1.)
        row=self.float(self.val('Round',A=row))
        exe,row=self.use(exe,'IndexRow',row)
        exe,hover=self.use(exe,'IndexHover',self.all(self.lo(mx,self.mul(indexw,.805)),self.lo(row,9.1),self.hi(row,-.1)))
        clicked=self.all(hover,self.key('LeftMouseButton'))
        quick=self.choose(clicked,row,-1.)
        for i,key in enumerate('One Two Three Four Five Six Seven Eight Nine Zero'.split()):
            quick=self.choose(self.key(key),float(i),quick)
        exe,quick=self.use(exe,'QuickKey',quick)
        self.section('Map, index, heading and position')
        exe=self.rect(exe,(.0069,.0129,.016,.998),0,0,w,h)
        exe=self.tex(exe,'T_CityAtlas',left,top,vw,vh)
        pos=self.val('Actor:K2_GetActorLocation',**{'self':pawn})
        x,y,_=self.xy(pos)
        du=self.div(self.sub(y,100*spec['x0']),100*spec['w'])
        dv=self.div(self.sub(self.mul(x,-1.),100*spec['y0']),100*spec['h'])
        marker=self.mul(h,.044)
        exe=self.tex(exe,'T_MapPlayer',self.sub(self.add(left,self.mul(vw,du)),self.mul(marker,.5)),self.sub(self.add(top,self.mul(vh,dv)),self.mul(marker,.5)),marker,marker)
        exe=self.tex(exe,'T_MapIndex',0,indexy,indexw,indexh)
        lit,dim=self.split(exe,hover)
        rowtop=self.add(indexy,self.mul(rowheight,self.add(row,222/91-.47)))
        lit=self.rect(lit,(.86,.563,.112,.213),0,rowtop,self.mul(indexw,.803),self.mul(rowheight,.94))
        lit=self.rect(lit,(.89,.632,.147,1.),self.mul(indexw,.04),rowtop,self.mul(indexw,.014),self.mul(rowheight,.94))
        exe=self.tex([lit,dim],'T_MapNorth',self.sub(w,self.mul(h,.108)),self.mul(h,.14),self.mul(h,.065),self.mul(h,.08125))
        bar=self.mul(w,.05664)
        exe=self.tex(exe,'T_MapHeader',0,self.mul(self.sub(fade,1.),bar),w,bar)
        exe=self.tex(exe,'T_MapFooter',0,self.sub(h,self.mul(bar,fade)),w,bar)
        focus=self.mul(h,.036)
        exe=self.tex(exe,'T_MapFocus',self.sub(mx,self.mul(focus,.5)),self.sub(my,self.mul(focus,.5)),focus,focus)
        self.section('Find the requested destination')
        usequick,regular=self.split(exe,self.hi(quick,-.1))
        ask,noaction=self.split(regular,self.any(self.key('RightMouseButton'),keyboard))
        usepointer,bad=self.split(ask,inside)
        gridx=self.clamp(self.float(self.val('Round',A=self.sub(self.mul(mouseU,spec['nx']),.5))),0.,float(spec['nx']-1))
        gridy=self.clamp(self.float(self.val('Round',A=self.sub(self.mul(mouseV,spec['ny']),.5))),0.,float(spec['ny']-1))
        index=self.add(gridx,self.mul(gridy,spec['nx']))
        cell=self.val('CurveVector:GetVectorValue',**{'self':self.art['C_RoadGrid'],'InTime':index})
        rx,ry,theta=self.xy(cell)
        origin=self.vector(rx,ry,112.)
        forward=self.val('GetForwardVector',InRot=self.rot(theta))
        raw=self.vector(self.mul(self.add(self.mul(mouseV,spec['h']),spec['y0']),-100.),self.mul(self.add(self.mul(mouseU,spec['w']),spec['x0']),100.),112.)
        snapped=self.val('FindClosestPointOnLine',Point=raw,LineOrigin=origin,LineDirection=forward)
        whole=self.keyany('LeftShift','RightShift',held=True)
        goal=self.val('SelectVector',A=raw,B=snapped,bPickA=whole)
        arrival=self.rot(theta)
        for i,p in reversed(list(enumerate(spec['quick']))):
            test=self.lo(quick,i+.5)
            goal=self.val('SelectVector',A=f"{p['x']},{p['y']},112",B=goal,bPickA=test)
            arrival=self.val('SelectRotator',A=self.rot(p['yaw']),B=arrival,bPickA=test)
        # A pointer click sets the sentinel to -1. Select the raw or projected click again in that case.
        isquick=self.hi(quick,-.1)
        picked=self.val('SelectVector',A=raw,B=snapped,bPickA=whole)
        goal=self.val('SelectVector',A=goal,B=picked,bPickA=isquick)
        arrival=self.val('SelectRotator',A=arrival,B=self.rot(theta),bPickA=isquick)
        self.section('Capsule placement and return to play')
        tele=self.call('Actor:K2_TeleportTo',execute=[usequick,usepointer],DestLocation=goal,DestRotation=arrival,**{'self':pawn})
        yes,blocked=self.split(out(tele,'then'),out(tele))
        self.audio([bad,blocked],'Miss')
        yes=self.cmd(yes,'Controller:SetControlRotation',NewRotation=arrival,**{'self':self.pc})
        yes=self.audio(yes,'Land')
        exit_now=self.audio([exit_now,cancel],'Back')
        hidden=self.put([yes,exit_now],'CityMapVisible',False)
        self.pointer(hidden,False)
        log('nodes',len(self.g.list_all_nodes()))
        ok=editor.compile_blueprint(self.bp)
        errs=self.g.list_nodes_with_errors()
        log('compile',ok,'errors',errs,'warnings',self.g.list_nodes_with_warnings())
        assert ok and not errs
def main():
    backup(GM)
    art=import_assets()
    name=os.getenv('YG_MAP_ID','BP_YongchengMap')
    hud=load(name)
    if not hud:
        factory=setv(u.BlueprintFactory(),parent_class=u.HUD)
        hud=tools.create_asset(name,ns,u.Blueprint,factory)
        assert hud
        Builder(hud,art).build()
        save(hud)
    if os.getenv('YG_SKIP_BIND'):return
    gmbp=u.load_asset(GM);gmc=u.get_default_object(ed.load_blueprint_class(GM))
    gmbp.modify();gmc.modify()
    setv(gmc,hud_class=ed.load_blueprint_class(ns+'/'+name))
    log('Game mode',gmc,gv(gmc,'hud_class'),gv(gmc,'default_pawn_class'))
    save(gmbp)
    log('READY')
try:main()
except:
    log(traceback.format_exc())
    raise
finally:logfile.close()
