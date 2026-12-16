"""Build the Windows city archives from the cached open data and original models.

Use a space separated list of module names for incremental builds. Full, art,
terrain, neighbourhood and runtime tasks below have a fixed dependency order.
"""
from pathlib import Path
from time import monotonic
import os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
FULL=['plan','signs','assets','posters','leaves','soundscape','props','surfaces','buildings','backdrop','streets','roadskin','garden_layout','flora',
      'landmarks','quarter','district','alleys','extras','paths','traffic','runtime','footways','atlas_detail','lighting_bake','cameras','audit','ui_fonts']
def main(todo):
    if not todo or todo==['full']:todo=FULL
    st=monotonic()
    prev=os.environ.copy()
    tmp=ROOT/'work'/'temp'
    tmp.mkdir(exist_ok=True,parents=True)
    prev.update(PYTHONUTF8='1',OPENBLAS_NUM_THREADS='2',TEMP=str(tmp),TMP=str(tmp))
    for task in todo:
        if task not in FULL+['author_cache','interchange','anglecheck','reviewdata','coverage','pulse']:
            raise ValueError(f"Unknown build target {task!r}")
        start=monotonic()
        print('START',task,flush=True)
        p=[sys.executable,'-X','utf8','-s','-u',str(ROOT/'scripts'/(task+'.py'))]
        if task=='runtime':p+=['--map']
        subprocess.run(p,cwd=ROOT,check=True,env=prev)
        print('END',task,round(monotonic()-start,2),flush=True)
    print('BAKE ALL OK',len(todo),round(monotonic()-st,2))
if __name__=='__main__':main(sys.argv[1:])

