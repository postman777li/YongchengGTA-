"""Always-available low-cost skyline from the same adopted footprints.
Use the adopted outline on larger buildings, a light prism on small roofs.
Rendering uses only beyond the near archive reach. No physics in this layer.
"""
from buildings import *
def run():
    import cbd_site
    archive=Archive(BAKE/'backdrop.yc')
    w=worlddata()
    tiles=defaultdict(Cell)
    count=0
    for b in w['buildings']:
        if b['h']<6.36 or b['g'].area<76:continue
        g=b['g'].minimum_rotated_rectangle
        p=g.centroid.coords[0]
        a,u,v=g.exterior.coords[:3]
        h=b['h']-.133;wid=math.dist(a,u);dep=math.dist(u,v)
        if min(wid,dep)<2.16:continue
        d=twod(u,v)
        rnd=random.Random(stable_seed(b['id']))
        co=house_color(b,rnd) if b['kind'] in PALETTES else 'c6c5b9'
        if b['kind']=='business' and b['h']>=52:co='405364'
        co=tint(co,.808 if b['kind']!='tower' else .73)
        roof=co
        if b['roof']:
            roof=west_roof(b) if b['zone']=='W' else culture.eastern_roof(b)
            roof=tint(roof,.85)
        c=tiles[f'{int(p[0]//1100)},{int(p[1]//1100)}']
        m=c[0]
        if h>18.5 or b['g'].area>690.:
            shell=(cbd_site.silhouette(b['id']) if b['kind']=='business' else b['g']).simplify(.83,preserve_topology=True)
            if shell.is_empty or shell.geom_type!='Polygon':continue
            shell=sh.orient_polygons(sh.affinity.scale(shell,.966,.966,origin='centroid'))
            seed=rnd.randrange(1,166)
            if b['roof']:h+=.58
            top=tint(roof,.951) if b['roof'] else '87837d'
            m.poly(shell,h,top,(1.,2.))
            for boundary in [shell.exterior,*shell.interiors]:
                pv=list(boundary.coords)
                for x,z in zip(pv,pv[1:]):
                    span=math.dist(x,z)
                    if span<.12:continue
                    dd=left(twod(x,z));is_end=abs(dd[0])>.81 and span<26. and b['kind']=='tower'
                    paint=tint('ddd8ca',.841) if is_end else co
                    m.quad(xyz(z,-6.16),xyz(x,-6.16),xyz(x,h),xyz(z,h),(dd[0],.0,dd[1]),paint,(.0,float(seed+(260 if is_end else 0))),quad_uv(max(1,round(span/3.57)),-(b['floors']+2.),.0,float(b['floors'])))
            cen=shell.representative_point()
            if h>24 and cen.distance(shell.boundary)>2.7:
                m.box(xyz(cen.coords[0],h+1.441),4.276,2.971,2.94,tint(co,.934),(1.,1.),d=d,bottom=False)
            count+=1
            continue
        wid*=.918;dep*=.914
        if b['g'].area/g.area<.68:wid*=.873;dep*=.932
        for dx,f in [(d,wid),(left(d),dep),(right(d),dep),((-d[0],-d[1]),wid)]:
            delta=dep if f==wid else wid
            m.face(shift(p,dx,delta/2),dx,f,-6.16,h+6.16,co,(.0,rnd.randrange(1,200)),quad_uv(max(1,round(f/3.64)),b['floors']+1))
        m.rect(p,d,wid,dep,h,roof,(1.,0.))
        count+=1
    for key,cell in tiles.items():archive.store(key,cell.serialize())
    archive.finish()
    print('远景体量',count,len(tiles),archive.path.stat().st_size)
if __name__=='__main__':run()
