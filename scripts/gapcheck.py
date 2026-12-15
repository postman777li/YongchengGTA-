"""Check adopted and temporarily empty land against the independent
distribution of EAB and the altimetry windows, before suggesting additions."""
from plan import *
from get_eastasia import subset
from height_review import sample
from pathlib import Path
OUT=REVIEW/'覆盖'
def scan():
    w=worlddata()
    bl=w['blocks'];shapes=[q['g'] for q in bl]
    # Use all original polygons, including clipped and excluded cases.
    source=records('building')
    raw=np.array([a['g'] for a in source])
    braw=STRtree(raw)
    k,geo=subset()
    cent=sh.point_on_surface(geo)
    i0=np.where(sh.contains(LIMIT,cent))[0]
    g=geo[i0]
    area=sh.area(g)
    pairs=braw.query(g,predicate='intersects')
    ai=sh.area(sh.intersection(g[pairs[0]],raw[pairs[1]]))
    cover=np.bincount(pairs[0],weights=ai,minlength=len(g))/np.maximum(.01,area)
    blocks=STRtree(shapes)
    empty=[b for b in bl if not b['count']]
    best=blocks.nearest(cent[i0])
    print('EAB in limit:',len(g),'under half copied into OV',len(g[cover<.5]),'below 5%',len(g[cover<.05]))
    fallback=np.where((cover<.25)&(area>25.))[0]
    selected=g[fallback]
    if len(selected):
        stat=sample(selected)
        hidden=sh.union_all([w['water'],w['surface']['bed'],MANUAL_CLEAR])
        used=sh.union_all([a['g'] for a in w['buildings'] if not (a['id'].startswith('b') and '-EAB-Shangqiu-' in a['id'])]+[a['g'] for a in getgeo(CITY/'edition01'/'frontage.geojson')])
        table=[]
        for ix,s in zip(fallback,stat):
            row=g[ix]
            uid=k[i0[ix]];code=bl[best[ix]]['id']
            a=row.difference(hidden).difference(used).area/row.area
            table.append([uid,code,*pt(row.centroid.coords[0]),round(row.area,2),round(cover[ix],4),round(a,3),round(s[0]),round(s[1],2)])
        table.sort(key=lambda r:-r[4]*r[6])
        write_csv(OUT/'补楼候选.csv',['EAB源号','街块','东向m','南向m','面积㎡','原始层重叠率','不冲突面积比例','高程像元','中位m'],table)
        print(len(table),'EAB only >25m², clean >70%',sum(1 for q in table if q[6]>.7))
        print('examples',table[:12])
    by=Counter([bl[i]['id'] for i in best])
    height=sample([b['g'] for b in empty])
    result=[]
    for b,s in zip(empty,height):
        idx=braw.query(b['g'],predicate='intersects')
        inside=sum(int(b['g'].contains(raw[j].representative_point())) for j in idx)
        reason='没有 EAB 轮廓，低分辨率高度像元不补绘建筑' if not by[b['id']] else '比对原始相交与排除清单，暂不自动补楼'
        result.append([b['id'],*pt(b['g'].centroid.coords[0]),b['area'],inside,by[b['id']],round(s[0]),round(s[1],2),reason])
    write_csv(OUT/'无楼街区对勘.csv',['街区号','东向m','南向m','面积㎡','OV原始代表点数','EAB代表点数','GBHM非空像元','非空中位m','观察'],result)
    print('blank sites',[(q[:8]) for q in sorted(result,key=lambda t:-t[3])[:21]])
    print('any EAB:',[q[0] for q in result if q[5]])
if __name__=='__main__':scan()
