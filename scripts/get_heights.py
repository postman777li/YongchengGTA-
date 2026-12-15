"""Sample Wanben Wu, CNBH 2020, CC BY 4.0, https://doi.org/10.5281/zenodo.7923866."""
import json,requests,rasterio,hashlib,time
from pathlib import Path
from rasterio.io import MemoryFile
from pyproj import Transformer
from fetch_city import BOX
out=Path('02_city/raw/CNBH')
out.mkdir(parents=True,exist_ok=True)
meta=Path('work/downloads/cnbhdata.json')
if not meta.exists():
    meta.write_bytes(requests.get('https://zenodo.org/api/records/7923866',timeout=25).content)
d=json.loads(meta.read_bytes())
def get(f,url,path):
    valid=lambda: path.exists() and path.stat().st_size==f['size'] and 'md5:'+hashlib.md5(path.read_bytes()).hexdigest()==f['checksum']
    if valid():return
    for attempt in range(5):
        try:
            with requests.get(url,stream=True,timeout=(20,75)) as r:
                r.raise_for_status()
                with path.open('wb') as file:
                    for b in r.iter_content(1024*1024):file.write(b)
            if valid():return
            raise IOError('checksum failed')
        except Exception as exc:
            print('retry',exc)
            time.sleep(3*(attempt+1))
    raise RuntimeError('CNBH fetch failed')
f=next(f for f in d['files'] if 'X117Y33' in f['key'])
url=f['links']['self']
full=Path('work/downloads')/f['key']
with requests.get(url,headers={'Range':'bytes=0-524287'},stream=True,timeout=24) as r:
    r.raise_for_status()
    with MemoryFile(next(r.iter_content(524288))) as mf:
        with mf.open() as data:
            print(data.bounds,data.crs,data.dtypes)
            proj=Transformer.from_crs(4326,data.crs,always_xy=True)
            ext=proj.transform_bounds(*BOX)
            print(ext)
            assert data.bounds.left<ext[0] and data.bounds.right>ext[2] and data.bounds.bottom<ext[1] and data.bounds.top>ext[3]
get(f,url,full)
with rasterio.open(full) as ds:
    win=ds.window(*ext).round_offsets().round_lengths()
    values=ds.read(1,window=win)
    print(values.shape,values.min(),values.max(),ds.nodata)
    with rasterio.open(out/'yc_cnbh.tif','w',driver='GTiff',width=values.shape[1],height=values.shape[0],count=1,dtype='float32',transform=ds.window_transform(win),crs=ds.crs,compress='deflate',nodata=ds.nodata) as dst:dst.write(values,1)
(out/'source.json').write_text(json.dumps(dict(file=f,source=d['doi'],license='CC BY 4.0',author='Wanben Wu',action='Spatial subset only'),indent=2))
