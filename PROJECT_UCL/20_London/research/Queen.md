# 从 Brunswick Square 到 Queen Square 的三座 UCL 馆舍

入口脚本 `architecture/queen.py`。三个室内均可从街道进入。走线按英国楼层编号，G 对应入口层，1 对应其上一层。室内以校方公开资料为依据，缺少现状竣工图的楼梯、层高和墙位按建筑体量推算。此模型不指示现实参访路线和准入条件。无患者空间、实验室或私人办公区内部。

| 位置 | 机位 | 实际建模范围 |
|---|---|---|
| 30 Guilford Street | 600–609 | 学院外立面、门廊、接待厅、楼梯、英国二楼 Library 的入口和主要阅览空间 |
| 23 Queen Square | 610–618 | 临街七开间、入口灯柱、门厅、首层以上的 Library and Archives 阅览室、窗前座位和参考书区 |
| Queen Square Gardens 及邻楼 | 619–624、979 | 花园环路、三处门、围栏、花坛、雕像、背后的 Queen Square House 和西侧联排建筑外观 |
| 29–39 Brunswick Square | 625–639 | School of Pharmacy 门楼、街面坡道与台阶、门厅、楼梯、英国一楼图书馆、档案展柜与书架 |

## 原址和高程

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL。使用本项目伦敦提取数据和 Environment Agency 一米 DSM/DTM。真实道路采用全场的现有地形，地坪通过 `survey/field.npz` 按地面投影跟随。图书馆不等比例缩放外围街区。楼面标高为模型基准，不能用作现场测量结果。

- [UCL GOS ICH](https://www.openstreetmap.org/way/28226880) 主正面约 68 米，较低的端翼和庭院依据 DSM 和 OSM 边线，屋顶中段相对高程约 24–26 米。入口基点取折线节点。道路有横向高差，铺装随坡，入门后走面水平。
- [23 Queen Square](https://www.openstreetmap.org/way/804688241) 的门轴取 [OSM node 14305943654](https://www.openstreetmap.org/node/14305943654)，以四层与顶部退台拟合高程。上部装饰收口、侧翼和后楼简化。Queen Square House（800172165）照外观建至约 43 米。西侧 27445198、28226924、800170200、125297704、800170201–203 均依实地轮廓。与建筑群的连接处、门牌、屋顶和窗数有推定。除 23 号外，邻楼当前仅有外观。
- [药学院](https://www.openstreetmap.org/way/28270162) 门轴取 [OSM node 1455585982](https://www.openstreetmap.org/node/1455585982)，立面檐口约 22 米，退进顶层约 27.5 米。现场窗组与模型竖向间距可能有差别。
- [Queen Square Gardens](https://www.openstreetmap.org/way/4253646) 的外边界在自身坐标中规整到约 30.6 × 108.6 米，偏差约 0.2 米以内。步道依 95779563、154268144、154268145、1204399253 和出入口节点折线。园中的树由总装的 Camden 树木数据提供。局部试算不含这些树。

## 室内与建筑的对照依据

### UCL Great Ormond Street Institute of Child Health

[UCL Library essentials](https://www.ucl.ac.uk/population-health-sciences/child-health/about/library/library-essentials) 说明地址、二层位置和五级台阶。[校方自助导览](https://lccos.ucl.ac.uk/library/articulate/child-health-library-tour/story_html5.html) 的示意平面和多个视角用于校正。保留入口局部转折、接待台、红色半圆自习舱、沿墙书架、分组电脑长桌、白色吊顶及红蓝分区地毯。示意图无比例尺，按书桌尺度和建筑宽度换算，房间朝向、与外窗/楼梯的连接及部分端墙均为推演。五级台阶按上行呈现。没有按座位逐个盘点，职员室以封闭体量表达。

外观参照 [Guilford Street 正面照片](https://commons.wikimedia.org/wiki/File:Institute_of_Child_Health,_Guilford_Street_-_geograph.org.uk_-_7222689.jpg) 和 [TOFS 2023 年入口照片](https://tofs.org.uk/2023/10/how-to-get-to-the-improving-care-in-oa-tof-seminar/)。模型有 40 个窄窗分格、深绿实腹板、横向窗楣、银色立梃、有字雨棚及自行车架。窗格数量由照片估算。

### Queen Square 与周边

[UCL 使用说明](https://www.ucl.ac.uk/brain-sciences/ion/queen-square-library/using-library) 和 [UCL 馆员/学生介绍](https://www.ucl.ac.uk/library/news/2023/aug/queen-square-library-review) 用于核实楼层、前台、朝向花园的大窗和医学肖像陈列。[AccessAble](https://www.accessable.co.uk/ucl/access-guides/institute-of-neurology-queen-square-23) 记载主楼梯在接待处左侧，馆内服务台在入口右前方约 4 米，期刊区有一级高差。门厅尺寸受楼体进深约束，根据可见资料折算。历史肖像采用无特定人物的单色浮雕。档案书籍作为陈列示意。

街道照片以 [Lost Hospitals of London](https://ezitis.myzen.co.uk/nationalqueensq.html) 中 23 号、Alexandra House、Queen Square House、St John's House 和 Charles Symonds House 为依据。花园布置参考 [London Parks & Gardens](https://londongardenstrust.org/conservation/publications/guides/tour/stage/?stage=7.00&tour=Bloomsbury)。[Historic England 1245488](https://historicengland.org.uk/listing/the-list/list-entry/1245488) 给出的英国格网 TQ3033982020 用于定位北部铅像。雕塑具体身份有争议。名录倾向 Queen Charlotte，也提及 Queen Anne 与 Mary II。

侧面及正面分别参考 [左前方细部](https://commons.wikimedia.org/wiki/File:Queen_Charlotte,_Queen_Square.jpg)、[衣裙与栏柱近景](https://commons.wikimedia.org/wiki/File:Queen_Charlotte_-_Queen_Square,_London_-_DSC00327.jpg)、[石座全貌](https://commons.wikimedia.org/wiki/File:Statue_of_Queen_Anne_in_Queen_Square_-_geograph.org.uk_-_7477727.jpg) 与 [现存铜牌](https://commons.wikimedia.org/wiki/File:Explanatory_plaque_at_the_bottom_of_a_statue_in_Queen_Square_-_geograph.org.uk_-_1657488.jpg)。正对人物时螺旋槽栏柱和带流苏软垫在左。重建采用手写截面曲面、曲线扫掠和独立细节网格，含珠串、发卷、闭合拱冠、衣褶、手部、袖口和下摆。保留失去权杖的状态。人脸为按照片解读的雕塑表面，不主张准确识别或还原历史人物。铜牌英文为浓缩说明。旧座初刻格言与现状有别。机位 620 看整体，979 看上半身。可在单独的 `07 / Queen Square · carved pedestal` 与 `08 / Queen Square · lead figure` 分组中编辑。

按 [2024 年 Queen Court 正面照片](https://commons.wikimedia.org/wiki/File:Queen_Court,_Queen_Square,_Bloomsbury,_June_2024.jpg) 和 [40489868](https://www.openstreetmap.org/way/40489868) 新制 24–28 号斜角飘窗、红砖外墙、顶层老虎窗和拱门，补全 23 号和 Queen Square House 的百叶、风帽、围栏和屋顶设备。设备位置与数量根据高度、屋面退台和街面可见尺度近似，未作机电实测。

### School of Pharmacy

[UCL Estates 参观记录](https://www.ucl.ac.uk/estates/news/2026/sep/estates-tour-inside-school-pharmacy)核实学院地址和室内功能。[UCL 图书馆](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/school-pharmacy-library)和 [AccessAble 馆舍介绍](https://www.accessable.co.uk/ucl/access-guides/school-of-pharmacy-library) 核实一楼入口、入口至柜台约 13 米、案头终端、薄荷绿书架侧板和红色隔板。[学院无障碍导览](https://www.accessable.co.uk/ucl/ucl/access-guides/school-of-pharmacy) 明确入口台阶为六级，另有坡道和双侧扶手。未取得可核实的现状比例图，书库走道、会议室、展柜、接待台和轮椅坡道位置按尺度推演。

[正面历史照片](https://commons.wikimedia.org/wiki/File:UCL_School_of_Pharmacy.JPG)及 Heath 和 Wake 的 [JEAHIL 2023，19(1)，13–18 页](https://ojs.eahil.eu/JEAHIL/issue/download/195/19_1#page=15) 图 1、3、4 用于比对战前动工、1959 年启用的建筑及馆藏。细分高窗、金属格栅、灯柱、木制玻璃展柜分层、陶瓷容器、古籍、天平和植栽均用独立几何件生成。[UCL 学生走访](https://www.ucl.ac.uk/library/news/2023/may/review-school-pharmacy-library) 补足走廊留言、拼图和纸艺细节。这些陈列代表走访时的设计语言，没有断言展品位置、铭牌或数量与今天一致。

所有资料图片只用于校准，不作为模型贴图，不需要载入网络资源。复现只需 Python、项目代码和测绘数据。

## 低内存分组检查

从 `20_London` 运行以下命令可重新生成局部路线检查和低采样缩略图。路径由原项目插值逐帧生成。检验使用实例展开后的三角网格，向下检测地板，同时检查眼睛、胸部、膝部的空间和眼睛连续运动线。测试不加载其他街区和市政树。模型朝向、遮挡和城市街具仍应以总装为准。

```sh
../../.venv/bin/python -B tests/queen_qa.py all dry --dry
../../.venv/bin/python -B tests/queen_qa.py child ich3 --audit --views 601,605,606,607 --width 576 --spp 5
../../.venv/bin/python -B tests/queen_qa.py square sq3 --audit --width 542 --spp 5 --views 610,624,622,620
../../.venv/bin/python -B tests/queen_qa.py pharmacy ph2 --audit --views 626,633,634,636,635 --width 629 --spp 7
```

初次试算中发现儿童健康图书馆门扇与电脑桌边、花园花圃与路线、药学院街旗与入口存在冲突。已调整相应路线、绿化、设备与通行空间。后续现场校正最有价值的资料为获准拍摄的空门厅转角、上下层楼梯与楼板的连接、窗框与窗台尺度，以及阅览区空景。避免拍到人脸、证件、屏幕内容或医疗信息。

上述三组局部测试共 9 条路线、517.64 米、10105 帧，均通过。按镜头长度相加，部分线路在穿行花园时共用路段。
