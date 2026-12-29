# 对准实景　/　Viewfinder

[打开本机研究页](Viewfinder.html)　·　[下载七场景合订本](../../17_Exports/London/Workshop/Viewfinder.blend)　·　[现场照片与影片版本](<Three Halls.html>)　·　[摄影参数与取点](../logs/Halls16/Resections.json)

打开单栋文件可以减少同时载入的建筑、网格和材质。在 Blender 的场景菜单选择 VF 编号，按数字小键盘 0，或在“视图”里选择活动相机。重新出图时，默认 50% 用于试渲。100% 的长边是 3,840 像素。高度随照片比例变化。全部使用米制空间和水平 36 mm 传感器。

| 单栋文件 | 画幅 | 检查要点 |
|---|---|---|
| [Student Centre](<../../17_Exports/London/Workshop/Viewfinder/Student Centre.blend>) | 2701、2702 | 砖面三开间、七道折面、灯距、六层木坐阶和双扶手 |
| [Jeremy Bentham Room](<../../17_Exports/London/Workshop/Viewfinder/Jeremy Bentham Room.blend>) | 2703、2704、2705 | Wilkins 电梯厅、展柜与门套、房间临露台拱窗 |
| [Bloomsbury Theatre](<../../17_Exports/London/Workshop/Viewfinder/Bloomsbury Theatre.blend>) | 2706、2707 | 售票窗口、池座后部、灯和挑台边缘 |

## 相机和修订

影片的拍摄和校园模型保留 UCL_016。这里继承相同的米制坐标和 016 的 Three Halls，再对部分几何、材质和灯具继续修订。Viewfinder 系列和继承这些改动的[《一张票》](../video/Campus/C8/index.html)是独立工程。[《一张票》剪辑工程](../../17_Exports/London/Workshop/C8%20Edit.blend)包括八段可调焦的相机动画、灯光及配乐。较早的校园镜头请看[原版三场馆](<../../17_Exports/London/Workshop/Three Halls.blend>)和[影片](<../video/Campus/index.html>)。

学生中心主阶梯的宽度参照[建筑师 2019 年项目图册的第 4、5 页](https://cdn.nicholashare.co.uk/uploads/downloads/689-UCL_StudentCentre_reduced.pdf?v=1554134871#page=4)，并参看[第 20 页](https://cdn.nicholashare.co.uk/uploads/downloads/689-UCL_StudentCentre_reduced.pdf?v=1554134871#page=20)的俯视关系。前两页按原画幅拼排，未填补书脊。保留起终高程和十八级踏步，重新划分木座与踏步的横向界线，调整两道扶手和五盏前排吊灯。最初拟合将镜头放到了自动滑门的停放区，实际 Blender 试渲出现遮挡。最终取景点前移约 86 厘米，再用照片重算焦距、吊灯位置和坐阶分界。灯杆缩短，灯罩外形保留。校准五盏灯的实际光源，再提升照片边缘的三盏灯。窗外重新接入戈登街街道、剧院、南翼和花园，现场几何参与玻璃反射和投影。上层坐阶的纵向尺度与遮挡仍有误差。

边沁厅周边用 [UCL Estates 的更新记录](https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade)、[UCL News 的改造报道](https://www.ucl.ac.uk/news/2026/may/ucl-completes-main-quad-and-wilkins-building-transformation-part-bicentennial-physical-legacy) 和 [Pi Media 的露台照片](https://uclpimedia.com/online/inside-the-jbr-occupation-what-you-need-to-know) 比较门套进深、窗格和起拱点。平台增补了拉丝铜、深色金属氧化层和暗反射门板，按栏杆内侧的椭圆半径排布灯具。这个局部有 18 盏补充光源，包括电梯口的回光。电梯门保留关闭状态，不推测轿厢后方的空间。展柜图案为项目自绘。厅内的 110 席讲座、书摊和投影屏幕可在[场馆页](<Three Halls.html#2642>)单独查看。

露台侧的两扇主窗保留原来的二十个定位点。根据 [Levitt Bernstein 的项目剖面和照片](https://www.levittbernstein.co.uk/project-stories/wilkins-terrace/)与 [UCL 的露台说明](https://www.ucl.ac.uk/estates/our-services/room-bookings/wilkins-flexible-spaces/wilkins-terrace)，把上层几何接回立面，补出拱砖、半圆扇窗、石檐、铅皮压顶和屋面种植池。上部重复开间、盲窗和种植池深度是推断值。公开照片来自不同年份，临时张贴物未重建。

剧院的实拍来自[场地方 Visual Story 第 5 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=5)和[第 7 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=7)。旧布置的前厅柱子会挡住实拍照片里连续的售票窗。这一版将柱子移到窗侧回墙，收短毗邻楼梯的衬板。尺寸为近似值，不能作为结构依据。窗口设置了较低的台面与传递槽，灯箱上下留缝、节目单、挂钟和耳机同步调整。停用横穿饰面的面光源，改用隐藏灯带和反射光，另外在挑台弧线上补入 24 盏点光源。票窗文字和海报为本项目另绘的道具。

池座机位前移约三排，按倾斜地板计算坐姿视高。以木门、推板和调音台为主，另取实拍里十六处亮点到挑台灯弧的最近投影距离协助定位。亮点不逐一点名，曲线偏差为 32.90 像素，单独统计。九个主控点的 RMS 从 27.12 降到 22.01 像素，另五点从 106.30 升到 119.55 像素。高位出口约差 219 像素，楼座转角约差 149 像素。这组镜头保留全乐池的走道和座席配置，最适合观察池座的弧度和材质。

## 像素与距离

照片按发表版本的分辨率读取坐标，原点在图像左上，向右为正 x，向下为正 y。每个控制点是校园坐标中的三维位置。相机使用物理焦距和镜头移轴，独立计算照片上的投影。计算欧氏距离后取平方的均值，再开平方。采用同一个取景器比较原构件与本次构件。检查点没有参与本轮拟合，但照片用于形体研究，读数不能外推为校园里的实测精度。

| 机位 | 原始观测网格 | 拟合点 | 本次 RMS（像素） | 另查点 | 另查 RMS（像素） |
|---|---:|---:|---:|---:|---:|
| 戈登街 2701 | 1199 × 1696 | 26 | 2.82 | 7 | 1.26 |
| 大阶梯 2702 | 1076 × 760 | 17 | 5.29 | 6 | 25.60 |
| 上层平台 2703 | 1000 × 666 | 16 | 5.13 | — | — |
| 门套 2704 | 1000 × 666 | 15 | 1.44 | — | — |
| 露台 2705 | 640 × 480 | 20 | 2.54 | — | — |
| 售票窗 2706 | 1004 × 1179 | 14 | 11.37 | 6 | 28.37 |
| 池座 2707 | 1400 × 933 | 9 | 22.01 | 5 | 119.55 |

[复开记录](../logs/Halls16/Finder16.json)对比数值透视与 Blender 相机。这个偏差只用于核验文件转换。[单栋复核](../logs/Halls16/Cases16.json)测量保存后网格的位置和构件计数。[视线检查](../logs/Halls16/FinderVisibility16.json)在每个画幅上取 9 × 7 条射线，验证镜头能看到房间。立柱、玻璃、设备和人会令部分位置出现遮挡，检查不能代替逐张看图。

参考照片只从本地研究目录读取。版权归原摄影师和发布机构所有。工程、公开影片、封面和发布包未使用其图像作为背景、画面纹理或合成层。

## 沿着弧线重做观众厅

图 2707 暴露了楼座前沿过平、门灯偏低的问题。第八张[研究图 2807](Horseshoe.html)采用 Camden 公布的[剧院平面图第 3、5 页](https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=5)重建观众席，舞台中线与台口为共用基准。取楼座前沿的半弧、各级踏步和标高，归入[测图记录](theatre16_arc.json)。本模型采用全乐池布置，移走池座 A、B 排。座位编号用于在模型里找位置，不能凭此订票。

两相机独立拟合。保留[剧院导览第七页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=7)的 1400 × 933 网格与原 14 个点。九点的均方根距离由 22.01 降至 6.70 像素，另五点由 119.55 降至 12.43 像素。新拟合还使用了灯带曲线的 16 个观测值，曲线误差 5.53 像素。看过旧版偏差后才修改模型，因此另五点不构成独立盲测。结果反映模型与这个视角的一致性。照片中的人群、散射光、座套状态和隐蔽壁面仍有差异。

[可编辑观众厅](../../17_Exports/London/Workshop/Horseshoe.blend)与[电影机位](../../17_Exports/London/Workshop/C8/Bloomsbury%20Theatre.blend)使用更新后的弧线。[重开检查](../logs/Halls16/C8/Horseshoe.json)逐一检查 497 把椅子在模型内的地面支承。影片《课间》和校园 016 仍保留其制作时的几何。

## 透过楼梯顶端的玻璃门

从戈登街进 Student Centre，走上主阶梯，视线穿过庭园门和日本庭园，落在南回廊的砖墙、窗框与屋面上。第一版单栋工程截掉了庭园对面的楼，中央几片玻璃后只剩天空。将 [016 校园](../logs/UCL_016.json) 中 South Cloister、South Junction、02 Cloisters 三个建筑集合转入单栋工程后重新曝光。建筑保留校园坐标和材质，独立的照明和摄影机不随集合移入。片中门外建筑的准确高度仍取决于原校园模型。

[对照图](<../proofs/Halls/C8/Across the Japanese Garden.png>)下方两格来自 C8 第 2 镜的第 36 帧，使用相同镜头、焦距、时间、曝光、采样与像素范围。[视线复核](../logs/Halls16/Across16.json)从庭园一侧抽取 15 × 6 条光线，60 条落在南回廊，30 条通向天空。它们用于检查模型截取范围。此层出现在 [Student Centre 单栋版](<../../17_Exports/London/Workshop/Viewfinder/Student Centre.blend>)、2701 和 2702 正片、《一张票》的学生中心及合并剪辑中。七机位合订本保留调整前的场地范围。

## 座椅的近景

[看 1∶1 座椅细节](<../proofs/Halls/C8/Velvet and Lacquer.png>)。第一次以 3,840 像素出图时，黑色椅背的上缘能数出折线。弧形椅壳改用 45 个截面，缝边用直径约 3.2 毫米的圆管沿绒面扫掠。端头、黑漆螺丝和座位号保留单独的几何。两盏舞台灯加了柔光，减轻地毯上的硬阴影。两图的焦距、曝光和采样相同。

六套座椅原型由 497 个实例共用。[复核记录](../logs/Halls16/C8/Edging.json)比较网格和设计曲线间的最大弦高误差，约从 4.42 毫米减为 0.073 毫米。这一差值只说明细分的效果。面料、紧固件和座号的细部取自本模型的设计。

## 边沁厅内侧的第二道拱

[从讲台望向露台，机位 2804](<../proofs/Halls/Arcade/Arcade 2804.png>)　·　[查看《一张票》第四镜里的改动](<../proofs/Halls/C8/Through the Arcade.png>)　·　[取点与镜头](bentham16_arc.json)　·　[可编辑的单栋文件](<../../17_Exports/London/Workshop/Viewfinder/Jeremy Bentham Room.blend>)

[UCL Laws 的 2015 年晚宴照片](https://www.flickr.com/photos/ucllaws/16801208725)左上角，白柱间有一道靠近相机的弧线。再往后才是带扇形窗棂的外窗。旧模型从柱头到天花板是平梁。保留[建筑史平面图](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=109)和已有柱网的关系，以 8 个外窗点和内拱上的 10 个点约束镜头与内拱形状。另留 6 个位置，量照片边缘到对应模型投影折线的最短距离。以 498 × 332 的发表图为准，这 6 个距离的均方根由 7.40 降为 1.73 像素。取点时看过整张照片，计算时平梁和内拱共用本轮拟合出的相机。

模型以约 2.98 米为起拱高度，拱顶再高约 1.27 米。八跨中两跨依据照片，其余六跨沿用相同做法，电梯一侧保留一处封闭墙面。吸声板、支座和折边结合[较新的活动照片](https://www.east2046.com/2026-ucl-market)作布置推断。[几何检查](../logs/Halls16/Case2.json)在保存后重开模型，检查了 792 处曲面位置和 16 条视线。照片和影片中的房间布置不同。作品采用讲座布置，未复刻旧照片中的来宾和宴会。

2804 是单栋文件中的附加相机。2703–2705 仍为各场景默认机位，七景合订本和 016 校园保留早期的梁式结构。

## 另一束光

[在原始像素上看八个机位](Light.html)。选「1∶1」时，每个图像像素占用一个屏幕物理像素。按 0、1、2 切换全图、原图和两倍放大。拖动画面或按方向键平移。按 C 对照。参考图像素较少时会放大到同一画幅。

[正午的 Gordon Street](<../../17_Exports/London/Workshop/Gordon Street at Noon.blend>) 有四个场景。2901 和 2902 使用和 2701、2702 相同的镜头。2903 和 2904 坐在新街道的桌椅旁。桌面有插销、木板和一张有撕口的票。校核了 32 处与桌面的接触，还从街上发出 81 条水平视线，检查两栋楼之间是否穿帮。花境、桌面物品和立面交界的收口依照片推定。

[Wilkins 电梯平台](<../../17_Exports/London/Workshop/Upper Landing.blend>) 单独还原了 [UCL Estates](https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade) 的宽景和 [UCL News](https://www.ucl.ac.uk/news/2026/may/ucl-completes-main-quad-and-wilkins-building-transformation-part-bicentennial-physical-legacy) 的近景。2905 在 534 × 378 的照片上选取 16 处参照来拟合机位，投影均方根偏差 3.65 像素。2906 沿用 2703 的相机。检查右侧玻璃斜边的 221 条反射光线，53 条首先到达拱窗玻璃，其他光线落在窗框、扶手和平台等位置。沿扶手布置的 34 盏灯中，30 条测试线先到护板，4 条先到支架。玻璃边角、窗井方向、楼梯与外部种植均为推断，灯光和材料没有经过现场测量。两台机位共用几何和灯具，曝光分别调节。

这些独立工程用于近景研究，与校园中的 016 版门厅、剧场和街道有细节差异。还原范围止于镜头所在的空间，不能凭这些局部模型判断通行和无障碍条件。

