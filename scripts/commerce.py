"""Checked street blocks, keeping named destinations separate from shops.
The survey doesn't resolve individual stalls. Dimensions inside the original
mall envelope are estimates and remain identifiable in the exported ledger."""
from geo import *
from mesh import off
from avenue_plan import D,pad,assign

YF=(5184.8,-2437.)
PARK0=(4838.,-2904.)
PARK_D=(-.108,.99415)
ROWS=('station_hall','spring_lane','market_lane','yifeng_hotel','yifeng_south','furniture','furniture_hall','furniture_entry')
def reserves():
    return [pad((3236.,-749.),D,184.,163.),box(-3626.,-701.,-3521.,-522.),pad(off(YF,D,0,-42),D,151,411),pad(PARK0,PARK_D,201,248),
            pad((5769.,-1829.1),(.02,.9998),98,40),pad((5197.,-2973.2),D,42,29),
            pad((4328.,1660.),D,67,51),pad((4530.,-1157.),D,62.,103.),
            pad((4547.,-1558.),D,53.,71.),pad((4599.,-1562.),D,131.,62.),pad((4562.,-1497.),D,52.,68.)]
def prepare(w):
    from avenue_plan import assign
    for a in w['land']:
        if a['id'][:8]=='149ef8bf':
            a.update({'class':'park','name':'凤舞广场','match':'团结西路北侧广场绿地。外轮廓沿用原地块。'})
        elif a['id'][:8]=='3a868250':
            a.update(name='欧蓓莎国际商城',match='家居建材市场用地与公开地址比对')
    out=[]
    for b in w['buildings']:
        uid=b['id'][:8]
        if uid=='19e77bba':
            # This single footprint sealed off over four hectares of retail
            # alleys. Repartition the footprint, leaving pedestrian lanes open.
            for j,(z,depth) in enumerate([(-137.,28.),(-95.,25.),(-54.,26.),(-13.,27.),(29.,27.),(72.,27.),(126.,52.)]):
                for i,(x,width) in enumerate([(-36.,53.),(36.,53.)]):
                    wing=pad(off(YF,D,x,z),D,width,depth)
                    assert b['g'].covers(wing)
                    rec=dict(b,id='yf%02d%02d00-'%(j,i)+b['id'],source_footprint=b['id'],g=wing,roof=False,kind='office')
                    if j==6:
                        assign(rec,'yifeng_south','创本活力城',5,21.7)
                    else:
                        assign(rec,'market_lane','亿丰广场',3 if i==0 or j>1 else 4,13.74 if i==0 or j>1 else 17.15)
                    rec['guess']='亿丰广场范围内的铺排、巷道及层数按公开资料估计'
                    out.append(rec)
            w['land'].append({'id':'yc-v2-yifeng','name':'亿丰广场','class':'retail','g':pad(off(YF,D,0,-45),D,150,412),'match':'中原北路西侧，内部格局估算'})
            continue
        if uid=='1989698b':
            assign(b,'yifeng_hotel','英顿酒店')
        elif b['block']=='E143' and b['g'].area>146 and uid not in ('14f478b7','2fef4bc3','7ee1ca80'):
            if uid=='a752cad7':assign(b,'furniture_hall','欧蓓莎国际商城',4,18.94)
            elif uid=='39120bdb':assign(b,'furniture_entry','欧蓓莎国际商城')
            elif b['floors']>=3:assign(b,'furniture','欧蓓莎国际商城')
        out.append(b)
    # Retain each extra fragment as an estimate. The old satellite outline
    # missed the low shop row in front of Shanghai Chuntian's residential slabs.
    source={b['id'][:8]:b for b in out}
    for key,p,u,v,h,levels,src,style,name in [
          ('yc2bus01',(4535.,-1191.),44.,12.74,8.63,2,'83c32211','station_hall','永城客运站'),
          ('yc2spr01',(4602.,-1573.45),116.,15.76,11.81,3,'38675e39','spring_lane','上海风情街'),
          ('yc2spr02',(4531.11,-1558.),12.,54.,11.82,3,'38675e39','spring_lane','上海风情街'),
          ('yc2spr03',(4606.33,-1512.),68.,17.,12.53,3,'38675e39','spring_lane','上海风情街')]:
        rect=pad(p,D,u,v)
        assert rect.distance(w['surface']['asphalt'])>2.15
        assert not any(rect.intersects(k['g']) for k in out),key
        b=dict(source[src],id=key,g=rect,name=name,kind='office',roof=False,cut=False,front=True,
                cnbh=None,gbhm_px=0,gbhm_med=None,gbhm_p80=None,before_f=None)
        assign(b,style,name,levels,h)
        b['guess']='公开位置参考后补足的低层门面，轮廓及楼高均为估计'
        out.append(b)
    w['buildings']=out

