# 工程与生命科学区 · 复原记录

这里覆盖 Gower Street 南段大学一侧、Malet Place 工程教学组团、Darwin Walk 到 B40 的地上地下连接，以及 University Street 的 Rockefeller 正立面。以当前建筑群为目标，有些时间不同的照片显示了不同家具和牌匾，模型选择一个自洽的布置。它适合建筑观察和虚拟漫游，无法代替测绘、现行导览、通行许可或无障碍资料。

## 平面与屋顶

平面依据 [OpenStreetMap](https://www.openstreetmap.org/copyright) 数据 © OpenStreetMap contributors，ODbL，来自项目的 `19_Campus/geo/ways.json`。高度校对使用项目 `20_London/survey/levels.json` 中 Environment Agency 2022 版一米 LiDAR 数据，Open Government Licence。采样含树木、设备与庭院高差，建筑边界、裙楼及屋面分层需要解读。模型中地坪统一到接近零，未保留整条街的绝对高程。

* 27702997 为 Anatomy，入口节点 1448865416。主体沿街屋顶约 20.6 米。
* 27702973 同时覆盖 Darwin 与 Roberts 西段。Darwin 入口在 41597722 的 Darwin Walk 一侧，节点 510786052。后退屋面和设备层约 20.3 至 22.6 米。
* 802236338 为 Roberts 塔楼，顶部约 43.2 米。802236339 为 Engineering Front Building。27703019 为 Malet Place Engineering Building，屋面约 33.4 米。
* 40916732 为原模型的 Rockefeller。保留原主体和 Grant 馆内、University Street 入口，只替换旧上层简化装饰与题字，Gower Street 的历史门关闭。

## 历史与可见细节

[Survey of London / University College London](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=179) 的平立面、历史照片及文字为主要依据。页码为 PDF 页序。参考照片仅用于研究，建筑构件、展品、图形和家具均在脚本中构造。

* [Anatomy 历史照片](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=187) 与 [入口记录](https://www.accessable.co.uk/ucl/access-guides/anatomy-building) 支持 Simpson 1921–23 年的立面层次和木镶板门厅。模型重建带槽柱、三角楣、托石、花饰、石带、较晚的屋顶加建和横向通廊起点，保留 South Gate 原通行空间。
* [Darwin 与 Roberts 西翼](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=195) 的照片用于校准 1950 至 1960 年代的 21 跨与 9 跨立面、基座和上部后退。按 2007 年后展示窗状态重建前门，并参考 [English Heritage 蓝牌](https://production.english-heritage.org.uk/visit/blue-plaques/charles-darwin/) 的位置。窗内为几何造型示意。
* [Roberts 与 Malet Place](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=227) 涵盖原砖塔楼和后期改造。对照 Grimshaw 的 [Malet Place Engineering](https://grimshaw.global/projects/education-and-science/ucl-new-engineering-building/) 与 [Roberts 扩建](https://grimshaw.global/projects/education-and-science/ucl-roberts-building-extension/) 研究遮阳片、陶板、挑檐、玻璃槽和原建筑的连接方式。
* [Rockefeller 历史照片及图纸](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=405) 和 [转角照片](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=409) 支持旧医学院沿街巨柱、砖石交替转角、拱形窗扇、檐口和屋顶的重建。新旧饰面、石材接缝与雨蚀程度为艺术推断。

## 室内与路径

1. 参考 [UCL Engineering 来访说明](https://www.ucl.ac.uk/engineering/about-ucl-engineering/getting-here) 和 [Engineering Front Building 入口与楼梯照片](https://www.accessable.co.uk/ucl/access-guides/engineering-front-building)。入口按约 1.64 米开口，咖啡区有金属框橙蓝长桌、旧砖券和双层玻璃空间。楼梯参照资料给出的踏步范围，按 24 级、每级升高 165 毫米、进深 305 毫米和 1.29 米中间平台建模，实际级数、方位、办公室和走道布局为估计。
2. [Roberts 106 照片及门宽](https://www.accessable.co.uk/ucl/access-guides/roberts-building-lecture-theatre-106) 和 [UCL 研究表格 LT29](https://discovery.ucl.ac.uk/10195088/1/Pitt_lyu-pitt_The%20impact%20of%20IEQ.pdf#page=17) 支持一楼位置、约 860 毫米门宽、108 平方米、净高 5.3 米及座椅尺寸。模型按 9 × 12 米和 10 排、每排 12 座解释，桌排位置、入口过渡、教学图和设备位置为推断。
3. 参考 [Institute of Making Bloomsbury](https://www.instituteofmaking.org.uk/about/locations/bloomsbury) 和 [Materials Library](https://www.instituteofmaking.org.uk/materials-library/about)。按约 250 平方米的工作空间重建样品架、滚梯、成排玻璃罐、挂靴与手套、抽屉车、吊梁和工作台。具体藏品、陈列顺序、机具和工坊平面为示意。
4. 参照 [Darwin 入口照片](https://www.accessable.co.uk/ucl/access-guides/darwin-building) 与 [B40 现场图](https://www.accessable.co.uk/ucl/access-guides/darwin-building-lecture-theatre-b40)，入口包括六级踏步、侧坡、右侧接待窗和分跑梯。按照历史阶梯剧场及照片的蓝绿色椅面、木质镶板和弧形排座，构造 15 排、每排 20 座的讲堂。B40 位置、楼梯长度、后排桌、吊顶和室内动线均为重建推断。地下部分仅在 Darwin 边界内切开原场地，保留沿街步道、Science 与 Petrie。通往 Science 的高处连廊为外观，地面 Malet Place 路径可走。

## 复验

入口模块 `architecture/engineering.py`，机位 200–205 为入口与咖啡区、楼梯，206–207 为 Roberts 106，208–209 为遮阳系统，210–214 为 MPEB 和材料库，215–219 为 Gower Street，410–414 为 Darwin Walk 与 B40，415 为 Anatomy 门厅，416–418 为 Rockefeller。若此前加载了书店，172 会移至人行道。

从 `PROJECT_UCL/20_London` 执行以下命令可独立检验，不覆盖旧工程。小图是低采样局部检查，未包含全局树木、车辆、全部地形与背景。

```sh
../../.venv/bin/python tests/eng_test.py --cpu --legacy --probe
../../.venv/bin/python tests/eng_test.py --cpu --focus rockefeller --phase Rk2_ --width 546 416 417 418
```

保留的 `tests/eng_combined.json` 记录本次局部合测。新增 9 条共 6,792 帧，原 Grant 两条和两条沿街、South Gate 代理路径共 3,012 帧，合计 9,804 帧均通过，抽测身体最小净距约 0.308 米。此处验证的是数字模型。主工程总装结果优先。

局部多轮检查包括修正 Roberts 座位高差、EFB 采光槽封堵、材料库样品柜深度、Anatomy 门口落差、Gower 转角遮窗、Darwin 门扇路径与 Rockefeller 窗扇及立面层次。生成时使用真实网格、可复用部件和程序化石材、陶板、布料与金属。
