# Gordon Square 与 Bedford Way · 两座学院和图书馆

两个模型由 [ioe_arch.py](ioe_arch.py) 在同一个校园米制坐标系中创建。Blender 中的「25 Gordon Square」和「26 Bedford Way」分别包含建筑本体，下设立面、楼梯、藏书、阅览与灯光等子集合。「27  /  Inside Bloomsbury」放置静态摄影机，「28  /  Walkthroughs」放置轨迹摄影机。按摄影机名称选取并设为活动摄影机，从第 1 帧开始播放。

| 场所与镜头 | 公开资料可核实的部分 | 本版近似处理 |
|---|---|---|
| 31–34 Gordon Square，60、61 | [Institute of Archaeology Library](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/institute-archaeology-library)确认朝向广场的入口、地址及五楼馆舍。[UCL 馆史](https://www.ucl.ac.uk/library/about-us/our-history)说明学院于 1958 年迁至这里。 | 以测绘轮廓为底，重排窗格，加入浅色窗框、挑檐、檐下蓝面和灯具。台阶数、侧坡与折返梯尺寸待现场核实。门扇为漫游保持开启。 |
| 考古图书馆，62、63、69 | [学院介绍](https://www.ucl.ac.uk/social-historical-sciences/archaeology/about-us/institute-archaeology-library)和[读者记录](https://www.ucl.ac.uk/lccos/ucl200-lccos/beyond-book/beyond-book-maggie-chen)描述藏书与桌面绿植。[书架通道照片](https://commons.wikimedia.org/wiki/File:IOA_library.jpg)显示红色地毯、暖木书架及书端。 | 以门厅、展陈、楼梯和五楼为主。约 17.96 米为五楼模型标高。重复书架、座位、图书颜色、馆藏号、灯饰、陶器与书桌静物均为展示设定。中间各层主要连接楼梯平台。 |
| IOE，64、65、68 | [Historic England 1246932](https://historicengland.org.uk/listing/the-list/list-entry/1246932)记载 Denys Lasdun 团队的分层设计、混凝土、青铜色阳极氧化铝以及扩建时间。[校方访问说明](https://www.ucl.ac.uk/ioe/about-ioe/contact-ioe/visitor-accessibility)确认 Bedford Way 位于 Level 3，步行广场位于 Level 4。 | 重构沿街框架、退入门厅、楼梯塔、采光窗和露台。上部教学楼与侧翼以外观为主。大厅、柜台和楼梯尺寸参照照片估计，电梯仅做门扇与门套。 |
| IOE Library / Newsam，66、67 | [图书馆说明](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/ioe-library)和[官方导览逐字稿](https://mediacentral.ucl.ac.uk/assoc_files/24C4I1G4.pdf)指明 Level 4 馆门和服务台，以及连接楼层的中央楼梯。[实景](https://commons.wikimedia.org/wiki/File:IOE_Newsam_Library.JPG)展示圆柱、白色护栏、浅木扶手和中庭。 | 三层模型标高分别为 0.064、3.910、7.696 米，利用真实楼板开洞与梯段相连。三座玻璃锥形天窗、书库布局、红色座椅和咨询台为解释性重建，未核对每个书架及近期翻新变化。 |

完整照片来源及各图对应观察项见[参考图片表](reference/institutes/SOURCES.md)。外墙、藏书及室内陈设均以独立几何制作。建筑定位参考 [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 的[本地投影数据](geo/LICENSE.md)，使用 way 40205772、51517608、868884091、789265602 等。调整立面时同步检查 `EXCLUDE`，防止扩展街区重复生成实体。现场使用条件以校方为准。

## 恢复、定位和复核

在 `19_Campus` 目录使用项目 Python 环境，包括 bpy、NumPy 及 Shapely。脚本需要相邻目录 `../04_Scripts`、原 GIS 和材质文件，并依赖本目录的 `geo/ways.json`。以下流程生成独立草稿，避免覆盖正式工程。

```sh
PY=../../.venv/bin/python
"$PY" tools/test_ioe_arch.py
"$PY" build_campus.py InstitutesReview --draft --modules ioe_arch --start 60
"$PY" audit_walk.py InstitutesReview --full
"$PY" make_plates.py InstitutesReview 60,61,62,63,64,65,66,67,68,69 --width 960 --spp 8
```

`tools/test_ioe_arch.py` 仅测本模块实体，按约 12 厘米采样，三条折线长约 156.15、71.85、45.24 米。纯几何结果见 `logs/ioe_arch_preflight.json`。第一版中 66、67 号镜头被立柱遮挡，Level 4 上平台和最后一级之间还存在约 4 厘米缝隙。调整镜位并补齐金属收边后，综合样片可见开放楼梯和玻璃天窗。检测从街道上开始的轨迹时须包括街道模块，整合工程在 `--modules` 末尾加 `,bloomsbury` 或使用主项目构建清单。单模块草稿不会生成完整街道和邻楼。

## 建议现场补拍

- Gordon Square 从对面步道各拍一张整面和斜角，保留下方台阶及顶部女儿墙。室内若允许，从五楼馆门拍向长轴，再从窗侧回拍书架端头，补一张含书桌、椅面与地毯接缝的近景。
- Bedford Way 从对街建筑转角拍入口柱网，从西广场拍外部楼梯和露台；室内按许可补拍 Level 3 和 4 之交的楼梯全景、图书馆中庭三个楼层的栏板、天窗和吊顶。记录地砖或柱距中的一个实测长度有助于比例校准。
- 选择空场时段，遵循馆方摄影与测绘规定，镜头避开读者、证件和电脑内容。原始焦距、相机大致高度、日期与视角标注比去畸变后拼接的全景更有利于复核。
