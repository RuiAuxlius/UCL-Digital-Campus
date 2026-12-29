# 四月课间 · Wilkins 门廊

[五个局部试片和人物分布图](../tests/recess_sheet.jpg)　·　[接触、通行和素材校验记录](../tests/recess_check.json)　·　[Blender 生成模块](../architecture/recess.py)

打开主工程的内置 Studio 文本，将 `SETTING` 设为 `'april'`，保持 `PEOPLE = True`，选取下表中的一个镜头。手动检查时，也可以在大纲视图展开 `65 April / Recess`，同时打开显示器和相机图标。这个集合单独生成时默认关闭。它是离线静帧用的可选摆姿层，人物没有逐帧循环。原有的雨天群演和 `Study break` 仍按各自的动画播放。

| CAM | 画面 | 局部关注点 |
| --- | --- | --- |
| [1950](../tests/recess_1950.jpg) | 从庭院上方看主阶 | 中央通道及左右结伴的人 |
| [1951](../tests/recess_1951.jpg) | 下午的阳光 | 苹果绿陶杯、蓝色节目单、搭在肩上的外套 |
| [1952](../tests/recess_1952.jpg) | 合照 | 抬起的手机和邻座的视线 |
| [1953](../tests/recess_1953.jpg) | 划出重点 | 荧光笔落在笔记本上，身旁的人低头看向纸页 |
| [1954](../tests/recess_1954.jpg) | 从南侧向北回望 | 石阶的高差和前后几排人物的层次 |

上表链接指向单核 CPU 的局部 Cycles 试片。试片采用四月的太阳方向、能量与曝光，用均匀天空、简化石阶和 256–384 像素贴图减少占用。为检查特定人物，试片隐去了原先的六名坐者、背景建筑细部与部分邻座。最终校景请用主工程和全部贴图。

## 从照片中采用了什么

[Matt Brown 2026 年 4 月 27 日的正面照](https://commons.wikimedia.org/wiki/File:University_College_London_2026-04-27.jpg) 记录了上部台阶的密集人群、中央通行空间和两段转折处的停留。另对照了 [UCL Estates 竣工页](https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade) 的[高位照片](https://www.ucl.ac.uk/estates/sites/estates/files/styles/lightbox_tablet/public/2026-07/2.png.jpg?itok=Cz7Pnqqy)。本地对照图为 `tests/AprilBrown.jpg`、`tests/thinRail.jpg` 与 `research/axis/1x22_original.jpg`。关于相机解算，见[主庭院观测记录](Axis.md)。

这组人物延续了前述空间分布，人数低于照片中的高峰。主阶新增 15 位坐者，和原有 6 位合计 21 位。左右两段回折阶各增加 2 人，北侧平台另有 2 人站着交谈。**本层总计新增 21 个角色**。人物、身份、随身物与相互关系均为创作，没有用参考照片提取人脸、服装或校园参与者的身份。

## 编辑与重建

每个人都是有完整背面、独立 UV 和衣物属性的静态立体网格。大纲视图中，`Upper flight` 是主阶，`Return flights` 是两侧回折段，`Half landing` 是中间平台。更换站位时可选中人物整体移动。每人的物品跟随其父对象，可以单独选择和重新摆放。多人使用同款物品时共享几何体，颜色在对象上单独指定。如需改变一只背包的形状，先把它的网格转为单用户数据。

主工程的生成列表将 `recess` 放在 `study_break` 和 `ashlar` 后面。`build()` 只注册 1950–1954。`animate(s, cam, report)` 在场景建立后增加集合，并单独写入 `report['recess']`。它不修改原有演员记录。快速模式未运行 `animate` 时仅有镜头。离线漫游、气候数据、雨天影片等导出时应排除以 `65 April / Recess` 开头的整个层级。

已提供可直接生成的缓存。若要调整关节和接触面，进入 `PROJECT_UCL/20_London`，用项目 Python 环境按以下顺序执行。每个命令都运行在独立进程，前两步会启动空白的后台 Blender。

```sh
../../.venv/bin/python -B tools/recess_bake.py --bake
../../.venv/bin/python -B tests/recess_qa.py --probe --audit --save
../../.venv/bin/python -B tests/recess_proof.py 1950 --isolated --width 560 --samples 8
../../.venv/bin/python -B tests/recess_proof.py 1951 --isolated --width 640 --samples 10
../../.venv/bin/python -B tests/recess_proof.py 1952 --isolated --width 640 --samples 12
../../.venv/bin/python -B tests/recess_proof.py 1953 --isolated --width 560 --samples 12
../../.venv/bin/python -B tests/recess_proof.py 1954 --isolated --width 560 --samples 8
../../.venv/bin/python -B tests/recess_sheet.py
```

- [姿态烘焙器](../tools/recess_bake.py) 使用 `gait.py`、`fitting.py` 和 `study_pose.py`，先按每套服装的髋、膝、踝、腕截面拟合骨架，求解脚掌和腕部目标，再经双四元数蒙皮、衣摆与袖口修正、接触整形和保留面手细节的减面，生成 `*_pose.npz`。可在 `--bake` 后加一个或多个六位编号，只重做指定人员。姿态烘焙完成后骨架不会随缓存进入主场景。
- 站姿摄影测量中保留了部分手持物，例如手机和饮料。模型另配 27 个可编辑物品，包括书和笔、折页、拉链背包、装书的帆布袋、杯罐和保温瓶。书页的线条、笔身和绿釉杯把手均有独立几何。手中道具在指间有意留出小幅嵌合。
- [试片脚本](../tests/recess_proof.py) 使用项目已有的 Blender、NumPy 和 Pillow 环境。去掉 `--isolated` 可连同相关旧座位查看；旧角色在这个测试中使用原库底色。制版脚本读取 macOS 自带的 Avenir Next、Georgia 和华文黑体。
- 日常重建不需要联网。仅在重新获取本层新增的 12 份公开源文件时使用 `../../.venv/bin/python -B tools/recess_bake.py --sources`。它逐份核对归档 SHA-256，提取原始三角网、UV 并用 macOS 的 `sips` 缩放漫反射图。归档在内存里处理。其余 9 份沿用原有演员库。

## 本层验证边界

[独立检查脚本](../tests/recess_qa.py) 在 Blender 5.2.5 LTS 的空场景里生成了 48 个对象。21 份漫反射图均已打包，视口关闭时可见对象数为 0，打开时为 48。共有 31 个独立网格、129,076 个不同多边形，三角化后为 132,942 个独立三角形。把每个物品的实例都按原多边形计一次，共 134,793 面。新增的 `data/recess` 约 21 MiB。

1. 以主阶 0.28 m 踏深、0.165 m 级高和两侧 3.074 m 分九级的几何为准，检查三角形与踏面、凸唇的相交。另对照 `portico.stairs` 与 `ashlar` 的实体石块、侧垛和金属件。鞋底、臀部采样与标称踏面相差约 1.2–2.4 mm。
2. 新角色及随身物之间做包围体树三角形相交检查。原有 6 位坐者抽查第 1、67、134、201、267 帧，其背包和书杯按外包盒处理。除预期的握持、纸笔接触外，这些检查没有报告额外碰撞。此处没有逐帧验证衣物自身褶皱或其他远处行人。
3. 以 `logs/Rain19.json` 的路线和 11 号行走段为基准。按相机路径到新增几何 XY 包围盒的距离扣除 35 mm 采样余量后，11 号前 1,752 帧的最小余量为 0.528 m，116 号和 1214 号分别为 0.543 m。该数值用于模型内镜头检查。
4. 对 791、792、794 从镜头至焦面抽样 37 × 21 条视线，三台机位中心均未遇到新增人物。新增图形在焦面之前所占的采样比例依次为 0%、8.88%、7.46%。791 的两名原有交谈者仍在画面中央。

## 署名与处理记录

人物素材来自 Digital Reality Lab，2025，[HSRD-100 · 100 High-Quality 3D Human Scans Dataset](https://huggingface.co/datasets/digitalrealitylab/HSRD-100)，[Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)。本项目使用 10 位成人模特的 21 套不同扫描。部分面孔或服装在场景不同位置重复。PROJECT UCL 对素材做了降面、关节重定位、压缩、调色、重新照明及道具制作。再次发布时请保留作者、数据集、许可链接和这些改动说明。

源版本固定为 `d4d8029fd97e4823573555a5812743d21553693a`。[数据集许可原文](hsrd.txt) 和本地数据说明随研究材料留存。每份素材的 JSON 记录原始地址、姿态名、许可与归档哈希。六位编号由模特编号与姿态编号各三位组成。例子可见 [HSR0015-Body-049](../data/recess/015049.json)。023046 的公开 LOD2 包中缺少第二块 UV 区域的漫反射图，已在对应角点采用原始 OBJ 颜色回填。其他区域和其他样本继续取实际 UV 贴图。

| 素材目录 | 姿态编号 |
| --- | --- |
| [本层新增](../data/recess/) | 015049、023046、027038、027048、028053、042018、081034、081050、102034、102052、112023、112065 |
| [原有演员库](../data/performers/) | 015032、023017、027025、028021、040023、042003、102019、112018、161013 |

