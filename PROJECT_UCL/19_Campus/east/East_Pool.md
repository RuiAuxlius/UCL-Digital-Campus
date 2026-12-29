# One Pool Street · Stratford

[pool.py](pool.py) 在 UCL East 的独立米制坐标系中生成建筑外部。东为 +X，北为 +Y，原点为经度 −0.011、纬度 51.5384。该模块不向 Bloomsbury 的工程写入任何内容。基础轮廓取自 [OpenStreetMap way 964277508](https://www.openstreetmap.org/way/964277508)，© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。本地 [ways.json](ways.json) 的 28 个平面点界定裙房、转角和向内退让的工作院。

## 实景校准

- [Lifschutz Davidson Sandilands 项目页](https://lds-uk.com/projects/education-and-healthcare/ucl-east-pool-street/)列出三层教学裙房、南北入口、尽端公共起居室及外挑遮阳构造。核对了设计团队发布的[首层平面](https://lds-uk.com/wp-content/uploads/2016/12/UCL-One-Pool-Street_ground-floor-plan.png)、[北面远景](https://lds-uk.com/wp-content/uploads/2016/12/1018_UCL_One_Pool_Street_N102_medresa4.png)、[河岸远景](https://lds-uk.com/wp-content/uploads/2016/12/1018_UCL_One_Pool_Street_N103_medresa4.png)与[工作院](https://lds-uk.com/wp-content/uploads/2016/12/1018_UCL_One_Pool_Street_N51_medresa4.png)。较高、较窄端朝向北侧的塔楼放在西翼，较矮塔楼的长面朝公园。各自平行于 OSM 轮廓中的长边，未强制正交。
- [RIBA 项目说明](https://www.riba.org/explore/awards/uk-awards/regional-awards/2026/london-awards-2026/ucl-one-pool-street/)写作 13、17 层，[Concrete Quarterly 2023 秋季刊第 25 页](https://www.concretecentre.com/TCC/media/TCCMediaLibrary/Concrete%20Quarterly%20Archive/2023/CQ284-Autumn-2023-DIGITAL-EDITION-v3.pdf?ext=.pdf#page=25)写作 12、16 层。按正面实景能辨认的白色挑檐间隔，模型采用 12、16 个重复居住层，各加一个退进的露台层，另有三层裙房。这是对计层差异的一种解释，未核实建筑竣工标高。
- 依据[斜角近照](https://lds-uk.com/wp-content/uploads/2016/12/1018_UCL_One_Pool_Street_N10_medresa4.png)、[长面细节](https://lds-uk.com/wp-content/uploads/2016/12/1018_UCL_One_Pool_Street_N91_medresa4.png)与[挑檐端部](https://lds-uk.com/wp-content/uploads/2016/12/1018_UCL_One_Pool_Street_N97_medresa4.png)，将白色圆角楼板、深灰窗裙、银色板、双竖梃及深红色格栅拆成独立三维构件。挑檐下圆斑用双层薄圆片近似阴影，未逐个切凿凹坑。深灰裙房的菱纹、楼梯间的锯齿立面和踏步印痕也由几何生成。参考照片只用于对照，建筑上未贴入任何参考图片。
- [UCL Estates 可持续住宅记录](https://www.ucl.ac.uk/estates/news/2023/nov/one-pool-street-sustainable-accommodation-ucl)确认三层露台、研究花园及绿屋面。模型补入花池、多干树、座椅和屋面设备。露台铺装、植物品种及机房布局为推测。研究花园、独立设备房及场地由周边模块分别处理，未逐项建模。

## 模型边界与复原

楼层高 2.963 米、裙房露台标高 12.59 米、首个完整住宅层 15.56 米、两塔长 43.49 米与 40.207 米、进深约 12 米。这些是根据透视和窗格数量推算的建模参数。屋顶女儿墙及附属构件另计。北入口显示收进玻璃幕墙后的接待台、标识与少量室内陈设，主入口和上层房间没有贯通式室内。漫游停在北门外，建筑开放条件以校方为准。

在 Blender 中用「50 One Pool Street」查找各分组。50、58 从公园方向看双塔，51 看河岸长面，52 对准北门，53、57 看挑檐和百叶，54 观察露台，55 为鸟瞰，56 看南侧工作院，59 看咖啡区。由 `patterns()` 创建的重复图案与树木使用集合实例，修改源几何即可联动。

单独验证时在 `19_Campus` 目录运行以下命令，首条命令无须加载 Blender，后面三条用项目的 bpy 环境检查整合后的 East 场景。整合时在 East 构建器中注册 `pool.PALETTE` 并调用 `pool.build()`，面板材质使用 `interiors.material`，`apply_materials()` 为深色裙房、浅色预制板和烤漆格栅分别设置细骨料、表面微法线与清漆。保留现有 [parse.py](parse.py) 的节点顺序以固定两塔的方向。

```sh
PYTHONPATH=.:east:../04_Scripts ../../.venv/bin/python -c 'import pool,geo,campus_api as api; pool.build(); print(len(geo.DATA), len(geo.REFS), list(api.CAMERAS))'
../../.venv/bin/python east/build_east.py EastReview --draft
../../.venv/bin/python audit_walk.py EastReview --full
../../.venv/bin/python make_plates.py EastReview 50,52,53,55 --width 960 --spp 8
```

优先补拍同一时段的正北与西面长焦全景、南北两个入口的正面和斜侧面、挑檐下方与窗裙交界。若获准进入公共露台，拍下地面、栏板、支柱和塔楼衔接处，并记录一段砖缝或栏板的长度。避免拍到住户及私人房间内部。
