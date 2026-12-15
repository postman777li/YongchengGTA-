"""Vector diagnostic drawing. No online visualization tiles or captured photography."""
from geo import *
from PIL import Image, ImageDraw, ImageFont
@functools.lru_cache(16)
def font(px=16,bold=False):
    return ImageFont.truetype(('C:/Windows/Fonts/msyhbd.ttc' if bold else 'C:/Windows/Fonts/msyh.ttc'),px)
class Sheet:
    def __init__(self,rect=(-7800,-5850,8500,4750),w=2050,bg='#eeede8'):
        self.x,self.z,u,v=rect
        self.bbox=box(*rect)
        self.k=w/(u-self.x)
        self.size=w,round((v-self.z)*self.k)
        self.im=Image.new('RGB',self.size,bg)
        self.d=ImageDraw.Draw(self.im,'RGBA')
    def p(self,pt):
        return int((pt[0]-self.x)*self.k+.5),int((pt[1]-self.z)*self.k+.5)
    def path(self,g,fill=None,color=None,width=1):
        if not self.bbox.intersects(g):return
        if g.geom_type=='Polygon':
            v=[self.p(x) for x in g.exterior.coords]
            if fill:self.d.polygon(v,fill=fill)
            if color:self.d.line(v,fill=color,width=width,joint='curve')
        elif g.geom_type in ('LineString','LinearRing'):
            self.d.line([self.p(x) for x in g.coords],fill=color or fill,width=width,joint='curve')
        else:
            for child in getattr(g,'geoms',[]):self.path(child,fill,color,width)
    def label(self,xy,msg,color='#2a3641',size=14,st=2,outline='#f3f4ed',bold=False,anc='mm'):
        self.d.text(self.p(xy),msg,fill=color,font=font(size,bold),stroke_width=st,stroke_fill=outline,anchor=anc)
    def grid(self,step=1000):
        x,z,u,v=self.bbox.bounds
        for i in range(int(x//step),int(u//step)+1):
            self.d.line((self.p((i*step,z)),self.p((i*step,v))),fill='#27374937',width=1)
            self.label((i*step,z+24/self.k),str(i*step),'#495252',14)
            self.label((i*step,v-24/self.k),str(i*step),'#495252',14)
        for i in range(int(z//step),int(v//step)+1):
            self.d.line((self.p((x,i*step)),self.p((u,i*step))),fill='#27374937',width=1)
            self.label((x+32/self.k,i*step),str(i*step),'#495252',14)
            self.label((u-32/self.k,i*step),str(i*step),'#495252',14)
    def raw(self,numbers=False,small=False,grid=1000):
        for r in records('land_use'):
            k=r['class']
            self.path(r['g'],('#cee2bd' if k in ('park','forest','garden','meadow')else '#dddfda' if k=='residential' else '#dfd3cd' if k=='industrial' else '#ece2c6'))
        for r in records('water'):
            self.path(r['g'],'#99cce0','#66b9d4',2)
        for b in records('building'):
            self.path(b['g'],'#a39e96')
        self.grid(grid)
        sr=records('segment')
        names=collections.defaultdict(list)
        for i,r in enumerate(sr):
            g=r['g']
            if not self.bbox.intersects(g):continue
            key=r['class']
            color='#338086' if r['subtype']=='rail' else '#b86f3c' if key in ('trunk','primary','motorway') else '#cb8364' if key in ('secondary','tertiary') else '#48789d'
            w=(2.8 if r['subtype']=='rail' else 3.7 if key in ('trunk','primary') else 2.5 if key in ('secondary','tertiary') else 1)
            self.path(g,color=color,width=max(1,round(w*min(2,self.k*2))))
            if numbers and g.length*self.k>32:
                self.label(g.interpolate(.45,normalized=True).coords[0],str(i),'#1c3c68',12,1)
            if r['name']:names[r['name']].append(g.intersection(self.bbox))
        if not numbers:
            for s,geoms in names.items():
                g=max(geoms,key=lambda a:a.length)
                if g.length*self.k>18:
                    self.label(g.interpolate(.52,normalized=True).coords[0],s,'#9c4229',13,2,bold=True)
        for r in records('land_use')+records('building')+records('water'):
            if r['name'] and self.bbox.contains(r['g'].centroid) and (not small or r['g'].area>20000):
                self.label(r['g'].centroid.coords[0],r['name'],'#24564b',13,2)
        return self
    def save(self,path):self.im.save(path,compress_level=3)
if __name__=='__main__':
    Sheet().raw(small=True).save('work/all.png')
    Sheet((-7150,-2550,-3100,1150),1780).raw(True,grid=250).save('work/old.png')
    Sheet((700,-3100,5700,200),1880).raw(True,grid=500).save('work/new.png')
