# 观众入场前

[独立舞台工程](<../../17_Exports/London/Workshop/Recital.blend>)　·　[配乐、MIDI 与版权](../score/README.md)　·　[剧院与咖啡厅](westend.md)

[完整剧院、乐池与升降动画](Pit.md)是新版舞台。短片第 15 个镜头从池座上空俯视两道弧线，经过谱架和鼓组，向下推进到暖灯下的三角钢琴。前面在校门听过的主题在这里找到乐器。上方的 Recital.blend 保留较早的琴体研究和原有低机位。下列独立复核数据来自这份舞台研究。

### 空舞台与演奏版

校园中的钢琴安静地留在原地。独立工程另做了一个键盘演示。打开文件后在 3D 视口按空格，时间线会从第 1 帧播到第 1,440 帧。音乐是打包在 Blender 文件里的 48 kHz 立体声母带，试听时请让应用允许声音输出。打开 Dope Sheet 或 Graph Editor 选择一个名为 Key 的物体可以修改旋转曲线。稳定的实时回放取决于设备，声音同步模式会略过来不及显示的画面。用 Camera 2057 查看键盘全景，2058 看斜向近景，2052 看交错的琴弦。

独立文件中另有可编辑的 1815 摄影机。请设为 1,920 × 816，帧 1,117–1,224。它与正片共用运镜和灯光关键帧。这里抽出了舞台和台口，周围不含观众席、街道或天空。校园合集中保留整个剧院。导入到其他文件时可以在 Asset Browser 里寻找 Concert grand 和 Light and drapes。若需要灯具对应的实际光源，再追加 31 Dimmer rack 集合。钢琴资产的实例原点在琴键一端的地面高度。

### 参照与界限

- [Bloomsbury Theatre Technical Specifications，2026 修订版 K](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=7)记录了台口、升降前台与黑色舞台面。[灯光设备](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=8)供确定灯具种类和规模。[布景与乐器](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=10)注明大剧场用琴需要租借。舞台上的琴、帷幕位置和光色是本片的一次设台方案，不能据此认定学校常备有这台琴。
- [剧院的图像导览](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=8)、[建筑师 Nicholas Hare](https://www.nicholashare.co.uk/projects/view/bloomsbury-theatre)和[剧院顾问 Charcoalblue](https://www.charcoalblue.com/portfolio/bloomsbury-theatre/)提供了场所背景。模型里有两片台口饰面、四对侧幕、面幕、黑色后幕、吊杆、扬声器和四道灯杆上的 44 件灯具几何。七盏使用 Cycles 聚光灯，八盏矩形光源描出幕褶、台口和琴身轮廓。灯具功率属于渲染参数，无法直接换算到剧院控制台。
- 琴体参照[音乐会三角钢琴的公开外廓尺寸](https://uk.yamaha.com/en/musical-instruments/pianos/products/grand-pianos/cfx-02/specs.html)和[弦列原理](https://www.yamaha.com/en/musical_instrument_guide/piano/mechanism/mechanism004.html)。原创外形和弦列约 1.60 × 2.75 米，开盖高约 1.99 米。有 52 个白键、36 个黑键和 228 根弦，分别为 9 组单弦、18 组双弦和 61 组三弦。低音区采用交叉排弦。弦径、铸板、琴桥、轮架与琴凳为视觉近似。键盘有可转动的支点，没有完整的击弦机、阻尼器和实时声学求解器。
- 本片音乐采用 [VSCO Community Edition](https://versilian-studios.com/vsco-community/) 的声音样本，包括立式钢琴。镜头中的三角钢琴是视觉布景。独立文件的琴键由同一份曲谱的两条钢琴声部驱动，攻击点计入音源的 7.4 或 12 毫秒预留。手指松开和回弹有艺术处理，延音保留在音轨中。

### 复核

[琴体检查](../logs/recital_verify.json)统计琴体和琴凳 16,121 个源多边形。检查覆盖退化面、闭合边、弦列边界、琴体包围和漫游轨迹。舞台步行段的折线距琴和凳的平面凸包最近约 1.75 米。此距离只用于虚拟摄影机。

[保存后复查](../logs/recital_open.json)在重新载入文件后逐一评价全部 198 次击键，29 个不同音高。键端行程约 7.88–9.79 毫米。另查声音有打包、资产标记、灯光动作和全部 108 个镜头位置。可查看[琴体几何](../tests/PianoReview.jpg)、[第一轮灯光](../tests/LX1_1216.png)和[调整后的机位及曝光](../tests/LX2_1216.png)。第二轮改为较窄的末端焦距，调低视线，增加正面聚光强度，降低两翼漏光。

在 20_London 下运行，使用工程中的 Python 环境。第一行只做几何检查，第二行会重新生成独立工程并检查。第三行仅输出局部试拍。

```sh
../../.venv/bin/python tools/recital_test.py --sample 2
../../.venv/bin/python tools/recital_shop.py --save
../../.venv/bin/python tools/recital_shop.py --width 960 --spp 12 --suffix recital_look 1117 1216 2050 2052 2058
```

蓝图在 [architecture/recital.py](../architecture/recital.py)，灯光时间由该文件的 lighting 指定。[曲线发生器](../score/pianola.py)仅用于独立工程。
