# 从 South Cloisters 穿过日本庭园

这个场景从 Wilkins 南回廊的短桥出发。穿过鹅卵石色的小铺块，沿左侧缓坡可以接到餐厅楼梯。走正中四级宽阶会到 Student Centre 门前的高台。右转则可以从纪念碑背面绕去 Bernard Katz 楼的 Garden Room。

场景将不同时期的照片、地图和标高合在一起。座位使用情况、植物季相和画面天气取雨后春季。空间尺度服务于建筑可视化，不能作为实地通行、无障碍或工程施工依据。

## 在 Blender 里看哪里

在 Outliner 中搜 `86 Japanese Garden` 选择景观组件。树丛、灌木和格栅等重复物使用集合实例。修改共享源将影响所有实例。独立调整一株树时可以仅移动对应实例。机位名称均以 `Japanese Garden` 开头。

| CAM | 观察位置 | 建议检查的细节 |
|---|---|---|
| 1660、1661、1680 | 从南回廊入园、从高台回看 | 拱窗、穹顶、木座边缘与开放地坪的视差 |
| 1662–1664、1670、1689 | 中央宽阶、长坡和扶手收口 | 主台阶的数量、石鼻、对比条、排水、小灯和实际路线 |
| 1665–1667、1682、1688 | Japan Monument | 阶梯形花岗岩基座、日文面、英文面、侧边题字、环形铺地 |
| 1668、1669、1674、1677–1679、1683、1685、1686 | 植物与长凳 | 木纹开裂、端部紧固件、三脚撑架、花瓣、冠层缝隙中的穹顶 |
| 1671、1672、1675、1681 | 三处出入口 | 餐厅下行口、Student Centre 门廊和 Garden Room 玻璃侧门 |
| 1673、1684、1687 | Fragments of Memory | 从瓶口、白色金属表面到断裂处的内壁、金边和支撑片 |
| 1676 | 高处总览 | 七片有地图依据的种植带、短桥、餐厅楼梯和两处平台 |

三条新增动画在总装时动态编号。按标题查找可以避开不同版本的编号变化。表内距离按 24 fps 动画眼位采样，仅表示虚拟摄影机在三维空间中的路程。

| 路线后缀 | 长度 | 帧数 | 衔接 |
|---|---:|---:|---|
| South Cloisters to the Lower Refectory turn | 28.80 m | 563 | 从桥上转入长坡，在高台接餐厅下行楼梯 |
| Japan Monument and the Garden Room | 31.76 m | 621 | 从原 Student Centre 路线终点起步，经碑的正面和侧边绕回 Garden Room 外门 |
| Upper terrace, the four steps and cherry seats | 35.63 m | 697 | 从餐厅楼梯口横穿平台，沿四级宽阶下行，经种植床回到铺装分界 |

## 如何从资料推定建筑

### 轮廓、铺装与楼梯

使用项目的局部米制坐标，+Y 方向约为真北顺时针 55.7°。本文的左、右均以从南回廊看向 Student Centre 为准。图层的平面控制点来自 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。数据快照位于 `19_Campus/geo/ways.json`。

- [庭园步行区 89999852](https://www.openstreetmap.org/way/89999852) 与 [ACBE 楼体 90016554](https://www.openstreetmap.org/way/90016554) 解释了下层采光井为何能从行人脚下通过。步行边界与建筑外缘相差约两米的地方留出检查和排水带。短桥沿用旧模型，步行面标高为 +0.704 m。
- [步级中心线 681098591](https://www.openstreetmap.org/way/681098591)、[西侧坡道 845163817](https://www.openstreetmap.org/way/845163817)、[餐厅楼梯 90028607](https://www.openstreetmap.org/way/90028607) 和 [UCL200 官方参观手册](https://about.ucl.ac.uk/ucl200-exhibition/access-resources/visual-story/index.html) 共同确定两种到达方式。手册明确写了四级台阶与一条带坡度的替代路径。模型主梯每级升高 0.165 m，坡道约长 13.28 m，均为校准值。现场临展板未按特定展期摆放。
- 七片主要种植床取 [845163809](https://www.openstreetmap.org/way/845163809) 至 [845163815](https://www.openstreetmap.org/way/845163815) 的多边形。两处角部收边、花坛高度、木材截面、砖纹、嵌灯、窗洞及步道上方排水井盖穿插照片推定。[景观设计方 Colour](https://www.colour-udl.com/case-studies/the-student-centre-university-college-london) 的照片提供了长木座、八角种植池、支撑绑扎及细叶地被的近景。[Nicholas Hare 建筑师资料](https://www.nicholashare.co.uk/projects/view/new-student-centre-ucl) 与 [UCL Estates](https://www.ucl.ac.uk/estates/case-studies/2021/jun/ucl-student-centre) 用于核对回廊和入口联系。
- [UCL–Japan Youth Challenge 的校园历史页](https://www.ucl-japan-youth-challenge.com/about/history/) 包含航拍与两侧立面，说明 2019 年 Sakura 项目向 UCL 捐赠了 12 株樱花树，其中一部分种在庭园。模型布置了 14 个乔木及多干树实例，包含樱花与其他庭园树木。具体品种、株数与树冠形状未经树木普查确认。

### 标高与模型过渡

按 `survey/topography.py` 从英国环境署 [1 m Last Return DSM](https://environment.data.gov.uk/spatialdata/lidar-composite-digital-surface-model-last-return-dsm-1m/wcs?SERVICE=WCS&REQUEST=GetCapabilities) 读数。来源与裁切边界见 `survey/dsm.source.json`。© Environment Agency 2022。包含 OS 数据，© Crown copyright and database right，采用 [OGL 3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)。

| 模型坐标 X、Y | DSM 高度 m ODN | DTM 高度 m ODN | 解读 |
|---|---:|---:|---|
| 0、−28 | 27.003 | 27.003 | Main Quad 中轴，接近本项目零点 |
| 32、27 | 27.671 | 23.804 | 短桥上方与下层采光井 |
| 35、34 | 27.614 | 23.793 | 入园铺装 |
| 35、42 | 27.699 | 23.840 | 中部下坪 |
| 20.795、49.480 | 28.411 | 23.704 | 餐厅转角平台 |
| 35、54 | 28.401 | 23.899 | Student Centre 门前 |
| 35、93 | 25.120 | 25.118 | Gordon Street 对应路面 |
| 17、32 | 23.621 | 23.620 | 餐厅侧较低像元 |

表中的小数来自栅格数值。1 m 像元会混合栏杆、树冠和路面，不能据此声称毫米级精度。主庭院下坪统一到 +0.704 m，高台取 +1.364 m。小范围坡度和局部排水变化仅做材质与板块微高差。

**Student Centre 门前额外的十级台阶是本模型的连接处理。** 原城市基底把 Gordon Street 和 Main Quad 路面都压在约零米，保留了 Student Centre M 层 +3.08 m 的内部结构。高台到 M 层之间的 1.716 m 差值集中在 y=50.641 至 53.810 的一小段内。这十级没有现场尺寸依据。向左的长坡只到室外高台。将来若能重新对齐 Gordon Street 街道与建筑首层，应同步下移整栋楼、入口和室内路线，然后删去这段接梯。

### Japan Monument

[UCL 档案](https://www.ucl.ac.uk/library/collections/digital-collections/special-collections-digital-collections/history-ucl/choshu-and-satsuma-papers)、[Portico 历史专题](https://magazine.ucl.ac.uk/the-choshu-five/) 与 [UCL–Japan Youth Challenge 日文资料](https://www.ucl-japan-youth-challenge.com/jp/about/history/) 用于区分 1863 年的长州五人与 1865 年的萨摩使团。碑上的 24 个名字涵盖 5 人与 19 人两组，后者有 14 人获 UCL 录取。碑于 1993 年揭幕。[OSM 纪念碑点 698447418](https://www.openstreetmap.org/node/698447418) 在项目局部坐标约为 (42.239, 41.950)。

正面用竖排日文，朝向庭院，背面英文朝向 Bernard Katz。人名、年代以及朝向依据 [公开双面照片和转录](https://www.ucl-japan-youth-challenge.com/about/history/)。文字由平面镶字网格制作，颜色采用旧金色、浅金灰与反射黑石。献词及侧边只作简写，附牌小字只表达行距。字体、字距、金层磨耗和笔画没有碑拓级精度。

[Shippori Mincho Regular](https://github.com/google/fonts/tree/main/ofl/shipporimincho) 原文件及 [SIL OFL 1.1](peacegarden_OFL.txt) 存于本目录。© 2021 The Shippori Mincho Project Authors。网格缓存 `architecture/peacegarden_inlay.py` 只保存三角形轮廓的压缩 JSON。生成完整校园时不用安装字体。修改文字后可运行 `../../.venv/bin/python -B tools/peacegarden_glyphs.py` 重建，需要 fontTools、Shapely 2.1+ 与本目录中的字体。原文件 SHA-256 为 `769b5269f0f9bc6534b352c0e6bd856a566e03ff788f107191c2d835863570b2`。

### Fragments of Memory

[UCL 公共艺术项目说明](https://www.ucl.ac.uk/news/2022/jan/fragments-memory-bouke-de-vries-opens-ucl) 确认 Bouke de Vries 以日本有田瓶为原型，作品本体高两米，以青铜制作。参照 [作者介绍](https://boukedevries.com/biography/) 与 [Survey of London 的校园章节](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=110)，制作双层曲面、真实开口、白色表面、深色内壳、支撑和金色边缘。照片中裂缝具有日本列岛的轮廓。模型以不规则曲线表达断面，岛片仅示意。基座高度、背面形态和承托结构均由照片推定。公开照片用作比对，没有投影到几何体上。

## 生成顺序与接口

1. 在 `20_London` 总装的模块序列里，将 `peacegarden` 放在 `learn` 后，保留 `wilkins_inside`、`student_science`、`gallery` 和 `refectory`。加载单层不会自动生成相邻建筑。
2. `prepare()` 改写 Student Centre 局部楼梯生成，返回新分段中心线。旧层磁盘脚本保持不变。`omit()` 仅移除旧庭园中的粗略楼梯、座墙、地面及树木，保留南回廊桥和桥上的护栏。餐厅模块存在时由它提供外围栏杆。
3. `build()` 制作铺装、主体结构、纪念碑、雕塑、门窗收边和园林。`apply_materials()` 在网格生成完后执行，石材沿用全校的降雨控制，其他组件使用独立的 `pg` 材质名。地面与树皮贴图取项目既有 CC0 材料库。
4. 餐厅楼梯留洞为 x 16.31–20.62、y 48.11–55.07，步行接点为 (20.795, 49.480, 1.364)。Garden Room 接点为 (45.925, 30.185, 0.704)。短桥接点为 (31.340, 29.183, 0.704)。这些是脚点，动画中补了 1.62 m 视高。

## 检查记录

- 新增约 13.77 万个独立多边形，227 组网格和 651 个集合引用，含树枝与花序的嵌套引用。重复放置后的三角形数量另计。
- `tools/peacegarden_probe.py` 与 `tools/peacegarden_cpu.c` 用一个 CPU 线程生成平面着色的构图草图并做三角形距离筛查。编译方式写在 Python 文件首部。局部样本覆盖庭院三条新路线、原有四条衔接路线及餐厅两条路线的邻接部分。合计 3,972 帧，未触发地面、眼、胸、膝阈值。检查半径上限 0.57 m。预检未计算文字曲线、倒角或城市全景。结果见 `tests/peacegarden_probe.json`。
- 构图复查修改了碑面及基座裁切、陶瓶顶部、樱花遮蔽穹顶、回廊格栅、窗边砖垛和餐厅接缝。局部 Blender 检查工具为 `tests/peacegarden_qa.py`。局部测试不会替代总装检验。

- 3 轮 Apple M2 Metal 局部测试共渲染 46 张小样，覆盖 1660 至 1689 的 30 处固定相机。复查后调整碑面日文与英文的金属度、字号和取景，补足转折处砖缝、雨篷、服务门上方接缝与折面树叶。第二轮发现餐厅转角压顶互相覆盖，第三轮采用角平分线斜接，黑斑消失。
- 第三轮局部 Blender 检查见 `tests/peacegarden_p3.json`。读取动画曲线并计算 9 段共 203.016 m、3,972 帧，眼、胸、膝三处最小表面距离约 0.387、0.353、0.291 m，未触发阈值。此处 BVH 清单也剔除了远处构件，关闭了倒角。固定机位距离只表示局部检测结果。此后又补东侧台阶边的砖层和季节显隐，再次运行 CPU 检查，九段均通过。
- [剖面与机位图册](peacegarden_guide.html#garden/1661) 收录了七组场地、31 组切片、178 个机位、58 条路线以及与其中 127 个机位匹配的渲染小样。[重建方式](peacegarden_build.md) 说明图面与全工程差异。

## 樱花显示

九月版默认保留叶与枝，隐藏春花。庭园图册的局部测试采用春季形态。Blender 生成脚本的 `peacegarden.set_blossom(True)` 恢复小枝上的花瓣、花蕊、花梗、芽与地面落瓣，传入 `False` 恢复九月形态。它按物体标志 `PG blossom` 控制 9 个独立批次，覆盖 1,620 个原型多边形，保留共用粉色与白色材质的地被植物。GLB 详细分区与轻量版均采用建造时的九月形态。局部渲染测试如需春花，请在 `tests/peacegarden_qa.py` 命令末尾加 `--blossom`。

## 如有机会现场复测

优先从四个方向连拍台阶全宽、斜坡、Student Centre 门槛和餐厅楼梯口。每幅照片留一个相邻建筑角点，再测一块铺石或一个窗洞的实际宽度。之后补纪念碑两侧与背面、附牌相对位置、雕塑与基座边线、木座外端和植物支撑。若能记录门前平台与 M 层的真实标高关系，下一版有望消除额外接梯。尽量避开人物、个人物品和显示屏，按校园拍摄规定取景。

