"""Street and park planting, in real metres. Boughs are orthographic
renders of nursery.py meshes; the trunks are irregular continuous tubes.
One draw per material for each batch of the same street tree.
"""
from mesh import *

def twig(b,foot,vector,width,face,col,slot,mode=2.,curve=0.):
    # Root of the branch is at the bottom centre of its atlas cell.
    axis=unit(vector); side=unit(cross(axis,face))
    if dot(side,side)<.2:side=unit(cross(axis,(0.,0.,1.)))
    tip=add(foot,vector)
    light=unit(add(scale(unit(cross(side,axis)),.54),add((0,.9,0),scale(axis,.56))))
    def corners(t):
        center=mix(foot,tip,t)
        if curve:center=add(center,(0.,curve*sin(pi*t),0.))
        return (add(center,scale(side,-.5*width)),add(center,scale(side,.5*width)))
    left,right=corners(0.)
    x=(slot%3+.004)/3
    y=(slot//3+.004)/3
    old_t=0.
    for f in ([.52,1.] if curve else [1.]):
        end,top=corners(f)
        uv=quad_uv(.992/3,(f-old_t)*.992/3,x,y+(1.-f)*.992/3)
        tint0=tint(col,.735+.284*old_t)
        tint1=tint(col,.798+.273*f)
        b.quad(left,right,top,end,light,col,(float(mode),float(slot)),uv,(tint0,tint0,tint1,tint1))
        left,right=end,top
        old_t=f

def stem(b,nodes,radii,bark,rng,sides,colourwash=False):
    ax=unit(vec(nodes[0],nodes[-1]))
    n=unit(cross(ax,(1,0,0) if abs(ax[0])<.75 else (0,0,1)))
    q=unit(cross(n,ax))
    circles=[]
    # Preserve some of the same vertical furrows along the entire branch.
    lobes=[rng.uniform(.86,1.124) for j in range(sides)]
    index=len(b.v)//3
    travel=0.
    for k,(p,r) in enumerate(zip(nodes,radii)):
        if k:travel+=sqrt(sum(i*i for i in vec(p,nodes[k-1])))
        for j in range(sides+1):
            u=j/sides; phi=TAU*u+k*.048
            nn=unit(add(scale(n,cos(phi)),scale(q,sin(phi))))
            radius=r*lobes[j%sides]
            co=tint(bark,(.79+.16*lobes[j%sides])*(.78 if k==0 else 1.))
            pt=add(p,scale(nn,radius))
            b.vert(pt,nn,(u*max(.21,radii[0]*3.8),-travel*.556),(5.,2. if colourwash else 1.),co)
            if j>0 and k>0:
                i=index+k*(sides+1)+j
                # q is cross(n, axis), so the cross product of the increasing
                # angle and increasing height points inward, as Godot needs.
                b.ix.extend((i-sides-2,i-sides-1,i,i-sides-2,i,i-1))
    b.tri(nodes[-1],tuple(b.v[-3:]),tuple(b.v[-6:-3]),ax,bark,(5.,1.))
def ring(a,r,y):return (sin(a)*r,y,cos(a)*r)
def tree(c,kind,k):
    r=random.Random(11181+k*1229+stable_seed(kind))
    thin=kind=='poplar';weeping=kind=='willow'
    h=r.uniform(9.65,11.69) if thin else (7.37 if weeping else (7.65,8.51,8.08)[k])
    bark=r.choice(('968575','a49076','837463','978b7a','897b6c'))
    radius=.152 if thin else (.228 if weeping else .177+r.random()*.041)
    phase=r.uniform(-pi,pi)
    lean=ring(phase,r.uniform(.079,.33),.0)
    base_height=r.uniform(2.30,2.78)
    s=c[0]; b=c[5]
    trunk=[(0.,-.215,0.),(.0,.052,.0),(.0,.328,.008),add((0.,1.27,.0),scale(lean,.17)),add((0.,base_height*.83,0.),scale(lean,.36)),add((0.,base_height,0.),scale(lean,.57))]
    top=trunk[-1]
    if thin:trunk.extend([add((0.,h*f,0.),scale(lean,f*1.94)) for f in (.51,.71,.91)])
    shell=[1.64,1.41,1.057,1.,.862,.784]+([.65,.47,.17] if thin else [])
    stem(s,trunk,[radius*i for i in shell],bark,r,11,not weeping)
    # Root flare is deliberately restricted to the interior of the tree grate.
    for j in range(5):
        a=j*TAU/5+phase
        s.beam(ring(a,.142,.203),ring(a,r.uniform(.32,.46),-.043),.061,bark,(5.,2.),5,.012,False,True)
    count=12 if thin else (8 if weeping else 9)
    for j in range(count):
        a=phase+j*2.39996+r.uniform(-.265,.265)
        t=(j+.5)/count
        if thin:
            join=add((0.,base_height+(h-base_height)*t*.792,0.),scale(lean,.54+1.14*t))
            width=r.uniform(.96,1.41)*(1.-t*.456)
            cap=join[1]+r.uniform(1.12,1.88)
        else:
            join=add(top,(.0,r.uniform(-.31,.19),0.))
            width=r.uniform(1.65,2.62)*(1.09-t*.56)
            cap=h*(.517+t*.398)+r.uniform(-.232,.189)
        tip=add(ring(a,width,cap),lean)
        knee=add(mix(join,tip,.37),ring(a+.75,r.uniform(-.12,.21),r.uniform(-.12,.247)))
        wrist=add(mix(knee,tip,.61),ring(a+.98,r.uniform(-.21,.21),-.103))
        w=(.069 if thin else .104)*r.uniform(.76,1.1)
        stem(s,[join,knee,wrist,tip],[w,.762*w,.469*w,.132*w],bark,r,5)
        # Foliage is built in separate fans. Tilt the leaf normals outwards so
        # each fan has a light face, a dark side and shade within the crown.
        shade=r.choice(('edf3df','e2e8ce','f7eed1','e0e5d3','e4eacc','def0e2'))
        for arm in range(4):
            fork=a+(-1 if arm%2 else 1)*r.uniform(.61,1.57)
            if arm==0:
                source=wrist;end=tip
            else:
                source=mix(knee,wrist,r.uniform(.0,1.))
                end=add(source,ring(fork,r.uniform(.41,.822) if thin else r.uniform(.669,1.23),r.uniform(.41,1.07)))
                mid=add(mix(source,end,.66),ring(fork+.73,.147,-.112))
                s.beam(source,mid,.024,bark,(5.,1.),5,.016,False,True)
                s.beam(mid,end,.018,bark,(5.,1.),4,.004,False,True)
            k0=r.uniform(.805,1.195)*(.778 if thin else 1.)
            for twig_id in range(7 if not thin else 5):
                depth=r.uniform(.49,1.057)
                phi=fork+2.397*twig_id+r.uniform(-.32,.32)
                origin=mix(source,end,depth)
                axis=unit(ring(phi,1.,r.uniform(-.5,1.08) if not thin else r.uniform(.59,2.93)))
                size=r.uniform(1.08,1.76)*k0
                along=scale(axis,size)
                face=ring(phi+r.uniform(-.51,.63),.78,r.uniform(.24,1.22))
                color=tint(shade,(.77+.175*t+.079*depth)*r.uniform(.901,1.12))
                slot=r.choice([0,1,2,3,1,0])
                twig(b,origin,along,size*r.uniform(.725,1.131),face,color,slot,2.,size*.10 if twig_id%2==1 else .0)
            if not weeping:
                for m in range(2):
                    az=fork+r.uniform(-1.39,1.39)
                    origin=add(end,ring(az,r.uniform(.29,.82),r.uniform(.0,.26)))
                    twig(b,origin,ring(az,.58,r.uniform(-.44,.62)),.57,ring(az+.39,.71,.76),tint(shade,r.uniform(.83,.975)),8,3.)
            if weeping and arm<3:
                for f in range(6):
                    theta=f*.992+fork
                    origin=add(end,ring(theta,r.uniform(.23,.964),.337))
                    twig(b,origin,ring(theta,.247,-r.uniform(2.4,4.417)),1.15,ring(theta,1.,.0),tint(shade,.94),4,2.,.21)
def far(b,kind,mode=4.):
    high=kind=='poplar'
    for j in range(3):
        for i in range(3):
            a=TAU/3*i+.872*j
            v=ring(a,(.821 if high else 1.53)*(.96-.235*j),4.19 if high else 2.69)
            base=ring(a,(.28 if high else .5),2.63+j*(1.58 if high else 1.18))
            twig(b,base,v,3.117 if high else 4.6,ring(a,1.,0.),('acb59f','bbc4af','c8ccb2')[j],3,mode)
def flower_bed(c,key,rng):
    b=c[5]
    flower=key=='flowers'
    for j in range(28 if not flower else 19):
        phi=TAU*rng.random()
        origin=(rng.uniform(-.78,.78) if not flower else rng.uniform(-.62,.62),-.031,rng.uniform(-.72,.72) if not flower else rng.uniform(-.36,.36))
        h=rng.uniform(.237,.431) if not flower else rng.uniform(.332,.541)
        twig(b,origin,ring(phi,.107,h),h*1.32,ring(phi,1.,.17),'f5f1e5',6 if flower else 5,5.)
def hedge(c,key,r):
    b=c[5];is_long=key=='hedge';pot=key=='planter'
    radius=(1.97 if is_long else (1.02 if not pot else 1.16))
    width=(.82 if not pot else .54)
    if pot:
        c[0].box((.0,.274,.0),1.26,.487,.66,'827468',(6.,10.))
        c[0].box((.0,.52,.0),1.31,.083,.71,'575852')
        c[0].box((.0,.565,.0),1.18,.048,.618,'433c29')
    if is_long:c[0].box((.0,.33,.0),1.97,.384,.56,'34412a',(0.,0.),bottom=False)
    for j in range(32 if is_long else 23):
        a=j*2.3999
        off=r.uniform(.36,.94)
        y=.48 if pot else .012
        if key=='bedgreen':y=-.177
        x=r.uniform(-.48,.48)*radius if is_long else radius*.34*off*sin(a)
        z=width*.366*off*cos(a)
        h=r.uniform(.62,.78) if is_long else r.uniform(.813,1.243)-.345*off
        if pot:h*=.713
        twig(b,(x,y,z),ring(a,.18,h),h*1.09,ring(a,1.,.36),r.choice(['c7d4bf','bcbf87','d5d3b2','b4bcac']),r.choice([0,3,7,7]),5.)
def assets(bake):
    rng=random.Random(80128)
    for name in ('plane','poplar','willow'):
        far(bake.key('far_'+name)[5],name)
        count=3 if name=='plane' else 2 if name=='poplar' else 1
        for i in range(count):
            tree(bake.key(name+(str(i) if count!=1 else '')),name,i)
    c=bake.key('far_tree')
    c[0].pole(.0,.0,-.21,5.38,.141,'887961',(5.,1.),6,.081)
    far(c[5],'plane',2.)
    for name in ('hedge','shrub','bedgreen','planter'):hedge(bake.key(name),name,rng)
    for name in ('flowers','groundcover'):flower_bed(bake.key(name),name,rng)
    c=bake.key('treewell');m=c[0]
    for side in (-1,1):
        m.box((0.,.031,.568*side),1.25,.068,.12,'939286')
        m.box((.568*side,.031,0.),.12,.068,1.06,'86877e')
    m.box((.0,.011,.0),1.12,.029,1.12,'584a37')
    for j in range(14):
        a=j*2.397
        pt=ring(a,rng.uniform(.304,.501),.019)
        twig(c[5],pt,ring(a,.04,rng.uniform(.068,.16)),.177,ring(a,.8,.4),'cab994',5,5.)

