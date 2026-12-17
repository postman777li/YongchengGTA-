# 永城双城 · 老城与新城 4.0.0

河南永城的 Windows 单机城市漫游游戏。第四版使用 Unreal Engine 5.9，从永城一高校门前出发，老城、新城和沿河道路处在同一张地图中。

**[下载第四版 Windows 游戏](https://github.com/postman777li/YongchengGTA-/releases/tag/v4.0.0)**　·　[键位与地图](PLAY.txt)　·　[第三版下载](https://github.com/postman777li/YongchengGTA-/releases/tag/v3.0.0)　·　[全部版本](https://github.com/postman777li/YongchengGTA-/releases)

完整解压约 1.05 GB 的游戏 ZIP，双击 `永城双城.exe`，选择画质后按回车。也可以直接运行 `Yigao.exe`。请保留同目录的 Engine 和 Yigao 文件夹。游戏使用 DirectX 12，无需安装虚幻编辑器。

![永城一高，第四版实机画面](01_reference/实机4/gate5.png)

## 从一高到牌坊街

1. 用鼠标转动视角，WASD 行走，按住左 Shift 跑步，空格跳跃。面向校门，右前方的公告栏旁停了一排两轮车。
2. 走近车辆按 **F**，按 W 驶出车位，A 和 D 转向，S 减速或倒车，空格刹车，H 鸣笛或响铃。再按 F 下车。
3. 按 **M** 打开地图。按 **2** 到体育馆，**3** 到城市之星，**8** 到牌坊街，**1** 回一高。左键拖动、滚轮缩放，右键前往选点附近道路。Shift 加右键可指定原始落点。

| 体育馆 | 城市之星附近 |
| --- | --- |
| ![体育馆](01_reference/实机4/street4.png) | ![城市之星](01_reference/实机4/city4.png) |
| **一高门前骑行** | **牌坊街** |
| ![骑行](01_reference/实机4/riding4.png) | ![牌坊街](01_reference/实机4/paifang4.png) |

![第四版游戏地图](01_reference/实机4/atlas4.png)

## 本版范围

第四版包含定制主角、步行与跑跳动作、汽车和两轮车、沿预设路线活动的行人与车流，以及可选点的全城地图。骑手使用三种固定坐姿，上下车直接切换。路口灯色固定。楼体、店铺、绿化和道路细节含估绘与重复设计，请勿用于现实导航。

第三版的任务、战斗、昼夜和天气切换尚未移植。两版独立运行，存档不互通。将两个版本的文件夹放在同一目录并保留原名，第四版启动器就能打开经典版。

## 工程资料

- [第四版制作脚本](07_yigao_demo/src)包含街区转换、校园和地标建模、道路设施、植被、材质、UE 蓝图生成及打包工具。旧目录名沿用了首个校园场景。全城装配入口为 `world4.py`，实例材质保存步骤见 `runtime_materials.py`。
- [Windows 启动器源码与编译步骤](07_yigao_demo/launcher4)和[地图快捷点](07_yigao_demo/atlas.json)可单独查看。第四版以 Release 中的已打包游戏交付。此仓库不含完整虚幻编辑器工程、引擎资源、角色源文件或工作缓存，无法仅凭此目录重新打包整个游戏。
- [04_game](04_game) 是保留的 Godot 第三版工程。[第三版编译说明](https://github.com/postman777li/YongchengGTA-/tree/v3.0.0#运行工程) · [实景笔记](01_reference/实景与依据.md) · [街区复核](01_reference/街区复核.md)。

Windows x64 Development 构建，未做商业代码签名。游戏包 SHA-256 为 `f1da82cd300f70d25aadab45c83af6c30b16f023bf4e0b2135599be5f198099b`。

© OpenStreetMap contributors · Overture Maps Foundation · 衍生城市数据库采用 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。[来源与鸣谢](NOTICE/第四版/来源与鸣谢.txt) · [使用说明](NOTICE/第四版/使用说明.txt)。衍生数据库和组件许可随游戏包提供。角色、引擎与其他作品各自适用相应许可。
