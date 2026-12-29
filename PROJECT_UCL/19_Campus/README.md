# UCL · Inside Bloomsbury / UCL East

建议先看 [Gower Street 至 Donaldson 阅览室的连续镜头](Street_to_Desk_4K.mp4)。[点开交互剖面](Inside.html#passage)可从六个站点跳入影片，也可逐步查看 101 个位置。手机上可单独携带 [21 处实景对照卡](Fieldbook.html)，照片仅在当前页面中显示，记录可以导出。

打开 [主校区图集](Inside.html) 或 [东校区图集](east/East.html)。两页都可以离线浏览，媒体和工程链接使用相对路径，请保持现有目录结构。若预览器不运行 JavaScript，可在浏览器中打开 HTML，或直接打开 MP4 和 PNG。

| 用途 | Bloomsbury | UCL East |
|---|---|---|
| 在 Blender 中编辑 | [UCL_010.blend](../10_Master_Scenes/UCL_010.blend) | [UCL_East_001.blend](../10_Master_Scenes/UCL_East_001.blend) |
| 影片 | [Inside Bloomsbury](Inside_Bloomsbury_4K.mp4) · 60 秒有声剪辑 | [Thornton Bridge](east/Thornton_Bridge_4K.mp4) · 163 秒无声长镜头 |
| Mac 自由漫游 | [Explore](Explore/) 内的 UCL Inside.app · [操作说明](Explore/开始探索.txt) | [east](east/) 内的 UCL East.app · [操作说明](east/开始探索.txt) |
| 不安装程序查看路线 | [Gower Street 到主图书馆](Inside.html#passage) · 101 个视点 | [过桥影片与同步地图](east/East.html#film) |
| 地图 | [Bloomsbury](Explore/校园位置图.png) | [Stratford](east/东校区位置图.png) |
| 逐帧检查 | [30 条路线](logs/UCL_010_walk.json) | [4 条路线](logs/UCL_East_001_walk.json) |

[下载两套 Mac 漫游程序及其数据](UCL_Both_Campuses_Mac.zip)。请先解压，切勿混用 Bloomsbury 与 Stratford 的 data 目录。

上一卷的 [Main Quad 画册](../Start.html)、[8K 主院](../15_Final_Renders/Quadrangle_8K.png) 和 [三部影片](../13_Animation/) 保持独立。新增源包在 [Inside_Bloomsbury_Source.zip](Inside_Bloomsbury_Source.zip)，包含脚本、环境输入、工程和两张精选 Cycles 图。详见 [源包范围](SOURCE.md)。

## 可以走到哪里

在 Apple 芯片 Mac 上，从 Finder 打开相应的 .app，保留旁边的 data 目录。两个应用均为本地编译和临时签名。无需先安装 Blender 或 Python。按 G 查看地图，V 看片。拖动鼠标环顾，WASD 移动，空格停止播放后可接管。主校区先试路线 116，东校区试 90。两个场景各自有编号和局部坐标原点，两地之间的伦敦城区未重建。

| 目的地 | 机位示例 | 路线 | 证据与建模范围 |
|---|---|---|---|
| Wilkins、Octagon、Flaxman、Main Library | 40–44、47–49 | 92–94、96、116 | [门廊到 Donaldson](Wilkins.md) |
| Jeremy Bentham Room | 45 | 95、119 | [会议厅与露台](Wilkins.md) |
| Garden Room | 46 | 97、106 | [日式花园与南回廊](Wilkins.md) |
| Student Centre | 50–54 | 98–100、107、118 | [中庭、休息区、分层自习空间](Student_Science.md) |
| Science Library | 55–59 | 101、102、109 | [DMS Watson、数学书架及 Research Grid](Student_Science.md) |
| Institute of Archaeology Library | 60–63、69 | 103、107、108 | [五层阅览区](IOE_Archaeology.md) |
| IOE、Newsam Library | 64–68 | 104、105、108 | [Bedford Way、接待与多层阅览空间](IOE_Archaeology.md) |
| Cruciform | 70–77 | 90、91、117 | [门楼到半地下 Hub](Cruciform.md) |
| Petrie Museum | 33–36 | 109–111 | [两级展厅与展柜](Petrie.md) |
| Grant Museum | 37–39 | 112、113、117 | [陈列厅与 Micrarium](Grant.md) |
| Bloomsbury Theatre | 78、79、88、89 | 114、115、118 | [门厅、池座、楼座与舞台](Theatre.md) |
| UCL East | 02–08、40–47、50–59 | 90–93 | [Marshgate 和 One Pool Street 外部、两岸与两桥](east/README.md) |

完整的[阶段覆盖表](coverage/README.md)包含以上 13 个目的地和 18 个待完善地点。11 个 Bloomsbury 目的地中，JBR 与 Garden Room 位于同一建筑，不能按 11 栋楼计算。主校区图集将 Wilkins 里的 Octagon 与 Donaldson 分为两组，因此是 12 组室内和一组街景。远景地理层有 1,803 个新增建筑轮廓，其中 78 个增加了立面构件。主体以外的背景建筑不计入校方设施。归属候选依据名称、运营者标记和地点筛选，尚未逐栋确认。见 [地理层清单](geo/index.json)。

## 在 Blender 中操作

工程用 Python 3.13 与 Blender 5.2.5 LTS 的 bpy 模块生成并重新打开。编辑时建议使用同版本 Blender 桌面程序。两份工程各打包了 15 个图像资源，打开不需要运行脚本。默认是轻量实体视图，最终材质需渲染。物件按建筑或构件组、材质和实例整理。大批量家具和树重复使用原型，编辑前可根据需要复制为独立对象。部分网格按材质批处理，可在编辑模式按松散部件分离。

1. 主校区默认 CAM 42。进入 Scripting，选择文本 02 • Inside Bloomsbury.txt 查看扩建设施和路线。选择 00 • UCL Studio.py，修改 CAMERA 后运行。CAM 02 回主院，116 连续步行到主图书馆，120 是一分钟剪辑。SETTING 支持 rain、overcast、summer 等九种天空状态。室内灯光在切换天气时保留。
2. 东校区默认 CAM 02。文本 01 • Views.txt 列出相机，00 • View.py 可设 CAMERA。两边都可通过视图菜单切换到活动相机，或使用数字键盘 0，空格播放。
3. 这台 8 GB M2 可以打开和离线渲染工程。建议一次只打开一个 .blend。主校区先用 QUALITY = 'preview'，需要成片再选 'print' 或调整 Cycles 采样。重复打开多个大文件可能引发内存压缩和交换，建议先关闭其他大场景。

## 渲染、版本和检查

- 主校区 010 有 2,492,626 个源网格面、12,247 个对象和 120 台摄影机。预设路线的长度合计约 2,064 米，其中一些路段重复。新增 30 条路线经保存后重开检查共 40,285 帧。实时版正反走共 80,570 个位置。另有 3 条旧动画和新剪辑 CAM 120。
- 东校区 001 有 874,608 个源网格面、1,483 个对象和 29 台摄影机。4 条路线共 6,683 帧，原生程序双向检查共 13,366 个位置。所有列出的模型路线未检出相机穿越或支撑中断。Blender 检测为中心线附近的三角形碰撞，关闭了 3 厘米以下的装饰倒角，未遍历任意行走组合。
- 画册选用 86 张 3840 × 2160 图片。主校区含 [Donaldson](images/X2_42.png) 和 [Student Centre](images/UCL_010_51.png) 两张 Cycles 路径追踪图，以及 59 张由工程导出几何生成的实时 Metal 视图。东校区另有 25 张 Metal 图。Donaldson 取自 X2 阶段，学生中心取自调整机位后的 010。测试输出与未入选的 X2_51 不计入画册。
- 三部新增 4K 影片均为 24 fps。010 的 CAM 116 用了完整的 2,717 帧，长约 113 秒，带 6 个章节。脚步、室外背景声和室内混响由 [soundwalk.py](soundwalk.py) 按相机轨迹生成，未使用实地录音。Bloomsbury 剪辑和首批静帧来自 009。010 只重构了 51、56、68 的取景，保留同一几何、动画和灯光，三张已单独重出。配乐来自 [After Rain](../13_Animation/After_Rain.wav) 的[程序合成](../04_Scripts/score.py)。东校区长镜头来自 001 的 CAM 90，无配乐。Metal 输出简化部分树叶与小倒角，反射、阴影、透光和室内间接光与 Cycles 有差异。东校区独立应用还单独修正了水面表现。
- [主校区原生检查](player/checks/manifest.json) 与 [东校区原生检查](east/viewer/checks/manifest.json) 记录了版本与文件校验。对应用进行了离屏渲染与隐藏窗口菜单验证。Blender 内置相机控制的重开记录见 [010](logs/UCL_010_controls.json) 和 [East 001](logs/UCL_East_001_controls.json)。

[独立重建记录](logs/restore.json)对照了源包解压后生成的两座校区。建筑网格计数、物件、相机、路径、灯光和打包图像数量一致。两份重建副本的 46,968 帧模型通行检查均无警告。CAM 116 的[机位对照](logs/116_alignment.json)将影片解码后，与独立渲染的 101 个滑块视点按相机帧号比较，检验画面同步。另见[媒体记录](logs/media.json)及[图集浏览检查](logs/UI_checks.json)。

## 证据边界

参考 [UCL 校园图](https://maps.ucl.ac.uk/map-pdfs/)、[前期研究](../01_Research/RESEARCH_DATABASE.md)、各馆说明、校方访问资料、建筑师平剖面与照片和公开地理数据。未取得完整实测 BIM、全校点云或每个房间的最新实测图。部分窗采用带窗棂的发光面，室内家具、藏品、灯位和层高有推断。非重点楼层、办公与实验区、宿舍内部、升降机和地下交通等仍有缺口。模型不能代替现场导览。后续可按[补拍清单](Fieldwork.md)校准。

地图几何 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。参见[原校区测绘输入](../02_GIS/README.md)、[扩展街区数据](geo/LICENSE.md)与[东校区记录](east/README.md)。纹理、HDR 天空和使用方式见[资产清单](../00_Project_Management/ASSET_REGISTRY.json)。第三方建筑照片只用于研究。

## 离线重建

生成程序会拒绝覆盖同名正式工程。以下命令从解压后的 PROJECT_UCL 上一级运行。使用现有工作区时可直接使用 .venv。复制到其他机器时需另建环境。以下命令在源包副本中使用，构建程序会在本地更新日志和媒体缓存。

~~~sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r PROJECT_UCL/04_Scripts/requirements.txt
cd PROJECT_UCL/19_Campus
PY=../../.venv/bin/python
"$PY" build_campus.py Bloomsbury_Copy --start 42
"$PY" audit_walk.py Bloomsbury_Copy
"$PY" east/build_east.py East_Copy
"$PY" audit_walk.py East_Copy
"$PY" tools/reopen.py Bloomsbury_Copy East_Copy
~~~

复现两张 Cycles 图及实时媒体用源包里的原始场景。实时程序和影片的构建需要 Apple 芯片 Mac、Xcode Command Line Tools 及本地 Metal 与 VideoToolbox。原装工作目录已有这些输出，平时无需运行下列步骤。

~~~sh
"$PY" make_plates.py X2 42 --width 3840 --spp 6 --folder images --ev -.31
"$PY" make_plates.py UCL_010 51 --width 3840 --spp 5 --folder images --ev -.35
"$PY" player/export.py UCL_010
"$PY" player/build.py
"$PY" publish.py UCL_010 plates --views 2,4,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,69,70,71,72,73,74,75,76,77,78,79,80,81,82,83,84,85,86,87,88,89
"$PY" publish.py UCL_010 movie
"$PY" trace.py
"$PY" soundwalk.py
"$PY" passage_film.py all
"$PY" tools/compare_116.py
"$PY" player/export.py UCL_East_001 --output east/data
"$PY" east/viewer/build.py
"$PY" publish.py UCL_East_001 plates --data east/data --mood 1 --output east
"$PY" east/film.py write 1
"$PY" east/east_guide.py
"$PY" catalogue.py UCL_010
"$PY" tools/field.py
~~~

若要复现 009 的三个旧机位，给 build_campus.py 增加 --legacy-views。模型的几何与相机可重建。不同设备、采样过程、程序版本及 Blender 保存的内部数据可能导致文件哈希和个别像素不同。构建原生应用详见[主校区](player/README.md)与[东校区](east/viewer/README.md)。
