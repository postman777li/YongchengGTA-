"""Small foliage meshes for the city. Blender background script, metres.
Jacaranda leaf shapes are UV islands measured on the corresponding CC0 model.
The bark and foliage images are reused in-place from the local asset library.
"""
from pathlib import Path
import sys,json,random
from math import sin,cos,pi,sqrt
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
import bpy
from mathutils import Vector
import yard as y

bpy.ops.wm.read_factory_settings(use_empty=True)
rng=random.Random(300117)
u=rng.uniform
UP=Vector((0,0,1))
def vec(x,y,z):return Vector((x,y,z))
def angle(a):return vec(cos(a),sin(a),0)
def unit(q):return q.normalized() if q.length_squared>1.e-12 else UP.copy()
def unit_tangent(a):return unit(a.cross(UP if abs(a.z)<.95 else vec(1,0,0)))

y.mat('FloraWood',[4.317,6.151,8.891],.855,0,y.H/'jacaranda_tree_trunk_diff_2k.jpg')
y.mat('FloraSprigs',[.804,.996,1.121],.758,0,y.H/'jacaranda_tree_leaves_diff_2k.jpg',
      y.H/'jacaranda_tree_leaves_nor_gl_2k.jpg',y.H/'jacaranda_tree_leaves_alpha_2k.jpg',leaf=True)

class Mesh:
    def __init__(self):
        self.v=[];self.n=[];self.uv=[];self.col=[];self.faces=[];self.slot=[]
    def add(self,p,n,uv,col,f,key):
        m=len(self.v)
        self.v.extend(p);self.n.extend(n);self.uv.extend(uv);self.col.extend(col)
        for tri in f:
            ids=tuple(m+i for i in tri)
            self.faces.append(ids)
            self.slot.append(key)
    def save(self,kind,width,depth,h,cull):
        name='SM_Flora_'+kind
        v=np.array(self.v,dtype='f')
        n=np.array(self.n,dtype='f')
        # Match the geometric envelope of the original city's plant library.
        scale=np.array([width,depth,h])/np.array([np.ptp(v[:,0]),np.ptp(v[:,1]),v[:,2].max()])
        v*=scale
        n/=scale
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-7)
        tri=np.asarray(self.faces,'i')
        a,b,c=v[tri].transpose(1,0,2)
        valid=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-8
        tri=tri[valid]
        assert len(tri) and np.isfinite(v).all() and np.isfinite(n).all()
        rot=[1.,-1.,1.]
        me=bpy.data.meshes.new(name)
        me.from_pydata((v[:,[1,0,2]]*rot).tolist(),[],tri.tolist())
        me.update()
        ob=bpy.data.objects.new(name,me)
        bpy.context.scene.collection.objects.link(ob)
        keys=list(dict.fromkeys(self.slot))
        for k in keys:me.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
        me.polygons.foreach_set('material_index',np.asarray([keys.index(x) for x in self.slot],'i')[valid])
        me.polygons.foreach_set('use_smooth',np.ones(len(tri),dtype='?'))
        uv=me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',np.ascontiguousarray(np.array(self.uv,'f')[tri]).ravel())
        color=me.color_attributes.new(name='Shade',domain='POINT',type='BYTE_COLOR')
        color.data.foreach_set('color',np.ascontiguousarray(self.col,'f').ravel())
        me.normals_split_custom_set_from_vertices(np.ascontiguousarray(n[:,[1,0,2]]*rot,'f'))
        y.save(ob,name,False,False,keys)
        y.models[name].update(triangles=len(tri),cull_m=cull)
    def branch(self,centres,radii,sides=5,trunk=False):
        # Shared rings preserve transverse profiles along crooked branches.
        verts=[];ns=[];uv=[];tints=[];faces=[]
        span=0.
        phase=u(0.,pi)
        tint=u(.86,1.)
        for i,p in enumerate(centres):
            tangent=unit(centres[min(i+1,len(centres)-1)]-centres[max(i-1,0)])
            if i:
                span+=(p-centres[i-1]).length
                ex=unit(ex-tangent*ex.dot(tangent))
            else:ex=unit_tangent(tangent)
            ey=unit(tangent.cross(ex))
            for j in range(sides+1):
                a=j*2*pi/sides+phase
                radial=ex*cos(a)+ey*sin(a)
                r=radii[i]*(1.+(.084 if trunk else .04)*sin(5*a+.7*i))
                verts.append(tuple(p+radial*r))
                ns.append(tuple(unit(radial+tangent*.034)))
                uv.append((.083+.78*j/sides,.052+span*.489))
                wash=trunk and -.012<p.z<1.092
                rgb=(.936,.961,.98) if wash else (.341,.276,.218)
                tints.append((*[k*tint*(.922+.064*cos(4*a)) for k in rgb],1.))
                if i and j:
                    q=i*(sides+1)+j
                    faces.extend([(q-sides-2,q-sides-1,q),(q-sides-2,q,q-1)])
        self.add(verts,ns,uv,tints,faces,'FloraWood')
    def leaf(self,base,direction,length,side_angle,centre,tint,slender=1.,lean=.0):
        # Two complementary sprig silhouettes are packed head-to-tail in the
        # atlas. Stay inside their UV contours so neighbouring leaves cannot
        # appear as detached rectangular fragments at oblique view angles.
        if rng.random()<.57:
            uv=[(.1638,.7784),(.4464,.5741),(.892,.5101),(.9975,.6692),(.9491,.9663),(.5883,.9935)]
            stem=.1638;middle=.7784;span=.8337
        else:
            uv=[(.9986,.2055),(.8107,.3893),(.5264,.4192),(.2605,.3311),(.2255,.1124),(.5893,.0028)]
            stem=.9986;middle=.2055;span=-.7702
        e=unit(direction)
        f=unit_tangent(e)
        f=unit(f*cos(side_angle)+e.cross(f)*sin(side_angle))
        g=unit(e.cross(f))
        verts=[];normals=[];shades=[]
        for x,z in uv:
            a=(x-stem)/span
            b=(z-middle)*slender/abs(span)
            p=base+length*(e*a+f*b-UP*(a*a*lean)+g*(.068*sin(pi*a)-.303*b*b))
            verts.append(tuple(p))
            outward=unit(p-centre)
            normals.append(tuple(unit(outward*.79+UP*.552+g*.116)))
            r=(.634+.364*min(1.,a*1.25))*tint
            shades.append((.887*r,.966*r,r,1.))
        # Match front-face orientation to the interpolated normals. The
        # masked leaf material lights both surfaces of each curved sprig.
        p,q,r=map(Vector,verts[:3])
        flip=(q-p).cross(r-p).dot(Vector(normals[1]))<0.
        faces=[(0,j,j+1) for j in range(1,5)]
        self.add(verts,normals,uv,shades,[f[::-1] if flip else f for f in faces],'FloraSprigs')

def specimen(kind,index):
    tall=kind=='Poplar'
    arch=kind=='Willow'
    tree=Mesh()
    height=11.73 if tall else 7.43 if arch else 8.53
    width=4.76 if tall else 7.21
    lean=vec(u(-.41,.41),u(-.32,.32),0)
    if arch:lean+=vec(.38,-.03,0)
    def axis(z):
        return z*UP+lean*(z/height)+vec(.089*sin(z*.78),.06*sin(z*.927),0)
    centre=axis(height*(.594 if tall else .662))
    nodes=[-.13,.024,.174,.518,1.088,1.105,1.918,2.61,height*.469,height*.623,height*.824]
    tree.branch([axis(z) for z in nodes],
                [.322,.317,.248,.209,.189,.189,.174,.154,.119,.085,.029],8,True)
    for j in range(4):
        d=angle(j*1.571+u(-.167,.167))
        tree.branch([axis(.26)+d*.107,d*u(.445,.768)-UP*.049],[.116,.037],4)
    arms=11 if tall else 9
    for i in range(arms):
        frac=i/(arms-1)
        a=i*2.39996+.4*index+u(-.265,.265)
        out=angle(a)
        cross=angle(a+pi*.5)
        start=axis(2.09+frac*(height*(.79 if tall else .57)-2.09))
        r=(1.03 if tall else 1.984)*(1.-frac**3*.626)*u(.843,1.075)
        top=(4.167+frac*5.95) if tall else (3.74+frac*2.58) if arch else (3.72+frac*3.424)
        end=axis(top)+r*out+u(-.302,.302)*cross
        elbow=start.lerp(end,.468)+u(-.234,.191)*cross+UP*(.542 if arch else -.169)
        tree.branch([start,elbow,end],[.118-.056*frac,.083-.03*frac,.027],5)
        for s in (-1,0,1):
            stretch=out*u(.33,.719)+s*cross*u(.421,.756)
            if tall:stretch*=.74
            tip=end+stretch+UP*(u(-.371,.154) if arch else u(.117,.597))
            tree.branch([elbow.lerp(end,.747),tip],[.044,.009],3)
            shade=u(.689,.968)*(.868+frac*.131)
            for j in range(6 if not tall else 5):
                ray=angle(a+s*.79+j*2.396+u(-.333,.333))
                base=end.lerp(tip,u(.234,1.128))
                if arch:
                    direction=ray*.47+out*.34+UP*(u(-1.,-.373) if j<4 else u(.116,.68))
                else:
                    direction=ray*.921+out*.263+UP*u(-.449,1.19 if tall else .964)
                length=u(1.26,1.987) if not tall else u(1.163,1.841)
                if arch and j<4:length*=1.314
                tree.leaf(base,direction,length,u(-1.39,1.48),centre,
                          min(.998,shade*u(.874,1.119)),.808 if arch else 1.132,.218 if arch else .121)
    for i in range(14):
        q=angle(i*2.4)
        tree.leaf(axis(height*.817)+.265*q,q*.714+UP*u(.192,.932),
                  u(1.2,1.962),u(-1.52,1.44),centre,u(.798,.99),1.2,.097)
    tree.save(kind,width,width*.945,height,515 if tall else 451)

def undergrowth(kind):
    shrub=Mesh()
    hedge=kind=='Hedge'
    blossom=kind=='Bloom'
    centre=vec(0,0,.118 if blossom else .393)
    n=28 if hedge else 18 if blossom else 26
    for i in range(n):
        d=angle(i*2.39986)
        h=u(-.115,.126) if not blossom else u(-.089,.005)
        v=vec(u(-.876,.876),u(-.179,.162),h) if hedge else d*u(.017,.264)+UP*h
        ray=d+UP*u(.466,2.14)
        shrub.leaf(v,ray,u(.46,.809) if not blossom else u(.26,.488),
                   u(-1.24,1.272),centre,u(.528,.831),1.429,.239)
    if blossom:
        for i in range(7):
            d=angle(i*2.393)
            axis=d*u(.14,.397)+UP*u(.206,.352)
            x=unit(UP.cross(d))
            z=unit(UP+d*.813)
            b=unit(z.cross(x))
            size=u(.073,.116)
            q=[axis+size*(s*x+t*b)+UP*.009 for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
            uv=[(.016,.016),(.347,.016),(.347,.347),(.016,.347),(.18,.179)]
            shrub.add([tuple(p) for p in [*q,axis]],[tuple(z)]*5,uv,
                      [(.938,.907,.759,1.)]*5,[(j,(j+1)%4,4) for j in range(4)],'Flower')
    if hedge:shrub.save(kind,2.56,1.151,.791,138)
    elif blossom:shrub.save(kind,1.483,.849,.432,79)
    else:shrub.save(kind,1.297,1.227,1.039,123)

if __name__=='__main__':
    for i,k in enumerate(('Plane','Poplar','Willow')):specimen(k,i)
    for k in ('Shrub','Hedge','Bloom'):undergrowth(k)
    mats=sorted({s for item in y.models.values() for s in item['slots']})
    data=dict(models=y.models,mats={k:y.mats[k] for k in mats},instances=[])
    (y.A/'flora.json').write_text(json.dumps(data,ensure_ascii=False,allow_nan=False),'utf8')
    print('FLORA',len(y.models),[(k,b['triangles']) for k,b in y.models.items()])
