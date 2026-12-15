"""Visual inspection of transient and repeated roof candidates.
All coordinates local. Orange: model. Blue: wet. Red: road. White: project.
Cut-out panels remain internal, sharing only statistics and judgement notes.
"""
from season_review import *
from architecture import LIMIT
def make(w,maxpages,start=0):
    sectors=list(csv.DictReader((ROOT/'work'/'roof_screen.csv').open(encoding='utf-8-sig')))
    layers=[]
    for name,items,c in [
        ('homes',[b['g'] for b in w['buildings']],(255,184,49,207)),
        ('street',[b['g'] for b in w['roads']],(250,105,73,182)),
        ('bank',[w['water']],(22,227,245,207)),
        ('blocks',[LIMIT],(255,255,255,194))]:
        layers.append((name,STRtree(items),c))
    for j in range(start,min(maxpages,math.ceil(len(sectors)/6))):
        sheet=Image.new('RGB',(1380,1065),'#12232a')
        font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",15)
        small=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",11)
        draw=ImageDraw.Draw(sheet,'RGBA')
        for idx,item in enumerate(sectors[j*6:j*6+6]):
            code,n,dark,a,b,c,d,score=list(item.values())
            ox=idx%2*685+8;oz=idx//2*344+28
            a,b,c,d=[int(k)for k in (a,b,c,d)]
            cx=round((a+c)/20)*10;cz=round((b+d)/20)*10
            size=int(math.ceil((max(210,c-a,d-b)+123)/20))*20
            x0,z0=cx-size*.5,cz-size*.5
            x1,z1=cx+size*.5,cz+size*.5
            clip=box(x0,z0,x1,z1)
            grid=np.arange(0,320)
            x,z=np.meshgrid(x0+grid*size/320.,z0+grid*size/320.)
            step=50 if size<550 else 100
            for ix,stamp in enumerate(('20260831','20261129')):
                offset=ox+ix*331
                sheet.paste(Image.fromarray(rgb_layer(stamp,x,z)),(offset,oz))
                def loc(x,z):return offset+(x-x0)*320./size,oz+(z-z0)*320./size
                for g in range(math.ceil(x0/step)*step,int(x1),step):
                    draw.line([loc(g,z0),loc(g,z1)],fill=(244,246,255,27))
                for h in range(math.ceil(z0/step)*step,int(z1),step):
                    draw.line([loc(x0,h),loc(x1,h)],fill=(244,246,255,27))
                for name,tree,col in layers:
                    if ix==0 and name!='street':continue
                    for geom in tree.geometries.take(tree.query(clip)):
                        geom=geom if name=='street' else geom.boundary
                        for g in parts(clip.intersection(geom),'LineString'):
                            draw.line([loc(*p) for p in g.coords],fill=col)
                draw.rectangle([loc(a,b),loc(c,d)],outline=(80,236,163,143))
            caption=f"{1+j*6+idx:03}  {code}    {int(x0)},{int(z0)} → {int(x1)},{int(z1)}     {n} / {dark}    +{step}m"
            draw.text((ox,oz-23),caption,font=font,fill='#eddba7')
        draw.text((10,1038),'08-31    /    11-29    + GAME      •      '+REF,font=font,fill='#fffaeb')
        sheet.save(SNAPS/('seasons_%02d.jpg'%j),quality=93)
        print('screen',j,flush=True)
if __name__=='__main__':make(worlddata(),int(sys.argv[1])if len(sys.argv)>1 else 5,int(sys.argv[2])if len(sys.argv)>2 else 0)

