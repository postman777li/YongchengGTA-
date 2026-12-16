"""Build the offline Windows folder, verify an extracted copy, and keep the ZIP.
Usage: tools/Python/python.exe -s -X utf8 scripts/package.py win30 3.0.0 release/Windows_3.0.0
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

欧亚路的第一趟
  ① 选「选择地点」，搜索「体育馆入口」，回车定位后按 F 出发。
     路北是中央名邸六期一带。向东过交通路是观湖壹号，过牡丹路，沿幸福里三期往前到一高。
     从一高校门继续往东，过芒砀路是人民医院、七小和金博大购物广场。
  ② 按 M 看地图，用 / 或 Ctrl + F 搜「一高」「观湖一号」「城市之星」等。
     回车结束输入，再按 F 到达。也可以直接双击城区内任意位置。
     地图放大后点选有资料的楼体，可以看到楼群名称和模型估计层数。
     遇到水面或建筑会微调至附近可站立处。右键设导航，按 M 返回街头。
  ③ 在街上靠近车辆按 F 接管，轿车、自行车、电动车、电动三轮车均可。
     车辆和人有实体碰撞。按 1 或 2 可调来自己的摩托和轿车。
     停稳按 L 给适用车辆换漆。T 在推荐路线上开启辅助驾驶。
     按 I 接单。骑车或开面包车配送，轿车载客，中巴接驳。
     搜「中心汽车站发车场」能找到中巴。停到标记附近后按 Q 交接。
     开启行人后，临近站点会有人招手。撞伤交接人会取消订单。
     每单 3 到 4 站，跑完才结算。再次按 I、下车或传送会结束任务。
     手柄按 Y 上下车、RB 接单、X 交接。
  ④ 步行时 E 或左键出拳，按住右键防守，U 喝汤恢复体力。
     街头冲突、碰撞和接管别人的车会引起追捕，拦截或体力耗尽会扣款。
  ⑤ 按 B 打开手记，保留 29 个见闻、早餐、计时环线和本地相册。
     按 K 进入独立虚构关卡「夜航银行」，向前走到金圈，按空格开始。
     白针经过金色区间时按空格，命中三次后回到街头。
     离开起点 240 米并摆脱追捕即可结算。中途传送或脱困会放弃奖金。

常用操作
  WASD 或方向键移动和驾驶，鼠标看四周，滚轮拉近或拉远。
  Shift 奔跑或加速。空格跳跃或制动。按 S 减速，停稳后倒车。
  C 或 V 切换视角，X 换肩，按住 Tab 向后看，Home 回正。
  F 上下车，Q 查看见闻、交接物品或鸣笛。J 定速巡航，自己控制转弯。
  T 开启或退出辅助驾驶。方向键或制动也会接管。
  辅助驾驶需要靠近推荐路线并朝正确方向，计时活动需手动驾驶。
  M 地图，G 路线与方向图，H 隐藏界面，N 切换昼夜，Shift + N 切到落日，Y 切换阵雨。
  想看开门入座，切到第三人称，在停稳的品牌轿车前门旁按 F。进入后按 C 试驾驶室。
  其他车辆、移动车辆和距离较远时仍会直接切换。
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
  车型与车标为自行建模的风格化表现。接驳路线与报酬是游戏设定。
  参照过哪些实景，哪些是估测，见「资料与许可」里的街区复核.md。

  © OpenStreetMap contributors · Overture Maps Foundation · ODbL 1.0
  https://www.openstreetmap.org/copyright
  数据库、引擎、字体、材质来源与许可见「资料与许可」。
"""
STEPS=[
('1　选地点','map.jpg','双城地图','用地名或地图选点','从主菜单进入「选择地点」，或在街头按 [M]。按 [/] 直接搜「永城一高」。[Enter] 定位，[F] 到达。单击带资料的楼群看名称和模型估计层数。双击任意位置前往，右键设导航。'),
('2　体育馆','arena.jpg','欧亚路','从体育馆到观湖壹号','搜「体育馆入口」。路北可去中央名邸六期一带，沿欧亚路向东过交通路是观湖壹号，再往东是牡丹路口和幸福里三期。'),
('3　永城一高','school.jpg','一高南门','沿石桥进校门','从幸福里三期向东到一高，沿桥直行可看到红白教学楼。地图还可直接搜「一高运动场」和「一高环形花坛」。'),
('4　换辆车','driver.jpg','街头驾驶','开到金博大','靠近路上的汽车或两轮车按 [F]。走欧亚路，经人民医院和七小到雪枫路交叉口。停稳后 [L] 换漆，[F] 下车。碰撞和接管他人车辆会引发追捕。'),
('5　城市之星','star.jpg','中原北路','在团结路看两座异形塔','在地图里搜「城市之星」。往北是商务中心区的水岸，往西可去凤舞广场。按 [N] 看夜色，用 [Y] 切换阵雨。'),
('6　夜航银行','clock.jpg','独立虚构关卡','看准指针，命中三次','下车后按 [K] 进入大厅，到金圈按 [空格]。指针经过金色区域时按 [空格]，命中三次后返回街头。离开起点 240 米并摆脱追捕才会结算，中途传送会放弃奖金。')]
ALBUM=[('phase6','体育馆北　·　中央名邸六期'),('west_shop','交通路　·　路西底商'),('cheng','程楼　·　沿街住宅'),('front','体育馆对面　·　观湖壹号'),('garden','观湖壹号　·　庭园'),('xf','牡丹路口　·　幸福里三期'),('field','永城一高　·　运动场'),('five','芒砀路　·　五中'),('vocation','沱滨东路　·　永城职业学院'),('mall','欧亚路　·　金博大'),('retail','中原北路　·　星悦荟'),('mall2','沱滨东路　·　先帅新天地'),('central','芒砀路　·　中心汽车站'),('row','中原北路　·　亿丰不夜城'),('street','雪枫北路　·　上海风情街'),('school2','卓然路　·　二小南门'),('routebus','接单　·　城际中巴'),('westbus','淮海路　·　永城汽车站')]
KEYS={
'步行与视角':[('移动','WASD|方向键'),('跑步','Shift'),('跳跃','空格'),('看四周、拉近或拉远','鼠标|滚轮'),('切换第一、第三人称','C|V'),('换肩','X'),('按住回看','Tab'),('视角回正','Home'),('记下见闻、取送早餐','Q'),('脱困或返回岸边','R')],
'街头互动':[('出拳','左键|E'),('防守','按住右键'),('喝汤恢复体力','U'),('夜航银行','K'),('节拍挑战','空格'),('切换阵雨','Y')],
'上车与驾驶':[('停车接单、结束订单','I'),('靠近站点停稳交接','Q'),('停稳后换漆','L'),('步行时调摩托、轿车','1|2'),('走近上车，停稳下车','F'),('起步、转向','W|A|D'),('减速，停稳后倒车','S'),('加速','Shift'),('制动','空格'),('辅助驾驶、手动接管','T'),('定速巡航，需手动转向','J'),('鸣笛','Q'),('回看后方','Tab')],
'地图与菜单':[('地图开关','M'),('指引和方向图','G'),('平移、缩放','左键拖动|滚轮'),('搜索道路和地点','/|Ctrl + F'),('自定点、前往','单击|双击'),('导航至自定点','右键'),('地图内设定目的地','Enter'),('地图内直接到达','F'),('查看全图','Home'),('取消当前指引','退格'),('打开街巷手记','B'),('手记内换页','Tab'),('暂停、返回','Esc'),('帮助','F1'),('保存','F5'),('帧率开关','F9'),('切换全屏','F11'),('切换界面','H')],
'拍照':[('进入、离开拍照模式','P'),('看向四周、调焦','鼠标|滚轮'),('移动、加速','WASD|Shift'),('下降、上升','Q|E'),('切换昼夜','N'),('落日','Shift + N'),('隐藏拍照提示','H'),('拍下照片','左键|空格|Enter'),('返回后在手记中看相册','B')]}
MOTION_ALBUM=[('arch_042','老城　·　牌坊街'),('old_088','街口　·　步行'),('school_140','永城一高　·　校门'),('walk_086','欧亚路　·　迈步'),('sprint_098','校园　·　冲刺'),('jump_040','校园　·　起跳'),('evening_043','落日　·　树影'),('pedal_076','老城　·　骑行'),('enter_050','前门　·　上车'),('paint_084','新城　·　轿车'),('cab_116','驾驶室　·　后视镜'),('retail2_061','城市之星　·　星悦荟')]
def txt(p,s,bom=True):
    p.write_text(s,encoding='utf-8-sig' if bom else 'utf8',newline='\r\n')
def html_guide(folder,tag,version):
    shots={}
    for case in ('finish2','avenue','neighbours','civic','drive2','bank'):
        for p in (QA/(tag+'_'+case)).glob('*.jpg'):shots[p.name]=p
    album=ALBUM
    steps=STEPS.copy()
    if int(version.split('.')[0])>=3:
        album=MOTION_ALBUM
        steps[-1]=('6　驾驶室','rain_095.jpg','雨天开车','从车内看雨夜','第三人称走到停稳的品牌轿车前门旁按 [F] 看开门上车。按 [C] 切进驾驶室，用 [Y] 打开阵雨，观察双雨刷和后视镜。[Shift + N] 切到落日。')
        for p in (REF/'实机3').glob('*.jpg'):shots[p.name]=p
        for out,src in {'arena':'arena_060','star':'star_160','star_n':'star_101'}.items():
            shots[out+'.jpg']=shots[src+'.jpg']
    sub=folder/'手册'
    sub.mkdir()
    def add(photo,title,priority=False):
        src=shots[photo]
        target=sub/photo
        assert src.is_file() and src.stat().st_size>10000,src
        if not target.exists():shutil.copyfile(src,target)
        loading='eager' if priority else 'lazy'
        return f'<a class="zoom" href="手册/{photo}"><img loading="{loading}" src="手册/{photo}" alt="{escape(title)}"></a>'
    for image in ['star_n.jpg','star.jpg','journal.jpg','outings.jpg','gallery.jpg']:add(image,'')
    stages=[];menus=[];gallery=[]
    for i,(caption,file,site,title,body) in enumerate(steps,1):
        desc=re.sub(r'\[([^\]]+)\]',r'<kbd>\1</kbd>',escape(body))
        stages.append(f'<article class="step" id="s{i}" data-title="{caption}">{add(file,site,i==1)}<div><small>0{i}　 /　 {site}</small><h3>{title}</h3><p>{desc}</p></div></article>')
    for i,(name,data) in enumerate(KEYS.items()):
        parts=[]
        for what,keys in data:
            detail=' '.join(f'<kbd>{k}</kbd>' for k in keys.split('|'))
            parts.append(f'<div class="key"><b>{what}</b><div>{detail}</div></div>')
        menus.append(f'<div class="keys" id="k{i}" data-title="{name}">{"".join(parts)}</div>')
    for i,(photo,name) in enumerate(album,1):
        gallery.append(f'<figure>{add(photo+".jpg",name)}<figcaption><b>{i:02d}</b>{name}</figcaption></figure>')
    places=json.loads((ED/'streetfront.json').read_bytes())
    sites=[]
    cats={}
    for row in sorted(places,key=lambda r:(-r.get('rank',0),r['p'][0],r['p'][1])):
        name=escape(row['name'])
        cat=escape(row['cat'])
        cats[cat]=cats.get(cat,0)+1
        desc=escape(row['desc'])
        levels='约 '+escape(row['levels'])+' 层' if row.get('levels') else ''
        aliases=escape(' '.join(str(row.get(k,'')) for k in ('name','short','keys','desc','cat')).lower())
        sites.append(f'<article data-type="{cat}" data-lookup="{aliases}"><span>{cat}</span><b>{name}</b><em>{levels}</em><small>{desc}</small></article>')
    options=''.join(f'<option value="{k}">{k}　{n}</option>' for k,n in sorted(cats.items(),key=lambda v:-v[1]))
    page=(ROOT/'scripts/pages/welcome.html').read_text('utf8')
    if int(version.split('.')[0])>=3:
        page=page.replace("城市之星　·　切到白天","切到欧亚路").replace("day?'star':'star_n'","day?'arena':'star_n'").replace("(day?'白天':'傍晚')+'的城市之星，实机画面'","(day?'欧亚路体育馆':'雨夜的城市之星')+'，实机画面'").replace("'城市之星　·　切到'+(day?'傍晚':'白天')","(day?'切到城市之星':'切到欧亚路')").replace('沿河，过桥，回家','从老城街口到星悦荟')
    page=page.replace('@@SITES@@','\n'.join(sites)).replace('@@TYPES@@',options).replace('@@COUNT@@',str(len(sites)))
    for k,v in [('STEPS','\n'.join(stages)),('ALBUM','\n'.join(gallery)),('KEYS','\n'.join(menus)),('VERSION',version),('TRIP','认识一座城，可以从校门和小区门口开始。沿欧亚路向东，经过一高到雪枫路。')]:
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
  奔驰、宝马、奥迪、劳斯莱斯、比亚迪为相应权利人的名称或商标。
  车身、格栅、车标为本项目自行绘制或建模的风格化表现。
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
  字形子集与 462、672、843 三款定重衍生字体命名为 Canal UI，继续适用 SIL Open Font License 1.1。
  见 notosanssc-OFL.txt。

材质    Poly Haven    CC0 1.0
  https://polyhaven.com/license    见 CC0-1.0.txt
  采用以下资料库的若干通道，按使用部位缩放、调色并合并。原作者和来源如下。

{matlist}
"""
    extra=REF/'additional-credits.txt'
    if extra.exists():text+='\n'+extra.read_text('utf-8-sig')
    text+='\n本版建筑、商圈和街区依据详见随附的街区复核.md 和实景与依据.md。\n'
    for doc in ['街区复核.md','实景与依据.md']:shutil.copyfile(REF/doc,c/doc)
    if int(version.split('.')[0])>=3:shutil.copyfile(REF/'画面与动作.md',c/'画面与动作.md')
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
    required={'finish2'} if int(version.split('.')[0])>=3 else {'finish2','avenue','neighbours','civic','drive2','bank'}
    assert all(item['ok'] for item in info['result']) and required.issubset({item['step'] for item in info['result']})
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

