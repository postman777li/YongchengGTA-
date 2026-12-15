"""Reconstruct per-footprint model objects from the same generator as the game.
No square-metre conversion is performed in Blender. The metre axes are common.
The citywide shell and the 475 block documents use a stable ID and local origin.
"""
from buildings import *
import landmarks
import eastern
from collections import defaultdict
from math import floor
from pathlib import Path
import time,json,csv,shutil,sys
CACHE=ROOT/'work/layout'
CACHE.mkdir(exist_ok=True,parents=True)
STAGE=ROOT/'03_blender'
class Collect:
    def __init__(self):
        self.meta=defaultdict(list)
        self.batches=defaultdict(Cell)
    def cell(self,p,layer):return self.batches['0']
def independent(w):
    from landmarks import pagoda,old_park,entrance,wall_gate
    from eastern import sports_centre,municipal,plaza
    import cbd_scene,cbd_plaza,river_scene
    def business(b):
        cbd_scene.group(b,['west','east','court'])
        cbd_plaza.square(b,w)
    items=[
        ('W01','崇法寺塔',TOWER,lambda b:pagoda(b),37.),
        ('W02','牌坊街南口',SOUTH_GATE,lambda b:entrance(b,SOUTH_GATE,twod((-3039.88,-610.07),(-3068.79,-499.32))),14.),
        ('W03','牌坊街北口',NORTH_GATE,lambda b:entrance(b,NORTH_GATE,twod((-2974.57,-852.41),(-2945.83,-955.14)),True),14.),
        ('E01','永城体育馆',STADIUM,lambda b:sports_centre(b,w),138.),
        ('E02','市府楼',GOV.centroid.coords[0],lambda b:municipal(b,w),124.),
        ('E03','人民广场',(4054.5,113.3),lambda b:plaza(b,w),300.),
        ('E04','商务中心区双塔与湖畔广场',(5126.,-3209.),business,482.),
        ('E05','城市之星双圆楼与弧形楼',(5221.,-2895.),lambda b:(cbd_scene.group(b,['round_s','round_n','arc']),cbd_plaza.stars(b,w)),124.),
        ('E06','沱滨南路临水广场',(4199.,2420.),lambda b:river_scene.gardens(b,w),596.),
        ('E07','沱滨南路双运动场',(3587.,2387.),lambda b:river_scene.sports(b,w),216.),
        ('W04','崇法寺公园',TOWER,lambda b:old_park(b,w),130.),
        ('W05','中山街东城门',DONG_GATE,lambda b:wall_gate(b,w),61.)]
    result=[]
    for code,title,centre,build,extent in items:
        name='detail_'+code
        bake=Bake(name)
        build(bake);bake.finish()
        move=BAKE/(name+'.yc')
        shutil.copyfile(move,CACHE/(code+'.ycm'))
        # Staging files live outside the runtime glob.
        for ext in ('.yc','.json','.stats.json'):
            q=BAKE/(name+ext)
            if q.exists():
                dst=CACHE/(name+ext) if ext!='.yc' else CACHE/(code+'.ycm')
                if ext!='.yc':shutil.copyfile(q,dst)
                q.unlink()
        result.append(dict(code=code,title=title,center=pt(centre,3),extent=extent))
    dump(CACHE/'individual.json',result,True)
def building_layer(w):
    roads={r['num']:r for r in w['roads']}
    p0=LineString([(-3160,-522),(-3069,-499),(-3040,-610),(-3016,-700),(-2974,-852),(-2946,-955),(-3022,-995)])
    p1=LineString([(4000,-19),(4257,20),(4510,59)])
    arch=Archive(CACHE/'individual.ycm')
    count=0;start=time.perf_counter()
    houses=defaultdict(list)
    for i,b in enumerate(w['buildings']):
        if b['block']=='FAR':continue
        code=b['id']
        x,z=b['g'].centroid.coords[0]
        record={k:v for k,v in b.items() if k not in ('g','land','zone')}
        record['center']=pt((x,z),3)
        houses[b['block']].append(record)
        obj=Collect()
        flag=b['g'].distance(p0)<185. or b['g'].distance(p1)<182.
        make(obj,b,roads.get(b['road']),flag)
        if not obj.batches:continue
        arch.store(code,obj.batches['0'].serialize())
        count+=1
        if count%4000==0:print('建筑分件',count,round(time.perf_counter()-start,2),flush=True)
    arch.finish();dump(CACHE/'houses.json',dict(houses))
    print('建筑图元',count,'街区',len(houses),flush=True)
def scene_manifest(w):
    names={x[0]:x[1] for x in [('W','老城'),('E','新城'),('L','联络路')]}
    info=[]
    for b in w['blocks']:
        g=b['g']
        entry={k:v for k,v in b.items() if k!='g'}
        ext=g.bounds
        origin=tuple(round((ext[i]+ext[i+2])*.5,2) for i in (0,1))
        span=max(ext[2]-ext[0],ext[3]-ext[1],46)
        entry.update(centre=origin,width=round(span,3),bounds=pt(ext),district=names[b['zone']])
        entry['outlines']=[]
        for a in parts(g):
            for ring0 in [a.exterior,*a.interiors]:entry['outlines'].append(line(ring0,3))
        entry['cells']=[]
        for x in range(floor((ext[0]-27.)/256),1+floor((ext[2]+27.)/256)):
            for z in range(floor((ext[1]-27.)/256),1+floor((ext[3]+27.)/256)):
                square=box(x*256,z*256,(x+1)*256,(z+1)*256)
                if square.distance(g)<26.5:entry['cells'].append([x,z])
        info.append(entry)
    dump(CACHE/'blocks.json',info)
    cells=sorted({tuple(c) for b in info for c in b['cells']})
    dump(CACHE/'cells.json',cells)
    print('街区总数',len(info),'公共格数',len(cells),flush=True)
    path=STAGE/'街区索引.csv';path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf-8-sig',newline='') as fd:
        out=csv.writer(fd);out.writerow(['街区','区域','编辑文件','建筑数（含独立地标）','面积m²','原点东向米','原点南向米','邻接环境格','依据'])
        for b in info:out.writerow([b['id'],b['district'],f"{b['district']}/{b['id']}.blend",b['count'],b['area'],*b['centre'],len(b['cells']),b['basis']])
    lock=STAGE/'锁定清单.json'
    if not lock.exists():
        dump(lock,dict(用法='将要保留手工修改的街区号、独立地标号或公共空间格组填到以下数组。例如 W027、W01 或 G_-3_-1。生成器将跳过已有同名文件。',blocks=[],landmarks=[],groups=[],views=[]),True)
def run():
    w=worlddata()
    scene_manifest(w)
    if not '--index-only' in sys.argv:
        independent(w)
        if not '--features' in sys.argv:building_layer(w)
if __name__=='__main__':run()
