# 从考古学院走到 Bloomsbury 三座花园和大英博物馆

入口脚本为 `architecture/squares.py`，与 `queen_support.py`、`queen_garden.py` 和 `bartlett_parts.py` 共用构件。底图、坐标及单位沿用 20_London。地图几何来自 [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，建筑高度参考本项目英国环境署地表模型与地形模型差值。模型中院系、SOAS 及博物馆共用坐标，后两者为邻近机构。各机构开放权限与本场景中能否穿过门洞分别处理。

## 路线和定位

从 31–34 Gordon Square 考古学院门外出发，依次找下列路线名称中的关键词。

1. **Archaeology to the kiosk** 穿过 Gordon Square，沿实际小路抵达售货亭旁的东南门。场景开敞处可直接转入相交的 **From the church gate**。沿该线往前到 50–51 号两座相通的排屋。反向可回到 14–15 号图书馆和 Byng Place。
2. **Woburn Square • across the garden** 从过街终点走到长形园地尽头。下一段 **Thornhaugh Street** 从同一位置经 SOAS Philips Building 背后通往展馆正对面。
3. **SOAS Gallery • front entrance** 走进 Foyle Gallery，再接 **Japanese roof garden**。若希望继续向南，可在展馆对面直接选择 **Torrington Square, Malet Street**。其终点在本地坐标 (569.997, 0.050)，与 `museum_wings.py` 的 Malet Street 路线衔接，经过 Montague Place 抵达 Great Court。
4. 展馆对面的另一条 **SOAS to Russell Square** 经绿色车夫小屋前抵达西侧园门。从 **SOAS gate to the fountain** 去中心喷泉及咖啡厅，有东、西两组花坛间的支路。各路线的相接点可在视口接续穿行，独立相机切换时视线会改变。

| 固定机位 | 设计范围 | 还原边界 |
| --- | --- | --- |
| 640–649 | Gordon 和 Woburn 两座花园，售货亭、屋架、座椅、游乐架、纪念小像和园门 | 亭内设备、家具和绿植组合按同类物件估计。小型纪念像只表达位置和体量 |
| 650–659 | Russell Square、Caffè Tropea、K6 电话亭、车夫小屋、Bedford 纪念碑和中心地喷 | 可进入咖啡厅。吧台、桌椅和灯具为推定布置。水柱和水滴为静态几何 |
| 660–666 | Christ the King 和 The Cloisters 的 Byng Place 外景，包括跨翼、尖拱窗、十二瓣玫瑰窗、角塔及礼拜堂 | 未进入教堂。窗格带深色背衬，窗玻璃图案及北侧次要体量仅为推定 |
| 667–678 | Gordon Square 16–25、36–53 及 Woburn Square 10–18、24–28，36 个基础轮廓，含合并排屋。51 号进入前厅、接待处和第一层研讨室，横向走到 50 号 | 位置与功能依据公开记录。各室内尺度、陈设及 105 号所在开间按建筑构造推演。其余排屋仅制作立面 |
| 679–682 | 14–15 Gordon Square，Dr Williams’s Library 历史复原，可到主厅、上方双层高阅览室及夹层书廊 | 依据售前资料。图书、书画和纹章均为概化造型。文献未确证哪一层对应照片中的房间，楼梯位置近似，省略部分非公开房间 |
| 683–689 | 邻近 SOAS Old Building、Philips Building、SOAS Gallery 和一楼日式屋顶花园 | 仅前展厅、向上通道和屋顶花园可进入。内部饰面和临时展品按公开图像演绎，未建地下展厅、教职工用房及动态电梯 |

## 图像及尺寸依据

* 依据 [Gordon Square](https://bloomsburysquares.com/the-squares/gordon-square/) 与 [Woburn Square](https://bloomsburysquares.com/the-squares/woburn-square/) 核对开敞草地、林缘、自带长椅的四坡顶木亭及青铜小像。三园平面分别取 OSM 4253288、4253286 和 3241371，按人行道与园门节点切开围栏。Gordon 保留原工程内树，Russell 复用市政点位和 20 片独立灌木轮廓。
* [Historic England 1000213](https://historicengland.org.uk/listing/the-list/list-entry/1000213) 讲述 Russell Square 层次与历史。[中心喷泉实景](https://bloomsburysquares.com/wp-content/uploads/2012/05/russell-square-fountain-with-leaves.jpg) 用以校正一高八低的喷流、浅层积水和排水孔。[车夫小屋实景](https://commons.wikimedia.org/wiki/File:Green_Cab_Shelter,_Russell_Square.JPG)、[Caffè Tropea](https://caffetropea.co.uk/contact/) 和 [Historic England 1246153](https://historicengland.org.uk/listing/the-list/list-entry/1246153) 分别支持绿色木构、咖啡厅及雕像基座造型。
* [Historic England 1113038](https://historicengland.org.uk/listing/the-list/list-entry/1113038)、[Byng Place 方向实景](https://commons.wikimedia.org/wiki/File:London_July_2015-1.jpg) 和 [东立面实景](https://commons.wikimedia.org/wiki/File:London_July_2015-8.jpg) 支持 Brandon 教堂的五跨中殿、三跨圣所、侧廊、低矮 Lady Chapel 和未完成的中央塔。沿 40205768 读取地表剖面，主屋脊约 28 米，平顶十字交叉塔约 31 米。受个别采样缺口和植被影响，约束仅至体量层级。
* [16–25 号](https://historicengland.org.uk/listing/the-list/list-entry/1113029)、[36–46 号](https://historicengland.org.uk/listing/the-list/list-entry/1113031)、[47–53 号](https://historicengland.org.uk/listing/the-list/list-entry/1113034)、[Woburn Square 10–18](https://historicengland.org.uk/listing/the-list/list-entry/1379206) 的名录记载分别支持粉饰墙、黄砖、山花、柱廊、铁阳台、凸出开间和拱形门楣。配合 [51 号门牌与蓝牌近照](https://commons.wikimedia.org/wiki/File:Gordon_Square_(east_side),_London_6.jpg) 和 [Woburn Square 实景](https://commons.wikimedia.org/wiki/File:Woburn_Square_-_geograph.org.uk_-_463266.jpg)。东列末栋按 SOAS 的 [53 号出入说明](https://www.soas.ac.uk/sites/default/files/2022-10/Access%20-%2053%20Gordon%20Sq.pdf) 与名录连续编号，底图 557814862 的名牌编号有差异。其门廊节奏有概化。
* [UCL 51 号联系页](https://www.ucl.ac.uk/social-historical-sciences/americas/about/contact-us)、[50–51 号通行说明](https://www.accessable.co.uk/ucl/access-guides/gordon-square-50-51) 及 [105 号活动页](https://www.ucl.ac.uk/social-historical-sciences/events/2025/may/images-history-seminar-letter-laos-allan-sekulas-postscript) 支持三级入口、0.94 米门扇、接待处、两栋横向连廊及内梯。研讨室尺寸、座位与投影位置未实测。[UCL 22 号院史](https://www.ucl.ac.uk/mathematical-physical-sciences/sts/about-sts/history-22-gordon-square-stss-home) 和 [UCL 院系建筑清单](https://www.ucl.ac.uk/estates/our-work/inclusive-environments/inclusive-facilities-ucl/toilets-ucl) 用于核对院系。
* [UCL 2024 年收购公告](https://www.ucl.ac.uk/news/2024/may/ucl-acquires-dr-williamss-library-and-henry-morley-building)、[Historic England 1113027](https://historicengland.org.uk/listing/the-list/list-entry/1113027) 和 [售前建筑册第 6–9 页](https://dashflowcre.com/wp-content/uploads/2023/06/Dr.-Williamss-Library-and-The-Henry-Building-London.pdf#page=6) 支持 14–15 号红砖塔柱、五层以上立面分带、中央高厅、带转角的彩色铅窗、壁纸吊灯和环廊。原册图示不按比例。上层回廊和讲堂呈现历史使用情景，当前房屋状态和开放情况需向校方核实。
* SOAS 的 [前展厅图纸](https://www.soas.ac.uk/sites/default/files/2022-12/GroundPlan2022_0.pdf)、[到访说明](https://www.soas.ac.uk/gallery-accessibility)、[展馆照片](https://www.soas.ac.uk/research/library/soas-gallery)、[屋顶花园](https://www.soas.ac.uk/research/library/soas-gallery/japanese-roof-garden) 和 [Philips Building 档案](https://www.soas.ac.uk/about/blogs/complex-concrete-twists-and-turns-philips-building) 用于比例与材质判断。前厅 A 墙长约 4 米、B 墙约 2.94 米、高 2.44 米。花园采用 OSM 161196172 的轮廓，第一层标高由阶数和屋顶剖面估计。资料图片没有贴入模型。

## 测试

在 `20_London` 执行 `../../.venv/bin/python -B tests/squares_qa.py all dry --dry` 可检查注册。局部审校例如 `../../.venv/bin/python -B tests/squares_qa.py hall h3 --audit --views 680,682 --width 534 --spp 5`。分区参数为 north、south、church、ucl、hall、gallery。8 GB 机器应一次只运行一个区。附加 `--park` 会调用总装的花坛替换函数。

六个分区的局部报告为 `tests/squares_{n3,r4,k2,u3,h3,g2}.json`。18 条路线总计约 1,787.77 米，按项目相机插值检查 34,893 帧，已纠正花坛、树干、门扇开合、楼板洞口及扶手碰撞。检测包括头部、胸部、膝部、眼点连线及向下地板距离。临时地坪和树干仅供局部测试。城市总装报告优先，不能由场景推定建筑无障碍合规或现实通行权限。

最有用的补充现场资料是 50–51 号门厅、楼梯与 105 号之间的连续转角照片，14–15 号修缮后的公开楼层图，以及 SOAS 上层展厅到达屋顶的连续视角。建议获得许可后只拍空间与构件，跳过人员面部、通行信息及可识别文件。
