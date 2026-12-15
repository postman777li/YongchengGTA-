"""Run the offline game, sequentially, against a dedicated QA profile.
Use the standalone files in release/Windows. Do not touch normal saves.
Examples: check_windows.py new26 walk visits breakfast profile coast pagoda trip
check_windows.py final menu walk visits breakfast profile coast pagoda trip area
"""
import sys,time,os,subprocess as sp,shutil,json,hashlib,re
from pathlib import Path
from profile_qa import run as profiles
ROOT=Path(__file__).resolve().parents[1]
QA=Path(os.environ['APPDATA'])/'Yongcheng/TwinTown/QA_01'
LOG=ROOT/'work/logs'
TEMP=ROOT/'work/portable_test'/'双城 漫游'
GAME=ROOT/'04_game'
REL=Path(os.environ.get('YC_RELEASE',ROOT/'release/Windows')).resolve()
GODOT=next((ROOT/'tools/Godot').glob('*console.exe'))
RUNS={'finish2':['--screens','--finish2'],'avenue':['--screens','--avenue'],'neighbours':['--screens','--avenue','--neighbours'],
      'civic':['--screens','--avenue','--civic'],'drive2':['--screens','--drive2'],'bank':['--screens','--night'],'menu':['--verify'],'visits':['--verify','--sights'],'breakfast':['--verify','--outings'],
      'twin':['--verify','--course','--east-town','--twin-trip'],'south':['--verify','--course','--east-town','--south-trip'],
      'trip':['--verify','--course'],'coast':['--verify','--course','--east-town','--swim-trip'],'pagoda':['--verify','--course','--tower-trip'],
      'views':['--screens','--pairs'],'survey':['--screens','--pairs','--survey-sites'],'area':['--screens']}
EDITOR={'walk':'footways','lanes':'lanes','clearance':'survey','routes':'drives','roads':'roads','navigate':'navigation'}
def hash_file(p):
    with p.open('rb') as handle:return hashlib.file_digest(handle,'sha256').hexdigest()
def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def check(tag,cases):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',tag):raise ValueError(tag)
    exe=TEMP/'Yongcheng.exe'
    TEMP.mkdir(exist_ok=True,parents=True)
    docs={}
    for ext in ('exe','pck'):
        f=REL/('Yongcheng.'+ext)
        docs[ext]=hash_file(f)
        if not (TEMP/f.name).is_file() or hash_file(TEMP/f.name)!=docs[ext]:shutil.copy2(f,TEMP/f.name)
    summary=[]
    for step in cases:
        env=os.environ.copy()
        label=tag+'_'+step
        start=time.monotonic()
        print('START',step,flush=True)
        result=None
        if step in ('profile','legacy'):
            profiles(label,True,step=='legacy')
            stats=json.loads((LOG/(label+'.json')).read_bytes())
            summary.append(dict(step=step,id=label,ok=True,passed=sum(len(x['passed']) for x in stats),time_s=round(time.monotonic()-start,2)))
            dump(LOG/(tag+'_batch.json'),dict(hashes=docs,result=summary))
            continue
        if step in EDITOR:
            cwd=GAME
            cmd=[str(GODOT),'--path',str(GAME),'--headless','--script','res://tests/'+EDITOR[step]+'.gd']
            if step=='routes':cmd+=['--','3']
        else:
            cwd=TEMP
            headset=step not in ('finish2','avenue','neighbours','civic','drive2','bank','menu','survey','views','area','day','night','bridge','lite','fine','turn','dense')
            dims='1280x720' if step=='survey' else '1920x1080'
            cmd=[str(exe),'--log-file',str(LOG/(label+'.log')),'--resolution',dims,'--audio-driver','Dummy','--disable-vsync','--quit-after','105000']
            if headset:cmd+=['--headless','--fixed-fps','15']
            cmd+=['--',*RUNS[step],'id='+label]
            result=QA/label/'results.json'
            if result.is_file():shutil.copy2(result,LOG/(label+'_last.json'))
            prior_stamp=result.stat().st_mtime_ns if result.is_file() else -1
        info=sp.STARTUPINFO()
        info.dwFlags|=sp.STARTF_USESHOWWINDOW;info.wShowWindow=sp.SW_HIDE
        path=LOG/(label+'.txt')
        with path.open('wb') as out:
            proc=sp.run(cmd,cwd=cwd,stdout=out,stderr=sp.STDOUT,startupinfo=info,creationflags=sp.CREATE_NO_WINDOW,timeout=1800)
        dt=round(time.monotonic()-start,2)
        text=path.read_text(encoding='utf8',errors='replace')
        row=dict(id=label,step=step,ok=proc.returncode==0 and not ('SCRIPT ERROR' in text or 'ERROR:' in text),exit=proc.returncode,time_s=dt)
        if result:
            if not result.is_file() or result.stat().st_mtime_ns==prior_stamp:row.update(ok=False,error='No fresh report file')
            else:
                data=json.loads(result.read_bytes())
                errors=data.get('failures',data.get('errors',[]))
                count=len(data.get('passed',data.get('ok',[])))
                printed=(LOG/(label+'.log')).read_text('utf8',errors='replace') if (LOG/(label+'.log')).exists() else ''
                row.update(ok=row['ok'] and not errors and 'ERROR:' not in printed,passed=count,failed=errors,shots=data.get('shot_count',data.get('camera_count',len(list(result.parent.glob('*.jpg'))))))
                shutil.copyfile(result,LOG/(label+'.json'))
        print(row,text[-136:],flush=True)
        summary.append(row)
        dump(LOG/(tag+'_batch.json'),dict(hashes=docs,result=summary))
    dump(LOG/(tag+'_batch.json'),dict(hashes=docs,result=summary))
    ok=all(r['ok'] for r in summary)
    print('COMPLETE',len(summary),'OK',ok,flush=True)
    if not ok:raise RuntimeError([i for i in summary if not i['ok']])
if __name__=='__main__':check(sys.argv[1],sys.argv[2:])
