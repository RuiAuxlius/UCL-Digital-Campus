# Cruciform · 从 Gower Street 到楼上的研讨室和地下讲堂

本层由 `architecture/cruciform_detail.py` 接入。旧版 `04_Scripts/cruciform.py` 和 `19_Campus/cruciform_hub.py` 都保留原文件，构建时通过 prepare 替换门廊、楼梯塔和讲堂。保留旧病房大轮廓、角塔、Hub 大部分家具与隔墙，再补上窗台、通风格、转角阳台、坡道、镶嵌地砖、廊桥、楼上教室、地下接廊和 Grafton Way 街角。旧 75 号机位转向重建后的讲堂前墙。

## 依据

- [Historic England 1113059](https://historicengland.org.uk/listing/the-list/list-entry/1113059?section=official-list-entry) 和[原项目的街景图索引](../../01_Research/cruciform.md)记录 Waterhouse 父子医院的四层交叉病房、通风格和端部阳台、带金属栏杆的低院、门房双层与阁楼、尖顶楼梯凸间和后方的钟楼。设计中刻意保留两个不同的屋顶轴位。校门对面最高的部分为尖塔，Wilkins 的穹顶在街道另一侧。
- [AccessAble 主楼及各楼梯图组](https://www.accessable.co.uk/ucl/ucl/access-guides/cruciform-building)是近景主要依据。对照门口三阶、右侧坡道、花岗岩门柱、双色线脚和马赛克踏面、接待窗、侧面休息区、带书写台和拱窗的黑白通廊、通往上厅的八阶与金褐色釉面砖，以及右转的 Hub 下行楼梯。模型将手推门扇设为常开，方便镜头通过。
- [Foyer 102](https://www.accessable.co.uk/ucl/access-guides/cruciform-building-foyer-102-seminar-room-2-london) 的照片及全景支持白色桌、黑座、侧墙排椅、线性灯和灰色地毯。101、102 在一楼，201 在二楼，楼梯在入口左手边。房间边界、102 的具体朝向以及 101、201 的布置按窗轴与楼梯剩余空间推演。
- [Burwell Architects 的图组，特别是 494 CRU 013](https://www.burwellarchitects.com/content-item/cruciform-hub-ucl)用于定位地下接待区、展柜、扇形大讲堂、另一条斜向长厅、个人桌与讨论区。复用 [Hub 复建说明](../../19_Campus/Cruciform.md)中的平面配准关系。北翼与中央通道的若干断墙依据门洞和可步行净距调整。原地下阅览路线偏移约 6 厘米以增加柱边净距。
- [B304，LT1](https://www.accessable.co.uk/ucl/access-guides/cruciform-building-b304-lecture-theatre-1-london) 和 [B404，LT2](https://www.accessable.co.uk/ucl/access-guides/cruciform-building-b404-lecture-theatre-2)的全景分别展示深蓝围壁、扇形绿座与双走道，以及浅色墙、矩形吸声板、直排绿座与中央走道。讲台、活动白板、投影机、每张座椅和排桌均为实物几何。两张投影画面为自制课程示意。
- [UCLH 的 EGA 介绍](https://www.uclh.nhs.uk/our-services/our-hospitals/elizabeth-garrett-anderson-wing-maternity)和[由 Gower Street 前往 EGA 入口的图组](https://www.accessable.co.uk/university-college-london-hospitals-nhs-foundation-trust/elizabeth-garrett-anderson-wing/access-guides/route-plan-main-transport-interchange-to-the-elizabeth-garrett-anderson-wing)显示 25 Grafton Way 医院转角的玻璃挑篷、自动门与围栏内单车区。该翼仅建外部，临床楼层、出入口背后的医院内部未建。

平面轮廓取自 02_GIS/campus_context.json，含 27432119、863409196、863409199、863409200、863409202 和 37982218。© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。高度对照 20_London/survey 地形与屋顶栅格，© Environment Agency 2022，含 OS 数据 © Crown copyright and database right，OGL v3.0。1 米格网不能量出尖端金属构件，局部塔帽高度按照片估计。各链接图像仅用于观察。

## 模型边界和质检

相对街面约 0.468 米进入门房，经八步到约 1.746 米的内廊。两组折返楼梯到 4.019 与 6.846 米，下层 Hub 在约 −2.46 米。标高、走道长度、净宽、台阶尺寸、讲堂座位数、灯具、室内家具和现代玻璃表皮为示意，不能用于导航、无障碍通行判断或容量计算。病房楼的上层主要作窗饰和屋顶表现，未逐间搭建。现有资料不足以确认所有历史砖饰和设备。建议用校门对面斜向街拍、中央交叉通廊与两教室门外的连续照片优先校正。

摄影机 850–855 位于门廊外，856–862 进入接待与釉砖廊，863–867 上楼，868–873 记录翼楼与钟塔，874–885 展示讲堂和入口，886–891 返回藏书和学习区，892–895 为 Grafton Way 转角，896–899 为正门细部、旗杆和晚景。保留原 70–77 号相机。独立检查在 20_London 目录以包含 bpy 的项目环境运行。

```sh
../../.venv/bin/python tests/cru_test.py --legacy --probe --wide
../../.venv/bin/python tests/cru_test.py --legacy --cpu --phase sample_ --width 512 --samples 4 850 858 864 871 874 880 891 894
```

分轮检查重点修正了常开木门与坡道碰撞、旧窗面挡住画廊通路、折返平台地坪间隙、讲堂入口错位、阅览长廊初始断墙，以及楼顶摄影机被山墙遮住的问题。独立检查仅加载该建筑、旧版 Hub、近旁树干及道路地坪替代物，跨模块碰撞与整场视线还需由合集复核。

最终局部报告见 `tests/cru_wide.json`。共 13 条楼内外路线，约 320.3 米，含 2 条保留路线，另加入一条旧 Grant Museum 连接路段作回归检查。按 0.298 米眼、胸、膝净距筛查 6,890 个动画采样，未发现穿越或失去地面的问题。最小净距约 0.307 米，58 个固定机位眼点的最小净距约 0.483 米。上述距离不代表人体通行认证。

追加近景依据为 AccessAble 图组的门房正面和 [UCL 官方夜景](https://www.ucl.ac.uk/sustainable/news/2022/oct/ucl-launches-switch-team-reduce-energy-wastage)。门柱加了卷涡纹和金属铆点，门外补了旗杆和停在栏杆边的蓝色自行车，拱下有一块可移动的湿滑提示牌。透过傍晚光线补出红砖病房和塔顶暖色，在石材和陶土面叠加竖向水痕。灯位、功率、临时物件和点亮的窗格均为视觉推演。第 853 号机位原先接近一名行人的首帧位置，已向门廊平移并略放宽视角。用 Rain17 的运动缓存复核，首帧眼点与该行人水平中心相距约 0.82 米，位于镜头背后。单模块 98 盏灯。蓝调色温可用上述第二条命令的参数 `--weather blue 868 896 897 898 899` 检查。
