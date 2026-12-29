# 从木阶到乐池

**推荐走法**　打开[学生中心正门](sections/rooms/index.html#3006)，进到挑空处后选[大阶梯](sections/rooms/index.html#3001)。从[边沁厅的窗边](sections/rooms/index.html#3103)看向[露台](sections/rooms/index.html#3109)。最后到[剧院的楼座](sections/rooms/index.html#3202)，再选[乐池俯视](sections/rooms/index.html#3209)。在俯视机位按 **T**，就能看到同一视角的前两排座椅。回来找 C 排的 08 号票，试试[座垫特写](sections/rooms/index.html#3207)。

在电脑上拖动画面转身，按 **WASD** 移动，**Shift** 加速，空格沿路线走。手机和平板可使用画面里的摇杆。看细部时停一下，画面会累积几次采样。四个模型各自加载。换馆会切换空间，场馆之间的街道仍在[校园工程](../10_Master_Scenes/UCL_016.blend)里。浏览器需要 WebGL 2，支持从本地文件打开。要把页面复制到另一台电脑，请保留相对目录结构。

| 站点 | 在 Blender 编辑 | 通用模型 | 推荐检查的部位 |
|---|---|---|---|
| Student Centre | [Mezzanine](../17_Exports/London/Workshop/Mezzanine.blend) | [GLB](../17_Exports/London/Workshop/Rooms/Mezzanine.glb) | 3001 中间平台、3003 栏杆与折梯、3005 入口和夹层 |
| Jeremy Bentham Room | [High Windows](<../17_Exports/London/Workshop/High Windows.blend>) | [GLB](<../17_Exports/London/Workshop/Rooms/High Windows.glb>) | 3101 双层拱券、3107 外侧立面、3109 露台反向看入厅内 |
| Bloomsbury Theatre 音乐会 | [Circle Slips](<../17_Exports/London/Workshop/Circle Slips.blend>) | [GLB](<../17_Exports/London/Workshop/Rooms/Circle Slips.glb>) | 3202 楼座侧廊、3208 乐池、3209 台口与指挥台 |
| 同馆访谈 | [House Lights](<../17_Exports/London/Workshop/House Lights.blend>) | [GLB](<../17_Exports/London/Workshop/Rooms/House Lights.glb>) | 3302 与 3303 对应音乐会的 3202 与 3209，3305 从台上看向后方 |

[对照台](fronts/Details.html)可以打开渲染、查看取景依据和切换版本。先读每张图的像素尺寸与状态。两个机位的焦距和视角不一致时，请以空间关系为准。所有三维模型是独立重建，实景照片只用于核对。学生、观众、票券和演出是虚构场景。

## 按什么修

### 学生中心

[建筑师平面图](https://atlive-wp.s3.eu-west-2.amazonaws.com/wp-content/uploads/ATWEB-NickHareArchitects-UCL-DRGS.pdf#page=1)帮助定位梯段、平台和长凳。[剖面](https://atlive-wp.s3.eu-west-2.amazonaws.com/wp-content/uploads/ATWEB-NickHareArchitects-UCL-DRGS.pdf#page=2)约束上层高度。原来连续数出的 18 级会让扶手在上端提前收口。新模型先上 9 级，在平台转接，再走 12 级。继续往上看可以辨认夹层、后方连桥和挑空。沿木凳另做了端部收边和连接件。两人走下楼梯的动作保存于第 1 至 72 帧。

[平面标记](fronts/forum_plan16.json)与[剖面标记](fronts/forum_section16.json)保存了依据。[机位校准](logs/Halls16/MezzanineLens.json)里同组标记的重投影均方根误差从 25.60 降至 8.15 像素。这个数字只描述该幅图像内的对齐程度。初始图另见[楼梯样张](<tests/Forum16/Mezzanine 3001 H.png>)，网格与踏步检查见[复开报告](logs/Halls16/Mezzanine.json)。

### 杰里米·边沁厅

从讲台看窗时，内侧拱券、窗洞和外墙应随着横向走动相互遮挡。模型把这三层分开，八跨中一跨保留升降机围护。厅里有 110 把座椅。窗外用实物网格建了对面七列、共 42 个开口及石材窗套，跟随视线可看到前后不同的窗台和人。

[Levitt Bernstein 的 Wilkins Terrace 项目](https://www.levittbernstein.co.uk/project-stories/wilkins-terrace/)和[庭院实景](https://www.levittbernstein.co.uk/site/assets/files/2866/ucl_contrastamends_draft-3_slider.1400x0.jpg)约束外墙。对面楼的拟合在 1400 像素宽照片上约 2.60 像素。露台轮廓与树池另有[图形来源及观测位置](fronts/terrace17.json)。内拱仅有两道能从活动照片直接辨认。重复的其余跨、家具摆放、台阶边界和当前室内布置仍需现场验证。[复开与椅脚检查](logs/Halls16/Windows.json)记录了工程的几何检查。

### 布卢姆斯伯里剧院

[Camden 楼层图第 5 页](https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=5)约束侧廊平面。剧院[图像导览第 8 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=8)可以看到扶手逐段下降。新模型两侧各做了三段，每段三级，单级高度估为 0.14 米。弯曲的饰面、压条、圆灯与扶手跟着平台分段。楼座的 24 个侧座可在 Blender 里搜索 Pivot 后绕 Z 轴小幅转动。[座席说明](https://www.bloomsburytheatre.com/sites/default/files/2026-05/Our%20Seats.pdf#page=1)和[技术规格第 6 至 7 页](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=6)给出了不同布置的依据。

- [音乐会](logs/Halls16/Circle.json)保留 497 席，A、B 排移开。乐池内有谱架、乐器、演奏座位和指挥台。可以从楼座俯看，也可以把视点放进池内。
- [访谈](logs/Halls16/Panel.json)把二号台面抬高 1.196 米，补回 A 排 22 席和 B 排 26 席，共 545 席。舞台上换为访谈椅和投影。模型保存两个离散状态。按 T 切换不会模拟机械装置全行程。
- [测量与拟合过程](tests/HouseReview17/README.md)给出了哪些点参与拟合，哪些地方偏差还大。最近的 D 排靠背、音响吊点、座椅局部尺寸、升降台停靠高度和投影边界都有推算成分。票券所对应的演出仅在本片中出现。

## 几何和漫游

Blender 文件保留独立零件、材质、机位和灯光。GLB 是指定帧的通用网格副本，学生中心与边沁厅取第 36 帧，剧院两种布置取第 1 帧。相机和灯具的原始数据随 `asset.extras` 中的 `views`、`luminaires` 保存。导入器若忽略 extras，仍能读到表面网格和内嵌贴图。要保留程序化材质、灯光节点和原动画，请直接编辑 .blend。[四个导出记录](logs/Halls16/RoomModels.json)给出实际大小与几何量。模型含有 Digital Reality Lab 的 HSRD-100 人物资产，使用说明与归属见各 GLB 元数据。

浏览器独立划分近景和远景，由活动相机决定可见网格。漫反射与天光取自空间采样，镜头移动时重算可见面、法线与遮挡。按深度、上次相机位置和邻近颜色约束上一帧的有效部分，切换房间或跳转视点时清空。快速模式与高负载下的自动模式可减少处理。影片保留单独的三维相机与采样路径。

行走数据按实际网格生成。每隔 4 厘米检查一列可站立高度，按约 14.5 厘米半径和 1.77 米净高检查障碍，单步上限 19.4 厘米。有些狭窄位置可供镜头观察，无法作为行走起点。16 段路线有重复路面，合计约 228 米。跟随路线走时会经过学生中心中间平台和乐池台阶。进入另一个场馆会重新载入模型。

## 渲染与原帧

[晚场看片页](video/Campus/Evening.html)按影片注明版本。选 [Gordon Street](video/Campus/Evening.html#street-2)，点「看原帧」和「100%」检查阶梯栏杆。影片按 24 帧每秒播放。原帧以 16 位 RGB PNG 写入，浏览器对显示色彩和位深的处理取决于设备。做色彩工作时直接读取 PNG。

| 想改什么 | 从这里开始 |
|---|---|
| 剪辑学生中心开场 | [Gordon Street Edit.blend](<../17_Exports/London/Workshop/Gordon Street Edit.blend>) · [9 秒短片](<proofs/Halls/C8/Gordon Street.mp4>) |
| 改动整张票的故事 | [C8 Edit.blend](<../17_Exports/London/Workshop/C8 Edit.blend>) · [分镜与生产](Filming016.md) |
| 改动新版运动路径 | [Oak and stone](<../17_Exports/London/Workshop/Three Interiors/Oak and stone.blend>) · [First listeners](<../17_Exports/London/Workshop/Three Interiors/First listeners.blend>) · [Before the downbeat](<../17_Exports/London/Workshop/Three Interiors/Before the downbeat.blend>) |
| 看第一个版本的剧院或校园 | [开场前](<video/Before the Curtain 4K.mp4>) · [课间](<video/Between Lectures 4K.mp4>) · [版本说明](Showcase016.md) |

三处新版室内摄影分别占第 2、4、7 个镜头。每个镜头 72 帧，焦距、光圈、景深和相机位置随摄影工程保存。新版片段另存，保留前一版构图供比较。不要把短片的 2048 × 858 原帧、静帧的 3840 长边和早期电影的 3840 × 2160 混作同一个规格。片头文字、配乐和字幕在剪辑阶段加入。影片已经录下的光线不会随漫游客户端实时改变。

## 如何复查

从 `PROJECT_UCL/20_London` 运行。先看[建立工程的顺序](Building016.md)、[工具依赖](Rebuild.md)和[场馆测量依据](tests/HouseReview17/README.md)。[命令清单](tests/Production16/Batches.json)以工作步骤分组，第一项是日志名，第二项是 Python 脚本和参数，第三项表示失败后该组停止。请先另存要保留的改动，再重建相应派生文件。

1. 先生成四个 Blender 模型和机位。依次检查 `Mezzanine.json`、`Windows.json`、`Circle.json` 和 `Panel.json`。更改机位后重新导出对应 GLB 和配套 JSON。
2. `qRoomsAll` 将 Blender 模型转换到 GLB，计算行走与光照数据，再组装浏览器所需的网格与路线。压缩和分级细节依赖本地 meshoptimizer，编译几何检查工具需要 C++ 编译器。模型、着色器和数据包要配套。发布图册前先生成 `fronts/details-index.js`。
3. `qTracks17` 生成三个摄影工程。先用 `qTakes17Pilot` 看比例和穿模，再用 `qTakes17r` 检查两个相邻的原尺寸帧，再用 `qGateOpen17` 保留对照并补拍全幅，用 `qGateAll17` 完成剩余帧。全幅为 2048 × 1152，中央 858 行供宽银幕剪辑，另存上下各 147 行供 16:9 长片。详见[原帧复核](Filming017.md)。每帧先写临时文件，再存哈希和相机参数。断点恢复时会核对输入及落盘文件。
4. 使用 `tools/check_rooms17.cjs` 和 `tools/check_evening17.cjs` 做真实浏览器复核。脚本需能加载 Playwright 和本机 Chrome。验证记录保存在 [Halls16](logs/Halls16)。执行 `tools/accept17.py` 时给出实际已发布版本和本次要核对的项目。改动脚本或数据后，旧记录不再能证明新文件。
