# London · 静态 glTF 2.0 导出

[打开分区预览](../../17_Exports/London/index.html) · [地点与组件对照](../../17_Exports/London/README.md) · [轻量模型与现场配准](../../17_Exports/London/Field/README.md)

本工具从制作 Blender 工程所用的几何生成器重新构建静态网格，直接写入标准 GLB。B01 至 B25 覆盖 Bloomsbury 重点建筑与街道，L01 至 L06 补外围城市，E01 至 E03 覆盖 UCL East。每份包含所需图像，无需网络或解压扩展。分区编号与固定机位、路径编号彼此独立。

## 导入与合并

Blender 中依次导入需要的 GLB，保持默认单位。多个分区可共享同一空场景。若只想发一份组合文件，可在含有 `.venv` 的工作区运行以下命令。合并只用 Python 标准库，每次先核对原件 SHA-256，保留共享实例关系，不覆盖已有输出。输出路径放在分发目录以外。

```sh
.venv/bin/python PROJECT_UCL/20_London/exchange/combine.py B01 B02 B04 -o MainQuad.glb
.venv/bin/python PROJECT_UCL/20_London/exchange/combine.py B05 B06 B07 -o LibraryGarden.glb
.venv/bin/python PROJECT_UCL/20_London/exchange/combine.py E01 E02 E03 --local-east -o Stratford.glb
```

确认目标查看器按节点层级读取根节点矩阵。若把主楼和花园合并，但未加载庭院及翼楼，局部外墙和地面会留空。先查看目录中的相邻分区再决定加载范围。函数逐段复制原二进制缓冲，但共享原型只在各源文件内部复用。浏览器查看时建议分区按需加载。

## 坐标

- 每单位一米。GLB 使用右手 Y 轴向上。若 Blender 点为 `(x,y,z)`，glTF 位置写为 `(x,z,-y)`。原生导入器会恢复这一约定。
- B 和 L 沿用 Wilkins 前排柱轴中点附近的局部参考，原点经纬度约为 `(-0.133696093, 51.524660162)`。本地 Blender +Y 相对真北向东偏转 55.7°。换成 glTF 坐标，真北为 `(-0.8260982945, 0, -0.5635260489)`。精确值见 [transform.json](../../02_GIS/transform.json)。
- E 的顶点仍在以 `(-0.011, 51.5384)` 为原点、东 +X 北 +Y 的 Stratford 局部场地。为了在同一场景放入两校，详细 E 文件在根节点执行一次绕 glTF Y 轴旋转 55.7°，再平移约 `(3535.86293, 0, -7896.07043)` 米。完整列主序矩阵见 [index.json](../../17_Exports/London/index.json) 中的 `localEastToGlobalGlTF`。直接使用 E 分区时不要二次施加。
- 使用 `--local-east` 会撤除东区外层变换，使其与原始东区工程、Field 模型的原点一致。此选项只接受 E 分区。Field 的两个校区各用独立原点，有利于手持扫描比较和小设备显示。
- 两校间的相对平面位置按现有每度米数近似。各校地面标高独立，没有跨城区的连续地形或统一高程复原。不可用于工程放样。花园和学生中心的高差衔接详见[日本庭园说明](../research/PeaceGarden.md)。

## 网格、实例与材质

`west.py` 遵循 `studio.py` 建造顺序，先替换旧占位体，再依序构建细节层，运行 `after_geometry()`。城市地形和街廓用下一进程单独生成，读取本轮的占地与道路排除清单。东区重新运行 [build_east.py](../east/build_east.py) 同一组建筑与补充层。生成器中的 Blender 材质钩子仅属于原工程，本工具不触发 Blender 或 GPU。

- 场景层级按源集合名建立。共享原型只存一份几何，按位置、旋转、缩放创建节点，可以嵌套。原始放置数与最终节点数统计口径有别。实例展开后得到的 `placedTriangles` 可能比文件实际存储的 `triangles` 高出许多倍。
- `topology.py` 处理三角形、四边形和投影多边形，移除退化三角形，保留平滑法线和必要的 UV 接缝。平面批次可由标准查看器生成面法线。源四边形面数、三角网格的边界分裂顶点和几何字形应分别统计。
- Primitive 的 `extras` 保留源批次、源面数以及省略的倒角宽度等信息。交通、行人按静态初始布置导出。未固化 Blender 倒角修改器、程序材质节点、天气与体积光、镜头、刚体或动画。个别标识的轮廓和字距有近似，原字符串随 mesh 的 `inscriptions` 保存。碑体上的日文是原始三维字形。地形街区门窗的 `source_osm` 记录源轮廓标识，关系使用负号。
- 原调色板转为线性颜色，按材质名称近似选择金属性、透光、粗糙度和自发光。一部分石、砖、树皮等采用局部投影的压缩明度与粗糙度纹理。印花织物沿原网格布 UV。Marshgate 的地球装置合并海陆色与云层并重建经度接缝。用材质预览查看，避免把默认灰色实体显示当作材质丢失。
- B06 采用九月可见性，排除日本庭园 9 个春花批次，原始 Blender 工程可以切换。
- `Field` 另行对模型简化，以大构件和眼高路线为主，细面会缺失。其标记仅指示设计中光源的瞄准方向。现场配准、独立误差点和模型边界见[轻量版说明](../../17_Exports/London/Field/README.md)。

### 近景材质

[近景材质表](bloomsbury_materials.py)为 18 组调色板保留基础色、金属性、粗糙度、混合透明度和发光色。其中 638 项直接取自源码声明，另有 20 项用于庭院停放的自行车。单个分区只写入实际用到的材质。原始参考和拍摄角度见[学习空间](../research/Learn.md)、[学生会](../research/Union.md)、[Gordon Street 入口](../research/westend.md)和[剧场陈设](../research/Recital.md)。

| 场所 | 保留的区别 | 限制 |
|---|---|---|
| B02 回廊窗及屋面 | `wcGlass`、`wcGlass2` 和 `wcSheet` 与旧格窗使用相同透明近似。铜锈区的金属性低于锌皮 | 原场景玻璃波纹和雨水变化未烘入 |
| B05 Flaxman、Donaldson | 区分雕塑石膏、金箔、阅览桌书写面、钢网和灯具。`gcMirror` 金属性 0.955，粗糙度 0.057 | 镜面倒影依赖查看器的环境贴图与反射功能 |
| B07 Student Centre | 石面、橡木坐席、扶手、金属支架、红色织物、楼梯灯 | 采用中间粗糙度，未移植 Blender 中逐像素的矿物颗粒 |
| B10 [Waterhouse](../research/cruciform_waterhouse.md) | 病房、门房和老虎窗的玻璃区别于砖、模制陶土、氧化铅与板岩 | 采用分档透明程度，未模拟玻璃内部折射 |
| B11 [Huntley](../research/Union_23.md) | 111B 两扇后窗下半部为 `ubEtch`，上半部为清玻璃。前立面和阁楼的暗色衬底 `ubGlaze` 保持不透明。银器、铸铁、釉砖、皮革分别设置 | 下窗以粗糙度 0.476、不透明度 0.429 模拟隐私玻璃。磨砂范围及工艺待现场确认 |
| B13 Bloomsbury Theatre | 雨篷主体使用 0.22 混合透明度，蓝色发光边与正面金属字分开。琴身、琴键、弦钉、琴桥、绒幕和舞台灯分别设置 | 静态玻璃不计算边缘扩散。演奏会布景、窗扇和标识以生成状态保存 |
| B13 [乐池](../research/Pit.md) | 四块鼓组隔声屏 `pitShield` 采用 0.127 混合不透明度，金属底座 `pitGlassFeet` 单独着色。琴背漆木、铜管、镍银、弓毛、谱纸各有不同表面 | 键盘显示屏与吉他设备上的罩片模拟为有色高光面。薄层清漆、透光模糊和微划痕未烘入 |

核心 glTF 发光色限于 0 到 1。灯具的明暗关系作压缩近似，不能用作照度测量。透明的前后排序由查看器处理。轻量版按面色合并，不保留这套精细材质。以下独立检查读取调色板源码，核对 658 个键、11 个透明项和 46 个自发光项。

### 乐池与 Lewis’s 的独立复核

在 `PROJECT_UCL/20_London` 下逐行运行。每条命令只检查一个局部或一组数值，不写 GLB，也不调用 Blender。若附加 `--master logs/UCL_011.json`，须使用实际总账文件名。

```sh
py=../../.venv/bin/python
"$py" -B exchange/material_check.py
"$py" -B exchange/pit_check.py pit
"$py" -B exchange/pit_check.py union
"$py" -B exchange/pit_check.py keys
"$py" -B exchange/pit_check.py strings
"$py" -B exchange/pit_check.py matrix
```

- B13 导出乐池全开的静态布景。池座 341 席，楼座 132 加 24 席，共 497 个独立位置。可移动的 A、B 两排已撤去 48 席。剧场名称、布景和设备的数目对应模型的这个状态。切换升降台、换景及演奏控制留在 Blender。
- 折叠座椅共用四个原型。乐池摆放 17 把演奏椅、琴凳、备用凳、17 套带灯谱架、另一个空托盘和 18 份乐谱。七类乐器原型共 13 套，分为键盘 1、鼓组 1、吉他 2、小提琴 2、大提琴 2、圆号 2、木管 3。乐器布局为舞台设计。场地资料和推断范围见[乐池](../research/Pit.md)、[键盘与鼓组](../research/PitKeys.md)和[弦管](../research/PitStrings.md)。
- B11 对照 111A、111B 和 111C 三间，检查窗扇、窗玻璃、壁炉装饰、奖杯、桌椅和座榻。房间和楼梯之间的对应依据见[23 号的复核](../research/Union_23.md)。
- 写出之前从几何生成器取清单，写出之后从主场景根节点逐层读取可达网格。两次核对共享原型、变换、分组、各材质的源面数及所选玻璃参数。摘要和 SHA-256 存入 GLB 的 `asset.extras.showcase` 与 `index.json` 对应分区。变换以 glTF 列主序计算，分量四舍五入到小数点后七位。此摘要用于发现导出遗漏，与实测位置精度无关。文件整体另有 SHA-256。
- `pit`、`union` 还用缺座位、缺窗扇、缺乐器或缺面板的输入检查是否会报错。`keys` 和 `strings` 单独检验三角化、索引与法线。`matrix` 对照 2,048 组位置、姿态与缩放。实际 GLB 的容器、存储和第三方读取仍需运行下方交付检查。

## 重建

以下命令从 `PROJECT_UCL/20_London` 运行，使用项目 Python 环境。构建过程使用本地 GIS、地形、贴图、字形与来源脚本。测试环境为 Python 3.13.3、NumPy 2.5.5、Shapely 2.2.0、SciPy 1.18.1、Pillow 13.0.0、fontTools 4.69.1。其他依赖跟随原校园生成器。普通导入与静态预览不需要这些工具。额外的节点验证使用 Node.js 24、锁定的 gltf-validator 和本地 Three.js。离线轴测图重建另需提供 C11 编译器的 `cc`。建议用工作副本操作，完整构建会在原交付目录原子替换校验通过的同名文件。

总工程和西区导出使用 [sets.py](../sets.py) 的 `LONDON` 顺序。选择 `logs` 中带 `modules`、`layer_delta`、`district`、`terrain` 及 `tracks` 的那份总账。正式交付对应名称可在 [audit.json](../../17_Exports/London/audit.json) 的 `ledger.Bloomsbury.name` 查到。下例用现有交付自动找到对应日志，尚无交付时改用 `master=logs/你的总工程名.json`。

```sh
py=../../.venv/bin/python
master=$("$py" -c 'import json; print("logs/"+json.load(open("../17_Exports/London/audit.json"))["ledger"]["Bloomsbury"]["name"]+".json")')
"$py" -B exchange/build.py east
"$py" -B exchange/build.py west --master "$master"
"$py" -B exchange/build.py district --master "$master"
"$py" -B exchange/validate.py
node --expose-gc exchange/khronos.cjs
"$py" -B exchange/audit.py --master "$master"
node --expose-gc exchange/load_check.mjs
"$py" -B exchange/catalogue.py
node exchange/catalogue_check.cjs
"$py" -B exchange/lite.py east
"$py" -B exchange/lite.py west --master "$master"
"$py" -B exchange/validate.py ../17_Exports/London/Field/*.glb
node --expose-gc exchange/khronos.cjs --field
node --expose-gc exchange/load_check.mjs --field
"$py" -B exchange/audit_field.py --master "$master"
"$py" -B exchange/align_test.py
"$py" -B exchange/field_card.py
node exchange/field_card_test.cjs
"$py" -B exchange/fit_controls_test.py
```

同一时刻只运行一个构建器。请先完成 west 再运行 district，二者通过 `district_plan.json` 衔接。内存限制由 `spool.py` 分批将已完成网格转入临时文件，因此磁盘需要额外周转空间。仅清点时可使用 `--inventory`，只要局部检查可使用 `--only B01,B06 --out /tmp/QuadProof`。这两种方式也会重写当前的城市排除计划，请在正式构建前重跑 west。没有原总账时可在生成详细分区时省略 `--master`，但无法完成生成版本一致性核对，也不能生成可信的西区路径叠层。

## 检查结果的含义

1. `validate.py` 核对容器、字节偏移、索引、坐标、法线、图像解码、节点无环性、实例展开量和保守边界。它只检查本工具生成的静态 GLB 子集。
2. `khronos.cjs` 使用 [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator) 独立读取每个已登记文件，按错误、警告、提示、信息分别计数。任何错误、警告或截断都会导致命令失败。格式依据为 [glTF 2.0 规范](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)。
3. `audit.py` 用哈希把交付文件、验证版本和清单绑定起来，核实构建批次的数量、分层增量和街区计数，抽查十二根共用柱网、印花织物、Donaldson、Graduate Hub、日式庭园、学生会、数学系、地球纹理与街区实例来源。与总账比较的是文字烘焙、三角化之前的统计，并非逐顶点比对 Blender 修改器执行后的网格。
4. `load_check.mjs` 用本地 [Three.js GLTFLoader](../tools/transcode/package.json) 在 Node 中解析主楼、图书馆、庭园、学生中心、十字楼、学生会、剧院、东区两栋和城市地形，额外检查全部轻量文件。这里读取图像尺寸和网格属性，不执行浏览器 GPU 绘制。
5. `catalogue.py` 直接读取最终 GLB，按文件哈希缓存三角网格的轴测图，`--refresh` 强制重画。工具使用面片色与深度缓存，目的是看清组件的覆盖关系。离线目录的检索、链接、选区和合并命令用模拟 DOM 检验。若需恢复可选 Node 包，可分别在 `exchange` 与 `tools/transcode` 执行 `npm ci --ignore-scripts`，初次会访问存储库。

## 离线配准

[现场对照页](../../17_Exports/London/Field/align.html) 为 Marshgate 朝河入口与日本庭园双面碑各提供八个模型角点。`field_card.py` 调用两栋的局部几何，绘制四幅轴测图并将点位投影到图上。交付文件存在时，脚本会逐点比对 E02 或 B06 文件中的局部网格顶点。微小浮点差仅反映模型内部舍入，不能解释实际建筑偏差。

`align.py` 使用去中心化点对的奇异值分解。网页的 `fit_controls.js` 独立求解单位四元数。两者都只使用指定拟合点，排除镜像，默认保留米制尺度。`fit_controls_test.py` 用 64 组确定性模拟数据交叉核对位姿、统一尺度、逆矩阵、glTF 轴序和独立检查误差，包括平面点、量纲跨度及带噪声的输入。`field_card_test.cjs` 还检查四幅图中的 16 个点、演示数据的 12 mm 留出偏差、表格跳过、导入与下载、错误输入等交互逻辑。交互测试使用模拟 DOM，不覆盖具体显示器或手机浏览器上的排版。

## 依据与署名

- [主工程研究说明](../CORE.md) · [城市资料与地形](../survey/) · [东区说明](../east/README.md) · [主庭及北向](../../02_GIS/README.md)
- [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。© Environment Agency 2022。Contains OS data © Crown copyright and database right，见 [Open Government Licence 3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)。
- 表面明度与粗糙度来自项目存档的 [Poly Haven](https://polyhaven.com/) CC0 贴图。轮廓来自 Shippori Mincho，版权及 [SIL Open Font License 1.1](../../17_Exports/London/OFL.txt) 随包。碑文与现场照片依据见[庭园研究](../research/PeaceGarden.md)。
- 地球表面来自 NASA/Goddard Space Flight Center Scientific Visualization Studio，Reto Stockli (NASA/GSFC)，NASA Earth Observatory 的 [Blue Marble](https://svs.gsfc.nasa.gov/2915) 与 NOAA Climate Prediction Center 的[云层资料](https://svs.gsfc.nasa.gov/4439)。此模型未获学校、艺术家或上述数据机构认证。
