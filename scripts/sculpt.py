"""Profile and swept-curve tools for original street assets.
Local X=left for a body travelling along +Z. Vertex normals use the analytical
profile when available and continuous finite differences on irregular curves."""
from mesh import *
import math
def smquad(m,a,b,c,d,normals,col,tag=(0.,0.),uv=UV,colors=None):
    n=unit(add(add(normals[0],normals[2]),add(normals[1],normals[3])))
    m.quad(a,b,c,d,n,col,tag,uv,colors)
    m.n[-12:]=array('f',(f for v in normals for f in v))
def tube(m,nodes,r,col,tag=(0.,0.),sides=7,soft=True):
    for i,(a,b) in enumerate(zip(nodes,nodes[1:])):
        m.beam(a,b,r if isinstance(r,(int,float)) else r[i],col,tag,sides,None if isinstance(r,(int,float)) else r[i+1],i==0 or i==len(nodes)-2,soft)
def superoval(a,k):
    return math.copysign(abs(a)**k,a)
def soft_normal(p00,p01,p10,p11,expect):
    a=vec(p00,p01);b=vec(p10,p11)
    n=cross(a,b)
    if dot(n,n)<1e-10:return expect
    return unit(n if dot(n,expect)>0. else scale(n,-1))
def profile(m,lines,col,tag=(0.,0.),n=16,k=.92,deform=None,closed=True,soft=True,orientation=1):
    # sections in ascending y. Each is (y, halfwidth, halfdepth, z, x [,exponent]).
    rows=[];normals=[];target=[]
    for i,l in enumerate(lines):
        y,rx,rz=l[:3];z=l[3] if len(l)>3 else 0.;x=l[4] if len(l)>4 else 0.
        power=l[5] if len(l)>5 else k
        row=[];tn=[]
        for j,t in enumerate(angles(n)):
            a=cos(t);b=sin(t)
            p=(x+superoval(a,power)*rx,y,z+superoval(b,power)*rz)
            if deform:p=deform(p,t,i)
            row.append(p);tn.append(unit((a,0.,b)))
        rows.append(row)
        target.append(tn)
    for i,row in enumerate(rows):
        norms=[]
        for j in range(n):
            normal=soft_normal(row[j-1],row[(j+1)%n],rows[max(i-1,0)][j],rows[min(i+1,len(rows)-1)][j],target[i][j])
            norms.append(scale(normal,orientation))
        normals.append(norms)
    for i in range(1,len(rows)):
        for j in range(n):
            t=(j+1)%n
            ps=[(i-1,j),(i-1,t),(i,t),(i,j)]
            c=col(i-1,j) if callable(col) else col
            if c is None:continue
            tc=tag(i-1,j) if callable(tag) else tag
            vs=[rows[a][b] for a,b in ps]
            ns=[normals[a][b] for a,b in ps]
            uv=quad_uv(1./n,1./(len(rows)-1),j/n,1.-i/(len(rows)-1))
            if soft:smquad(m,*vs,ns,c,tc,uv)
            else:
                n1=unit(cross(vec(vs[0],vs[1]),vec(vs[0],vs[3])))
                m.quad(*vs,n1 if dot(n1,ns[0])>0 else scale(n1,-1),c,tc,uv)
    if closed:
        for i,dy in [(0,-1),(-1,1)]:
            mid=tuple(sum(p[j] for p in rows[i])/n for j in range(3))
            for j in range(n):
                a,b=rows[i][j],rows[i][j-1];s=0 if i==0 else len(rows)-2
                c=col(s,j) if callable(col) else col
                if c is not None:m.tri(mid,a,b,(0,dy,0),c,tag(s,j) if callable(tag) else tag)
    return rows
def radial(m,p,axis,sections,col,tag=(0.,0.),sides=24,soft=True,start=0.,sweep=TAU,invert=1):
    # sections in (axial distance, radial distance). This is also used for turned rims and tyres.
    axis=unit(axis)
    u=unit(cross(UP if abs(axis[1])<.92 else RED,axis))
    v=unit(cross(axis,u))
    dirs=[add(scale(u,cos(start+sweep*j/sides)),scale(v,sin(start+sweep*j/sides))) for j in range(sides+1)]
    last=[];ln=[]
    for i,s in enumerate(sections):
        row=[add(p,add(scale(axis,s[0]),scale(d,s[1]))) for d in dirs]
        a,b=sections[max(i-1,0)],sections[min(i+1,len(sections)-1)]
        normals=[unit(scale(add(scale(axis,-(b[1]-a[1])),scale(d,b[0]-a[0])),invert)) for d in dirs]
        if i:
            c=col(i-1) if callable(col) else col
            t=tag(i-1) if callable(tag) else tag
            if c:
                for j in range(sides):
                    vs=(last[j],last[j+1],row[j+1],row[j])
                    if soft:smquad(m,*vs,[ln[j],ln[j+1],normals[j+1],normals[j]],c,t)
                    else:
                        nrm=unit(cross(vec(vs[0],vs[1]),vec(vs[0],vs[3])))
                        m.quad(*vs,nrm if dot(nrm,ln[j])>0 else scale(nrm,-1),c,t)
        last=row;ln=normals
def ring(m,p,axis,r,thickness,col,tag=(0.,0.),sides=28,slices=7):
    radial(m,p,axis,[(thickness*sin(t),r+thickness*cos(t)) for t in angles(slices)+[0.]],col,tag,sides)
def patch(m,pts,normal,c,tag=(0.,0.)):
    # Convex panel. Triangle fans allow tapered windows, body panels and reflectors.
    for i in range(1,len(pts)-1):m.tri(pts[0],pts[i],pts[i+1],normal,c,tag)
def pinstripe(m,pts,c='c3c6c6',w=.008,tag=(1.,0.),loop=False):
    tube(m,pts+([pts[0]] if loop else []),w,c,tag,5)
def shift_mesh(dest,source,offset=(0.,0.,0.),basis=None,paint=None):
    # Flatten a component into an instanced static mesh (parked cars, curbside bicycles).
    base=len(dest.v)//3
    vecs=np.array(source.v).reshape(-1,3)
    norms=np.array(source.n).reshape(-1,3)
    if basis is not None:
        vecs=vecs@np.asarray(basis).T
        norms=norms@np.linalg.inv(np.asarray(basis))
        norms/=np.maximum(np.linalg.norm(norms,axis=1)[:,None],1e-8)
    dest.v.extend(array('f',(vecs+np.array(offset)).astype('<f4').tobytes()))
    dest.n.extend(array('f',norms.astype('<f4').tobytes()))
    dest.ctrl.extend(source.ctrl);dest.uv.extend(source.uv)
    if paint:
        cols=np.array(source.c).reshape(-1,4)
        cols[np.array(source.ctrl).reshape(-1,2)[:,0]==12]*=np.array(rgb(paint))
        dest.c.extend(array('f',cols.astype('<f4').tobytes()))
    else:dest.c.extend(source.c)
    dest.ix.extend(i+base for i in source.ix)

