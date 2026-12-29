# 016 影片重建与复核

<!-- studies -->
**近看成片**　[晚场看片页](video/Campus/Evening.html)能在有原始 PNG 的镜头上按帧检查。带片名与地名的版本、完整的无字母版、浏览器对照图各有尺寸。协作时请一并标出所用文件名与片内时刻。

[Study017](Study017.md)记录后续室内取景。[制作清单](tests/Production16/Batches.json)可按名字查命令。学生中心、边沁厅和剧院的新版摄影分别记录在 [Roll2](logs/Halls16/Tracks/Roll2.json)、[Roll4](logs/Halls16/Tracks/Roll4.json) 和 [Roll7](logs/Halls16/Tracks/Roll7.json)。
<!-- /studies -->

在本机重新出片，先看下表和第一节。已有工程想续渲《一张票》，直接看第五节。只需要分享成片，可以打开 [《课间》双比例发布包](<video/Campus/UCL Film Kit.zip>) 或 [《开场前》发布包](<video/Campus/Before the Curtain.zip>)。这些文件都在本地，制作流程不登录社交账号。

| 片名 | 剪辑 | 母版 | 社交版 | 本次记录的状态 |
|---|---|---|---|---|
| 《课间》Between Lectures | 4 分 48 秒，12 章，84 镜，6,912 帧 | [3840 × 2160](<video/Between Lectures 4K.mp4>) | [1920 × 1080](<video/Campus/UCL Between Lectures.mp4>) | 已出片，见 [母版记录](logs/Halls16/film_lectures.json) 和 [社交版回读](logs/Halls16/LecturePost15.json) |
| 《课间》竖屏篇 | 96 秒，8 段，40 镜，2,304 帧 | [2160 × 3840](<video/Between Lectures Tall 4K.mp4>) | [1080 × 1920](<video/Campus/UCL Between Lectures Tall.mp4>) | 已出片，见 [母版记录](logs/Halls16/TallMaster16.json) 和 [社交版回读](logs/Halls16/TallFeature15.json) |
| 《开场前》Before the Curtain | 48 秒，18 镜，1,152 帧 | [3840 × 1608](<video/Before the Curtain 4K.mp4>) | [1920 × 804](<video/Campus/Before the Curtain.mp4>) | 已出片，见 [母版记录](logs/Halls16/Overtones/Print16.json) 和 [社交版回读](logs/Halls16/Overtones/Post16.json) |
| C8《一张票》 | 24 秒，8 镜，576 帧 | [2048 × 858 无字版](video/C8.mp4) | [1920 × 804 有声分享版](video/Campus/C8/一张票.mp4) | [发布包](video/Campus/C8/C8.zip) · [逐帧比较](logs/Halls16/C8/Contact.json) · [配乐](logs/Halls16/C8/Music.json) · [三处精修版制作说明](Filming017.md) |

全片按 24 帧/秒制作。48 kHz 立体声每帧画面对应 2,000 个左右声道采样对。前三项从 Blender 模型导出场景，用原生 Metal 程序离线逐帧绘制，每帧在快门时间内取 8 个机位样本。C8 用 Blender Cycles 在 Metal 上计算每帧，先存 16 位 RGB PNG，再调色和编码。先按正常速度看切点和运动，再按 100% 像素对照构图，两种流程的采样数不能直接用来比较画质。这里的 4K 宽银幕指宽 3,840 像素，C8 保留 2,048 像素原生宽度。

## 一　选择入口

在完整项目的独立工作副本中操作，保留 `PROJECT_UCL` 和相邻的目录结构。下列命令适用 macOS 的 zsh。每个代码块沿用同一终端的环境，逐行执行，遇错先停。8 GB 机器一次只跑一个重任务。

```sh
cd PROJECT_UCL/20_London
PY=../../.venv/bin/python
export UCL_HALLS16=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$PY" -V
df -h .
```

[版本选择器](video/venue_plan16.py) 在载入模块时读取 `UCL_HALLS16`。即使文件名以 `15.py` 结尾也要保留这个变量，重开终端后重新设置。下文的影片日志位于 `logs/Halls16/`，制作缓存位于 `tmp/films/` 下的 `Lectures16`、`Intermezzo16`、`Overtones16`、`C8`。Blender 剪辑工程放在 [Workshop](../17_Exports/London/Workshop/)。

**已有本机数据。** 先保留原始工程、日志、配乐、可执行文件、源帧和分卷的对应关系。只做回读时选用各节的 `--check` 和末尾的汇总检查，不要从生成命令开始。检查也可能重写临时文件、测量安全距离、解码影片或打开场景。缺少上游材料时，先补相应环节。若只剩 MP4 和日志，可以核对文件 SHA-256、尺寸或时长，但无法据此重建当时的未压缩对照帧。下例只读，逐个核对已完成的六个视频。它会顺序读完每个文件，渲染期间可暂缓。

```sh
"$PY" -B - <<'PY'
import hashlib, json, pathlib
for name in ("film_lectures", "LecturePost15", "TallMaster16", "TallFeature15",
             "Overtones/Print16", "Overtones/Post16"):
    r = json.loads((pathlib.Path("logs/Halls16") / (name + ".json")).read_text())
    with open(r["file"], "rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != r["sha256"]:
        raise SystemExit("文件与记录不符 " + r["file"])
    print("OK", r["file"])
PY
```

**从源重建。** 从完整的源工程开始，使用空的制作缓存，保留输入资源和历史测量记录。原机为 Apple M2、8 GB、arm64 Python 3.13.3、bpy 5.2.5。先读 [校园母版与漫游构建指南](Building016.md) 和 [Python 依赖](requirements-apple.txt)。原生绘制和 Cycles 正式渲染需要可用的 Metal 设备与图形会话。检查 Xcode 命令行工具、项目字体 `data/type`、[原声采样](score/library/VSCO/README.md)、[校园环境声](score/library/Ambience/README.md) 及 `imageio_ffmpeg` 使用的 FFmpeg。各步骤会用到 libass 字幕、libx264、VideoToolbox、AAC、zscale 或 prores_ks。GLB 校验需要 Node 和 gltf-validator，本地网页回放另需 Playwright 和 Chrome。

保留 [西区母版](../10_Master_Scenes/UCL_016.blend)、[东区母版](../10_Master_Scenes/UCL_East_002.blend) 和各自同版清单。若它们尚未生成，先按构建指南恢复上游数据，包括 GIS、人物库、旧版清单和气候输入。复核工具载入模块时还会读取 `logs/UCL_015.json`，请一并保留。只重拍电影无需重装漫游应用。原生影片需指南第四、五节的场景、光照、步道、演员、声音库和两套程序。已有这些输出时跳过本段。

```sh
mkdir -p viewer/build tmp/films tmp/sets logs/Halls16 tests/Forum16 tests/C8 proofs/Halls/C8 video/Campus ../17_Exports/London/Workshop
"$PY" -Bu tools/walk_release.py east scene walk light --east UCL_East_002
"$PY" -Bu climate/laboratory.py build --targets raster,walls
"$PY" -Bu score/walk_banks.py
"$PY" -Bu score/walk_banks.py --check
"$PY" -Bu tools/walk_release.py west scene walk light cast --west UCL_016
"$PY" -Bu viewer/assembly.py --venues
"$PY" -Bu viewer/assembly.py --venues --camera
```

确认 `viewer/build/UCL_016/bloomsbury` 与 `viewer/build/east` 中的 `inside.json` 和场景数据匹配各自母版。两校区共用 `viewer/build/Soundwalk.ucl`。第二次编译需要第一次生成的 `london016.metal`。换机器、路径、编译器或重新保存 Blender 工程后，摘要或临时符号链接可能失效。重新建立相机和后续记录，保留旧记录供比对。不要手改摘要让检查通过。

## 二　《课间》横版与三个独立章节

### 先定相机，再选绘制程序

[镜头表](logs/Halls16/LectureCameras15.json) 连接双校区模型、逐帧机位、镜长和地名。完整安全检查覆盖 55,296 个快门样本。两个程序分别为完整绘制的 `London016` 和针对机位裁剪绘制列表的 `LondonCamera016`。先用宽 640 的五处取样及宽 3840 的中点比较每镜。某镜任一测试像素的最大通道差超过 1 个 8 位色阶，就全镜用完整程序。`--compact` 保留正式质检需要的对照帧和索引。

```sh
"$PY" -Bu video/lecture_cameras15.py
"$PY" -Bu video/lecture_cameras15.py --check
"$PY" -Bu video/lecture_scout15.py --width 640 --compact
"$PY" -Bu video/lecture_scout15.py --width 3840 --compact
"$PY" -Bu video/lecture_scout15.py --choose
```

只想先看构图，可在相机通过后执行 `"$PY" -Bu video/lecture_scout15.py --quick --width 640`。快速单次采样不能替代上面的两档比较。正式流程不加 `--partial`。

### 配乐、环境声、画面和字幕

[Concertino 编曲说明](score/Concertino.md) 解释音轨、乐谱和分段混音。`--play` 写出音符、MIDI、演奏记录、WAV 与试听文件。这里 `--check` 单独验证乐谱和 MIDI。环境声随机位渲染，镜头接缝保留前后余量，最后与音乐合为 `Lectures16/mix.wav`，共 13,824,000 个采样对。

```sh
"$PY" -Bu score/concerto15.py --play
"$PY" -Bu score/concerto15.py --check
"$PY" -Bu video/lecture_ambience15.py --field
"$PY" -Bu video/lecture_ambience15.py
"$PY" -Bu video/film16.py --fresh --match
"$PY" -Bu video/film16.py --check
"$PY" -Bu video/film16.py --post
"$PY" -Bu video/film16.py --post --check
```

[正式印制入口](video/film16.py) 的 `--fresh` 禁用跨版借用，`--match` 使用逐镜比较的结果。本机记录中 12 章全部重印，完整程序绘制 1,548 帧，机位程序绘制 5,364 帧。相同设置的本版分卷仍可续用。试一章加 `--part 9`，完成各章后去掉 `--part` 再执行一次整片命令，才能拼接、混音并输出索引。`--draft` 为 960 × 540 样片，`--clean` 另出无字版。`--software` 只更换编码器，绘制仍需 Metal。

请保留 `Lectures16/print/3840/<章号>/` 的 `picture.json`、`jobs.json`、`cards.ass` 和 `part3840.mp4`。片内只显示精选地名。[排字程序](video/lecture_type15.py) 在正式合片时另写 55 条地名的 [英文](video/Campus/Locations.srt)、[中文](video/Campus/沿途地点.srt)、[双语](video/Campus/UCL.srt) 外挂字幕和 84 镜的 [镜头表](video/Campus/Shots.csv)。三种字幕共用横版时间轴，按需选一份。竖版和独立章节有各自的切点。

### 复查画质与剪辑

```sh
"$PY" -Bu video/chapter16.py
"$PY" -Bu video/control16.py
"$PY" -Bu video/control16.py --check
"$PY" -Bu video/focus16.py --proxy
"$PY" -Bu video/focus16.py
"$PY" -Bu video/focus16.py --check
```

按接触表检查每镜首、中、尾的遮挡、亮度和切点。[压缩检查](logs/Halls16/Control16.json) 在 28 个位置比较同样调色和排字后的未压缩画面与母版解码结果。本机 `inspect` 为空。[清晰度对照](logs/Halls16/InFocus16.json) 另选 16 处比较样片、4K 和社交版的局部。初次制作要先用 `--proxy` 生成同机位的低分辨率画面。确认窗框、栏杆和小字时按原像素查看，避免播放器缩放干扰。

```sh
"$PY" -Bu tools/lecture_rig15.py --audit
"$PY" -Bu tools/lecture_rig15.py
"$PY" -Bu tools/lecture_rig15.py --check
for chapter in 2 9 12
do
  "$PY" -Bu video/encore16.py "$chapter" || break
  "$PY" -Bu video/encore16.py "$chapter" --check || break
done
```

[Between Lectures Encore Edit.blend](<../17_Exports/London/Workshop/Between Lectures Encore Edit.blend>) 保存 84 镜的机位、时间线和混音。在对应的 `UCL_016` 或 `UCL_East_002` 母版副本中切到 Scripting，打开 [lecture_drop16.py](tools/lecture_drop16.py)。副本文件名需保留校区编号。修改脚本开头的 `SHOT` 或 `CHAPTER`，另一个设为 0。例如在西区设置 `CHAPTER = 9`，点击 Run Script 导入 Student Centre 的相机，再将工程另存。单改 Blender 内导入的相机不会回写原生渲染轨迹。

[Encore](video/encore16.py) 分别输出第 2 章 [Main Quad](<video/Campus/Main Quad 4K.mp4>)、第 9 章 [Student Centre](<video/Campus/Student Centre 4K.mp4>) 和第 12 章 [The orchestra pit](<video/Campus/The orchestra pit 4K.mp4>)。各 24 秒、576 帧，直接复制 H.264 画面流，按对应的 1,152,000 个 PCM 采样对重做音轨。分卷缺失时可从已核对的整片取画面，仍需该章 `picture.json` 和完整 `mix.wav`。

## 三　《课间》竖版与双比例发布包

竖版从横版三维轨迹选择运动区间，调整焦距、朝向和取景，再按 9∶16 渲染。先备好第二节的横版相机记录及负片目录。新剪辑有独立的 [40 镜机位表](logs/Halls16/TallCameras15.json)、18,432 个快门样本和 [Intermezzo 配乐](score/Intermezzo.md)。每段 12 秒、288 帧，整片 4,608,000 个音频采样对。

```sh
"$PY" -Bu video/short_lenses15.py
"$PY" -Bu video/short_lenses15.py --check
"$PY" -Bu video/short_test15.py
"$PY" -Bu score/intermezzo15.py --play
"$PY" -Bu score/intermezzo15.py --check
"$PY" -Bu video/intermezzo15.py --audio
"$PY" -Bu video/intermezzo15.py --uhd --match
"$PY" -Bu video/intermezzo15.py --uhd --check
"$PY" -Bu video/portrait_review16.py
"$PY" -Bu video/portrait_review16.py --final
"$PY" -Bu video/portrait_review16.py --final --check
"$PY" -Bu video/intermezzo15.py --post
"$PY" -Bu video/intermezzo15.py --post --check
```

[竖版程序比较](video/short_test15.py) 以长边 640、1920 和 3840 做 280 次对照。`--audio` 包含竖版声场生成。可用 `video/intermezzo15.py --draft` 看 540 × 960 样片，或在 `--uhd --match` 后加 `--verse 1` 只印第一段。去掉 `--verse` 才会合片。保留 8 卷和每卷的 `proof.json`。第一次 `portrait_review16.py` 从分卷取样，`--final` 依照相同帧号比对合片，`--final --check` 复核 [120 帧检查记录](logs/Halls16/VerticalCuts16.json)。社交版将竖版母版缩至 1080 × 1920，音频从原始混音另行编码。

两种比例的母版和社交版都准备好后，再生成封面、静帧、地名索引、文案和压缩包。保留项目原有的本地网页、样式和脚本。

```sh
for job in lecture_gallery15 tall_gallery15 lecture_frames15 lecture_places15 lecture_copy15 lecture_package15
do
  "$PY" -Bu "video/$job.py" || break
  "$PY" -Bu "video/$job.py" --check || break
done
```

[发布包清单](logs/Halls16/LectureKit15.json) 应有 16 项，含两个社交版 MP4、三张横版和两张竖版封面、两首 M4A、[发布说明](video/Campus/发布说明.txt)、[发布文案](video/Campus/发布文案.txt)、[沿途地点](video/Campus/沿途地点.md)、三套横版字幕和镜头表。网页用的 30 张 4K 静帧、章节短片和可编辑工程另存。

本地网页素材齐全后，运行两组浏览器回放和影片汇总检查。两项网页检查各用六个窗口尺寸。`--quick` 只做抽查。汇总还会核对剪辑工程、相机负片、音频、封面、Encore 三章及各版比较记录，单独的社交包不含全部复核材料。

```sh
node tools/check_lecture.cjs --venues
node tools/check_focus.cjs
"$PY" -Bu tools/accept16.py film
```

## 四　《开场前》三厅短片

### 三厅工程、机位和宽银幕构图

[Three Halls.blend](<../17_Exports/London/Workshop/Three Halls.blend>) 提供 Student Centre、Jeremy Bentham Room、Bloomsbury Theatre 三个独立场景。`inside16.py` 从 016 校园抽取三厅，初始化还会读取 `logs/UCL_014.json`。`whole16.py` 导出 [三厅 GLB](<../17_Exports/London/Workshop/Three Halls/>) 供声学运算。保留 [工程清单](logs/Inside16.json) 与 [GLB 清单](logs/Whole16.json)。已有同版工程时仅复核。

```sh
"$PY" -Bu tools/inside16.py
"$PY" -Bu tools/inside16.py --check
"$PY" -Bu tools/whole16.py
"$PY" -Bu tools/whole16.py --check
"$PY" -Bu video/overtones16.py --plan --audit
"$PY" -Bu video/overtones16.py --scout
"$PY" -Bu video/overtones16.py --qualify
"$PY" -Bu video/overtones16.py --plates
```

[新机位](video/overtones16.py) 会读取第二节的 `LectureCameras15.json` 来确认模型一致和机位不重复。18 镜均在西区，快门参数 0.295，安全检查 9,216 次。`--scout` 看构图，`--qualify` 比较宽 640 与 3840 的绘制程序，`--plates` 检查宽银幕画幅。[出片程序](video/overture16.py) 在 16∶9 原生画面上逐镜调整竖向裁切，叠加片名、场地名和配乐署名，组成两卷各 576 帧、画幅约 2.39∶1 的影片。成片可按四个章节定位，Student Centre 从 0 秒起，Jeremy Bentham Room 从 15.75 秒起，Bloomsbury Theatre 从 30.75 秒起，乐池从 36.75 秒起。保留 `Overtones16/compare3840` 供封面使用。

### 配乐、反射声与分轨

```sh
"$PY" -Bu score/overtones16.py --play
"$PY" -Bu score/overtones16.py --play --check
"$PY" -Bu acoustics/venues16.py
"$PY" -Bu acoustics/venues16.py --check
"$PY" -Bu acoustics/ears16.py
"$PY" -Bu acoustics/ears16.py --check
"$PY" -Bu video/overture_sound16.py --field
"$PY" -Bu video/overture_sound16.py --field --check
"$PY" -Bu video/overture_sound16.py
"$PY" -Bu video/overture_sound16.py --check
"$PY" -Bu video/overture_stems16.py
"$PY" -Bu video/overture_stems16.py --check
```

[Overtones](score/overtones16.py) 按 18 镜时间表编曲。[声学程序](acoustics/venues16.py) 编译本地 C++ 程序，从三厅网格计算 6 个听音点、73,728 条射线的反射响应。它是按模型估算的室内声学效果，缺少实地测量校准。`ears16.py` 保留一段干声和六个位置的对照试听。另按每镜取校园环境声，合成 `Overtones mix.wav`。[分轨](logs/Halls16/Overtones/Stems16.json) 为 `01 Music.wav`、`02 Reflections.wav`、`03 Campus.wav`，24 位 PCM，三轨相加应逐采样等于 2,304,000 个采样对的总混。

### 母版、社交版、工程与发布包

```sh
"$PY" -Bu video/overtones16.py --print
"$PY" -Bu video/overtones16.py --print --check
"$PY" -Bu video/overtones16.py --publish
"$PY" -Bu video/overtones16.py --publish --check
"$PY" -Bu tools/scope16.py --optics
"$PY" -Bu tools/scope16.py
"$PY" -Bu tools/scope16.py --check
"$PY" -Bu video/curtain16.py
"$PY" -Bu video/curtain16.py --check
"$PY" -Bu tools/accept16.py overture_sound
"$PY" -Bu tools/accept16.py camera_edit
"$PY" -Bu tools/accept16.py curtain
```

这里 `--publish` 仅在本机缩放画面并用 PCM 重新配音。`--check` 要与对应的 `--print` 或 `--publish` 联用。[Before the Curtain Edit.blend](<../17_Exports/London/Workshop/Before the Curtain Edit.blend>) 将三厅和剪辑放进四个场景，便于查看机位与音轨。[发布包记录](logs/Halls16/Overtones/Book16.json) 应包含社交版 MP4、封面、`开场前.txt` 和 `Overtones.m4a`。做包前七份声场试听和原始封面帧都要保留。`curtain` 汇总检查也会读回分轨和剪辑工程。

## 五　C8《一张票》逐帧制作

**这部分是复现和续渲步骤。** [制作批次](tests/Production16/Batches.json) 列的是任务名称、命令与调度参数。条目里的 `true` 不代表渲染、人工审片或导出已通过。正式结果以每帧旁的 JSON、对应影片的回读记录和实际文件为准。本节单列的复核记录位于 `logs/Halls16/C8/`。

| 镜号 | 场景文件 | 内容 | 在全片中的帧号 |
|---|---|---|---|
| 1–3 | [Student Centre](<../17_Exports/London/Workshop/C8/Student Centre.blend>) | Gordon Street、木阶、票根 | 1–216 |
| 4–5 | [Jeremy Bentham Room](<../17_Exports/London/Workshop/C8/Jeremy Bentham Room.blend>) | 侧廊的两重拱口、桌面 | 217–360 |
| 6–8 | [Bloomsbury Theatre](<../17_Exports/London/Workshop/C8/Bloomsbury Theatre.blend>) | 售票窗、乐池边回望、池座 C8 | 361–576 |

[剪辑工程](<../17_Exports/London/Workshop/C8 Edit.blend>) 便于查看八镜的节奏、动画与声音。正式渲染器直接打开表中的三份场景文件，按每镜的局部帧号 1–72 计算。改单一剪辑工程不会自动改变这些输入。

### 已有本机工程时

检查 [Location1](logs/Halls16/C8/Location1.json)、[Location2](logs/Halls16/C8/Location2.json)、[Location3](logs/Halls16/C8/Location3.json) 的 `sha256` 与场景文件对应，并确认 [日照记录](logs/Halls16/C8/Daybreak.json) 与 Location1 匹配。已有阳光版 Student Centre 时**跳过下一个小节的重建命令**。在串行渲染进程空闲时，可运行以下复核。若只想接着渲，直接进入“正式出帧”。

```sh
"$PY" -Bu tools/seats16.py 1 2 3 --check
"$PY" -Bu tools/daybreak16.py --check
"$PY" -Bu score/counterfoil16.py --play --check
"$PY" -Bu tools/splice16.py --check
```

### 从三厅源工程重新搭建

先按第四节生成 `Three Halls.blend` 与 `logs/Inside16.json`。保留 `fronts` 中的 [Student Centre](fronts/student16_refs.json)、[Jeremy Bentham Room](fronts/bentham16_references.json)、[剧场](fronts/theatre16_views.json) 照片索引和 [拱廊](fronts/bentham16_arc.json)、[楼座](fronts/theatre16_arc.json) 参数。参数依据公开资料拟合，不能当作实测尺寸。若有原始照片和图纸，可另用 `tools/arcadeprofile16.py --check` 与 `tools/chamber_profile16.py tests/Before15/circle16.pdf --check` 复算。原始研究材料的来源和限制见 [照片索引](research/Sources16.md)。

以下命令仅在新的工作副本执行。`rays16` 解算相机，`return16` 和 `court16` 从校园提取窗外环境，`finder16` 建取景工程，`cases16` 拆成三份局部工程。`letterpress16` 绘制票面和压印蒙版。`chamber_photo16` 校准观众席视点，`house16` 生成 [Horseshoe](../17_Exports/London/Workshop/Horseshoe.blend)，`seats16` 在三个场地布置道具和运动机位。

```sh
"$PY" -Bu fronts/rays16.py
"$PY" -Bu fronts/rays16.py --check
for job in return16 finder16 court16
do
  "$PY" -Bu "tools/$job.py" || break
  "$PY" -Bu "tools/$job.py" --check || break
done
"$PY" -Bu tools/cases16.py 1 2 3
"$PY" -Bu tools/cases16.py 1 2 3 --check
for job in letterpress16 chamber_photo16 house16
do
  "$PY" -Bu "tools/$job.py" || break
  "$PY" -Bu "tools/$job.py" --check || break
done
"$PY" -Bu tools/seats16.py 1 2 3
"$PY" -Bu tools/boulevard16.py
"$PY" -Bu tools/daymark16.py
"$PY" -Bu tools/daymark16.py --check
```

此时 Location1 仍为阴天版。`boulevard16` 提取庭园和周围遮挡，`daymark16` 筛选日照时间。先渲前三镜各两张阴天对照，再用 `--stash` 将场景、记录及这六张图和各自的 JSON 存进 `tests/C8/Window/Overcast`。该目录已有不同摘要时会停下，保留历史副本，在空白的独立副本重新生成。`daybreak16` 仅把 Location1 切换为年内第 172 天 11:52 UTC 的光照设定。

```sh
for shot in 1 2 3
do
  "$PY" -Bu tools/c8render16.py "$shot" --metal --mode pilot --width 2048 --spp 10 --bounce 6 --threads 3 --frames 36 37 || break
done
"$PY" -Bu tools/daybreak16.py --stash
"$PY" -Bu tools/daybreak16.py
"$PY" -Bu tools/daybreak16.py --check
"$PY" -Bu tools/seats16.py 1 2 3 --check
"$PY" -Bu score/counterfoil16.py --play
"$PY" -Bu score/counterfoil16.py --play --check
"$PY" -Bu tools/splice16.py
"$PY" -Bu tools/splice16.py --check
```

[Counterfoil](score/counterfoil16.py) 是 24 秒的独立配乐，按每镜 3 秒放置八个起点，共 1,152,000 个采样对。[剪辑脚本](tools/splice16.py) 读取最新的三个场景和配乐。本机工程复开记录有 17,488 个对象、70 张打包图像和 5,184 次视线检查。任何场景或配乐更改后，重新生成剪辑并复核与各源文件的关联。

### 正式出帧

[渲染程序](tools/c8render16.py) 使用 Cycles、Metal、每像素 16 个采样、6 次反弹、3 线程和 OpenImageDenoise。同一镜内的所有帧共用种子 `19 + 镜号`。渲染程序逐帧检查磁盘余量，要求空闲空间大于 3.7 GB，另需为持续写入的序列和最终影片留足容量。`qCombined16` 依次包含 `qC8Sample16` 的 36、37 两帧，`qMovie16` 的八镜全帧，再到 `qMovieCheck16` 的全帧复核。下面的函数对应这三组命令，每镜单起一个 Python 进程释放场景内存。

```sh
render_c8_sequence() {
  for shot in 1 2 3 4 5 6 7 8
  do
    "$PY" -Bu tools/c8render16.py "$shot" --metal --mode print --width 2048 --spp 16 --bounce 6 --threads 3 "$@" || return 1
  done
}
render_c8_sequence --frames 36 37
render_c8_sequence
render_c8_sequence --check
```

`print` 下的两帧抽样与正式参数相同，可直接续用。`pilot` 的 10 采样试画保存在另一目录。正式序列从 `tmp/films/C8/cycles/print/01/F001.png` 到 `08/F072.png`。每张图旁保存同名 JSON，包含镜号、局部帧号、场景与渲染器摘要、参数和图像摘要。程序会跳过有效帧。中断后确认原进程已停止，重新定义函数，执行 `render_c8_sequence` 和 `render_c8_sequence --check`。只补第 4 镜可单跑 `"$PY" -Bu tools/c8render16.py 4 --metal --mode print --width 2048 --spp 16 --bounce 6 --threads 3`。若 PNG 存在但记录损坏，保留故障文件的副本再单独重算。不要启动两个进程写同一帧。

### 576 帧齐备后才进行的合成与验收

以下对应 `qC8MasterPost` 的 14 条命令。先用 `--plates` 核对源帧，要求 576 张图像摘要互异、曝光稳定、相机位置与轨迹相符，且三份场景和配乐与剪辑记录一致。然后分别合成无字和有字 MP4，回读画面、章节和音频，再看首尾两镜的四张字卡样张。

```sh
"$PY" -Bu video/c8film16.py --plates
"$PY" -Bu video/c8film16.py
"$PY" -Bu video/c8film16.py --check
"$PY" -Bu video/c8film16.py --proof
"$PY" -Bu video/c8contact16.py
"$PY" -Bu video/c8contact16.py --check
"$PY" -Bu video/c8press16.py
"$PY" -Bu video/c8press16.py --check
```

输出为 `video/C8.mp4` 和 `video/Campus/C8/一张票.mp4`。`c8contact16` 将各自解码结果与同尺寸、同调色和排字的源帧逐一对照。`c8press16` 在 `video/Campus/C8/C8.zip` 中收录社交版、三幅封面图、文案、可选地点字幕 `C8.srt`，以及 Counterfoil 的 WAV、M4A 和 MIDI，共九项。

**网页还需要历史资料。** [节目页生成器](video/c8guide16.py) 需要 `proofs/Halls/` 里的 Viewfinder 2701、2702、2705、2706，Arcade 2804 和 Horseshoe 2807 的 PNG 及对应 JSON。还要有 `proofs/Halls/C8/` 下的 `Across the Japanese Garden.png`、`Through the Arcade.png` 和 `Velvet and Lacquer.png`。分别由 [窗景](video/c8window16.py)、[侧廊](video/c8aisle16.py)、[楼座](video/c8velvet16.py) 脚本生成。这三组图依赖 `tests/C8/Window/Before`、`Arcade/Before`、`Return/Before` 的历史对照，还用到阴天存档、第 4 镜的 `pilot` 第 36 帧和当版楼座原图。缺少旧对照时，当前模型无法还原历史证据。可以先完成影片、压缩包、ProRes 和稳定性检查，将网页和总验收留待资料恢复。

```sh
"$PY" -Bu video/c8guide16.py
"$PY" -Bu video/c8guide16.py --check
"$PY" -Bu video/c8negative16.py
"$PY" -Bu video/c8negative16.py --check
"$PY" -Bu tools/stability16.py --mode print --frames {1..71}
"$PY" -Bu tools/stability16.py --mode print --frames {1..71} --check
```

[ProRes 脚本](video/c8negative16.py) 直接读取 PNG 和 24 位 PCM，目标为 `video/C8 ProRes 4444.mov`，10 位 4∶4∶4、无透明通道，起始时间码 `01:00:00:00`。稳定性检查逐镜处理 71 对相邻画面，八镜共 568 对，避免把转场计为闪烁。`{1..71}` 在 zsh 和 bash 中展开为 71 个整数。

完整网页和上述记录都准备好后，另做五种窗口尺寸的离线回放和 [总验收](tools/accept16.py)。这两步不在前述 14 条命令内。

```sh
node tools/check_c816.cjs
"$PY" -Bu tools/accept16.py ticket
```

检查 `C8/Export.json`、`Contact.json`、`Press.json`、`Programme.json`、`Web.json`、`Finishing.json`、`Stability-print.json` 与实际成品对应。两份 MP4 都应有 576 帧、8 章，音量在 −18 与 −15 LUFS 之间，峰值低于 −1 dB。程序对逐帧 SSIM 的最低值要求高于 0.956、中位数高于 0.978，最低 PSNR 高于 34 dB。这些指标衡量编码保真度。最后按正常速度看片，再逐帧检查木阶栏杆、拱窗边缘、票根文字和观众席椅背是否闪烁，分别试听开头、结尾和七个切点。
