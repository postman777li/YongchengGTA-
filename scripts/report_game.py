"""Collect metrics and validation results once the exported executable passes.
Uses the QA sandbox only. Does not collect the regular user's game/photo data."""
from pathlib import Path
import json,os,statistics,sys,csv,shutil
ROOT=Path(__file__).resolve().parents[1]
LOG=ROOT/'work/logs'
PROFILE=Path(os.environ.get('APPDATA',''))/'Yongcheng/TwinTown/QA_01'
REVIEW=ROOT/'05_review'
def load(p):return json.loads(Path(p).read_text('utf-8-sig'))
def report(tag,qa,profile):
    dst=REVIEW/'qa'
    dst.mkdir(exist_ok=True,parents=True)
    data=load(LOG/(tag+'_summary.json'));bench=data['game']
    testing=load(PROFILE/qa/'results.json')
    route=load(PROFILE/profile/'results.json')
    runs=load(LOG/'route_tests.json')
    for path in [PROFILE/qa/'results.json',PROFILE/profile/'results.json']:
        shutil.copyfile(path,dst/(path.parent.name+'.json'))
    for file in [tag+'_system.csv',tag+'_summary.json','route_tests.json']:
        shutil.copyfile(LOG/file,dst/file)
    def m(k):return f"{bench['frame_ms'][k]:.2f}"
    def pk(k):return round(data['peak'][k])
    no_errors=not (route['failures'] or bench.get('injuries',[]) or testing['failures'] or [r for r in runs if not r['passed']])
    st=(f"""# Windows 双城试驾记录

导出版本 {testing['version']}，本地 Windows 单机。运行副本位于含空格和中文的目录。使用独立的 QA 存档与相册。数据见本目录下同名 JSON 和 CSV。验证脚本在游戏正常的更新循环里输入按键或油门与转向。

## 连续运行
| 项目 | 本次测量 |
|---|---|
| 显卡 | {bench['gpu']} |
| 渲染 | {bench['renderer']}，{bench['resolution'][0]} × {bench['resolution'][1]}，均衡，60 FPS 上限，关闭垂直同步 |
| 时间与路程 | {bench['seconds']:.2f} 秒，{bench['metres']*.001:.3f} 公里，含路口等待 |
| 图像帧数与均值 | {bench['frames']:,} 帧，{bench['fps']:.2f} FPS |
| 帧间隔中位数 / P95 | {m('p50')} / {m('p95')} 毫秒 |
| P99 / P99.9 / 最长 | {m('p99')} / {m('p999')} / {m('max')} 毫秒 |
| 超过 33.33 / 50 / 100 毫秒 | {bench['above33ms']} / {bench['above50ms']} / {bench['above100ms']} 帧 |
| 操作系统进程峰值 | 工作集 {pk('rss_MiB')} MiB，提交量 {pk('commit_MiB')} MiB |
| 显存 | 全机 nvidia-smi 采样最高 {pk('total_vram_MiB')} MiB，引擎内统计最高 {bench['vram_mib']:.1f} MiB |
| 流送 | 期间载入 {bench['cells']} 个分层资源，最耗时的一次挂接 {bench['max_upload_ms']:.2f} 毫秒 |
| 驾驶事件 | 碰撞触发 {bench['collisions']} 次，实车流开关 {'开' if bench['traffic'] else '关'} |
| 测试错误 | {bench.get('injuries',[])} |

帧时间取两次过程更新间隔，包含等待限帧的时间。CSV 每约 2.5 秒记录工作集和显卡采样，可能错过瞬时占用。显卡驱动、散热与后台程序会改变结果。声音驱动使用 Dummy，测试不评价扬声器回放质量。首屏等待和快速到达不计入驾驶帧时间。双城之间没有读图切屏。

## 实际按钮和物理步骤

- Windows 功能脚本通过 {len(testing['passed'])} 项，未通过 {len(testing['failures'])} 项。
- 道路沿线检查与驾驶模拟分开记录。{len(runs)} 组驾驶测试中通过 {len([r for r in runs if r['passed']])} 组。双向主路分别用摩托与轿车做三档巡航速度试验，单组每秒 60 个物理步骤。无画面的加速测试用于判断是否走得通，帧率仅看上表。
- 行人、摊贩、交通车和非机动车在附近加载，离开回收。连续操作试验共创建 {route['born']} 个活动实例，回收 {route['recycled']} 个。启动时安排人物在默认停车位旁，赴新城后按正常操作下车、步行换乘和返程。

| 行程 | 米 | 用时秒 | 最长静止秒 | 信号等待秒 | 碰撞次数 | 结果 |
|---|---:|---:|---:|---:|---:|---|
""")
    for r in route['roads']:
        title={'east':'老城到新城 · 摩托','loop':'东方大道环线 · 轿车','home':'新城回老城 · 轿车'}.get(r['name'],r['name'])
        st+=f"| {title} | {r['distance']:.1f} | {r['seconds']:.1f} | {r['idle']:.1f} | {r['signal_seconds']:.1f} | {r['contacts']} | {'通过' if r['completed'] else '检查'} |\n"
    st+='\n车流采用礼让和淡出。碰撞次数只统计玩家载具的静态碰撞反馈，动态车辆之间偶尔会发生让行时的透明交叠。所有道路、转弯、信号时序和用时都只供游玩。\n'
    (dst/'性能与通行.md').write_text(st,encoding='utf8')
    print(st)
    if not no_errors:raise RuntimeError('Some tests failed')
if __name__=='__main__':report(*sys.argv[1:4])
