# 两扇门之间　·　UCL Bloomsbury 015

[从南门开始走](South.html)　·　[实景与模型](Registration.html)　·　[看电影和复制文案](../video/Share/index.html)　·　[跟随连续镜头](../video/Footsteps.html)

从 Gower Street 看，门楣上刻着 MCMXXIII。推开木门，头顶的格栅和灯管延伸到尽头。先有一段露天的路，再到南院。穿过砖拱，Malet Place 的玻璃橱窗才出现在视线里。沿街走到底，回头能看到另一道校门，铁叶两侧各有一座灯。

## 先选一个入口

| 想做什么 | 从哪里开始 |
|---|---|
| 在 Mac 上即走即看 | 打开 [UCL London](<../Explore/UCL London.app>)，按 G 搜 2500，按 ⌥ 回车播放。W 可以接手，Shift 跑步，Z 换速度，L 换画质，X 看帧率。门前按 U 可以试着合门，靠近门时门扇让开。[完整按键](../viewer/guide3.md) |
| 在 Blender 中编辑南区 | [Between Two Gates.blend](<../../17_Exports/London/Workshop/Between Two Gates.blend>) 打开在灯柱正前方。共 18,526 个场景对象、363 个光源和 179 个机位，含 23 条运动路径。28 张图像随文件打包。适合先在实体模式下选建筑。 |
| 编辑全校 | [UCL_015.blend](../../10_Master_Scenes/UCL_015.blend) 含 96,607 个对象、12,590,821 个独立网格多边形、3,479 个材质、80 张打包图像。旧件有独立的关闭集合。需要周边街区、其他楼和人物时，用这份主工程。东校区单列在 [UCL East](../../10_Master_Scenes/UCL_East_002.blend)。 |
| 只看画面 | [九个现场机位](Registration.html) 可滑动、叠化、查看取点，也可以在本机临时换成自己的照片。[旧版与新版](South.html#angles) 另有 41 组同机位对比。 |
| 在其他三维软件中拆看构件 | [South Gate](<../../17_Exports/London/Workshop/South Gate.glb>) · [Malet Place](<../../17_Exports/London/Workshop/Malet Place Gates.glb>) · [Darwin](<../../17_Exports/London/Workshop/Darwin Building.glb>) · [Institute of Making](<../../17_Exports/London/Workshop/Institute of Making.glb>) · [Petrie 与 Anatomy Yard](<../../17_Exports/London/Workshop/Petrie and Anatomy.glb>)。五份静态 GLB 共 1,704,818 个三角面，简化材质。 |

### 在 Blender 中换视角

在南区小工程的 Scripting 工作区打开文本 **02　/　Set camera.py**，改开头的 **SHOT** 数字，再点运行。0 调出 2500。将 **GATE** 或 **IRON** 留为 −1，按机位预设摆放门扇。0 合门，1 打开。脚本同时设定时间范围、画幅和曝光。连续步行默认留出通道。要在时间线上检查门扇的缓动，使用下面的剪辑工程。

| 走法 | 编号 | 长度 | 帧数 |
|---|---:|---:|---:|
| 南门起步，经过南院、拱洞、工坊，穿过铁门到 Torrington Place | 2500 | 226.16 m | 4,413 |
| 从街对面看双灯，进材料库，再下工坊 | 2501 | 89.2 m | 1,740 |
| 从 Gower Street 走到 Darwin，过闸机、下楼进 B40 | 2502 | 230.3 m | 4,495 |
| 从拱洞到 Petrie 展廊 | 2503 | 49.5 m | 967 |
| 从拱洞转到 Anatomy Yard | 2504 | 41.5 m | 810 |
| 从南院沿通道折返 Gower Street | 2415 | 57.1 m | 1,114 |
| 由侧坡道进 Darwin 门厅 | 2438 | 35.2 m | 687 |
| 工程楼的矮墙、宽闸机与折返梯 | 2511 | 34.4 m | 672 |

长度和距离是模型中的相机路径，帧率为 24 fps。转向和停留已计入时间。现场出入口、门禁和施工的变动以学校为准。

## 对照照片时看什么

| 位置 | 机位 | 主要观察点 |
|---|---|---|
| [南门](south15.md) | 2520、2401、2404、2411 | 门心向 Chadwick 端墙移动约 3.2 米。看纪年凹字、菱形石肋、半圆镂空、铜件和后院的冲孔屏。 |
| [铁门与砖拱](lane15.md) | 2521–2523、2526 | 对照铁门两侧的斜视图，沿路观察柱座、两组升降柱、砖拱与坡道的相对位置。[AccessAble 路线](https://www.accessable.co.uk/ucl/ucl/access-guides/route-2-quad-to-malet-place)提供大门净宽 3.30 米及路桩间距等尺度。 |
| [Darwin](darwin15.md) | 2524、2527、2424、2427 | [Darwin Walk 入口](https://www.accessable.co.uk/ucl/access-guides/darwin-building)和 Gower Street 老门廊分别建模。看六级台阶、错开的门洞与坡道，再沿中间楼梯下到 [B40](https://www.accessable.co.uk/ucl/access-guides/darwin-building-lecture-theatre-b40)。 |
| [材料库和工程楼](making15.md) | 2525、2528、2447、2455 | 临街矮墙后转入两处入口。沿木柜看推梯、灯带、手套、样瓶和标牌。向下走到黄色桥式起重机下的工作面。[材料库](https://www.instituteofmaking.org.uk/materials-library/about) · [建筑师资料](https://grimshaw.global/projects/education-and-science/ucl-new-engineering-building/) |

照片的原始画幅、偏心裁剪和估算透视保存在 2520–2528 中。149 个点用来检查从拟合程序转到 Blender 后是否保持投影，最大偏差约 0.009 像素。这个数值只衡量两套相机计算之间的差异。真实位置和透视误差请直接在[对照页](Registration.html)按各图的实拍取点查看。

[门楼剖面](../tests/South15/sections.png)　·　[两座入口与 B40](../tests/Darwin15/sections.png)　·　[工坊纵剖](../tests/Making15/sections.png)　·　[街景展开](../tests/Malet15/sections.png)　·　[博物馆与后院](../tests/Petrie15/sections.png)

## 影片与配乐

| 版本 | 放映文件 | 剪辑与声音 |
|---|---|---|
| 15 秒无字循环 | [1080 × 1920](<../video/Share/UCL 15s.mp4>) | 从竖版原片重新剪辑，首尾在主楼前接续。[Crossing](../score/Crossing.m4a) · [逐帧选段](../video/crossing15.py) |
| 48 秒竖版 | [中英](<../video/Share/UCL 48s.mp4>) · [全英](<../video/Share/UCL 48s EN.mp4>) · [2160 × 3840 无字原片](<../video/Share/Refrain 4K.mp4>) | 为竖幅单独安排的 18 个镜头。[Refrain](../score/Refrain.m4a) · [Blender 剪辑](<../../17_Exports/London/Workshop/Refrain Edit.blend>) |
| 96 秒横版 | [1920 × 1080](<../video/Share/UCL 96s.mp4>) · [3840 × 2160](<../video/Between Two Gates 4K.mp4>) | 从 Gower Street 出发，26 个镜头，四个章节。[Lanterns](../score/Lanterns.m4a) · [Blender 剪辑](<../../17_Exports/London/Workshop/Between Two Gates Edit.blend>) |
| 3 分 03 秒 21 帧 | [3840 × 2160 连续长镜头](<../video/Flagstones 4K.mp4>) · [带同步路线图](../video/Footsteps.html) | 一台相机，全程不切。默认播放 [Flagstones](../score/Flagstones.m4a) 与环境声。第二轨只听街声、门声和脚步。[Blender 长镜头](<../../17_Exports/London/Workshop/Flagstones Edit.blend>) |

[手机发布包](<../video/Share/UCL Social.zip>) 包含四份视频、四张封面、三首配乐和两份说明文件。直接使用视频原声。[文案与署名](../video/Share/发布文案.txt)可复制。长镜头和 4K 原片在电脑上另存。

剪辑工程中的 **01** 场景包含空间、可编辑摄影机和门轴动画。**00** 场景通过场景条带读取三维画面，声音是内嵌的 48 kHz、24 位立体声。长镜头可将声音条带 1 静音并开启 2。默认用半分辨率试片，需要整幅时将两个场景都设为 100%。最终电影由同一场景和相机导出后在 Metal 中渲染，含实时人物、车流、环境反射和最后的调色。剪辑工程使用 Cycles 独立灯光，保留几何、镜头与声轨，动态人群和片名等成片效果只在影片中呈现。

## 可信范围和复现

门楼内部装饰、后勤围护、展品摆放、部分楼梯进深和室内照明有推定成分。入口模型采用可通行状态。参考资料跨多个年份。摄影对照页里的实拍照片只供本机研究，保留原作者和来源。公开分享使用单独的发布包并附素材署名。

[工程检查](UCL_015.md) · [复现方法](../Rebuild.md) · [完整文件校验表](../logs/SouthDelivery15.json) · [地图和资产](../CORE.md) · [音源](../score/README.md)
