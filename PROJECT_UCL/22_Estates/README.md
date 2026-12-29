# UCL 22 · 校址建筑图集

[打开交互图集](index.html)　·　[可编辑 Blender 工程](Estates.blend)　·　[20 组位置](index.html#region)　·　[Here East](index.html#broadcast)　·　[全部地址](index.html#registry)　·　[静态对照表](Crosswalk.md)　·　[阅读说明与来源](index.html#about)　·　[返回项目首页](../Start.html)

这套独立的外观研究补看主场景边缘、伦敦各处的宿舍和教学楼，也包括诺福克海岸的一座旧艇棚。优先核实每处建筑的公开身份、外轮廓和尺度。分布相距数十公里的校址分别建场，不补画其间的城市与道路。前卷文件没有被本卷改写。

## 浏览与编辑

- 在 Blender 5.2.5 LTS 打开 [Estates.blend](Estates.blend)，初始场景为 Here East。右上角切换 Scene，Outliner 可单独开关建筑卡。时间线的相机标记每 24 帧切换一张卡。内置文本“READ ME · 校址与机位”列出对应帧号。
- 直接打开 [index.html](index.html)。默认是静态轴测图，可以输入中英文楼名、邮编或管理编号。筛选栏的“原缺项”“原候选”仅在有建筑卡的记录中检索。进入 [171 项登记](index.html#registry) 才能查到未建模记录和保留判断的原因。
- 选“轮廓”核对北向外墙、镂空内院和比例尺。选“三维”旋转一张卡，或选“同址”查看一组卡的真实相对位置，主卡保留原色，邻楼淡化。单卡组没有“同址”选项。
- 拖动旋转，Shift 拖动平移，滚轮或双指缩放。聚焦画布后用方向键旋转，`+`、`−` 调整尺度，Home 复位。方框右上按钮展开，Esc 收起。实时层按需解压一个场景包，依赖 WebGL 2 与浏览器内置的 gzip 解压，不能启用时仍可查看已存图版与下载模型。除主动打开外链外不需要网络。
- [model](model/) 中 20 个二进制 glTF 文件可分别导入 Blender。一个文件对应一个场址组。按米制、默认坐标变换保留原点。根节点是卡片，子节点依次为地图轮廓、造型分部和材质。场景间的合并限制见下文。
- 这些外部建筑模型没有室内或可行走路线。若要继续浏览已建的主校区与室内，请看[校园与城市图集](../20_London/atlas/index.html)、[东校区](../20_London/east/README.md)和[阅览室](../21_Reading_Rooms/README.md)。

## 记录怎样对应建筑

基准是[前卷设施登记](../00_Project_Management/LONDON_REGISTRY.md)中 171 个原 ID，对应 [UCL Estates 的设施管理名录](https://www.ucl.ac.uk/estates/our-services/area-facilities-management)。名录含租用空间、共同机构、宿舍、教学与后勤记录。一条登记可以只涉及一个楼层。同一整座楼体也可能承载多项登记。名录不能直接当作 UCL 独立房产、楼栋或开放场所清单。

|从原有登记追溯|本卷对应结果|地址行数|
|---|---|---:|
|原 64 个未建立对应与 5 个候选|A · 名称、门牌或校址与公开轮廓吻合|27|
|同上|B · 可确认合用宿主、整排或近似建筑|18|
|同上|C · 只说明街廓，不分配单栋|3|
|同上|已在前卷建模，重新核实名称或旧编号|2|
|同上|街面专题补建|2|
|同上|未分栋、仅登记或历史称谓待核|8 + 8 + 1|
|原通用街区体量|增加专用外观|22|
|其余|直接沿用前卷记录|80|

其中 **70 条地址行**纳入本卷三维卡，分为 **64 张建筑卡、20 个场址组**。外墙、整体包络与建筑分部共取 85 个 OSM 地图对象。[GeoJSON](geo/exterior.geojson) 另保留两个仅用来判断重叠和街面关系的地图对象，标有 `contextOnly`。各数字的含义不同。覆盖等级只说明管理地址与楼体的位置关系，不能据此判断内部空间、所有权或现行准入条件。

几个可直接检查的例子

- [A075 · Here East](index.html#broadcast) 以原奥运会转播中心为宿主。整座外壳比 [UCL 的改造空间](https://www.hawkinsbrown.com/projects/ucl-at-here-east/) 大得多。暖色跨距依据次级地图轮廓作临街提示，未将整座场馆标为 UCL 自有。
- [A047、A101 · Endsleigh Street](index.html#endsleigh) 处在同一组 19 世纪初联排内。整体保留含 13 号在内的 11 宅立面，单画 14 号的铁架挑篷。宿舍范围见 [UCL Accommodation](https://www.ucl.ac.uk/study/accommodation/contact-ucl-accommodation) 和 [Survey of London](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=339)。
- [A078 · 109 Camden Road](index.html#ifor) 在“同址”下可看到五栋按实距安放的宿舍。[A018](index.html#A018) 虽也写同一院址，现有资料不足以分配别的小楼。
- [A107 · 1–4 Malet Place](index.html#A107) 已依据 1931 年地块图重查。对旧仓库、低连接体和 33、35 号排屋分开建模，见[同机位对照及依据](../20_London/fronts/Malet.md)。
- [A004 · 消声室](index.html#A004) 与 [A034 · 静思室](index.html#A034) 有了[西排后院的独立外观研究](../20_London/fronts/Gordon.md)。[对应图和留白](../20_London/research/Square/Trace.md)解释 21 号后的楼体与 18、19 号后 Hut 34 的判断依据。专题保留原来的行号和 64 张建筑卡，暂未把静思室划成确定的独立房间。
- [A114 · 74 Huntley Street](index.html#A114) 在前卷对应联合楼西侧的空白墙面。新增[外立面与日照实验](../20_London/fronts/index.html)来自档案平面与街景照片，单独计入专题，保留本卷原 64 张建筑卡。
- [A045 · Egyptology](index.html#A045) 的旧图号 041 与 [Petrie Museum](../20_London/atlas/index.html#p-petrie-museum) 所在编号相合。[A067 · 23 Gower Place](index.html#A067) 是 [The Huntley](../20_London/atlas/index.html#p-the-huntley)。两条都链接前卷。历史称谓尚未核定的 [A121](index.html#A121) 未作为新宿舍绘制。
- [A016 · Blakeney Point](index.html#lifeboat) 是 [1862 年黑木救生艇棚](https://www.ucl.ac.uk/life-sciences/study/facilities-and-platforms/francis-wall-oliver-research-centre-blakeney-point/history-centre)。附近 [1898 年的蓝色建筑](https://heritagerecords.nationaltrust.org.uk/HBSMR/MonRecord.aspx?skin=printerfriendly&uid=MNA201805) 另有其用。图集保留已核实的黑木建筑，不画非公开空间。

逐项依据及年代见 [entries.tsv](sources/entries.tsv) 和 [pending.tsv](sources/pending.tsv)，引用键对应 [references.tsv](sources/references.tsv)。表中注明年代的类型，如建造、修整、启用或文献收录，缺少把握时保留未核。楼址证据有时只能到街廓。未采集或叠加人员、房号或内部技术信息。


## 总图、坐标与旧通用体量

打开[校址定位图](index.html#region)或独立的 [Region.svg](Region.svg)。图中的点是每组各卡首个主轮廓中心的平均位置。主校区周围的圆环按局部投影绘制，每格一公里。诺福克用单独的信息框列出。文字距离按平均半径 6,371 km 的球面计算。它们用于索引，不能代替路径长度或入口位置。

|文件组|XY 与旧卷关系|内容|
|---|---|---|
|`north.glb`、`east.glb`、`west.glb`、`cross.glb`|UCL_011 · +Y 为真北起顺时针 55.7°|共 41 张卡，`east` 是布卢姆斯伯里东侧|
|`here.glb`、`stratford.glb`|UCL_East_002 · +X 正东、+Y 正北|Here East 和 Solar House|
|其余 14 组|各自 WGS84 地理原点、+X 正东、+Y 正北|可在所属场景内比较，跨场景不叠置|

坐标参数写在 [register.json](geo/register.json) 的 `sites → frame` 与各 GLB 的顶层 `extras.frame`。相同的变换也用于打印和 Blender。以 `origin_lon_lat` 为原点，经纬度差分别乘 `m_per_degree`，得正东距离 `E` 与正北距离 `N`。设 `a` 为 `bearing_of_y` 的弧度值，则 Blender 坐标为

```text
X =  E cos(a) − N sin(a)
Y =  E sin(a) + N cos(a)
Z =  街面相对标高 + 楼体相对高度
glTF = (X, Z, −Y)
```

格网保留前卷的近似比例，不做数百公里范围的单一平面投影。本卷地面按各组相对零点或上一版街面基准定义，不重复绘制道路，地面没有统一换算为海拔。

**可选合入主校区**　四个主校区 GLB 已按原点和单位对齐，单独浏览最安全。旧卷仍有同址通用外壳，直接叠加会出现内墙穿出或双层窗。若另建合成版本，先在副本按 [patch_011.json](geo/patch_011.json) 中对应 `sites` 组筛选旧街区网格。该清单只针对登记中来源为 `district`、状态为“街区体量”、没有已建场所的 48 个有符号 ID。负数是多环关系。Woburn 除直接命中的外壳，还需处理同时覆盖的 `w40770436`。旧建筑的合并批次不能整块隐藏。

1. 新建工程的做法是在独立构建副本里，将选定 ID 合入 `bloomsbury.EXTRA` 后才调用街区生成。参见[原构建器](../20_London/studio.py)及 [city.select_records](../20_London/architecture/city.py)。这是可供另组装时采用的筛选条件，本卷脚本不会操作母版。
2. 已有副本的做法是按 [blocks.py](../20_London/architecture/blocks.py) 写入的 `source_osm` 过滤旧街区几何。主体网格查 FACE 域，实例门窗点查 POINT 域。只过滤目标 ID，保留相邻道路、地面和独立精模。若没有原属性或同区新增了手工精模，请保持单独场景。
3. 再按原点导入对应 GLB 或追加相应外观集合。不要叠放其他坐标系或重复追加灯具、相机集合。按街沿复核首层标高与相邻檐口。本卷未在 011 母版内验证接口、漫游碰撞或视线。

## 三维模型依据

- 底层采用 [OpenStreetMap](https://www.openstreetmap.org/copyright) 轮廓，保留折角和内院。伦敦取自 [Geofabrik](https://download.geofabrik.de/europe/united-kingdom/england/greater-london/index.html) 在前卷已存的 2026-12-14 快照。诺福克只保留 [1339470697](https://www.openstreetmap.org/way/1339470697) 的必要轮廓与版本。[sources/blocks.tsv](sources/blocks.tsv) 以有符号编号记录风格、开间层数、参考高度和主墙方位。
- 英国环境署合成高程使用 [1 m DSM](https://environment.data.gov.uk/dataset/9ba4d5ac-d596-445a-9056-dae3ddec0178) 与 [1 m DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc)。从经纬度通过前卷的 [OSTN15 格网](https://cdn.proj.org/uk_os_OSTN15_NTv2_OSGBtoETRS.tif) 转至 EPSG:27700。中央块复用前卷，17 对小块连同校验值存于 [sources/lidar](sources/lidar/)。[elevation.json](geo/elevation.json) 记录每个切片的来源、边界和 SHA-256。
- 在向内收缩 1.12 m 后的轮廓中取像元中心。若剩余面积少于原轮廓 30% 或 24 m²，改用 0.38 m。去掉异常和无效回波，以 `DSM − DTM` 的分位数估计相对檐高。出现明显的翼楼高差时按屋面块和局部剖面分段。2022 是合成产品年份。树冠、屋顶构件、斜坡与近年改建都会造成偏差。
- 85 个来源对象中，82 个将分位数作为初始参考。One Canada Square 采用 235 m 公称高度。PEARL 和 CAVE 的合成高程不足以决定现状檐口，分别推定为 12.1 m、5.5 m。图集“模型总高”由最终网格包围盒计算，包含屋顶装饰，表内 P50/P95 是高程统计。二者口径不同。
- 脚本在完整底面上生成屋身、折面、压顶、玻璃、窗框、挑篷、柱式、老砖拱、坡屋顶等。材质采用自定的线性基础色、金属度和粗糙度。玻璃做成有色不透明表面，缺少实测的楼层、窗数、檐饰与回墙用估计值。轴测图是相同网格的正交软件着色，交互预览使用较轻的着色和接地阴影。

## 重建及检查

在本卷目录运行。制作时用 Python 3.13、NumPy、Shapely 2.1 以上、Pillow、pyproj 与支持 C11 的编译器。少量可选的公开栅格获取需要 requests，原始 PBF 的再次抽取另需 zlib。已提供小型 GeoJSON 和三维模型，无需再次访问网络。下列命令重写本卷生成文件，建议先复制本卷或保存已有编辑。

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -B tools/catalogue.py
python3 -B tools/publish.py
python3 -B tools/proof.py
python3 -B tools/cameras.py
python3 -B tools/index.py
UV_THREADPOOL_SIZE=1 node --single-threaded --expose-gc --max-semi-space-size=1 --max-old-space-size=24 tools/verify_web.cjs
python3 -B tools/check.py
```

`catalogue.py` 与 `index.py` 读前卷索引以生成跨卷链接。`publish.py` 只依赖本卷现成的 `geo/register.json`、`geo/exterior.geojson` 和几何脚本，支持在命令尾附组名，如 `here`。若要从原地图和栅格重新抽取，在 `catalogue.py` 后、`publish.py` 前依次运行 `python3 -B tools/collect.py box` 和 `python3 -B tools/bounds.py`。这一可选步骤要求前卷 `20_London/survey` 的快照、格网和中央高程块仍可读取。其余三维脚本无需原始 PBF。`tools/lidar.py fetch` 只用于缺少切片时逐一获取，并不会自动运行。

```sh
# 在单独的后台进程中使用已包含 bpy 的 Python
python3 -B tools/import_blender.py --out Rebuilt.blend --report tests/rebuilt.json
python3 -B tools/import_blender.py --verify Rebuilt.blend --report tests/rebuilt-reopen.json

# 或只生成 Here East，可按需重复 --plate 指定多组
blender -b --factory-startup -t 2 --python tools/import_blender.py -- --plate here --out Here.blend
```

脚本只接受未打开用户工程的后台进程，拒绝覆盖已存在的输出文件。导入和重开必须传入相同的 `--plate` 选择。一个场址组一个 Scene，每张卡有独立 Collection。时间线从第 1 帧起，每隔 24 帧放置一台绑定标记的相机。相机切换用于浏览图版，不是跨场址漫游动画。每台相机的裁剪面随主体深度设置，以减轻其他楼体遮挡。调整视角时也要检查裁剪范围。

## 验收范围

- [生成时记录](tests/import.json)及[新进程重开检查](tests/reopen.json)在 Blender 5.2.5 LTS 通过。归档工程包含 20 个场景、317 个网格、64 台带标记的相机。重开后逐项核对场景、集合、网格索引、材质节点、各卡三角面数、相机位置与方向，模型包围盒相对图集索引的最大偏差约 0.10 mm。图集静帧由本卷独立的 CPU 程序生成。
- [QA.json](QA.json) 记录 20 个二进制 GLB 的重新解析结果。本次计 473,316 个三角形，未检出无效索引、非有限值、单一图元内重复或零面积三角形。每卡落地面与地理轮廓并集面积的最大绝对差为 0.003728 m²。该残差反映网格和输入轮廓的一致性，不是实地测量误差。输入主外壳在不同卡之间没有超过 0.1 m² 的平面交叠。装饰件彼此相接时仍可能局部相交。
- [相机校核](geo/cameras.json) 逐三角形检查同址建筑对所选主体的遮挡，采样分辨率 352 × 264。64 台正交相机在预设姿态下均未裁掉主体，其他建筑遮挡的主体投影像素最大比例约 0.12%。轴测静图只画本卡。原生群景相机为避开遮挡，部分视角会和静图略有差异。
- 独立 CPU 轴测样张分为 [01–16](tests/plate1.jpg)、[17–32](tests/plate2.jpg)、[33–48](tests/plate3.jpg)、[49–64](tests/plate4.jpg) 四页。[Node 测试](tests/web_contract.json) 覆盖 171 个 ID、64 个卡片入口、20 组压缩包、8 个多卡组合、旧图集锚点与绘制参数。该测试使用模拟文档接口，不会连接图形设备。
- 另用桌面与手机宽度在浏览器中抽查三维和同址切换。可看[桌面三维](tests/EModel.png)、[同址组合](tests/ESite.png)、[手机宽度](tests/EMobile.png)。同时抽查 A075、原 69 项筛选和 A045 跳转。不代表所有平台与浏览器均已实测。

## 归属

本卷为独立校园外观研究，与校方的正式场地管理和导览服务分开。另见[可查阅的建筑史、校方与设计单位资料](index.html#about)。

- © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。提取及衍生地图数据库按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供，地图轮廓和处理代码随卷附上。伦敦快照由 Geofabrik 分发。
- © Environment Agency 2022. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Contains OS data © Crown copyright and database right.
- 项目内的楼宇史、校名、用途说明和地图标识只用于区分与复核实际建筑。来源网站中的照片、平面图及原文未作为纹理或图集插图打包。

