"""A manually selected supplement from the EAB vector layer.
Source numbers below refer to the Shangqiu .shp records, never to private
addresses. No new surface is extended across a carriageway or over water.
"""
from geo import *
from shapely.strtree import STRtree
import csv
from height_review import sample
from get_eastasia import subset
SELECT={
    '工业组团的独立大跨轮廓，北侧小体量留缝':(1654508,),
    '西北条形体量，退开西侧旧轮廓':(1597571,),
    '商用地折角，限主面':(1546952,),
    '牌坊街后排，舍临街小面与样板开间错开':(1594041,),
    '靠近道路，退至人行带外':(1594599,1605311,1594609,1603660,1597370,1593749,1595616,1598161,1589597,1597257,1592282,1595055,1595151,1608111,1538308,1605128,1594953,1616425,1594020),
    '防止横跨支路，保留沿线较大部分':(1610236,1610220,1614012,1613732,1593636,1613874,1603680,1608878),
    '沿沟轮廓，退至水岸外':(1594171,1594001,1594627,1594164),
    '保留短边或条形主面':(1603283,1616765,1600506,1600412,1615300),
    '横向窄路一侧，层数按区域估计':(1615336,1613522,1614811,1615383,1615368,1615360,1613494),
}
NONSELECT={
 1603575:'沿平直界线的孤立长面，未有非空高度像元',1603571:'沿平直界线分布，相邻几面均缺乏高度信息',
 1603583:'同组沿线孤立面，仅一像元',1603579:'横跨沟渠，无原始桥标',1603568:'窄边紧邻同组直线',1610587:'折面与多条路和相邻屋面相交',
 1600234:'狭长双幅道路之间，无非空高度像元',1600226:'中央带内，非空高度点稀少',
 1593662:'与牌坊街开间重叠，横跨水面',1593680:'牌坊街转角已建，退路后易重复',
 1613671:'已纳入 E07 独立调整，保留原编号',
}
def supplementation(primary,extras,surface,water,manual):
    ids,geo=subset()
    which={int(n):i for i,n in enumerate(ids)}
    all0=[r['g'] for r in primary+extras]
    index=STRtree(all0)
    selected={int(n):why for why,seq in SELECT.items() for n in seq}
    source=list(csv.DictReader((ROOT/'01_reference'/'缺楼初查.csv').open(encoding='utf-8-sig')))
    flags={int(q['EAB源号']):q for q in source}
    assert set(selected).issubset(flags)
    avoid=STRtree([surface['bed'],water,manual])
    adopt=[];rows=[];chosen=[]
    for n,note in selected.items():
        orig=geo[which[n]]
        piece=mainpart(orig)
        q=piece
        for j in index.query(q,predicate='dwithin',distance=.49):
            q=mainpart(clean(q.difference(all0[j].buffer(.48,quad_segs=2))))
        for j in avoid.query(q,predicate='dwithin',distance=.58):
            x=sh.clip_by_rect(avoid.geometries[j],*piece.buffer(5).bounds)
            q=mainpart(clean(q.difference(clean(x).buffer(.48,quad_segs=2))))
        for old in chosen:
            if q.distance(old)<.48:q=mainpart(clean(q.difference(old.buffer(.48,quad_segs=2))))
        if q.is_empty:continue
        # Remove spurs less than a metre wide, retaining the base alignment.
        e=q.buffer(-.55,join_style='mitre').buffer(.55,join_style='mitre')
        q=mainpart(q.intersection(e)).simplify(.075)
        if q.area<54. or q.area/orig.area<.431 or q.buffer(-2.28).is_empty:continue
        chosen.append(q)
        adopt.append((n,orig,q,note))
    heights=sample([q for n,g,q,note in adopt])
    made=[]
    for (n,orig,g,note),read in zip(adopt,heights):
        if read[0]<2 and read[4]<4:continue
        uid='b'+str(n)+'-EAB-Shangqiu-'+str(n)
        made.append(dict(id=uid,g=sh.orient_polygons(g),name='',**{'class':'building'}))
        rows.append([n,uid,flags[n]['街块'],*pt(g.centroid.coords[0]),round(orig.area,2),round(g.area,2),int(read[0]),round(read[1],2),note,'估算，今天的用途和留存待查'])
    ok={v[0] for v in rows}
    for k,flag in flags.items():
        if k in ok:continue
        msg=NONSELECT.get(k) or ('裁切后过窄、面积或高度支持不足' if k in selected else '高度样本少或靠近水路、边界' if int(flag['高程像元'])<=1 else '与道路或已采用体量冲突，保留为空地或现有模型')
        rows.append([k,'',flag['街块'],flag['东向m'],flag['南向m'],flag['面积㎡'],0,flag['高程像元'],flag['中位m'],msg,'本轮未新增'])
    with (CITY/'edition01'/'缺楼补绘.csv').open('w',newline='',encoding='utf-8-sig') as fd:
        o=csv.writer(fd)
        o.writerow(['EAB源号','新增轮廓号','初查街块','东向m','南向m','原面积㎡','新增面积㎡','采用面或候选面中像元','中位估高m','处理','状态'])
        o.writerows(rows)
    print('EAB review: adopted',len(made),'of',len(rows),'additional footprints',flush=True)
    return made
if __name__=='__main__':
    from plan import worlddata,MANUAL_CLEAR
    import east_survey
    w=worlddata();primary=records('building')
    rows=supplementation(primary,east_survey.supplemental(primary),w['surface'],w['water'],MANUAL_CLEAR)
    facades=STRtree([v['g'] for v in getgeo(CITY/'edition01'/'frontage.geojson')])
    print('Conflicts:',[(p['id'],list(facades.query(p['g'],predicate='intersects'))) for p in rows if len(facades.query(p['g'],predicate='intersects'))])
