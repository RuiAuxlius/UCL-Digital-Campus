# Walking In　｜　三栋楼的内部路线

[三张 Cycles 4K 图](Bedford.md#三张独立的-cycles-图)　·　[IOE 楼梯的两种跨度](Bedford.html)　·　[推算依据](Bedford.md)

[同机位模型对比](WalkingIn.html)　·　[60 秒短片](<../video/Walking In 4K.mp4>)　·　[剪辑与混音](<../../17_Exports/London/Workshop/Walking In Edit.blend>)　·　[三个室内场景](<../../17_Exports/London/Workshop/Walking In.blend>)　·　[完整校园](../../10_Master_Scenes/UCL_014.blend)

在 [UCL London](<../Explore/UCL London.app>) 里选择 Bloomsbury，按 **G**，输入编号。选择路线后按 **⌥ 回车** 播放。按 **W** 可以接手自己走。点选地点时，**回车** 到达观察点，**⌘ 回车** 到入口，**⌥ 回车** 走对应路线。过窄门时按住 Option 慢行。

| 路段 | 直接走进去 | 大堂 | 楼梯 | 走廊 |
|---|---|---|---|---|
| IOE · 20 Bedford Way | 104 进图书馆，1182 去咖啡厅 | 2300 闸机与咨询台 | 2308 下沉门厅，2301 起步，2302 第一转台，2304 从上往下 | 2303 四层西侧 |
| Ramsay Hall · London Block | 370 去前台，373 回宿舍，372 下餐厅 | 2324 玻璃门，2325 木框前台 | 2326 庭院侧，2328 餐厅方向 | 2327 卧室门前 |
| Mathematics · 25 Gordon Street | 1023 底层到四楼，1024 四楼到五楼，1029 五楼到六楼 | 2344 接待处，2347 双电梯 | 2360 蓝色梯间，2363 四楼梯井，2368 七楼 | 2366 讲堂，2367 办公室前 |

也可直接搜 **IOE大堂**、**IOE楼梯**、**宿舍前台**、**宿舍走廊**、**数学楼入口**、**数学楼梯间** 和 **数学楼走廊**。3007 从剧院经考古学院走到 Newsam，3010 连接物理楼与数学楼。联程播放时按住 Shift 加速，按住 Option 慢放。Ramsay 的三段在各自的起点播放。

## 走进去后看什么

**IOE**　从 Bedford Way 进门，左手是接待台，右手是同高的咖啡厅。站在闸机后方能看见通往下沉门厅的六级台阶。下去后，主梯围着露骨料栏板和大方柱折返两次，黑色管状扶手沿墙延伸。到了四层，辨认木饰面、悬挂导视和通往 Newsam 的地板。

[UCL 无障碍导览](https://www.ucl.ac.uk/ioe/about-ioe/contact-ioe/visitor-accessibility)说明接待、咖啡厅、低三层及四层的位置关系。[AccessAble 的现场记录](https://www.accessable.co.uk/ucl/access-guides/institute-of-education-bedford-way-20)提供闸机、平台升降机和楼梯的照片。[建模笔记](ioe14.md)列出参考图和楼面开口的依据。六级台阶以下和主梯各跑的标高按现有楼层拟合。平台升降机和闸机为静态模型，尚未补齐靠咖啡厅另一端的升降机、通往 Logan Hall 的整段地下交通和其他核心筒。

**Ramsay Hall**　从 Maple Street 六级踏步穿过蓝色门架，在玻璃门前转弯。前台有木窗格、服务窗、隔离带和候客区。去宿舍的楼梯沿内院上楼，门边的公告栏、暖气片和房号用来判断转向。下餐厅的楼梯在相反方向。

[AccessAble 的 London Block 勘察](https://www.accessable.co.uk/ucl/access-guides/ramsay-hall-london)与 [UCL 建筑史的 Ramsay 图版](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=446)用于校对门廊、接待细部、翼楼和院落。[建模笔记](ramsay14.md)说明照片中的六级与住宿简介不同。为保留可走的游戏室和餐厅，柜台与楼梯的相对位置经过调整。房号和卧室是示例。一些翼楼仍只有外部体量。

**数学楼**　看 Gordon Street 拱券下接待台和左侧服务区，再沿蓝地毯到双梯厅。低层梯间有蓝绿色墙面与深色踏面。往上走，白色栏杆、木把手和三段楼梯围成开敞的梯井。四楼可看到直纹曲面的模型。五楼经过讲堂门和导视，六楼能见到管线、公告栏、等候椅及通往 610 的走廊。

[数学系到访说明](https://www.ucl.ac.uk/mathematical-physical-sciences/maths/contact-information/how-find-us)、[25 Gordon Street 楼内照片](https://www.accessable.co.uk/ucl/access-guides/gordon-street-25)和[立面修复项目](https://www.tritonrestoration.co.uk/projects/ucl-student-union/)用于核对空间和材料。[入口研究](maths14.md)说明学生会设计图、不同年份照片和保留模型之间的冲突。入口标高受既有门洞限制，前台朝向、双梯与中央梯的相对位置、踏步数和高层走廊局部尺度仍要到现场核实。电梯、读卡器和门扇保持固定。

## 打开模型

- **只改三栋楼**　打开 Walking In.blend。右上角 Scene 列表依次为 IOE、Ramsay 和 Mathematics。切换到 Scripting，在文字编辑器选择 02 开头的 Set camera.py，将 SHOT 改成上表任一机位或路线号并运行。保留 0 就选择当前建筑的主路线。按空格播放，按数字键盘 0 看相机，按 F12 渲染。默认 3840 × 2160 的 50%，出整张 4K 时改为 100%。三个场景共用校园坐标，窗外只保留少量邻接几何和补光地面。
- **改变短片运镜**　打开 [Walking In Edit.blend](<../../17_Exports/London/Workshop/Walking In Edit.blend>)。文件从 IOE 的第一个镜头开始。每栋楼有五台名称以 CUT 开头的相机，切点绑在时间标记上。选择场景 00，再到 Video Editing 工作区查看 3 个各 480 帧的三维场景条和 1 条已打包的立体声混音。单栋楼的本地帧是 1 至 480，整片是 1 至 1440，24 帧/秒。初始渲染设为 50%，切换到 100% 即 3840 × 2160。小工程用独立的 Cycles 光照，机位与镜头沿用影片的逐帧矩阵。成片使用校园完整版的外景、Metal 光照、字幕和调色。[相机复核](../logs/Edit14.json)　·　[纯音乐 Landings](../score/Landings.m4a)　·　[乐谱 MIDI](../score/Landings.mid)
- **保留整个街区**　打开 UCL_014.blend，在 Scripting 的 00 • UCL Studio.py 文本里设置 CAMERA。QUALITY 选 preview、review 或 print，分别给出 960、1920、3840 的宽度。新增的四组构件放在以 172 开头的 Institute of Education、Ramsay Hall、Mathematics 和 Gordon Stair 集合。旧集合有替换标记。要完整对照旧楼板与庭院，请打开 [013](../../10_Master_Scenes/UCL_013.blend)。
- **只取新增构件**　[IOE](<../../17_Exports/London/Workshop/Institute of Education.glb>)　·　[Ramsay](<../../17_Exports/London/Workshop/Ramsay Hall.glb>)　·　[数学楼入口](../../17_Exports/London/Workshop/Mathematics.glb)　·　[数学楼上层](<../../17_Exports/London/Workshop/Gordon Stair.glb>)。每个 GLB 只含该组构件，原有房间与步行相机保存在 Blender 工程。
- **检查结果**　[路线与机位复核](UCL_014.md)　·　[轻量版检查](../logs/Inside14.json)　·　[重建流程](../Rebuild.md)　·　[生成脚本](../tools/inside14.py)。播放器局部遮蔽和灯光烘焙仅控制可见亮度。[风、日照和传热](../viewer/climate3.md)有独立的数值网格，不能用室内渲染亮度推算照度或能耗。

这是一组依据公开照片和图纸拟合的建筑可视化。涉及尺寸、标识和通行情况时，实际建筑与校方现场信息优先。街区底图含 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 数据。
