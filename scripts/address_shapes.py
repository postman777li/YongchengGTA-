"""Match street-facing meshes to map footprints and proximity labels."""
from streetfront import pt,mainpart
BIND={
    '城市之星 · 弧形楼':'永城希尔顿欢朋酒店','城市之星 · 南圆楼':'城市之星',
    '城市之星 · 北圆楼':'城市之星','观湖壹号组团':'观湖壹号','创本城市之星':'城市之星','聚客隆':'聚客隆时尚生活广场',
    '永城市第一高级中学 · 教学楼':'永城市第一高级中学','一高沿街配房':'永城市第一高级中学',
    '一高运动场看台':'一高运动场','一高校内场馆':'一高运动场','金博大广场':'金博大购物广场',
    '活动中心':'芙蓉里','1号楼':'芙蓉里','2号楼':'芙蓉里','3号楼':'芙蓉里'
}
GUIDE={
    '中央名邸六期':'体育馆北，交通路西。按地名与屋顶估绘，范围及楼高待核。',
    '观湖壹号':'交通路以东，南侧多为浅石材坡顶多层楼，往北有高层。',
    '第一公馆':'欧亚路南，牡丹路东。东侧为凤凰国际花园。',
    '凤凰国际花园':'欧亚路南侧，东邻博学路。隔路可见一高。',
    '永城市第二小学':'南门临卓然路，北面是站南路。可搜电教巷6号。',
    '永城市第五初级中学':'芒砀路，状元府邸以南，三小在西侧。',
    '永城市第三小学':'东邻电业局明珠小区。往东到芒砀路是五中。',
    '永城职业学院':'沱滨东路北侧，西接文德街。十三小在西北。',
    '上海春天':'雪枫北路东。往北穿过花园可到上海风情街。',
    '农业嘉苑':'欧亚路南，铁北一巷西。南面是雪枫路客运站。',
    '金桂园':'建设路与中原北路一带，向南经过翰豪国际。',
    '永城市第一高级中学':'欧亚路北。过石桥见红白教学楼，北边是运动场。',
    '幸福里三期':'欧亚路北，牡丹路东。再往东是一高。'
}
def attach(w,entries):
    names={r['name']:r for r in entries}
    for b in w['buildings']:
        if not b.get('facade2') and b['kind']!='business':continue
        item=names.get(BIND.get(b['name'],b['name']))
        if item is None:continue
        g=mainpart(b['g'])
        p=g.centroid if g.contains(g.centroid) else g.representative_point()
        footprint=[pt(v,1) for v in g.simplify(.38).exterior.coords[:-1]]
        if len(footprint)<3:continue
        item.setdefault('shapes',[]).append([pt(p.coords[0],1),b['floors'],round(b['h'],1),footprint])
    for entry in entries:
        if entry['name'] in GUIDE:entry['desc']=GUIDE[entry['name']]
        if entry['name']=='创本天玺与云玺':
            entry['shapes']=[v for v in names['城市之星']['shapes'] if v[1]>20]
        rows=entry.get('shapes',[])
        if not rows:continue
        heights=sorted([v[1] for v in rows if v[1]>=3] or [v[1] for v in rows])
        # Ignore sheds and map outliers. 'Typical' is the 10th to 90th
        # percentile among modelled volumes, not a count of residential units.
        a,b=heights[round((len(heights)-1)*.1)],heights[round((len(heights)-1)*.9)]
        if entry['name']=='城市之星':a,b=4,25
        if entry['name']=='中央名邸六期':a,b=min(heights),max(heights)
        entry['levels']=str(a) if a==b else str(a)+'–'+str(b)
    print('street addresses with footprints',sum(int('shapes' in e) for e in entries),sum(len(e.get('shapes',[])) for e in entries))

