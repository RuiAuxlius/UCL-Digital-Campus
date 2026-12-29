# UCL East · Marshgate

[marshgate.py](marshgate.py) 使用 Stratford 的独立坐标系，原点为经度 −0.011、纬度 51.5384，米制，东为 +X，北为 +Y。[OpenStreetMap 建筑 964277509](https://www.openstreetmap.org/way/964277509) 提供外墙控制点和河侧阳台的偏移位置，原始记录见 [ways.json](ways.json)。项目随校园底图一起使用，底图来源 © OpenStreetMap contributors，[ODbL 1.0](https://www.openstreetmap.org/copyright)。与 Bloomsbury 主场景分开构建。

## 建筑证据

- [Stanton Williams 的项目说明及各层平面、剖面](https://www.archdaily.com/1007563/marshgate-ucl-east-building-stanton-williams) 和[建筑师竣工说明](https://stantonwilliams.com/en/journal/marshgate-ucl-east-reaches-practical-completion-1) 是体量及退台研究的主要依据。用南边线定轴，把首层、二层、四层、七层和八层平面与底图长边对齐。两翼之间留出退进的玻璃连接体和中庭屋面。
- [Techrete 的施工记录](https://techrete.com/project/marshgate/) 和[预制板样本册](https://techrete.com/wp-content/uploads/2022/01/Marshgate-Brochure-Web-1.pdf) 展示构件模具、板缝、窗组和立面照片。模型以独立的带倒角的预制竖肋、内退窗组和分段腰线表现这些层次，未按施工清单逐件建档。
- [Concrete Quarterly 第 284 期，第 20–25 页](https://www.concretecentre.com/TCC/media/TCCMediaLibrary/Concrete%20Quarterly%20Archive/2023/CQ284-Autumn-2023-DIGITAL-EDITION-v3.pdf?ext=.pdf#page=20) 与 [KEIM 工程介绍](https://www.keim.com/en-es/references/university-college-london/) 用于区分底座的木模纹理与高处的浅米色凿毛面，核对河侧入口挑台及深色包边。现场照片仅供比对，整个立面由三维构件生成。

## 在工程内查看

| 机位 | 观察内容 |
|---|---|
| 40、43、46 | 河岸立面、挑空入口、阳台与檐底 |
| 41、45 | 北立面的两翼高度差、斜向金属体块与凹进的玻璃连廊 |
| 42、47 | 南侧层层退台、外遮阳带和西侧长立面 |
| 44 | 屋顶天窗、露台、女儿墙与设备带 |

在校区生成器中先合并 PALETTE，再运行 build()。编译 Blender 网格后调用 apply_materials()，计算基于世界坐标的混凝土颗粒、木模接缝和耐候钢色差。纯 Python 几何检查可以跳过该步骤。东侧路线沿外墙进入挑檐下，在玻璃门外结束。

## 精度与限制

南向长边约 83.37 米。根据 A-A 及 B-B 剖面比例和立面照片，模型采用 9.47、17.76、30.04 米三个水平分段，西翼顶约 45.86 米、东翼顶约 52.18 米。这些数值是绘图参数。OSM 标注的 12 层与建筑师公开楼层图的编号方式并不一致，模型采用剖面相对关系。没有竣工标高或激光点云。窗格总数、叶片宽度、设备排布、首层细部、玻璃色泽、字牌和灯具均有推定。建筑只制作外景及玻璃后可见的门厅局部，不包含室内动线或可使用的实验空间。若能获准现场拍摄，建议优先补充正对河侧阳台和西侧入口的水平照片、南侧退台的斜视照片，以及预制竖肋同窗框交接的近照，并记录相机位置和日期。
