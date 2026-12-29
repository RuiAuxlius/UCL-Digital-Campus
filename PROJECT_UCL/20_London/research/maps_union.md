# 25 Gordon Street 的学生咨询和志愿者服务

英国楼层编号从 G 起算。G 层有学生会、Gordon’s Café 和 The Hanger。本层扩建从街道经过这些空间，沿原有楼梯进入一楼 Advice Service、二楼 Volunteering 和 Student Social Impact，接着仍可去三楼 Phineas 和四至八楼数学系。路线还原的是虚拟参观，正式到访请按学生会当时的预约和开放要求安排。

| CAM | 位置 | 细节 |
| --- | --- | --- |
| 1740–1742 | 一楼楼梯口及接待台 | 低位台面、木格条、玻璃隔断、单页架 |
| 1743–1745 | 临街凸窗 | 三面独立窗洞、暖气片、帘绳、弧背座椅、吊灯和迎宾墙 |
| 1746–1749 | 转角和等候区 | 四间面谈室的闭合门、门牌、扶手、长椅和导视 |
| 1750–1754 | 二楼志愿者活动区 | 分组桌、座椅、学习用品、插座、复印设施和资源柜 |
| 1755–1759 | 窗边与团队交流区 | 窗边矮柜、资料架、彩色分区、项目便签和沙发 |

## 年代选择

[UCL 旧教学场所目录](https://www.ucl.ac.uk/isd/sites/isd/files/migrated-files/avertised-locations.pdf#page=1)和[Lyu 与 Pitt 对课堂环境的调查](https://discovery.ucl.ac.uk/10195088/1/Pitt_lyu-pitt_The%20impact%20of%20IEQ.pdf#page=16)保留了 D103 讲堂的记录。建模时核对了以下更晚的楼层用途资料。

- 学生会[项目总览](https://studentsunionucl.org/overview-of-project)和[改造咨询展板](https://studentsunionucl.org/sites/default/files/u203992/support_hub.pdf)标明一楼拆除阶梯式座席、改造平地等候区与四个独立会谈间。咨询图纸同时提供二楼的志愿者服务、工作区和会谈区关系。
- [2019 年开放报道](https://studentsunionucl.org/articles/brand-new-union-spaces)确认该楼改造完工，咨询服务与志愿者服务分别进入一、二楼，四楼交给数学系。这一点也可与[数学系四楼开放记录](https://www.ucl.ac.uk/mathematical-physical-sciences/news/2020/mar/4th-floor-opening-30th-october-2019)交叉核对。
- [学生会服务介绍第 21–22 页](https://studentsunionucl.org/sites/default/files/2025-06/1.%20Intro%20to%20the%20Students%27%20Union%2025-26_0.pdf#page=21)与[Advice Service 页面](https://studentsunionucl.org/advice-and-support/advice-service)支持采用现有用途。模型未在同一层重复摆放旧 D103 的阶梯座席。院落另一边的 E28 由 maps_faculty 单独保留。

## 建模边界

平面图是改造方案。旧讲堂的精确界线、完工后的墙位、办公桌配置、配色与灯具没有竣工测量。模型以临街斜凸窗、接待面朝向和后部面谈区为参照，借用既有楼梯位置，调整了进深和内走廊。电梯前室原有门扇保留，在侧面开通适配步行路线的入口。面谈室止于关闭的门扇，其余非公共办公室以部分隔墙、工作台或实体轮廓表示。模型中的项目资料、板书、标牌和屏幕均为重新设计的概括图形，未放入真实个案和人员记录。

最有帮助的补拍是获准后从电梯前室回望楼梯、面向访客接待台及临街凸窗、二楼转角和入门的广角照片。需避开访客、职员、电脑和文件。

## 复现

在校园组装顺序中把 maps_union 放在 north、unionlife、teaching、maps_faculty 后。maps_union_rooms 由它自行加载。prepare 在内存中替换局部实墙，保留上层、楼梯与窗洞边框。build 添加门厅等细部。apply_materials 为漆面、地毯和织物生成材质。移除 maps_union 并从新的 Python 进程重建即可恢复上一版本。集合归于 54 Students’ Union UCL 下的 25 Gordon Street。

从 PROJECT_UCL 运行以下预检。第一项检查物理楼和数学系及一、二楼的联系，第二项只加载 25 号的临近楼层，用 Blender 复核相机曲线并输出低采样小图。

~~~sh
python 20_London/tests/maps_test.py maps_Scheck --support --probe
python 20_London/tests/maps_test.py maps_Srender --support --slim --audit --views 1741,1743,1748,1751,1756,1758 --width 640 --samples 5
~~~

纯几何预检包含 165 个机位和新旧 59 条路径，78,813 个抽样未触发预警。该预检不展开字体、倒角等渲染阶段细节。模型曾根据预览调整低柜、接待台边缘、等候椅与楼梯口朝向，并为访客区增加顶棚、灯具、楼层牌和墙面细节。

## 渲染与步行核查

[S7 的 9 张 Cycles 工检图](maps_union_proof.jpg)保留了实际采样图的原始像素，宽 378 像素，每张 3 采样。窗外尚未加载邻楼，接待台与桌面的高光不能直接代表全场景中的光照。[Blender 路径记录](maps_union_qa.json)来自实际的 24 fps 相机曲线，检查时关闭倒角以节省内存。新旧共 46 个静态机位、12 条路径、5,551 帧，未触发净距、悬空或穿墙预警。其中新增 20 个静态机位、7 条路径、2,147 帧，长度按各段相加约 109.87 米。新增路径的眼位最近净距约 0.530 米，最低身体采样净距 0.167 米，视点至下方表面距离 1.499–1.727 米，最大单帧转角约 2.42°。这些结果限于已检查的路径，不构成完整平面的通行保证。

若要单独重建表中的工检图，可在 PROJECT_UCL 运行以下命令。两组图都生成后，用 20_London/tests/maps_proofs.py 重制联系页。

~~~sh
python 20_London/tests/maps_test.py maps_S7 --support --slim --audit --views 1741,1743,1744,1748,1751,1752,1755,1757,1758 --samples 3 --threads 2 --width 378
~~~
