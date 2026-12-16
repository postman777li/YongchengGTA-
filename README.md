# 永城 · 老城与新城 3.0.0

河南永城的 Windows 单机开放世界游戏。老城、新城和沿河联络路在同一个三维场景中。

**[获取本版 Windows 压缩包](https://github.com/postman777li/YongchengGTA-/releases/tag/v3.0.0)**　·　[版本存档](https://github.com/postman777li/YongchengGTA-/releases)　·　[键位与帮助](PLAY.txt)　·　[实景笔记](01_reference/实景与依据.md)

解压整个文件夹，双击 `Yongcheng.exe`。请保留同一版本的 `Yongcheng.pck`。程序未使用商业代码签名。离线可玩，游戏存档留在本机。

![老城街口，角色实机](01_reference/实机3/old_088.jpg)

## 3.0 走一趟欧亚路

按 **M** 打开地图，按 **/** 搜「体育馆入口」，回车定位，按 **F** 出发。沿欧亚路向东经过观湖壹号、牡丹路和幸福里三期，到一高南门。也可以直接搜「永城一高」或双击地图选点，右键设导航。

走几步后按住 **Shift** 加速，空格跳跃，落地急转再松键。这一版有八套角色外观和 31 段真人动捕，加入脚部接触修正、表情和手脚对位。按 **X** 换肩，**Shift + N** 看落日，**N** 切换昼夜，**Y** 切换阵雨。

| 永城一高 | 加速跑 |
| --- | --- |
| ![一高](01_reference/实机3/school_140.jpg) | ![跑步](01_reference/实机3/sprint_098.jpg) |
| **开门上车** | **雨中驾驶** |
| ![开门](01_reference/实机3/enter_050.jpg) | ![驾驶室](01_reference/实机3/rain_095.jpg) |
| **城市之星** | **星悦荟** |
| ![城市之星](01_reference/实机3/star_101.jpg) | ![星悦荟](01_reference/实机3/retail2_061.jpg) |

走到车旁按 **F**。第三人称靠近停稳的五类品牌轿车前门时可看开门入座，其他情况仍直接切换。**C** 切到驾驶室。停稳按 **I** 接单，到站按 **Q** 交接。**B** 翻手记，**K** 进入虚构关卡「夜航银行」。

### 编辑人物与动作

用 Blender 4.5 LTS 在项目根目录执行下方命令。脚本从游戏数据生成带贴图、表情形态键、骨骼和动作的主角工程。场景内按空格播放，动作编辑器可选其他片段。游戏内还叠加实时脚步修正、手指和转向控制。

```shell
blender --background --factory-startup --python-exit-code 1 --python scripts/actor_blend.py
```

[画面与动作来源](01_reference/画面与动作.md)　·　[街区参考与估绘范围](01_reference/街区复核.md)　·　[上版街区工程生成方法](https://github.com/postman777li/YongchengGTA-/tree/v2.0.0#blender-45-lts-街区文件)

## 运行工程

1. 用 Godot 4.8 标准版导入 [04_game/project.godot](04_game/project.godot)，首次打开等待贴图和声音导入。
2. 按 F5 从主场景启动。重新导出时请为 Windows Desktop 预设选择一个空文件夹。
3. `world/*.yc` 是游戏运行用的分区数据。已包含烘焙后的街区、碰撞、地图、模型与声音。游戏本身无需安装 Python 和 Blender。
4. `scripts` 保存制作者的建模及测试脚本。重新制图还需要源数据、素材库和 Blender 工程。仓库不含大型工作缓存、工具安装包、参考视频和本机账户文件。

## 使用范围与来源

仅供游戏体验。未实测的楼高、立面、店铺、路宽、绿化与水域设计均含估算或虚构，不能用于现实导航或判断现实水域安全。

© OpenStreetMap contributors · Overture Maps Foundation · 衍生城市数据库 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。见 [数据目录](02_city/edition01) 和 [来源及许可](NOTICE/来源与鸣谢.txt)。数据库许可与代码、美术、字体和引擎的许可分别适用。

本版 ZIP SHA-256 为 `d7501c022781ac860f15f923c0ecb43b8da70538a15c7568390826a8f1df3d8f`。
