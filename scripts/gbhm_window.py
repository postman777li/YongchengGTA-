"""Only retrieve our 4° latitude member. GBHM is a 1 GB non-solid RAR5
archive grouped by longitude. Use the publisher's Quick Open directory to
find the exact member, preserve its original header and verify the received
record + unpacked GeoTIFF against the archive's CRC32 before clipping.
"""
from get_gbhm import *
from range_archive import Reader
import zlib,struct
def vint(buf,off):
    n=0
    for i,x in enumerate(buf[off:off+10]):
        n|=(x&127)<<(i*7)
        if x<128:return n
    raise ValueError('RAR5 vint')
def crc(value):return struct.pack('<I',zlib.crc32(value))
def pack(source,start,stop,path):
    if path.exists() and path.stat().st_size==stop-start:return
    step=8*1024**2
    with path.open('wb') as dst:
        for left in range(start,stop,step):
            right=min(left+step,stop)
            partial=source.folder/f'{left}-{right}.member'
            if not partial.exists() or partial.stat().st_size!=right-left:
                for trial in range(4):
                    try:
                        with source.s.get(source.url,headers={'Range':f'bytes={left}-{right-1}','Accept-Encoding':'identity'},stream=True,timeout=(16,100)) as resp:
                            resp.raise_for_status()
                            if resp.status_code!=206 or not resp.headers['Content-Range'].startswith(f'bytes {left}-{right-1}/'):raise ValueError('range unavailable')
                            partial.write_bytes(resp.content)
                        if partial.stat().st_size!=right-left:raise IOError('short read')
                        break
                    except (requests.RequestException,OSError) as exc:
                        print(exc,flush=True)
                        if trial==3:raise
                        time.sleep(3*(1+trial))
            with partial.open('rb') as f:shutil.copyfileobj(f,dst)
            print('GBHM region',round((right-start)*100/(stop-start),1),'%',flush=True)

def run():
    m=BASE/'gbhm.json'
    if not m.exists():
        r=requests.get('https://zenodo.org/api/records/13285155',timeout=45)
        r.raise_for_status()
        m.write_bytes(r.content)
    data=json.loads(m.read_bytes())
    assert data['metadata']['license']['id']=='cc-by-4.0'
    f=next(q for q in data['files'] if q['key']=='GBH_lonA118.rar')
    rd=Reader(f['links']['self'],f['size'],'gbhm118')
    pre=rd.get(0,94)
    assert pre[:8]==b'Rar!\x1a\x07\x01\x00' and crc(pre[12:29])==pre[8:12]
    quick=8+vint(pre,20)
    tail=rd.get(quick,rd.size)
    name=b'GBH_lonA118_latA032.tif'
    i=tail.index(name)-30
    assert tail[i-1]==64 and crc(tail[i+4:i+64])==tail[i:i+4]
    start=quick-vint(tail,i-6)
    member=tail[i:i+64]
    assert member[5]==2 and not vint(member,26)&64
    length=64+vint(member,8)
    assert rd.get(start,start+64)==member
    dest=rd.folder/'A032.data'
    print(start,length,'uncompressed',vint(member,15),'checksum',member[22:26].hex(),flush=True)
    pack(rd,start,start+length,dest)
    # Self-contained local container with no stale global seek offsets.
    main=b'\x03\x01\x00\x00'
    wrapper=BASE/'GBHM_A118_A032.rar'
    with wrapper.open('wb') as out:
        out.write(pre[:8]+crc(main)+main)
        with dest.open('rb') as src:shutil.copyfileobj(src,out)
        out.write(tail[-8:])
    tif=BASE/name.decode()
    if not tif.exists():
        with tif.with_suffix('.part').open('wb') as out:
            subprocess.run(['tar.exe','-xOf',wrapper,name.decode()],stdout=out,check=True)
        tif.with_suffix('.part').replace(tif)
    cs=0
    with tif.open('rb') as fd:
        for part in iter(lambda:fd.read(1048576),b''):cs=zlib.crc32(part,cs)
    assert struct.pack('<I',cs)==member[22:26] and tif.stat().st_size==vint(member,15)
    print('uncompressed checksum OK',hex(cs))
    f.update(selected_member_crc32=hex(cs),range_bytes=[start,start+length-1],download='RAR5 Quick Open individual member only')
    extract(wrapper,f)
if __name__=='__main__':run()

