"""Run a timed drive from the portable edition. No writes to regular saves."""
from pathlib import Path
import sys,json,psutil,subprocess,os,time,hashlib,re,shutil
ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'work/logs'
QA=Path(os.environ['APPDATA'])/'Yongcheng/TwinTown/QA_01'
def run(tag,seconds=900,extra=(),rel=Path(os.environ.get('YC_RELEASE',ROOT/'release/Windows')).resolve()):
    assert re.fullmatch(r'[A-Za-z0-9_-]+',tag)
    if (QA/tag/'results.json').exists():shutil.copy2(QA/tag/'results.json',LOG/(tag+'_previous.json'))
    exe=rel/'Yongcheng.exe'
    hashes={}
    for item in (exe,exe.with_suffix('.pck')):
        with item.open('rb') as f: hashes[item.suffix[1:]]=hashlib.file_digest(f,'sha256').hexdigest()
    log=LOG/(tag+'.log')
    cmd=[str(exe),'--resolution','1920x1080','--disable-vsync','--audio-driver','Dummy','--log-file',str(log),'--quit-after','220000','--','--bench','id='+tag,'seconds='+str(seconds),*extra]
    startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=subprocess.SW_HIDE
    t=time.perf_counter();wall=time.time()
    rss=0;peak=0;samples=[]
    with (LOG/(tag+'_exe.txt')).open('wb') as handle:
        p=subprocess.Popen(cmd,stdout=handle,stderr=subprocess.STDOUT,cwd=rel,startupinfo=startup,creationflags=subprocess.CREATE_NO_WINDOW)
        q=psutil.Process(p.pid)
        while p.poll() is None:
            try:
                info=q.memory_info()
                rss=max(rss,info.rss);peak=max(peak,getattr(info,'peak_wset',0))
                if not samples or time.perf_counter()-t>samples[-1][0]+5:
                    samples.append([round(time.perf_counter()-t,2),round(info.rss/1048576,1),round(getattr(info,'private',0)/1048576,1)])
                p.wait(timeout=.58)
            except subprocess.TimeoutExpired:pass
            except psutil.NoSuchProcess:break
            if time.perf_counter()-t>seconds+300:
                p.terminate();p.wait(20);raise RuntimeError('QA timeout')
    p.wait()
    result=QA/tag/'results.json'
    assert p.returncode==0 and result.is_file() and result.stat().st_mtime>=wall-1,p.returncode
    doc=json.loads(result.read_bytes())
    doc.update(windows_peak_working_set_mib=round(peak/2**20,1),rss_sample_mib=round(rss/2**20,1),windows_seconds_rss_private_mib=samples,hashes=hashes,
               tested_start=time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(wall)),elapsed_s=round(time.perf_counter()-t,3),additional_options=list(extra))
    errors=[l for l in log.read_text('utf8',errors='replace').splitlines() if 'ERROR:' in l]
    doc['engine_errors']=errors
    (LOG/(tag+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
    print(tag,{k:doc.get(k) for k in ('seconds','fps','frame_ms','metres','collisions','injuries','resolution','windows_peak_working_set_mib','engine_errors')},flush=True)
    if doc.get('injuries') or errors or doc['seconds']<seconds-.2:raise RuntimeError('Review benchmark')
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),sys.argv[3:])
