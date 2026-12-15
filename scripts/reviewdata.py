"""Build the offline source comparisons and co-registered views from one
version of the city. Photographs are not copied or packaged. Inputs are
release clips, original diagnostic drawings, and QA-game/Blender frames.
"""
from geo import *
import re,os,shutil,csv,hashlib,collections,sys,math,statistics
from shapely import STRtree
from plan import worlddata
from get_eastasia import subset
from PIL import Image
QA=Path(os.environ['APPDATA'])/'Yongcheng/TwinTown/QA_01'
PAGES=ROOT/'scripts/pages'
REF=ROOT/'01_reference'
def data(path,variable,doc):path.write_text('const '+variable+'='+json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':'))+';\n',encoding='utf-8')
def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def savecsv(path,headers,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f);out.writerow(headers);out.writerows(rows)
def fileset(label,count):
    folder=QA/label
    test=load(folder/'results.json')
    assert not test['failures'] and test['shot_count']==count and len(test['rows'])==count
    assert all(r['eye_error_m']<.002 and r['angle_error_rad']<.0016 for r in test['rows'])
    return folder,test
def refs():
    items={}
    doc=(REF/'实景与依据.md').read_text('utf-8-sig')
    for row in doc.splitlines():
        if not re.match(r'^\|(?:[WEL]\d\d|S2)\|',row):continue
        cells=row[1:-1].split('|')
        code,title,notes,limit=cells[:4]
        links=re.findall(r'\[([^\]]*)\]\((https?://[^)]+)\)',title)
        text0=re.sub(r'\[([^\]]*)\]\((https?://[^)]+)\)',r'\1',title)
        items[code]=dict(title=text0,links=links,notes=notes,limit=limit)
    return items
def geometry(g):
    return [np.round(sh.get_coordinates(g),2).tolist()]
def polygon(g):
    return [[*geometry(v.exterior),*[geometry(hole)[0] for hole in v.interiors]] for v in parts(g)]
def savepng(source,dest,sz=None):
    dest.parent.mkdir(exist_ok=True,parents=True)
    with Image.open(source) as im:
        im.load()
        assert im.mode in ('RGB','RGBA') and max(a[1]-a[0] for a in im.getextrema()[:3])>14
        if sz:assert im.size==sz,(source,im.size)
    if source!=dest:shutil.copyfile(source,dest)
def local_map(a,w,objects):
    street,stidx,hidx,orig_index,h0,source,eab=objects
    center=Point(a['xy']);radius=a['width']*.5
    x,z=center.coords[0]
    bounds=box(x-radius*1.42,z-radius,x+radius*1.42,z+radius)
    roadbed=w['surface']['bed']
    roads=[];raw=[];houses=[];primary=[]
    for n in sorted(stidx.query(bounds,predicate='intersects')):
        road=street[n]
        if road['subtype']!='road':continue
        for g in parts(bounds.intersection(road['g']),'LineString'):raw.append([int(n),geometry(g)[0]])
    for r in w['roads']:
        if not bounds.intersects(r['g']):continue
        for s in parts(bounds.intersection(r['g']),'LineString'):
            roads.append([r['num'],r['w'],r['walk'],geometry(s)[0]])
    for k in sorted(hidx.query(bounds,predicate='intersects')):
        h=w['buildings'][k]
        if h['id']==a.get('uid'):continue
        houses.extend(polygon(h['g'].intersection(bounds)))
    for k in sorted(orig_index.query(bounds,predicate='intersects')):
        h=h0[k]
        if h['id']==a.get('uid'):continue
        primary.extend(polygon(h['g'].intersection(bounds)))
    chart=dict(roads=roads,raw=raw,buildings=houses,primary=primary,water=polygon(w['water'].intersection(bounds)),bed=polygon(roadbed.intersection(bounds)))
    if a['kind']=='楼体':
        b=next(b for b in w['buildings'] if b['id']==a['uid'])
        chart['old']=polygon(source.get(a['uid'],eab.get(int(a['uid'].split('-')[-1])) if '-EAB-Shangqiu-' in a['uid'] else None))
        chart['new']=polygon(b['g'])
        if a['eab']>=0:chart['eab']=polygon(eab[a['eab']])
    else:
        connectors={t['id']:t['g'] for t in records('connector')}
        chart['nodes']=[pt(connectors[uid].coords[0]) for uid in a['source_nodes']]
    return chart
def audit(label):
    dst=REVIEW/'抽查';photo=dst/'游戏'
    folder,test=fileset(label,80)
    w=worlddata();street=records('segment');structures=records('building')
    s=STRtree([r['g'] for r in street]);h=STRtree([b['g'] for b in w['buildings']]);o=STRtree([b['g'] for b in structures]);ids,g=subset()
    objects=(street,s,h,o,structures,{b['id']:b['g'] for b in structures},{int(k):v for k,v in zip(ids,g)})
    result=load(dst/'逐项数据.json')
    first={r['序号']:r for r in table(REF/'抽查复核.csv')}
    revised={r['序号']:r for r in table(REF/'抽查复看.csv')}
    assert first.keys()==revised.keys() and len(first)==40
    compare=[];rows=[];stats={}
    for i,a in enumerate(result):
        m=a['id'][:3];kind=a['kind']
        assert a['id']==test['rows'][i]['id']
        shot=a['id']+'_day.png'
        savepng(folder/shot,photo/shot,(1280,720))
        a['photo']='游戏/'+shot
        a['round1']=first[m][kind+'读图']
        a['round2']=revised[m][kind+'复看']
        a['todo']=first[m]['待复核']
        if m=='E04':a['todo']='E06 支持街具类型。初估十一层，二次改估二十五层，需独立核对立面层数。'
        a['chart']=local_map(a,w,objects)
        compare.append([a['id'],'老城' if a['zone']=='W' else '新城',kind,a['title'],a['reference'],a['round1'],a['round2'],a['todo'],a.get('block',''),a.get('uid',''),a.get('orig_f',''),a.get('floors',''),a.get('iou',''),a.get('eab_iou',''),','.join(map(str,a.get('miss',[]))),','.join(map(str,a.get('added',[]))),a['photo']])
        if i%20==0:print('review',i,a['id'],flush=True)
    for z in ['W','E']:
        s=[a for a in result if a['zone']==z]
        j=[a for a in s if a['kind']=='路口'];b=[a for a in s if a['kind']=='楼体']
        stats[z]=dict(j=len(j),b=len(b),same=sum(not (a['miss'] or a['added']) for a in j),missing=sum(len(a['miss']) for a in j),added=sum(len(a['added']) for a in j),changed=sum(a['orig_f']!=a['floors'] for a in b),iou=round(statistics.median(a['iou'] for a in b),4),cut=sum(bool(a['cut']) for a in b),eab_overlap=sum(a['eab_iou']>.94 for a in b))
    savecsv(dst/'复看与差异.csv',['抽查号','区域','类别','位置','依据','初看','复看','现实待查','街区','轮廓号','初估层数','现估层数','与采用源交并比','与EAB最大交并比','相对源少用号','额外补号','游戏画面'],compare)
    dump(dst/'抽查汇总.json',stats,True)
    data(dst/'对照.js','YC',{ 'rows':result,'summary':stats,'references':refs(),'engine':test['version']})
    shutil.copyfile(folder/'results.json',dst/'实拍机位检查.json')
    if (PAGES/'audit.html').exists():shutil.copyfile(PAGES/'audit.html',dst/'index.html')
    print('Audit',stats,flush=True)
def paired(label,draft=False):
    dst=REVIEW/'机位'
    shots=load(dst/'cameras.json');refs0=refs()
    notes={r['机位']:{'day':r['日间'],'dusk':r['暮色']} for r in table(REF/'机位复看.csv')}
    if not draft:assert set(notes)=={a['id'] for a in shots},'Missing view notes'
    folder,test=fileset(label,len(shots)*2)
    flags=0
    def preview(src,sub,id):
        p=dst/'缩略图'/sub;p.mkdir(exist_ok=True,parents=True)
        with Image.open(src) as im:
            im.thumbnail((390,222),Image.Resampling.LANCZOS)
            im.convert('RGB').save(p/(id+'.jpg'),quality=88,optimize=True)
    for i,a in enumerate(shots):
        code=a['id'];a['shots']={}
        a['review']=notes.get(code,{})
        for j,key in enumerate(('day','dusk')):
            row=test['rows'][2*i+j]
            assert row['id']==code and row['light']==key
            assert abs(float(row['fov'])-a['fov'])<.001
            src=folder/(code+'_'+key+'.png')
            a['shots'][key]=row
            dest=dst/'游戏'/src.name
            savepng(src,dest,(1920,1080))
            preview(dest,'游戏',src.stem)
            other=dst/'Blender'/src.name
            if not draft or other.is_file():
                savepng(other,other,(1920,1080))
                preview(other,'Blender',src.stem)
                flags+=1
        a['tags']=list(dict.fromkeys(re.findall('[WEL][0-9][0-9]|S2',a['reference'])))
    checks=table(REVIEW/'照片比对/W07.csv')
    data(dst/'对照.js','YC',dict(views=shots,references=refs0,gate=checks,info=dict(id=label,game=test['version'],device=test['gpu'],passes=flags)))
    shutil.copyfile(folder/'results.json',dst/'相机检查.json')
    shutil.copyfile(REF/'机位复看.csv',dst/'机位复看.csv')
    if (PAGES/'pairs.html').exists():shutil.copyfile(PAGES/'pairs.html',dst/'index.html')
    print('Games',len(shots)*2,'Blender',flags,'references',sorted(refs0),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='audit':audit(sys.argv[2])
    elif sys.argv[1]=='paired':paired(sys.argv[2],'--prep' in sys.argv)
    else:raise ValueError('audit or paired')
