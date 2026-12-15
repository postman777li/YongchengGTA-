"""Write review documentation from the packaged tests and separate engine checks.
quality_book.py win27 pass27 read27 bench27 [additional benchmark tags ...]
"""
from pathlib import Path
import json,shutil,re,sys,collections
from check_windows import ROOT,LOG,dump
REVIEW=ROOT/'05_review'
def pull(tag,suffix='.json'):
    assert re.fullmatch(r'[0-9a-zA-Z_-]+',tag)
    return LOG/(tag+suffix)
def data(tag):return json.loads(pull(tag).read_bytes())
def about(win,src,blender,*tags):
    report=data(win+'_batch');checks=data(src+'_batch')
    road=json.loads((REVIEW/'覆盖/汇总.json').read_bytes())['road']
    files=data(blender)
    names={'menu':'界面、视角、地图、运动、拍照及两处上下岸','breakfast':'取餐送餐、计时活动及记录','profile':'5 次独立进程存档与恢复','visits':'街巷见闻','trip':'摩托去程、换车、环线、回程','pagoda':'牌坊街至崇法寺塔','coast':'东方大道至沱滨水岸','views':'同机位白天与傍晚','survey':'抽取的路口和楼体'}
    names.update(twin='东方大道至商务中心区双塔及步行',south='东方大道至沱滨南路及步行',legacy='1.0.0 写入存档，新版继续')
    version=data(win+'_menu')['version']
    dst=REVIEW/'qa';base=dst/version;base.mkdir(exist_ok=True,parents=True)
    def keep(fn):
        shutil.copyfile(fn,base/fn.name)
        return fn.name
    for item in (win+'_batch',blender):keep(pull(item))
    assert all(k['ok'] for k in checks['result']+report['result'])
    assert files and not [x for x in files if x['problems']]
    for test in report['result']:keep(pull(test['id']))
    def log(key):
        return pull(src+'_'+key,'.txt').read_text('utf8',errors='replace')
    for step in checks['result']:
        text=log(step['step'])
        assert 'AppData' not in text and 'C:/Users/' not in text
        keep(pull(step['id'],'.txt'))
    prefix=src+'_routes'
    routes=pull(prefix)
    if not routes.exists():
        assert abs(pull('route_tests').stat().st_mtime-pull(prefix,'.txt').stat().st_mtime)<45,'route_tests belongs to a different run'
        shutil.copyfile(pull('route_tests'),routes)
    runs=data(prefix)
    assert all(x['passed'] for x in runs) and len(runs)>=24
    keep(routes)
    walk=re.search(r'WALK (\d+) FAILED 0',log('walk')).group(1)
    clearance=log('clearance').count(' bad 0 ')//2
    assert clearance>=8 and 'errors 0' in log('lanes')
    assert str(int(road['轴线点数']))+' points' in log('roads')
    bms=[]
    for t in tags:
        doc=data(t)
        assert doc['hashes']==report['hashes'] and not doc['engine_errors'] and not doc['injuries'],t
        engine=pull(t+'_exe','.txt').read_text('utf8',errors='replace')
        boot=re.search(r'首屏就绪 (\d+) ms',engine)
        if boot:doc['boot_ms']=int(boot.group(1))
        bms.append(doc)
        dump(base/(t+'.json'),doc)
    core=bms[0]
    assert core['seconds']>=899.9 and core['resolution']==[1920,1080]
    qname=['流畅','均衡','精细']
    game=[x for x in report['result'] if x['step'] in names]
    progress=sum(x['passed'] for x in game)
    unpack=pull(win+'_unpack')
    readme=[f"""# 永城 · Windows {version} 实机与通行记录

本机为 AMD Ryzen 9 8940HX、{core['gpu']}。帧率来自导出的 Windows 程序。加速模拟的功能案例与静态净空另列。测试使用隔离的 QA_01 目录。点击各项测试名称查看原始记录。

## 十五分钟连续骑行

{core['tested_start']} 开始，1920 × 1080，{core['renderer']}，均衡画面，60 帧上限，关闭垂直同步，行人和车流开启。沿推荐路线从牌坊街南口到东方大道，再转入返程。按真实时间记录主循环间隔，含等待限帧的时间。音频驱动为 Dummy，故本项不能验证扬声器效果。

| 测项 | 结果 |
|---|---:|
| 计时与里程 | {core['seconds']:.2f} 秒，{core['metres']/1000:.3f} 公里 |
| 画面帧数、平均帧率 | {core['frames']:,} 帧，{core['fps']:.2f} FPS |
| P50、P95 | {core['frame_ms']['p50']:.2f}、{core['frame_ms']['p95']:.2f} ms |
| P99、P99.9、最长 | {core['frame_ms']['p99']:.2f}、{core['frame_ms']['p999']:.2f}、{core['frame_ms']['max']:.2f} ms |
| 达到 33.334、50、100 ms 的帧 | {core['above33ms']}、{core['above50ms']}、{core['above100ms']} |
| Windows 峰值工作集 | {core['windows_peak_working_set_mib']:.1f} MiB |
| Godot 统计的峰值显存、绘制调用 | {core['vram_mib']:.1f} MiB、{core['peak_draws']:,} 次 |
| 加载累计分层资源、单次挂接最大耗时 | {core['cells']:,} 件，{core['max_upload_ms']:.2f} ms |
| 车身碰撞反馈、引擎报错 | {core['collisions']}、{len(core['engine_errors'])} 次 |

帧时间的 P99 指约 99% 的帧没有超过该数值。最慢一帧反映偶发停顿。图形内存为引擎每 50 帧的采样峰值。系统工作集取 Windows 进程高水位。首屏从程序初始化开始计，到街区和主界面就绪为止，可能命中磁盘和着色器缓存。首屏、选择起点和快速到达不计入连续驾驶。

| 记录 | 场景 | 画质 | 秒 | 首屏 ms | 平均 FPS | P99 ms | 最长 ms | ≥50 ms | 工作集 MiB | 显存 MiB |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"""]
    titles={'east':'两城往返','bridge':'沱河桥','newtown':'新城路口','market':'夜市掉头','avenue':'东方大道','loop':'新城环线','west':'返程','dense':'新城密集楼群'}
    for t,b in zip(tags,bms):
        place=titles.get(b.get('scenario','east'),b.get('scenario','east'))
        if b.get('lighting')=='dusk':place+=' · 暮'
        fr=b['frame_ms']
        readme.append(f"| [{t}]({t}.json) | {place} | {qname[b.get('quality',1)]} | {b['seconds']:.0f} | {b.get('boot_ms','—')} | {b['fps']:.2f} | {fr['p99']:.2f} | {fr['max']:.2f} | {b['above50ms']} | {b['windows_peak_working_set_mib']:.1f} | {b['vram_mib']:.1f} |")
    if core.get('peaks'):
        samples='、'.join(f"{p[3]:.1f} 秒处 {p[0]:.1f} ms（坐标 {p[1]:.0f}, {p[2]:.0f}）" for p in core['peaks'][:3])
        readme.append(f"\n长测的慢帧包括{samples}。坐标为局部东、南方向米制值。不同程序负载、电源与散热状态会改变结果。")
    else:readme.append("\n本次长测未记录超过 56 ms 的帧。不同程序负载、电源与散热状态会改变结果。")
    trip=data(win+'_trip')
    readme.append(f"""
## 操作与存档

将相同 EXE 和 PCK 拷入中文带空格的文件夹启动。[Windows 功能记录]({win}_batch.json) 合计 {progress} 个断言。部分测试复用同样的前置检查。后两组按采集画面数量列出。

| 项目 | 通过 | 输出画面 | 启动方式 |
|---|---:|---:|---|""")
    for thing in game:
        label=thing['step']
        mode='实机绘制' if label in ('menu','views','survey') else '无画面模拟'
        readme.append(f"| [{names[label]}]({thing['id']}.json) | {thing['passed'] or '—'} | {thing.get('shots') or '—'} | {mode} |")
    readme.append(f"""
## 带车流的行程

用游戏的上下车、辅助驾驶、红灯和回收逻辑运行。下表为模拟时间与玩家车辆每段的实际里程。主行程内建立 {trip['born']:,} 个活动实例，回收 {trip['recycled']:,} 个。车流会礼让和淡出，动态车辆偶有短暂交叠。反馈列仅统计玩家车身与静态碰撞体接触。

| 行程 | 距离 m | 用时 s | 最长静止 s | 等灯 s | 反馈次数 |
|---|---:|---:|---:|---:|---:|""")
    titles={'east':'摩托去新城','loop':'轿车绕街区','home':'轿车返老城','tower':'去崇法寺塔','waterfront':'从东方大道去水岸'}
    titles.update(twinride='轿车去双塔',southride='轿车去沱滨南路')
    for tag in [i for i in ['trip','pagoda','coast','twin','south'] if i in [x['step']for x in game]]:
        for part in data(win+'_'+tag)['roads']:
            assert part['completed']
            readme.append(f"| {titles[part['name']]} | {part['distance']:.1f} | {part['seconds']:.1f} | {part['idle']:.1f} | {part['signal_seconds']:.1f} | {part['contacts']} |")
    totals=collections.Counter(x['route'] for x in runs)
    readme.append(f"""
## 从源工程交叉检查

以下项目直接由 Godot 读取同一批城市烘焙数据和脚本。Windows 版本的文件哈希只取上面的导出记录。

- [车辆物理]({prefix}.json) 的 {len(runs)} 组线路全部完成。东向 {totals['east']} 趟、西向 {totals['west']} 趟，每方向摩托和轿车各 3 趟，分别变更出发位置、巡航速度和信号等待。另测环线、跨区返程与支线。以 60 Hz 计算物理。各路线合计静态碰撞反馈 {sum(x['contact'] for x in runs)} 次，最大单步高差 {max(x['dy'] for x in runs):.4f} 米。
- [步行寻路]({src}_walk.txt) {walk} 组通过。[巷道、廊桥和台阶]({src}_lanes.txt) 无失败。[推荐路线净空]({src}_clearance.txt) {clearance} 条无阻碍。
- [道路形状检查]({src}_roads.txt) 涵盖 {road['子段']:,} 个路段和 {int(road['轴线点数']):,} 个点。受限位置见[覆盖表](../../覆盖/受限点组.csv)，逐段计量见[覆盖说明](../../覆盖/覆盖说明.md)。几何通行与实地逐路核查分开统计。
- [Blender 深度回读]({blender}.json) 打开 {len(files)} 个源文件，所检查的链接、贴图与几何项无错误。可从[机位对照](../../机位/index.html)和[抽查](../../抽查/index.html)检查实际画面。

## 版本校验

- EXE　{report['hashes']['exe']}
- PCK　{report['hashes']['pck']}""")
    if unpack.exists():
        packed=data(win+'_unpack')
        assert packed['hashes']==report['hashes']
        keep(unpack)
        readme.append(f"- [解压验证]({unpack.name})　{packed['files']} 项文件通过 ZIP CRC 和清单复核。解压至新建的中文带空格路径，再启动并通过 {len(packed['passed'])} 个见闻相关检查。\n- ZIP　{packed['sha256']}")
    readme.append('\n本记录只反映本机和本次构建。未覆盖全部硬件、实地道路一致性、逐栋立面或公开发行合规性。')
    plain='\n'.join(readme)+'\n'
    (base/'性能与通行.md').write_text(plain,encoding='utf8')
    top=re.sub(r'\]\(([^)]+)\)',lambda m:']('+('../'+m[1][6:] if m[1].startswith('../../') else version+'/'+m[1])+')',plain)
    (dst/'性能与通行.md').write_text(top,encoding='utf8')
    for folder in (base,dst):
        for url in re.findall(r'\]\(([^)]+)\)',(folder/'性能与通行.md').read_text('utf8')):
            assert (folder/url).exists(),(folder,url)
    print('QA',version,'validated',len(bms),'timings |',progress,'checks |',len(runs),'drives |',len(files),'blends')
if __name__=='__main__':about(*sys.argv[1:])

