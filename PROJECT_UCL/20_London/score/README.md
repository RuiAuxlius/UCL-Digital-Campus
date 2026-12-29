# 雨过之后  |  After the Shower

为这部布鲁姆斯伯里短片写的配乐名叫 **Borrowed Light**。开头刻石上的水映出天光，光线沿门廊、穹顶和阅览室往里走。最后经过剧院，一句原本由右手钢琴弹出的旋律留给弦乐，尾声留出街道的声音。

- [混音试听](After%20the%20Shower.m4a) 和 [24 位混音母带](After%20the%20Shower.wav) 用于正片。两声道，48 kHz，2,880,000 个采样帧，60 秒。
- [配乐试听](Borrowed%20Light.m4a)、[配乐母带](Borrowed%20Light.wav) 与 [可编辑的 MIDI](Borrowed%20Light.mid) 分开保存。MIDI 保留声部与时间，音色依赖回放音源。
- [独立环境声](Rain%20•%20ambience.wav) 包括水滴、风、轮胎、鞋底、翻页声和台口的微响。这些细节为画面合成，未经 UCL 现场录音。脚步按剪辑设计。
- [响度测量](After%20the%20Shower.levels.log) 使用 FFmpeg EBU R128。PCM 版综合响度 −17.2 LUFS，响度范围 6.0 LU，实峰 −2.2 dBTP。独立输出与影院版有不同的动态处理，直接相加会略有差异。

## 乐谱和剪辑

D 大调，4/4，80 BPM。每拍正好是 18 帧。20 小节共 1,440 帧。钢琴的旋律和共鸣两轨，加上竖琴、大提琴、中提琴、小提琴、钟琴共 7 条演奏轨，合计 302 个音符。曲谱含力度差异、延音、起音微移、收束和换气空间。第一个落水点对应全片第 19 帧，开门见全景时让出低频，阅览室一段降低室外底噪，最后一个和弦留出衰减时间。

[乐谱](borrowed_light.py) 及其 [音符表](cues.json)、[调性与声部](orchestration.json)、[声响事件](foley.json) 可分别编辑。[镜头表](../reel.py) 与乐谱共用时钟，第一帧的展示时刻为 0 秒。

## 重建

使用项目 Python 环境，在本目录所在的 `20_London` 里执行以下命令。音源已下载时仍可离线校验。重建会改写本目录内的试听和母带，修改曲谱前可保留自己的副本。

```sh
PY=../../.venv/bin/python
"$PY" score/sample_set.py
"$PY" score/intonation.py
"$PY" score/borrowed_light.py
"$PY" score/performance.py --stems
"$PY" score/mise.py
```

第二步按实测基频和稳定片段建立 [音色索引](instruments.json)。第四步从多力度采样生成延音、位置、空间反射和乐器分轨。去掉 `--stems` 可省去单独分轨。最后一步合成环境声并输出 WAV 和 AAC。WAV 文件是最终配片的音源。

## 采样来源

器乐演奏使用公开的 [Versilian Studios Chamber Orchestra Community Edition](https://versilian-studios.com/vsco-community/)。收录录音由 Sam Gossner 和 Simon Dalzell 制作，Elan Hickler / Soundemote 剪辑。项目所用的[固定版本](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)随库附有 [CC0 1.0](library/VSCO/LICENSE) 与 [原始署名](library/VSCO/README.md)。仅取本配器需要的 100 条 WAV 样本，用 Git 对象哈希和字节数核验。原厂没有参与本片制作或为本片背书。


## 从主片到四个变奏

| 作品 | 可听版本和乐谱 | 时长 | 乐器轨 | 音符数 | 综合响度 | 实峰 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Before the Call | [试听](Before%20the%20Call.m4a) · [PCM](Before%20the%20Call.wav) · [MIDI](Before%20the%20Call.mid) | 42 秒 | 14 | 202 | −17.6 LUFS | −4.2 dBTP |
| The Weatherglass | [试听](The%20Weatherglass.m4a) · [PCM](The%20Weatherglass.wav) · [MIDI](The%20Weatherglass.mid) | 48 秒 | 13 | 266 | −17.6 LUFS | −4.1 dBTP |
| Meridian | [试听](Meridian.m4a) · [PCM](Meridian.wav) · [MIDI](Meridian.mid) | 48 秒 | 10 | 302 | −17.6 LUFS | −4.0 dBTP |
| College Air | [试听](College%20Air.m4a) · [PCM](College%20Air.wav) · [MIDI](College%20Air.mid) | 90 秒 | 12 | 759 | −17.6 LUFS | −3.8 dBTP |

### 乐池 | Before the Call

成片加入舞台效果并另制环绕声选择。[双音轨、无损下载与计算方法](../acoustics/mix/README.md)。本目录保留音乐本身。

42 秒分成 14 小节，四四拍，每分钟 80 拍。一小节正好 72 帧。中提琴和大提琴先后奏空弦，长笛在高处应答。低音管和拨弦伴随空台下降，吊镲的软槌滚奏在第六小节乐池布置完成时到达峰值。镜头转到乐手座位后，依次听见大提琴和圆号。最后四小节回到主片钢琴的尾句。

[剧场剪辑工程](../../17_Exports/London/Workshop/Before%20the%20Call.blend) 使用本曲的 48 kHz 音源。88 键大钢琴按 [演奏表](Before%20the%20Call.performance.json) 分别建立动作。根据每个采样的预起音时间检查琴键接触时刻，共有 76 次。乐池内的电钢琴是静置道具。台上的三角钢琴才是移动琴键的那一台。台上和池内布置均为假想排演。

单独的 [Orchestra.blend](../../17_Exports/London/Workshop/Orchestra.blend) 保存三个排演配置。第一场采用较长的《Borrowed Light》，包含 198 次击键。第三场专供查看平台行程。它与 42 秒剪辑使用相同的弧形台板。

### 庭院的天气 | The Weatherglass

[《The Weatherglass》](weather_glass.py) 按 90 BPM 的四拍子写作，每拍 16 帧。三次观察各有六小节。在第 1 帧，钢琴和钟琴留下清晨的亮点。第 385 帧风绕过柱廊，木管和左右两侧的弦乐拨奏将八个八分音符分成三、三、二。第 769 帧镜头转向蓄热的石墙，先前断开的音符由圆号与弓弦连接。尾声中第一句的 E 留在 D 大调最后的和弦里。配器和画面分段共用时钟，音高不编码测量值。

[演奏记录](The%20Weatherglass.performance.json) 和 [电平记录](The%20Weatherglass.print.json) 可独立查阅。母带长度 2,304,000 个立体声采样帧，与影片的 1,152 帧一一换算。

### 校园上空

《Meridian》把开场水声的短句倒过来，借长笛和竖琴表现从黎明到黑夜的弧线。三拍子让每小节跨过两秒。日照演示按动画时钟播放，曲长无法代表传热实验的物理时长。

《College Air》用 36 个四拍小节经过 Bedford Way。单簧管先接过旋律，低音管、拨奏弦乐和圆润的钢琴低音让两次回旋听起来有区别。两个声道保留独立的早期反射。混响尾声按卷积块累加，避免在小内存机器上对整曲一次性做长变换。

### 重建附加声部

在 `20_London` 下使用同一 Python 环境。保留的采样位于 `score/library/Chamber`，与上文 100 个采样来自同一个固定版本，另有 36 个木管与拨奏、6 个圆号与 3 个吊镲采样。前四条命令校验本地库并生成音高、起音和电平索引。采样齐全时可以离线使用。

```sh
PY=../../.venv/bin/python
"$PY" score/chamber.py
"$PY" score/pit_band.py
"$PY" score/chamber.py --index
"$PY" score/pit_band.py --index
"$PY" score/chamber_play.py pit
"$PY" score/chamber_play.py day
"$PY" score/weather_glass.py
"$PY" score/chamber_play.py bedford
```

[作曲和配器](air.py)、[采样与混音](chamber_play.py) 和 [琴键动作](pianola.py) 可分别修改。每曲的 `.json` 留有节拍、镜头标记和音符事件，`.performance.json` 留有实际采样位置、音源和变调倍率，`.print.json` 对应 WAV 的哈希和电平。圆号以实音记谱，标准 MIDI 的第十通道保留给吊镲。每曲均为双声道 48 kHz、24 位 PCM，播放时间以此为准。M4A 用于试听。

