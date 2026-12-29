# UCL · Bloomsbury 校园与城市图集

[打开离线地图](index.html)　[印刷两页地图](print.html)　[伦敦摄影图册](../London.html)　[模型分区](../../17_Exports/London/index.html)

当前图集依据 UCL_011 制作。268 个地点关联 23 个建筑分区和 224 条精选路线。可直接查看[全开乐池](index.html#p-bloomsbury-theatre-orchestra-pit)、[Huntley 壁炉](index.html#p-the-huntley-fireplace)、[剧院到露台的通廊](index.html#p-wilkins-terrace-link)与[南回廊花园桥下](index.html#p-south-cloisters-lightwell)。完整的 348 条 Bloomsbury 眼高路线与灯位指引在 [Field](../../17_Exports/London/Field/README.md) 中。

## 使用

在浏览器中打开 `index.html`，无需启动服务器。拖动或按方向键平移，滚轮、双指或加减键缩放。按 Home 回到校园。图层包含街区轮廓、道路、水面与绿地、Camden 市政树位置和部分街名。真北朝上，屏幕左下为米制标尺。

- **模型场景**标出模型里的相机位置，支持中文、英文、别名、机位号或分区号搜索。密集点位会随比例尺抽稀。同一位置有多个楼层时，用侧栏检索更可靠。搜索框在“全部类别”下跨三个索引查找。
- **机构轮廓**按地图标签与校方资料归类。点击一个有色轮廓可查看地图条目、估算高度、街址与关联视点。候选轮廓和机位分别保留，一个建筑可以对应多个室内外场景。
- **城市地标**用车站、花园和大型公共建筑定位。这里的 21 个地标不代表全部都做了精细建模。
- **相机路径**取摄影机轨迹的水平投影。金线表示相机行程，绿圆表示起点，绿方表示已有入口参考。滑块沿平面长度插值，楼梯、竖向视线、行走用时和曲线速度在二维图上无法还原。图上的长度和帧数取自模型导览记录。
- **剖面叠合**在日本庭园、学生中心、科学图书馆、考古学院、教育学院、25 Gordon Street、Lewis’s Building 的关联机位启用。选择最接近相机眼高减 1.62 m 的模型楼层，以同一平面变换叠合。七处共 31 张模型切片，可在 [楼层导览](../research/peacegarden_guide.html) 中逐层查看。切片取自项目局部建模阶段，局部构件会与最终总图略有差异。跨层轨迹可能投影在墙体或其他楼层之上。
- **模型分区**展示所属的主要 GLB 文件。多个模型区共同构成街道或室内时，打开分区页查看邻接文件。分区页面另有地标扫描配准和东校区参考。这里绘制的地理范围只涵盖 Bloomsbury 周边。
- **跨区复核**　UCL_011 的 16 个地点补有相邻分区或同名地点说明。[E28 讲堂](index.html#p-harrie-massey-lecture-theatre)的扇形座席、放映和演示空间位于 B11，Gower Court 和物理楼入口在 B12。原编号 186 指向[高尔街 66–72 号](index.html#p-college-hall)的 B17 西立面，保留原网址方便旧书签。B08 另有一处同名外景。详见[物理讲堂](../research/maps_faculty.md)和[高尔街建筑资料](../research/gower.md)。[跨区表](joins.py)随采集自动合入。单独运行可沿用地理底图、印刷稿和剖面，并刷新索引与网页。

可收藏 [主庭院](index.html#p-main-quad)、[主图书馆](index.html#p-main-library)、[日式庭园](index.html#p-japanese-garden)、[The Huntley](index.html#p-the-huntley)、[Phineas](index.html#p-phineas)、[科学图书馆](index.html#p-science-library)、[考古图书馆](index.html#p-archaeology-library)、[教育学院](index.html#p-ioe-institute-of-education) 或 [城市地标](index.html#city)。

## 印刷与坐标

| 图幅 | 纸张 | 图内正方形实地范围 | 纸上标尺 | 文件 |
|---|---|---|---|---|
| 01 London | A3 横向，1 ∶ 12,500 | 3,200 × 3,200 m，含边缘留白 | 500 m = 40 mm | [深色 PNG](London.png) · [浅色 SVG](London.svg) |
| 02 The campus | A3 横向，1 ∶ 3,000 | 768 × 768 m | 100 m ≈ 33.33 mm | [深色 PNG](Wilkins.png) · [浅色 SVG](Wilkins.svg) |

SVG 矢量稿宽 420 mm、高 297 mm。PNG 为 4200 × 2970，254 ppi。打印时关闭页眉页脚，使用实际尺寸。网格列 A–H 自西向东，行 1–8 自北向南。每张图 20 个编号，编号挪位时以引线端点判定格位。城市版的地标取地图轮廓代表点或中心，校园版取场景里的观察点。SVG 单独打开时，编号和边栏名称可跳回互动地图。

Wilkins 附近的本地原点为经纬度 −0.13369609°、51.52466016°。投影沿用 [工程坐标定义](../../02_GIS/transform.json)。X 轴真方位角 145.7°，Y 轴真方位角 55.7°。令 θ = 55.7°，图面向东 E = X cosθ + Y sinθ，向南 S = X sinθ − Y cosθ。输出 WGS84 时用局部每度米数线性换算。坐标用于场景浏览和比例校对，不具有测绘精度。

## 数据范围

[机构 CSV](institutions.csv) 含 214 个候选轮廓。选取规则见 [survey/tiles.py](../survey/tiles.py)。地图中的名称或运营方含 University College London、独立词 UCL，或建筑类型为 university 时入选。原始数据已剔除部分在建物、附属屋顶、极小轮廓与重复部件。下述计数按轮廓统计，不按院系或人员统计。

| 图层 | 数量 | 依据 |
|---|---:|---|
| UCL 相关标注 | 108 | 名称或运营方含 UCL，另有部分机构由校方地图、院系资料或校舍地址核对 |
| 医院标注 | 4 | 名称或运营方含 University College Hospital 或 University College London Hospital |
| 其他机构标注 | 70 | 其他运营方、可识别的机构名称或经该机构官方地图核对的建筑 |
| 归属待核 | 32 | 只有建筑类型、地址，或暂缺充分归属依据 |

标签不保证产权、当前使用、开放状态或全部 UCL 设施的覆盖。校区跨层共址很常见。例如果只按平面投影，日式庭园的相机会落在另一处设施的轮廓内，这只能说明平面叠合。街名依据在图幅内较长的线段排布，道路宽度、树冠大小和投影阴影作显示简化。测高可能混入树木、设备或庭院高度。

- [register.json](register.json) 提供场景、机构、地标、版本及相机审计摘要。模型地点 ID 以 `p-` 开头。地图建筑以 `m` 开头，负数代表 OSM relation，正数代表 way。绿地以 `g` 开头。图钉 `pin` 位于轮廓内，`xy` 为中心或模型相机点，单位米。模型三维点 `at` 保留 Blender 坐标。
- [geometry.json](geometry.json) 提供底图、道路、树位和路径。轮廓、道路、边界与相机路线的紧凑数组按 `[E×10,S×10,…]` 保存，单位分米。建筑记录形如 `[类别,估计高度×10,外环,内环…]`。街名位置与树木圆心、半径使用米。
- [plates.json](plates.json) 保留印刷取景范围、标号和格位。标号的 `xy` 与 `anchor` 以 2560 × 2560 的图内正方形左上角为零点，单位为原图像素。
- [audit.json](audit.json) 提供机位、切片、轮廓、可链接分区的数量和输出文件 SHA-256。相机层只纳入导览记录中的精选地点，剔除远景与审查未通过的相关路径。完整工程的相机数与地点数不同。

## 本地重建

在 `20_London` 运行，参数指向最终场景随附日志，并保留同名的 `_walk.json` 与 `_city_trees.json`。构建只用 CPU。印刷脚本默认采用 macOS 现有 Georgia、STHeiti、Menlo 以及项目 DM Sans 字体。Linux 可安装 Noto Sans CJK 和 DejaVu 字体。SVG 用系统字体，未嵌入商业字体文件。

```sh
PYTHON=../../.venv/bin/python
"$PYTHON" -B atlas/collect.py logs/SCENE.json
"$PYTHON" -B atlas/plate.py
"$PYTHON" -B atlas/build.py
"$PYTHON" -B atlas/check.py --release
node --max-old-space-size=180 atlas/browser_test.cjs
"$PYTHON" -B atlas/release_links.py
```

[本地链接复核](links.json)覆盖地图、印刷图、分区和轻量模型的相对路径、机位分区、切片及文件大小。最后一条命令需要详细模型、轻量模型和地图均已构建。外部来源链接不在离线检查范围内。

将 `SCENE` 换成 `audit.json` 中的 `master`。生成 HTML 前应先生成模型分区的 `index.json` 和楼层导览。有变化时，重建脚本只纳入实际存在的 GLB。测试检查城市轮廓与类别、CSV、深链、剖面、印刷坐标和图像。Node 使用嵌入页面的控制代码，在简化的 DOM 中遍历地点，测试触控、搜索和筛选。显示检查另用了关闭 GPU 的浏览器，在宽 393、768、910 和 1280 像素的视口核对。

## 来源与许可

- 城市轮廓、街道和用地数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0，通过 [Geofabrik Greater London](https://download.geofabrik.de/europe/united-kingdom/england/greater-london/index.html) 于 2026-12-14 的数据快照抽取。相关衍生地理数据同按 ODbL 1.0 提供。[项目来源记录](../survey/london.source.json) 保留原始地址和摘要。
- 估算建筑高度涉及 Environment Agency 2022 的 1 m [DSM](../survey/dsm.source.json) 与 [DTM](../survey/dtm.source.json)。Contains OS data © Crown copyright and database right。Camden 市政树数据 © [London Borough of Camden](https://opendata.camden.gov.uk/d/csqp-kdss)。Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- 学校机构与地名核对采用 [UCL 地图下载页](https://maps.ucl.ac.uk/downloads/)、[UCL Campus Map 第 1–2 页](https://maps.ucl.ac.uk/downloads/campus-map.pdf#page=2)、[Faculty of Brain Sciences 历史手册第 15 页](https://www.ucl.ac.uk/brain-sciences/sites/brain_sciences/files/fbs_ecr_handbook_2021-22.pdf#page=15) 和 [UCL Faculty of Engineering](https://www.ucl.ac.uk/engineering/biochemical-engineering/about)。另参考 [UCL Estates 校舍地址表](https://www.ucl.ac.uk/estates/our-services/area-facilities-management) 和 [Bartlett 空间目录](https://www.ucl.ac.uk/bartlett/about/our-locations-and-facilities)。逐条补证链接保存在机构清单的 `institutional_sources` 字段和地点 JSON 的 `references` 字段。校方资料用于名称与关联核对，未复用官方地图版面。
- 页面和 PNG 采用 [DM Sans / SIL Open Font License](../data/type/OFL.txt)。
