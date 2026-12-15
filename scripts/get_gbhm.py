"""GBHM 10 m (Chen et al., doi:10.5281/zenodo.13285155, CC BY 4.0).
Check the publisher-provided archive checksum. Only the local metres-over-city
window is a source in the project, not the entire four-degree strip.
"""
import hashlib,json,os,re,shutil,subprocess,sys,time,requests,rasterio
from pathlib import Path
from pyproj import Transformer
from fetch_city import BOX
from rasterio.windows import from_bounds,Window
from geo import ROOT,CITY
BASE=ROOT/'work/downloads'
OUT=CITY/'raw'/'GBHM'
OUT.mkdir(exist_ok=True,parents=True)
def archive():
    md=BASE/'gbhm.json'
    if not md.exists():
        r=requests.get('https://zenodo.org/api/records/13285155',timeout=(24,68))
        r.raise_for_status()
        md.write_bytes(r.content)
    obj=json.loads(md.read_bytes())
    assert obj['metadata']['license']['id']=='cc-by-4.0'
    info=next(q for q in obj['files'] if q['key']=='GBH_lonA118.rar')
    dst=BASE/info['key']
    size=info['size']
    tmp=dst.with_suffix('.rar.part')
    def valid(p):
        if not p.exists() or p.stat().st_size!=size:return False
        with p.open('rb') as f:return 'md5:'+hashlib.file_digest(f,'md5').hexdigest()==info['checksum']
    if valid(dst):return dst,info
    for attempt in range(6):
        try:
            if valid(tmp):
                tmp.replace(dst)
                print('publisher checksum OK',info['checksum'])
                return dst,info
            n=tmp.stat().st_size if tmp.exists() else 0
            if n>=size:n=0
            with requests.get(info['links']['self'],headers={'Range':f'bytes={n}-'} if n else {},stream=True,timeout=(24,111)) as r:
                r.raise_for_status()
                if r.status_code==206:
                    if not r.headers['Content-Range'].startswith('bytes '+str(n)+'-'):raise IOError('invalid continuation range')
                else:n=0
                print(r.status_code,n,r.headers.get('Content-Length'),flush=True)
                start=time.time()
                with tmp.open('ab' if n else 'wb') as fd:
                    for blob in r.iter_content(1048576):
                        fd.write(blob)
                        if fd.tell()//1048576%32==0:
                            print('GBHM',fd.tell()//1048576,'MiB',round((fd.tell()-n)/(time.time()-start)/1048576,2),'MiB/s',flush=True)
        except (requests.RequestException,OSError) as exc:
            print('retrieval',exc,flush=True)
            time.sleep(5+5*attempt)
    if valid(tmp):
        tmp.replace(dst)
        return dst,info
    raise IOError('incomplete download')
def extract(dst,info):
    z=ROOT/'tools/7zip/7z.exe'
    if z.exists():
        s=subprocess.check_output([z,'l','-slt',dst],text=True,encoding='utf8',errors='replace')
        names=[a[7:] for a in s.splitlines() if a.startswith('Path = ')]
    else:
        s=subprocess.check_output(['tar.exe','-tf',dst],encoding='utf8',errors='replace')
        names=s.splitlines()
    print(names[:6],len(names),flush=True)
    name=next(a for a in names if re.search(r'latA0*3[0-3].*\.tif$',a,re.I))
    if not re.fullmatch(r'[-_a-zA-Z0-9.\\/]+',name) or '..' in name or name.startswith(('/','\\')):raise ValueError(name)
    print(name,flush=True)
    tif=BASE/Path(name).name
    if not tif.exists():
        if z.exists():subprocess.run([z,'e','-o'+str(BASE),dst,name,'-y'],check=True)
        else:
            with tif.with_suffix('.part').open('wb') as fd:subprocess.run(['tar.exe','-xOf',dst,name],stdout=fd,check=True)
            tif.with_suffix('.part').replace(tif)
    with rasterio.open(tif) as src:
        bbox=Transformer.from_crs(4326,src.crs,always_xy=True).transform_bounds(*BOX)
        print(src.crs,src.bounds,src.shape,src.dtypes,src.nodata,bbox)
        r=from_bounds(*bbox,transform=src.transform)
        w=Window(int(r.col_off)-45,int(r.row_off)-45,int(r.width)+92,int(r.height)+92)
        assert w.col_off>=0 and w.row_off>=0 and w.col_off+w.width<=src.width and w.row_off+w.height<=src.height
        m=src.read(1,window=w)
        print(m.shape,m.min(),m.max(),flush=True)
        with rasterio.open(OUT/'yc_gbhm.tif','w',driver='GTiff',width=m.shape[1],height=m.shape[0],count=1,crs=src.crs,transform=src.window_transform(w),dtype=m.dtype,nodata=src.nodata,compress='deflate',tiled=True) as op:op.write(m,1)
        (OUT/'source.json').write_text(json.dumps(dict(doi='10.5281/zenodo.13285155',license='CC BY 4.0',citation='Chen X, Xiong J, Hou X, Liu Y, Wu Q, Zhang Z, Yuan Y. 2025. Global inequalities in building infrastructure: A three-dimensional building perspective based on remote sensing. Habitat International, 166, 103617. https://doi.org/10.1016/j.habitatint.2025.103617',original=info,subfile=name,window=list(w.flatten()),factor=.01,change='Spatial crop only. Native values in centimetres.'),ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':extract(*archive())

