"""Compile local geographic data to a native game atlas and a lookup grid for road alignment.
No external image or network inputs. Run via the workspace's tools/Python/python.exe.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
import math,json,random,wave
import numpy as np
from collections import Counter,defaultdict
root=Path(__file__).resolve().parents[2]
D=root/'07_yigao_demo'
out=D/'work/navigation';out.mkdir(exist_ok=True)
C=root/'02_city/edition01'
crs=json.loads((C/'crs.json').read_text('utf-8'))
X0,Y0=-6128.,-5848.
SW,SH=13824.,10368.
W,H=4096,3072
ratio=W/SW
CELL=24
nx,ny=int(SW/CELL),int(SH/CELL)
font_file=root/'01_reference/library/NotoSansSC[wght].ttf'
def font(px,bold=False):
    item=ImageFont.truetype(str(font_file),px)
    try:item.set_variation_by_axes([730 if bold else 485])
    except:pass
    return item
def load(k):return json.loads((C/(k+'.geojson')).read_text('utf8'))['features']
def local(coords):
    lon,lat=coords[:2]
    return (lon-crs['origin_lon_lat'][0])*crs['factors'][0],(lat-crs['origin_lon_lat'][1])*crs['factors'][1]
def uv(p):return (p[0]-X0)*ratio,(p[1]-Y0)*ratio
def points(poly):return [uv(local(a)) for a in poly]
def rings(obj):
    g=obj['geometry']
    if g['type']=='Polygon':return [g['coordinates'][0]]
    return [p[0] for p in g['coordinates']]
def marker(d,x,y,r,c,outline='#151D20'):
    d.ellipse([x-r-3,y-r-3,x+r+3,y+r+3],fill=outline)
    d.ellipse([x-r,y-r,x+r,y+r],fill=c)
def path(d,pts,c,w):
    d.line(pts,fill=c,width=w,joint='curve')
def word(d,xy,label,px,fg,b=False,anchor='lm',stroke=0,edge='#1b2326'):
    d.text(xy,label,fill=fg,font=font(px,b),anchor=anchor,stroke_width=stroke,stroke_fill=edge)
def store(img,name):
    img.save(out/(name+'.png'),compress_level=3)
    print(name,img.size)
def panel(w,h):return Image.new('RGBA',(w,h),(0,0,0,0))
def lookup():
    road_segments=[]
    for r in load('roads'):
        prop=r['properties'];pts=[local(p) for p in r['geometry']['coordinates']]
        if prop['kind'] in ('footway','pedestrian'):continue
        for a,b in zip(pts,pts[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1]
            length=math.hypot(dx,dy)
            if length<.5:continue
            ox,oy=dx/length,dy/length
            # Keep a slight lane offset on avenues with a median.
            ofs=min(prop['w']*.235,3.7) if prop['w']>=7 else .37
            heading=math.degrees(math.atan2(ox,-oy))
            for f in np.linspace(0,1,max(2,math.ceil(length/3.8)+1)):
                road_segments.append((a[0]+dx*f-oy*ofs,a[1]+dy*f+ox*ofs,heading))
    p=np.array(road_segments,dtype='f')
    tree=cKDTree(p[:,:2])
    sx,sy=np.meshgrid(np.arange(nx),np.arange(ny))
    cells=np.stack([X0+(sx+.5)*CELL,Y0+(sy+.5)*CELL],axis=-1).reshape(-1,2)
    dist,idx=tree.query(cells)
    q=p[idx]
    # Unreal cm, north along X, east along Y. Z stores tangent yaw used by the projection.
    lut=np.stack([-100*q[:,1],100*q[:,0],q[:,2]],axis=1).astype('<f4')
    lut.tofile(out/'road_grid.bin')
    print('grid',nx,ny,len(road_segments),len(lut),flush=True)
    return tree,p
def atlas():
    ink='#151e22'; hazy='#293439';gold='#f2be45'
    bg=Image.new('RGB',(W,H),ink);d=ImageDraw.Draw(bg)
    for p in load('limits'):
        for poly in rings(p):
            d.polygon(points(poly),fill='#202a2c',outline='#4b544e',width=3)
    for p in load('blocks'):
        for poly in rings(p):
            d.polygon(points(poly),fill='#282f30')
    for p in load('land'):
        key=p['properties'].get('class')
        fill={'park':'#354c3a','garden':'#3d553e','greenfield':'#374b3c','farmland':'#333d34','school':'#414442','commercial':'#4b4238','pitch':'#445942','track':'#684b3e','hospital':'#564343','industrial':'#353533','residential':'#323a3b','civic':'#394243'}.get(key,hazy)
        for poly in rings(p):d.polygon(points(poly),fill=fill)
    for p in load('water'):
        for poly in rings(p):d.polygon(points(poly),fill='#244456',outline='#528092',width=2)
    for p in load('buildings'):
        for poly in rings(p):
            arr=points(poly)
            if len(arr)>=3:d.polygon(arr,fill='#4a5353',outline='#303b3d')
    roads=load('roads')
    roads.sort(key=lambda r:r['properties']['w'])
    label_roads=defaultdict(list)
    for level in (0,1):
        for r in roads:
            prop=r['properties'];pts=points(r['geometry']['coordinates'])
            wide=prop['w']
            major=prop['kind'] in ('primary','trunk','secondary')
            width=max(2,round(wide*.32))
            clr=('#ede4ce' if wide>=16 else '#bfbfb5') if major else ('#929d99' if wide>=7.2 else '#717e79')
            path(d,pts,clr if level else '#1c2426',width if level else width+4)
            if level and prop['name']:
                for a,b in zip(pts,pts[1:]):
                    l=math.dist(a,b)
                    if l>11:label_roads[prop['name']].append((l,(a[0]+b[0])/2,(a[1]+b[1])/2,wide,abs(b[0]-a[0])<abs(b[1]-a[1])))
    fills=[]
    def place(x,y,w,h):
        box=x-w/2,y-h/2,x+w/2,y+h/2
        for a in fills:
            if box[0]<a[2] and box[1]<a[3] and box[2]>a[0] and box[3]>a[1]:return False
        fills.append(box);return True
    for name,x,z in [*quick_names,('金博大广场',4371,-1302),('人民医院',3781,-1667),('幸福里',3594,-1627),('中山街',-2759,-849),('雪枫路',4510,-1873),('新城客运站',5915,-1260),('观湖壹号',2570,-1556)]:
        xx,yy=uv((x,z))
        marker(d,xx,yy,8,gold)
        for offx,offy in [(0,-35),(0,35),(53,-35),(-52,35),(77,12),(-77,-16)]:
            if place(xx+offx,yy+offy,len(name)*29+19,44):
                word(d,(xx+offx,yy+offy),name,29,'#f6f2e6',True,'mm',4);break
    for p in load('land'):
        name=p['properties'].get('name')
        if not name or name.startswith('永城市第一高级中学'):continue
        name=name.replace('永城市','').split('·')[0].strip()
        if len(name)>11 or len(name)<2:continue
        polys=rings(p)
        xx,yy=np.mean(points(polys[0]),axis=0)
        if place(xx,yy,18*len(name)+16,36):word(d,(xx,yy),name,18,'#d9dcce',False,'mm',3)
    for nm,group in sorted(label_roads.items(),key=lambda kv:-sum(s[0] for s in kv[1])):
        width=18 if max(i[3] for i in group)>10 else 15
        count=0
        for _,x,y,sw,vert in sorted(group,reverse=True):
            if count>=2:break
            if place(x,y,len(nm)*width+25,36):
                word(d,(x,y),nm,width,'#eff0e2' if sw>10 else '#d4d7cb',False,'mm',3)
                count+=1
    for label,x,z in [('老   城',-4289,-1874),('新   城',4027,-4117),('沱   河',1268,-1129),('日 月 湖',-520,263)]:
        a,b=uv((x,z))
        word(d,(a,b),label,47,'#cad0c6' if '城' in label else '#a5cede',True,'mm',4)
    store(bg,'T_CityAtlas')
def graphics():
    gold='#f3c455';white='#f5f3e7';gray='#abbbb8'
    bar=panel(2048,116);d=ImageDraw.Draw(bar)
    d.polygon([(0,0),(2048,0),(2048,106),(0,106)],fill=(11,18,20,248))
    d.rectangle((60,101,334,105),fill=gold)
    word(d,(59,50),'永 城',45,white,True)
    word(d,(218,53),'城 市 地 图',29,gold,True)
    word(d,(423,52),'Y O N G C H E N G     /     H E N A N',18,gray,False)
    word(d,(1984,54),'快速移动',25,white,True,'rm')
    store(bar,'T_MapHeader')
    foot=panel(2048,112);d=ImageDraw.Draw(foot)
    d.rectangle((0,11,2048,112),fill=(12,18,20,244))
    d.line((56,11,1992,11),fill='#63716e',width=1)
    for x,key,hint in [(55,'M','返回'),(251,'滚轮','缩放'),(471,'左键','拖动'),(682,'右键','传送到道路'),(1022,'Shift + 右键','原点传送'),(1428,'0 – 9','快速移动'),(1768,'R','复位')]:
        word(d,(x,59),key,25,gold,True);tw=font(25,True).getlength(key)
        word(d,(x+tw+19,59),hint,24,white)
    store(foot,'T_MapFooter')
    strip=panel(404,1168);d=ImageDraw.Draw(strip)
    for x in range(404):
        d.line((x,0,x,1168),fill=(13,20,21,int(207*(1-(x/404)**2.2))))
    word(d,(52,61),'目的地',47,white,True)
    word(d,(53,124),'连 接 新 城 和 老 城',21,gray,False)
    d.line((53,168,315,168),fill='#83908c',width=2)
    for j,(label,x,y) in enumerate(quick_names):
        cy=222+j*91
        word(d,(53,cy),str((j+1)%10),33,gold,True)
        word(d,(113,cy),label,31,white,True)
        d.line((52,cy+44,314,cy+44),fill=(169,187,185,80),width=1)
    word(d,(52,1122),'© OpenStreetMap contributors',16,gray)
    store(strip,'T_MapIndex')
    compass=panel(128,160);d=ImageDraw.Draw(compass)
    word(d,(64,29),'N',39,white,True,'mm',3)
    d.polygon([(64,53),(30,138),(64,113)],fill=white)
    d.polygon([(64,53),(98,138),(64,113)],fill=gold)
    store(compass,'T_MapNorth')
    pin=panel(128,128);d=ImageDraw.Draw(pin)
    d.ellipse((13,13,115,115),fill=(242,194,73,57),outline=gold,width=4)
    marker(d,64,64,25,gold,'#08100e')
    d.ellipse((54,54,74,74),fill='#161c1d')
    store(pin,'T_MapPlayer')
    focus=panel(96,96);d=ImageDraw.Draw(focus)
    for x,y,dx,dy in [(10,10,19,19),(86,10,-19,19),(10,86,19,-19),(86,86,-19,-19)]:
        path(d,[(x+dx,y),(x,y),(x,y+dy)],'#141b1a',10)
        path(d,[(x+dx,y),(x,y),(x,y+dy)],gold,6)
    marker(d,48,48,6,white)
    store(focus,'T_MapFocus')
def audio():
    rng=np.random.default_rng(861)
    for label,f0,f1,duration,amp in [('Open',309,536,.184,.42),('Back',375,213,.168,.36),('Land',470,792,.234,.36),('Zoom',620,665,.057,.23),('Miss',174,93,.142,.324)]:
        t=np.arange(int(duration*44100))/44100
        a=np.sin(math.pi*t/duration)**.44*np.exp(-2.4*t/duration)
        phase=2*math.pi*(f0*t+.5*(f1-f0)*t*t/duration)
        src=(.71*np.sin(phase)+.28*np.sin(phase*1.5)+.038*rng.normal(size=len(t)))*amp*a
        with wave.open(str(out/('S_Map'+label+'.wav')),'wb') as wf:
            wf.setnchannels(1);wf.setframerate(44100);wf.setsampwidth(2)
            wf.writeframes((src*32767).astype('<i2').tobytes())
quick_names=[('永城一高',3283.38,-1468.22),('永城体育馆',2234.37,-1414.1),('城市之星',5221.,-2895.),('人民广场',4054.5,113.3),('商务区双塔',5126.,-3209.),('沱滨南路',4199.,2420.),('日月湖',-517.44,-352.3),('牌坊街',-3064.56,-515.55),('崇法寺塔',-2992.7,-1140.2),('永城职院',4786.57,1441.98)]
if __name__=='__main__':
    tree,roadpts=lookup()
    quick=[]
    for label,x,y in quick_names:
        _,index=tree.query([x,y])
        ax,ay,yaw=roadpts[index]
        angle=math.degrees(math.atan2(x-ax,ay-y))
        quick.append(dict(label=label,x=round(float(-ay*100),1),y=round(float(ax*100),1),yaw=round(angle,2)))
    quick[0].update(x=152355.,y=328988.,yaw=8.56)
    print(quick)
    (out/'spec.json').write_text(json.dumps(dict(x0=X0,y0=Y0,w=SW,h=SH,cell=CELL,nx=nx,ny=ny,quick=quick),ensure_ascii=False,indent=2),'utf8')
    atlas();graphics();audio()

