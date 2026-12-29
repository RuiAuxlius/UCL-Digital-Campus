# Malet Place　·　工学院门厅与 Institute of Making

[平面、剖面和路线图](../tests/Making15/sections.png)　·　[生成脚本](making15.py)　·　[立面取点](../tests/Making15/survey.json)　·　[逐帧检查](../tests/Making15/review.json)

![模型切出的平面、两条剖面、东立面和实际漫游路线](../tests/Making15/sections.png)

站在 Malet Place 面向工程楼，玻璃门前的矮墙挡在正中，进门要从侧面转上缓坡。刷卡闸机后左手是电梯，右手折返梯的半平台能看回街上。沿街向 Science Library 走几步，金属百叶挑牌下就是 Bloomsbury 的 Institute of Making。这里采用开放日的卷帘开启状态，站在街边可以一直看到黄色桥式起重机和后面的夹层。

## 从哪里看

| 编号 | 漫游路径 | 长度 | 帧数 | 模型内最小横向净距 |
|---|---|---:|---:|---:|
| 337 | 从街上进入材料库，沿木柜转向带脚轮的矮柜，走下四级台阶，到工作台后方 | 30.10 m | 588 | 0.485 m |
| 338 | 通过工程楼宽闸机出门，沿矮墙内侧右转，从相邻入口走进材料库 | 20.21 m | 395 | 0.436 m |
| 2511 | 从 Roberts 一侧绕过矮墙，进门后转右，经折返梯到一层电梯厅 | 34.44 m | 672 | 0.404 m |

- 从 **2443** 看自动门和钢管扶手，从 **2446** 看蓝墙、闸机和台阶，从 **2447** 回望 Malet Place。
- 从 **2449** 看双面悬挑招牌，从 **211** 或 **2450** 看卷帘门和竖排字，**2452** 是进门后两组展柜的对景。
- **2453** 对着手套与活动梯，**2454** 是玻璃样品瓶，**2455** 对着起重机、升降台和下沉工坊。
- **2456–2459** 可检查工作台、金工设备、陶艺角和夹层电子工位。从 337 终点可手动返回陶艺角，沿右边的黑色楼梯上夹层。楼梯上端的绿玻璃只做防护，不封住出口。

## 临街立面为何后退

[Grimshaw 的设计说明](https://grimshaw.global/projects/education-and-science/ucl-new-engineering-building/)提到 6 m 结构网格、东侧 2 m 公共走廊、玻璃与陶板组合外墙。沿[立面图 N78](https://grimshaw.global/assets/uploads/99058-n78-a3-2.jpg)的比例尺手工读取，五个分区合计约 27.46 m，常规层高约 3.59 m。底层轮廓使用 [OpenStreetMap 27703019](https://www.openstreetmap.org/way/27703019)，临街两端间距 27.93 m。保留母场景的楼层标高，首层以上以 3.574 m 节距衔接原来的桥与两侧建筑。环境署 DSM/DTM 屋面范围的 810 个样本中，相对地面高度的中位数是 34.11 m，95 分位是 36.24 m。女儿墙和机房高低按这些数值控制。地面与屋面取样来源见[校园测量记录](../CORE.md)。

旧版把地图上中央约 2.31 m 的突出部分延伸到了整列玻璃幕墙。[AccessAble 的街景和入口照片](https://www.accessable.co.uk/ucl/access-guides/malet-place-engineering-building)可见真正向街道伸出的主要是缓坡、矮墙和不锈钢扶手。新版把高层玻璃放回幕墙线附近，两旁深钢柱独立建模。楼层间有陶板分缝、压盖、带窗、玻璃夹具和桥廊。靠 Roberts 的金属逃生梯和新门厅里的主楼梯是两套结构。

用街景的两个外角拟合视点，再把中间两道边线的 10 个观测横坐标留作比较。在 1190 × 894 参考图上，固定视点、层高与中间跨宽时，2.31 m 出挑假设对应的横向均方根误差是 47.19 px，新版 0.087 m 的玻璃面对应 5.07 px。单独拟合这十点会得到 0.197 m 和 4.45 px，误差范围受取点、折射、镜头和钢柱宽度影响。这项对照只判断突出部分属于哪里，不能换算成现场测绘精度。[计算过程和坐标](making15_survey.py)

## 室内建模依据

| 位置 | 可核对的细节 | 建模边界 |
|---|---|---|
| 工程楼入口 | [AccessAble](https://www.accessable.co.uk/ucl/access-guides/malet-place-engineering-building)记录入口开口 1.68 m，窄闸 0.53 m，宽闸 0.88 m，左侧电梯距入口约 7 m，电梯门约 0.90 m。[UCL Engineering](https://www.ucl.ac.uk/engineering/about-ucl-engineering/getting-here)说明入口有刷卡闸机 | 依据这些尺寸控制开口，滑门与闸翼固定在打开状态。楼梯两跑、浅灰墙、黄色踏步边、蓝色柜门、地垫、凹槽顶棚和入口识别条根据照片复原。锁柜数量及通知内容经过简化 |
| 材料库 | [Bloomsbury 地点页](https://www.instituteofmaking.org.uk/about/locations/bloomsbury)和[馆藏照片](https://www.instituteofmaking.org.uk/materials-library/about)展示开放式入口、左右展柜、活动梯、暖色木柜、上方行车和后侧玻璃夹层 | 右侧 14 跨木柜，左侧玻璃瓶柜，另有 4 组带脚轮的双抽屉柜。21 类瓶罐与 28 类样品原型共放置 568 次，其中瓶罐 351 件。手套、靴子、晶体和线圈采用独立几何。样品是示意陈设，未逐项认定藏品编号 |
| 下沉工坊 | [工坊的 Bloomsbury 图集](https://www.instituteofmaking.org.uk/workshop/about)展示车床和铣床、带锯、陶艺水池、工具墙和电子工位。馆方说明原材料库和设备同处约 250 m² 的开放空间，下层可达，夹层无电梯 | 依据开口和照片透视估计相对高差。模型中材料库标高 +0.028 m，工坊 −0.616 m，夹层结构标高 +2.090 m。四级踏步、机床排布和夹层深度可参数化调整。门牌、设备、升降台和起重机均为静态几何，没有模拟设备操作 |

后部实验室、办公室、屋面机房和其余楼层只表现体量与沿街可见层次。主要可走范围是工程楼 G 层、至一层的折返梯和电梯厅，以及材料库、工坊、工作夹层。室内布局尚无完整实测平面，不能作为无障碍出行、设备操作或疏散依据。设计图年代与材料库改造后的照片不同，首层优先采用近年的现场图。建筑参考图仅供核对形体，未作为渲染贴图。

### 沿柜门逐格看

[馆方的材料库照片](https://www.instituteofmaking.org.uk/materials-library/about)用来核对活动梯、水平分格和绿色手套。打开独立工程，选 2525 可以看到整排柜子，2528 按展柜近照的视角取景。四格柜里的手套、矿石切片、铜壶、纤维、玻璃罐和陶器都是[有厚度的独立形体](making15_cabinet.py)。搁板下另设灯带、散射背板和低铁玻璃。样本近似照片中的轮廓和色块，品种、顺序与展签没有逐件核实。

[近照配准](detail_fit.json)用 13 个参照点估计相机，527 × 344 像素下的均方根残差约为 4.6 像素。另留两点检验，石英和手套的偏差分别约 8.3 和 11.8 像素。模型的柜深和站位可能同时存在误差。

## 复建与检查

在 `PROJECT_UCL/20_London` 下可运行以下独立检查，均不改写母场景。最后一项需要项目的 `tmp/Fronts/stone` CPU 预览程序。常规检查不启动 Blender。

```sh
../../.venv/bin/python -B fronts/making15_survey.py
../../.venv/bin/python -B fronts/street15.py making15
../../.venv/bin/python -B fronts/making15_check.py
../../.venv/bin/python -B fronts/making15_drawing.py
../../.venv/bin/python -B fronts/making15_check.py --views
```

- [生成入口](making15.py)按局部 x 向 Science Library、y 指向楼内、z 与全校统一的坐标工作。原点是主门中线在校园框架内的 (185.518, −11.946)。[外壳](making15_elevation.py)、[门厅和楼梯](making15_lobby.py)、[招牌与卷帘](making15_portal.py)、[展柜](making15_library.py)、[行车与楼层](making15_shop.py)、[机床](making15_machines.py)及[后部工作区](making15_loft.py)分开生成，材质与尺寸集中在[构件库](making15_parts.py)。
- 导出前检查通过，317,928 个独立三角面，实例展开后共 525,130 个三角面，未发现零面积面。使用 187 种材质、38 个局部区域灯和 24 个新增静态镜位。灯具功率是渲染设置。
- [逐帧检查](making15_check.py)把眼位下 1.212 m 至上 0.236 m 的三角面截片投影到水平面，玻璃也参与。按 0.26 m 半径检验身体净距，另外逐帧向下检测室内可踏表面。337、338、2511 共 1,655 帧，室内 1,171 帧的脚下偏差均低于 0.199 m，最大 0.111 m 来自台阶过渡。另取 291 帧试走夹层楼梯，最小净距 0.395 m。表中净距均为眼位轴线到实体的最短水平距离，未减人体半径。
- 将原 014 眼位直接叠到新几何作对照，旧 337 有 230 个室内帧踩地偏差超限，旧 338 有 18 帧接近或穿过新矮墙。更新路线后两项均为零。这些数字衡量旧路线和新空间是否兼容。337 的首尾平面位置保持，终点随下层下降 0.644 m。338 的两个端点不变。
- 旧 342、2201、镜头 21 的附近眼位及五位 Malet Place 行人的局部线路也参与检查。测试范围只包括本模块与这些轨迹。整校保留物、光照、全局接缝、导航和最终画面应以母场景集成结果为准。[缩略图一](../tests/Making15/lenses-2440.jpg)　·　[缩略图二](../tests/Making15/lenses-2446.jpg)　·　[缩略图三](../tests/Making15/lenses-2452.jpg)　·　[缩略图四](../tests/Making15/lenses-2458.jpg)用于观察白模和陈设，软件投影省略玻璃及周边楼体。
- 安装到 014 的副本时，先对 `REPLACE` 指定的七个旧集合做保留式替换，再执行一次 `adjust(scene)`。从两层既有地形网格减去 144.322 m² 的工作室开口，沿墙体内部收边。测试中同时核对了旧网格局部切片，裁切范围和各层覆盖面积见[报告](../tests/Making15/review.json)。母场景通过 `street15.py` 重新采样路径、导入新镜头并调整原有 211 与 214。

街道及建筑轮廓含 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 的 ODbL 数据。高程使用 Environment Agency LiDAR（[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)）。[建筑参考出处](../research/making15/geometry_sources.json)和[工坊图集出处](../research/making15/room_refs.json)记录核对使用的公开图片来源。
