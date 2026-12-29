# 重建与验收

从 [项目首页](README.md) 进入作品。以下内容给准备改模型、重算风场或另出一版影片的人。保留发布目录，只在工作副本里重建。第一次建议用小幅样片核对镜位。要重新配准图纸，请先读 [方位和数据来源](CORE.md)、[剧院图纸拟合](research/Pit.md)、[实景控制点](research/Wilkins.html)。

## 运行环境

制作环境为 Apple M2，8 GB 统一内存，Python 3.13.3 arm64，Blender Python 模块 bpy 5.2.5。检查模型或修改几何可以直接用同版 Blender 打开 [主工程](../10_Master_Scenes/UCL_011.blend)。主工程没有外链库，校内实景研究、脚本和地图数据另存于磁盘。程序建模依赖第一、二卷的代码和资源，须保留整个 PROJECT_UCL 的相对路径。原生程序需要 macOS、Metal 和 Xcode 命令行工具，网页离线查看只需浏览器，乐池页面需要 WebGL 2。

在包含 PROJECT_UCL 的上级目录开始。已有工作环境可跳过前两行。新建环境和安装依赖会访问软件包仓库，版本列在 [requirements-apple.txt](requirements-apple.txt)。部分原始资料的采集和图纸处理还使用了 PDF 阅读器、字体和外部转换工具，通常直接读取项目中已整理的数据即可。

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r PROJECT_UCL/20_London/requirements-apple.txt
cd PROJECT_UCL/20_London
PY=../../.venv/bin/python
"$PY" -B -c 'import bpy, numpy, shapely, scipy, imageio_ffmpeg as ff; print(bpy.app.version_string, ff.get_ffmpeg_exe())'
```

后续命令均在 `20_London` 中执行。每次只运行一项高内存作业。分开的 Python 进程可以让 Blender 释放场景和 Metal 缓冲。正式工程默认在 CPU 渲染模式打开，制作脚本在离线渲染时另选 Metal。内存较小时保留实体视图，局部工作可用 [Workshop](../17_Exports/London/Workshop) 的独立工程。

## 先看一个局部

```sh
"$PY" -Bu tools/press.py UCL_011 2080 2089 --proof --width 864 --spp 6 --tag MyStudy
"$PY" -B stage/check_pit.py --sources
"$PY" -B tools/access_index.py logs/UCL_011.json --east east/logs/UCL_East_002.json --check
```

小样在 `proofs/printing`。用 [相机卡片](tools/press.py) 调整场景时刻、镜头比例、景深、光线和采样设置。程序按 SHA-256 复核源文件与已经完成的印片。请给修改后的版本另取标签。

## 从脚本建模

```sh
"$PY" -Bu studio.py MyLondon
"$PY" -Bu tools/check_master.py MyLondon --index
"$PY" -Bu audit_walk.py MyLondon
"$PY" -Bu tools/motioncheck.py MyLondon
"$PY" -Bu east/build_east.py MyEast --draft --bevel --audit
```

- [studio.py](studio.py) 读取前两卷的基础模块，再按 [建筑目录](architecture/) 逐项建模。完整构建会向 `../10_Master_Scenes/` 写入新的 .blend，拒绝覆盖已存在的母版。只做校样可在第一条加 `--proof` 写到 `tests`。已发布的西区和东区版本分别是 `UCL_011` 和 `UCL_East_002`。东区发布、轴线和镜位说明见 [East](east/README.md)。
- 第二条在关闭自动运行的状态下复开，并抽测本项目的摄影控制、打包文件、场景计数和材质，按母版摘要生成按镜头装载的空间索引。重新核查时使用自己的版本名，避免改写交付日志。
- [路线检查](audit_walk.py) 从已保存的动画曲线取样，在轨迹附近的实际三角面之间做射线检测。默认略过部分计算量大的倒角。第四条读取导出的运动曲线，查人物、车和镜头包络。检查结果可与 [复开](logs/UCL_011_open.json)、[建筑碰撞](logs/UCL_011_walk.json) 和 [移动物体](logs/UCL_011_motion.json) 对照。几何检测不代表无障碍认证。
- 工作版本号、时间戳和 Blender 序列化顺序会影响二进制摘要。用重新生成的日志校验自己的工程，不能拿新母版搭配旧版相机索引。每个版本的尺度、对象、面数、打包清单和动画编号都可以独立比较。

## 乐池与换场

[独立乐池](../17_Exports/London/Workshop/Orchestra.blend) 的三套布置共用台口控制线。[Before the Call](<../17_Exports/London/Workshop/Before the Call.blend>) 用另外的连续镜头表现换场和演出。查看时间线时将帧率保留在 24 fps。下面一组用于重建，**会写入同名作品**，务必在制作副本里按先后顺序做。只想验证现有镜头时运行第三条即可。

```sh
"$PY" -Bu tools/pit_studio.py --save --check
"$PY" -Bu video/call.py --build --check
"$PY" -Bu video/call.py --check
"$PY" -Bu stage/export_pit.py
"$PY" -B stage/check_pit.py --sources --output stage/checks.json
```

[乐池网页](stage/index.html) 使用从两份独立工程提取的几何和动作。[量测脚本](tools/pit_measure.py) 复核台口、弧形边缘和可见性，网页验证会复核座位、乐器、琴键、升降和时间轴。实验布置改变座位排数时，重新检查观众席间距、遮挡和升降净空。所有换场均为建筑和舞美示意。

## 风、太阳和墙体

[实验手册](climate/README.md) 记录了在 Field Lab 中改变边界条件、选择地块、暂停、放置测点以及导出计算场的方法。[数值核查](climate/Validation.md) 区分实时时钟和预先积分的参考日。已打包的数值资产来自 UCL_011。下面会重算项目副本的网格和参考日，导入东区或不同的模型需要另做域定义。

```sh
"$PY" -Bu climate/laboratory.py build
"$PY" -Bu climate/laboratory.py grid --source UCL_011
"$PY" -Bu climate/laboratory.py controls compare wind day audit atlas > logs/field-run.log 2>&1
"$PY" -Bu climate/validation.py logs/field-run.log
"$PY" -Bu climate/laboratory.py lab --tag Review
"$PY" -Bu climate/day_blend.py --build --check --render
"$PY" -Bu tools/bundle.py field --test --tag ReviewField
```

- `grid` 取母版里的实际几何。多孔树冠与硬边界分开处理，网格精度和研究区域见 [实验手册](climate/README.md)。`controls`、`compare`、`wind` 分别检验控制算例、CPU 与 GPU 墙体更新和各域风场。`day` 预热墙体，再导出最后一日。`audit` 需要 Node.js，逐项对照网页编码。想单独复查网页，运行 `node tools/check_day.mjs`。
- [Weather Room](windroom/index.html) 包括单文件实时求解器、主院细部三角网和风温初值。请先制作下文中 Field Lab 的网格、观测台 6 月 22 日参考算例以及 [Field 分区与 B01–03](../17_Exports/London/index.html)，然后按[计算及打包说明](windroom/README.md)生成。各层网格来自 011，012 新改的两处街面不在主院的对照范围内。
- [庭院观测台](observatory/index.html) 提供半小时数据的连续回放。[Quad Clock](<../17_Exports/London/Workshop/Quad Clock.blend>) 提供几何节点、材质和时间轴。重建校样在 `tmp/Check clock/`，只有加 `--publish` 才尝试替换发布件。布卢姆斯伯里的实时数值计算在 [Field Lab](<Explore/UCL Field Lab.app>) 和校园漫游的数值模式中运行。普通影片、天气动画和人物表演有自己的时钟。三者不应混作同时刻实况。
- 复核统一使用 UTC。比较实验要保持日期、时刻、天气输入、仿真时间、网格与测点坐标一致。输入为情景条件。未连接校园传感器，房间空调与内部热源未逐室标定。

## 双校区实时漫游

先建好上面的数值资产。以下命令使用已发布母版和各自的日志，按顺序写入制作副本。风场回归测试选用尚未存在的输出目录。

```sh
"$PY" -Bu score/walk_banks.py
"$PY" -Bu tools/walk_release.py east scene walk light
"$PY" -Bu tools/walk_release.py west scene walk light cast test
"$PY" -Bu tools/walk_release.py west build wind --proof tests/WindReview
"$PY" -Bu viewer/hearing_check.py tests/WindReview
"$PY" -Bu tools/walk_release.py west package probe
```

查看 [漫游操作](viewer/guide3.md)、[碰撞检测](viewer/walk3.md)、[角色](viewer/players3.md)、[车流](viewer/traffic3.md)、[三维风动](viewer/WindCoupling.md)、[声景和风向](viewer/sound3.md)、[音效来源](score/library/Ambience/README.md)。程序在项目目录内打包，签名仅供本机使用。跨平台查看可以用 [分区 GLB](../17_Exports/London/index.html) 或 Blender。GLB 分区与地图的重建、核验命令在 [exchange](exchange/README.md)。外部导入的格式不完整保留 Blender 专有材质、动画和实验状态。


## 沿主院三维风场前进

在已有 UCL_011 网格与 [Field 分区](../17_Exports/London/Field/index.json) 的制作副本中运行下列命令。`PorticoB` 必须是一个新目录，整组实验用同一个目录。第一次编译含 CPU 自检。完整求解默认输出 721 个时次。若只运行二进制而不传参数，仅做单元测试。

```sh
"$PY" -B -c 'import climate.laboratory as lab; lab.build("pathlines")'
climate/checks/pathlines
climate/checks/pathlines climate climate/checks/PorticoB
"$PY" -Bu climate/wake_pack.py climate/checks/PorticoB
"$PY" -Bu climate/wake_geometry.py
"$PY" -Bu climate/wake_geometry.py --flow climate/checks/PorticoB
"$PY" -Bu climate/wake_study.py --write
"$PY" -Bu climate/wake_study.py
"$PY" -Bu climate/wake_blend.py --render
```

[风迹回放](wake/index.html)与[Blender 试验](climate/wake_blend.py)用同一份时序包。网页和 Blender 均能离线运行。重建时先写入临时文件，用 `--check` 可重开复核。确认后用 `--check --publish` 交付。数据含义、示踪点筛选与场景假设见[风迹说明](wake/README.md)。

## 门廊构件

[独立工程](../17_Exports/London/Workshop/Wilkins.blend)与西立面使用相同的程序化构件。这里是截取的构件集，明亮的中性天空便于辨识表面。侧面没有补造相邻的翼楼。主视图按可见顶点包络正投影，刻意包含顶灯、旗杆和前部字标。资源浏览器可按集合导入。

```sh
"$PY" -Bu tools/mason_shop.py 48 49 1899 44 --spp 3 --width 928 --suffix Bench
"$PY" -Bu tools/mason_shop.py --verify
```

第一条在 tests 目录出图。加 `--save` 会重新生成构件工程，第二条检查已有的发布件。

## 打开楼层

[剖面集](sections/index.html)用 9 个 GLB 的同一坐标系绑定 103 条原始漫游。重制前先运行上游的 GLB 导出与桌面客户端的场景打包。脚本只读取现有资料，不依赖 Blender 运行时。更换主文件时需同时更新 UCL_011、对应的路线和 9 个 GLB。

```sh
"$PY" -B sections/build.py
"$PY" -B sections/courses.py
"$PY" -B sections/build.py --check
"$PY" -B sections/courses.py --check
"$PY" -B sections/audit.py
"$PY" -B sections/audit.py --check
```

带 `--check` 的命令只复核文件。audit.py 还比较导出前后的相机位置、朝向和镜头参数。局部坐标、颜色和人视镜头的约定见[剖面说明](sections/README.md)。


## 三个听音位置

[试听室](acoustics/index.html)从 B13 的固定乐池状态开始，计算三组位置的声程与方向能量，再把同一乐谱的 14 个声部分别卷积。原始音乐与配套试听独立保存。数据边界、完整构建命令和校验方式见[声学记录](acoustics/README.md)。

## 八条原生 4K 镜头

先按「双校区实时漫游」生成本机程序、行走轨迹、环境音和西区数值网格。在 [score](score/README.md) 查看配乐重制步骤。[校园影片脚本](video/campus.py) 读取实际相机矩阵，逐帧绘制 3840 × 2160 的原生 Metal 场景。它与下节 Cycles 影片共用项目的三维模型，着色、灯光和运动模糊有所不同。程序会更新同名视频及其日志，请使用副本。

```sh
"$PY" -Bu video/campus.py walk turn orbit day bedford thornton east fields --light
"$PY" -Bu video/campus.py fields --phase verify
"$PY" -Bu observatory/film_data.py
"$PY" -Bu observatory/film_data.py --check
FF=$("$PY" -c 'import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())')
"$FF" -loglevel error -threads 1 -i "video/Weather in the Quad 4K.mp4" -frames:v 1 -vf scale=1584:-2 -q:v 3 -update 1 -y observatory/opening.jpg
```

- 前两条的影片名可任意选一个或多个。`--light` 在通过校验后释放本次生成的中间画面与声音，`--phase verify` 读回影片并更新接触印样。成片 24 fps，音频以 48 kHz 为时间基准。起止镜位、章节点、行程、图像、配乐和音频校验见各自的 `logs/film_*.json`。
- [天气影片](observatory/film.html)从 2026 年 6 月 14 日 04:24 UTC 开始，20:23 结束。片头和第三段每帧向前一分钟，中段每帧半分钟。三段共用连续的传热和风场状态。风场每帧前进 0.028 s。换算为模拟量时须保留两套时钟。[独立参考日](observatory/index.html)的日期、预演长度和边界条件不同。
- [时间码校验](observatory/timecode.json)串联母版、影片、[8 个测点 CSV](<video/Weather in the Quad 4K.csv>) 与路线 1981。[脚本](observatory/film_data.py)逐行核对短波分量之和、速度模、累计能量、时刻和测点坐标。页面标记是世界坐标的透视投影，不推断遮挡。预先算好的曲线可拖动到任一帧。改变风和温度边界请用 Field Lab 重新求解。
- 用 Finder 直接打开网页即可。个别浏览器禁止本地影片跳转时，可以在项目目录运行 `"$PY" tools/proof_server.py`，在本机浏览器打开打印的地址。这个可选的临时服务仅监听 127.0.0.1，支持字节范围请求，按 Control-C 停止。

## 两部 Cycles 影片

以下命令在制作副本中使用，按顺序执行。中间文件含逐帧 PNG 和 SHA-256 清单，需要额外磁盘空间。每个画面均从三维场景独立渲染，24 fps。`video/print.cpp` 负责调色、邻帧降噪与片名处理。已完成帧只有通过文件检查才会在续拍时略过。

### Before the Call

输出为立体声与 5.1 备选轨。若没有成品的两份 FLAC 母带，先运行[剧院声音合成](acoustics/mix/README.md)。两轨都从 FLAC 编码，解码复核每段首尾、声道和与母带之间的时间差。保留随谱原声版可指定 `--music-only`。

[独立工程](<../17_Exports/London/Workshop/Before the Call.blend>)与乐谱的 SHA-256 须匹配 [13 段分镜](logs/Before_the_Call.json)。每小节 72 帧。先做低分辨率抽样可加 `--sample --width 640 --spp 4`，并给 `--cut` 不同的名称。下列命令拍全片。片幅 1920 × 960，交付画框 1920 × 1080。

```sh
CYCLES_METAL_WORKING_SET_PERCENT=7 "$PY" -Bu video/pit_film.py --cut call --first 1 --last 1008 --width 1920 --spp 6 --light-paths 4 --threads 4 --kernels off --oidn metal
"$PY" -Bu video/before.py --cut call --threads 3
"$PY" -Bu tools/optic_report.py --film call --call tmp/cut/call --require-all --pixels
```

### After the Shower

[镜头表](reel.py)共 17 个镜头，时长 60 秒，音乐每拍 18 帧。每一段都带镜头首尾外的插值控制点，以免转场混进相邻镜头的运动模糊。原始画面 1920 × 816。保留调色前的素材，默认输出为 1920 × 1080。第一组使用保存的分阶段布景，后半组从发布母版装载。要在自己的新母版上重拍，可以改用新版本名字和新的 `--cut`，先通过 `tools/check_master.py` 带 `--index` 重建索引。新母版重拍不保证与前期布景逐像素相同。

```sh
"$PY" -Bu tools/expose.py StageA 1 --cut rain
"$PY" -Bu tools/expose.py StageB 2 3 6 8 --cut rain
"$PY" -Bu tools/expose.py StageE 4 --cut rain
"$PY" -Bu tools/expose.py StageE 5 7 9 --cut rain --mount --max-tex 1024 --kernels off --recycle-mb 6750 --batch 16
"$PY" -Bu tools/expose.py UCL_011 10 11 12 13 --cut rain --mount --indexed --compact --max-tex 1024 --kernels off --recycle-mb 6510 --batch 12 --fast-light --spp 6
"$PY" -Bu tools/expose.py UCL_011 14 15 16 --cut rain --mount --indexed --compact --max-tex 1024 --kernels off --recycle-mb 6510 --batch 12 --fast-light --spp 6
"$PY" -Bu tools/flight_list.py UCL_011
"$PY" -Bu tools/expose.py UCL_011 17 --cut rain --mount --indexed --max-tex 1024 --kernels off --recycle-mb 6510 --batch 16 --spp 5
"$PY" -Bu video/edition.py --threads 3 --speed fast --proof
"$PY" -Bu tools/optic_report.py --film rain --require-all --pixels
```

- 以上为推荐复拍设置。追溯原片须逐段看 `tmp/cut/rain/镜头号/negative.json` 及 `logs` 内正式日志，保留对应模型和采样设置。剪辑器在读取素材时复核每一帧摘要，再完整解码成片核对帧数和音轨长度。
- [逐帧镜头表](tools/optic_report.py)将原始图像摘要与相机位置、XYZ 欧拉角、移轴、焦距、焦平面和光圈对应。Blender 5.2 的 `render_write` 回调有时会返回批次起点的未更新场景姿态。早期日志原样保留。核对位置请用 CSV 中的镜头动画值。《开演之前》读取相机与镜头的动画曲线，《雨过之后》重算逐镜头已封存摘要的样本表。位置单位为米，角度为弧度，焦距为毫米。
- 原生静帧在 [相机卡](tools/press.py) 中选择。例 `"$PY" -Bu tools/press.py UCL_011 2080 2033 --tag MyEdition`。默认宽 3840 像素，高度由构图决定。每张保留镜位、屏幅和样本配置的 JSON。全片与印片收齐后运行 `"$PY" -Bu folio/publish.py`。未收齐时用 `--preview` 会另存预览目录页。


## Huntley Street 西光实验与 Malet Place 三段立面

[原点、制作和回读](fronts/README.md)按顺序使用 011 西区原有几何、道路铺装和[日照格网](climate/assets/surface.json)。先保留 011 作为电影、数值实验和地图的来源。另一编号的可编辑母版可以在同一全局坐标下叠加新立面。检查程序会在开始前比对原始母版、独立建筑与 GLB 的文件摘要，目标已存在则停止。

```sh
"$PY" -B fronts/archive.py school --check
node fronts/trial.cjs --check
"$PY" -B fronts/workshop.py school
"$PY" -B fronts/malet_survey.py --check
"$PY" -B fronts/archive.py ford --check
"$PY" -B fronts/workshop.py ford
"$PY" -B fronts/install.py UCL_011 UCL_012 school ford
"$PY" -B tools/check_master.py UCL_012
"$PY" -B audit_walk.py UCL_012
"$PY" -B tools/motioncheck.py UCL_012
"$PY" -B fronts/review.py UCL_012
```

若只保留源文件，先按 [74 Huntley Street](fronts/README.md) 与 [Malet Place](fronts/Malet.md) 的步骤构建独立工程和 GLB。上述命令中 UCL_012 是新目标，复现时将五行中的 UCL_012 一起换成未占用的编号。影集内街面独立研究的镜头采用各自的来源。影片、地图和全区风场继续读取原始 011 版本。

74 Huntley Street 独立建筑第二场景按 UTC 日照逐帧设定太阳方向。外部点的 16 层温度和 6 个读数取自 [example.csv](fronts/example.csv)。重做时在浏览器选第一个测点，重置 6 月 22 日情景并导出 CSV。定格和热流计算在浏览器本地完成，不向外部传输气象数据。回读时复核全部 6,336 个测量关键帧。灯功率采用摄影标度，数值以 CSV 为准。


## 统一内存与可重复性

8 GB M2 上分时运行 Blender 渲染、原生风场和预览程序。拍摄时的内存策略局限在各自的命令进程。相同条件下，换用不同版本的 Blender、降噪器或显卡可能带来细小的像素差异。

《开演之前》最初 136 帧以 CPU 降噪。用相同的底片分辨率、光路、种子、采样数和场景对第 135、136 帧做[两帧对照](logs/pDen2.json)。Metal 降噪并缩短队列时，结构相似性分别为 0.999642、0.999640，8 位 RGB 的平均方根差为 0.189、0.190 级。第 137 帧起采用后者。一次拍摄耗时随后台占用变化，不能从两帧推算整片提速倍数。

只在 Blender 5.2 的小型剧院工程采用上面的 7% 配置。该变量影响 [Metal 队列](https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/device/metal/queue.mm)与[光线路径状态](https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/integrator/path_trace_work_gpu.cpp)分配，对应用程序总内存没有硬上限。大型街景应保留场景本身、纹理、像素缓冲和求交结构所需空间。在其他机器上可取消该前缀，使用默认配置。若需重新测定，先编译 [metal_memory.mm](tools/metal_memory.mm)，不会改动系统设置。整张图版或镜头完成后退出进程以释放全部设备资源。


## Gordon Square、三条步行路线与分版导出

从 `20_London` 工作目录运行。先完成 011 的 west 场景、east 场景、演员库、气候计算动态库和 012 的步行检查。影片、声音定位、旧版地图和原始数值实验仍使用各自的固定版本。独立的 [Gordon Square 研究](fronts/Gordon.md) 包含街面起算点、影像残差与地坪切割说明。首次制作 GLB 时先运行 `"$PY" -B fronts/archive.py quoin`，之后用 `--check` 逐字节复核。独立 Blender 工程的生成依赖上述 GLB 记录和 011 周边切片。

以下第一组命令检查原有的交通、移动角色和步行表面。三条街的平面中心线和目光方向互相独立，整体以弧长计时。原有数据不含新街面局部构件，装配完需用保存的工程再检查。

```sh
mkdir -p tests
xcrun clang++ -std=c++17 -O3 fronts/curb_probe.cpp -o tests/curb_probe
"$PY" -B fronts/promenade.py
"$PY" -B fronts/coatings.py
```

下一组以 013 为例。如果已有同名主文件，装配器会主动退出。复现时请换一个未占用的三位编号，或在新解压的工作目录里重建。只做复核时跳过 install。

```sh
NEW=UCL_013
"$PY" -Bu fronts/install.py UCL_012 "$NEW" quoin
"$PY" -Bu tools/check_master.py "$NEW"
"$PY" -Bu audit_walk.py "$NEW"
"$PY" -Bu tools/motioncheck.py "$NEW"
"$PY" -Bu fronts/review.py "$NEW"
"$PY" -B viewer/guide3_tests.py "logs/$NEW.json" east/logs/UCL_East_002.json
```

重建漫游版时，新增的西区文件和气候数据在 `viewer/build/$NEW`，分别存放于 `bloomsbury` 和 `Climate`。原有东校区与采样声音库共用。街面玻璃、金属、石材、抹灰、砖、木材等分类在 [coatings.py](fronts/coatings.py)。材料类别只用于热学近似。对比用的旧排屋集合不进入热学格网。

```sh
"$PY" -Bu tools/walk_release.py west scene walk light cast climate test --west "$NEW" --bank viewer/build/bloomsbury/players3.ucl
"$PY" -B tools/staging.py "$NEW"
"$PY" -B fronts/promenade.py --master "$NEW" --walk "viewer/build/$NEW/bloomsbury/walk3.ucl"
xcrun clang++ -std=c++17 -O3 -ffast-math -fobjc-arc -framework Foundation viewer/stride_check.mm -o tests/StrideCheck
tests/StrideCheck "viewer/build/$NEW/bloomsbury" viewer/build/east
```

应用组装会先核对来源、导览、行走、墙面与格网摘要，再对两个校区分别试运行。打包程序将成功验证的副本安装到 Explore。要并存之前的本地签名版，请先单独存放一份。关闭运行中的应用并重新打开才会切换到新版本。

```sh
"$PY" -Bu tools/walk_release.py west package probe --west "$NEW"
```

### 电影交付检查

在影片完成调色且音乐已混入后，以下命令按显示顺序检查输出文件的时间戳、分辨率、色彩标记和帧数，并从成片实际画面输出接触印样。自编镜头表使用清单对应的底片。若渲染时选择了别的 `--cut` 文件夹，按实际路径更改。

```sh
"$PY" -B tools/optic_report.py --film call --call "$PWD/tmp/cut/dress" --pixels --require-all
"$PY" -B video/edition_checks.py call
"$PY" -B tools/optic_report.py --film rain --rain rain --pixels --require-all
"$PY" -B video/edition_checks.py rain
```


## Walking In

打开 [楼内路线](fronts/WalkingIn.md) 可查看公开资料、拟合部分与固定机位。[014 检查结果](fronts/UCL_014.md)以已经保存并重新打开的工程为准。完整路径与原始影像分别存放。下面在新的工作副本中、从 20_London 目录执行。PY 指向上文配置的 Python。已有发布版时跳过相应的建模和安装命令。

### 014 工程与实时漫游

前面各版的 013 主工程及其记录为输入。用四个模块分别装配 IOE、Ramsay、25 Gordon Street 门厅和楼梯。碰撞步骤同时导出脚底记录。小型工程直接从通过检查的主工程中抽取三个地点。

```sh
NEW=UCL_014
"$PY" -Bu fronts/install.py UCL_013 "$NEW" ioe14 ramsay14 maths14 landings14
"$PY" -Bu tools/check_master.py "$NEW"
"$PY" -Bu audit_walk.py "$NEW"
"$PY" -Bu tools/motioncheck.py "$NEW"
"$PY" -Bu fronts/review.py "$NEW"
"$PY" -Bu tools/inside14.py
"$PY" -Bu tools/inside14.py --check
```

下一组需要已生成的东校区、声音库、动画库及原生编译环境。街区版本各自保存几何、地图与气候网格。接触光、空间光和反射文件由 light 步骤生成。它们与独立的风、短波和温度网格有不同用途。cast 输出人物、车辆、自行车。只需重建车辆和自行车时，可用单独的 traffic 步骤。打包前检查文件长度和摘要。

```sh
"$PY" -Bu tools/walk_release.py west scene walk light cast climate test --west "$NEW" --bank viewer/build/bloomsbury/players3.ucl
"$PY" -Bu tools/staging.py "$NEW"
"$PY" -Bu viewer/journeys.py "$NEW"
"$PY" -Bu viewer/journeys.py "$NEW" --checked
"$PY" -Bu tools/walk_cameras.py --sheet-px 3840
"$PY" -Bu tools/bundle.py london --edition "$NEW" --journeys --build --test --tag Install37
"$PY" -Bu tools/bundle.py london --edition "$NEW" --journeys --check --tag Review37
```

应用的组装命令会切换工作副本内的已安装版。已安装时可只运行最后一行和[按键回放](viewer/Playback.md#复现)。各个测试在本机后台运行。主校区 351 条单段步道之外，联程文件提供主校区 25 条和东区 8 条连续路线。

### 同机位对比与三章短片

对比使用 014 的摄像机记录，指向 013 和 014 各自的动态地图。部分旧镜位在旧模型里紧挨墙或穿过旧结构。两版图像是同一渲染器给出的 3D 模型视图。现场照片见导览中的来源链接。

```sh
"$PY" -Bu fronts/views14.py Release 2300 2301 2302 2303 2304 2305 2308 2320 2322 2324 2325 2326 2327 2328 2342 2344 2347 2360 2363 2366 2367 --builtin --width 3840 --samples 7 --out proofs/WalkingIn
"$PY" -Bu fronts/views14.py Release 2300 2308 2301 2303 2325 2324 2326 2327 2344 2347 2363 2367 --old --builtin --width 3840 --samples 7 --out proofs/WalkingIn/Compare
"$PY" -Bu fronts/compare14.py
"$PY" -Bu score/landings.py --play
"$PY" -Bu video/arrival.py --scout
"$PY" -Bu viewer/assembly.py --camera
"$PY" -Bu video/verify_visibility.py 640
"$PY" -Bu video/verify_visibility.py 3840
"$PY" -Bu video/arrival.py --camera --width 3840
"$PY" -Bu tools/cuts14.py
"$PY" -Bu tools/cuts14.py --check
```

[运镜](video/blocking14.py)采样原步道，或从主工程中的固定机位出发移动摄影机。成片用 24 帧/秒，每章 20 秒。声场和脚步根据镜头位置计算。分章制作可在带 --camera 的出片命令后加 --chapter 1、2 或 3，最后去掉 --chapter 再执行一次以完成混音、字幕、封装和回读。画面生成和所有检查均可离线完成。可停用可选的遮挡加速，省略 --camera 及它之前的两条可见性检查，三个章节都使用原始出片路径。改动相机后需重新生成选片及可见性检查。摄像机副本与成片分开重建，脚本不会重写校园母版。

[轻量工程](tools/inside14.py)和[剪辑工程](tools/cuts14.py)分别保存连续步行与三章剪辑。只想在 Blender 中试曝光，输入下面的命令。物理光照、窗外和调色与 Metal 版本有差别。输出文件可另存到新目录。

```sh
"$PY" -Bu tools/exposure14.py 2300 2325 2363 --metal --width 736 --spp 5 --out tests/Cy14
```

