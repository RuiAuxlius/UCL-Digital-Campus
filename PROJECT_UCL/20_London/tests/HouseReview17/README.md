# Bloomsbury Theatre 侧廊与台口复核

<!-- studies -->
**两种布置已分别建模。** [3209 乐池](../../sections/rooms/index.html#3209)和[3303 前排](../../sections/rooms/index.html#3303)在同一视点比较。按 T 直接换房间。[常规工程](<../../../17_Exports/London/Workshop/House Lights.blend>)和[复开报告](../../logs/Halls16/Panel.json)另存。两者使用相同的局部坐标，合并时会造成重复构件。
<!-- /studies -->

本目录保留照片标记、图纸折线、计算过程与美术建议。前期校准脚本在 Blender 之外运行。[精修工程](<../../../17_Exports/London/Workshop/Circle Slips.blend>) 已完成独立复开，[检查报告](../../logs/Halls16/Circle.json) 涵盖机位、踏步、椅脚、转动、音响和台口。有关近景的误差说明见文末。

## 位置与高度

按 C8 使用米制坐标。XY 为舞台边线局部坐标，正 Y 指向舞台。世界坐标等于局部坐标加 `(-2.018,75.457,0)`，Z 已与工程一致。现场标高减 25.136 m 即工程 Z。图纸所示楼座下端与上端分别为 31.884 和 34.139 m，对应 6.748 和 9.003 m。

[Slips.json](Slips.json) 保存 [Camden 2018 年图纸第 5 页](https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=5) 上左右两侧分别取得的折线。PDF 中的路径经 `tools/chamber_profile16.py` 提取，页内线段序号从零开始，坐标的五位小数用于复算。构造名称来自图纸上下文和照片判读。

- 每侧 `platforms` 从观众席向台口排序。`fascia.xy` 为木裙前缘，`floor_return.xy` 为背面回边，`wall.xy` 为设备侧边界弧线。几条线不能直接按顶点序号一一对应。
- `stairs.outside_to_inside_xy` 的三条直线按下行顺序排列，线段起点靠外侧。沿 `descent_direction_xy` 的踏步进深在 0.2765 至 0.2865 m。正 X 第二组回边有一处约 0.122 m 断线，用弦连接，线号标为 null。
- `slip.png`、`three.png` 为本地复核窗口。参考 PDF 和照片只供比对，不加入发布模型或视频。

[高度推算](Drops.json) 采用[剧院照片导览第 8 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=8)。逐组记录首尾的圆扶手、压顶、圆灯及木裙下缘。六处端头的纵坐标未参与求解相机，反投影后两组相邻平台的平均下降量为 0.4147 m。三个坡段各取 3 级，每级暂取 0.14 m。平台的绝对高差依赖现版扶手高度和等步高假设。照片不能同时确定扶手与座面标高。

| 自楼座向台口 | 三次下落后的工程 Z | 落地 Z | 侧座数 |
|---|---|---:|---:|
| 第一段 | 6.608、6.468、6.328 | 6.328 | 2 |
| 第二段 | 6.188、6.048、5.908 | 5.908 | 2 |
| 第三段 | 5.768、5.628、5.488 | 5.488 | 0 |

保持新 XY 不变并只改标高，24 个垂直标记的均方根投影误差从 42.64 降至 4.39 px。六个扶手端点为 1.48 px。这是同一照片内的拟合比较。三组构件相对各层地面的高度建议依次取圆管 0.86、压顶 0.60、圆灯约 0、木裙底 −0.30 m。灯位是对可见灯点的延伸，每层沿弧长约等距排列 3 至 4 盏，避免按折线数量每段放一灯。

[侧座旋转轴](Pivots.json) 对应实拍红椅背。采用原轴心位置时，第二组的一把距新台阶边只有 0.157 m。建议位置的两侧最小值达到 0.570 m。这里计算的是轴心，座椅扫过的范围另需核对。上侧座在连续平台，低侧座分组下行。按[剧院座椅指南第 2 页](https://www.bloomsburytheatre.com/sites/default/files/2026-05/Our%20Seats.pdf#page=2)，两类侧座均为独立转座，主楼座 A–D 排靠背从座面至头枕 60 cm，E 排为 50 cm，座面高度均为 41 cm。中央阶梯没有纵向扶手，侧廊有。照片中中央阶梯前的弧形护栏另有一小段抬高及两道弯管。具体位置见下方相机文件的 `central_guard`。

## 相机取舍

[CircleCamera.json](CircleCamera.json) 包含照片来源、原始文件散列、标记、模型坐标、投影、权重与误差。像素原点为照片左上角，原始尺寸 1080 × 810。沿用 `fronts/rays16.py` 的约定。`eye` 为世界坐标，`basis` 的三列依次为右、上、后。相机采用 36 mm 横向适配，`lens` 以毫米计。如用 3840 × 2880，可原样保留 `shift` 和镜头参数。

| 相机 | 用途 | 池座门与 A/B/C 标识均方根误差 | 弧形扶手均方根误差 |
|---|---|---:|---:|
| architecture | 量取远侧台阶、灯带、木裙和台口 | 5.40 px | 2.96 px |
| composition | 保持现有 E 排布置，近景座椅入镜 | 13.81 px | 5.29 px |

第一台保留了较好的远处对应，但前景 E 排末端偏右。第二台提高 E 排权重，保留照片里左下角的大座椅。当前模型暂无法同时精确满足全部观测。拍摄前需特别检查近景 E 排、行走侧栏和上层旋转座的遮挡。照片存在不同的舞台布置，片中可以保留开放乐池。

## 台口与乐池

[Portal.json](Portal.json) 记录[平面图第 3 页](https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=3)及第 5 页 23 条线的锐角，中位数约 37.865°。原木格栅面与舞台平行线夹角约 7.39°。第 5 页的 6404、6399 两段形成约 9.140 m 开口。按[剧院技术手册第 7 页](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=7)沿用 9.13 m 净口，建议取以下两侧对称定位。

- 在 `F` 平面中，令 `s` 为 −1 或 +1，世界坐标取 `F(X+s*5.494464,74.981569,-s*.65970646)`，参考面 `t=.199`，半长 1.021929 m。
- 靠口内端以局部 `|x|=4.565` 截齐。对照 `architecture/pit_shell.py` 的井口后缘，原下脚线最外侧可能越界 136 mm。舞台面以下应让脚线最前沿 `t<=.199`，例如 75 mm 深的脚线中心取 0.1605。
- 末段侧廊下方的黑色箱体，可按 [Sound.json](Sound.json) 中的 3 节 HALO-C 组合模拟。[场馆技术手册第 9 页](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=9)与[设备厂商安装记录](https://emacoustics.co.uk/bloomsbury-theatre-re-opens-with-halo-c-from-em-acoustics/)均给出左右各 3 节、中央 7 节。照片只能支持近似位置。此前按黑色外轮廓估测的单箱位置保留在 Portal.json。具体区别见 [REVIEW.md](REVIEW.md)。

## 成图亮度与细节

[Light.json](Light.json) 对照 [剧院照片导览第 7 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=7)和 `proofs/Halls/Horseshoe/Horseshoe 2807.png`。两者统一到 980 × 653 的 sRGB 显示值，取同类构件区域。这些数字受镜头、曝光、压缩和局部布光影响，仅供视觉调整。

- 两扇门之间，墙洗光亮部实拍 RGB 中位数约 (108,95,89)，成图 (26,25,27)。同一墙面的暗部为 (24,20,18) 与 (21,17,17)。优先补局部照明，保留暗部层次。
- 三处嵌灯在参考图亮于 210 的像素约 87、54、40，成图约 25、14、6。建议将壳体外凸量从约 46.5 mm 降到 4–8 mm，再给灯芯加一点柔光。下缘泛白的连续线应压低。
- 竖向木条的局部横向像素梯度中位数为 11.8 和 69.1。建议先把每 46 mm 节距的正面木条占比调至 65% 至 72%，槽深约 12 至 16 mm，降低黑缝闪烁。
- 地毯局部实拍为 (186,167,144)，成图 (155,135,120)。照片细绒更明显，当前地坪有强烈斜向反光。应先消除亮条，再略增漫反射与纤维细节。通道座脚下建议补连续深色地轨及紧固件，按各排分段，保留中央走道。
- [UCL 改造记录](https://www.ucl.ac.uk/news/2019/feb/bloomsbury-theatre-reopens-following-major-renovation)可核对黑色涂装木条、胡桃木、缎面黄铜和红色座椅的组合。现有红绒椅的色调接近照片，可优先处理黑色侧板和墙面受光。

## 复算

`plan17.py` 与 `portal17.py` 使用含 pypdfium2 的本地 Python 读取图纸。`circle17.py` 读取 `Slips.json`，用现有项目环境的 NumPy、SciPy 求出相机和高差。`pivots17.py`、`portal17.py` 和 `sound17.py` 使用此结果。`light17.py` 用 Pillow 和 NumPy 比较已有图像。保留初测 `axis.py` 以便核对，最终机位以 `CircleCamera.json` 为准。

## 由图纸到成景

[踏步与弧线](../../tools/riser17.py) 保留了第 5 张图的 36 条梯级端线。三条主梯各 12 级，两条侧廊各三段共九级。模型对侧廊采用每级 0.14 米的连续落差。此数值来自照片估计，主梯总高差取自图纸。主区的 132 张座椅依固定梯段重新分配。最后一排采用单独的低背，端部为开框。按场馆插页区分两种座宽，椅垫宽度按比例调整，相邻椅共用扶手。各座位没有现场逐一测量。

[后平台机位](sight17.py) 读入本地控制点和新的座标。用项目的 Python 运行 `python -B tests/HouseReview17/sight17.py` 可以重算 [Landing.json](Landing.json)。3201 沿用原 architecture，3202 换用该文件。后平台挡墙的结束处按图纸线段 2333、2563 收短。对照[场馆导览第 8 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=8)的 1080 × 810 图片，3202 远端池座门与前三排标记的拟合误差为 8.46 像素，主弧线为 2.58 像素。近处 E 排 7 个点为 47.71 像素。前方 D 排的八个疑似椅背角点存在明显错位，按当前席位配对约为 179 像素。它们在拟合中的权重很低，无法由单张照片确定与哪一张座椅对应。图纸给出的踏步、官方座席分块和通行空间优先。上述数字只描述图像拟合。

场馆照片中的投影与访谈座椅属于另一场活动。音乐会布置保留钢琴和打开的乐池，撤掉前两排后共 497 席。在大纲视图里按 “Pivot   /   ” 搜索，可选中侧座 24 个独立控制器。R、Z 后输入 −4 至 4 度之间的角度即可转动椅身及编号。控制器限幅只为这份工程服务。五个离散角度的椅身三角面检查排除了已相连的固定座脚与号码牌。复开时也重新执行真实的双向极限转动和回中，核对固定座脚及 48 组号码牌零件。

## 近处椅背和中间通道

[场馆导览第 13 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=13)的圆点图可以核对主楼座各排的分组。沿一边从 A 到 E 数，依次为 14、14、13、12、13 个圆点。图上注明未按比例绘制。座位间距仍需依据台阶边线、座椅指南与照片估计。

我用 [第 8 页的楼座照片](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=8)再测了靠近相机的四个椅背。按新靠背的弧形上沿和 550 毫米规格重算，测点跟旧版略有差别。下表是 1,080 × 810 图中的像素均方根偏差。另取四个椅背中点作对照，没有放进相机拟合，但它们与端点来自同一张照片。

| 试验 | D 排候选端点 | D 排候选中点 | 超出台阶的支脚采样点 |
|---|---:|---:|---:|
| 工程 3302 | 177.19 | 190.80 | 0 / 300 |
| 只变镜头，保持排距 | 162.75 | 175.31 | 0 / 300 |
| 允许 E 排自由移动，D 排小范围浮动 | 12.65 | 18.70 | 18 / 300 |
| 两排都放宽 | 10.21 | 15.76 | 15 / 300 |

最后两行把拟合偏差压得很低。代价是 E 排向中间台阶平移，整排会侵入过道。保留工程中的排距、踏步和椅子数量。图中最近几个靠背对应的编号、相机透视、局部夹角仍有疑问。不根据照片中的间距改动过道净宽。

[数值记录](Parallax.json)含原相机、试算镜头、每组椅脚检查和近景测点。执行 `python tests/HouseReview17/parallax17.py --check` 可以复算。只检测与踏面边界的关系，不能替代现场安全检查。若可以现场拍照，优先取 E 排末端正对 D 排靠背的水平照片，再向中央横移两席拍第二张。两张都保留端座、边梯、中间梯和对侧门框，关闭人像虚化和数码变焦。
