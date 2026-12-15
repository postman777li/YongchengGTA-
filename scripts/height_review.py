"""Read GBHM centimetres in the roof interior and in a narrow buffer.
Gaps are left explicit. Grid values are surface estimates. A mixed pixel is
not a storey count. Use E07 and W12 *group* estimates as qualitative checks.
"""
from geo import *
import rasterio
from shapely import STRtree
import csv
from collections import Counter,defaultdict
def sample(geoms):
    with rasterio.open(CITY/'raw'/'GBHM'/'yc_gbhm.tif') as ds:
        assert ds.crs.to_epsg()==4326 and ds.nodata==0 and ds.transform.is_rectilinear
        a=ds.read(1)
        row,col=np.where(a>0)
        x,z=local(ds.transform.c+(col+.5)*ds.transform.a,ds.transform.f+(row+.5)*ds.transform.e)
        step_x=ds.transform.a*SX;step_z=ds.transform.e*SZ
        print('GBHM pixel size',round(step_x,3),round(step_z,3),'m, observed',len(row),flush=True)
    node=sh.points(x,z)
    index=STRtree(node)
    vals=a[row,col].astype('f4')*.01
    inside=index.query(geoms,predicate='covers')
    near=index.query(geoms,predicate='dwithin',distance=4.4)
    def stats(ii):
        # Keep the 80th percentile so only a group of 10m pixels may
        # raise a larger roof. A single noisy maximum is not sufficient.
        counts=np.bincount(ii[0],minlength=len(geoms))
        values=vals[ii[1]]
        order=np.lexsort((values,ii[0]))
        items=np.where(counts)[0]
        start=(counts.cumsum()-counts)[items]
        mat=np.zeros((len(geoms),4))
        mat[items,0]=counts[items]
        for j,t in enumerate((.5,.8,1.),1):
            frac=(counts[items]-1)*t
            q=frac.astype(int)
            q0=values[order[start+q]]
            q1=values[order[start+np.ceil(frac).astype(int)]]
            mat[items,j]=(q0+(frac-q)*(q1-q0)).round(2)
        return mat
    return np.concatenate([stats(inside),stats(near)],axis=1)
def inspect():
    from plan import worlddata
    import east_survey as east,west_survey as west
    w=worlddata();build=w['buildings']
    groups=defaultdict(list)
    z=sample(np.array([b['g'] for b in build],dtype=object))
    examples=[]
    for b,h in zip(build,z):
        uid=b['id'][:8];floors=b['floors']
        if b['block']=='FAR':continue
        un='E07' if uid in east.FACADES else 'W12' if uid in west.ROW_FLOORS else b['zone']
        g=b['g']
        grp=un+('a' if floors<=3 else 'b' if floors<=7 else 'c' if floors<=12 else 'd' if floors<20 else 'e')
        rec=[b['h'],b['cnbh'],*h]
        groups[grp].append(rec)
        if un=='E07' and floors>8 or b['kind'] in ('gov','arena'):examples.append((b['block'],uid,int(g.area),floors,*[round(float(x),2) for x in rec]))
    for k,v in sorted(groups.items()):
        print(k,len(v),np.percentile(v,50,axis=0).round(1),'p90',np.percentile(v,90,axis=0).round(1))
    for ex in sorted(examples):print(*ex)
    print('by GBHM interior p80 bin, all E with area>=265')
    for a,b0 in zip((0,9,12,15,18,21,24,27,30,36,40),(9,12,15,18,21,24,27,30,36,40,50)):
        chosen=[b for b,h in zip(build,z) if b['block'][0]=='E' and b['g'].area>=265 and b0>h[2]>=a and h[0]]
        if not chosen:continue
        print(a,len(chosen),Counter(b['kind'] for b in chosen),np.percentile([[b['cnbh'],b['floors'],b['g'].area] for b in chosen],[20,50,80],axis=0).round(1).tolist())
    np.save(ROOT/'work/roofReview',z)
if __name__=='__main__':inspect()

def revise(b,values,breadth,length,space,siblings):
    """Regional morphology inference. Never modify manually authored heights.
    Require multiple valid pixel centres with support across the outline before
    using a high-rise template. The input estimates saturate on tall clusters.
    Local building spacing and compactness constrain the template choice.
    """
    f=b['floors'];h=b['h'];t=b['kind']
    if b['guess'] not in ('CNBH 区域估算','类型暂估'):return '独立调整，保留'
    if b['zone']!='E' or b['block']=='FAR':return '保留原估'
    if b['land'] in ('industrial','construction','school','kindergarten','hospital') or t not in ('tower','east','flat','office'):return '用途或体型未辨，保留'
    n,gm,gp,gx,n0,m0,p0,x0=values
    if (n<1 or n0<4):return '有效像元不足'
    g=b['g'];area=g.area
    if area<210 or breadth<8.15 or length<14.2 or area/(breadth*length)<.48 or breadth>39 or length>110 or area>2700:return '保留临街、过窄或大体量'
    # Count the interior twice. A buffer-only peak cannot set the silhouette.
    median=(gm*2+m0)/3.
    score=((gp*2+p0)/3.)*.56+median*.44
    c=b['cnbh'];to=0;rule=''
    if score>23.6 and median>22.4 and n0>=5 and (n>=2 or n==1 and n0>=6 and siblings>=1) and area>=244 and breadth>9.8 and length>=17.:
        if c>=15. or t=='tower' or (not c and n>=3 and score>=27) or median>28.9:
            # A dense group of similar high readings is more reliable than an
            # isolated crossing, especially next to a low podium or hall.
            severity=score+.19*(min(max(c if c>0 else 18.,13.),29.)-21.)
            if siblings<1:severity-=1.43
            if siblings>3:severity+=.43
            if space<2.:severity-=1.03
            if length>73.:severity-=1.28
            if severity>23.0:
                # E07 mid-rise and high-rise *types*. No measured floor count
                # can be derived by multiplying a 10 m pixel by a constant.
                target=np.interp(severity,[23,24.2,26.1,28.4,30.4,32.5,35.5,40.],[7,9,11,15,18,21,25,27])
                if siblings>=3 and 14.5<target<20:target=(target+18.)*.5
                if area<315 or breadth<11.4:target=min(target,14 if space>=4 else 10)
                if space<1.6 and area<415:target=min(target,10)
                if length>91:target=min(target,16.)
                if n<2:target=min(target,14.)
                if t=='office':target*=.88
                to=min((7,8,9,11,12,14,15,16,17,18,20,21,22,23,24,25,26,27),key=lambda e:abs(e-target))
                rule='双源高度与组团类型估算' if c else 'GBHM 与组团类型估算'
    if not to and score>16.2 and c>=12.6 and f<6 and length>25. and 9.<breadth<26. and n>=3 and area>=323 and (space>3.5 or length>40):
        if median>=17.4 and c>=13.8 and length>30:
            to=6 if score>=18.4 or c>=15.6 else 5
        elif median>=16.3:to=5
        rule='双源高度与多层条楼估算'
    if to<=f:return '留用原值'
    b['guess']=rule
    b['kind']='office' if t=='office' else 'tower' if to>=9 else 'flat'
    b['floors']=int(to)
    b['h']=round((3.65 if t=='office' else 3.055)*to+(.96 if b['front'] else .59),2)
    if to>=8:b['roof']=0
    return rule
def refine(buildings,folder=None):
    geoms=np.array([b['g'] for b in buildings],dtype=object)
    readings=sample(geoms)
    rect=sh.oriented_envelope(geoms)
    half=sh.length(rect)*.5
    breadth=(half-np.sqrt(np.maximum(0,half**2-4*sh.area(rect))))*.5
    length=half-breadth
    worth=np.where((sh.area(geoms)>152)&(breadth>7.1))[0]
    spaces=np.full(len(geoms),35.)
    close=STRtree(geoms[worth])
    i,j=close.query(geoms[worth],predicate='dwithin',distance=35.)
    diff=i!=j
    here=worth[i[diff]];there=worth[j[diff]]
    np.minimum.at(spaces,here,sh.distance(geoms[here],geoms[there]))
    high=np.where((sh.area(geoms)>220)&(breadth>9.5)&(readings[:,1]>22.)&(readings[:,2]>25.)&(readings[:,5]>22.))[0]
    cent=sh.centroid(geoms)
    i,j=STRtree(cent[high]).query(cent,predicate='dwithin',distance=134.)
    siblings=np.bincount(i[i!=high[j]],minlength=len(geoms))
    why=Counter();changes=[];rows=[]
    for i,(b,y) in enumerate(zip(buildings,readings)):
        before=b['floors'];h0=b['h']
        explanation=revise(b,y,breadth[i],length[i],spaces[i],siblings[i])
        why[explanation]+=1
        b['gbhm_px']=int(y[0])
        b['gbhm_med']=round(float(y[1]),2)
        b['gbhm_p80']=round(float(y[2]),2)
        b['before_f']=before
        if before!=b['floors']:changes.append((before,b['floors']))
        rows.append([b['id'],b['block'],b['cnbh'],int(y[0]),*map(lambda a:round(float(a),2),y[1:4]),int(y[4]),*map(lambda a:round(float(a),2),y[5:8]),round(float(breadth[i]),2),round(float(length[i]),2),round(float(spaces[i]),2),int(siblings[i]),before,h0,b['floors'],b['h'],explanation,b['guess']])
    if folder:
        with open(folder/'楼高比对.csv','w',encoding='utf-8-sig',newline='') as fp:
            cw=csv.writer(fp);cw.writerow(['来源编号','街块','CNBH平滑米','GBHM屋面像元数','GBHM中位米','GBHM八十分位米','GBHM最大米','扩4.4米像元数','扩区中位米','扩区八十分位米','扩区最大米','外包窄边米','外包长边米','近邻间距米上限35','134米内高值邻楼','调整前层','调整前米','调整后层','调整后米','处理','采用依据'])
            cw.writerows(rows)
    print('Height review',dict(why),'re-estimated',len(changes),'new tall',sum(a<9<=b for a,b in changes),'20+',sum(b>=20 for a,b in changes),flush=True)
    return rows

