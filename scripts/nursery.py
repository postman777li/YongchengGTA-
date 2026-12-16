"""Build nine pieces of planting stock in 3D for the near trees.

The orthographic render (nursery.gd) turns assembled branches into light,
wind-deformable boughs. Only the leaf and petal surfaces use CC0 scans.
No photographic sky, horizontal backdrop or billboard of a whole tree.
"""
from mesh import *
OUT=ROOT/'work/v3'
# UV regions on Poly Haven Shrub 03, Shrub 02 and Gazania atlases.
HEART=[(.031,.025,.285,.304),(.310,.097,.535,.367),(.019,.302,.317,.647),(.466,.586,.759,.946),(.46,.36,.601,.598)]
WILLOW=[(.213,.254,.323,.887),(.41,.293,.54,.897),(.671,.0,.804,.44),(.803,.0,.967,.373)]
GRASS=[(.043,.622,.224,.999),(.242,.612,.428,.999),(.44,.6,.648,.999),(.676,.579,.902,.994)]
def patch(b,base,end,width,lean,tag,uv,col,r,fold=.18):
    delta=vec(base,end)
    length=sqrt(dot(delta,delta))
    side=unit((delta[1],-delta[0],lean*length))
    a,b0,c,d=uv
    # Central crease and two flanks have independent normals.
    for j in [-1,1]:
        ridge=add(scale(side,j*width*.5),(0,0,-fold*width))
        normal=unit(cross(ridge,delta))
        if normal[2]<0:normal=scale(normal,-1.)
        shade=.93+normal[0]*.15+normal[1]*.19+normal[2]*.12
        color=tint(col,shade)
        ramp=(tint(color,.73),tint(color,.79),tint(color,1.11),tint(color,1.))
        b.quad(base,add(base,ridge),add(end,ridge),end,normal,color,(tag,0.),quad_uv((c-a)*.5*j,d-b0,(c+a)*.5,b0),ramp)
def leaf(b,p,angle,size,r,shape=0):
    z=r.uniform(-.45,.45)
    length=size*r.uniform(.76,1.32)
    side=r.uniform(-.98,.98)
    green=r.choice(('99c984','a6c475','719e64','7eb95d','accf76','679851','8eac71'))
    green=tint(green,r.uniform(.76,1.04)*(.93+p[2]))
    if shape==0:
        uv=r.choice(HEART)
        width=length*r.uniform(.52,.93)
    else:
        uv=r.choice(WILLOW[:2])
        width=length*r.uniform(.135,.267)
    v=(sin(angle),cos(angle),z)
    end=add(p,scale(v,length))
    patch(b,p,end,width,side,1+shape,uv,green,r,r.uniform(.08,.3))
def bough(b,p,a,length,width,r,depth,kind):
    weep=kind==4
    segs=6 if depth==0 else 5
    start=p
    curve=r.uniform(-.32,.32)
    for j in range(segs):
        t=(j+1)/segs
        a1=a+curve*t+r.uniform(-.138,.138)
        nextp=add(p,scale((sin(a1),cos(a1),r.uniform(-.24,.24)),length/segs))
        b.beam(p,nextp,width*(1.-.75*j/segs),'79664a',(0.,0.),4,width*(1.-.77*t))
        if depth==0:
            if j>0 or kind==3:
                for s in [-1,1]:
                    side=a1+s*r.uniform(.55,1.24)*(1.-.19*t)
                    ratio=(.71-.38*t)*r.uniform(.83,1.19)
                    if weep:ratio*=.57
                    bough(b,mix(p,nextp,r.uniform(.12,.95)),side,length*ratio,width*.46,r,1,kind)
        elif depth==1:
            if j>0 or not weep:
                s=(-1)**j
                for sign in ([s,-s] if kind in (0,1,3) else [s]):
                    z=a1+sign*r.uniform(.49,1.13)
                    if weep:z*=.55
                    stem=mix(p,nextp,r.uniform(.1,.98))
                    tip=add(stem,scale((sin(z),cos(z),r.uniform(-.31,.28)),r.uniform(.049,.13) if not weep else .072))
                    b.beam(stem,tip,.0026,'826c46',(0.,0.),3,.00091)
                    pairs=4 if kind in (0,1,3) else 3
                    for k in range(pairs):
                        start=mix(stem,tip,.19+.77*(k+1)/pairs)
                        leaf(b,start,z+(-1)**k*r.uniform(.43,1.36),r.uniform(.061,.106) if not weep else r.uniform(.118,.197),r,1 if weep else 0)
                    leaf(b,tip,z,.098 if not weep else .156,r,1 if weep else 0)
        p=nextp
def grass(b,p,r,count,flowers=False):
    for i in range(count):
        x=r.uniform(-.39,.39)
        start=add(p,(x,r.uniform(-.01,.045),r.uniform(-.19,.19)))
        h=r.uniform(.22,.64)*(.89+.163*sin(16.*x))
        if flowers and r.random()<.21:
            q=add(start,(r.uniform(-.082,.08),h+.18,.0))
            b.beam(start,q,.004,'588637',(0.,0.),3,.002)
            v=r.uniform(.07,.183)
            col=r.choice(['f3cc73','faffc3','d4934d','fac469','f9a57b'])
            patch(b,add(q,(0,-v*.5,.0)),add(q,(.04,v*.5,.0)),v,.31,4,(.019,.662,.34,.986),col,r)
        else:
            end=add(start,(r.uniform(-.18,.18),h,.0))
            col=r.choice(('819245','92a850','597635','729e63','97a24b'))
            patch(b,start,end,h*.57,.23,3,r.choice(GRASS),tint(col,r.uniform(.68,1.08)),r)
def cluster(b,i,r):
    if i<5:
        root=(.0,.026,.0)
        if i==3:
            for a in (-.54,.0,.52):
                bough(b,root,a,.63,.009,r,0,i)
        else:bough(b,root,r.uniform(-.1,.1),.794,.010,r,0,i)
    elif i in (5,6):grass(b,(0,.024,0.),r,106,i==6)
    elif i==7:
        for j in range(30):
            base=(r.uniform(-.195,.195),r.uniform(.035,.38),r.uniform(-.08,.08))
            stem=add(base,(r.uniform(-.125,.125),r.uniform(.189,.437),.0))
            b.beam(base,stem,.004,'796040',(0.,0.),4,.0012)
            for k in range(7):leaf(b,mix(base,stem,k/6),(-1)**k*r.uniform(.6,1.49),.105,r)
    else:
        # small inner twig used on the outside of the sunlit crown
        p=(0.,.02,.0)
        q=(.0,.77,.03)
        b.beam(p,q,.014,'675936',(0.,0.),4,.0034)
        for j in range(12):
            v=mix(p,q,(j+1)/12)
            leaf(b,v,r.uniform(.66,1.45)*(-1)**j,r.uniform(.18,.307),r)
    vertices=np.frombuffer(b.v,dtype='f').reshape(-1,3)
    lo=vertices.min(0);hi=vertices.max(0)
    vertices[:,0]*=.484/max(abs(lo[0]),abs(hi[0]))
    vertices[:,1]=(vertices[:,1]-lo[1])*.96/(hi[1]-lo[1])+.02
    vertices+=np.array([i%3+.5,2-i//3,0])
def make():
    OUT.mkdir(parents=True,exist_ok=True)
    arc=Archive(OUT/'nursery.yc')
    for i in range(9):
        cell=Cell()
        cluster(cell[0],i,random.Random(22549+i))
        arc.store(str(i),cell.serialize())
    arc.finish()
if __name__=='__main__':make()

