"""Material library for the project. Only CC0 / OFL art is copied."""
from geo import *
from shutil import copyfile
if __name__=='__main__':
    source=ROOT/'01_reference'/'library'
    items=load(source/'inventory.json')
    outdir=GAME/'assets/pbr'
    outdir.mkdir(exist_ok=True,parents=True)
    textures={
        'street':'clean_asphalt','aged':'asphalt_02','paver':'concrete_pavement_02','walk':'concrete_pavers',
        'stone':'slate_floor','base':'concrete_floor_02','lawn':'grass_ground','leaves':'leafy_grass','soil':'park_dirt',
        'plaster':'grey_plaster_02','clad':'concrete_tile_facade','brick':'brick_wall_001','greybrick':'dark_brick_wall',
        'tile':'ceramic_roof_01','slate':'roof_slates_03','tree':'tree_bark_03','wood':'rough_wood',
        'cement':'brushed_concrete','denim':'denim_fabric','cloth':'rough_linen','concrete':'concrete_brick_wall_001',
        'day':'kloofendal_38d_partly_cloudy_puresky','dusk':'evening_road_01_puresky'}
    recs={}
    for slug,key in textures.items():
        item=items[key]
        for k,b in item['files'].items():
            if k=='Rough' and slug not in ('street','paver','walk','plaster','clad','brick','aged','stone','cement','tree','wood','concrete'):continue
            if k=='nor_gl' and slug not in ('street','paver','brick','stone','plaster','tile','clad','lawn','tree','concrete','aged','walk','wood','greybrick','cement','soil','slate'):continue
            dest=outdir/(slug+('_normal' if k=='nor_gl' else '_rough' if k=='Rough' else '')+Path(b['path']).suffix)
            if not dest.exists() or dest.stat().st_size!=(source/b['path']).stat().st_size:
                copyfile(source/b['path'],dest)
        recs[slug]=item
    dump(ROOT/'01_reference'/'materials.json',recs,True)
    for path,name in [('NotoSansSC[wght].ttf','text.ttf'),('MaShanZheng-Regular.ttf','ink.ttf'),('notosanssc-OFL.txt','text-OFL.txt'),('mashanzheng-OFL.txt','ink-OFL.txt')]:
        dst=GAME/'assets/fonts'/name
        if not dst.exists():copyfile(source/path,dst)
    print('art ready',len(recs))
