"""Local, sequential offline production steps for the checked-in source.
Run from project root with the portable Python. Example
  tools/Python/python.exe -s -X utf8 scripts/produce.py trial cards desktop
This never writes the first published Windows release.
"""
from pathlib import Path
from PIL import Image
from time import monotonic
import datetime,subprocess as sp,os,sys,re,shutil,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
GAME=ROOT/'04_game'
LOG=ROOT/'work/logs'
BLENDER=next((ROOT/'tools').glob('blender-*-windows-x64/blender.exe'))
GODOT=next((ROOT/'tools/Godot').glob('*console.exe'))
QA=Path(os.environ['APPDATA'])/'Yongcheng/TwinTown/QA_01'
def load(p):return json.loads(Path(p).read_bytes())
def run(label,cmd,timeout=4000):
    stamp=monotonic()
    log=LOG/(label+'.txt')
    startup=sp.STARTUPINFO()
    startup.dwFlags|=sp.STARTF_USESHOWWINDOW
    startup.wShowWindow=sp.SW_HIDE
    print(datetime.datetime.now().isoformat(timespec='seconds'),'START',label,flush=True)
    with log.open('wb') as out:
        handle=sp.run([str(i) for i in cmd],cwd=ROOT,stdout=out,stderr=sp.STDOUT,startupinfo=startup,creationflags=sp.CREATE_NO_WINDOW,timeout=timeout)
    tail=log.read_text('utf8',errors='replace')
    failed=handle.returncode or 'SCRIPT ERROR:' in tail or re.search(r'^ERROR:',tail,re.M)
    if failed:
        print(tail[-1214:])
        raise RuntimeError((label,handle.returncode,str(log)))
    print('DONE',label,round(monotonic()-stamp,2),'seconds',flush=True)
def make(tag,*tasks):
    if not re.fullmatch('[a-zA-Z0-9_-]+',tag):raise ValueError(tag)
    base=[GODOT,'--path',GAME]
    ver=re.search('config/version="([^"]+)"',(GAME/'project.godot').read_text('utf8'))[1]
    assert re.fullmatch(r'\d+\.\d+\.\d+',ver)
    destination=Path(os.environ.get('YC_RELEASE',ROOT/'work'/'build'/('Windows_'+ver))).resolve()
    if destination==(ROOT/'release/Windows').resolve():raise ValueError('protected Windows 1.0.0')
    if (destination/'SHA256SUMS.txt').exists() and 'desktop'in tasks:raise FileExistsError('Already distributed version. Set YC_RELEASE to a build directory.')
    for n in tasks:
        label=tag+'_'+n
        if n=='cards':
            records=load(GAME/'world/postcards.yc')
            capture=QA/label
            run(label,[*base,'--resolution','1920x1080','--disable-vsync','--audio-driver','Dummy','--quit-after',85000,
                       '--log-file',LOG/(label+'.log'),'--','--screens','--pairs','--cards','id='+label])
            info=load(capture/'results.json')
            assert not info['failures'] and len(info['rows'])==len(records)
            assert {q['id'] for q in records}=={q['id']for q in info['rows']}
            for q in records:
                path=capture/(q['id']+'.jpg')
                with Image.open(path)as im:
                    assert im.size==(880,495)and im.convert('L').getextrema()[1]>50
                    im.verify()
            for q in records:
                path=capture/(q['id']+'.jpg')
                shutil.copy2(path,GAME/'assets/cards'/path.name)
            print('Validated postcard count',len(records))
        elif n=='desktop':
            destination.mkdir(parents=True,exist_ok=True)
            run(label+'_import',[*base,'--headless','--import'])
            file=destination/'Yongcheng.exe'
            run(label,[*base,'--headless','--export-release','Windows Desktop',file])
            for fn in [file,file.with_suffix('.pck')]:
                assert fn.stat().st_size>80000000
                with fn.open('rb')as f:print(fn.name,fn.stat().st_size,hashlib.file_digest(f,'sha256').hexdigest())
        elif n in ('library','landmarks','environment','blocks','overview','view','render','preview','read','continuation'):
            bake=[BLENDER,'--background','--factory-startup','-noaudio','--python-exit-code','1','--python']
            if n=='read':
                run(label,bake+['scripts/check_blend.py','--','--id='+label,'--deep'])
            else:
                args={'render':['view','render'],'continuation':['view','render','resume'],
                      'preview':['view','W18','E24','E26','E28','E34','E38','E39','E40','render']}.get(n,[n])
                run(label,bake+['scripts/author.py','--',*args],12000)
        else:raise ValueError(n)
    print('COMPLETE',tag,tasks,flush=True)
if __name__=='__main__':make(*sys.argv[1:])
