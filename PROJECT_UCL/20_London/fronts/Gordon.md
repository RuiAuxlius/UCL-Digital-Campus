# Gordon Square 西侧　·　16 至 26 号

[打开独立 Blender 工程](<../../17_Exports/London/Workshop/Gordon Square.blend>)　·　[导入共用校园原点的 GLB](<../../17_Exports/London/Workshop/Gordon Square.glb>)　·　[完整正立面](../proofs/FirstRow-2192.png)　·　[后院和两处附属楼](../research/Square/Trace.md)　·　[另一段街面](Malet.md)

从 16 号的木门往 Student Centre 走，可以数出五对带灰泥和石饰面的房子。两端和中间的窗子戴着三角楣，靠后的四户改用平檐。走到 26 号，阳台降低，墙面换成黄褐色伦敦砖，过了门前五级台阶就是学生中心的架空通道。

[![16 至 26 号的正投影](../proofs/FirstRow-2192.png)](../proofs/FirstRow-2192.png)

## 先看哪里

打开轻量工程，选择相机后按 Ctrl 加小键盘 0，或用视图菜单把所选对象设为活动相机。集合 172 是新增模型，173 存放镜头。175 的邻楼和道路来自原校园模型的局部切片，便于观察街角。剪切面外的空白留给完整工程。

| 机位 | 观察对象 |
| --- | --- |
| [2181](../proofs/FirstRow-2181.png) | 20 和 21 号。注意双宅从立面中间向前突出，连续阳台在转角收边。 |
| [2182](../proofs/FirstRow-2182.png) 和 2183 | 16 号的深色木门、断开的山花和锯齿状小檐口。 |
| [2185](../proofs/FirstRow-2185.png) 和 [2187](../proofs/FirstRow-2187.png) | 铸铁阳台、窗后近景、地下层和前方的采光井。 |
| 2189、[2190](../proofs/FirstRow-2190.png) 和 [2191](../proofs/FirstRow-2191.png) | 转到后院，找 21 号背后的消声室外壳和 18、19 号背后的 Hut 34。 |
| [2194](../proofs/FirstRow-2194.png)、[2195](../proofs/FirstRow-2195.png) 和 2196 | 比较 25、26 号和学生中心。街名牌、铁栏与门窗的几何可以单独编辑。 |
| 2192 和 2193 | 独立文件另有正投影和高位斜视。正立面推荐宽高比 3.095 比 1。 |

## 几何和年代

[Survey of London 第 289 页](<https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=308>)把西排房子分为 Thomas Cubitt 开发的不同时期。26 号很可能较早，16 至 25 号约建于 1850 年。25 与 26 号曾遭战损，房屋改作教学用途后也有打通与再分隔。文献提到日常入口已转到楼后。本研究保留两面的出入口。

[Historic England 1113029](https://historicengland.org.uk/listing/the-list/list-entry/1113029)覆盖 16 至 25 号与附属铁栏，明确了三开间、四层沿街开窗、地下层、角石和前突的成对开间。模型分开处理列名建筑和 26 号。阁顶体量和后部局部加层参考屋顶高程，在正面不增加一整排窗。

[26 号出入口记录](https://www.accessable.co.uk/ucl/access-guides/gordon-square-26)提供正面五级中等高度台阶、约 0.90 米单扇门及后部坡道的依据。后院与上层校园通道之间有地势变化。坡长、后翼开口、金属踏步位置和护栏细部是推定，不能用于无障碍通行判断。2017 照片上的工地设施和 [2026 年街道试行布置](https://www.ucl.ac.uk/estates/news/2026/jun/gordon-street-and-gordon-square-west-new-place-pause-meet-and-connect)均未当成永久设施。

## 照片和高程的复核

街道平面以 [OpenStreetMap](https://www.openstreetmap.org/copyright) 557825734 至 557825744 号轮廓为依据，前井按 557825723、557825725 至 557825733 取边。16 至 25 号沿本地 X 轴约 71.10 米，算上 26 号约 78.8 米。原点在校园坐标 (134.575, 86.449)，本地 X 在水平面内指向约 (−1, 0.01764)，本地 Y 指向后院。独立 Blender 工程使用街区局部坐标，GLB 的父节点已含平移和旋转。

[第一组解算](<Gordon reference.json>)按六张照片的 348 个标记拟合十栋的开间、水平线脚高度和视点。每张的重投影误差中位数约为 3 至 7 像素，计算尺寸见各照片的 width。26 号另用第七张的 26 个标记和屋顶先验[单独解算](<26 reference.json>)，850 像素宽的照片上中位误差 1.23 像素，最大 4.94 像素。误差按拟合用的点统计，受透视、遮挡、窗洞深度和镜头畸变影响，不能换算成整楼测绘精度。

以各户人行道为局部零点，[Environment Agency 地表模型](../survey/dsm.source.json)和[地形模型](../survey/dtm.source.json)给出的参考值如下。原栅格一米间距，楼角附近会混入相邻建筑的回波。

| 部位 | 数值与解释 |
| --- | --- |
| 街道 | 沿排屋人行道约 25.16 至 25.23 米 ODN |
| 16 至 25 号 | 屋顶中部较门前高约 18.76 至 18.97 米。靠后庭院较街道低约 1.49 至 2.30 米 |
| 26 号 | 屋脊附近约高 18.51 米，前井低约 2.46 米，后院低约 2.26 米。后翼低屋面约高 3.96 米 |
| 两栋附属楼 | [院落图和证据](../research/Square/Trace.md)说明楼名与实际轮廓的对应程度。Hut 34 包含静思室，房间在整栋内的边界不明 |

石饰分层、玻璃、铁栏、支座、门板、台阶和屋面均为可编辑几何。26 号砖面按丁顺相间的砌法逐皮铺设，街道名称用轮廓挤出。各室内只在窗后布置约 1.2 米深的近景，核心为封闭体。建筑内全部房间、当代门禁、机电和后院每一处开窗尚未实测。

## 目视依据和许可

[Wikimedia Commons 西排照片目录](https://commons.wikimedia.org/wiki/Category:16%E2%80%9326_Gordon_Square,_University_College_London)包括 2026 年 4 月的 16 号入口和 Paul the Archivist 于 2017 年 5 月 29 日拍摄的[南端](https://commons.wikimedia.org/wiki/File:Gordon_Square_(west_side)_1.jpg)、[中段](https://commons.wikimedia.org/wiki/File:Gordon_Square_(west_side)_4.jpg)与[北端](https://commons.wikimedia.org/wiki/File:Gordon_Square_(west_side),_London_7.jpg)。原图的作者和许可依各文件页。西侧系列采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。脚本自带测点，可以离线复算。模型和 GLB 不含街景照片纹理。此页插图均为模型渲染。

地图 © OpenStreetMap contributors，ODbL 1.0。地形与地表 © Environment Agency 2022，含 OS data © Crown copyright and database right，采用 [OGL v3](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)。材质和天光用 Poly Haven 的 CC0 资源。标牌字形来自 DM Sans，SIL OFL。

## 复算与检查

从 20_London 目录运行。只复核数据时，不需要启动 Blender。工作室周边切片从 UCL_011 导出的漫游二进制文件读取。主工程安装步骤只产生一个新编号。请保留已经发布的文件。

```sh
PY=../../.venv/bin/python
"$PY" -B fronts/gordon_survey.py --check
"$PY" -B fronts/square26_survey.py --check
"$PY" -B fronts/archive.py quoin --check
node exchange/khronos.cjs "../17_Exports/London/Workshop/Gordon Square.glb"
mkdir -p tmp/Fronts
xcrun clang++ -std=c++17 -O3 fronts/envelope.cpp -o tmp/Fronts/envelope
tmp/Fronts/envelope viewer/build/bloomsbury/scene.ucl tmp/Fronts/quoin.bin 134.575 86.449 63.484 87.70304524 -10 98 -16 32 -4 31
"$PY" -B fronts/workshop.py quoin --build --images 2181 2194 2185 2192 --width 1140 --metal --tag FirstRow
"$PY" -B fronts/probe_cut.py UCL_012
```

[几何记录](<Gordon Square.json>)按展开的实例计 1,580,194 个三角形，独立数据 386,308 个三角形。[重开记录](<../logs/Gordon Square.json>)包含 3,696 个对象、1,274 份网格与 17 台相机。两种统计口径还相差工作室临时保留的邻楼和街路。
