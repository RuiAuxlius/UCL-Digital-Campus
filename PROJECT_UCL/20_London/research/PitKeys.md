# Bloomsbury Theatre 乐池 · 键盘与节奏组

这套乐器按音乐剧演出前的排练场景设计。Bloomsbury Theatre 的升降平台、台口和座椅布置见 [平台几何](../architecture/pit_shell.py) 和 [平面核对记录](pit_fit.json)。这里的乐器选型、位置、颜色、灯号和接线属于演出美术设计。没有现场清单可以确认剧院常备这些设备，所有乐器均为原创静态网格。实际音乐与演奏数据由主工程处理，旋钮、琴键和鼓皮不响应播放。

## 导入和摆放

[生成器](../architecture/pit_keys.py) 公开 `PALETTE` 与 `kits()`。在主工程合并 34 种 `pk` 色号后调用 `kits()`，即可通过现有 `geo.instance` 放置。每个原型用 `geo.prototype` 注册一次，按材质和平滑属性合批。重复调用保留现有原型、活动组与父原型。没有嵌套实例、字体、外部贴图、额外场景灯或依赖下载。

```python
import geo, pit_keys
pit_keys.kits()
geo.instance('Pit • Keys',   (0, 0, 0))
geo.instance('Pit • Drums',  (2, 0, 0))
geo.instance('Pit • Guitar', (4, 0, 0))
```

上例是三个相隔两米的检查位置。正式布局由 [pit_play.py](../architecture/pit_play.py) 放置。表中 XY 为各原型的局部边界，Z 从地板 0 起算，单位为米。

| 原型 | X | Y | 最高点 | 朝向 |
| --- | --- | --- | ---: | --- |
| Pit • Keys | −0.73920 至 0.68650 | −0.29750 至 0.31539 | 0.88300 | 琴手坐在 −Y 侧，面朝 +Y |
| Pit • Drums | −0.69280 至 0.81559 | −0.75100 至 0.67211 | 1.27363 | 鼓手面朝 +Y，含鼓凳 |
| Pit • Guitar | −0.44234 至 0.46502 | −0.22439 至 0.20383 | 1.08350 | 弦面和音箱朝 −Y |

| 原型 | 乐池用量 | 原型多边形 | 占这三件的份额 | 三角化后 |
| --- | ---: | ---: | ---: | ---: |
| Pit • Keys | 1 | 15,546 | 24.35% | 35,768 |
| Pit • Drums | 1 | 29,839 | 46.74% | 69,210 |
| Pit • Guitar | 2 | 18,451 | 28.90% | 38,708 |
| 独立网格合计 | 3 个原型 | 63,836 | 100% | 143,686 |

独立网格共有 83,792 个顶点，占 80,000 面预算的 79.8%。当前乐池有四组摆放，第二套吉他和音箱共享原型。若将实例全部转为独立网格，折合 82,287 个多边形或 182,394 个三角面。统计限本模块，琴凳、谱架、乐谱、鼓垫、挡板和公用线束由相邻模块负责。

## 尺度与近景细节

- **舞台键盘**　以 [Yamaha CP88 规格](https://uk.yamaha.com/en/musical-instruments/keyboards/products/stagekeyboards/cp88-73/specs.html) 中的 88 键、1,298 mm 机身宽度作为量级参照。这里加入独立端板与调制轮，主体含侧边件约 1,373 mm。A0 到 C8 由 52 个带切肩的白键和 36 个黑键组成，白键节距 23.41 mm，键面高 0.738 m。Z 架内侧束缚踏板线，外侧悬挂带转轴的耳机。机身上有分段显示、九路推子、控制旋钮和独立六通道调音模块。键盘凳参考中心为 (0.025, −0.56)。
- **鼓组**　筒径和深度参照 [Yamaha Stage Custom Hip](https://uk.yamaha.com/en/musical-instruments/drums/products/drum-sets/stage-custom-hip/specs.html)，依次采用 20×8 英寸底鼓、13×8 落地嗵鼓、10×5 架子嗵鼓和 13×5 军鼓。配色、金属军鼓及硬件另行设计。底鼓前皮的偏心收音孔贯通，架子嗵鼓的球头固定在筒壁，军鼓下方有响弦。14 英寸踩镲有两片独立镲，另配 16 英寸碎音镲与 20 英寸叮叮镲。鼓凳中心 (0, −0.52)，座面高 0.528 m。两只夹式话筒的线缆贴着鼓架走，XLR 尾端留在鼓垫边缘待接驳。
- **半空心电吉他与音箱**　弦长、品数和中轴木块参考 [Gibson ES-335](https://www.gibson.com/products/gibson-es-335-spearmint)。名义弦长 628.65 mm，22 品按十二平均律定位，六弦分走独立弦鞍、琴枕和弦钮。双缺角弧面有包边、两个真实切开的 f 孔、背板内衬、两只双线圈拾音器及四个钟形旋钮。支架承托下琴腹及琴颈。小型开背音箱有独立经纬网、扬声器纸盆、支架、磁体和提手。细线在低采样预览中可能出现摩尔纹。

键盘左侧的落地盒有三个音频接口和一个独立供电接口。四条软尾线在键盘坐标 `(−0.509 − 0.026j, 0.044, 0.006)` 结束，`j` 从 0 到 3。按 `pit_play` 当前坐标变换，与舞台线束的四个起点最大中心差为 0.00608 mm。这里仅表示几何接合精度。

## 复核和再生成

在 `PROJECT_UCL/20_London` 下运行 [校核脚本](../tests/keys_check.py)。本次使用 Python 3.13.3、NumPy 2.5.5、Shapely 2.2.0。Shapely 用于有孔曲面和弧形包边的约束三角化。第一条命令不需要编译绘图器。可选的后两组小样使用 Pillow 和随工程提供的 [单线程 CPU 光栅器](../tools/peacegarden_cpu.c)。若已有 `tests/peacegarden_cpu.dylib`，可跳过编译。

```sh
../../.venv/bin/python -B tests/keys_check.py --tag report
clang -std=c11 -O2 -dynamiclib tools/peacegarden_cpu.c -o tests/keys_cpu.dylib
../../.venv/bin/python -B tests/keys_check.py --images --tag proof --width 750
../../.venv/bin/python -B tests/keys_check.py --framing --images --tag sight --width 720
```

[18 张细节投影的校核数据](../tests/keys_proof.json) 与 [9 张构图投影的校核数据](../tests/keys_sight.json) 来自两个独立进程。除峰值内存外，数值结果和三份网格摘要完全一致，较高峰值为 73.67 MiB。校核覆盖原型幂等性、三角化、尺寸、触地点、音名顺序、琴弦、品位、f 孔四个孔眼和线束接合。三角化未触发退化面删除、短环或凹面回退。包围盒连通性检查能筛查孤立零件，不能证明所有内部零件均无穿插。

| 机位 | 局部构图 | 近景检查 |
| --- | --- | --- |
| CAM 2084 | [88 键全景](../tests/keys_sight_keys2.png) | [控制面板](../tests/keys_proof_keys4.png) · [踏板与接线盒](../tests/keys_proof_keys0.png) |
| CAM 2087 | [鼓组正面](../tests/keys_sight_drums3.png) | [落地嗵鼓话筒](../tests/keys_proof_drums4.png) |
| CAM 2093 | [吉他与音箱](../tests/keys_sight_guitar1.png) | [弦钮](../tests/keys_proof_guitar4.png) · [音箱背面](../tests/keys_proof_guitar5.png) |
| CAM 2095 | [鼓手视角](../tests/keys_sight_drums1.png) | [军鼓与脚踏](../tests/keys_proof_drums3.png) |

这些投影只显示本模块的实体几何，采用固定方向光和基础色。正式灯光、物理材质、谱架与舞台遮挡应在合成工程中检查。此轮子模块复核未启动 Blender 或 GPU。

