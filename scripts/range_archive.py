"""Access public data archives when only selected administrative sections are relevant.
A reader refuses non-range responses before downloading the payload. Uses member CRC.
"""
import io,time,json,zipfile,requests
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DL=ROOT/'work'/'downloads'
class Reader(io.RawIOBase):
    def __init__(self,url,size,folder):
        self.folder=ROOT/'work'/'ranges'/folder
        self.folder.mkdir(exist_ok=True,parents=True)
        self.s=requests.Session()
        self.size=size;self.url=url;self.pos=0
        self.buf0=0;self.buf=b''
    def seekable(self):return True
    def readable(self):return True
    def tell(self):return self.pos
    def seek(self,o,mode=0):
        self.pos=(o,self.pos+o,self.size+o)[mode]
        if self.pos<0:raise IOError('Invalid seek')
        return self.pos
    def get(self,a,b):
        buf=self.buf
        start=self.buf0
        if start<=a<=b<=start+len(buf):return buf[a-start:b-start]
        n=1<<19
        low=a//n*n
        high=min(self.size,(b+n-1)//n*n)
        path=self.folder/f'{low}-{high}.data'
        if not path.exists() or path.stat().st_size!=high-low:
            for i in range(4):
                try:
                    with self.s.get(self.url,headers={'Accept-Encoding':'identity','Range':f'bytes={low}-{high-1}'},stream=True,timeout=(16,70)) as resp:
                        resp.raise_for_status()
                        if resp.status_code!=206 or not resp.headers.get('Content-Range','').startswith(f'bytes {low}-{high-1}/'):
                            raise ValueError('Server does not support range requests: '+str((resp.status_code,resp.headers.get('Content-Range'))))
                        blob=resp.content
                        if len(blob)!=high-low:raise IOError('Interrupted transfer')
                        path.write_bytes(blob)
                    break
                except requests.RequestException as e:
                    print(i,e,flush=True)
                    if i==3:raise
                    time.sleep(3+i*3)
        self.buf0=low;self.buf=path.read_bytes()
        return self.buf[a-low:b-low]
    def read(self,n=-1):
        dest=min(self.size,self.pos+n) if n>=0 else self.size
        if self.pos>=dest:return b''
        result=self.get(self.pos,dest)
        self.pos+=len(result);return result
def open_eab():
    p=DL/'eabdata.json'
    if not p.exists():
        r=requests.get('https://zenodo.org/api/records/8174931',timeout=35)
        r.raise_for_status();p.write_bytes(r.content)
    d=json.loads(p.read_bytes())
    f=d['files'][0]
    a=Reader(f['links']['self'],f['size'],'eab')
    return zipfile.ZipFile(a)
if __name__=='__main__':
    with open_eab() as z:
        contents=[(m.filename,m.file_size,m.compress_size) for m in z.infolist()]
        print(len(contents),contents[:4])
        (DL/'eabindex.json').write_text(json.dumps(contents,ensure_ascii=False,indent=2),encoding='utf-8')
        print([c for c in contents if any(i in c[0].lower() for i in ('henan','河南','115','116'))][:12])
