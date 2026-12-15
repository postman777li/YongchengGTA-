"""Check the adopted footprint ledger against five Sentinel-2 observations.
Re-run before coverage.py after changing the project layout. This is a
screening exercise. A bright area is not sufficient evidence for a building.
"""
from landcheck import *
from rasterio.features import rasterize
from affine import Affine
from scipy import ndimage as nd
from architecture import worlddata
from shapely import STRtree
from collections import Counter
import json
SAMPLE=['E396','E002','L006','L001','L009','E344','E311','E377','E389','L004','W038','E001','E414']
REVIEW0=REVIEW/'覆盖'
SNAPS=ROOT/'work/shots'
NOTES={
    'E396':'南侧大块地在八月高绿，六月亮面多，疑为季节性耕作。主街对面 E381 另有成片浅色小屋。',
    'E002':'北界切过成排亮斑。五月、八月和十一月有重复朝向的浅色长屋面及北侧短影，结合路口作估绘。',
    'L006':'桥西有连续深色水面，近桥台为绿地。天光和树影影响水线分割。',
    'L001':'环岛西北侧与沟渠、树带相连，东缘小片亮面用途难辨。',
    'L009':'桥东和水面的相邻狭地夏季高绿，未见连续密集屋顶。',
    'E344':'东缘南北路外的条带。亮面靠近东西路口及中段，需补查独立小屋或路面施工。',
    'E311':'东缘道路以东狭地，树带在多个日期可见，局部亮面难分辨。',
    'E377':'东南边界贴着南北道路外缘，含路肩和绿带，狭长亮带随道路延伸。',
    'E389':'东南路旁边界狭带，八月高绿，零星亮点与路面相连。',
    'L004':'联络线环岛附近小块。路面和分隔带相混，未据亮度增加房屋。',
    'W038':'老城东出口旁小三角，北部绿地随季节变化。亮点集中于路对面。',
    'E001':'新城北边界与道路交叠后的狭条，像元混合明显，没有足够依据单列建筑。',
    'E414':'南界小三角，季节性绿地，邻近简易道，未见大型连片屋顶。'
}
def savecsv(p,header,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
def panel(w):
    # Work on the native 10 m Sentinel grid, using its own UTM transform.
    a,tf=band(SITES[0],'red')
    x,z=local_grid(a,tf)
    mask=(x>-5650)&(x<7170)&(z>-5410)&(z<4080)
    vr,uc=np.nonzero(mask)
    a0=vr.min();a1=vr.max()+1;b0=uc.min();b1=uc.max()+1
    crop=np.s_[a0:a1,b0:b1]
    x=x[crop];z=z[crop]
    tr=tf*Affine.translation(b0,a0)
    def project_a(geom):
        return sh.transform(geom,lambda xy:np.stack(T.transform(*ll(xy[:,0],xy[:,1])),axis=1))
    def draw(records,v='uint8'):
        return rasterize(((project_a(g),i) for g,i in records if not g.is_empty),out_shape=x.shape,transform=tr,dtype=v)
    units=w['blocks']
    ids=draw(((b['g'],i+1)for i,b in enumerate(units)),'int16')
    water=draw([(w['water'],1)])>0
    road=draw([(w['surface']['bed'],1)])>0
    houses=draw([(b['g'],1)for b in w['buildings']])>0
    near=nd.distance_transform_edt(~houses)
    alltime={}
    rows=[];table={}
    work=ids>0
    for stamp in sorted(SITES):
        def same(k):
            f,tf0=band(stamp,k)
            if tf0==tf:return f[crop].astype('f')
            return sample(stamp,k,x,z).astype('f')
        red,green,blue,nir,scl,swir=[same(k) for k in ('red','green','blue','nir','scl','swir16')]
        val=(red>0)&(nir>0)&np.isin(scl,[2,4,5,6,7])
        vv=(nir-red)/np.maximum(nir+red,1.)
        wet=(green-swir)/np.maximum(green+swir,1.)
        ww=val&((scl==6)|((wet>.12)&(nir<1450.)))
        veg=val&(vv>.46)&~ww
        bright=val&(red>=1480)&(vv<.28)&~ww
        lit=(red*.385+green*.357+blue*.258)
        alltime[stamp]=(bright,ww,veg,lit,vv)
        counts=np.bincount(ids.ravel(),minlength=len(units)+1)
        def count(a):return np.bincount(ids[a],minlength=len(units)+1)
        oks=count(val)
        cats=[count(t) for t in (veg,ww,bright)]
        for i,b in enumerate(units,1):
            row=[counts[i],oks[i],*[round(100.*t[i]/max(1,oks[i]),1) for t in cats]]
            rows.append([b['id'],stamp,*row])
            table.setdefault(b['id'],{})[stamp]=row
    keep=np.zeros(x.shape,'uint8')
    for bright,ww,veg,lit,vv in alltime.values():
        keep+=(bright&(lit>1580.)&(vv<.24)).astype('u1')
    # Sun angles in the late autumn image point slightly east of south.
    # Compare strong north-side darkening with the summer response. Water
    # and mapped carriageways are excluded. Roof candidates require manual review.
    dark=alltime['20261129'][3]
    summer=alltime['20260831'][3]
    winter_low=(dark<728.)&(dark<summer*.671)&~water&~road
    signal=nd.maximum_filter(winter_low,size=3)
    shadows=np.zeros(x.shape,'uint8')
    for k in range(1,10):
        shadows+=np.roll(signal,(k,round(k*.247)),(0,1))
    hot=work&~water&~road&(near>1.8)&(keep>=3)
    groups=nd.label(nd.binary_dilation(hot,iterations=2))[0]
    clumps=[]
    for num,sl in enumerate(nd.find_objects(groups),1):
        region=(groups[sl]==num)&hot[sl]
        if np.count_nonzero(region)<14:continue
        x1=x[sl][region];z1=z[sl][region];s=shadows[sl][region]
        codes=Counter(units[i-1]['id'] for i in ids[sl][region])
        key=codes.most_common(1)[0][0]
        bds=[int(v) for v in (x1.min(),z1.min(),x1.max(),z1.max())]
        shaded=int((s>=2).sum());n=len(s)
        clumps.append((key,n,shaded,*bds,round(n**.635*(shaded/max(1,n)+.076),3)))
    clumps.sort(key=lambda v:-v[-1])
    savecsv(ROOT/'work'/'roof_screen_current.csv',['街区','多期亮面','暗边数','东0','南0','东1','南1','观察权重'],clumps)
    print('Candidates',len(clumps),[v[:3]for v in clumps[:18]])
    dst=ED/'多时相地表抽查.csv'
    savecsv(dst,['街区','日期','像元中心数','可用像元数','高植被比例%','疑似水面比例%','亮面比例%'],rows)
    savecsv(REVIEW0/'空地季相.csv',['初版街区','日期','中心数','可用数','高植被%','疑似水面%','亮面%','判读'],[r+[NOTES[r[0]]] for r in rows if r[0] in SAMPLE])
    print('13 summer check',[(k,table[k]['20260831'])for k in SAMPLE])
    return clumps
if __name__=='__main__':
    panel(worlddata())

