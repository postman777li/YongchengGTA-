"""Five fresh Windows processes and two deliberately damaged TEST fixtures."""
from pathlib import Path
import subprocess as sp,os,json,sys,shutil
ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'work'/'logs'
PROF=Path(os.environ['APPDATA'])/'Yongcheng/TwinTown/QA_01_restart'
def run(label='profiles',exe=False,legacy=False):
    if exe:
        path=ROOT/'work'/'portable_test'/'双城 漫游'
        path.mkdir(parents=True,exist_ok=True)
        for ext in ('exe','pck'):
            f=Path(os.environ.get('YC_RELEASE',ROOT/'release/Windows')).resolve()/('Yongcheng.'+ext)
            shutil.copy2(f,path/f.name)
        command=[str(path/'Yongcheng.exe')]
    else:
        path=ROOT/'04_game'
        command=[str(next((ROOT/'tools/Godot').glob('*console.exe'))),'--path',str(path)]
    summary=[]
    for step in (['seed','continue']if legacy else ['seed','continue','recover','migrate','reload']):
        uid=label+'_'+step
        args=command+['--headless','--fixed-fps','30','--quit-after','125000','--log-file',str(LOG/(uid+'.log')),'--','--verify','--profile-case','id='+uid,'step='+step]
        if legacy and step=='seed':
            assert exe
            args[0]=str(ROOT/'release/Windows/Yongcheng.exe')
        result=PROF/uid/'results.json'
        prior_stamp=result.stat().st_mtime_ns if result.exists() else -1
        with (LOG/(uid+'.txt')).open('wb') as out:
            res=sp.run(args,cwd=path,stdout=out,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW,timeout=105)
        content=(LOG/(uid+'.log')).read_text('utf-8-sig',errors='replace')
        if res.returncode or 'SCRIPT ERROR' in content or 'ERROR:' in content or not result.exists() or result.stat().st_mtime_ns==prior_stamp:
            print(content[-1274:])
            raise RuntimeError((step,res.returncode))
        row=json.loads(result.read_text('utf-8-sig'))
        summary.append(row)
        print(uid,len(row['passed']),row['failures'],flush=True)
        assert not row['failures']
    (LOG/(label+'.json')).write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    print('restarts passed',sum(len(x['passed']) for x in summary))
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'profiles','--portable' in sys.argv,'--legacy' in sys.argv)
