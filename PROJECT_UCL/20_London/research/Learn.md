# 从入口到自习桌

在 20_London 总装模块列表加入 `learn`，保留 `student_science` 和 `ioe_arch` 作为基础。`architecture/learn.py` 控制局部替代，`learn_parts.py` 提供材质和曲面组件。更新只影响被选中的生成器，19_Campus 与 04_Scripts 的原始版本保持不变。场景为公开空间的建筑解释，涉及手册、机构照片和不同年份的改造。没有逐室扫描，净宽、楼板标高、楼梯几何和通道走向含拟合，不能作为实际导览或无障碍依据。

## Student Centre　900–919、2000–2016

- `learn_centre.py` 对照 [Nicholas Hare 建筑师图册](https://cdn.nicholashare.co.uk/uploads/downloads/689-UCL_StudentCentre_reduced.pdf?v=1554134871) 第 4–6、10–16 和 18–20 页及 [平面、剖面与区位关系](https://atlive-wp.s3.eu-west-2.amazonaws.com/wp-content/uploads/ATWEB-NickHareArchitects-UCL-DRGS.pdf)。Gordon Street 凹入门厅和侧面通高玻璃、门口石材收边、通风槽和锯齿屋檐已重排。中庭有黑色金属竖杆、浅木廊栏、连续转弯木扶手、叠梯背板、踏步灯带和带横向承重梁的天窗。剖面倾角、风道与顶棚高度简化。临街侧翼和花园底层沿用旧版界面。
- [校方馆藏说明](https://www.ucl.ac.uk/laws/research/research-projects/bentham-project/about-jeremy-bentham/auto-icon)、[迁入门厅记录](https://www.ucl.ac.uk/news/2020/feb/jeremy-bentham-finds-new-home-ucls-student-centre)和[玻璃展柜正面照片](https://commons.wikimedia.org/wiki/File:Jeremy_Bentham_Auto-Icon_2020.jpg)用于 `learn_case.py`。旧木柜已替换成独立浅色展台、玻璃、照明和纵向字牌。橱内是静态馆陈造型，用独立网格构建椅架、草帽、木杖、深色大衣、浅色领巾和褶裥。服饰和蜡面轮廓为非测绘近似，未复原人体内部。柜体位置仍以原脚本为准。机位 901 看展柜与背景天光。
- [学生服务说明](https://www.ucl.ac.uk/study/international/international-support/international-student-drop-ins-and-appointments)确认 Level 1 服务位置。学习空间用途对照 [预约目录](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/bookable-study-spaces-help/bookable-study-spaces-list)、[Student Centre 服务总览](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/student-centre)和[校方实访](https://www.ucl.ac.uk/library/news/2024/jun/student-centre-review)。增加 B1.01 学习位、B2 静思室、2.02 和 2.03 小组房、2.04 电脑区、2.07 静读区、3.03 静读及电脑区、三层咖啡柜台、四层社交学习和露台。编号与用途有据，室内相对位置与席位密度推定。实际房间更多。
- 局部五轮复核修正了临街屋顶遮挡、电脑房隔墙和旧柱位冲突。`tests/learn_c5.json` 有 11 条路线，包括原有 3 条。合计 371.61 米、7,257 帧，眼位、胸、膝及地面无触发。900、918 看街面，902–905 看楼梯、露台及采光，906–917 看学习楼层。

### 从 Gordon Street 门厅上夹层

[UCL Estates 的空间说明](https://www.ucl.ac.uk/estates/case-studies/2021/jun/ucl-student-centre)确认这里的台阶与分层坐席相邻，可用于聚会或小型讲座。新增的 `architecture/learn_forum.py` 由 `learn_centre.py` 调用。导入 `B07_Student_Centre` 也可看到这一层的主要构件。

| 可直接对照的资料 | 在场景里查看 | 证据和近似 |
|---|---|---|
| [设计团队图册第 4、5 页](https://cdn.nicholashare.co.uk/uploads/downloads/689-UCL_StudentCentre_reduced.pdf?v=1554134871#page=4) | 在地面选择 2014 看坐席和台阶全宽，2016 看悬梯下的长凳 | 按照片移除坐席与梯段之间的旧实墙。石面竖向分缝、木板挑鼻、双联插座、黑色长凳和红色靠垫由网格构成。开间宽度与位置由校园底图拟合。 |
| [同册第 10 页](https://cdn.nicholashare.co.uk/uploads/downloads/689-UCL_StudentCentre_reduced.pdf?v=1554134871#page=10)及[末页俯拍](https://cdn.nicholashare.co.uk/uploads/downloads/689-UCL_StudentCentre_reduced.pdf?v=1554134871#page=20) | 2000、2002、2003、2015 和 2013 分别看折返、梯面、平台、坐席侧栏和墙边节点 | 中间两条木扶手弯回，黑色扁钢高出木扶手。台阶有内嵌防滑条，靠墙扶手有支座和下照光。靠坐席侧为玻璃和深色压顶。用既有楼层标高 0.045 和 3.080 m 拟合 18 级、六组木席和 1.28 m 中间平台。尺寸仅用于模型内衔接。 |
| [设计平面及剖面](https://atlive-wp.s3.eu-west-2.amazonaws.com/wp-content/uploads/ATWEB-NickHareArchitects-UCL-DRGS.pdf) | 2006 朝向 Gordon Street，2007 抬头看多层回廊，2010 看展柜，2011 看导视 | 保留原 Gordon Street 入口线和通向日本庭园的门廊。目录中的楼层示意、2012 红色卡座、2004 的曲线图和铅笔草图属于场景陈设。展柜参照较晚的迁入资料，不能视作图册拍摄当日原状。 |

在 `20_London` 内运行下面两行，可按分场景方式检查。第一行用 C 编译器建立本机探针。已有兼容的本机库时可省略 `--compile`。只在具备参照总账时保留 `--master`。第二行加载局部 Blender 场景，按影片视场生成首中末帧及 2014 的广角对照。添加 `--dry` 仅检查输入和相机参数，不加载 Blender。

```sh
../../.venv/bin/python -B tests/union_forum_qa.py 12 --compile --master logs/Rain19.json --frames 0,27,53 --views 2014,2015 --width 1000
../../.venv/bin/python -B tests/union_frames.py --scene 12 --master logs/Rain19.json
```

局部回归记录见 `tests/union_study_12.json`。11 条路线的 130 个控制点与 Rain19 一致。以每秒 24 帧、1.23 m/s 重放，保留单体范围内 7,043 个样本，眼、胸、膝的最小模型净距分别约 0.445、0.205、0.306 m。地面高度或上述三种探针均未触发阈值。40 个局部固定机位的最小净距为 0.400 m，片中第 12 镜的 54 个眼位在检测半径 0.57 m 内均未遇到网格。此处计入透明面，投影预览隐藏透明面。测试不覆盖后续构图、动画角色、字形和修改器，也不检验其他建筑、外部完整花园。若能在许可下实地补拍，优先从第一级居中向上，再从夹层反向拍摄，兼顾完整扶手、座位边缘和门廊，补一个已知踏步尺寸即可改进比例。

## Science Library　920–939

- `learn_science.py` 基于 [DMS Watson 外观与可达性照片](https://www.accessable.co.uk/ucl/ucl/access-guides/dms-watson-building)及 [UCL 自助参观顺序](https://www.ucl.ac.uk/library/sites/library/files/self-guided-tour-science.pdf)，保留 Malet Place 坡道、门口右侧主楼梯、侧后部楼梯及层高，增加窗套、砖拱收边、窗格、外廊护栏、楼梯扶手及夹板支撑、落层门套和标牌。静态电梯仅有门面。地下层公开资料不足，本轮没有进入。
- [2017 年改造后的夹层照片](https://www.ucl.ac.uk/library/news/2017/feb/science-library-ground-floor-refurbishment-complete)呈现白柱、钢栏、上层书桌、青色底墙、蓝地毯、电脑位及侧面直梯。模型在原楼板开口，新梯将地面电脑区接入一层。夹层标高与一层对齐，位置、开口尺度、柱网和接驳方式暂无实测依据。入口的研究生学习区、社交学习和三组玻璃学习舱结合 [2025 年翻修](https://www.ucl.ac.uk/library/news/2025/oct/facilities-and-accessibility-improved-multiple-libraries-following-summer-refurbishment-works)处理。翻修可能改变早期照片中的配置。
- [学科分层清单](https://www.ucl.ac.uk/library/sites/library/files/subject-locations.pdf)、[图书馆介绍](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/science-library)和[预约目录](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/bookable-study-spaces-help/bookable-study-spaces-list)用于分层主题与空间名称。小组房 De Morgan、Massey 和 Engineering 的位置、楼层、第三层书架号及书刊顺序为示意。
- [研究生空间目录和照片](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/postgraduate-spaces)核对一层研究生阅览室、四层电脑室和独立 Research Grid。[2016 年套间图集](https://www.ucl.ac.uk/library/news/2016/jan/new-research-grid-science-library-opens-graduate-students)用于重建橙红折角个人电脑舱、深色并排桌、黑钢三角屋架、横向沟纹软包、长会议桌、吊屏、嵌入式储物柜及茶水点。室内钢架为可见结构研究，外部屋面与旧版设备保留。不能据此推断真实屋盖构造、全部配套及容量。
- `tests/learn_s4.json` 共 10 条路径，包括原有 2 条。372.54 米、7,275 帧复测零触发。920–926、938 看街面、服务台及夹层，927–931 看各层学习区和书库，932–937、939 看四层。
- 第二版新增原创傅里叶级数图示及显示屏框体，夹层增加两幅由线条建模的图案。复核时降低室内照度，保留暖桌面与冷色机房的区别。以 458 像素宽、5 样本、AgX 中高对比度的局部 JPEG 抽查，924 与 925 两幅的显示亮度中位数分别为 152、179，RGB 三通道均 ≥252 的像素占 0.121%、0.2302%。亮部以灯具为主。墙角、楼梯底和桌椅脚仍可见明暗过渡。该检查仅描述小样像素，最终全景光照、色调映射和未压缩成片可能不同。

以上为局部低成本检验，采用正式漫游的插值，含网格和实例，使用简化街面。示例 `../../.venv/bin/python -B tests/learn_qa.py centre check --audit --views 901,902,908 --width 560 --spp 5`。`science` 检验 DMS Watson。整合后以总装检测为准。外部原图只供核对，模型未贴用这些图像。

现场若获许可，优先补拍展柜与楼梯同框、各层出梯后朝向读者区、科学图书馆夹层两个梯口反向、及四楼 Research Grid 与独立电脑室之间的连续角度。避免访客、私人屏幕、个人资料和后台区域。

## Institute of Archaeology　940–959

`learn_arch.py` 在 [31–34 Gordon Square 的 OSM 轮廓](https://www.openstreetmap.org/way/40205772)内按原层高补充公共空间。940–942 看入口和门厅，943–948 看展柜和 G6，949–951 看楼梯及二层教室，952–959 看五楼图书馆。除旧的图书馆长路线外，可以从同一入口进入地面展厅和 G6，或者从楼梯二层平台接入 209。五楼各支线都从主通道分出。

- [入口照片](https://commons.wikimedia.org/wiki/File:IOA,_UCL_entrance.jpg)及[建筑全景](https://commons.wikimedia.org/wiki/File:UCL_Institute_of_Archaeology.jpg)用于核对深檐下的灰蓝色、檐边接缝、深色栏杆、浅色扶手、单排小窗和端部大开间。五楼端墙增加通风孔。屋顶设备的位置和规格为示意。保留原有的折返楼梯，每跑增加底面、窄竖杆与平台弯扶手。
- [学院关于 A. G. Leventis Gallery 的介绍](https://www.ucl.ac.uk/social-historical-sciences/archaeology/research/our-facilities-and-archaeology-collections)、[校内展览项目](https://discovery.ucl.ac.uk/id/eprint/10179798/1/Project%20Brief%20%27Crafting%20Cultures%27.pdf#page=43)、[馆藏图录](https://discovery.ucl.ac.uk/id/eprint/1401452/1/Arthur_Epub_version_9780747813996.pdf#page=88)显示长条展厅、百叶、带灯展柜、陶器陈列和靠墙座位。陶器有回折的器口、腹部纹饰、圈足和耳把，器形和展签为原创示意，未逐件复制馆藏。根据[会议入场说明](https://www.arxeologiya.uz/wp-content/uploads/2026/08/%D0%9A%D0%BE%D1%80%D0%B0%D0%B5%D0%B2%D0%B0-%D0%97.%D0%90.pdf#page=46)把右转入展厅、抵达末端后经过两道双扇门进入讲堂的顺序落实到走线。
- G6 参考 [AccessAble 场地说明与照片](https://www.accessable.co.uk/ucl/access-guides/archaeology-lecture-theatre-g6)、[UCL 讲堂研究](https://discovery.ucl.ac.uk/10195088/1/Pitt_lyu-pitt_The%20impact%20of%20IEQ.pdf#page=16)与[旧教学场地清单](https://ucldata.atlassian.net/wiki/spaces/LecturecastResourceCentre/pages/32804552/Lecturecast%2BEnabled%2BTeaching%2BSpaces)。后排与入口同高，双侧阶梯下到发言区，低讲台另有一级。模型按约 108 平方米、136 个座席拟合，十排布置，灰色固定坐垫、连续浅木桌板、木格墙、台上绿色椅和活动讲桌按照片重画。讲台课件为原创。坑底只切 008 和 010 的地面通片，位置在建筑范围内。二层 209 按 40 座教室布置，参考[课程手册](https://www.ucl.ac.uk/social-historical-sciences/sites/social_historical_sciences/files/arcl0059_field_archaeology_handbook_2024-25.pdf#page=4)及同一清单，门位、桌列和投影内容未核实。
- [图书馆介绍](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/institute-archaeology-library)、[预约目录](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/bookable-study-spaces-help/bookable-study-spaces-list)与[2025 年设施升级](https://www.ucl.ac.uk/library/news/2025/oct/facilities-and-accessibility-improved-multiple-libraries-following-summer-refurbishment-works)确认 505 有 7 席、506 有 8 席、Kenyon 有 7 席、后区有 5 张升降桌。四者数量已对应。参考[早期单向通行图](https://www.ucl.ac.uk/library/sites/library/files/archaeology-floorplan.pdf)的服务点和分区，略去临时管制。阅览座和书架的深红地毯、木端板和拖梯参考[通道照片](https://commons.wikimedia.org/wiki/File:IOA_library.jpg)，室内绿植参考[学院图书馆资料](https://www.ucl.ac.uk/social-historical-sciences/archaeology/about-us/institute-archaeology-library)。房间位置、间距和门向为推定，尤其是 Kenyon 和 505、506。501 公共机房、私人办公室、研究实验与服务层未开放建模。

## IOE　960–978

基础维持 20 Bedford Way 正面入口 Level 3，抬升广场和图书馆正门 Level 4。校园地面在本区域经过简化，模型按层差调整坡度，实际无障碍通行按 [IOE 到达说明](https://www.ucl.ac.uk/ioe/about-ioe/contact-ioe/visitor-accessibility)核实。绝对高程和电梯运行不作承诺。用高差、入口和街景方位区分三处餐饮，参见 [Life at IOE](https://www.ucl.ac.uk/ioe/about-ioe/ioe-life)。

| 镜头 | 建模范围 | 记录依据与偏差 |
|---|---|---|
| 960–962 | `learn_food.py` 的 IOE Café，在 Bedford Way 主入口进门右手 | [实景](https://www.accessable.co.uk/ucl/access-guides/institute-of-education-bedford-way-20-ioe-cafe)显示斜切浅木柜、深色台面、冷柜、不锈钢托盘以及靠窗赤褐长椅和木椅。桌数、柜长和餐品为模型摆设。 |
| 963–965 | 同一脚本的 Canteen on the Concourse，从 Thornhaugh Street 的抬升步道到三间绿色餐屋，再进入 Level 4 | [校方开业信息和照片](https://www.ucl.ac.uk/news/2025/feb/canteen-concourse-arrives-20-bedford-way)显示户外餐屋及深色储物间；参考 [OSM 步行广场](https://www.openstreetmap.org/way/557495196)、[通往学院的斜线](https://www.openstreetmap.org/way/505690877)和 [长椅](https://www.openstreetmap.org/node/3215060705)替换早期窄坡。各摊位置及柜内物件、价格卡和营业标识为展示设计。校方此处现用名为 Canteen on the Concourse。 |
| 966–971 | `learn_institute.py` 的 The Institute Bar，Thornhaugh Street 侧另一条路上露台，穿双扇门可进酒吧，两个室内分支分别去台球桌和吧台 | [学生会场地页](https://studentsunionucl.org/eat-drink-shop/bars/institute-bar/)确认四层、露台入口及素食披萨。[场地照片](https://studentsunionucl.org/venue-hire/)显示黄框木椅、青绿及红色沙发、柱子、吊顶吸声板、明管、深色吧台、酒泵和露台黑色野餐桌。室内和开放露台从 [557159363](https://www.openstreetmap.org/way/557159363) 和 [557159368](https://www.openstreetmap.org/way/557159368) 的低体量裁出。以 [5373783084](https://www.openstreetmap.org/node/5373783084) 为入口，用 [下层步道](https://www.openstreetmap.org/way/868884107)、[第一跑](https://www.openstreetmap.org/way/868884109)、[中间平台](https://www.openstreetmap.org/way/868884110)、[第二跑](https://www.openstreetmap.org/way/868884105)和[露台口](https://www.openstreetmap.org/way/868884108)核对转折。高程、内部范围和表演布置含解释性调整。 |
| 972–978 | `learn_ioe.py` 的 Newsam Library，接待、打印及借用设备、书库、移动期刊架、儿童书角、学习舱和三层中庭楼梯 | [官方导览逐字稿](https://mediacentral.ucl.ac.uk/assoc_files/24C4I1G4.pdf)核实入口左侧咨询、右侧打印和电脑借用、儿童书角与旁边预约室、上层论文和教育文献、下层开放电脑和期刊架。[预约目录](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/bookable-study-spaces-help/bookable-study-spaces-list)列有两间 8 人室及 A–G 学习舱，B–D 是单人舱。[翻修公告](https://www.ucl.ac.uk/library/news/2025/may/library-refurbishments-create-more-study-space-and-improve-accessibility)确认一个舱为无障碍舱，未查明字母，模型暂放在 A。 |
 
Newsam 的白色栏杆、木压顶和外露混凝土梯边参考[实景照片](https://commons.wikimedia.org/wiki/File:IOE_Newsam_Library.JPG)。已按图上三个金字塔形屋顶位置和投影宽度修订原先过大的天窗，分别核对 [557495168](https://www.openstreetmap.org/way/557495168)、[557495169](https://www.openstreetmap.org/way/557495169) 和 [557495170](https://www.openstreetmap.org/way/557495170)，各约 3.6 × 3.9 m。做法沿用简化的轴向玻璃面及青铜色压条。结构顶标高、阅读区改造时间点和室内家具仍需测绘。馆方宣传照片、入场和使用条款有可能分属不同年份。模型不包含 IOE 所有房间、档案库、Logan Hall 或完整的南翼。

## 局部检查与现场校准

`../../.venv/bin/python -B tests/learn_pre.py arch` 及 `../../.venv/bin/python -B tests/learn_pre.py ioe` 会对原始路径按约 12 cm 采样，检查中心和四个偏移探针。两栋分别有 8 条及 14 条路径，不计相机，第一轮修正楼层门扇、集市折牌、花箱、广场长椅与立柱后复测均无事件。探针采用实例外包框，未模拟文字和真实相机加减速。后续局部 Cycles 图修正了 IOE Café 视线、餐屋暗部、The Institute Bar 吧台遮挡、卡座形状、休息区后墙和室内屏幕。Newsam 新增学习舱、组室示意屏和阅览灯。海报、屏幕内容和单品包装为原创。

以下用 `tests/learn_qa.py` 的 `--audit` 依次生成独立场景，按正式相机曲线逐帧检测眼、躯干、膝位和垂直地面。局部网格不含街对面建筑和全城物件，忽略倒角。每组包含旧路线和旧相机。各组无触发，最终以总装复测为准。

| 局部报告 | 路线 | 米 | 帧 | 固定镜头数 | 固定镜头最近物体距离下限，米 |
|---|---:|---:|---:|---:|---:|
| `tests/learn_c5.json` | 11 | 371.61 | 7,257 | 25 | 0.438 |
| `tests/learn_s4.json` | 10 | 372.54 | 7,275 | 25 | 0.736 |
| `tests/learn_a1.json` | 8 | 283.64 | 5,538 | 25 | 0.346 |
| `tests/learn_i3.json` | 14 | 569.92 | 11,125 | 24 | 0.487 |

IOE 的下层电脑区至期刊路线在局部最窄处躯干探针离物体 0.1724 m，接近测试阈值 0.17 m。外部连通需特别检查 IOE 两处入口与街面的衔接和 Student Centre 对街 918 机位。每组试验可在 20_London 分开执行，建议顺序运行，避免同时载入多个 Blender 进程。

```sh
../../.venv/bin/python -B tests/learn_qa.py centre centreCheck --audit --views 901,902,907,908,918 --width 434 --spp 4
../../.venv/bin/python -B tests/learn_qa.py science scienceCheck --audit --views 924,925,927,931,932,934,938 --width 458 --spp 5
../../.venv/bin/python -B tests/learn_qa.py arch archCheck --audit --views 940,943,944,946,950,954,959 --width 382 --spp 4
../../.venv/bin/python -B tests/learn_qa.py ioe ioeCheck --audit --views 960,963,964,968,969,970,971,973,975,976,978 --width 448 --spp 4
../../.venv/bin/python -B tests/learn_light.py learn_centreCheck learn_scienceCheck learn_archCheck learn_ioeCheck
```

如能补拍，优先按校方许可补充 G6 前台到第一排的高差与侧视宽度、五楼阅览室交汇处、Kenyon 和安静室门外反向视角、IOE 餐屋一排与门廊同框、露台双跑梯首尾和 Newsam 各层天窗投影。建议保留原始焦距和一两个可作比例尺的实测长度，避开人脸、显示屏和后场。模型未复制馆藏影像和酒吧海报。几何底图及点位 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，ODbL。
