"""Launch a separate portable QA copy on Windows. Record memory and GPU use.
The GPU figure from nvidia-smi is total machine VRAM (not per-process).
The game reports its own Vulkan allocation estimate and per-frame numbers.
"""
from pathlib import Path
import os,time,sys,csv,json,shutil,subprocess as sp,psutil,statistics
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'work/logs'
RELEASE=ROOT/'release/Windows'
PROFILE=Path(os.environ.get('APPDATA',''))/'Yongcheng/TwinTown/QA_01'
def main():
    label=sys.argv[1] if len(sys.argv)>1 else 'drive'
    duration=int(sys.argv[2]) if len(sys.argv)>2 else 900
    path=ROOT/'work/portable_test'/'双城 漫游'; path.mkdir(parents=True,exist_ok=True)
    for suffix in ['.exe','.pck']:
        src=RELEASE/('Yongcheng'+suffix)
        if not (path/src.name).exists() or src.stat().st_mtime!=(path/src.name).stat().st_mtime:shutil.copy2(src,path/src.name)
    cmd=[str(path/'Yongcheng.exe'),'--log-file',(LOG/(label+'.log')).as_posix(),'--resolution','1920x1080','--audio-driver','Dummy','--disable-vsync','--','--bench','id='+label,'seconds='+str(duration),*sys.argv[3:]]
    args=dict(creationflags=sp.CREATE_NO_WINDOW)
    gpup=shutil.which('nvidia-smi.exe')
    gpucmd=([gpup,'--query-gpu=memory.used,utilization.gpu,temperature.gpu,power.draw','--format=csv,noheader,nounits'] if gpup else None)
    start=time.monotonic()
    rows=[];report={'id':label,'start':datetime.now(timezone.utc).isoformat(),'seconds_requested':duration}
    with (LOG/(label+'.out')).open('wb') as stdout,(LOG/(label+'.stderr')).open('wb') as stderr,(LOG/(label+'_system.csv')).open('w',newline='',encoding='utf-8-sig') as metrics:
        p=sp.Popen(cmd,stdout=stdout,stderr=stderr,cwd=path,**args)
        print('Launched',p.pid,' '.join(cmd),flush=True)
        process=psutil.Process(p.pid)
        writer=csv.writer(metrics)
        names=['process_s','rss_MiB','commit_MiB','system_available_MiB','total_vram_MiB','gpu_load_percent','gpu_core_C','gpu_W']
        writer.writerow(names)
        while p.poll() is None:
            q=time.monotonic()-start
            try:
                mem=process.memory_info()
                meta=[q,mem.rss/1048576,getattr(mem,'private',mem.vms)/1048576,psutil.virtual_memory().available/1048576]
            except psutil.Error:break
            gpu=[]
            if gpucmd:
                try:
                    s=sp.check_output(gpucmd,timeout=3,stderr=sp.DEVNULL,**args).decode().splitlines()[0]
                    for v in s.split(','):
                        try:gpu.append(float(v.strip()))
                        except ValueError:gpu.append(0.)
                except (OSError,sp.SubprocessError,IndexError):pass
            row=[round(x,2) for x in meta+(gpu+[0.]*4)[:4]]
            writer.writerow(row);metrics.flush();rows.append(row)
            if len(rows)%10==1:print('Monitoring',row,flush=True)
            try:p.wait(timeout=2.38)
            except sp.TimeoutExpired:pass
        p.wait()
    report.update(exit_code=p.returncode,process_s=round(time.monotonic()-start,2),samples=len(rows))
    if rows:report.update(peak={name:max(col) for name,col in zip(names,zip(*rows))},median={name:round(statistics.median(col),2) for name,col in zip(names,zip(*rows))},min_free_ram_mib=min(r[3] for r in rows))
    result=PROFILE/label/'results.json'
    if result.is_file():report['game']=json.loads(result.read_text('utf8'))
    (LOG/(label+'_summary.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('Exit',p.returncode,report.get('peak'),flush=True)
    if p.returncode or 'game' not in report or report['game'].get('injuries') or report['game'].get('seconds',0)<duration-.75:sys.exit(2)
if __name__=='__main__':main()
