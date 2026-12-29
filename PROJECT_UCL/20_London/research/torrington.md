# Torrington Place 和 Chenies Mews

生成入口为 `architecture/torrington.py`。主楼采用 1–19 Torrington Place 临街转角作为局部原点，沿街方向与 Gower 主轴独立。往西可以从 Huntley Street 经过 Mullard House、西翼、Brook House 走到 Tottenham Court Road，也可以从 Chenies Mews 到 72 Huntley Street，再由 University Street 到达原有 Grant Museum。以下记录区分有资料支持的部分与为了漫游所作的解释。

## 地理依据与边界

* 地块采用 [OpenStreetMap](https://www.openstreetmap.org/copyright) © OpenStreetMap contributors，ODbL，见项目中的 `19_Campus/geo/ways.json` 和 `20_London/survey/relations.json`。高度取 Environment Agency 2022 一米高程资料及项目 `survey/levels.json`，按临街地面与屋面回波校准。屋顶大块台阶使用原始 DSM 列剖面复核。该数据在城市街谷中混合了墙、树冠、屋顶附属物和采样误差。街面接入旧工程统一标高，局部保留落差。街口现场树位参考 Camden 市政树木记录，由共享城市植被模块生成。数据和许可见主工程说明。
* 1–19 为 OSM way 1050322259。地面两层台基长约 54.6 米，较高块体退后约 13 米，主要屋面约 35.5 米。西翼和较高设备回波约 41 至 44 米。沿街玻璃面和砖墙、白色竖肋、立面排数、坡道与雨棚对照照片校准，单个窗扇、洞口进深和构造尺寸多为图像估计。
* 188 Tottenham Court Road 为 749898376，位于较大地块 40860364 内，只生成一个实体入口。另替换 40770457、40770463、41854689、41854690、40770461、748992326、42112131–42112133 及关系 11859924。关系的负数标识对应总装系统中单独生成的复合多边形，保留了内院。
* 48–70 和 72 Huntley Street 一带、Chenies Mews 的地块包括 40916730、48161697、1392117018、748992327–748992340。Gower 方向的末端与上一模块的乔治时期联排背面相接。University Street 原有 Grant 入口和室内保持原样。本模块不改变既有工程文件。
* 原街道的 Torrington Place 西伸约 95 米。新铺装从该段端点继续，Huntley Street 和 Chenies Mews 有单独的车道、石板、缘石、排水沟、井盖、过街台面与照明。Tottenham Court Road 保留原车道，重点补临街石板。路灯、路标、停车设施和局部标线按地点气质配置，未作逐件测绘。道路为三维场景，不能作为现实交通指令。

## 1–19 Torrington Place

1. [UCL Urban Geology，地点 7](https://www.ucl.ac.uk/mathematical-physical-sciences/sites/mathematical_physical_sciences/files/building_bloomsbury-tcr-compressed.pdf#page=4) 记载 Mullard House 展窗下采用 Bastite serpentinite。绿色基座用扭曲的三维矿脉、湿润抛光层和板缝重建。正立面以 [AccessAble 建筑照片](https://www.accessable.co.uk/ucl/access-guides/torrington-place-1-19)、[临街正面](https://commons.wikimedia.org/wiki/File:1-19_Torrington_Pl.jpg) 与 [Bartlett 楼宇研究](https://www.ucl.ac.uk/bartlett/sites/bartlett/files/pei_2022_1-19_torrington_place_energy_case_study_final.pdf#page=1) 核对。前厅、西翼、窗下彩条、透空雨棚、黑色栏杆和入口外方格玻璃砖均有独立几何。
2. 主入口依据同一 AccessAble 资料设 5 级、每级约 165 毫米，前门通行口约 1.08 米。前台位于门内约 3 米，有 1.05 米与 0.76 米两段高度。竖向断纹木条、石质凹凸面、挂灯、明装管道和候座均参照照片。平台升降机为外观，主楼梯采用 24 级，每级 165.5 毫米。数字场景的门扇按照参观动线布置，实际门禁与开放条件随学校安排。
3. [UCL Estates 的底层场地资料](https://www.ucl.ac.uk/estates/sites/estates/files/torrington_place_floor_plan.pdf) 有 G09 等培训房间名。[UCL 公布容量表](https://www.ucl.ac.uk/estates/sites/estates/files/torrington_place_prices_-_euston.pdf#page=1) 列 G09 教室布置 12 人、B17 讲堂 92 人。以 [B17 双门和全景](https://www.accessable.co.uk/ucl/access-guides/torrington-place-1-19-lecture-theatre-b17-london) 还原两道木饰门、86 厘米主扇、轻微坡地、浅色书写板、深色软面固定椅、几何切纹的声学墙、讲桌及灯带。模型取 8 排，前排 8 座，其余每排 12 座。屏幕内容为原创的城市剖面示意。G09 取 6 张双人桌。
4. G09 和 B17 的精确坐标、柱网、出入口方向、房间进深、坡度、阶梯级数与连通布局是为本场景构造的合理解释，没有建筑实测图支持。B17 下方同时切除旧地面实体及街区覆盖层。切口留在建筑内部。可进入范围限于接待厅、楼梯、培训室和讲堂，楼上办公层和西翼主要展示外观。

## 西端与两座转角

* [183–190 Tottenham Court Road，2024 物业资料，第 7 页](https://lewisandpartners.com/wp-content/uploads/2024/08/LP-Tottenham-Court-Road.pdf#page=7) 提供街面连续摄影、临街主要单元及 188 为上层 UCL 办公入口的证据。模型中 183 的餐吧、184–187 的客厅展示和 189–190 的橱窗依据当期租户布置。188 可进入一段由模型作者推定的木饰层、电梯与接待台前厅，未核实真实室内。各店和办公楼不应全部视为大学物业。
* [Historic England，1379023](https://historicengland.org.uk/listing/the-list/list-entry/1379023) 描述 Heal’s 北段 1961–62 年扩建的七跨交替节奏、方柱、深窗、蓝与奶油色陶瓷浅浮雕和顶层悬挑框架。现场特征由 [Axiom Architects 摄影](https://www.axiomarchitects.co.uk/project/1048/2-16-torrington-place-architecture) 交叉核对。模型重建转角延展与相邻 2–16 号 Brook House。器皿饰纹和店内家具是原创示意。此处重点覆盖最接近路口的一段。
* [Camden Bloomsbury Conservation Area，5.78 与附录](https://www.camden.gov.uk/documents/d/guest/ld53-bloomsbury-conservation-area-appraisal-and-management-strategy-adopted-2011#page=44) 用于区别 Gordon Mansions、Woburn Mansions 与 Huntley 街对侧。参考 [Gordon Mansions 实拍](https://commons.wikimedia.org/wiki/File:Gordon_Mansions,_Torrington_Pl.jpg) 和 [Marlborough Arms 门面](https://commons.wikimedia.org/wiki/File:Marlborough_Arms,_Bloomsbury,_WC1.jpg)。红砖圆角塔、陶土拱头、门楣、烟囱与铁艺分别建模。靠酒馆一侧有白色凸窗、红篷、挑牌、转角木门和露天桌椅。招牌和窗内货品按不同年份资料组合，未实时核实在营状态。

## 从 Chenies Mews 到 Grant

* [Survey of London，2025 年实拍](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=416) 及[同书建筑史](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=421) 说明 Paul O’Gorman Building 正面为金属拉索固定、角度不同的陶土百叶。模型以四层分段、每片六节并带支脚、拉索的几何重建。底层玻璃与后方座位、上层退台、街道上方的架空部分亦单独建模。[主入口资料](https://www.accessable.co.uk/ucl/access-guides/paul-o-gorman-building) 提供左侧四级与右侧 1.20 米坡道、约 1.18 米外门和内侧门间距等参考。模型允许从街上进入至接待窗前，前厅进深参考约 12 米。内部楼梯造型、候座和柱位为图像推断。
* [Survey of London，第 424–426 页](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=424) 及 [UCL Estates 楼宇清单](https://www.ucl.ac.uk/estates/our-services/area-facilities-management) 支持 51–67 Chenies Mews 的七个主要开间、2006 年建筑和隔壁 69–75 Roger Williams Building 的浅黄砖外观。[86–98 实拍](https://www.accessable.co.uk/ucl/access-guides/chenies-mews-86-98) 用于还原原厂房的白色基座、钢窗与橙色门面。沿街的医疗研究楼只建外饰及少量可见公共空间，不重建内部专业设施。
* Huntley 的 46–70 号联排、檐口、窄窗与小老虎窗参考 Camden 保护区描述。屋顶、背面和庭院为较低密度的情境建模。楼后视角保留连接，近景精度低于主要临街一侧。

## 查看及独立复验

| 机位 | 覆盖 |
| --- | --- |
| 460–465 | Mullard House 临街、退台、主入口、西翼 |
| 466–468 | 接待区、访客座位、G09 |
| 469–473 | 楼梯、B17 入口、讲台和观众席 |
| 474–476，479 | 183–190、Heal’s、Brook House、188 门厅 |
| 477–478 | Marlborough Arms、Gordon Mansions |
| 520–522 | Paul O’Gorman 沿街、入口和前厅 |
| 523–529 | Chenies Mews、Huntley Street 和 Ridgmount Gardens |

在 `PROJECT_UCL/20_London` 内可运行下列命令。局部脚本在内存编译，测试输出只进入 `tests/torrington_*`。它不会打开或覆盖旧的 Blender 工程。公共照片只用于视觉核对，生成工程不依赖原图。

```sh
../../.venv/bin/python tests/torrington_test.py --cpu --legacy --grant --probe
../../.venv/bin/python tests/torrington_test.py --cpu --focus theatre --legacy --phase B2_ --width 528 471 472 465 466
```

局部图用少量采样，树干用于位置校验，未生成完整树冠、车流和远景。局部检验包含原有 Grant 两条路线、原地面切口、道路和 Camden 树干代理。整合版的通行校验优先。不可把数字场景用作现实建筑导览、无障碍证明或出入依据。

### 局部复验记录

局部实跑见 `tests/torrington_combined.json`，扩大碰撞半径的复测见 `tests/torrington_wide.json`。新加 30 个机位、9 条步行线路，含重复路段总长约 892.66 米，动画采样 17,421 帧。加入两条原有 Grant 路线，共 18,118 帧、36 个静帧机位，校验覆盖距离路线较近的 424,124 个三角面。修正玻璃门开启方向、楼梯下表面、路灯位置、转弯半径与入口平台支撑后，常规和三处均取 0.298 米半径的复测都未见越面或地面异常，采样的三个高度所测几何最近距离最小为 0.2982 米。这是离散点碰撞测试，未计入动画人群、整合后的全部城市场景和所有细小倒角。
