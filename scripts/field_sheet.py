"""Metric city diagrams for editing. All coordinates and footprints are from local open data."""
from architecture import worlddata
from geo import *
import sys
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
def drawmap(w,tag,x0,z0,x1,z1,scale=1.,detail=1):
    bounds=box(x0,z0,x1,z1)
    im=Image.new('RGB',(round((x1-x0)*scale),round((z1-z0)*scale)),'#f3eedf')
    D=ImageDraw.Draw(im,'RGBA')
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',11 if detail==2 else 14)
    small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',10)
    def screen(p):return(round((p[0]-x0)*scale),round((p[1]-z0)*scale))
    def pix(a):return [screen(p) for p in a.coords]
    def mark(p,t,c='#333333',f=font,st=0):
        D.text(screen(p),str(t),fill=c,font=f,anchor='mm',stroke_width=st,stroke_fill='#ffffffea')
    def shape(g,col,edge):
        for q in parts(g):
            D.polygon(pix(q.exterior),fill=col,outline=edge)
    for r in w['blocks']:
        if bounds.intersects(r['g']):shape(r['g'],None,'#a78851')
    for r in w['land']:
        if not bounds.intersects(r['g']):continue
        c={'pitch':'#8daf61','school':'#f3d598','commercial':'#f5b893','residential':'#e1e1e3','park':'#abc883','hospital':'#facad0'}.get(r['class'],'#e3e1d3')
        shape(r['g'],c,'#82796096')
    shape(w['water'].intersection(bounds),'#95cbd8','#54819c')
    for r in w['roads']:
        if not bounds.intersects(r['g']):continue
        D.line(pix(r['g']),fill='#8c948f' if not r['walk'] else '#dfab76',width=max(1,round(r['w']*scale)))
    for i,b in enumerate(w['buildings']):
        if not bounds.intersects(b['g']):continue
        c=['#cbc9bb','#b0b2af','#8295a3','#597c9d','#56749e','#38598c','#334473'][sum(b['floors']>n for n in [2,4,7,11,15,21])]
        shape(b['g'],c,'#555755')
        if detail and b['g'].area*scale**2>120:
            label=str(b['floors']) if detail==1 else str(i)
            mark(b['g'].representative_point().coords[0],label,'#fffaf4' if b['floors']>4 else '#312f2d',small)
    for r in w['roads']:
        if not bounds.intersects(r['g']):continue
        g=r['g'].intersection(bounds)
        if g.length*scale>38:
            p=g.interpolate(.5,normalized=True)
            mark((p.x,p.y),str(r['num'])+(r['name'] if g.length*scale>100 else ''),'#8b3633',font,1)
    for r in w['blocks']:
        if not bounds.intersects(r['g']):continue
        g=r['g'].intersection(bounds)
        if g.area*scale**2>4800:
            mark(g.representative_point().coords[0],r['id'],'#b25521',font,2)
    for r in w['land']:
        if r['name'] and bounds.intersects(r['g']):
            g=r['g'].intersection(bounds)
            p=g.centroid
            mark((p.x,p.y+14/scale),r['name'],'#0a473b',font,2)
    step=50 if scale>1.3 else 100 if scale>.42 else 250 if scale>.24 else 500
    for x in range(math.ceil(x0/step)*step,x1,step):
        D.line([screen((x,z0)),screen((x,z1))],fill='#4631172a')
        for z in [z0+12/scale,z1-12/scale]:mark((x,z),x,'#201e19',font,1)
    for z in range(math.ceil(z0/step)*step,z1,step):
        D.line([screen((x0,z)),screen((x1,z))],fill='#4631172a')
        for x in [x0+23/scale,x1-23/scale]:mark((x,z),z,'#201e19',font,1)
    im.save(ROOT/'work/shots'/(tag+'.png'))
if __name__=='__main__':
    w=worlddata()
    for spec in sys.argv[1:]:
        tag,x0,z0,x1,z1,scale,detail=spec.split(',')
        drawmap(w,tag,int(x0),int(z0),int(x1),int(z1),float(scale),int(detail))

