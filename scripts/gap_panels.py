"""Visual inspection of differences between open footprint releases.
Tan shows ground survey blocks. Red lines are candidate shapes, green
dots are centres of the height pixels above the source nodata value."""
from plan import *
from get_eastasia import subset
from cartography import *
OUT=REVIEW/'覆盖'
def render():
    k,gg=subset()
    source={int(i):g for i,g in zip(k,gg)}
    w=worlddata()
    bodies=[b['g'] for b in w['buildings']]
    fronts=[r['g'] for r in getgeo(CITY/'edition01'/'frontage.geojson')]
    tree=STRtree(bodies)
    with rasterio.open(CITY/'raw'/'GBHM'/'yc_gbhm.tif') as ds:
        ar=ds.read(1)
        r,c=np.where(ar>0)
        x,z=local(ds.transform.c+(c+.5)*ds.transform.a,ds.transform.f+(r+.5)*ds.transform.e)
        centres=sh.points(x,z);ctree=STRtree(centres)
    roster=list(csv.DictReader((OUT/'补楼候选.csv').open(encoding='utf-8-sig')))
    total=0
    canvas=None
    for row in roster:
        if float(row['不冲突面积比例'])<.5:continue
        code=int(row['EAB源号'])
        site=source[code]
        cx,cz=site.centroid.coords[0]
        u,v,a,b=site.bounds
        half=max(max(a-u,b-v)*.9,44.)
        draw=Sheet((cx-half,cz-half,cx+half,cz+half),300,'#f3f0dc')
        bounds=draw.bbox
        draw.path(w['water'].intersection(bounds),'#83bdc6')
        draw.path(w['surface']['bed'].intersection(bounds),'#d2cbaf')
        draw.path(w['surface']['asphalt'].intersection(bounds),'#8a938e')
        for f in fronts:
            if bounds.intersects(f):draw.path(f,'#b56661')
        for i in tree.query(bounds,predicate='intersects'):
            draw.path(bodies[i],'#afae9a','#787768',1)
        for i in ctree.query(bounds,predicate='intersects'):
            px,pz=draw.p((x[i],z[i]))
            draw.d.ellipse([px-2,pz-2,px+2,pz+2],fill='#1f7766')
        draw.path(site,'#ef6c4d40','#ce3725',3)
        draw.d.rectangle([0,0,300,24],fill='#102727')
        draw.d.text((5,3),f"{code}   {row['街块']}    {round(site.area)}m²   {row['高程像元']}点  {row['不冲突面积比例']}",fill='#f8efda',font=font(14))
        if total%16==0:canvas=Image.new('RGB',(1200,1200),'#ffffff')
        canvas.paste(draw.im,((total%4)*300,(total//4%4)*300))
        if total%16==15:canvas.save(WORK/'shots'/f'gap26_{total//16}.png')
        total+=1
    if total%16:canvas.save(WORK/'shots'/f'gap26_{total//16}.png')
    print(total,'images',flush=True)
if __name__=='__main__':render()
