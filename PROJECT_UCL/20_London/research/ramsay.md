# 从 Grant Museum 到 Ramsay Hall

场景沿 University Street 向西走，跨 Tottenham Court Road 后沿 Maple Street 穿过 Whitfield Street，最后爬六级台阶进到 20 号宿舍门厅。可从主校区现有的 Grant Museum 正门步道接上。这个方向参考了 [AccessAble 的 UCL 步行线路 5](https://www.accessable.co.uk/ucl/access-guides/route-5-quad-to-ramsay-hall)。本工程只新增从博物馆门前开始的段落，过街点、铺石、坡度和交通设施为复原估计，现场通行请以校方及道路标示为准。

## 校舍

- [UCL Press 的 Survey of London 校史图集](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=446) 的图 272–275 给出了 2025 年照片、各翼关系、原 London 翼首层以上平面和分期。采用图集里的楼栋对应关系。OSM 所标 Ian Baker Hall 的部分轮廓同时覆盖 New York 一侧，不能直接把一个轮廓当作一整座同名楼。
- 重建了 Ralph Tubbs 设计的 London 翼、Whitfield Street 一面的 New York 翼、Paris 填补段和昔日 [49 Grafton Way](https://fitzrovianews.com/2025/11/08/history-notes-49-grafton-way/) 的 Rome 翼。Maple Street 的绿网、楼梯、蓝门与入口通廊根据 [AccessAble 的 London 图解](https://www.accessable.co.uk/ucl/access-guides/ramsay-hall-london) 和 [其他楼翼照片](https://www.accessable.co.uk/ucl/access-guides/ramsay-hall-rome-new-york-and-paris) 建立。网片为独立相交的金属条，可在背后看到窗户。
- 依据 [Levitt Bernstein 的设计资料](https://www.levittbernstein.co.uk/portfolio/ramsay-hall/) 中的实景关系布置 Ian Baker House 的混凝土基座、错移框窗、上部墙面以及连通南北院落的通道。围绕旧 Hertford Place 留出可走的室外庭院。
- [UCL Estates 的宿舍参观介绍](https://www.ucl.ac.uk/estates/news/2026/jul/estates-tour-inside-ramsay-hall)、[Ramsay Hall](https://www.ucl.ac.uk/study/ramsay-hall) 和 [Ian Baker House](https://www.ucl.ac.uk/study/ian-baker-house) 用于核对公共设施与家具类别。可进入接待、游戏休息室、半地下餐厅、示例卧室、共用厨房、图书室、计算机学习室及带立式钢琴的音乐室。房间位置、家具数量和用色部分推定。集中布置在几个可走的典型空间，未逐间重构两栋楼的全部床位。不代表校方的实际分配、开放范围或内部通行安排。
- Fitzroy Street 与 Grafton Way 的 [Indian YMCA](https://historicengland.org.uk/listing/the-list/list-entry/1113000) 参考了 [Fitzroy Street 立面](https://commons.wikimedia.org/wiki/File:YMCA_Indian_Student_Hostel,_Fitzroy_Street_(geograph_2659106).jpg)，保留架空底层、独立柱、横向窗带、方窗、顶层廊道和半圆端部。该建筑与周边商业建筑只作街景，未开放室内。

## 街道立面

- University Street 5 号 Rayne Building 参考 [Survey of London 图 264](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=432) 的 1990 年正面实景，保留门廊历史题字、最窄一列窗带和砖砌楼梯塔，附现名标牌。题字与街道其他元素的年代不同。
- [The Court](https://commons.wikimedia.org/wiki/File:Court,_Fitzrovia,_W1.jpg) 的斜切角门、壁灯、花槽和木长凳，以及 [2 Maple Street 的 Historic England 登记](https://historicengland.org.uk/listing/the-list/list-entry/1113108) 所载灰泥店面和红砖窗楣。可从街上通过透明窗看到吧台、酒瓶、座位和吊灯，店内是有景深的布景，未按商户实际室内图测绘。
- [4–8 Maple Street](https://propertylinkassets.estatesgazette.com/images/20240313/3-119040034.pdf) 和 [Area 的接待空间改造](https://area.co.uk/case-studies/maple-street) 确认玻璃立面及四层办公用途。邻近 Whitfield 转角与 Midford Place 属于次要街景，按实测轮廓和侧影分段，窗距、店面及内侧附房简化。
- [The Fitzrovia News 2026 年角楼照片](https://fitzrovianews.com/2026/02/03/history-notes-the-globe-public-house-maple-street/) 与 [Camden 地区规划第 94 页](https://www.camden.gov.uk/documents/20142/4820180/Fitzrovia%2BArea%2BAction%2BPlan%2BAdopted%2BMarch%2B2014.pdf/2472d8e9-6157-f4a4-cf93-09e5e4148335#page=94) 支持将 The Qube 建在 Maple 与 Whitfield 的东南角。玻璃的分隔竖鳍为独立构件，近街转角含局部前台和办公桌椅，可透过两层窗观看。其余窗面用不透明的环境反射近似。

## 数据与复建

轮廓取自项目中的 19_Campus/geo/ways.json，© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。高度参照 survey/levels.json 及地面、屋顶栅格，© Environment Agency 2022，含 OS 数据 © Crown copyright and database right，OGL v3.0。树位取自项目中的 Camden 街树清单。上述图像只用于观察，几何模型不含照片贴片。

先由 20_London/studio.py 对所有模块执行 prepare 与 EXCLUDE，再由 ramsay.build() 生成集合 74 Fitzrovia。依赖 medical、torrington 共享构件和材质，建议排列在两者之后。ramsay.prepare 对外圈地坪做局部开洞以容纳下沉餐厅，无须修改旧版脚本。渲染材料安装调用 ramsay.apply_materials()。

相机 740–751 记录 Maple Street 入口、通廊、接待与典型生活空间。752–756 在 Ian Baker 院内与共享房间。757–762 为外翼、Indian YMCA 与北院。763–769 是连接路线的街景。

在 20_London 下运行以下独立局部复核命令。替代物只包括相邻 OSM 轮廓、树干和衔接地坪。旧楼门前陈设、跨模块遮挡与碰撞需由完整工程另外复核。

```sh
../../.venv/bin/python tests/ramsay_test.py --legacy --probe
../../.venv/bin/python tests/ramsay_test.py --legacy --probe --wide
../../.venv/bin/python tests/ramsay_test.py --legacy --cpu --samples 4 --width 576 --phase preview_ 740 745 747 750 754 756 757 760 764 766 768
```

局部重建两轮通行核验均通过。共 12 条导览线，按标准检查器采样 16,751 帧，按路线重复计算共约 858 米，最小身体净距 0.3014 米。30 台静态机位最小净距 0.347 米。Grant Museum 前至 20 Maple Street 前台的主连接长约 333.3 米。报告见 tests/ramsay_walk.json 和 tests/ramsay_wide.json。
