"""Download from Godot's official mirror, verify GitHub release checksums and set up portable editor."""
import requests,zipfile,time,hashlib,concurrent.futures as cf,json,os,shutil
from pathlib import Path
D=Path('work/downloads')
OUT=Path('tools/Godot')
OUT.mkdir(exist_ok=True,parents=True)
names=['Godot_v4.8-stable_win64.exe.zip','Godot_v4.8-stable_export_templates.tpz']
def fetch_asset(name):
    info=next(a for a in json.loads((D/'godot.json').read_text('utf-8'))['assets'] if a['name']==name)
    url='https://godot-releases.nbg1.your-objectstorage.com/4.8-stable/'+name
    size=info['size']
    file=D/name
    parts=D/(name+'.parts')
    parts.mkdir(exist_ok=True)
    def correct(f):
        if not f.exists() or f.stat().st_size!=size:return False
        with f.open('rb') as src:return 'sha256:'+hashlib.file_digest(src,'sha256').hexdigest()==info['digest']
    if not correct(file):
        step=8*1024*1024
        def getbyte(a):
            path=parts/str(a)
            b=min(a+step,size)
            if path.exists() and path.stat().st_size==b-a:return path
            for i in range(7):
                try:
                    with requests.get(url,headers={'Range':f'bytes={a}-{b-1}'},stream=True,timeout=(15,55)) as res:
                        if res.status_code!=206:raise IOError(res.status_code)
                        data=res.content
                    if len(data)!=b-a:raise IOError(len(data))
                    path.write_bytes(data)
                    return path
                except Exception as ex:
                    print(a,ex)
                    if i==6:raise
                    time.sleep(2+i)
        with cf.ThreadPoolExecutor(max_workers=5) as pool, (parts/'out').open('wb') as f:
            for i,path in enumerate(pool.map(getbyte,range(0,size,step))):
                f.write(path.read_bytes())
                if i%8==0:print(name,round(f.tell()*100/size,1),'%')
        if not correct(parts/'out'):raise IOError("Integrity error")
        if not correct(file):os.replace(parts/'out',file)
        for path in parts.iterdir():
            if path.name.isdigit() or path.name=='out':path.unlink()
        parts.rmdir()
    print(name,'verified',info['digest'])
    with zipfile.ZipFile(file) as z:
        if name.endswith('.zip'):
            (OUT/'_sc_').touch()
            z.extractall(OUT)
        else:
            target=OUT/'editor_data/export_templates/4.8.stable'
            target.mkdir(exist_ok=True,parents=True)
            for n in z.namelist():
                base=Path(n).name
                if 'windows' in base.lower() or base.lower().startswith(('d3d12','dxil','libegl','libgles','version.txt')):
                    print(base)
                    with z.open(n) as src, (target/base).open('wb') as f:shutil.copyfileobj(src,f)
if __name__=='__main__':
    for name in names:fetch_asset(name)
