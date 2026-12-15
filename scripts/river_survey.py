"""E18 / S2 · corrections alongside the south bank.
The public video determines colour groups and setback sequence. A local
footprint ID establishes placement. Storeys and cut-off points are estimates.
"""
from geo import *
import csv
KEY='30698258-b8d8-4826-85c6-f15013546537'
SEASON='S2 2026-05-28、08-31'
OVAL1='e3512826'
SCHOOL='3c7a2d1a'
SIDE1='f16da746'
SIDE2='b697d49c'
# First and second recreation fields. Preserve the first in-field from the
# open dataset and derive the rounded lanes from the surrounding clear area.
RUNS=[((3517.96,2380.62),69.,134.,6),((3660.,2398.),60.,93.,5)]
RUN_D=(-.5464067623111001,.8375199401212492)
def oval(c,w,l,*args):
    dx,dz=RUN_D
    v=(l-w)*.5
    return LineString([(c[0]+dx*s*v,c[1]+dz*s*v)for s in (-1.,1.)]).buffer(w*.5,quad_segs=24)
ATHLETICS=sh.union_all([oval(*spec) for spec in RUNS])
# Western group, bright upper frame and deeper grey shafts. Eastern group,
# a warmer panel colour and a thin pale wall returned down the end.
WHITE={'791d2e3d':24,'a33547e5':24,'a735bfff':24,'f1719e1b':23,'989760ca':17,
       'ab83978a':22,'ddd489e6':18,'53a1a920':18}
RED={'28995059':19,'2df5a771':18,'9169026d':18,'62d9342f':21,'1296dcbd':16,'4658fb2d':18}
OCHRE={'942fef6c':26,'200f258b':25,'6db285b4':25,'25adbfdb':25,'24132adc':17,
       'f42971e1':25,'154409f8':24,'45e215e5':19,'3e9aa8ae':21,'7fd98027':22}
BANK=set('309becef b4a956a7 a268e7b6 1e327bf8 71a81cfc f220d9bc e16a2e59 0d9822c8 aa6efd48 6b25835a 1bce1d83 4fe3b823 6f1f1bb2 7e072dfc 3d21242b 9ea7ddd8 02e57b12'.split())
CLASSROOM=set('02ba61da 1818186f 59dcb6e3 e55d6c41 256a6904 56fec042 666a3bbb 66bc21ef d225c477 ec02d4ac 2c8c4b4e 4e36ede0 0da28faa'.split())
BLUE=set('02ba61da 1818186f 59dcb6e3 e55d6c41 d225c477'.split())
PLAIN=set('0fc72e27 1ccedb94 27142951 335696bb 4280fdb6 5ec1fd5e 66a60a86 94f9d2e3 968dabcd a5ef71bc a9e76f5d cffb472f d234c851 e03578e2 ec3572eb ed07358b f28675ef 06b3bf21'.split())
TOWER_PALETTES=[('e2e0d9','f7f2e6','556377','e9e8e4'),('ae6b55','e5d3b4','754737','ece6d8'),('d6ae82','ecd5b5','836047','e4d1bb')]
def palette(uid):
    for j,group in enumerate((WHITE,RED,OCHRE)):
        if uid in group:return TOWER_PALETTES[j],j
    return None
def house(b):
    uid=b['id'][:8]
    if uid in BANK:return 'c9d0d0'
    if uid in CLASSROOM:return ('e5dfcf','e3d3bd','eddccc','cebcae')[int(uid[:3],16)%4]
    if uid in PLAIN:return ('dcdfdd','d4d6d3','c1c9cc','dfdfda')[int(uid[:3],16)%4]
    return None
def adjust(uid,typ,floors,h,front,source,roof):
    k=uid[:8]
    for group,title in [(RED,'00:26 暖红住宅'),(WHITE,'00:28、00:30 浅色楼群'),(OCHRE,'00:57、01:05 黄棕高层')]:
        if k in group:
            f=group[k]
            return 'tower',f,round(f*3.013+1.36,2),False,'E18 '+title+' · 高度、分栋、机房估计',0
    if k in BANK:
        f=1 if k not in ('1e327bf8','f220d9bc','1bce1d83','7e072dfc') else 2
        return 'public',f,round(3.66*f+.86,2),False,'E18 00:28、00:36、01:09 河侧平顶低房 · 轮廓对应推测',0
    if k in CLASSROOM:
        f=4 if k in BLUE else 3
        return 'public',f,round(3.975*f+.64,2),False,'E18 00:36 跑道两侧多层与蓝色大顶 · 仅表现外部',0
    if k in PLAIN:
        return 'flat',6,19.36,False,'E18 00:52、00:57 灰白板楼 · 以水弯和中原路估分组',0
    return typ,floors,h,front,source,roof
def ledger(builds,misses):
    chosen=[b for b in builds if b['guess'].startswith('E18')]
    used={b['id'][:8] for b in chosen}
    assert not (set(RED)|set(WHITE)|set(OCHRE)|PLAIN|CLASSROOM|BANK)-used,sorted((set(RED)|set(WHITE)|set(OCHRE)|PLAIN|CLASSROOM|BANK)-used)
    assert any(r[0]==KEY for r in misses)
    dst=CITY/'edition01'/'沱滨南路观察.csv'
    with dst.open('w',encoding='utf-8-sig',newline='') as fp:
        out=csv.writer(fp)
        out.writerow(['来源编号','街区','位置东','位置南','类型','估计楼层','估计体高米','参考与推定'])
        for b in sorted(chosen,key=lambda b:b['g'].centroid.x):
            out.writerow([b['id'],b['block'],*pt(b['g'].centroid.coords[0]),b['kind'],b['floors'],b['h'],b['guess']])
        out.writerow([KEY,'E361',4049.8,2427.7,'露天方形广场','','','E18 00:52、00:54、00:57 与 '+SEASON+'。原轮廓中间可见小型基座，四周铺地连步道，取消该处推测屋顶与封闭墙体。'])
        for i,(p,w,l,n) in enumerate(RUNS):
            out.writerow([OVAL1 if i==0 else 'E18-east-oval','E369',*pt(p),'红色环形跑道','','','E18 00:36 与 '+SEASON+f'。约 {w:g} × {l:g} 米，未核实道数、划线及用途。'])
    print('E18',len(chosen),'grouped buildings, 2 tracks, plaza correction')
WEST_AXIS=LineString([(3963.,2254.),(4050.,2428.),(4107.,2558.)])
EAST_AXIS=LineString([(4177.,2567.),(4308.,2494.),(4423.,2426.),(4378.,2240.)])
GREEN1=WEST_AXIS.buffer(86.,quad_segs=10)
GREEN2=EAST_AXIS.buffer(93.,quad_segs=10)
def space(w):
    bases={b['id'][:8]:b['g'] for b in w['land'] if b['id'][:8] in (SIDE1,SIDE2)}
    coast=GREEN1.intersection(bases[SIDE1]).union(GREEN2.intersection(bases[SIDE2]))
    return coast.difference(w['water']).difference(w['surface']['bed'])
RESERVE=sh.union_all([GREEN1,GREEN2,ATHLETICS.buffer(2.5)])


