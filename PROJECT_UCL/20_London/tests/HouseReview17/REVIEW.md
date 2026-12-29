# Bloomsbury Theatre 复核资料与运行顺序

这组资料针对 C8 楼座、Horseshoe 2807 成图和剧院导览照片。用法和限制见下文，各部位的修正依据见 [README.md](README.md)。程序只读取原工程和图纸，写入本目录内的推算结果。没有 Blender 运行依赖，也不生成模型或动画。

## 按来源区分证据

| 内容 | 直接依据 | 需要推断的部分 |
|---|---|---|
| 侧廊和平面 | [Camden 图纸第 3 页](https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=3)、[第 5 页](https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=5)的向量、弧线、踏步线和楼座标高 | 构件身份、短断线连接、每级约 0.14 m 的等高解释 |
| 座椅与护栏 | [座椅指南第 2 页](https://www.bloomsburytheatre.com/sites/default/files/2026-05/Our%20Seats.pdf#page=2)的椅背、旋转底座和中央通道说明 | 轴心、朝向、弯管造型与遮挡 |
| 成像 | [剧院导览第 7 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=7)和[第 8 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=8) | 相机参数、侧廊下降量、主观材质建议 |
| 台口与音响 | [技术手册第 7 页](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=7)、[第 9 页](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=9)和[设备厂商的安装记录](https://emacoustics.co.uk/bloomsbury-theatre-re-opens-with-halo-c-from-em-acoustics/) | 对称墙位、三组箱体的具体位置、朝向和可见轮廓 |

## 源文件与复算

保留目录相对位置 `20_London/tests/HouseReview17/`。发布源包可只含本目录的 .py、.json 和 .md 文件。原始 PDF、照片、局部比对图和缓存 .npz 都不要求入包。所有 JSON 均可直接读。要复算，使用含 NumPy、SciPy、Pillow 的 Python 3.11 或更新版本。重新提取 PDF 线段还需要 pypdfium2。不同机器可将下列 python3 换成相应的解释器路径。只在本地测算，不会自动下载或外发。

在 `20_London` 根目录按下列顺序执行。已有输出会写回同名 JSON。项目版本应与本次复核所用的 C8 代码一致，保留 `tools/seating16.py`、`tools/chamber_profile16.py`、`research/pit_fit.json` 及其依赖的 `fronts` 模块和 `theatre16_arc.json`。代码路径均由脚本所在目录相对定位。

| 顺序 | 命令或模块 | 输入与输出 |
|---:|---|---|
| 1 | `python3 -B tests/HouseReview17/plan17.py` | 可选。需要相同 SHA-256 的 `tests/Before15/circle16.pdf`。重取第 5 页的 [Slips.json](Slips.json)。无 PDF 时直接使用已保存的 JSON。 |
| 2 | `axis.py` | 由下一步自动导入，保留初测投影和坐标变换。单独运行只打印旧试算，最终取值以步骤 3 为准。 |
| 3 | `python3 -B tests/HouseReview17/circle17.py` | 读取 C8 和 Slips.json。重算 [CircleCamera.json](CircleCamera.json)、[Drops.json](Drops.json)。脚本内含照片像素控制点、网址和原件散列。有原件时校验，无原件时从控制点复算。 |
| 4 | `python3 -B tests/HouseReview17/pivots17.py` | 由步骤 3 取建筑机位，检查平面上的旋转轴位置，写 [Pivots.json](Pivots.json)。 |
| 5 | `python3 -B tests/HouseReview17/portal17.py` | 可选。需要步骤 1 的相同 PDF 及步骤 3 的机位。复核台口两侧直线和乐池肩部，写 [Portal.json](Portal.json)。无 PDF 时沿用已有结果。 |
| 6 | `python3 -B tests/HouseReview17/sound17.py` | 由步骤 3 的相机和技术资料估算音响箱体的投影范围，写 [Sound.json](Sound.json)。无须原照片。 |
| 7 | `python3 -B tests/HouseReview17/light17.py` | 独立可选。必须有 `tests/Theatre16-VS-07-104.jpg` 和 `proofs/Halls/Horseshoe/Horseshoe 2807.png`，仅重算 [Light.json](Light.json)。没有原图时使用既有取样。 |

缺少实拍与图纸的源包仅需按 3、4、6 的次序运行。若只想看音响推导，有 CircleCamera.json 即可直接执行 6。没有任何一步需要另外启动渲染。

## 音响的数量与外形

设备清单以场馆 Rev K (003) 为准。下表单位为毫米，尺寸按 Blender 的宽、深、高排序，与厂商网页上的高、宽、深顺序不同。点击型号可核对原厂资料。

| 位置 | 型号 | 数量 | 宽 × 深 × 高 |
|---|---|---:|---:|
| 池座左右及中心 | [HALO-C](https://emacoustics.co.uk/docs/products/halo-c/) | 3 + 7 + 3 | 492 × 400 × 216 |
| 落地低音箱 | [EMS-118](https://emacoustics.co.uk/docs/products/ems-118/) | 2 | 590 × 650 × 635 |
| 台前补声 | [EMS-61](https://emacoustics.co.uk/docs/products/ems-61/) | 4 | 195 × 208 × 368 |
| 楼座左右 | [EMS-129](https://emacoustics.co.uk/docs/products/ems-129/) | 2 | 380 × 364 × 622 |
| 楼座补声 | [EMS-81X](https://emacoustics.co.uk/docs/products/ems-81x/) | 2 | 262 × 261 × 462 |
| 舞台返听库存 | [M-10](https://emacoustics.co.uk/docs/products/m-10/) | 6 | 560 × 400 × 297 |

厂商的早期安装文章称楼座左右为 [EMS-126](https://emacoustics.co.uk/docs/products/ems-126/)，场馆手册为 EMS-129，两个型号外包尺寸相同。资料表内保留旧型号、数量设为 0，避免额外生成两只。舞台返听数量随演出变化。HALO-C 侧销外宽约 524 mm，造型时按箱体 492 mm 及两侧五金分别建模。

## 从照片估计的布置

[Sound.json](Sound.json) 的 `catalogue` 记录公开规格与数量，`suggestions` 记录建模近似值。模型局部 XY 加上 (−2.018, 75.457) 得到世界位置，Z 直接使用。以负 X 一侧的照片做估算，另一侧按舞台中心线镜像并反转水平朝向。

| 对象 | 视觉中心坐标，米 | 依据和限制 |
|---|---|---|
| 7 节中央阵列 | (0, −2.19, 10.30) | 中央暗轮廓上端有遮挡，两侧轮廓拟合松于下方小阵列。 |
| 单侧 3 节阵列 | (−5.84, −1.73, 4.62) | 末段侧廊下方的暗轮廓约在照片的 (679,398) 至 (703,428)。原来 Portal.json 中单箱估算只保留用于对照。 |
| 单侧低音箱 | (−6.84, −1.85, 2.6555) | 中心高度来自既有侧地坪 2.338 m 加半箱高。平面上兼顾旧 C8 墙和乐池侧缘。 |

三组位置依据照片轮廓和模型几何估算。计算用矩形外包体，未模拟透视遮挡、阵列弯曲和所有硬件。阵列的单节间距暂取 0.220 m 作为画面近似。构造仅供三维视觉重建，实际吊装、载荷和声场均没有在此核验。最终相机拍摄需另做网格相交和遮挡检查，尤其注意 E 排前景、末段楼座底面和乐池边缘。
