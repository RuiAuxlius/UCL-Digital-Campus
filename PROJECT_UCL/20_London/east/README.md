# UCL East 002 · 两座中庭与 Waterworks River

独立场景以伦敦 Stratford 的 UCL East 为中心。1 个 Blender 单位等于 1 米，X 向东，Y 向北，Z 向上。平面原点为经度 −0.011、纬度 51.5384。两座建筑间可沿河岸与 Thornton Bridge 连续步行。建筑高程相对本场地路面，河面置于 −4.21 m。不同网格的 Bloomsbury 场景没有强行拼接到河岸边。

这是以建筑师平面、剖面、校方楼层表和实拍为约束的空间研究。它可用于浏览、修改模型和取景。局部内部分隔、家具、设备、楼层净高、无障碍路径和出入口均有推测，不能用于实际通行或工程测量。校内场地的开放时间和权限以 UCL 的规定为准。

## 浏览

打开 `UCL_East_002.blend` 后默认取景为 Marshgate 的悬吊地球。使用 Blender 的 Scripting 工作区打开文本 `00 • View.py`，将 `CAMERA` 改成机位或路线编号，再运行这一段文本。`01 • Views.txt` 随工程列出全部名称。`02 • Scope and credits.txt` 保存主要署名。相机与路线均能直接在 Outliner 中选取，不依赖自动执行脚本。按时间线播放路线后，相机将沿着实建的三维空间移动。

| 想看的空间 | 建议静态机位 |
| --- | --- |
| 河岸、两校舍、东伦敦天际线 | 2–8、49、204–206 |
| Marshgate 正门、门厅、接待与公共艺术 | 1、9–14、19、28–29、36、38–39 |
| 咖啡厅、一层展廊、Community Classroom、Lecture Theatre | 15–18、201–202 |
| 两层 East Library、Refectory、带顶露台 | 20–27 |
| 教室、Design Studio、Project Space、屋顶露台 | 30–35、37、48、203 |
| Marshgate 及 One Pool Street 立面 | 40–47、50–59 |
| One Pool Street 入口、接待、公共艺术、Urban Room、Café 和 Slade Studio | 60–70 |
| Learning Hub、Community Cinema、Teaching Room 及学习卡座 | 71–77 |
| 屋顶花园、两座住宅塔的公共区、一层示例宿舍与厨房 | 78–89 |

建议从 **135** 完整游走两座中庭，再用 **136** 从河岸进入 East Library。**90** 沿用原工程的桥上导览。**91–93** 分别是 Iron Bridge、Marshgate 与 One Pool Street 的户外前导。**94–112** 分段浏览 Marshgate。**113–132** 分段浏览 One Pool Street、礼堂和典型住宅层。**133–134** 是两段较短的门厅引导。连通只意味着模型里真实保留了可穿行的门洞和楼板开口。电梯面板、扶梯梯级、电影银幕和宿舍门分别采用固定展示状态，扶梯搭乘效果由相机沿倾斜梯级上升产生。

## 建筑依据与取舍

两栋楼及公园的基础原始数据来自 `19_Campus/east`。使用 [OpenStreetMap](https://www.openstreetmap.org/copyright) © OpenStreetMap contributors，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。[UCL 总体规划](https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east/masterplan-and-build)和[校方逐层清单](https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east/spaces-and-facilities)决定主要用途。Waterworks River 是两楼之间的水道。校方清单中即将建设的 Multi Lab 没有作为已完工设施加入。基础立面外部研究见 [Marshgate 001](../../19_Campus/east/East_Marshgate.md) 和 [One Pool Street 001](../../19_Campus/east/East_Pool.md)。两个原始模块与场景保持独立。

### Marshgate

- 校舍根据 [Stanton Williams 对外公布的各层平面、剖面和实拍](https://www.archdaily.com/1007563/marshgate-ucl-east-building-stanton-williams)及 [OSM 964277509](https://www.openstreetmap.org/way/964277509) 建立。把 1:600 图纸中的斜向西翼网格与正交南翼分别对齐。中庭采用真实挑空，玻璃、混凝土、悬挑回廊、连桥和顶部折面天窗为独立构件。G、1、2、3、4、5、6、7 层模型完成面依次为 0.066、4.790、9.846、13.879、18.126、22.044、26.086、30.128 m。局部厚度为避免新旧楼板重叠作了调整。
- [AccessAble 的 Marshgate 调查](https://www.accessable.co.uk/ucl/access-guides/marshgate)用于入口双层门斗和 G 至 2、2 至 4 的两组扶梯。接待处、咖啡厅、底层 Community Classroom、第一层展廊和讲堂、第二层餐厅及东面带顶露台、三层教室 303 与 304、四层 Project Space、北露台和 Design Studio 都有可到达的建模空间。结合[学生会场地介绍](https://studentsunionucl.org/node/141481)和建筑师平面，将讲堂放在一层。讲堂靠背、阶梯和三组座位为场景推演，数量不代表运营核定人数。
- [图书馆官网](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/ucl-east-library)及[图书馆通行与室内照片](https://www.accessable.co.uk/ucl/access-guides/marshgate-ucl-east-library)控制 2–3 层关系、欢迎台、打印机、橡木学习隔间、窗侧双层空间和黑色楼梯。以学习和取阅为主要用途。没有凭空补入一座传统藏书大厅。
- 局部可从门外看到 Institute of Making 的工作台。未开放全部工作间。高层连桥、屋顶、七层南露台和公共休息室为视觉背景，可单独取景。部分高层的房间仍为建筑外壳与内衬，未整栋还原实验室、地下层和办公分隔。

### One Pool Street

- [Lifschutz Davidson Sandilands](https://lds-uk.com/projects/education-and-healthcare/ucl-east-pool-street/)及其[首层平面与图示比例尺](https://lds-uk.com/wp-content/uploads/2016/12/UCL-One-Pool-Street_ground-floor-plan.png)用于布置两翼、Urban Room、中庭、接待台和向东延伸的工作室。底盘来自 [OSM 964277508](https://www.openstreetmap.org/way/964277508)。公开平面及地籍在北门附近的夹角有差异，保留地籍的外折线，入口距中庭的距离相应有所变化。G、1、2、3 和示例 4 层完成面为 0.094、4.427、8.478、12.590 和 16.003 m。第三层至第四层内含较厚的外挑和上翻檐口。住宅标准层间距为估算的 2.963 m。
- [AccessAble 楼内实景](https://www.accessable.co.uk/ucl/access-guides/one-pool-street)用于旋转门和侧滑门、圆形压点接待台、低区四级落差、吸声圆盘、木饰面、竖杆护栏、玻璃楼梯和有靠背卡座。按照片和首层图使用直梯段加弧形中间平台，平台具体轮廓与位置待校准。LG 仅做短梯和走廊，外部后场尚未接通。
- [UCL East Cinema](https://www.ucl.ac.uk/creative-cultural-industries/spaces-and-facilities/ucl-east-cinema)有 160 席，红色阶梯、暗红色吸声条、投影画幅和两侧灯槽参考校方[空间页](https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east/spaces-and-facilities)照片。模型按 10 排 × 16 席布置，含一、二层门及阶梯。参考[2018 年方案展示中庭剖面](https://www.ucl.ac.uk/engage/sites/engage/files/2204c_ucle_march_2018_exhibtion_boards_web.pdf#page=7)将双层体积放进两翼之间的裙房，实建分隔仍需现场核对。Teaching Room 1、2、Learning Hub 及分组自习为典型布置。第三间教学空间只留门面。
- [Slade Studio G20](https://www.humanities.org.uk/infrastructures/5167)按首层平面与现场导视布置为一段可进入的艺术工作室。展品为本场景绘制的抽象图案，不代表在展作品。底层 GDI、Robotics、部分工坊、后勤房间只表现走廊与界面。
- [宿舍通行指南](https://www.accessable.co.uk/ucl/access-guides/one-pool-street-accommodation)和[UCL 住宿介绍](https://www.ucl.ac.uk/study/one-pool-street)用于核对三层室外露台是到两塔的中转层。Tower 1 设置住宿接待处，Tower 2 设置彩色公共休息厅。露台加入木座椅、植物观察区及风速计。Tower 1 以贯通楼梯、走廊、一个无住户的典型学习卧室、淋浴间与端部共享厨房作居住空间样例。未按任何学生的私人房间复原，未生成 552 间不同室内。其余高层保留幕墙、圆角挑板、暗红百叶和实建屋顶体量。未完成音乐房、夜间自习室与三层所有教室。

## 公共艺术和卫星资料

- [UCL 公共艺术访谈和现场照片](https://magazine.ucl.ac.uk/ucl-east-public-art/)中，James Tye 拍摄了 Larry Achiampong 和 David Blandy 的 *Trēow of Time* 以及 Emma Hart 的 *Hear Now*。以模型砖块、树根、干枝、屏幕或彩色锥体、手柄等几何进行空间转译。作品中的真实影片和声音没有复制。原始照片仅作比对。
- [Luke Jerram 的 Gaia](https://www.ucl.ac.uk/engage/public-art-cultural-and-community-engagement/public-art/public-art-commissions/gaia)在 UCL 介绍中约为地球的 1/180 万。[Bartlett 同一现场报道](https://www.ucl.ac.uk/bartlett/news/2023/nov/new-interactive-installation-ucl-east-invites-visitors-communicate-planet)给出约七米直径，故采用 7.0 m，球心约在楼面以上 18.24 m。自转采用每四分钟一圈，参考[同系列展览说明](https://www.qatar.northwestern.edu/news/articles/2023/8-metawhat-gaia.html)，现场速度未实测。
- 球体 UV 使用 [NASA/Goddard Space Flight Center Scientific Visualization Studio • The Blue Marble](https://svs.gsfc.nasa.gov/2915)，Reto Stockli (NASA/GSFC) 与 NASA Earth Observatory。云层来自 [NOAA Climate Prediction Center，NASA Scientific Visualization Studio](https://svs.gsfc.nasa.gov/4439) 的合成云图。两文件在 `assets` 下供重建，保存工程时嵌入。UV、球面几何、海洋色及云层混合可分别编辑。`gaia_rgb` 是保留给实时浏览器的 POINT 域 FLOAT_COLOR 线性色彩，近景仍使用图像材质。

## 河岸和公园

- [Thornton Bridge](https://www.openstreetmap.org/way/646441277)、[Iron Bridge](https://www.openstreetmap.org/way/757878340)与 Waterworks River 延用独立坐标。树木、凳子、车架、废物箱与导视以公开点位为参照。凳子朝向、车架数量、栽植边和雨水篦子属推演。Iron Bridge 西端两处设施偏离点位约 1.4–1.6 m，避免模拟设施遮挡已有步道。
- [London Aquatics Centre 赛后立面和剖面](https://www.archdaily.com/161116/london-aquatics-centre-for-2012-summer-olympics-zaha-hadid-architects)用于拟合双曲屋面和玻璃长边。[公园说明](https://www.queenelizabetholympicpark.co.uk/our-stories/stunning-new-pictures-zaha-hadids-former-olympic-and-paralympic-aquatics-centre)给出约 160 m 长、最宽 80 m。仅作河岸视角的外壳，控制点为手工估算。
- [London Stadium](https://www.openstreetmap.org/way/486297861)的围护和屋盖采用地籍径向采样。[结构奖工程说明](https://steelconstruction.info/upload/Wiki-Files/6/64/SSDA-2016.pdf#page=4)给出 112 榀屋架和 14 组灯架。[场馆 2026 年说明](https://www.london-stadium.com/news/2026/october/london-stadium-hits-1-million-kwh-solar-energy-milestone.html)确认屋顶太阳能已投用。光伏板带、场地内部和外部膜面为远景简化。其余街区沿用 001 版本的背景体块，楼高、树冠、Orbit 钢架和远景窗格具有明显示意性。

## 从脚本重建

下列示例在工作区根目录运行，使用项目已有安装了 bpy、NumPy 和 Shapely 的 Python 虚拟环境。保留 `PROJECT_UCL` 内的目录层级。默认重建写入 `20_London/east/tests`，生成器只在本次进程内替换旧外壳的封闭板件。每次试验从一个新的 Python 进程开始。重建不需要访问互联网。已有的 001 场景、视频和应用无需复制。

```sh
.venv/bin/python PROJECT_UCL/20_London/east/build_east.py EastStudy --dry
.venv/bin/python PROJECT_UCL/20_London/east/build_east.py EastStudy --draft --bevel --audit
.venv/bin/python PROJECT_UCL/20_London/east/build_east.py EastStudy --review --views 1,21,61,73,135:1420 --prefix proof --width 640 --samples 4 --threads 2
```

- `--dry` 只写入源几何清单。正式生成时的同名 JSON 另外给出路径编号、帧数、长度、灯光、素材和代码指纹。相应的 `_walk.json` 保存每条动画与实际网格的检测结果。哈希针对一次生成的二进制文件。重新生成的文件可能含不同的 Blender 内部标识。
- `--review` 核对工程 SHA-256 后读取已存盘的工程，生成 PNG 时不改写原工程。机位后的数字表示动画帧号。例中 `135:1420` 是两中庭之间的相机第 1420 帧。默认校样临时关闭 Bevel 以节省内存。精查需额外传 `--bevel`。已保存场景仍保留倒角修改器，默认 3840 × 2160、24 fps、Cycles、48 samples 和去噪。
- 在 Bash 或 zsh 中，可给重建命令增加 `--part marshgate` 或 `--part pool`，只测试单楼。两种模式有临时测试地面，缺少对岸景物和正式街道，路径编号会随项目规模改变。若同时使用 `--temporary` 可仅在内存中构建。用 `--sky rain`、`--sky overcast`、`--sky summer` 或 `--sky blue` 可切换天空。场内灯光功率独立保留，日照按伦敦本地太阳角度和东为 X 正向的坐标校正。天气控制借用项目原有系统，不会给室内添加雨雪粒子。
- 整合发布时用全新名称加 `--publish` 取代 `--draft`，以免覆盖已发布工程。该模式写到 `10_Master_Scenes` 和 `20_London/east/logs`，复查已发布工程同时传入 `--publish --review`。不需要从脚本重新生成即可直接在 Blender 打开现有的 .blend。

## 后续校准最有价值的实地资料

1. 对准两组扶梯中心线，分别从 Marshgate 底层、2 层和 4 层记录扶梯端头与最近混凝土柱的相对位置。补一张能同时看到 Gaia 下沿和连桥的侧视图。
2. 在允许拍摄的走廊记录图书馆门口、讲堂门牌、四层北侧露台转角。带一段净门宽或已知尺寸的铺砖即可核验透视。
3. 记录 One Pool Street 北入口与前台在同一画面中的相对位置、圆弧楼梯两端、二层影院门及第三层两塔入口的外部朝向。
4. 只使用允许拍摄的公开区域或公开展示的空置样板间。涉及住宿的位置，优先使用官方展示资料或公开平面，避开住户、个人物品和门禁细节。

## 远景资料与重建依赖

`assets/stratford.json.gz` 保留扩充东伦敦远景使用的 5,969 条简化线面记录。数据来自 [Geofabrik 的 2026-12-14 Greater London 摘录](https://download.geofabrik.de/europe/united-kingdom/england/greater-london/index.html)，© OpenStreetMap contributors，ODbL 1.0。压缩包中保留了 OSM way ID、归类、高度或宽度和 XY 坐标，以及下载地址和原始文件的 SHA-256。原始数据与保留数据均按 ODbL 提供。简化过程见 `stratford_survey.py`。如有需要，安装 pyosmium 后运行该脚本，可从 `20_London/survey/london.osm.pbf` 和 `london.source.json` 重新提取。使用本次保留的简化数据建模时无需这些大文件、pyosmium 或联网。

- 新增 3,004 处远方楼体、2,149 处绿地和 1,119 段主要道路与铁路。以 001 主模型的详细地块为中心，外侧约 2 km 范围内主要用于获得取景所需的天际线、光影和遮挡。没有补绘全部小建筑与多边形关系。无高度数据的楼体按标签和占地估算，建筑物部分、路面铺装、桥梁和轨交均有简化。
- 另按 001 地图的已记录点位补入 567 株背景树。与两校舍之间同一套实建步行环境相比，这些远处街道和树木仅供观察。资产组 `02 Olympic Park / 09 Stratford` 可单独隐藏。
- 东区的夏季 HDR 环境强度与太阳照度在构建脚本中单独调整，兼顾双塔阴影和临水面反光。实景天光受季节和曝光影响。楼内灯具为场地阅读效果估算。

### 归档

打包时保留本目录中的 Python 模块、`assets`、`logs` 和本文档，并保留母工程里的 `04_Scripts`、`19_Campus`（含 `east` 的基础脚本、地图数据和署名）、`20_London/architecture` 的 `north_parts.py`、`teaching_parts.py`、`teaching.py` 和 `endsleigh.py`，以及母工程 `08_Textures` 天空与材质库。发布的静态工程中已嵌入使用的图像。子目录 `tests` 和 `__pycache__` 可不纳入交付。单独观看场景不需要安装 Python 依赖。

### 本次发布校核

`10_Master_Scenes/UCL_East_002.blend` 的 SHA-256 为 `bc76c5558c3292bd18fc2ba5a5a07f4cc2819b0f3c13b2b8d7ce78418ec6f0d9`。`logs/UCL_East_002.json` 保存输入指纹和导览坐标，`logs/UCL_East_002_walk.json` 保存对应的碰撞与方向检查。可以在工作区根目录执行下列离线核对命令。

```sh
.venv/bin/python PROJECT_UCL/20_London/east/verify_east.py PROJECT_UCL/10_Master_Scenes/UCL_East_002.blend --logs PROJECT_UCL/20_London/east/logs --inputs
```

- 源几何共 1,345,585 个面和 4,083 处实例放置。保存的工程包含引用库在内共 6,587 个对象，17 张嵌入图像，95 个独立静态相机，47 条 24 fps 动画路线。
- 从 Blender 保存的相机动画曲线逐帧求值，保留原有倒角、实例和字体几何，提取靠近路线的 2,332,892 个三角形。向下检测脚下承托，逐帧检查视点连线与眼、胸、膝三个高度的邻近表面。40,407 帧均达设定阈值。眼到承托面的垂距为 1.427–1.809 m，最小采样净空 0.259 m。合计长度 2,069.65 m，其中有重叠路段。
- 逐帧比较朝向发现，旧式方向插值在扶梯处有突然回转，最终改成从步行轨迹重算水平视线、俯仰和限幅的注视过渡。所有路线中相邻两帧最大朝向夹角约 2.264°。这是几何和动画数据检查，未逐帧离线渲染全部路线，也没有模拟人体宽度、无障碍或消防规范。部分走位会看见门框、扶手和中庭柱自然经过画面。
- 校样先分别复核新旧外壳衔接，再检查整合场景。迭代中调整了入口和楼梯净空、过暗的屋顶花园、教室遮挡、影院投影、接待台构图、悬吊地球与连桥视角，最后扩展远景。外部楼群和绿地仍以概略形体为主。
