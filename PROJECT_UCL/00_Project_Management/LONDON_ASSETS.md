# PROJECT UCL · 伦敦双校区资产与材质登记

<!-- studies -->
新增的室内网格、Blender 场景、外部交换文件、用途与来源见 [ROOM_STUDIES_017](ROOM_STUDIES_017.json)。这里保留先前的资产统计。
<!-- /studies -->

本卷记录 [UCL_011](../10_Master_Scenes/UCL_011.blend) 和 [UCL_East_002](../10_Master_Scenes/UCL_East_002.blend) 中实际保存的资源，并把构建原料、研究图版与独立衍生作品分开。逐项文件名、作者、许可、材质键及校验依据见 [机器可读清单](LONDON_ASSET_REGISTRY.json)。此前 UCL_008 的数据保留在[原登记](ASSET_REGISTRY.json)。

[空间索引](../20_London/research/Access.md)可查 164 处空间的入口、机位、路线和未完成范围。条目按空间划分，一栋楼可能占多项。所有室内均为局部还原。[建模资料](../20_London/CORE.md)和[东校区说明](../20_London/east/README.md)提供原始出处。

## 两份母版能核实什么

| 工程 | 对象 | 相机 | 路线 | 材质数据块 | 有对象槽引用 | 打包图像 |
|---|---:|---:|---:|---:|---:|---:|
| Bloomsbury | 85,827 | 1,653 | 348 | 2,337 | 2,335 | 77 |
| Stratford | 6,587 | 95 | 47 | 180 | 180 | 17 |

两份工程各有一套坐标，单位为米。Bloomsbury 的 Y 轴从真北顺时针转 55.7°，东区的 Y 轴指北。两份工程均无外链 Blender 库，未发现缺失的文件图像。机位和路线编号在两份工程中各自使用。

- 主校区的[生成记录](../20_London/logs/UCL_011.json)、[复开检查](../20_London/logs/UCL_011_open.json)和[轨迹检查](../20_London/logs/UCL_011_walk.json)指向同一母版。轨迹检查共 289,835 个采样，省略了部分倒角计算。[动态物体检查](../20_London/logs/UCL_011_motion.json)另存。
- 东区的[生成记录](../20_London/east/logs/UCL_East_002.json)、[轨迹检查](../20_London/east/logs/UCL_East_002_walk.json)和[逐材质读取结果](../20_London/logs/UCL_East_002_assets.json)一致。轨迹检查包含倒角，共 40,407 个采样。重算的 39 项构建输入摘要全部匹配。
- 两组轨迹检查均未记录碰撞事件。检查只针对保存的摄影机路线和相应模型版本，无法证明其他位置可通行，也不能替代实际场地指引。

## 材质与纹理

| 图像用途 | Bloomsbury | Stratford | 实际材料来源 |
|---|---:|---:|---|
| 表面通道 | 31 | 12 | 通用实物扫描，分漫反射、粗糙度和位移通道 |
| 环境光 | 9 | 3 | 通用 HDR 天空 |
| 服装与人物表面 | 31 | 0 | HSRD 扫描的缩小版 UV 贴图 |
| 西立面展旗 | 6 | 0 | 五幅程序图案与一幅标记图 |
| 地球和云层 | 0 | 2 | NASA 与 NOAA 图像 |

通用图像库的 60 个文件中，两个母版按名称去重后共打包 46 个。清单中 scenes → 版本 → packed → images 分别标注通用纹理的作者、原始图像页和素材台账。图像数量按文件计，一种表面可有多张纹理。HDR 为照明来源，不包含模拟校园立面的摄影背景。

东区 17 张图像的嵌入字节摘要全部匹配来源记录。节点中可直接看到，名为 granite 的材质引用 rough_plaster_03，铺面和人行道的一组材质则引用 old_sandstone_02。两组贴图借用的是颗粒和凹凸特征。仅凭材质名称或图像名称无法确定现场岩性。

主校区按打包图像名称、来源台账和复开计数对应。此处未逐张重读嵌入字节。HSRD 的下载散列只代表加工前的档案。

[基础材质](../04_Scripts/finishes.py)与[完成面程序](../20_London/architecture/masonry.py)将颜色、空间采样、凹凸、湿度和积雪输入着色器。bloomsburyPalette 把建模前的 2,163 个材质键对照当前源码，其中 2,077 个查到静态十六进制色值，另 86 个动态或未定位的键单独列出。候选值可能被节点逻辑覆盖。后置材质、几何节点和动作库还会改变发布版的数据块数量。

## 真实程度的边界

依[项目原始分级](PROJECT_BRIEF.md)记录。A 有官方资料或可靠测量，B 有多项来源支持，C 为估算或设计值，D 为占位。一行内可并存多个等级。即使尺寸有明确记录，色差、磨损和反射参数仍须分别验证。

| 区域与依据 | 等级 | 如何制作 | 仍待核实 |
|---|---|---|---|
| [Wilkins 柱廊与檐口](../20_London/research/Order.md) | B / C | 按影像和比例提取柱式、分缝、窗扇及板缝，露石、滴水痕与氧化层来自几何属性和纹理。 | 浅绿色表面的合金、氧化深度和反射参数待测，照片不能确认具体石种。 |
| [庭院与街面](../20_London/research/Axis.md) | B / C | 纪念石、弧线及切板按多角度影像约束。柏油与混凝土使用颗粒扫描、凹凸、粗糙度和水膜。 | 雨水覆层 IOR 1.333。水膜分布和深度按画面设计，未测排水坡度。 |
| [回廊与主图书馆](../20_London/research/gallery.md) | B / C | 按校方照片制作拱顶、石膏、木作、灯具、书架和书桌。书脊、纸面、反光及光输出为场景设定。 | 没有逐件复制馆藏，局部艺术陈设是空间转译。 |
| [Cruciform 与旧砖楼](../20_London/research/cruciform_waterhouse.md) | B / C | 立面照片与屋面高程约束塔楼、烟道、百叶及檐口。按墙面切向排砖并加入湿润和积雪控制。 | 砖缝损耗、室内亮度和釉面效果未实测。 |
| [数学物理与教学楼](../20_London/research/north.md) | B / C | 从楼层表、照片和教学空间记录还原入口、典型阶梯教室、座席、台面和设备轮廓。 | 家具、展品与隔断为局部近似，未取得逐室材料表。 |
| [树冠与庭园](../20_London/research/grove.md) | A / C | 树的位置和尺度参考市政树点、树高和冠幅。树皮来自通用扫描，树冠、草和花序为程序几何。 | 档案属性不等于现状。枝梢、叶量、开花时刻及风动均为推演。 |
| [剧院与乐池](../20_London/research/Pit.md) | A / B / C | 技术说明与许可图约束台口和两条圆弧。木漆、铜管和天鹅绒使用程序纹理、金属和涂层参数。 | 台面行程、速度、乐器摆位、琴键回弹和演出灯光属于排演设计。 |
| [城市背景](../20_London/CORE.md) | A / C / D | 以实有地块及高程生成墙体和退台，按轮廓与层数布置远景开窗。 | 外围部分仅有体量。立面类型和开窗不是逐栋核实的资产。 |
| [Marshgate 与 One Pool Street](../20_London/east/README.md) | B / C | 按建筑师平剖面、校方介绍与实景组织中庭、混凝土、木饰面、金属和织物。噪声与凹凸按米取样。 | 金属粗糙度 0.312、织物 0.86 是局部材质程序参数。住宅只有一个示例层片段。 |
| [地球与公共艺术](../20_London/east/README.md) | A / B / C | 地球使用两幅有署名的天然地表与云层图，配有经纬 UV、云层混合和 gaia_rgb 顶点色。艺术装置用几何重画。 | 直径约 7 米，安装高度与转速待测。未取用现场影片或声轨。 |
| [东区河道与远景](../20_London/east/README.md) | B / C / D | 水岸位置参考地图，短波纹由两档噪声控制。场馆和远处城市由程序壳体组成。 | 水面为局部 −4.21 m 的视觉设定，未使用现场潮位、流量或反射测量。 |

## 地形、天空和热环境

- **形状与位置**　© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。原校园摘录、[Bloomsbury 扩区](../19_Campus/geo/LICENSE.md)、[东区公园](../19_Campus/east/README.md)和 2026 年 12 月 14 日 [Geofabrik Greater London](../20_London/survey/london.source.json)分批投影。衍生数据库范围及版本说明见 [CORE](../20_London/CORE.md)。中心城区远景中有 11,601 个建筑体量，实际开窗、贴面和用途未逐个调查。
- **高程与绿化**　[DSM](../20_London/survey/dsm.source.json) 和 [DTM](../20_London/survey/dtm.source.json) 是 1 米复合栅格，来源调查日期不同。© Environment Agency copyright and/or database right 2022. All rights reserved. [树点](../20_London/survey/camden.source.json) © London Borough of Camden. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). [OSTN15](../20_London/survey/OSTN15.source.json) 用于配准。Contains OS data © Crown copyright and database right.
- **渲染天气**　[主校区光学程序](../20_London/architecture/optics.py)有 11 组灯光状态，默认 rain。逐项列于 scenes → UCL_011 → weather，含日序、UTC 小时、光束、天空、曝光和空气衰减尺度。[东区生成器](../20_London/east/build_east.py)调整太阳方位及夏季亮度，默认 summer。两校区均以选定光照模拟建筑氛围。
- **数值算例**　[Field Lab](../20_London/climate/README.md)从主校区模型取表面与树冠。[离线算例](../20_London/climate/checks/day/run.json)选择 2026 年第 173 天，10 米风速 3.7 m/s、来向 230°、云量 27%，每 30 分钟输出。热参数和边界是情景假设，未接校园传感器。[数值验证](../20_London/climate/Validation.md)记录受控试验。应用可另行请求 [Weather data by Open-Meteo.com](https://open-meteo.com/)，属于可选的格点天气数据，使用时另查[服务条款](https://open-meteo.com/en/terms)。

## 人物、字体与研究图版

1. **扫描人物**　[Digital Reality Lab · HSRD-100](https://huggingface.co/datasets/digitalrealitylab/HSRD-100)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。[31 份扫描来源](../20_London/research/hsrd.txt)按姿态编号与固定版本定位。项目修改底网、关节、贴图、动作和道具，以四套动作库追加角色。另有[课间摆姿](../20_London/research/recess.md)。同一角色可出现在多处，未按 UCL 师生本人制作。扫描 023046 的第二个 UV 区域缺少漫反射图，该处采用原始 OBJ 顶点色回填。另有五组 [tevy](../20_London/data/cast/index.json) 模型标注 CC0，供适配试验使用。
2. **图案和文字**　[展旗脚本](../20_London/tools/bunting.py)重新绘制图案与标记。[DM Sans](../20_London/data/type/OFL.txt) 用于展旗文字和石刻轮廓，[Shippori Mincho](../20_London/research/peacegarden_OFL.txt) 用于[纪念碑字形](../20_London/tools/peacegarden_glyphs.py)。两套字体的原许可均为 SIL OFL 1.1。
3. **研究资料**　[柱头研究](../20_London/research/Order.md)的局部对照来自 orangeaurochs，2011，CC BY 2.0。[回廊图版](../20_London/research/cornice.md)局部来自 Matt Brown，2026，CC BY 4.0。两处均作了裁切与缩放。校方、建筑师和承包商实景图用于辨形及[视点标定](../20_London/research/Axis.md)。[剧院图纸](../20_London/research/pit_fit.json)取 226 个标记用于曲线拟合。以上图版与原图均未列入两份母版的表面纹理。
4. **公共艺术**　[东校区说明](../20_London/east/README.md)列出 Luke Jerram 的 Gaia、Larry Achiampong 和 David Blandy 的 Trēow of Time、Emma Hart 的 Hear Now。模型独立制作空间与装置几何，未取用现场影片或声轨。地球纹理由 [The Blue Marble](https://svs.gsfc.nasa.gov/2915) 和 [合成云图](https://svs.gsfc.nasa.gov/4439) 组合，分别署名 Reto Stockli、NASA/GSFC、NASA Earth Observatory 与 NOAA Climate Prediction Center、NASA Scientific Visualization Studio。

## 配乐和声音

[配乐说明与曲谱](../20_London/score/README.md)记录写作与混音。下表按脚本的剪辑用途列示，影片交付情况另查成片记录。WAV 母带均为 48 kHz、双声道、24 位 PCM。

| 作品 | 秒 | 音符 | 演奏轨 | 直接引用采样 | 设定用途 |
|---|---:|---:|---:|---:|---|
| [Borrowed Light](../20_London/score/Borrowed%20Light.wav) | 60 | 302 | 7 | 44 | After the Shower、Recital、Orchestra、Above the College |
| [Before the Call](../20_London/score/Before%20the%20Call.wav) | 42 | 202 | 14 | 64 | Before the Call、WebGL2 theatre |
| [Meridian](../20_London/score/Meridian.wav) | 48 | 302 | 10 | 53 | One Day |
| [College Air](../20_London/score/College%20Air.wav) | 90 | 759 | 12 | 72 | From Bedford Way |
| [The Weatherglass](../20_London/score/The%20Weatherglass.wav) | 48 | 266 | 13 | 69 | Weather in the Quad |
| [Rain • ambience](../20_London/score/Rain%20•%20ambience.wav) | 60 | — | — | — | After the Shower |
| [After the Shower](../20_London/score/After%20the%20Shower.wav) | 60 | — | — | — | After the Shower |

[VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) 由 Versilian Studios 发布，Sam Gossner 和 Simon Dalzell 录音，Elan Hickler / Soundemote 剪辑。[随库许可](../20_London/score/library/VSCO/LICENSE)标注 CC0 1.0。固定版本采样表共 145 项，逐音事件直接点名其中 93 项。audio → sources → files 保留 Git 对象摘要、索引与每曲引用次数。作曲、配器、演奏调度、空间反射和混音由项目脚本完成。

[影片拟音](../20_London/score/mise.py)按镜头合成雨水、鞋底、车辆与纸声等。[实时声音](../20_London/viewer/sound3.md)将 Joseph Sardin 的 [6 段 CC0 录音](../20_London/score/library/Ambience/README.md) 制成 84 个单声道脚步片段和 3 层双声道环境音，按天气、位置、遮蔽、朝向和步距与合成声混合。气候模式下方位与力度另取决于耳边气流。录音和音色库摘要见 audio → soundwalk。亦可由 [stroll.cpp](../20_London/video/stroll.cpp) 离线输出。两套声音均未使用 UCL 实地录音。

## 其他交付格式

- [Workshop](../17_Exports/London/Workshop/) 登记 Recital、Orchestra、Before the Call、Quad Clock、Air over the Portico、Wilkins。各工程的脚本、日志与摘要见 products → workshop。[乐池剖视台](../20_London/stage/index.html)使用 Orchestra 与 Before the Call 的几何和动作，并对齐对应曲目的 AAC 副本。[CPU 校核](../20_London/stage/checks.json)验证了 1008 帧的升降及 76 次钢琴击键。
- [分区交换索引](../17_Exports/London/index.json)有 34 件，[Field](../17_Exports/London/Field/index.json) 有 4 件。文件长度全部核对，逐件摘要保留在原索引。[转换说明](../20_London/exchange/README.md)列出 glTF 对材质及几何的简化。
- [Metal 导出器](../20_London/viewer/export3.py)使用漫反射图集、三张天空和运行时材质标签。标签与颜色见 [Bloomsbury](../20_London/viewer/build/bloomsbury/scene.json) 和 [East](../20_London/viewer/build/east/scene.json)。两区对应 2,174、176 项。两份母版都未打包的 mixed_brick_wall_Diffuse.jpg 也会进入实时查看器图集。转换会改变微表面、透明和程序纹理表现。

## 许可范围与待确认事项

[Poly Haven](https://polyhaven.com/license) 通用图像、VSCO 录音采样、字体、地理数据库与扫描人物各自遵循来源说明。清单的 rights 字段按本地档案记录对应范围。未找到将整套工程、剧本、原创曲目与全部第三方作品统一开放的声明。

准备公开发布前，请分别确认图版与实景照片的传播权限、NASA 与 NOAA 各原文件的转发条件、OSTN15 随附条款、演员肖像、UCL 和交通标记、展旗宣传文字与现代艺术作品的使用范围。署名不代表机构、演员或作者认可这次建模。

## 重建与核对

[重建说明](../20_London/Rebuild.md)与[环境锁定表](../20_London/requirements-apple.txt)记录工具链。建模使用 Python 3.13.3、bpy 5.2.5、NumPy、SciPy、Shapely、Pillow、fontTools 等。重提地图需要 osmium 与 pyproj，混音与编码调用 FFmpeg。原生应用另需 Apple Silicon、Metal 与 Xcode 命令行工具，乐池网页要求 WebGL 2。请保留 04_Scripts、08_Textures、19_Campus 与 20_London 的原相对路径。

London 的 67 个主模块按日志顺序登记。scenes → UCL_011 → layers → include 保留前九个基础模块之后的完整扩展参数。东区各输入的 SHA-256 单独保留在[生成记录](../20_London/east/logs/UCL_East_002.json)。重建时请使用新版本名。

在完整制作目录 PROJECT_UCL/20_London 下运行。第一条只读核对，第二条依据现有日志刷新本卷两个文件。两条命令均仅用 Python 标准库。

    python3 -B tools/asset_inventory.py --check
    python3 -B tools/asset_inventory.py

默认核对会比对原始日志、登记文件、关键输入摘要和文件长度。localSHA256 表示此次重算的小文件摘要，recordedSHA256 表示来源记录中的摘要，embeddedSHA256 表示先前从指定母版探针取出的编码字节摘要。默认核对会重读漫游的六段原始录音和音色库，不重读整套母版、地理栅格、GLB、乐器采样库或成品配乐 WAV 载荷。若要逐字节复核某个大文件，请将其 SHA-256 与清单或对应日志比对。
