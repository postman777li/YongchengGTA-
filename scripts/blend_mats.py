"""The shared Blender surface library. The viewport and Cycles use real
texture nodes and instance colours. Scene frames 1 and 121 select the two
light studies. Nothing has to be installed or enabled inside Blender."""
import bpy,math,os
from mathutils import Vector
from citymesh import *
PALETTE=[
    '粉刷','拉丝铝','蓝灰镀膜','檐灯','长明','树皮','百叶','木作','棉布','绿灯','黄灯','红灯','车漆','红砂砖','尾灯','灯笼','便装','砌砖','混凝土','白瓷片','窗内','灯箱边','泉水']
PALETTE.extend(['写字楼幕墙','户外屏','临街橱窗','车窗'])
SURF=['路面','石板','步道砖','草地','水泥','瓦面','砌块','河滩','栈桥','标线','路补','地砖']
WALL=['老城','住区','高层','办公','大跨','公建','北口横窗','高层凸窗','板楼连窗','浅色端墙']
PART=['配件','地表','外墙','字牌','水面','树冠','海报','玻璃']
# Indices remain separate from Blender material slots to permit round trips.
def label(layer,code):
    c=int(code)
    if layer==0:s=PALETTE[c] if 0<=c<len(PALETTE) else '其他'
    elif layer==1:s=SURF[c] if 0<=c<len(SURF) else '其他'
    elif layer==2:s=(WALL[c%10] if c%10<len(WALL) else '楼体')+('底商' if c>=10 else '')
    elif layer==5:s='叶片' if c>0 else '树冠基底'
    else:s='主体'
    return f'YC{layer}.{c:02} {PART[layer]} · {s}'
def mkey(layer,ctrl):
    if layer in (0,1,2):return int(max(0,round(float(ctrl))))
    if layer==5:return 1 if ctrl>.5 else 0
    return 0
def colours_linear(h):
    return tuple(float(x) for x in linearize(np.asarray([int(h[j:j+2],16)/255. for j in (0,2,4)])))+(1.,)
def image_source(path):
    path=str(path)
    img=bpy.data.images.load(path,check_existing=True)
    return img
def link(nt,socket,v):
    if v is None:return
    if hasattr(v,'is_output'):nt.links.new(v,socket)
    else:socket.default_value=v
def time_driver(socket,expression='min(1.0,max(0.0,(frame-1.0)/120.0))'):
    fc=socket.driver_add('default_value')
    fc.driver.type='SCRIPTED'
    fc.driver.expression=expression
def schedule(socket,a,b):
    socket.default_value=a;socket.keyframe_insert(data_path='default_value',frame=1)
    socket.default_value=b;socket.keyframe_insert(data_path='default_value',frame=121)
def layout(nt,root):
    levels={}
    def visit(n,d):
        if n in levels and levels[n]>=d:return
        levels[n]=d
        for s in n.inputs:
            for l in s.links:
                if l.from_node!=n:visit(l.from_node,d+1)
    visit(root,0)
    depth=defaultdict(list)
    for n,d in levels.items():depth[d].append(n)
    for d,items in depth.items():
        dy=0
        for n in items:
            if n.type=='BSDF_PRINCIPLED':n.width=268.
            elif n.type=='TEX_IMAGE':n.width=218.
            n.location=(360-d*300,260-dy)
            dy+= {'BSDF_PRINCIPLED':714,'TEX_IMAGE':338,'TEX_NOISE':377,'TEX_ENVIRONMENT':320,'VECTOR_ROTATE':302,'MIX_RGB':235,'TEX_BRICK':615}.get(n.type,222)
    for n in list(nt.nodes):
        if n not in levels:nt.nodes.remove(n)
class Graph:
    def __init__(self,nt):
        self.nt=nt
        self.nodes=nt.nodes
        self.nodes.clear()
        self._clock=None
        self._world=None
        self._uv=None
    def create(self,n,tag=''):
        n=self.nodes.new('ShaderNode'+n)
        if tag:n.label=tag
        return n
    def set(self,n,key,value):
        if value is not None:link(self.nt,n.inputs[key],value)
    def scalar(self,x,y,op='MULTIPLY',clamp=False):
        n=self.create('Math')
        n.operation=op
        n.use_clamp=clamp
        self.set(n,0,x);self.set(n,1,y)
        return n.outputs[0]
    def one(self,x,op='ABSOLUTE'):return self.scalar(x,None,op)
    def add(self,a,b):return self.scalar(a,b,'ADD')
    def mul(self,a,b):return self.scalar(a,b,'MULTIPLY')
    def greater(self,a,b):return self.scalar(a,b,'GREATER_THAN')
    def less(self,a,b):return self.scalar(a,b,'LESS_THAN')
    def norm(self,x,gain,bias=.0):
        return self.scalar(self.mul(x,gain),bias,'ADD',True)
    def vec(self,a,b,op='MULTIPLY'):
        n=self.create('VectorMath')
        n.operation=op
        self.set(n,0,a);self.set(n,1,b)
        return n.outputs[0]
    def scale(self,a,s):
        n=self.create('VectorMath')
        n.operation='SCALE'
        self.set(n,0,a);self.set(n,3,s)
        return n.outputs[0]
    def mix(self,a,b,fac=.5,op='MIX'):
        n=self.create('MixRGB')
        n.blend_type=op
        n.use_clamp=False
        for j,v in enumerate([fac,a,b]):self.set(n,j,v)
        return n.outputs[0]
    def tint(self,a,b,m=1.):return self.mix(a,b,m,'MULTIPLY')
    def value(self,name,slot='Fac',kind='GEOMETRY'):
        n=self.create('Attribute',name)
        n.attribute_type=kind
        n.attribute_name=name
        return n.outputs[slot]
    def global_xyz(self):
        if self._world is None:self._world=self.create('NewGeometry').outputs['Position']
        return self._world
    def uv(self):
        if self._uv is None:self._uv=self.create('TexCoord').outputs['UV']
        return self._uv
    def texture(self,name,coords=None,box=False):
        n=self.create('TexImage',name)
        dest=ASSETS/(name+'.png') if name in ('lettering','facade_type','posters','leaves') else ASSETS/'pbr'/(name+'.jpg')
        n.image=image_source(dest)
        n.extension='EXTEND' if name in ('lettering','facade_type','posters','leaves') else 'REPEAT'
        if box:n.projection='BOX';n.projection_blend=.135
        if name.endswith('_normal'):n.image.colorspace_settings.name='Non-Color'
        self.set(n,0,coords if coords is not None else self.uv())
        return n
    def noise(self,v,scale=1.,detail=2.,rough=.53):
        n=self.create('TexNoise')
        self.set(n,'Vector',v);self.set(n,'Scale',scale)
        self.set(n,'Detail',detail);self.set(n,'Roughness',rough)
        return n.outputs['Fac']
    def clock(self):
        if self._clock is None:
            n=self.create('Value','01 日照  ·  121 蓝调')
            n.name='光线时间'
            self._clock=n.outputs[0]
            schedule(self._clock,.0,1.)
        return self._clock
    def bump(self,value,scale=.004,strength=.42):
        n=self.create('Bump')
        self.set(n,'Height',value);self.set(n,'Strength',strength);self.set(n,'Distance',scale)
        return n.outputs['Normal']

class Surface(Graph):
    def __init__(self,layer,k):
        self.layer=layer;self.k=int(k)
        mat=bpy.data.materials.new(label(layer,k))
        mat.use_nodes=True
        mat.use_fake_user=True
        mat['YC_layer']=layer;mat['YC_code']=k
        mat['YC_source']='scripts/blend_mats.py'
        self.mat=mat
        super().__init__(mat.node_tree)
        self.out=self.create('OutputMaterial')
        self.bsdf=self.create('BsdfPrincipled')
        self.set(self.out,'Surface',self.bsdf.outputs[0])
        self.colour=self.value('原色','Color')
        self.detail=self.value('明暗')
        self.mode=self.value('类型')
        self.glow=None;self.power=0.;self.alpha=None;self.normal=None
        self.rough=.761;self.metal=.0;self.spec=.29
        self.mat.diffuse_color=colours_linear(['b4a795','9d9887','c4b8a6','9a6248','4c8083','738253','e2c895','76a9ad'][layer])
        if layer==0:self.hardware()
        elif layer==1:self.outdoors()
        elif layer==2:self.house()
        elif layer==3 or layer==6:self.graphic()
        elif layer==4:self.water()
        elif layer==5:self.leaf()
        elif layer==7:self.glass()
        self.set(self.bsdf,'Base Color',self.colour)
        self.set(self.bsdf,'Roughness',self.rough)
        self.set(self.bsdf,'Metallic',self.metal)
        self.set(self.bsdf,'Specular IOR Level',self.spec)
        self.set(self.bsdf,'Normal',self.normal)
        if self.glow is not None:
            self.set(self.bsdf,'Emission Color',self.glow)
            self.set(self.bsdf,'Emission Strength',self.power)
        if self.alpha is not None:
            self.set(self.bsdf,'Alpha',self.alpha)
            mat.surface_render_method='DITHERED'
        layout(self.nt,self.out)
    def worldmap(self,scale=.64):
        return self.scale(self.global_xyz(),scale)
    def instance_tint(self):
        colour=self.create('ObjectInfo').outputs['Color']
        inst=self.create('Attribute','逐件色彩')
        inst.attribute_type='INSTANCER'
        inst.attribute_name='色彩'
        return self.mix(colour,inst.outputs['Color'],self.greater(inst.outputs['Fac'],.0002))
    def hardware(self):
        k=self.k
        # Multimesh flags use object colour for instanced paint and foliage.
        if k in (0,1,7,12,16,18):
            factor=self.instance_tint()
            ratio=(1. if k in (12,16) else .78)
            self.colour=self.tint(self.colour,factor,ratio)
        if k in (0,8,16,18):
            tex=self.texture('cloth' if k in (8,16) else 'plaster',self.worldmap(.78 if k!=8 else 2.6),True).outputs[0]
            self.colour=self.tint(self.colour,self.add(.815,self.mul(tex,.78)))
            self.normal=self.bump(tex,.0027 if k!=8 else .0017,.48)
        elif k in (1,2,12,20):
            self.rough={1:.287,2:.115,12:.224,20:.165}[k]
            self.spec=.457
            self.metal={1:.48,2:.364,12:.207,20:.376}[k]
            self.set(self.bsdf,'Coat Weight',.31 if k in (2,12,20) else .03)
            if k==20:
                self.glow=self.mix(colours_linear('a9b8ce'),colours_linear('ffdb9c'),self.greater(self.detail,.42))
                self.power=self.norm(self.scalar(self.clock(),self.mul(self.detail,.835),'SUBTRACT'),4.32,.0)
        elif k==23:
            self.rough=.199
            self.spec=.518
            self.metal=.325
            self.set(self.bsdf,'Coat Weight',.231)
            uv=self.create('SeparateXYZ')
            self.set(uv,0,self.uv())
            # Blender's V orientation is the inverse of the runtime texture.
            pane=self.mul(self.greater(uv.outputs[1],.235),self.less(uv.outputs[1],.92))
            opened=self.mul(self.greater(self.detail,.043),self.norm(self.scalar(self.clock(),self.mul(self.detail,.764),'SUBTRACT'),4.97,.0))
            self.glow=self.mix(colours_linear('91b6d2'),colours_linear('ffcd97'),self.greater(self.detail,.46))
            self.power=self.mul(self.mul(opened,pane),.507)
            self.colour=self.tint(self.colour,self.add(.704,self.mul(pane,.297)))
        elif k==24:
            uv=self.create('SeparateXYZ');self.set(uv,0,self.uv())
            bands=self.one(self.mul(self.add(uv.outputs[0],uv.outputs[1]),4.2),'SINE')
            self.colour=self.mix(colours_linear('224568'),colours_linear('f9c798'),self.norm(bands,.5,.5))
            self.glow=self.colour
            self.power=self.add(.55,self.mul(self.clock(),1.37))
        elif k in (25,26):
            self.rough=.122;self.spec=.54;self.metal=.351
            self.set(self.bsdf,'Coat Weight',.39)
            self.colour=self.tint(self.colour,colours_linear('c4e2f3' if k==26 else 'b0c0ca'))
            if k==25:
                self.glow=self.mix(self.colour,colours_linear('ffd198'),.53)
                self.power=self.mul(self.clock(),.37)
        elif k==22:
            self.rough=.152
            self.spec=.584
            self.set(self.bsdf,'IOR',1.333)
            self.set(self.bsdf,'Transmission Weight',.23)
            self.glow=colours_linear('9dd2eb')
            self.power=self.add(.125,self.mul(self.clock(),.61))
        elif k in (3,4,9,10,11,14,15,21):
            self.rough=.43;self.glow=self.colour
            if k==3:self.power=self.mul(self.scalar(self.detail,.72,'MAXIMUM'),self.add(.035,self.mul(self.clock(),2.34)))
            elif k==4:self.power=self.scalar(self.detail,.22,'MAXIMUM')
            elif k==9:self.power=self.mul(2.66,self.less(self.detail,.5))
            elif k==11:self.power=self.mul(2.53,self.greater(self.detail,.5))
            elif k==10:self.power=.0
            else:self.power=self.add(.09,self.mul(self.clock(),.8 if k!=14 else 1.78))
        elif k in (5,7,13,17):
            tex=self.texture({5:'tree',7:'wood',13:'brick',17:'brick'}[k],self.worldmap({5:.891,7:.641,13:.45,17:.91}[k]),True).outputs[0]
            self.colour=self.tint(self.colour,self.add(.417,self.mul(tex,3.18 if k in (5,7) else 4.82)))
            self.normal=self.bump(tex,.021 if k==5 else .009,.71)
            if k==7:self.rough=.57
        elif k==6:
            uv=self.create('SeparateXYZ');self.set(uv,0,self.uv())
            slat=self.one(self.mul(uv.outputs[1],self.scalar(self.detail,14.,'MAXIMUM')),'FRACT')
            self.colour=self.tint(self.colour,self.add(.48,self.mul(.52,slat)))
            self.normal=self.bump(slat,.006)
        elif k==19:
            uv=self.create('SeparateXYZ');self.set(uv,0,self.global_xyz())
            coord=self.create('CombineXYZ')
            self.set(coord,0,self.add(uv.outputs[0],uv.outputs[1]))
            self.set(coord,1,uv.outputs[2])
            tile=self.create('TexBrick')
            self.set(tile,'Vector',coord.outputs[0]);self.set(tile,'Scale',1.)
            self.set(tile,'Mortar Size',.0029)
            self.set(tile,'Mortar Smooth',.0009)
            self.set(tile,'Brick Width',.224)
            self.set(tile,'Row Height',.10)
            tile.offset=0.
            mask=tile.outputs['Fac']
            self.colour=self.tint(self.colour,self.add(.959,self.mul(mask,-.31)))
            self.normal=self.bump(self.add(1.,self.mul(mask,-1.)),.0028,.56)
            self.rough=.418
        if k in (17,18):
            self.glow=self.tint(self.colour,colours_linear('ffc382' if k==17 else 'ffd2a7'))
            self.power=self.mul(self.mul(self.detail,self.clock()),.307 if k==17 else .374)
    def outdoors(self):
        k=self.k
        spec=[('street',1.,.0,1.19),('paver',1.,.33,1.88),('walk',1.35,.26,2.05),('lawn',1.,.24,2.48),
              ('cement',1.,.29,2.16),('slate',1.,.29,4.4),('concrete',.51,.32,2.34),
              ('soil',1.,.31,3.56),('wood',1.,.34,3.45),('aged',.87,.50,3.97),('aged',1.,.0,.9),('brick',1.,.28,5.91)]
        name,size,bias,weight=spec[k] if k<len(spec) else spec[1]
        uv=self.uv() if size==1. else self.scale(self.uv(),size)
        img=self.texture(name,uv).outputs[0]
        var=self.noise(self.global_xyz(),.127,3,.672)
        if k==0:
            wear=self.texture('aged',self.scale(uv,.74)).outputs[0]
            img=self.mix(img,self.scale(wear,.74),self.norm(var,1.98,-.68))
            self.colour=self.tint(self.colour,self.scale(img,1.03))
        elif k==5:
            bright=self.texture('tile',uv).outputs[0]
            img=self.mix(img,bright,self.greater(self.detail,.5))
            img=self.mix(img,(.146,.146,.146,1.),self.greater(self.detail,1.5))
            self.colour=self.tint(self.colour,self.add(bias,self.mul(img,weight)))
        else:
            v=self.scalar(self.add(bias,self.mul(img,weight)),1.37 if k!=9 else 1.,'MINIMUM')
            self.colour=self.tint(self.colour,v)
            if k==3:
                dirt=self.texture('soil',self.scale(uv,.74)).outputs[0]
                self.colour=self.mix(self.colour,dirt,self.mul(.44,self.norm(var,2.56,-1.41)))
            if k in (1,2,3,4):self.colour=self.scale(self.colour,.752)
        self.colour=self.tint(self.colour,self.add(.83,self.mul(.31,var)))
        self.normal=self.bump(img,.026 if k==3 else .008,.65)
        self.rough=.83 if k!=3 else .97
        self.spec=.218


    def cell_random(self,u,v):
        # Same coordinate function as rand2 in shared.gdshaderinc. Small
        # rounding differences at lighting thresholds remain GPU-dependent.
        x=self.one(self.mul(u,.1031),'FRACT')
        y=self.one(self.mul(v,.1030),'FRACT')
        z=self.one(self.mul(u,.0973),'FRACT')
        k=self.add(self.add(self.mul(x,self.add(y,33.33)),self.mul(y,self.add(z,33.33))),self.mul(z,self.add(x,33.33)))
        return self.one(self.mul(self.add(self.add(x,k),self.add(y,k)),self.add(z,k)),'FRACT')
    def house(self):
        k=self.k%10
        size=[.237,.305,.338,.461,.392,.326,.412,.393,.353,.208][k]
        h=[.256,.273,.313,.315,.135,.288,.257,.324,.278,.277][k]
        st=self.uv()
        unpack=self.create('SeparateXYZ');self.set(unpack,0,st)
        u=unpack.outputs[0]
        v=self.scalar(1.,unpack.outputs[1],'SUBTRACT')
        x=self.one(self.add(self.one(u,'FRACT'),-.5))
        floor=self.one(v,'FLOOR')
        ground=self.less(v,.999)
        level=self.less(v,.003)
        ax=self.add(self.one(u,'FLOOR'),self.detail)
        home=self.cell_random(ax,self.add(floor,11.45))
        slot=self.cell_random(ax,4.14)
        deck=self.cell_random(floor,self.mul(self.detail,1.37))
        door=self.mul(self.mul(ground,self.less(slot,.18)),self.less(level,.25)) if k not in (3,4) else 0.
        if k==0:size=self.mul(size,self.add(1.,self.mul(-.6,self.mul(self.less(slot,.12),self.greater(floor,.0)))))
        if k==7:size=self.add(size,self.mul(-.135,self.greater(slot,.91)))
        if self.k>=10:
            size=self.add(size,self.mul(self.scalar(.44,size,'SUBTRACT'),ground))
            h=self.add(h,self.mul(.38-h,ground))
        else:
            size=self.add(size,self.mul(door,-.043))
            h=self.add(h,self.mul(door,.123))
        y=self.one(self.add(self.add(self.one(v,'FRACT'),-.538 if k!=4 else -.68),self.mul(door,.146)))
        mask=lambda er:self.mul(self.less(x,self.add(size,er)),self.less(y,self.add(h,er)))
        outer=mask(.022)
        pane=mask(-.017)
        mull=self.less(x,.009)
        cross=self.less(self.one(self.scalar(y,self.mul(.53,h),'SUBTRACT')),.006)
        bar=self.scalar(mull,self.mul(.79,cross),'MAXIMUM')
        pane=self.mul(pane,self.scalar(1.,bar,'SUBTRACT'))
        seed=self.value('外墙分组')
        tex=self.texture('plaster' if k in (0,1,6) else 'clad',self.worldmap(.39),True).outputs[0]
        base=self.tint(self.colour,self.add(.729,self.mul(tex,.96)))
        if k==0:
            b=self.texture('brick',self.worldmap(.67),True).outputs[0]
            gray=self.texture('greybrick',self.worldmap(.66),True).outputs[0]
            band=self.tint(self.colour,self.add(.42,self.mul(gray,4.8)))
            base=self.mix(base,band,self.less(seed,.47))
            base=self.mix(base,self.scale(b,1.47),self.less(seed,.155))
            visible=self.less(slot,.94)
            pane=self.mul(pane,visible)
            outer=self.mul(outer,visible)
        if k==9:
            narrow=self.greater(self.scalar(ax,3.,'MODULO'),1.5)
            visible=self.scalar(narrow,ground if self.k>=10 else door,'MAXIMUM')
            pane=self.mul(pane,visible)
            outer=self.mul(outer,visible)
            base=self.tint(base,self.add(.997,self.mul(-.385,self.less(floor,2.))))
        trim=self.mix(colours_linear('373f41'),colours_linear('a29f99'),self.greater(seed,.49))
        if k in (6,8):trim=colours_linear('dce0e1')
        glass=self.mix(colours_linear('303d40'),colours_linear('63797e'),home)
        self.colour=self.mix(self.mix(base,trim,outer),glass,pane)
        self.rough=self.add(.804,self.mul(-.676,pane))
        self.metal=self.mul(.481,pane)
        self.spec=self.add(.185,self.mul(.345,pane))
        self.normal=self.bump(self.add(self.mul(outer,.23),self.mul(pane,-.466)),.014,.464)
        lamp=self.mix(colours_linear('ffb577'),colours_linear('e6e2c6'),self.greater(slot,.72))
        self.glow=lamp
        self.power=self.mul(self.mul(self.add(.326,self.mul(.365,slot)),self.mul(pane,self.less(deck,.915))),self.norm(self.add(home,self.mul(.326,self.clock())),13.7,-14.06))
    def leaf(self):
        self.colour=self.tint(self.colour,self.instance_tint(),.91)
        if self.k>0:
            im=self.texture('leaves')
            self.alpha=self.greater(im.outputs[1],.461)
            self.colour=self.tint(self.colour,self.mix(im.outputs[0],(.82,.89,.71,1.),.29))
        self.rough=.929;self.spec=.115
        self.glow=self.colour;self.power=.103
        tr=self.create('BsdfTranslucent')
        self.set(tr,'Color',self.colour)
        self.set(tr,'Weight',.65 if 'Weight' in tr.inputs else None)
        mix=self.create('MixShader')
        self.set(mix,0,self.mul(.211,self.alpha) if self.alpha is not None else .226)
        self.set(mix,1,self.bsdf.outputs[0]);self.set(mix,2,tr.outputs[0])
        self.set(self.out,0,mix.outputs[0])
    def graphic(self):
        img=self.texture('lettering' if self.layer==3 else 'posters')
        graphic=img.outputs[0]
        if self.layer==3 and (ASSETS/'facade_type.png').exists():
            # New street façades use the second control field as a mask.
            stamp=self.texture('facade_type').outputs[0]
            use_stamp=self.greater(self.detail,.5)
            self.alpha=self.mix((1.,1.,1.,1.),stamp,use_stamp)
            graphic=self.mix(graphic,(1.,1.,1.,1.),use_stamp)
        self.colour=self.tint(self.colour,graphic)
        self.glow=self.colour
        bright=self.norm(self.colour,2.09,-.18)
        self.power=self.mul(self.mode,self.add(.058,self.mul(self.clock(),self.add(.416,bright))))
        self.rough=.615;self.spec=.248
    def water(self):
        self.colour=colours_linear('306765')
        self.rough=.117;self.spec=.512
        self.set(self.bsdf,'IOR',1.333)
        self.set(self.bsdf,'Transmission Weight',.468)
        self.set(self.bsdf,'Coat Weight',.26)
        swirl=self.vec(self.global_xyz(),(1.53,4.72,1.))
        self.normal=self.bump(self.noise(swirl,1.61,3,.418),.093,.53)
    def glass(self):
        self.rough=.097;self.spec=.59
        self.alpha=.34
        self.set(self.bsdf,'IOR',1.51)
        self.set(self.bsdf,'Transmission Weight',.23)
        self.metal=.177
        self.set(self.bsdf,'Coat Weight',.466)

def material_library():
    mats={}
    for layer,total in enumerate([len(PALETTE),len(SURF),20,1,1,2,1,1]):
        for k in range(total):
            mats[(layer,k)]=Surface(layer,k).mat
    return mats

def weather():
    world=bpy.data.worlds.new('YC 天空 · 双时段')
    world.use_nodes=True
    world.use_fake_user=True
    g=Graph(world.node_tree)
    bg=g.create('Background');out=g.create('OutputWorld')
    coords=g.create('TexCoord').outputs['Generated']
    skies=[]
    for fi,angle in [('day',0.),('dusk',-.29258*math.tau)]:
        n=g.create('TexEnvironment',fi)
        n.image=image_source(ASSETS/'pbr'/(fi+'.hdr'))
        rot=g.create('VectorRotate')
        rot.rotation_type='Z_AXIS'
        g.set(rot,'Angle',angle+math.tau*.26029)
        g.set(rot,'Vector',g.vec(coords,(-1.,1.,1.)))
        g.set(n,'Vector',rot.outputs[0])
        skies.append(n.outputs['Color'])
    exposure=g.create('LightPath').outputs['Is Camera Ray']
    day=g.mix(g.tint(skies[0],(.76,.87,1.,1.)),g.tint(skies[1],(.122,.116,.152,1.)),g.clock())
    tint=g.mix((.28,.365,.434,1.),(.095,.143,.244,1.),g.clock())
    ambient=g.mix(tint,day,.29)
    # Use the compositor's limiting colours near the geometric horizon,
    # with a soft blend to the photographed clouds overhead.
    sep=g.create('SeparateXYZ');g.set(sep,0,coords)
    elevation=g.norm(sep.outputs[2],6.88,-.126)
    horizon=g.mix((.35135,.4278,.51815,1.),(.06255,.08340,.1444,1.),g.clock())
    sky=g.mix(horizon,day,elevation)
    output=g.mix(ambient,sky,exposure)
    g.set(bg,'Color',output)
    g.set(bg,'Strength',g.add(.971,g.mul(.324,exposure)))
    g.set(out,0,bg.outputs[0])
    layout(g.nt,out)
    return world
def write_light(scene,col,origin,local_lamps=(),ranges=90.):
    sun_data=bpy.data.lights.new('日照 · 西南倾斜','SUN')
    sun=bpy.data.objects.new('01 · 太阳',sun_data);col.objects.link(sun)
    sun.location=(0,0,49)
    sun_data.angle=.025
    for frame,direction,energy,colour in [(1,(.42,-.51,.76),3.17,'fff1dd'),(121,(-.84,-.36,.125),.419,'ffb27b')]:
        sun.rotation_euler=Vector(direction).to_track_quat('Z','Y').to_euler()
        sun_data.energy=energy;sun_data.color=colours_linear(colour)[:3]
        sun.keyframe_insert(data_path='rotation_euler',frame=frame)
        sun_data.keyframe_insert(data_path='color',frame=frame)
        sun_data.keyframe_insert(data_path='energy',frame=frame)
    for j,light in enumerate(local_lamps):
        x,z,y,k=light;k=int(k)
        d=bpy.data.lights.new('入口与路灯','POINT')
        obj=bpy.data.objects.new(f'02 · 灯光 {j+1:03}',d)
        col.objects.link(obj)
        d.color=colours_linear(['ffe6b6','ffcd8b','ffb068','ffd69b','ffc27b','fde9cb'][k])[:3]
        d.shadow_soft_size=[.49,.291,.193,.216,.249,.347][k]
        d.use_custom_distance=True
        d.cutoff_distance=[16.,9.15,7.19,6.38,8.84,10.6][k]
        d.energy=9.75 if k==4 and y>1.42 else .0;d.keyframe_insert(data_path='energy',frame=1)
        d.energy=[170.,78.,62.,61.,47. if y>1.42 else 79.,132.][k];d.keyframe_insert(data_path='energy',frame=121)
        obj.location=to_local((x,y,z),origin)
    scene.frame_start=1;scene.frame_end=121
    scene.frame_set(1)
def point_group(name,asset):
    """Shared editable scattering graph. Select the input points in edit mode
    to move individual modules without expanding a street into thousands of draws."""
    group=bpy.data.node_groups.new('排布 '+name,'GeometryNodeTree')
    group.use_fake_user=True
    group.is_modifier=True
    group.interface.new_socket(name='点位',in_out='INPUT',socket_type='NodeSocketGeometry')
    group.interface.new_socket(name='实景',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    main=group.nodes.new('NodeGroupInput');main.location=(-690.,171.)
    out=group.nodes.new('NodeGroupOutput');out.location=(286.,118.)
    n=group.nodes.new('GeometryNodeInstanceOnPoints');n.location=(18.,147.)
    group.links.new(main.outputs[0],n.inputs['Points'])
    src=group.nodes.new('GeometryNodeObjectInfo');src.location=(-364.,75.)
    src.inputs['Object'].default_value=asset
    src.inputs['As Instance'].default_value=True
    src.transform_space='ORIGINAL'
    group.links.new(src.outputs['Geometry'],n.inputs['Instance'])
    for i,(n0,socket) in enumerate([('方向','Rotation'),('尺度','Scale')]):
        attr=group.nodes.new('GeometryNodeInputNamedAttribute')
        attr.data_type='FLOAT_VECTOR'
        attr.location=(-350.,-204.-184*i)
        attr.inputs[0].default_value=n0
        group.links.new(attr.outputs[0],n.inputs[socket])
    group.links.new(n.outputs[0],out.inputs[0])
    return group

