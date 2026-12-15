"""Local red-ring diagnostics on the 10 m Sentinel-2 grid.
Compute contours only for triage. The game uses curated envelopes.
"""
from landcheck import *
from architecture import worlddata,LIMIT
from scipy import ndimage as nd
from shapely import MultiPoint
from garden_layout import outline
def find(w):
    red=[]
    for stamp in sorted(SITES):
        r,g,b,n=[band(stamp,k)[0].astype('f') for k in ('red','green','blue','nir')]
        red.append((r>1.366*g)&(r>1.38*b)&(r-g>370.)&(r>940.)&(n<r*1.77))
    c=np.sum(np.array(red),axis=0)
    clustered,num=nd.label(nd.binary_closing(c>=3,structure=np.ones((3,3))),structure=np.ones((3,3)))
    a,tf=band(SITES[0],'red')
    x,z=local_grid(a,tf)
    out=[]
    for i,s in enumerate(nd.find_objects(clustered)):
        valid=((clustered[s]==i+1)&(c[s]>=3))
        n=int(np.sum(valid))
        if n<13:continue
        p=MultiPoint(np.stack([x[s][valid],z[s][valid]],axis=1)).convex_hull
        if not LIMIT.intersects(p) or p.area<800.:continue
        (x0,z0),dx,dz,dir0=outline(p)
        area=next((b['id'] for b in w['blocks']if b['g'].covers(Point(x0,z0))),'外')
        name=','.join(r['id'][:8] for r in w['land'] if r['class']=='pitch' and p.intersects(r['g']))
        overlap=round(sum(r['g'].intersection(p).area for r in w['buildings']if r['g'].intersects(p)))
        out.append([n,area,round(x0),round(z0),round(dx+9),round(dz+9),round(math.degrees(math.atan2(dir0[1],dir0[0]))%180,1),name,overlap])
    return sorted(out,reverse=True)
def panel(w,entries,t):
    from shapely import STRtree
    t1=STRtree([r['g'] for r in w['buildings']])
    t2=STRtree([r['g'] for r in w['land'] if r['class'] in ('pitch','track')])
    t3=STRtree([r['g'] for r in w['roads']])
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',12)
    for j in range(0,len(entries),12):
        img=Image.new('RGB',(1090,1014),'#142634')
        d=ImageDraw.Draw(img,'RGBA')
        for i,(count,code,X,Z,dx,dz,angle,pch,a) in enumerate(entries[j:j+12]):
            x0=(i%4)*272+6;y0=(i//4)*329+41
            xx,zz=np.meshgrid(np.arange(-130,130)+X,np.arange(-130,130)+Z)
            img.paste(Image.fromarray(rgb_layer('20260831',xx,zz)),(x0,y0))
            def xy(x,z):return x0+x+130-X,y0+z+130-Z
            guard=box(X-130,Z-130,X+130,Z+130)
            mask=LineString([(X+u*(dz-dx)*.5*math.cos(math.radians(angle)),Z+u*(dz-dx)*.5*math.sin(math.radians(angle)))for u in (-1,1)]).buffer(dx*.5)
            for ix,(tree,col) in enumerate([(t1,'#fac065'),(t2,'#c1e3ed'),(t3,'#d568d8'),(STRtree([mask]),'#1cfcd9')]):
                for g in tree.geometries.take(tree.query(guard)):
                    for path in parts((g if ix==2 else g.boundary).intersection(guard),'LineString'):
                        d.line([xy(*q)for q in path.coords],fill=col)
            d.text((x0,y0-36),f'{i+j+1} {code}  {X},{Z}  {dx}×{dz}  {angle}°',font=font,fill='#f4eddb')
            d.text((x0,y0-19),f'{pch}  {count} pixels   roof {a}m²',font=font,fill='#f6c88c')
        d.text((5,984),REF,font=font,fill='#ffffff')
        img.save(TEMP/(t+str(j//12)+'.jpg'),quality=91)
if __name__=='__main__':
    w=worlddata()
    estimates=find(w)
    dump(ROOT/'work'/'track_search.json',estimates,True)
    for i,r in enumerate(estimates):print(i+1,*r)
    panel(w,estimates,'oval')

