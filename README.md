# 永城 · 老城与新城 1.0.0

河南永城的 Windows 单机开放世界游戏。老城、新城和沿河联络路在同一个三维场景中。

**[获取本版 Windows 压缩包](https://github.com/postman777li/YongchengGTA-/releases/tag/v1.0.0)**　·　[版本存档](https://github.com/postman777li/YongchengGTA-/releases)　·　[键位与帮助](PLAY.txt)　·　[实景笔记](01_reference/实景与依据.md)

解压整个文件夹，双击 `Yongcheng.exe`。请保留同一版本的 `Yongcheng.pck`。程序未使用商业代码签名。离线可玩，游戏存档留在本机。

## 运行工程

1. 用 Godot 4.8 标准版导入 [04_game/project.godot](04_game/project.godot)，首次打开等待贴图和声音导入。
2. 按 F5 从主场景启动。重新导出时请为 Windows Desktop 预设选择一个空文件夹。
3. `world/*.yc` 是游戏运行用的分区数据。已包含烘焙后的街区、碰撞、地图、模型与声音。游戏本身无需安装 Python 和 Blender。
4. `scripts` 保存制作者的建模及测试脚本。重新制图还需要源数据、素材库和 Blender 工程。仓库不含大型工作缓存、工具安装包、参考视频和本机账户文件。

## 使用范围与来源

仅供游戏体验。未实测的楼高、立面、店铺、路宽、绿化与水域设计均含估算或虚构，不能用于现实导航或判断现实水域安全。

© OpenStreetMap contributors · Overture Maps Foundation · 衍生城市数据库 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。见 [数据目录](02_city/edition01) 和 [来源及许可](NOTICE/来源与鸣谢.txt)。数据库许可与代码、美术、字体和引擎的许可分别适用。

本版 ZIP SHA-256 为 `15bd2b148dd7c55c9ff6d5ccc18d0276875e14db6d41b06f8f76e5fe3dba4d89`。
