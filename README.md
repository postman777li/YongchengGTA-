# 永城 · 老城与新城 2.0.0

河南永城的 Windows 单机开放世界游戏。老城、新城和沿河联络路在同一个三维场景中。

**[获取本版 Windows 压缩包](https://github.com/postman777li/YongchengGTA-/releases/tag/v2.0.0)**　·　[版本存档](https://github.com/postman777li/YongchengGTA-/releases)　·　[键位与帮助](PLAY.txt)　·　[实景笔记](01_reference/实景与依据.md)

解压整个文件夹，双击 `Yongcheng.exe`。请保留同一版本的 `Yongcheng.pck`。程序未使用商业代码签名。离线可玩，游戏存档留在本机。

![永城双城主菜单](01_reference/实机/title.jpg)

## 从体育馆出发

按 **M** 打开双城地图。按 **/** 搜索「体育馆入口」，回车定位，再按 **F** 到达。站在欧亚路上看交通路两侧的住区，往东经过观湖壹号、牡丹路和幸福里三期，可到永城一高。继续往东是人民医院、七小和金博大。夜里可以去城市之星和亿丰不夜城。

| 观湖壹号 | 永城一高 |
| --- | --- |
| ![观湖壹号](01_reference/实机/front.jpg) | ![永城一高](01_reference/实机/school.jpg) |
| **点选楼群** | **沿街驾驶** |
| ![双城地图](01_reference/实机/school_map.jpg) | ![沿街驾驶](01_reference/实机/driver.jpg) |
| **城市之星** | **亿丰不夜城** |
| ![城市之星](01_reference/实机/star_n.jpg) | ![亿丰不夜城](01_reference/实机/row.jpg) |

地图双击前往任意位置，右键设导航，选到屋顶或水面会就近寻找落脚处。部分楼群能显示名称和模型估计层数。参照的公开资料和仍待复核的细节见 [街区复核](01_reference/街区复核.md)。

街上靠近车辆按 **F**，停稳按 **I** 接单。骑车送货、开轿车载客，或到中心汽车站开中巴。到站按 **Q** 交接。人车有碰撞，街头冲突会引发追捕。按 **K** 可进入独立虚构关卡「夜航银行」。车辆造型及品牌标识为自行绘制的近似表现。

![中心汽车站](01_reference/实机/central.jpg)

### Blender 4.5 LTS 街区文件

在项目根目录分别执行下面的命令，可以从随仓库提供的游戏网格生成组件库和 12 个可编辑场景，最后回读检查。文件生成在 `03_blender/2.0.0`，不会重写已有同名场景。准备移动文件时请保留 `04_game/assets` 的相对路径。

```shell
blender --background --factory-startup --python-exit-code 1 --python scripts/street_blend.py -- library
blender --background --factory-startup --python-exit-code 1 --python scripts/street_blend.py -- streets
blender --background --factory-startup --python-exit-code 1 --python scripts/street_blend.py -- verify
```

## 运行工程

1. 用 Godot 4.8 标准版导入 [04_game/project.godot](04_game/project.godot)，首次打开等待贴图和声音导入。
2. 按 F5 从主场景启动。重新导出时请为 Windows Desktop 预设选择一个空文件夹。
3. `world/*.yc` 是游戏运行用的分区数据。已包含烘焙后的街区、碰撞、地图、模型与声音。游戏本身无需安装 Python 和 Blender。
4. `scripts` 保存制作者的建模及测试脚本。重新制图还需要源数据、素材库和 Blender 工程。仓库不含大型工作缓存、工具安装包、参考视频和本机账户文件。

## 使用范围与来源

仅供游戏体验。未实测的楼高、立面、店铺、路宽、绿化与水域设计均含估算或虚构，不能用于现实导航或判断现实水域安全。

© OpenStreetMap contributors · Overture Maps Foundation · 衍生城市数据库 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。见 [数据目录](02_city/edition01) 和 [来源及许可](NOTICE/来源与鸣谢.txt)。数据库许可与代码、美术、字体和引擎的许可分别适用。

本版 ZIP SHA-256 为 `bc0edeb288ec19043ade4c41499ccfb46fe61b347cd7680fd3d964538775949f`。
