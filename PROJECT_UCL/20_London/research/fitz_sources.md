# Fitzrovia 的两栋 UCL 建筑

在 **Howland Street** 可沿柱廊看五扇橱窗，向西走到 Cleveland Street 的小广场。从 **99 Charlotte Street** 可经门前台阶进入 Astor 接待厅，下楼到公共休息室和树池庭院。两条街按各自的轴线衔接。场景保留建筑前的人行道、排水口、路缘、信号柱、自行车架和邮筒。

| 集合 | 相机 | 可探索范围 | 建模边界 |
|---|---|---|---|
| 45 Sainsbury Wellcome Centre | 220–226 | 沿街波纹玻璃、独立外挑窗盒、通长柱廊及天花艺术、展示橱窗、入口旋转门外侧、西侧口袋广场。226 可俯瞰屋面花园和设备层 | 旋转门内只有从街面可见的接待背景，门设为静态。没有实验室或室内研究区。后部屏风和屋顶采用外观近似 |
| 46 Astor College | 227–233 | 街道台阶、入口坡道、玻璃滑门、抬高的接待厅、下行楼梯、下层公共休息室和庭院 | 楼上宿舍、私人区域、车道后端未开放。公共空间之间的楼梯位置、转折与高差是推测。没有模拟门禁、住宿流程或施工围挡 |
| 47 Fitzrovia | 街景随上述镜头 | Howland 和 Charlotte 的这一个转角，延伸至 Cleveland Street 端部和 Bedford Passage 街口 | 路幅、铺装、更新后的标线、停靠位置及灯柱间距有估计成分。行道树来自主场景，不在单独试渲中 |

## 平面和高程

- 主要轮廓对应 [OSM 20292806](https://www.openstreetmap.org/relation/20292806) 与 [OSM 20292805](https://www.openstreetmap.org/relation/20292805)。Astor 后翼及低层屋面另取 [1486043582](https://www.openstreetmap.org/way/1486043582) 和 [108251957](https://www.openstreetmap.org/way/108251957)。© OpenStreetMap contributors，[ODbL 1.0](https://www.openstreetmap.org/copyright)。两栋分别在 `fitz.py` 的局部坐标 F 和 A 中搭建，米制。柱廊、低层雨篷和凹窗按照片从简化轮廓向外或向内调整。
- 通过 `survey/topography.py` 查英国环境署 1 m DSM 和 DTM。SWC 的中位屋面约 54.73 m ODN，临街约 27.45 m，主波纹幕墙、后退体量和两组高层设备屏的模型顶部约 22.8、27.8、31.6 m，局部设备到 33.4 m。Astor 中位屋面约 52.35 m ODN，临街约 26.75 m，临街深窗带上沿约 23.3 m，后方女儿墙约 26.1 m。其后翼屋面约 49.24 m ODN，低裙房约 31.06 m ODN。模型以统一路面为基准，只采用相对高度。楼梯、台阶及坡道尺寸没有实测。数据许可与处理见项目 survey 目录。
- 临街照片显示 SWC 主要旋转门位于整面立面偏东处。OSM 的入口节点 3672498498 恰在近中央橱窗带，未用它给旋转门定位。建筑按 OSM 转角保留约 89 m 的正面长度，中心官网以约 100 m 描述整条柱廊。两者统计端点有差别。

## Howland Street 的资料

- [SWC 建筑说明](https://www.sainsburywellcome.org/content/our-building)和 [Ian Ritchie 事务所的完工照片](https://www.ritchie.studio/projects/sainsbury-wellcome-centre/)确认中段玻璃起伏更密、垂直槽形玻璃、两端深色玻璃转角、上层连续绿化和西侧绿墙座椅。公园白天没有模拟夜间投映。
- [幕墙工程 Frener & Reifer](https://www.frener-reifer.com/references/sainsbury-wellcome-centre/)的正立面图和构件规格用于安排窗列、铝框、活动遮片以及南侧静态定格的 3,850 片活动屏。个别遮片开闭和窗口宽度取近似。玻璃使用有厚度的槽板、外折缝、框条及磨砂涂层着色。半透明背衬采用散射外观近似。
- [中心展览页及 James Tye 公开照片](https://www.sainsburywellcome.org/content/exhibitions)列出 950 片吊片。官网其他概述和施工方约数为 1,000。模型按 95 排各 10 片布置。参考[沿街的现场照片](https://thesquaresofb.com/2016/10/10/art-installation-howland-street-london/)设置相反方向的图案。吊片采用原创谱线片段及色阶抽象图案，橱窗使用原创分层图形。没有复刻肖像、整份乐谱和屏幕内容，也未实现传感互动。

## Charlotte Street 的资料

- [设计方 Levitt Bernstein](https://www.levittbernstein.co.uk/portfolio/astor-college/)与 [UCL Estates](https://www.ucl.ac.uk/estates/case-studies/2021/jun/astor-college)介绍 2019 年改造、后方扩建和 Bedford Passage 衔接。以竣工照片调整了概念图上的入口和临街五排窗，未把概念图上的咖啡店名称当作营业现状。
- [Adept 幕墙工程照片](https://www.adeptfacades.com/projects/astor-college)显示浅色石灰石格架、绿蓝色釉面竖肋、彩色陶棍、深色基砖、黑色金属栏杆和砖墙收口。[Cooper Homewood](https://cooperhomewood.com/projects/astor-college/7)记录了屋面光伏，面板分组和位置按外观估计。
- [UCL Astor College 图片集](https://www.ucl.ac.uk/study/astor-college)提供立面、接待厅、公共休息室和庭院四个关键视角。重点对照了接待处木条屏和字标、弧形落地灯、蓝绿靠垫、楼下黑吊灯、露明管线、组合沙发、彩色木墙、圆形树池和长桌。UCL 曾注明 2025–26 学年有施工导致户外空间关闭。模型展示照片中的使用状态，不代表实际开放信息。
- [Camden 规划委员会报告，Astor 低层图及后立面，约第 76 页](https://camden.moderngov.co.uk/documents/s60636/1.%202.%20Middlesex%20Hospital%20Annex%20-%202017.0414.P%202017.0415.L%20-%20FINAL.pdf#page=76)可检索到 2015/1139/P 的审批图描述，支持将公共空间和带圆形设施的庭院置于较低一层。未能取得该页可量测的原图。房间朝向、接待厅抬高 1.085 m、庭院标高 −2.493 m 及连接楼梯均为与照片和建筑轮廓相容的工作假设。

## 局部复核

从项目目录执行 `../../.venv/bin/python -B tests/fitz_qa.py all verify --audit`（工作目录为 `PROJECT_UCL/20_London`）可重做局部 BVH 测试。传入 `--views 222,228,229,230,231 --width 640 --spp 5` 可做小图复核。模块本身接入主生成脚本时不读取任何照片或网络文件。第三方图片仅作研究对照，不作资产分发。

本次局部检查包含 133,683 个原始面、727 次集合引用和 40 个局部区域光。第一轮发现接待台边缘与街灯过近，随后移动街具并调整路线，补足软包家具曲面、玻璃转角和两侧相机。重复使用与主场景相同的行走插值，对相机视线、胸膝净距和地面支撑逐帧检查。结果见 `tests/fitz_verify.json`，不含其他街区或车辆的后加几何。

| 路线 | 距离 | 局部检查帧 | 问题 |
|---|---:|---:|---:|
| SWC 柱廊至口袋广场 | 98.15 m | 1916 | 0 |
| Bedford Passage 街口到 Astor 接待厅 | 60.56 m | 1182 | 0 |
| Astor 接待厅经楼梯至公共休息室和庭院 | 53.69 m | 1048 | 0 |

后续实地复核最有效的是从 Howland Street 对街正对入口留一个包含左右三根柱的视角，再从 Charlotte Street 街外量清台阶数量与坡道方向。若得到校方许可，可在无人的 Astor 公共区补拍接待厅与下行楼梯的转折、庭院门槛和回望公共休息室的视角。
