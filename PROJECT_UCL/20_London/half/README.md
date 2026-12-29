# Under the Apron　·　台口下的半乐池

[15 席剖视](../tests/ApronA_2130.png)　·　[排练细节的 Cycles 渲染](../tests/RehearsalProof.jpg)　·　[五场景 Blender 工程](<../../17_Exports/London/Workshop/Under the Apron.blend>)　·　[进入乐池并试弹](index.html)　·　[全乐池与换场](../stage/index.html)　·　[剖开图](../tests/HalfPit.png)　·　[桌面版操作画面](../tests/HalfDesk-proof.jpg)　·　[试弹与计拍示例](../tests/HalfDeskSet.jpg)

这座剧院的台口由两道弧线围成。这里从第一道弧线向舞台里看。排练时，键盘手兼指挥坐在中央通道左边，弦乐沿左侧展开，木管与圆号在右。把前挡幕与舞台板隐藏后，能看见椅子、谱架、屏幕、书灯和琴键相互之间的位置。乐手离席，演奏由实时时间轴驱动。

## 操作

- 按播放键听专为项目写的 [Borrowed Light](../score/Borrowed%20Light.m4a)，在进度条上拖动可以逐拍看琴键。60 秒、每分钟 80 拍、4/4 拍。屏上 12 · 4 表示第 12 小节第 4 拍。琴键在琴槌发声前几十分之一秒先开始下落。
- 按 1 至 6 选择键盘、全景、平面、弦乐、管乐与节拍屏。按住鼠标旋转，滚轮缩放，Shift 加拖动平移。按 R 回到选定的机位。右下角可收起控制台，Esc 退出纯画面。
- 直接点三维键盘，或在底部用手指划奏。A S D F G H J K 对应一组白键，W E T Y U 是黑键。Z 和 X 切换八度。录音的琴键显示琥珀色，手弹是青色。试弹声源为 Versilian Studios VSCO 2 Community Edition 的 17 条立式钢琴采样，通过[实测音准](../score/instruments.json)调整播放速率。扬声器延迟取决于设备。在没有音频输出的环境中，页面可按本机时间无声排练。
- 近期的 Safari 或 Chrome 可以直接打开同一文件夹里的 HTML。三维数据、混音和琴声来自本地文件，无需登录和插件。[音乐制作说明](../score/README.md)中有完整 MIDI 与混音来源。

## 资料与边界

[UCL 学生制作指南第 16 页附近](<https://www.ucl.ac.uk/bloomsbury-theatre/sites/bloomsbury_theatre/files/ucl_su_theatre_and_studio_guide_2023_v2.pdf#page=16>)记录了全池和半池的两种布置，半池约 15 人、位于台下，台上演员和观众均看不见。现行官网的旧资料有时会跳转。[剧院 Rev K 技术资料第 7 页](<https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=7>)与[卡姆登许可平面第 3 页](<https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=3>)给出了台口和舞台的关系。弧线拟合和席位数字的差异详见[全乐池说明](../research/Pit.md)。

此处采用十四张椅子加一张电钢琴琴凳。尺寸以米表示。屏幕、灯具、琴型、指挥位置、木质吸声条、乐手编制以及工作面标高都是本次排练的设计选择。台板和前挡幕在交互版中移走，仅用于剖视。不要据图推断剧院当前演出安排或设备参数。

## Blender 里的两种观察方式

工程打开时为场景 05，移去上方台板、前墙和龙骨。换到场景 04 可从乐手一侧观察演出环境，也能在场内移动视点。两处沿用同一套乐手席、独立可选的 88 个音符对象和六块计拍屏。场景 01、02、03 分别保留全乐池、恢复前两排的观众席和空台下降的过程。音频已打包。场景 04 的 545 个位置包括四个备选标记，详见[座位版本差异](../research/Pit.md)。

[重新打开后的数值测试](verified.json)在第 04 场景从 545 个观众位置和 84 个台上位置指向 15 个乐手位置，分别检查 8,175 和 1,260 条线段。手动设定观众坐姿眼高 1.164 米、舞台站姿眼高 1.616 米、乐手目标点高 1.252 米，所有测试线段均被实体结构挡住。这次检查不代表真实演出中每种站姿或道具的能见度。对全部 198 个击键时刻逐个取亚帧，角度偏差小于 4 × 10⁻⁹ 弧度，下压行程约 6.23–8.80 毫米。逐拍检查屏幕开关共取 160 帧。

## 几何与时序

- [摆位检查](half-fit.json)按 30 个高度分层，比较椅子、谱架、乐器和后墙钢柱的凸包。墙面留有 18 毫米以上的余量，中央保留从轴线到陈设约 79 厘米的空隙。此检查不包含人体或疏散条件。琴键检查针对触底后的键床和背毡。
- [交互数据检查](data-check.json)逐项核对 323,152 个三角面、88 个键轴、80 个拍点和 198 次触键。6 块屏幕共享同一套数字段，键轴按物理支点前后旋转。浏览器按原几何计算 40 条余弦分布射线的局部遮蔽和三个有限光源的可见度，地毯另有 1664 × 384 的光照场。实时转动相机时表面着色和高光会重新计算，遮蔽以休止姿态为准。
- 从项目内的 `20_London` 文件夹执行以下命令。原始钢琴采样由完整源码包附带。独立 Blender 工程复用 Workshop 内已有的 Orchestra.blend 作为观众席、台板和两套升降机构的底图。

```sh
PY=../../.venv/bin/python
mkdir -p tmp/Half
xcrun clang++ -std=c++17 -O3 half/light.cpp -o tmp/Half/light
"$PY" -B half/survey.py --check
"$PY" -B half/publish.py --samples 40
node half/proof.cjs
node half/proof.cjs --check
"$PY" -B half/scene.py --build --images 2121 2122 2125 2130 --metal
```

`--view` 可为 survey.py 另存一张白模检查图，复用 fronts 工作室编译好的 tmp/Fronts/stone。Blender 工程保存后不需要外部插件、脚本或音频文件。
