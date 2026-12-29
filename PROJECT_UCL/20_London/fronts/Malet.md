# Malet Place　·　从厂房到语言实验室

[独立 Blender 工程](<../../17_Exports/London/Workshop/Malet Place.blend>)　·　[四个 Cycles 镜位](../tests/FordReal.jpg)　·　[同机位对照](../tests/MaletCompare.jpg)　·　[西立面](../tests/FordA.png)　·　[通风砖与窗扇](../tests/FordD.png)　·　[Byng Place 扇形气窗](../tests/FordE.png)　·　[独立 GLB](<../../17_Exports/London/Workshop/Malet Place.glb>)　·　[模型检查](<Malet Place.json>)

从 Torrington Place 门楼向北转，右侧的楼高先降下去，再升起来。旧版把这里的三个大学建筑轮廓统一处理成四层排屋。按 1931 年总图、历史照片和现在的屋顶高程，新版把它们拆为一座旧厂房、一条低连接体和一对面向南边的排屋。对照页左右两列使用同样的相机，保留同一片铺装、树木和大门。只更换街边的三座体量。以上快速检查图由几何光栅器计算，供看体量与构件。

## 地址复核

[原始测点与投影结果](<Malet reference.json>)保存了图号、图上位置、基准点、现代地块和屋顶抽样分位数。图上边线以手工取点方式读取，重叠度为交集面积除以并集面积。使用 Torrington Place 西南角对齐街道，依据印刷的 60 米标尺定比例。数据来源见[环境测量](../CORE.md)。

| 地址与记录 | 依据 | 新模型采用的解释 |
|---|---|---|
| A107 · 1–4 Malet Place | [Survey of London 图 143](<https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=231>)标有 U 的旧厂房轮廓与 OSM [591527747](https://www.openstreetmap.org/way/591527747) 的重叠度为 0.838。另两栋为 0。[第 214 页与图 144](<https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=233>)给出沿革、旧名和增层后的西侧照片 | 约 29.73 米的沿街面采用旧楼两层与 2005–06 年加层，保留较窄的梯间。描出凹进的窗洞、门平台、钢窗、上下错位的窗扇、通风格、后部折角和压顶。屋顶 196 个有效采样的相对高度中位数约 11.73 米 |
| 后部连廊 | [图 160 前后文字](<https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=258>)与 [AccessAble 建筑导览](https://www.accessable.co.uk/ucl/ucl/access-guides/torrington-place-33-35)记录两处之间的连接。[591527748](https://www.openstreetmap.org/way/591527748) 只有 35 个内部采样，中位高约 5.73 米，差异较大 | 体量用低处和退台两段来近似。玻璃分格与屋面采光带属推定。此处不另算一栋独立教学楼 |
| 33 与 35 Torrington Place | [Historic England 1379008](https://historicengland.org.uk/listing/the-list/list-entry/1379008) 登记坐标 TQ 29706 82102 按 OSTN15 转到本地约 (231.749, 2.098)，落在 [591527749](https://www.openstreetmap.org/way/591527749)。参照 [1986 年街角照片](<https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=236>)与[建筑沿革](<https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=257>) | 南向四开间与侧向两开间。首层浅灰粉刷墙，连排铸铁阳台，砖券和两种侧门。东侧一扇为盲门，另一扇有带辐条的气窗。屋顶 82 个有效样点中位高约 13.69 米 |

地块与地址的对应有交叉证据。旧图和新图相隔近一个世纪，边线与进深不等于现场测量。屋顶来自英国环境署 1 米综合地表与地形高程之差。低窗、窗宽、坡度、改修色差、植栽与设备细部为摄影参考下的估计。独立模型保留局部地下室的外部轮廓，在校园中保留了原有街道高程。没有把通道和办公室内部推测为实测房间。

## 可编辑性

校内公制坐标从 (189.457, −2.455) 起沿街转约 −0.53°，GLB 带场址变换。包含 48 种材质，窗组件与侧立面可独立编辑。另一个版本的同址模型不应叠加。旧卷 `UCL_011` 中用作背景的排屋和它的原始导出保持原样，早期影片、模拟与扩展场景需按各自版本查阅。

从 `20_London` 运行，先按[街面工作室](README.md)编译 envelope 和 stone。切片使用原始 011 版本，代码检查 32 个被替换的数据包和边界。临时文件只用于布置周围街面。

```sh
PY=../../.venv/bin/python
"$PY" -B fronts/malet_survey.py --check
tmp/Fronts/envelope viewer/build/bloomsbury/scene.ucl tmp/Fronts/ford.bin 189.457 -2.455 219.182 -2.729 -16 61 -10 18 -4 25
"$PY" -B fronts/ford.py
"$PY" -B fronts/compare_malet.py
"$PY" -B fronts/archive.py ford
node exchange/khronos.cjs "../17_Exports/London/Workshop/Malet Place.glb"
"$PY" -B fronts/workshop.py ford --build --images 2141 2143 2146 2152 --metal
```

© [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，衍生地理数据按 ODbL 1.0 使用。高程来源为 Environment Agency，OGL v3。字牌使用 DM Sans，OFL。历史照片和原图仅供研究，不作为楼体纹理。
