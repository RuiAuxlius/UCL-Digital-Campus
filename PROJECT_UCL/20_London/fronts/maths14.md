# 25 Gordon Street · 从学生会正门到数学系楼梯

入口、门斗、接待和首层过厅在 Blender 的 `174 Mathematics` 集合下。走道在局部坐标 y≈13.27 m 处接入 `174 Gordon Stair`，后者包含主梯、电梯和数学系楼层走廊。原模型中 Phineas、The Hanger、Gordon’s Café、数学系已建房间和 Harrie Massey 讲堂仍归原集合管理。[UCL 数学系访客说明](https://www.ucl.ac.uk/mathematical-physical-sciences/maths/contact-information/how-find-us)把数学系列在 25 Gordon Street 的 4–8 层，办公室在 610。[2019 年四楼开放记录](https://www.ucl.ac.uk/mathematical-physical-sciences/news/2020/mar/4th-floor-opening-30th-october-2019)说明了新教学与研究空间的用途。

## 入口处的变化

旧模型的正门在街面中轴右侧 3.181 m，进门后左前方是接待台。现在从沿街五道圆券的中间进门。门楣上方有黑色放射窗，外扇向街道开启。门斗两侧是玻璃展柜，第二道手拉门设一扇固定扩展叶。进入浅灰色地面的公共厅，左侧保留 The Hanger，右侧是有高低台面的浅木柜台。向右绕过接待端墙可以进入 Gordon’s Café，转向深处穿过过厅，蓝色地面接到电梯和楼梯。前台背后的橙红墙、深色圆形标志、柜台上的透明挡板、黑色屏幕和低位书写台都有独立厚度。铭牌、柜台字、玻璃标记、灯罩和标识均为网格。

| 依据 | 用于模型的内容 | 复核位置 |
| --- | --- | --- |
| [AccessAble · 25 Gordon Street 实测及现场照片](https://www.accessable.co.uk/ucl/access-guides/gordon-street-25) | 外门标称净宽 1.54 m，内门 1.04 m，刷卡器离落地面约 1.15 m，右侧坡道扶手间 1.06 m、左边三步。接待台位于入口右侧约 3 m，有较低的膝下留空台面。数学系轿厢约 1.10 × 1.20 m，门宽 0.80 m | 公开照片 73–79、89–91、95–102、132–143。每一张的来源见 [来源索引](maths14_sources.json) |
| [Hawkins/Brown 学生会咨询图，第 1 页](https://studentsunionucl.org/sites/default/files/u203992/support_hub.pdf#page=1) | 观察临街凸窗、中央门斗、主梯围绕电梯、后方双梯和公共交通空间的相对关系 | 2017 年的改造提议把咖啡区扩展到旧店面。现场记录和后来的学生会资料仍显示 The Hanger，现状用途采用后者 |
| [Triton 修缮工程记录](https://www.tritonrestoration.co.uk/projects/ucl-student-union/)与[转角完工照片](https://www.tritonrestoration.co.uk/wp-content/uploads/2026/01/20260106_155608834_iOS.png) | 沿 Gordon Street 五道石圆券，沿 Gower Place 的延续，拱顶 SHOP 和 CAFÉ 玻璃字，交替石带的两座斜凸窗，六列上层提拉窗和灰褐色檐口 | 2340 和 2341 |
| [门前拱券和挑梁](https://www.tritonrestoration.co.uk/wp-content/uploads/2026/01/2.png)、[转角窗、坡道和栏杆](https://www.tritonrestoration.co.uk/wp-content/uploads/2026/01/after-photo.png)、[铸饰托臂](https://www.tritonrestoration.co.uk/wp-content/uploads/2026/01/44f34bf7-08a2-421d-bb2d-5fb4bce5543e.jpg) | 楔形拱石、深窗台、带卷涡和叶纹的托臂、钢腹板、石灰色檐带、排水管、顶部弧圈和双向街牌 | 近景可从檐下看见构件的内外侧 |

本地研究目录为 `20_London/research/maths14`。照片和图纸仅用于比照和取点，生成器不读取图片，不会把原片贴在模型上。

## 建模推定和保留范围

- 局部 x 轴沿 Gordon Street 增大，y 轴向楼内，z 向上。原点为校园坐标 (−75.89064028, 93.45626764)，绕 z 旋转 3.06605549 弧度。街面宽度沿用 27.80052 m 的原轮廓。
- `maths14_survey.py` 用 56 个手读像素点和已有楼层、窗中点近似拟合单幅照片。像素分辨率为 1007 × 1173，限定便携机位高度后，中位重投影误差约 11.5 px。2340 使用拟合的街角方向，眼高调至 1.64 m，出图改用 16.4 mm 横幅构图。此误差只描述照片对齐程度，无法验证建筑的绝对尺寸。
- 为衔接原有楼梯、商店、食堂和室外行走模型，继续使用原有高程，外门标高约 0.107 m。现场三个台阶每步约 0.11–0.17 m，这里压低了高差。入口前的矮墙向左偏移，保留中间直行走线。转角栏杆作斜收，避免挤占 1092 号过街路线。
- 柜台朝向与开间、顶棚、电梯间距、墙厚、灯具、装饰、座椅、标牌字体、室内配色和楼梯距离根据照片、方案及既有建筑壳体推定。原模型主梯比 AccessAble 记载的约 9 m 更深入，保留主体楼板开口。沿街一楼部分原有服务墙和三楼酒吧背衬保留，相应窗采用反射玻璃。门是在打开状态的静态几何，电梯及读卡器不具备运行功能。若有平视照片或测绘数据，优先复核进门后的柜台方向、咖啡馆转角和电梯口。
- 广告、墙报和显示屏均为概括表达。蓝牌的细小铭文使用几何笔画缩写，未填入未经证实的文字或真实个人信息。

## 相机与工程入口

| 机位 | 内容 |
| --- | --- |
| 2340–2342 | 街角全楼、坡道上方拱券、主门 |
| 2343–2345 | 穿过门斗、前台、高低柜和商铺分流 |
| 2346–2348 | 公共走道、数学系双梯、回望街门 |

`maths14.py` 提供入口和旧构件替换规则。`maths14_parts.py` 定义坐标、调色板和用于标牌、立面、旋转室内家具的墙面坐标。`maths14_front.py` 建造街道、门廊、拱券、挑梁、窗与屋顶，`maths14_inside.py` 建造首层。`landings14.py` 和 `repath14.py` 在共用合成步骤中另行处理楼梯与路线。

从 `PROJECT_UCL/20_London` 运行两个独立检查。

~~~sh
../../.venv/bin/python -B fronts/maths14_survey.py
../../.venv/bin/python -B fronts/maths14_check.py
~~~

[几何和路径报告](maths14_check.json)记录分组、面数和净空。独立检查读取 013 的 359 个旧路线文件，识别该建筑地层附近的 8 条。若 `tests/Before14/routes.json` 存在，则对其中 6 条新入口路线采用新版控制点。另 2 条原路位于咖啡馆和街角。检查用 z=0.266–1.91 m 之间新构件的水平投影和半径 0.26 m 的行走圆盘，比对路线到达主楼梯前的净空。新建地层和外立面合计 97,422 个顶点、85,168 个面和 149,196 个三角形，未检出零面积面。主入口最小余量 0.186 m，街角最小余量约 0.136 m。此处的投影预检不覆盖保留的旧网格、楼上交通空间、物理碰撞器或最终播放帧，整体验收还需查看合成后的场景。

