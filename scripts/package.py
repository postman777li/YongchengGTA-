"""Build the offline Windows folder, verify an extracted copy, and keep the ZIP.
Usage: tools/Python/python.exe -s -X utf8 scripts/package.py win27 1.0.0
Run after check_windows.py with the same prefix. Does not alter the two binaries.
"""
from pathlib import Path
from html.parser import HTMLParser
from html import escape
import hashlib,sys,os,shutil,zipfile,subprocess as sp,json,re,tempfile,datetime
from check_windows import ROOT,LOG,QA,hash_file,dump
REF=ROOT/'01_reference'
ED=ROOT/'02_city'/'edition01'
RELEASE=ROOT/'release'
PHOTOS=ROOT/'05_review'/'机位'/'游戏'
TEXT=r"""永城 · 老城与新城      Windows 64 位      @@VERSION@@

先把整个压缩包解压到本地，再双击 Yongcheng.exe。
同一版本的 Yongcheng.exe 和 Yongcheng.pck 必须放在一起。
无需安装开发工具，也不用联网。第一次启动可能需要等一会儿。
双击「漫游手册.html」能看到实机图、按键和存档位置。

第一次去新城
  ① 选「开始漫游」，在牌坊街南口回头找红色摩托。靠近按 F 上车。
     如果走远了，在地图上点「找摩托」，或步行时按 1 把车调到附近。
  ② 上车后按 T，可以沿推荐路线去新城。自己开就按 M 选
     「东方大道 · 雪枫路」，用「设为目的地」沿线走。
     想直接换地方，在地图上按 F。选「直接到达」会跳过路程。
  ③ 到新城停稳按 F 下车。步行时按 2 调轿车，走近再按 F 上车。
     在街巷手记里可以选「开车兜一圈」挑战 3.62 公里的环线。
  ④ 在地图上选「沱滨水岸」，沿木栈道走下浅滩就能游泳。
     可以往浅处游回岸边，或按 R 回岸。此处仅为游戏体验区。

沿河与双塔
  ⑤ 在东方大道东南角的默认车位上轿车，按 M 选择第 13 项「商务中心区 · 双塔」
     或第 14 项「沱滨南路 · 临水广场」，按 Enter 设为目的地，再按 T 辅助驾驶。
     停车后按 F 下车，沿指引走到广场，按 Q 记下见闻。临水广场在南岸。
     想游泳请选第 11 项「沱滨水岸」。手记共 29 张见闻卡。

常用操作
  WASD 或方向键移动和驾驶，鼠标看四周，滚轮拉近或拉远。
  Shift 奔跑或加速。空格跳跃或制动。按 S 减速，停稳后倒车。
  C 或 V 切换视角，X 换肩，按住 Tab 向后看，Home 回正。
  F 上下车，Q 查看见闻、交接物品或鸣笛。J 定速巡航，自己控制转弯。
  T 开启或退出辅助驾驶。方向键或制动也会接管。
  辅助驾驶需要靠近推荐路线并朝正确方向，计时活动需手动驾驶。
  M 地图，G 路线与方向图，H 隐藏界面，N 切换白天与暮色。
  B 街巷手记，Tab 切换见闻、街头活动、永城相册。
  P 自由拍照，WASD 移动相机，Q 降低，E 升高，滚轮变焦。
  左键、空格或回车保存 PNG。再按 P 回到游戏。
  R 脱困或回岸，会结束当前活动。
  Esc 暂停或返回，F1 帮助，F5 保存，F9 显示帧率，F11 切换全屏。

存档与故障排查
  游戏会自动保存。需要换电脑时，退出游戏，按 Win + R 后粘贴
  %APPDATA%\Yongcheng\TwinTown
  备份 travel_a.json、travel_b.json、settings.json 和「相册」。
  若要重新选起点，可从主菜单选择。已记录的足迹和活动会保留。
  建议使用支持 Vulkan 的显卡和新驱动。掉帧时先降低画面品质，
  调整帧率上限或关闭行人与车辆。首次运行、换画质时可能有短暂停顿。
  本地构建未做商业代码签名。文件哈希见 SHA256SUMS.txt。
  不必关闭安全防护。只使用自己信任的本地副本。

关于城市
  这是根据开放资料建成的游戏场景，两个城区和必要联络路连续加载。
  真实楼高、店铺与支路仍有估算，街景、商号、人物和亲水点含虚构。
  不进入私人住宅。游戏地图不能用于实际导航，切勿据此在现实水域下水。
  本份为个人本地离线体验包，对外发布前需另行审查相关要求。

  © OpenStreetMap contributors · Overture Maps Foundation · ODbL 1.0
  https://www.openstreetmap.org/copyright
  数据库、引擎、字体、材质来源与许可见「资料与许可」。
"""
STEPS=[
('1　找摩托','04_start.jpg','牌坊街南口','先走到牌坊下','向前是步行街。沿老街走一段，按 [Q] 记下见闻，再回到街口。转身找红色摩托，靠近按 [F] 上车。走远了，打开地图点「找摩托」。'),
('2　选路线','08_route.jpg','双城地图','想看沿途，就设目的地','按 [M] 选「东方大道 · 雪枫路」，点「设为目的地」或按 [Enter]。按 [G] 收起或显示路线。地图里的 [F] 会直接到达，想自己开就保留指引。'),
('3　过沱河','09_moto.jpg','摩托出发','经过湖岸，向北过桥','按 [W] 起步，[A] 和 [D] 转向。从南口上车也可以直接按 [T] 辅助驾驶。它会跟着推荐路线走，遇红灯会停。按 [T]、方向键或制动就能接管。'),
('4　换轿车','11_drive.jpg','东方大道 · 雪枫路','沿文化路兜一圈','到东方大道后停稳，按 [F] 下车。步行时按 [2] 调来轿车，跟着指引上车。沿文化路到永兴街，再经雪枫路回到原处。也可以按 [B] 开始计时活动。'),
('5　去水岸','14_swim.jpg','沱滨水岸','从木栈道走到浅水里','地图选「沱滨水岸」，走下浅滩会自动换上救生衣。用 [WASD] 游向浅处即可上岸。迷路时按 [R] 回岸。亲水区是游戏设计，切勿据此在现实水域下水。')]
ALBUM=[('W1_dusk','崇法寺塔　·　树梢之上'),('W17_day','淮海路　·　水煎包出锅'),('L1_day','连栾线　·　沱河桥'),('E2_dusk','东方大道　·　雪枫路口'),('E7_day','永城体育馆　·　球场和步道'),('E17_dusk','人民广场　·　雪枫河廊桥')]
ALBUM.extend([('E27_dusk','商务中心区　·　湖畔双塔'),('E34_day','沱滨南路　·　扇形草阶'),('E38_dusk','城市之星　·　圆楼门厅')])
KEYS={
'步行与视角':[('移动','WASD|方向键'),('跑步','Shift'),('跳跃','空格'),('看四周、拉近或拉远','鼠标|滚轮'),('切换第一、第三人称','C|V'),('换肩','X'),('按住回看','Tab'),('视角回正','Home'),('记下见闻、取送早餐','Q'),('脱困或返回岸边','R')],
'两种车':[('步行时调摩托、轿车','1|2'),('走近上车，停稳下车','F'),('起步、转向','W|A|D'),('减速，停稳后倒车','S'),('加速','Shift'),('制动','空格'),('辅助驾驶、手动接管','T'),('定速巡航，需手动转向','J'),('鸣笛','Q'),('回看后方','Tab')],
'地图与菜单':[('地图开关','M'),('指引和方向图','G'),('平移、缩放','左键拖动|滚轮'),('标记一个自定点','右键'),('地图内设定目的地','Enter'),('地图内直接到达','F'),('查看全图','Home'),('取消当前指引','退格'),('打开街巷手记','B'),('手记内换页','Tab'),('暂停、返回','Esc'),('帮助','F1'),('保存','F5'),('帧率开关','F9'),('切换全屏','F11'),('切换界面','H')],
'拍照':[('进入、离开拍照模式','P'),('看向四周、调焦','鼠标|滚轮'),('移动、加速','WASD|Shift'),('下降、上升','Q|E'),('白天与傍晚','N'),('隐藏拍照提示','H'),('拍下照片','左键|空格|Enter'),('返回后在手记中看相册','B')]}
def txt(p,s,bom=True):
    p.write_text(s,encoding='utf-8-sig' if bom else 'utf8',newline='\r\n')
def html_guide(folder,tag,version):
    capture=QA/(tag+'_menu')
    sub=folder/'手册'
    sub.mkdir()
    def add(photo,title,priority=False):
        src=PHOTOS/photo if photo.endswith('png') else capture/photo
        target=sub/src.name
        assert src.is_file() and src.stat().st_size>10000,src
        if not target.exists():shutil.copyfile(src,target)
        loading='eager' if priority else 'lazy'
        return f'<a class="zoom" href="手册/{photo}"><img loading="{loading}" src="手册/{photo}" alt="{escape(title)}"></a>'
    for image in ['W2_dusk.png','W2_day.png','16_tower_card.jpg','17_activities.jpg','18_album.jpg']:add(image,'')
    stages=[];menus=[];gallery=[]
    for i,(caption,file,site,title,body) in enumerate(STEPS,1):
        desc=re.sub(r'\[([^\]]+)\]',r'<kbd>\1</kbd>',escape(body))
        stages.append(f'<article class="step" id="s{i}" data-title="{caption}">{add(file,site,i==1)}<div><small>0{i}　 /　 {site}</small><h3>{title}</h3><p>{desc}</p></div></article>')
    for i,(name,data) in enumerate(KEYS.items()):
        parts=[]
        for what,keys in data:
            detail=' '.join(f'<kbd>{k}</kbd>' for k in keys.split('|'))
            parts.append(f'<div class="key"><b>{what}</b><div>{detail}</div></div>')
        menus.append(f'<div class="keys" id="k{i}" data-title="{name}">{"".join(parts)}</div>')
    for i,(photo,name) in enumerate(ALBUM,1):
        gallery.append(f'<figure>{add(photo+".png",name)}<figcaption><b>0{i}</b>{name}</figcaption></figure>')
    page=(ROOT/'scripts/pages/welcome.html').read_text('utf8')
    travel=json.loads((LOG/(tag+'_trip.json')).read_bytes())['roads'][0]
    mins,sec=divmod(round(travel['seconds']),60)
    for k,v in [('STEPS','\n'.join(stages)),('ALBUM','\n'.join(gallery)),('KEYS','\n'.join(menus)),('VERSION',version),('TRIP',f"推荐路线上，摩托去程约 {travel['distance']/1000:.2f} 公里。一次辅助驾驶测试用时 {mins} 分 {sec} 秒。")]:
        page=page.replace('@@'+k+'@@',v)
    assert '@@' not in page
    txt(folder/'漫游手册.html',page,False)
    return page
def credits(folder,version):
    c=folder/'资料与许可'
    c.mkdir()
    for p in (REF/'licenses').glob('*.txt'):shutil.copyfile(p,c/p.name)
    for p,(url,checksum) in json.loads((REF/'licenses/legal.json').read_bytes()).items():
        assert hash_file(c/p)==checksum
    eab,cnbh,gbhm=[json.loads((ROOT/'02_city/raw'/mod/'source.json').read_bytes()) for mod in ('EAB','CNBH','GBHM')]
    names=', '.join(row['name'] for row in eab['creators'])
    mats=json.loads((REF/'materials.json').read_bytes())
    matlist='\n'.join(f"  {m['name']}  /  {', '.join(m['authors'].keys())}\n  {m['source']}" for m in mats.values())
    assert all(m['license']=='CC0-1.0' for m in mats.values())
    text=f"""永城 · 老城与新城    {version}    来源与鸣谢

城市数据
  © OpenStreetMap contributors
  https://www.openstreetmap.org/copyright
  Overture Maps Foundation 2026-11-18.0
  https://docs.overturemaps.org/attribution/
  https://overturemaps.org/
  Contains information from OpenStreetMap and Overture Maps Foundation.
  This derived database is made available under the Open Database License (ODbL) 1.0.
  https://opendatacommons.org/licenses/odbl/1-0/    见 ODbL-1.0.txt

  本游戏的道路、水体、土地覆盖和建筑轮廓源自开放数据。
  取相交范围、去重、分段和裁剪后，转换为本地米制坐标，处理无效轮廓；
  按公开影像与建筑间隙补画少量支路、轮廓与地块，并估算路宽、朝向和层数。
  本地衍生数据库随包完整提供，见「资料与许可/城市数据」中的 GeoJSON、CSV 和 JSON。
  另用五个日期的 Sentinel-2 影像检查公园、球场、空地与重复屋面。
  两百余条补绘轮廓按照十米像元的大体朝向与间隔估计，部分高度由阴影辅助。
  采用和排除的明细见「季相楼群补绘.csv」与「多时相运动场.csv」。
  见闻卡、手册及游戏环境全部用游戏模型绘制，不含卫星影像或网络视频原帧。
  数据库适用 ODbL 1.0，单项内容保留各自的署名和许可。
  GeoJSON 使用 WGS 84 经纬度，局部坐标换算见 crs.json。不可作导航或测绘依据。
  ODbL 仅指该数据库，其他游戏代码、美术、字体及引擎授权分别处理。

建筑与高度参考    CC BY 4.0
  https://creativecommons.org/licenses/by/4.0/    见 CC-BY-4.0.txt

  {eab['title']}
  {names}
  https://doi.org/10.5281/zenodo.8174931
  EAB 原始轮廓与 Overture 建筑来源高度重叠。选取本地范围、修复几何，
  用于缺漏检查和部分补绘，重复轮廓不作为两份独立证据。

  CNBH 2020    {cnbh['author']}
  https://doi.org/{cnbh['source']}
  10 米栅格局部取样，用于估计建筑高度和楼层。

  GBHM    {gbhm['citation']}
  https://doi.org/{gbhm['doi']}
  10 米栅格按本区裁剪，将厘米换算成米，按建筑范围及邻域统计，
  与 CNBH 和同组楼栋对照后调整部分楼层，非实测高度。

建筑、街景和声音
  参考永城市人民政府、街道、永城交控等公开资料及本地作者公开发表的照片与街拍。
  只依据画面记录形制、尺度与路口关系，未把街拍视频、照片、地图瓦片或音轨嵌入游戏。
  商号、交通、人物、任务、亲水体验区与部分楼体按游戏需要创作。
  环境声、乐曲与交互音效由项目脚本合成。手册图片直接取自本版 Windows 实机。

引擎
  Godot Engine 4.8 stable / MIT
  Copyright (c) 2014-present Godot Engine contributors
  Copyright (c) 2007-2014 Juan Linietsky, Ariel Manzur
  https://godotengine.org/license/
  引擎及所列第三方组件的完整许可见 Godot.txt。

字体
  Ma Shan Zheng    Copyright 2018 The Ma Shan Zheng Project Authors
  https://github.com/googlefonts/mashanzheng
  SIL Open Font License 1.1    见 mashanzheng-OFL.txt

  Noto Sans SC    Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'
  https://fonts.google.com/noto/specimen/Noto+Sans+SC
  字形子集与 452、644 两款定重衍生字体命名为 Canal UI，继续适用 SIL Open Font License 1.1。
  见 notosanssc-OFL.txt。

材质    Poly Haven    CC0 1.0
  https://polyhaven.com/license    见 CC0-1.0.txt
  采用以下资料库的若干通道，按使用部位缩放、调色并合并。原作者和来源如下。

{matlist}
"""
    extra=REF/'additional-credits.txt'
    if extra.exists():text+='\n'+extra.read_text('utf-8-sig')
    txt(c/'来源与鸣谢.txt',text)
    data=c/'城市数据';data.mkdir()
    for file in sorted(ED.iterdir()):
        if file.is_file() and file.suffix.lower() in ['.csv','.json','.geojson']:shutil.copyfile(file,data/file.name)
    assert all((data/file).is_file() for file in ['roads.geojson','buildings.geojson','crs.json','街区.csv'])
    txt(data/'许可.txt','© OpenStreetMap contributors · Overture Maps Foundation · Open Database License 1.0\nhttps://www.openstreetmap.org/copyright\nhttps://opendatacommons.org/licenses/odbl/1-0/\n来源、修改和 CC BY 4.0 作者署名详见上层「来源与鸣谢.txt」。\n')
class CheckPage(HTMLParser):
    def __init__(self,root):
        super().__init__()
        self.root=root;self.ids=set();self.hashes=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids,a['id']
            self.ids.add(a['id'])
        for k in ('src','href'):
            if k in a:
                link=a[k]
                if link.startswith('#'):self.hashes.add(link[1:])
                elif not link.startswith(('https://','http://')):
                    assert (self.root/link).is_file(),link
    def check(self,s):
        self.feed(s);self.close()
        assert not (self.hashes-self.ids),self.hashes-self.ids
def verify(archive,tag,version,hashes):
    label=tag+'_unpack'
    tmp=ROOT/'work/portable_test'
    tmp.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(prefix='解压后 搬动 ',dir=tmp) as directory:
        with zipfile.ZipFile(archive,'r') as z:
            assert z.testzip() is None
            assert set(p.split('/')[0] for p in z.namelist())=={archive.stem}
            z.extractall(directory)
        game=Path(directory)/archive.stem
        check=CheckPage(game)
        check.check((game/'漫游手册.html').read_text('utf8'))
        lines=(game/'SHA256SUMS.txt').read_text('utf8').splitlines()
        listed={}
        for line in lines:
            checksum,relative=line.split('  ',1)
            path=game/relative
            assert path.is_file() and hash_file(path)==checksum,relative
            listed[relative]=checksum
        assert len(listed)+1==len([p for p in game.rglob('*') if p.is_file()])
        assert all(listed['Yongcheng.'+ext]==sha for ext,sha in hashes.items())
        startup=sp.STARTUPINFO();startup.dwFlags|=sp.STARTF_USESHOWWINDOW;startup.wShowWindow=sp.SW_HIDE
        result=QA/label/'results.json'
        if result.exists():shutil.copy2(result,LOG/(label+'_prev.json'))
        prior_stamp=result.stat().st_mtime_ns if result.is_file() else -1
        cmd=[str(game/'Yongcheng.exe'),'--headless','--fixed-fps','15','--audio-driver','Dummy','--log-file',str(LOG/(label+'.log')),'--quit-after','30000','--','--verify','--sights','id='+label]
        proc=sp.run(cmd,cwd=game,stdout=sp.PIPE,stderr=sp.STDOUT,startupinfo=startup,creationflags=sp.CREATE_NO_WINDOW,timeout=300)
        (LOG/(label+'.txt')).write_bytes(proc.stdout)
        assert not proc.returncode and result.exists() and result.stat().st_mtime_ns!=prior_stamp and b'ERROR:' not in proc.stdout,proc.stdout[-500:]
        r=json.loads(result.read_bytes())
        assert not r.get('failures') and len(r['passed'])==len(json.loads((ROOT/'04_game/world/postcards.yc').read_bytes()))+1,r
        sha=hash_file(archive)
        report=dict(tested=datetime.datetime.now().isoformat(timespec='seconds'),version=version,zip=archive.name,
                    size=archive.stat().st_size,sha256=sha,hashes=hashes,files=len(listed)+1,crc=True,links=True,
                    location='中文含空格的临时目录',test='--verify --sights',passed=r['passed'])
        dump(LOG/(label+'.json'),report)
        print('VERIFIED',len(listed)+1,'files',len(r['passed']),'checks',archive.stat().st_size,sha,flush=True)
        return sha
def package(tag,version,windows=RELEASE/'Windows'):
    assert re.fullmatch(r'\d+\.\d+\.\d+',version) and re.fullmatch('[a-zA-Z0-9_-]+',tag)
    name=f'永城双城_Windows_{version}'
    target=RELEASE/(name+'.zip')
    if target.is_file():raise FileExistsError('published version already exists '+str(target))
    info=json.loads((LOG/(tag+'_batch.json')).read_bytes())
    assert all(item['ok'] for item in info['result']) and {'menu','profile','trip','views','survey'}.issubset({item['step'] for item in info['result']})
    with tempfile.TemporaryDirectory(prefix='prepare_',dir=ROOT/'work') as tmp:
        folder=Path(tmp)/name;folder.mkdir()
        for ext in ('exe','pck'):
            file=windows/('Yongcheng.'+ext)
            assert hash_file(file)==info['hashes'][ext],file
            shutil.copy2(file,folder/file.name)
        txt(folder/'先读我.txt',TEXT.replace('@@VERSION@@',version))
        credits(folder,version)
        page=html_guide(folder,tag,version)
        items=sorted(p for p in folder.rglob('*') if p.is_file())
        (folder/'SHA256SUMS.txt').write_text(''.join(hash_file(p)+'  '+p.relative_to(folder).as_posix()+'\n' for p in items),encoding='utf8',newline='\n')
        CheckPage(folder).check(page)
        print('PREPARED',len(items)+1,'files',flush=True)
        archive=Path(tmp)/(name+'.zip')
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for p in sorted(p for p in folder.rglob('*') if p.is_file()):
                z.write(p,p.relative_to(tmp).as_posix(),compress_type=zipfile.ZIP_STORED if p.suffix in ('.jpg','.png') else zipfile.ZIP_DEFLATED)
        print('ZIP',archive.stat().st_size,flush=True)
        checksum=verify(archive,tag,version,info['hashes'])
        for f in folder.iterdir():
            if f.is_dir():shutil.copytree(f,windows/f.name,dirs_exist_ok=True)
            elif f.suffix not in ('.exe','.pck'):shutil.copy2(f,windows/f.name)
        archive.replace(target)
        target.with_suffix('.zip.sha256').write_text(checksum+'  '+target.name+'\n',encoding='utf8',newline='\n')
        print('PUBLISHED',target,flush=True)
if __name__=='__main__':package(*sys.argv[1:3],*( [Path(sys.argv[3]).resolve()] if len(sys.argv)>3 else []))

