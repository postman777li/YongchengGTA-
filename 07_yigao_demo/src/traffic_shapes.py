"""Small vehicle modelling primitives. Local vehicle front is +Y, wheels rotate about +X."""
from math import cos,sin,pi,atan2,sqrt
from mathutils import Vector
import yard as y
from yard import box,tube,orb,pier,line
P='Pearl'
A='Alu'
K='Tire'
G='GlassDark'
L='Lamp'
LIGHT=(.96,.98,1.)
RUBBER=.9
TAIL=(.91,.023,.009)
AMBER=(.99,.34,.009)
CHROME=.91
INK=(.017,.024,.03)
PORCELAIN=(1.,.986,.94)
DARK=(.041,.053,.058)
GLASSBLUE=(.28,.42,.52)
def tint(c,k):
    if isinstance(c,(int,float)):return min(1,k*c)
    return tuple(min(1,k*v) for v in c)
def face(key,pts,t=1.,reverse=False):
    y.geo.add(pts,[tuple(range(len(pts)))[::-1] if reverse else tuple(range(len(pts)))],key,t)
def shell(key,rings,t=1.,rev=False,loop=False,closed=True,smooth=True):
    # Default rings turn CCW when viewed from above; next section lies in +Z.
    n=len(rings[0]);m=len(rings);f=[]
    for j in range(m-1):
        for i in range(n if closed else n-1):
            a=j*n+i;b=j*n+(i+1)%n
            f.append((a,b,b+n,a+n))
    if loop:
        for i in range(n if closed else n-1):
            a=(m-1)*n+i;b=(m-1)*n+(i+1)%n
            f.append((a,b,(i+1)%n,i))
    if rev:f=[q[::-1] for q in f]
    y.geo.add([tuple(p) for ring in rings for p in ring],f,key,t,s=smooth)
def skin(key,levels,t=1.,n=16,e=.63):
    # levels = (z, centre_y, half_x, half_y[, centre_x]); rounded rectangular loft.
    strips=[]
    for z,cy,xr,yr,*v in levels:
        cx=v[0] if v else 0.
        def f(u):return (1 if u>0 else -1)*abs(u)**e
        strips.append([(cx+xr*f(cos(i*2*pi/n)),cy+yr*f(sin(i*2*pi/n)),z) for i in range(n)])
    shell(key,strips,t)
    face(key,strips[0],t,True)
    face(key,strips[-1],t)
def spline(key,points,r=.012,t=1.,n=6,closed=False):
    # Shared vertices at bend corners and bevel-free cable elbows.
    points=[Vector(p) for p in points]
    axis=None;rows=[]
    for i,p in enumerate(points):
        left=points[i-1] if i or closed else p
        right=points[(i+1)%len(points)] if closed or i+1<len(points) else p
        tangent=(right-left).normalized()
        if axis is None:axis=Vector((1,0,0)) if abs(tangent.x)<.93 else Vector((0,1,0))
        axis=(axis-tangent*axis.dot(tangent)).normalized()
        if axis.length<.4:axis=tangent.orthogonal().normalized()
        axis2=tangent.cross(axis)
        radius=r if isinstance(r,(int,float)) else r[i]
        rows.append([tuple(p+radius*(axis*cos(2*pi*j/n)+axis2*sin(2*pi*j/n))) for j in range(n)])
    shell(key,rows,t,loop=closed)
def ring(key,cx,cy,cz,sections,t=1.,n=24,start=0.,end=2*pi,cap=False):
    # Axial x offsets, radial distance. Positive rotations move the top towards -Y.
    full=end-start>=2*pi-.0001
    span=n if full else n+1
    rows=[[(cx+dx,cy+cos(start+(end-start)*i/n)*r,cz+sin(start+(end-start)*i/n)*r)
           for i in range(span)] for dx,r in sections]
    shell(key,rows,t,closed=full)
    if cap:
        face(key,rows[0],t,True)
        face(key,rows[-1],t)
def metal_spoke(cx,cy,cz,phase,r0,r1,dx,halfwidth,t=1.):
    a=cos(phase);b=sin(phase)
    def corner(r,w,x):return (cx+x,cy+a*r-b*w,cz+b*r+a*w)
    v=[corner(r,w,depth) for depth in (-dx,dx) for r,w in [(r0,-halfwidth*1.23),(r1,-halfwidth),(r1,halfwidth),(r0,halfwidth*1.23)]]
    y.geo.add(v,y.cube_faces,A,t)
def wheel(cx,cy,z,r,width,inner,auto_side=0,disk=False,wire=False):
    # Separate shoulders, inset bead, shaped lip, floating rotor and individual spokes.
    w=width/2;n=36 if auto_side else 24
    sections=[(-w*.79,inner*.964),(-w,inner+.014),(-w*.97,r-.018),(-w*.78,r-.005),(-w*.54,r),(w*.54,r),(w*.78,r-.005),(w*.97,r-.018),(w,inner+.014),(w*.79,inner*.964)]
    ring(K,cx,cy,z,sections,.91,n)
    if auto_side:
        a=auto_side
        # Inset barrel and polished flange.
        ring(A,cx,cy,z,[(-w*.956,inner-.013),(-w*.978,inner+.003),(-w*.726,inner+.007),(w*.726,inner+.007),(w*.978,inner+.003),(w*.956,inner-.013),(w*.764,inner-.022),(-w*.764,inner-.022),(-w*.956,inner-.013)],.71,32)
        tube(K,(cx-a*w*.59,cy,z),(cx+a*w*.434,cy,z),inner*.987,24,.62)
        tube(A,(cx+a*w*.43,cy,z),(cx+a*w*.515,cy,z),inner*.81,24,.36)
        tube(A,(cx+a*w*.462,cy,z),(cx+a*w*.958,cy,z),inner*.265,12,.72)
        tube(A,(cx+a*w*.91,cy,z),(cx+a*w,cy,z),inner*.198,12,.354)
        tube(P,(cx+a*w*.987,cy,z),(cx+a*w*1.013,cy,z),inner*.136,12,INK)
        for j in range(5):
            q=j*2*pi/5+.15
            for o in [-1,1]:
                metal_spoke(cx+a*w*.806,cy,z,q+o*.121,inner*.216,inner*.973,.013,.014,.817)
            tube(K,(cx+a*w*.913,cy+cos(q)*.048,z+sin(q)*.048),(cx+a*w*.998,cy+cos(q)*.048,z+sin(q)*.048),.006,6,.47)
        box(P,cx+a*w*.597,cy-.131,z+.02,.023,.05,.117,(.23,.039,.012))
        return
    # Hub motor at the rear, brake drum up front.
    ring(A,cx,cy,z,[(-w*.593,inner-.015),(-w*.744,inner+.009),(w*.744,inner+.009),(w*.593,inner-.015),(-w*.593,inner-.015)],.67,22)
    tube(P,(cx-w*1.19,cy,z),(cx+w*1.19,cy,z),.082 if disk else .054,14,INK)
    tube(A,(cx-w*1.233,cy,z),(cx+w*1.233,cy,z),.063 if disk else .034,14,.57)
    tube(A,(cx-w*1.87,cy,z),(cx+w*1.87,cy,z),.013,6,.44)
    if wire:
        for i in range(20):
            a=i*pi/10
            tube(A,(cx+(-1 if i%2 else 1)*.014,cy+.036*cos(a+.542),z+.036*sin(a+.542)),(cx,cy+inner*cos(a),z+inner*sin(a)),.0027,4,.66,caps=False)
    else:
        for i in range(6):
            a=i*pi/3+.15
            metal_spoke(cx,cy,z,a,.049,inner-.005,.009,.008,.48)
            if not disk:metal_spoke(cx,cy,z,a-.17,.056,inner-.005,.009,.004,.81)
    if not disk and not wire:
        ring(A,cx-w*.763,cy,z,[(-.003,.032),(-.004,.095),(.004,.095),(.004,.032),(-.003,.032)],.73,18)
        box(P,cx-w*.924,cy-.057,z+.032,.021,.03,.085,(.31,.066,.018))
def finish(name):
    # Reject unscaled meshes and blank material slots before producing a manifest.
    n=len(y.geo.v);f=len(y.geo.f)
    assert n and f and len(y.geo.uv)==sum(len(q) for q in y.geo.f)
    assert len(y.geo.uv)==len(y.geo.col)
    assert all(k in y.mats for k in y.geo.slot)
    zmin=min(p[2] for p in y.geo.v)
    if not -.015 < zmin < .01:raise ValueError((name,'wheel contact',zmin))
    y.flush(name,True,place=False)
    return name
