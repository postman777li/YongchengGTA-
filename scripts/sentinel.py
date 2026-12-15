"""Local surface checks using a 10 m Sentinel-2 L2A time series.
Only reads intersecting full-resolution ranges of the public Earth Search
Cloud Optimized GeoTIFFs. No basemap imagery is consumed or used as texture.
Contains modified Copernicus Sentinel data 2026.
"""
import sys,io,json,zlib,hashlib,requests,tifffile,time,math,concurrent.futures as cf
from pathlib import Path
import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.transform import Affine
from rasterio.warp import transform_bounds
ROOT=Path(__file__).resolve().parents[1]
TMP=ROOT/'work/ranges/s2'
OUT=ROOT/'02_city/raw/Sentinel2'
BOX=[116.306,33.874,116.511,33.991]
CATALOG='https://earth-search.aws.element84.com/v1/search'
SITES=['20261129','20261005','20260831','20260627','20260528']
BANDS=['red','green','blue','nir','scl','swir16']
def catalog():
    TMP.mkdir(exist_ok=True,parents=True)
    path=TMP/'catalog2026.json'
    if not path.exists():
        kv=dict(collections='sentinel-2-l2a',bbox=','.join(map(str,BOX)),datetime='2026-04-01T00:00:00Z/2026-11-30T23:59:59Z',limit=100,query=json.dumps({"eo:cloud_cover":{"lt":30}}))
        with requests.get(CATALOG,params=kv,timeout=(12,50)) as r:
            r.raise_for_status()
            assert r.json()['features']
            path.write_bytes(r.content)
    return {item['id'].split('_')[2]:item for item in json.loads(path.read_bytes())['features'] if '_50SMC_' in item['id'] and item['properties']['proj:epsg']==32650}
def part(s,url,folder,a,b):
    target=folder/f'{a}-{b}.part'
    if target.is_file() and target.stat().st_size==b-a:return target.read_bytes()
    for attempt in range(5):
        try:
            with s.get(url,headers={'Range':f'bytes={a}-{b-1}','Accept-Encoding':'identity'},stream=True,timeout=(12,80)) as response:
                response.raise_for_status()
                check=response.headers.get('Content-Range','')
                if response.status_code!=206 or not check.startswith(f'bytes {a}-{b-1}/'):raise ValueError(check)
                raw=response.content
                assert len(raw)==b-a
            target.write_bytes(raw)
            return raw
        except (requests.RequestException,ValueError,OSError,AssertionError) as exc:
            if attempt==4:raise
            print('retry',folder,a,str(exc)[:100],flush=True)
            time.sleep(1.5+attempt*1.5)
def dims():
    west,south,east,north=transform_bounds('EPSG:4326','EPSG:32650',*BOX,densify_pts=16)
    # Use a common 20 m grid origin, and retain the 10 m pixel boundaries.
    return (math.floor(west/20.)*20-120,math.floor(south/20.)*20-120,
            math.ceil(east/20.)*20+120,math.ceil(north/20.)*20+120)
def cut_band(item,k):
    details=item['assets'][k]
    url=details['href']
    assert url.startswith('https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/')
    meta=details['raster:bands'][0]
    res,_,left,_,dy,top=details['proj:transform']
    assert res==-dy and res in (10,20)
    west,south,east,north=dims()
    x0=(west-left)//res;y0=(top-north)//res
    width=(east-west)//res;height=(north-south)//res
    folder=TMP/item['id']/k
    folder.mkdir(exist_ok=True,parents=True)
    output=OUT/item['id']/(k+'.tif')
    output.parent.mkdir(exist_ok=True,parents=True)
    transform=Affine(res,0,west,0,-res,north)
    # Earth Search offsets in raster:bands describe the original source.
    # For these COGs the BOA offset has already been applied by the producer.
    corrected=item['properties'].get('earthsearch:boa_offset_applied',False)
    offset=0. if corrected else meta.get('offset',0.)
    source={'url':url,'gsd':res,'values':meta,'boa_offset_applied':corrected,'effective_offset':offset,'window':[x0,y0,width,height]}
    if output.exists():
        with rasterio.open(output) as data:
            assert data.transform==transform and data.shape==(height,width) and data.tags().get('source')==item['id']
            data.read(1)
            update=(data.offsets[0]!=offset)
        if update:
            with rasterio.open(output,'r+') as data:data.offsets=(offset,)
    else:
        with requests.Session() as session:
            head=part(session,url,folder,0,65536)
            with tifffile.TiffFile(io.BytesIO(head)) as tf:
                page=tf.pages[0]
                assert page.samplesperpixel==1 and page.compression in (8,32946) and page.predictor in (1,2)
                assert list(page.shape)==details['proj:shape']
                tw=page.tilewidth;th=page.tilelength;nx=math.ceil(page.shape[1]/tw)
                assert x0>=0 and x0+width<=page.shape[1] and y0>=0 and y0+height<=page.shape[0]
                dtype=page.dtype.newbyteorder(tf.byteorder)
                assert meta['data_type']==page.dtype.name
                buf=np.zeros((height,width),dtype=page.dtype)
                for j in range(y0//th,(y0+height-1)//th+1):
                    first=x0//tw;last=(x0+width-1)//tw
                    a=page.dataoffsets[first+j*nx]
                    b=page.dataoffsets[last+j*nx]+page.databytecounts[last+j*nx]
                    assert 0<b-a<18*1024*1024,(a,b)
                    blob=part(session,url,folder,a,b)
                    for i in range(first,last+1):
                        loc=i+j*nx
                        off=page.dataoffsets[loc]-a
                        raw=zlib.decompress(blob[off:off+page.databytecounts[loc]])
                        assert len(raw)==tw*th*page.dtype.itemsize
                        pagebuf=np.frombuffer(raw,dtype=dtype).reshape(th,tw)
                        if page.predictor==2:pagebuf=np.cumsum(pagebuf,axis=1,dtype=page.dtype)
                        x=max(x0,i*tw);y=max(y0,j*th)
                        w=min((i+1)*tw,x0+width)-x;h=min((j+1)*th,y0+height)-y
                        buf[y-y0:y-y0+h,x-x0:x-x0+w]=pagebuf[y-j*th:y-j*th+h,x-i*tw:x-i*tw+w]
        tmp=output.with_suffix('.working.tif')
        with rasterio.open(tmp,'w',driver='GTiff',crs='EPSG:32650',transform=transform,width=width,height=height,count=1,dtype=buf.dtype,nodata=0,compress='DEFLATE',tiled=True,predictor=2) as t:
            t.write(buf,1)
            t.update_tags(source=item['id'],band=k,attribution='Contains modified Copernicus Sentinel data 2026',source_url=url)
            t.offsets=(offset,);t.scales=(meta.get('scale',1.),)
        with rasterio.open(tmp) as f:
            assert np.array_equal(f.read(1),buf)
        tmp.replace(output)
    with output.open('rb') as f:source['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
    print(item['id'],k,width,height,source['sha256'][:10],flush=True)
    return (k,source)
def prepare(stamp):
    item=catalog()[stamp]
    print('START',item['id'],dims(),flush=True)
    with cf.ThreadPoolExecutor(3) as pool:
        assets=dict(pool.map(lambda k:cut_band(item,k),BANDS))
    info={'id':item['id'],'attribution':'Contains modified Copernicus Sentinel data 2026',
          'legal':next(n['href'] for n in item['links'] if n['rel']=='license'),
          'STAC':CATALOG,'bbox':BOX,'bounds':dims(),'epsg':32650,'date':item['properties']['datetime'],
          'tile_cloud_percent':item['properties']['eo:cloud_cover'],
          'operation':'Spatial subset only. Native grid, bands and integer units retained. Used for estimating types of surface only.',
          'assets':assets}
    (OUT/item['id']/'source.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
    print('DONE',stamp,flush=True)
if __name__=='__main__':
    for stamp in sys.argv[1:] or SITES:prepare(stamp)

