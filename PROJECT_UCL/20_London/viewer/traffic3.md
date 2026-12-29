# Bloomsbury 街道车流

![伦敦车流的六张独立 Metal 测试图](traffic3_proof.jpg)

图中依次为 390 路前门、后楼梯、暮色中的车厢、黑色出租车、厢式货车与出租车倒影缓冲。测试使用中性灰背景与单层支撑平面，刻意省去建筑、街面、路灯杆和风景。远处的车辆仍在各自的道路高程，部分会被这块临时平面挡住。倒影缓冲的相机针对虚像单独取景。这里的倒影未与路面混合。

## 在哪里看

- **Euston Road** 上的 390 路车朝 Archway 方向行驶。试用 Blender 世界坐标观察车身中心，第一帧约为 (−205.30, −118.61, −0.058) m，首分钟末约为 (−161.65, 74.34, −0.058) m。车身来自工程的双层巴士模型，保留车窗、门、台阶、乘客、车牌和线路牌。
- **Gower Street 主庭院入口** 的车流为双向。模型中车行信号依次转为黄、红、红黄、绿。约第 8 至 13 秒可看到两侧汽车与单车停等。过街中心约为 X = −9.929 m。
- **Euston Underpass** 的车辆按立交的坡度俯仰。地面方向与坡道方向分别取自同一工程的原始动画曲线。

这里复现工程中的艺术化编排。班次、车牌、乘客与信号时序不能当作现实交通记录。

## 本地生成

在 `PROJECT_UCL/20_London` 中使用项目 Python。以下命令以开发场景 Rain17 为例。换版本时，两份生成器及检查程序应使用同一份日志清单，输出到同一份独立工作目录。

```sh
../../.venv/bin/python -B viewer/players3.py logs/Rain17.json /tmp/ucl-moving
../../.venv/bin/python -B viewer/traffic3.py logs/Rain17.json /tmp/ucl-moving
../../.venv/bin/python -B viewer/traffic3.py logs/Rain17.json /tmp/ucl-moving --probe /tmp/ucl-traffic-check
```

第二条命令在后台启动 Python 的 bpy，仅读取车流建模代码和本地资源。生成器按 Blender 实际的程序建模流程制作小型车库，求值倒角、平滑法向、玻璃、挤出文字及灯面，保存真实关键帧时刻、车体姿态、轮胎转角和灯面发光值。对照场景清单中的车辆配置，发现不符即中止。无需载入整座校园。

- `traffic3.ucl` 存放车体、共用轮胎、信号灯面、材质与运动。Rain17 约 11.44 MiB。
- `traffic3_bikes.ucl` 为 [骑手层](players3.md) 的自由漫游续段，约 1.12 MiB。与 `players3.ucl` 放在同一目录。
- `traffic3.json` 存储场景摘要、网格统计及 Blender 变换核验结果。
- 末条命令需要 macOS、Metal 和 Xcode Command Line Tools，在独立目录生成 `traffic3_proof.jpg` 与 `traffic3_audit.json`。它编译隐藏测试程序，加载现有包，输出日夜帧、镜像帧和运动误差。原始浮点缓冲在测试结束时清理。清单旁的 `*_motion.npz` 用于逐帧坐标及行人间距对照，缺失时跳过这两项。

## 原生播放器接入

把 `traffic3.metal` 追加到已有的 `motion.metal` 源码中，复用 U、Buff、occ 和 sky。在已经定义渲染器的 Objective-C++ 翻译单元包含 `traffic3.hpp`。要求 C++17、ARC、Metal、Cocoa 与 ImageIO，测试部署目标 macOS 14。

```objective-c++
Traffic3 fleet;
Walkers people;
fleet.load(folder);
people.load(folder);
fleet.environment(environmentMap);  // 可省略，传入现有天空二维数组纹理
fleet.continuous(freeRoam);
people.continuous(freeRoam);
fleet.at(mainUniforms, frame);
people.at(mainUniforms, frame);

// 分别放在阴影、倒影、主画面几何编码的末尾，沿用各自编码器和 U。
people.draw(encoder, passUniforms, shadowMap, isDepthPass);
fleet.draw(encoder, passUniforms, shadowMap, isDepthPass);
```

`frame` 从 1 开始，24 fps，支持小数。两层传入相同的时间。每帧只调用一次 `at`，每个 pass 都调用 `draw`。阴影通道可传 nil 作为纹理。倒影通道设 `u.image.z > .5`，一个 RGB 附件和深度附件。主通道双 RGB 与深度。窗玻璃最后绘制，仅混合颜色，不改法向和深度。每一层自行切换管线，不结束编码器。没有对应包时该层不绘制，可通过 `count()` 确认。

导出静态主场景时，应排除带 `tyre_radius` 且 `route` 为 Gower、Euston 或 Underpass 的实例根及所有子轮，所在集合为 `43 Moving traffic / TX …`。另按 `finish` 精确排除 `vehRed`、`vehAmber`、`vehGreen`、`walkRed`、`walkGreen` 五类发光面。保留杆件、遮罩、按钮、其他路口的 `pedNo`、`vehSleep`、`walkEmerald` 等固定部件。

## 两种时钟

默认 `continuous(false)` 遵循工程首分钟，车体、骑手与信号在第 1441 帧停留。自由漫游设置 `continuous(true)` 并持续传入 `1 + 24 × 已播放秒数`，外层不要在一分钟处重置。最初 60 秒保留相同的位姿。后续使用原有制动和起步节奏，Gower Street 每 280 秒一轮，Euston 地面和下穿道路每 110 秒一轮。循环前恢复轮转累计量，在模型道路的远端逐渐隐去并换边。骑手从落脚姿势切回骑行，按路程而非单纯按时间求轮位。

自由续段为播放器新增编排。车灯在道路上的光斑、轮下接触阴影、玻璃反射和车厢的暖光是实时近似。玻璃按模型批次混合，多层玻璃的遮挡存在误差。道路端点可在自由飞行中接近，仍能看见淡入淡出。

## 实测范围

Rain17 的 55 台车包括 Gower 35 台、Euston 地面 5 台和下穿道路 15 台，合用 9 种车身与 1 种轮胎。另有 1 组动态灯面。共 430,394 个不透明三角形与 11,696 个透明三角形。生成时在 9 个时刻核验 495 个车体矩阵和 1,980 个轮胎矩阵，逐项最大绝对差分别约 2.4 × 10⁻⁷ 与 6.1 × 10⁻⁵。

无窗口 Metal 测试逐帧对照前 1,441 帧，车体中心最大误差 0.0611 mm，12 位骑手的根位置最大误差低于 0.0001 mm。延长至 6,721 帧，远端回绕 75 次车与 12 次单车的切换前后可见度均为零。5 种信号组合未出现行人绿灯与车行绿灯重叠。首位单车停在过街中心线前 1.56 m，靠近过街带边缘，沿用原始停点。

| 边界配对 | 采样最小余量 |
|---|---:|
| 汽车与汽车 | 0.143 m |
| 汽车与单车 | 0.674 m |
| 单车与单车 | 6.836 m |
| 汽车与行人 | 2.061 m |
| 单车与行人 | 0.224 m |

汽车按含后视镜、牌照和轮胎的实际网格范围取水平有向矩形。单车及骑手按半长 1.035 m、半宽 0.50 m，行人按根部半径 0.265 m。高度分层后比较分离轴距离，行人用圆到矩形的距离。该检查覆盖前 280 秒的这些交通参与者，没有逐三角形检验摆臂、雨伞、固定建筑或后续各时钟相位的所有组合。
