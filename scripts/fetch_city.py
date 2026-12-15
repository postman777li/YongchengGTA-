"""Extract local records from the release using the STAC partition index & Parquet statistics.
All byte ranges, source names, and the filtered GeoParquet data remain on disk for reproducibility.
"""
from pathlib import Path
import io,json,time,concurrent.futures as cf,traceback,sys,os,hashlib
import pyarrow.parquet as pq,pyarrow as pa,pyarrow.compute as pc,requests
VERSION='2026-11-18.0'
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'/'ranges'/VERSION
DATA=ROOT/'02_city'/'raw'/VERSION
BOX=116.306,33.874,116.511,33.991
DATA.mkdir(exist_ok=True,parents=True)
WORK.mkdir(exist_ok=True,parents=True)
def hit(bb):
    return bb['xmin']<=BOX[2] and bb['xmax']>=BOX[0] and bb['ymin']<=BOX[3] and bb['ymax']>=BOX[1]
class Remote(io.RawIOBase):
    def __init__(self,key,row):
        self.folder=WORK/key
        self.folder.mkdir(exist_ok=True)
        self.sess=requests.Session()
        self.urls=[row['assets'][k]['href'] for k in ('aws','azure') if row['assets'].get(k)]
        self.size=row['assets']['aws']['file:size']
        self.pos=0
        self.chunks={}
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,p,whence=0):
        self.pos=[p,self.pos+p,self.size+p][whence]
        return self.pos
    def fetch(self,a,b):
        for (u,v),data in list(self.chunks.items()):
            if u<=a and b<=v:
                return data[a-u:b-u]
        path=self.folder/f'{a}-{b}.dat'
        if path.exists() and path.stat().st_size==b-a:
            buf=path.read_bytes()
        else:
            for i in range(6):
                url=self.urls[(i//2)%len(self.urls)]
                try:
                    resp=self.sess.get(url,headers={'Range':f'bytes={a}-{b-1}','Accept-Encoding':'identity'},stream=True,timeout=(12,60))
                    with resp:
                        if resp.status_code!=206 or not resp.headers.get('Content-Range','').startswith(f'bytes {a}-'):
                            raise IOError(f'bad range {resp.status_code} {resp.headers.get("Content-Range")}')
                        buf=resp.content
                        if len(buf)!=b-a: raise IOError(f'bad length {len(buf)}')
                    path.write_bytes(buf)
                    break
                except Exception as e:
                    print(self.folder.name,a,b,i,str(e)[:180],flush=True)
                    if i>=5:raise
                    time.sleep(i+1)
        self.chunks[a,b]=buf
        return buf
    def read(self,n=-1):
        a=self.pos
        b=min(a+n,self.size) if n>=0 else self.size
        if a>=b:return b''
        self.pos=b
        return self.fetch(a,b)
def run(row):
    key=row['collection']+'_'+row['id']
    out=DATA/(key+'.parquet')
    if out.exists():return
    remote=Remote(key,row)
    remote.fetch(max(0,remote.size-512*1024),remote.size)
    pf=pq.ParquetFile(remote,arrow_extensions_enabled=False)
    meta=pf.metadata
    byname={pf.schema.column(i).path:i for i in range(meta.num_columns)}
    def intersects(group):
        bb={}
        for k in ('xmin','xmax','ymin','ymax'):
            stat=group.column(byname['bbox.'+k]).statistics
            if not stat or not stat.has_min_max:return True
            bb[k]=stat.min if k.endswith('min') else stat.max
        return hit(bb)
    groups=[i for i in range(meta.num_row_groups) if intersects(meta.row_group(i))]
    print(key,'groups',groups,flush=True)
    tables=[]
    if row['collection']=='place':cols=[c for c in pf.schema_arrow.names if c in ('id','geometry','names','categories','basic_category','bbox','sources','version','confidence')]
    else:cols=pf.schema_arrow.names
    for i in groups:
        group=meta.row_group(i)
        c=[group.column(k) for k in range(meta.num_columns)]
        ranges=[(x.dictionary_page_offset if x.has_dictionary_page else x.data_page_offset,x.total_compressed_size) for x in c]
        start=min(x for x,y in ranges)
        end=max(x+y for x,y in ranges)
        remote.fetch(start,end)
        table=pf.read_row_group(i,columns=cols,use_threads=False)
        bbox=table['bbox'].combine_chunks()
        mask=pc.and_(pc.and_(pc.less_equal(bbox.field('xmin'),BOX[2]),pc.greater_equal(bbox.field('xmax'),BOX[0])),pc.and_(pc.less_equal(bbox.field('ymin'),BOX[3]),pc.greater_equal(bbox.field('ymax'),BOX[1])))
        trimmed=table.filter(mask)
        tables.append(trimmed)
        print(key,i,table.num_rows,'->',trimmed.num_rows,flush=True)
        del table
        remote.chunks.pop((start,end),None)
    final=pa.concat_tables(tables) if tables else pa.Table.from_batches([],schema=pf.schema_arrow)
    pq.write_table(final,out,compression='zstd')
    rec=dict(version=VERSION,bbox=BOX,url=remote.urls[0],row_groups=groups,rows=final.num_rows,sha256=hashlib.sha256(out.read_bytes()).hexdigest())
    out.with_suffix('.json').write_text(json.dumps(rec,indent=2))
    print('DONE',key,len(final),flush=True)
def main():
    index=DATA/'collections.parquet'
    if not index.exists():
        src=requests.get(f'https://stac.overturemaps.org/{VERSION}/collections.parquet',timeout=35)
        src.raise_for_status()
        index.write_bytes(src.content)
    t=pq.read_table(index,columns=['id','collection','assets','bbox']).to_pylist()
    order=sys.argv[1:] or ['building','segment','water','land_use','land','place','infrastructure','connector','building_part','land_cover']
    rows=sorted([r for r in t if r['collection'] in order and hit(r['bbox'])],key=lambda r:order.index(r['collection']))
    errors=0
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for f in cf.as_completed([pool.submit(run,row) for row in rows]):
            try: f.result()
            except Exception:
                traceback.print_exc()
                errors+=1
    if errors:sys.exit(1)
if __name__=='__main__':main()
