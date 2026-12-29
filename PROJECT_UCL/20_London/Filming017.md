# 七点半 · 从原帧到发布

[影片总目](../影片总目.html)　·　[本辑放映单](../放映单.html)　·　[晚场放映室](video/Campus/Evening.html)　·　[在三处室内自由走动](sections/rooms/index.html)　·　[模型与依据](Study017.md)　·　[三处机位对照](fronts/Details.html)　·　[校园母版与前作](Filming016.md)

## 这次的成片

[《课间 · 门里》1080p](<video/Campus/Release/课间 · 门里.mp4>)　·　[4K 混合画幅](<video/Between Lectures - Release UHD.mp4>)　·　[发布包](<video/Campus/Release/课间 · 发布包.zip>)　·　[技术说明与下次修改](../00_Project_Management/NEXT_ACTIONS.md)

本轮选择已有的完整镜头交片。食堂从 01:39.75 开始。镜头信息与文案以 [Release](video/Campus/Release/) 为准。已核对两版各 6,912 帧和每声道 13,824,000 个采样。其余三条在制短片和下文的全幅补拍方案暂缓。

[定剪程序](video/final17.py)从现有工作目录出发。以下重制命令需要原片、已完成的 4K 插入段、学生中心和边沁厅的现有原帧、字幕工程、原声、图文、原始检查记录与已编译的验片工具。程序使用已有底片，只编码变更附近的完整画面组。最后一条命令只查成片与资料包。

```sh
cd PROJECT_UCL/20_London
PY=../../.venv/bin/python
"$PY" -B video/final17.py deliver
"$PY" -B video/final17.py play
"$PY" -B video/final17.py kit 1920
"$PY" -B video/programme17.py --release
"$PY" -B video/archive17.py
"$PY" -B video/final17.py check
```

## 看细节

把播放器切到原始大小，文件窗口过小时拖动画面。先看学生中心木阶上方的扶手和街对面的窗，再看边沁厅内外两道拱相互遮挡的位置。剧院里找指挥台前的一排谱架，最后看 C8 票座号与票边小孔。要排除播放器缩放的影响，可以直接打开[四幅原帧取景](<proofs/Halls/C8/A Seat in Bloomsbury • 1 to 1.png>)。右栏按像素复制，16 位源图只取每通道高 8 位，没有插值。这份图对应《一张票》首剪。

在[戈登街九秒片段](<proofs/Halls/C8/Gordon Street.mp4>)中，画面每三秒换一次。停在第二个切点前，和[木阶第 48 帧](<proofs/Halls/C8/Oak steps F048.png>)比较。静帧没有经过视频的色度抽样和帧间压缩。景深范围之外、沿着焦点移动的物体以及快门打开时经过的行人都可能有意留下一点模糊。

<!-- reel17-releases -->
**首剪已出片**　[有声分享版](video/Campus/C8/一张票.mp4)　·　[无字版](video/C8.mp4)　·　[ProRes 4444 剪辑版](<video/C8 ProRes 4444.mov>)　·　[文案、字幕和音乐](video/Campus/C8/C8.zip)

[逐帧比较](logs/Halls16/C8/Contact.json)以各版本对应的同尺寸画面为准。无字版 576 帧平均 SSIM 为 0.9932，分享版 0.9910。两份里最低的一帧都出现在第 144 帧，画面中既有天花木条也有倾斜扶手。可直接对照[无字版取样](<proofs/Halls/C8/C8 Review 2048.png>)和[分享版取样](<proofs/Halls/C8/C8 Review 1920.png>)。ProRes 的 1,152,000 对 24 位 PCM 样本与音乐母带逐字节核对。
<!-- /reel17-releases -->

## 四种剪辑

| 片名 | 取景与剪辑 | 输出规格 |
|---|---|---|
| 《一张票》 A Seat in Bloomsbury | 8 镜，24 秒。沿戈登街，从学生中心、边沁厅走向剧院。第七镜掠过池座 | 576 张 Cycles 原帧，无字版 2048 × 858，社交版 1920 × 804，另制 ProRes 4444 |
| 《一张票 · 门里》 Doors Open | 24 秒。第二、四、七镜换到精修工程，依次看下楼的脚步、第一批听众、打开的乐池。余下五镜沿用首剪原图 | 216 张新原帧与 360 张共用原帧，同上两种画幅，另制 HEVC Main 10 和无损 ALAC |
| 《七点半》 Half Past Seven | 2 分 24 秒，66 镜，6 章。从主庭院绕到南院与东校区，再回到剧院。八个 Cycles 镜头取自《门里》 | 3840 × 1608 宽幅版、2048 × 858 无字版、1920 × 804 社交版 |
| 《票根》 Split Ticket | 24 秒。上下两幅，各有八镜。上半幅用三组独立取景和五段已有 4K 片段，下半幅从《门里》的原图重新选景 | 1080 × 1920 竖屏，24 帧/秒 |

**宽幅版的来源**　《七点半》的校园段长 120 秒，来自 Blender 场景导出的离线 Metal 渲染。每帧在快门时间内取八个样本，从 3840 × 2160 取出宽银幕画框。其余 24 秒从 2048 × 858 的 Cycles 原图放入宽幅版，不会多出原图里没有的细节。要看原生室内构图，优先用 2048 宽的无字版。[编码对照](tests/Seven/Resolution.json)仅衡量同一来源的细节保留，无法说明建筑与现实的偏差。4K 级单幅研究图另见对照台。

**灯光与声音**　《门里》的三台摄影机在独立的 3D 场景中移动，保存了镜头、胶片偏移、焦距、光圈、时间线和场景内的光源。原帧为 RGB 16 位 PNG。Cycles 每像素最多 16 个样本，最多 6 次反弹，经 OpenImageDenoise 处理。16 位是单通道位深，不能把 PNG 当作场景线性 EXR。所有影片按 24 帧/秒，音轨为 48 kHz，每格对应左右声道各 2,000 个样本。短片配乐《Counterfoil》每小节 3 秒，长片配乐[《Evening Bell》](<score/Evening Bell.m4a>)共 48 小节。随附音乐可单独试听，视频已混音。

## 在 Blender 中重拍

[摄影工程目录](<../17_Exports/London/Workshop/Three Interiors/>)中每份工程对应 72 帧，开头为 1，结尾为 72。用摄影机视图按顺序检查 1、36 和 72。要改变路线，复制工程后再编辑相机曲线和焦点。留意场景里的自定义属性，保留原来的研究机位，方便复查。

| 镜号 | 摄影工程 | 来源机位 | 观察重点 |
|---|---|---|---|
| 02 | [Oak and stone](<../17_Exports/London/Workshop/Three Interiors/Oak and stone.blend>) | [Student Centre 3001](sections/rooms/index.html#3001) | 平台、木凳和纵向扶手，楼梯上有两位下行的人 |
| 04 | [First listeners](<../17_Exports/London/Workshop/Three Interiors/First listeners.blend>) | [Jeremy Bentham Room 3108](sections/rooms/index.html#3108) | 椅背、讲堂与露台之间的层次 |
| 07 | [Before the downbeat](<../17_Exports/London/Workshop/Three Interiors/Before the downbeat.blend>) | [Bloomsbury Theatre 3209](sections/rooms/index.html#3209) | 乐池与舞台高差，按 T 可在漫游页切换第一、二排恢复后的同位置视图 |

[《一张票》剪辑](<../17_Exports/London/Workshop/C8 Edit.blend>)和[《戈登街》剪辑](<../17_Exports/London/Workshop/Gordon Street Edit.blend>)可看镜头顺序。剪辑工程与拍摄工程用途不同。剪辑用磁盘上的无字电影作为画面来源，声音可以独立调整。移动工程时请保留 `17_Exports` 与 `20_London` 的相对目录。改变三维物体或机位后，需要重出对应画面并重新剪接。

## 把同一帧放大看

三处都取镜头开始后第 36 帧，人物、机位和焦点一致。先比较[试片与完成帧](<proofs/Halls/Interiors/Pilot and Print.png>)，再看下面的局部。每张对照图左下是放大到相同构图的宽银幕画面，右下来自单独渲染的 3840 像素原图。两组都保留了镜头自身的景深和快门效果。

| 取景 | 16 位原图，3840 × 1608 | 直接检查局部 |
|---|---|---|
| Student Centre | [Oak and stone](<proofs/Halls/Interiors/At the Gate/Oak and stone 3840.png>) | [扶手和踏步接缝](<proofs/Halls/Interiors/At the Gate/Oak and stone • Gate.png>) |
| Jeremy Bentham Room | [First listeners](<proofs/Halls/Interiors/At the Gate/First listeners 3840.png>) | [窗框与两层拱券](<proofs/Halls/Interiors/At the Gate/First listeners • Gate.png>) |
| Bloomsbury Theatre | [Before the downbeat](<proofs/Halls/Interiors/At the Gate/Before the downbeat 3840.png>) | [键盘与谱架](<proofs/Halls/Interiors/At the Gate/Before the downbeat • Gate.png>) |

三次独立曝光的设备时间约为 14 分 11 秒。它们只代表这三幅大图。影片中对应的宽银幕原帧是 2048 × 858，全画幅原帧是 2048 × 1152。静帧可在低配置设备上直接查看。

## 留待下一轮的全幅补拍方案

以下数字和 Open Edit 目录属于补拍计划。当前成片请看页首的 Release 目录。

[放映单](../放映单.html)优先展示已完成的长片。初版 [4K 影片](<video/Between Lectures 4K.mp4>)有片名与 44 组地点题字，三份外挂字幕提供 55 个观看时点。重剪版的[时间表](<video/Campus/Open Edit/沿途地点.md>)有两处改动。校园食堂从 01:41.25 开始，木阶从 03:18 开始。放映单另设键盘、听众和乐谱等细节的跳转点。

| 全片时段 | 观看线索 |
|---|---|
| 01:36 至 01:41.25 | 站在露台看[边沁厅的扇窗](<proofs/Halls/Interiors/Open House/00-01-37-03   From the terrace.png>)，下一镜从[听众身后](<proofs/Halls/Interiors/Open Gate/First listeners F036.png>)看出去 |
| 03:12 至 03:26.25 | 从门前经过，来到[学生中心的楼梯](<proofs/Halls/Interiors/Open Gate/Oak and stone F036.png>)。书、水瓶和电脑出现在木阶上，再从上层回看中庭 |
| 04:13.50 至 04:40.50 | 从剧院入口和票房到[台口与乐池](<proofs/Halls/Interiors/Open Gate/Before the downbeat F036.png>)。谱架、大提琴、键盘、红色座椅依次入镜 |

时长 04:48，24 帧/秒，12 章，87 镜，共 6,912 帧。每章仍然是 576 帧，沿用《Concertino》和 48 kHz 的原始环境声混音。发布版 1920 × 1080 的每段都来自更大的画面。

| 来源 | 画幅 | 用量 | 处理 |
|---|---|---|---|
| 《课间》原版 | 3840 × 2160 | 6,372 帧 | 保留原来的三维运动、色彩和题字 |
| 六条补充机位 | 3840 × 2160 | 324 帧 | 取《开场前》的摄影机路径，从三维几何重新渲染 16:9。中间片是 4:4:4，保留画面上下缘 |
| 三条 Cycles 镜头 | 2048 × 1152 | 216 帧 | 全画幅 16 位 RGB，按次序读取。若另行输出 UHD，只有这 9 秒放大到 3840 × 2160 |

**同一次曝光保留两种画幅**　摄影机按水平胶片宽度取景。两侧不变，中间 858 行提供给 2.39:1 剪辑。上下各 147 行另存为一幅 16 位 PNG。16:9 重剪前按原顺序合回，逐帧核对完整像素的 SHA-256。任一部分丢失、损坏或混入另一镜，程序都会中止。三处各有两张独立渲染的窄画幅对照，保存在 `tests/Counterfoil/ScopeDirect`，检查投影位置和亮度差异。采样和降噪随画幅变化，两个独立渲染的像素不必相同。

<!-- chapters -->
**单章看片**　[第九章 · 学生中心与 Bartlett](<proofs/Halls/Interiors/Open House/Chapters/Chapter 09.mp4>)

每段 24 秒，按全片的顺序从原始素材独立编码，开头和尾声的音量略做淡入淡出。这些节选不计为单独剪辑。
<!-- /chapters -->

**素材入口**　[87 镜清单](<video/Campus/Open Edit/镜头表.csv>)、[十二章发布文案](<video/Campus/Open Edit/发布文案.txt>)、[横版海报](<video/Campus/Open Edit/主庭院 · 横版.jpg>)、[竖向封面](<video/Campus/Open Edit/门里 · 封面.jpg>)。社交平台再编码会影响清晰度。建议保留上传前的文件和单独的字幕。

## 查帧、接续与重制

在 macOS 的完整项目工作副本里打开终端。这里使用当前项目的 Python 3.13 和 bpy 5.2.5。只查帧时只用 Python 标准库，需 Python 3.11 或更高。渲染需要本机的 Metal、场景文件、制作记录和依赖。校园段还用到原生着色器、机位和校园导出文件。源码包不含所有大文件或历史对照图，从空白目录重建请先看[校园工程](Building016.md)和[摄影流程](Filming016.md)。

```sh
cd PROJECT_UCL/20_London
PY=../../.venv/bin/python
"$PY" -B tools/reel17.py status
"$PY" -B tools/reel17.py list
"$PY" -B tools/reel17.py show qGateAll17
"$PY" -B tests/Production16/reel_test17.py
```

- `status` 读文件头、尺寸、字节数、镜号、采样与帧记录，列出缺帧范围。刚写完图片、还没写好记录时会短暂出现待核帧。
- `verify C8` 或 `verify Doors` 从磁盘读入每一张 PNG 计算 SHA-256。后者只核三镜 216 帧。`verify Open` 同时检查上下两条边带和摄影记录。三个计数器共享部分原帧，不应相加。返回值 0 表示通过，3 表示还有缺帧，1 表示记录或图像有异常。要验证场景是否也变过，使用各自的渲染程序加 `--check`。
- `list` 列出可复现的批次，`show` 展开行号与参数。[运行程序](tools/reel17.py)只接受清单里选出的 57 组、290 行指令，并核对这些指令的摘要。它不会同时启动两个手动批次。另行启动的 Blender 和直接运行的 Python 不受这个锁约束。
- `run` 会写入项目。请在独立副本操作，不要同时运行另一个渲染进程。下例从已有摄影工程检查试拍，按需补齐缺失的正式帧。确认交流供电，留足空间，笔记本保持开盖。默认在电池跌至 30% 且正在放电时，支持电量检查的渲染程序会在帧间返回 58。恢复供电后重新运行同一批次即可。

```sh
"$PY" -B tools/reel17.py run qTakes17Pilot
"$PY" -B tools/reel17.py run qTakes17r
"$PY" -B tools/reel17.py run qGateOpen17
"$PY" -B tools/reel17.py run qGateAll17
"$PY" -B tools/reel17.py verify Open
"$PY" -B tools/reel17.py verify Doors
```

单章样片可以在对应的一条 72 帧室内镜头完成后单独导出。第 9 章使用第 2 镜，第 5 章使用第 4 镜，第 12 章使用第 7 镜。三组都完成后，以下步骤可重制全部样片，并检查和 1920 宽长片编码前输入的亮度采样是否相同。

```sh
"$PY" -B video/chapter17.py 9 5 12
"$PY" -B video/chapter17.py 9 5 12 --check
"$PY" -B tools/accept17.py chapters
```

每一行在独立进程内运行。遇错查看 `logs/Reel17/`。例如 `show qGateAll17` 中第 4 行开始为第 4 镜。前三行已成功时可用 `run qGateAll17 --start 4`。`qTakes17r` 先输出六幅宽银幕对照。`qGateOpen17` 备份对照后，渲染、导出整幅小段。`qGateAll17` 继续补齐缺帧。`qTakes17` 只用于重制旧有宽银幕流程，重剪版不要采用该流程。已有摄影工程的情况下，接续出帧不需要重新建模。切勿在同一份工作目录中途替换生成器或原场景。

| 制作顺序 | 依次查看的批次 | 所需资料与结果 |
|---|---|---|
| 首剪 | `qCombined16`、`qC8MasterPost`、`qContactC8` | 见[第五节](Filming016.md)。节目页另需历史对照，完整帧位于 `tmp/films/C8/cycles/print` |
| 三处精修 | `qTracks17`、`qTakes17Pilot`、`qTakes17r`、`qGateOpen17`、`qGateAll17` | 有版本匹配的三份摄影工程时跳过第一项。试片、正式帧分别在 `tmp/films/Interiors/pilot` 和 `print` |
| 《课间》重剪准备 | `qInsertionPlan17`、`qInsertion17`、`qOpenPlan17`、`qOpenDailies17`、`qOpenPosters17` | 需要初版带地点题字的 4K 影片、原始混音、三条新镜头的第 36 帧和《开场前》的完整机位文件 |
| 《课间》重剪输出 | `qOpenFilm17`、`qOpenKit17`、`qAVOpen17` | 输出分享版、打包，使用本机 AVFoundation 验片。选制高分辨率版时再做 `qOpenFilmWide17` 和 `qAVOpenWide17`。本机解码程序由 `qAVBuild` 编译 |
| 放映单 | `qShowProgramme17`、`qScreenLaunch17`、`qScreenAll17` 或 `qScreenWide17` | 依次对应首批四剪、补充两剪、八剪和附 UHD 的八剪。四选一，保留与当前已核影片相符的版本 |
| 同机位 4K 对照 | `qCenter17`、`qBench4k17` | 另渲第二、四、七镜的各自第 36 帧，保留原机位、快门、焦点和采样上限。下栏左边仅为放大展示，右边以一个像素对应一个像素的方式裁切 3840 宽原图 |
| 第二剪 | `qRelease17`、`qContactDoors`、`qMatinFull`、`qDoorsCut` | 同时需要首剪原帧和三组新帧。按剪辑表选 8 镜，再生成封面、字幕和母版 |
| 长片准备 | `qPlan17`、`qScope17`、`qBell17`、`qMix17`、`qSevenDI17` | 核对画框、音乐与环境声、色彩查找表。配器需要本地音色库 |
| 长片输出 | `qSevenMetal17`、`qSevenPrint17`、`qSevenPress17`、`qFeatureCut` | 新画面 2,880 帧，插入《门里》的原帧。三个版本完整回放后再发布 |
| 竖屏双画面 | `qStripFocus17`、`qStripFilm17` | 上幅需要《课间》《开场前》两份 4K 母版及三组新机位，下幅直接读取 16 位原图 |
| 本机复核 | `qAVBuild`、`qAVSeat`、`qAVDoors`、`qAVLate` | 用 macOS 原生解码器核对视频与音轨。还可在放映室指向每一格查看构图 |
| 单幅研究图 | `qMezzanineFull`、`qWindowsFull`、`qCircleFull`、`qPanelFull`、`qDeskFull` | 先在名称以 `Pilot` 结尾的对应批次检查机位。保留像素尺寸、渲染参数与文件摘要供查看 |

## 影片归档

[总目](../影片总目.html)汇集本辑和历次发布的完整剪辑。它把同一套剪法的语言、清晰度、音轨和编码合在一项里。单独的室内镜头、十五秒预告和主庭院试片不计入。每次重制放映单后，运行下面的命令更新总目。程序从影片文件中取得逐轨时长、画幅和总帧数，比对先前的音画检查记录和整个文件摘要。仅定位资料时可加 `--quick` 跳过整片的摘要复算。

```sh
"$PY" -B video/archive17.py
"$PY" -B video/archive17.py --check
node tools/check_index17.cjs
```

## 转载与资料

人物源网格来自 [Digital Reality Lab 的 HSRD-100](https://huggingface.co/datasets/digitalrealitylab/HSRD-100)，依据 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用，作了重拓扑、绑定、姿势、动作和贴图调整。完整来源和音乐说明随各片文案提供。请发布时保留对应署名。演出、人物情节和戏票为创作，学校与剧院均未为影片背书。建筑形制来自对公开材料的观察和估算，尚未现场测绘。
