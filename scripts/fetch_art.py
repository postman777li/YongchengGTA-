"""Acquire original CC0 PBR maps from Poly Haven, and Libre/OFL Chinese fonts.
Record checksums and authors. Non-game reference material is not downloaded here."""
from geo import ROOT,dump,load
import requests,concurrent.futures as cf,time,hashlib
D=ROOT/'01_reference'/'library'
D.mkdir(parents=True,exist_ok=True)
meta=ROOT/'work'/'downloads'
HEAD={'User-Agent':'YongchengLocal/1.0 (personal non-commercial city game)'}
def get(url,out=None,md5=None):
    if out and out.exists() and out.stat().st_size>100 and (not md5 or hashlib.md5(out.read_bytes()).hexdigest()==md5):return
    for i in range(5):
        try:
            with requests.get(url,headers=HEAD,timeout=(15,70)) as r:
                r.raise_for_status()
                if out:
                    if md5 and hashlib.md5(r.content).hexdigest()!=md5:raise IOError('md5')
                    out.write_bytes(r.content)
                    print(out.name,len(r.content))
                else:
                    return r.json()
            return
        except Exception as ex:
            print('retry',ex)
            if i==4:raise
            time.sleep(3+i*2)
def fetch(name):
    if name.startswith('font/'):
        _,family,font=name.split('/')
        link=f'https://raw.githubusercontent.com/google/fonts/main/ofl/{family}/'
        get(link+font,D/font.replace('%5B','[').replace('%5D',']'))
        get(link+'OFL.txt',D/(family+'-OFL.txt'))
        return {'font':font,'license':'SIL OFL','source':link+font}
    typ='hdris' if name.endswith('puresky') else 'textures'
    if not (meta/(typ+'.json')).exists():dump(meta/(typ+'.json'),get('https://api.polyhaven.com/assets?type='+typ))
    entry=load(meta/(typ+'.json'))[name]
    data=get('https://api.polyhaven.com/files/'+name)
    files={}
    for channel in (['hdri'] if typ=='hdris' else ['Diffuse','nor_gl','Rough']):
        k='4k' if channel=='hdri' else ('2k' if channel=='Diffuse' and name in ('clean_asphalt','slate_floor','concrete_pavement_02','asphalt_02','grass_ground','concrete_tile_facade','brick_wall_001','grey_plaster_02') else '1k')
        fmt='hdr' if channel=='hdri' else 'jpg'
        if not data.get(channel,{}).get(k,{}).get(fmt):continue
        rec=data[channel][k][fmt]
        out=D/rec['url'].split('/')[-1]
        get(rec['url'],out,rec.get('md5'))
        files[channel]=dict(path=out.name,**rec)
    return dict(name=name,source='https://polyhaven.com/a/'+name,license='CC0-1.0',authors=entry['authors'],size=entry.get('dimensions'),files=files)
if __name__=='__main__':
    names=['font/notosanssc/NotoSansSC%5Bwght%5D.ttf','font/mashanzheng/MaShanZheng-Regular.ttf',
    'clean_asphalt','asphalt_02','concrete_pavement_02','concrete_pavers','concrete_floor_02','slate_floor','brick_wall_001','dark_brick_wall','concrete_tile_facade','grey_plaster_02','white_plaster_02','peeling_painted_wall','ceramic_roof_01','roof_slates_03','tree_bark_03','grass_ground','leafy_grass','park_dirt','blue_plaster_weathered','rough_wood','brushed_concrete','granular_concrete','stone_wall_03','concrete_brick_wall_001','red_brick_pavers','denim_fabric','rough_linen','kloofendal_38d_partly_cloudy_puresky','evening_road_01_puresky','citrus_orchard_road_puresky']
    out={}
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        tasks={pool.submit(fetch,name):name for name in names}
        for f in cf.as_completed(tasks):
            name=tasks[f]
            try:out[name]=f.result()
            except Exception as e:print('ERROR',name,str(e))
            dump(D/'inventory.json',out,True)
