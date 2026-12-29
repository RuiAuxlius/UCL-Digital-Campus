#!/usr/bin/env python3
"""Regenerate research/Access.md and research/access.json from matching camera and walk logs.

No dependencies, no .blend, no network. From 20_London use
    python3 -B tools/access_index.py logs/UCL_011.json --dry-run
    python3 -B tools/access_index.py logs/UCL_011.json
    python3 -B tools/access_index.py --check
--strict also refuses pending, unaudited and flagged paths. --check compares both files.
Positions are local metres. Names, never previous route IDs or order, identify each walk.
"""
import argparse
import ast
from collections import Counter, defaultdict
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile

BASE = Path(__file__).resolve().parents[1]
DOCS = BASE / "research"
LEGACY = BASE.parent / "04_Scripts" / "cameras.py"
DOORS = DOCS / "cornice_check.json"
MAIN, EAST = "Bloomsbury", "UCL East"
STATES = dict(W="室外步行", E="外观", M="多层局部", I="局部室内", V="远景", H="历史室内")
EVIDENCE = dict(A="校方或测量资料", B="多源比对", C="按比例或用途推算", D="位置占位")
# Two genuinely different static cameras in the older registry share one title.
OCTAGON = {"44": (4.787, 15.831, 2.308), "700": (0, 10.663, 2.321)}
PORTALS = {"north-cloister": ("北回廊", "PN", "P1864", "P1857", "P1879"),
           "south-cloister": ("南回廊", "PS", "P1878", "P1858")}
# Additional static studies are included only when their exact titles occur in the build.
# No partial camera numbers are published in their place.
STUDIES = {
    "quad": ("The west court · From above the north lawn", "The west court · The court in April"),
    "gates": ("The west court · A sightline to Gower Street",),
    "bicentennial": ("The west court · The fan of setts", "The west court · Next to the stone"),
    "garden-furniture": ("Lawn wall • the two banks", "Reed sleeves • alternate units",
                         "Passing the flower beds", "Opal light"),
    "slade": ("A path to the Slade",),
    "steps": ("Under the north stair", "From the south parapet", "The west court · From the landing"),
    "portico": ("Raking cornice", "Frieze and parapet", "April · afternoon at the Portico"),
}
# Suggested sequence of independent walk clips. Join metrics always come from the
# latest log, never from rounded camera coordinates or nominal walking speeds.
TOURS = [
    (MAIN, "剧院外沿 Gordon Street 经考古学院到 IOE 与 Newsam", "118 107 108 104"),
    (MAIN, "学生中心门外至考古学院五层图书馆", "107 103"),
    (MAIN, "由 Student Centre 穿过日本花园进入 Garden Room", "99 106 97"),
    (MAIN, "Physics 经 Gower Court 转到 25 Gordon Street 数学系四层", "1092 1023"),
    (MAIN, "Physics 从 E 层进入 E28 的前排", "1093 1058"),
    (MAIN, "数学系四层到五层 500 讲堂", "1024 1025"),
    (MAIN, "数学系七层至屋檐下的八层教学空间", "1078 1090"),
    (MAIN, "从 Cruciform 街面到 Grant Museum 的 Micrarium", "117 112 113"),
    (MAIN, "由 Gordon Square 和 Woburn Square 至 Russell Square", "1141 1143 1154 1158"),
    (MAIN, "从 Student Centre 经两座花园和博物馆至 Great Russell Street", "107 1141 1143 1154 1157 1002 1003"),
    (EAST, "从河岸进入 Marshgate 再经桥去 One Pool Street 中庭", "133 135"),
    (EAST, "One Pool Street 从中庭到一层放映厅", "117 121"),
    (EAST, "One Pool Street 由中庭向上经平台花园到典型层厨房", "117 119 120 127 130 132"),
]
# The catalogue is part of this tool. Numbers to the left of names in KEYS are
# permanent cross-references, not instructions to select those IDs in newer builds.
# Rows: key, display name, access, selected cameras, walks (~ = nearby), citation,
# reachable space, evidence code + fact, limitations, optional field view.
# P keys may be absent only from the historical split build without cornice.
ROWS = """\
@A 从 Gower Street 走入主庭院
gower|Gower Street|W|121 130 260|116 117 1214|CORE:6|主门外的人行道连接 Cruciform 和大学街|B校门对街位置与车行方向|远端坡度、车流和店铺轮换|街对面正看主门及两端路缘
gates|Main Entrance · Entrance Gates|W|1 980 984|116 1214|gateway:0|沿门下通道穿过铁门进 Main Quad|B三跨门架、铁艺和门楣比例|五金剖面及磨损|内外两面各取一张垂直正视
front-lodge|Front Lodge · 门房|E|122 983 985 1776|~116|gateway:10|从门廊经过两座门房，右手为 Front Lodge|A入口右侧的公共服务用途|外观可辨，门内陈设仅示意，未提供进入路线|从庭院取两侧檐口和门廊接头
quad|Main Quadrangle · Main Quad|W|2 3 297 298|116 1214|Axis:0|由大门沿轴线至主台阶，也可绕两侧草坪|B石扇形铺地、纪念石和主楼轴线|绿化季相、临时设施和局部高差|从主门、草坪边和主阶反打同一位置
bicentennial|Main Quad 二百周年纪念石与铺地|W|786 787 788 789|116 1214|grove:15|主轴线看地面圆石及扇形石条|B纪念石、环纹与草坪分界|单条石材磨损、排水和铺地转弯半径推定|站在草坪边把年号、地砖和台阶同框
garden-furniture|Main Quad 草坪、树木与公共设施|W|8 23 770|~116|Axis:7|沿树池与坐凳外侧自由行走|B铺装分界、树群与休息区方向|树冠、枝杈、灯杆和座椅为特定时期近似|拍树池、坐凳与铺装交接
wilkins|Wilkins Building|M|293 40 44|116 92 94|cornice:0|上层经门廊入 Flaxman，地面层经回廊到 Octagon|B门廊、两侧各十一开间与内庭次序|楼板标高和不对外房间未全面复原|同焦距拍正面及两侧转角
steps|Main Steps 主台阶|W|299 731 730 792 5|116|Axis:7|由主庭院登返折台阶，顶部回望 Gower Street|B返折平台、栏杆、刻字与踏步分组|逐级高度及背面接缝|两侧水平拍完整梯段和平台
portico|UCL Portico 古典柱廊|W|4 6 296 794|116 92|Order:0|从顶层平台沿柱间至木门|B十柱立面、凹槽和科林斯柱头|叶纹、收分及背部石作|同一柱脚、柱头与檐下的仰角
dome|Main Dome 主穹顶|E|17 986 992 P1877|~1031|gateway:2|外看铅包穹面、鼓座与顶部采光亭，内景另见 Flaxman|B穹顶轮廓及立缝分区|屋面不能登临，壳内构造及精确分片推定|从庭院两侧同距离拍轮廓
screens|Wilkins 正立面两侧窗列|E|290 782 780 P1861 P1865|~116|cornice:8|庭院面向主楼，两侧下层门户另列|B老照片、完工图与地表高程共同校核|隐蔽窗背浅景，铜板及浮雕未逐件测量|正对每侧连续三开间，再拍窗台侧面
slade|North Wing · Slade School of Fine Art|M|16 147 234|308 309|north:22|主庭院左侧弧形入口至工作室和夹层|B弧厅、铁构架和工作室尺度|开放日展陈拟设，非全院教学楼|由草坪外侧拍弧厅和低翼接合
south|South Wing 南翼|M|18 726 1720|1057 1115 350|gallery:35|主庭院看南面，分别由南连接楼或南庭院入展室、研究生区及咖啡馆|B外形、房间用途和相邻关系|各段分开导览，未贯通所有楼层|从两侧庭院对拍弧厅与转角
@B Wilkins 内部、Main Library 与后庭
flaxman|Flaxman Gallery|I|695 41 699|92 1031|gallery:4|门廊后进入上层环形展厅，隔玻璃俯看 Octagon|B圆厅、采光孔及环形座椅|石膏群像、铭文和穹顶浮饰简化|对准门轴取地面圆孔和穹顶同框
octagon|Octagon Gallery|I|700 44 702|93 96|gallery:5|由南北回廊进地面层展厅，仰望上层玻璃地面|B上下两层关系和展厅开口|展柜内容示意，台基北侧单门关闭|由两条廊各拍一次展厅入口
north-cloister|North Cloisters 北回廊|I|47 704 P1857 P1864 P1879|93 1048 PN|gallery:19|由北端门穿过展览段到 Octagon，新增中门另见上表|B扇窗、壁灯及回廊去向|中门内坡和展板位置推定|若许可，从中门拍门槛和进廊地面
south-cloister|South Cloisters 南回廊|I|49 815 P1858 P1878|96 1049 PS|gallery:20|由南端门到展览段、Octagon 和花园方向，新增中门另见上表|B拱窗及花园出口|中门过渡与北侧类型相近，坡度推定|从主庭院拍桥头到门楣完整高度
cloister-rooms|Cloisters 活动室|I|707 708 709 710|1050 1051 1052 1053|gallery:21|北侧 Yellow、Haldane 与南侧 Rajani、Blue 分别有入口|A房间名称与用途|活动隔断、灯位和桌椅编排|空场时拍入口和对面窗列
main-library|Main Library 主图书馆|M|48 716 718 42|94 1032 1033 1035|gallery:6|会员入口、还书区、History 楼梯及穹顶后桥|B楼层联系、读者服务与主要动线|未复原全部书库、职员区或借阅功能|上层桥两头各拍一次转折及楼梯
donaldson|Donaldson Reading Room|I|690 42 43|92 1030|gallery:2|Flaxman 后方到法律阅览大厅及书架区|B时钟端墙、横列书桌和边廊|书桌数量、藏书排列和灯具尺度|许可空场时沿中线正对时钟
stacks|Main Library 学科阅览区|M|719 801 802 723|1034 1036 1037 1038 1044|gallery:7|Literature、English 木梯、Philosophy、Art、History 与电脑区|A学科分区和楼层指引|分室大小、索书号及设备位置推算|走廊转角拍梁柱、色带和开间
ancient|Main Library 历史、语言及短借区|I|720 803 804|1039 1040 1041 1042 1043|gallery:8|书库通往 Ancient History、Hebrew、American History 及短借区|A馆藏方向和房间类型|书架密度、单册图书和边界未核|空场时拍门框到第一排书架
scandinavian|Scandinavian Library 与 German 书廊|M|724 808 810 P1874|1045 1046|gallery:11|北端双高阅览厅经木梯上书廊|B高窗、书廊和采光亭|栏杆分段、上层净高与藏书拟设|楼梯下方仰拍木廊和高窗
gustave|Gustave Tuck Lecture Theatre|I|811 725 813 P1859|1047|gallery:12|从 History 廊抵达南端讲堂，可走入弧形阶梯席|B入口踏步、橡木座席及顶灯|座数、讲台角度及机械结构推定|许可空场由后门拍整条弧形走道
jbr|Jeremy Bentham Room|I|821 45 714|95 119 1056 1124|gallery:34|从 Octagon 经北廊入门厅、主厅与露台方向|B窗侧、入口和可变活动用途|舞台、排椅及活动布置随场次变化|从露台方向拍窗列，再对门厅反打
whistler|Whistler Room|I|822|1055|gallery:34|Jeremy Bentham Room 临近的小室段|C房间相邻关系与装饰题材|面板、家具和通道宽度推定|拍公开门洞与顶线转折
japanese|Japanese Garden · Japanese Peace Garden|W|1660 1665 1680|106 1194 1195 1196|PeaceGarden:16|南回廊、Student Centre 与 Garden Room 间的步道和纪念碑|B庭院形状、花床及日本纪念物|植被生长期、局部地形和枝形推算|三处合法出入口向同一纪念碑取景
garden-room|Garden Room · Bernard Katz|I|46 712 1675|97 1054 1195|gallery:31|由日本花园进门厅与室内演奏空间|B房间功能及窗向花园|钢琴、排椅和内部出入口形状推定|从花园拍门窗同框，空场再反拍
art|UCL Art Museum · Prints & Drawings Room|I|726 727 728|1057|gallery:35|从南连接楼到 South Wing G17 展柜和阅图桌|A改造后阅图空间的用途|未复原全部馆藏或旧回廊展馆|只拍许可的门厅与顶棚，避免馆藏特写
terrace|Wilkins Terrace|W|1611 1615 1620|1121 1122 1123 1124|food:1|北廊、Jeremy Bentham Room 和剧院侧通道之间的上下平台|B上下庭院、连廊与下沉餐厅|Gordon Street 高程接缝简化|从上层朝楼梯和低庭拍一张全景
graduate|Graduate Hub|I|1724 1728 1735|1115 1116 1117 1118 1119 1120|graduate:1|南连接楼或 Print Room Café 进入学习区、研讨室和茶水台|A用途与设施种类|小房间比例及工位密度推算|空场拍走廊与学习室的门洞关系
@C 数学、物理与自然科学
maths|Mathematics · 25 Gordon Street|M|1493 1440 539|1023 1024 1029|maps_faculty:19|由学生会同址入口沿楼梯上四层，再至五、六层|A数学系在四至八层，610 设接待点|共用楼梯尺度、套间边界与历史楼板过渡推算|由街对面拍入口、窗轴和屋顶老虎窗
maths-four|Maths 四层与研讨空间|I|1445 1449 1450|1079 1080 1081 1082|maps_faculty:20|四层门厅连公共桌、教学模型和研讨段|B公共学习及研讨功能|办公位为类型示例，未复原个人工位|只取开放公共区的顶棚与窗列
maths-lectures|Maths 500、505 阶梯讲堂|I|1456 1460 1461|1025 1026|maps_faculty:8|由五层走廊分别进两间讲堂|B教室照片、座席图录与教室表|座距为样本参考，排布和讲坛细节推定|经允许在空场从端部拍侧走道及排距
maths-library|Maths 502、503 公共间与自习室|I|1465 1467 535|1083 1084 1027 1028|maps_faculty:22|五层公共桌、自习书架和电脑区|A用途与房号|屏幕、信件及教具均为示意|拍空房内窗台、灯槽和书柜侧板
maths-upper|Maths 606、610、706、707 与顶层|M|1473 1475 1480 1487|1086 1077 1087 1089 1088 1078 1090 1091|maps_faculty:19|六层向上经研讨区到屋檐下学习位|B教学层分布和阶梯量级|套间相邻关系、阁楼内装及几何模型推算|由街边远看屋顶折线，无需进入办公室
gower-court|Gower Court · Physics 院落|W|139 1400 1410|304 1092|north:13|Gower Place 连 Physics、E28 及 25 Gordon Street|B院口、架空通道与蓝色门组|临时停车和外部机电简化|从院口拍门组和通廊在同一画面的位置
physics|Physics Building · Physics & Astronomy|M|1401 1413 1417 1427|303 305 1064|maps_faculty:3|由北回廊或 Gower Court 到 E 层，逐层上行至 A 层|B建筑入口、字母楼层和教学用途|仅开放教学动线，科研与后场未复制|从开放入口外拍立面和入口层高差
physics-e|Physics E 层学习区|I|140 1415 1435|306 1074 1075 1076|maps_faculty:3|E 层展廊连 E3、E7、E15 方向与公共接待|B主要走廊与研讨空间用途|房间长度及案台顺序推定|仅拍获准公共走廊的地面与柱列
physics-labs|Physics D、C、B 教学层|M|1418 1420 1423|307 1061 1062 1063 1068 1070|maps_faculty:15|经楼梯到展柜和不同年级的教学实验场景|A课程类型与公开展示史|设备外形为教学示意，未建操作系统或真实科研布局|仅拍面向公众的展柜外框与走廊顶灯
physics-a|Physics A1/3 与 A13|I|1429 1431 1433|1066 1065 1067|maps_faculty:10|A 层分别入木质阶梯教室与公共间|B讲堂排布及公共间的用途|两处不同房间，课桌、茶水台尺度推定|空场获准后从最后一排向窗侧取景
massey|Harrie Massey Lecture Theatre · E28|I|1402 1404 1409|1093 1058 1060 1059|maps_faculty:7|由 E 廊到蓝门、讲堂中门、弧形排席与前台|B座席记录、论文和踏步走向|教具及演示陈设为原创近似|获准空场时侧拍倾斜排席和前区
klb|Kathleen Lonsdale Building|M|131 134 136 1765|300 1101 1106|north:9|从 Gower Place 大门或 Physics 连桥入厅至双跑梯|B街侧门廊、楼梯和建筑轮廓|廊桥坡度与陈列布局推定|从街对面取门廊与两侧窗轴
earth|KLB · Rock Room、Natural Sciences 与 126|M|1829 1835 1841|1108 1110 1107 1112|maps_earth:8|G01 地质陈列、G25 公共间及上层教学空间|A房号、楼层与公开教学用途|岩样及展柜布局推定，模型中进入 Rock Room 并不表示现实开放|只拍公开街面的一层窗带，无需进入 Rock Room
physics-collection|Physics · 展柜与教学实验场景|I|235 1418 1420 1423|1072 1073 1069 1071|maps_faculty:18|D 层展廊、教学台与 C、B 两层的侧过道|B教学收藏和不同年级课程|仪器与陈列顺序为示意|仅拍获准公开展览的展柜轮廓
earth-west|KLB · Earth Sciences 西翼|I|137 138 236|301 302|maps_earth:10|由门厅通学习角、矿物柜及典型课堂|C西翼空间与展柜按用途补全|不等同于 G01 或 G25，教室位置未经测量|只在街外拍西翼窗格与檐口
earth-class|KLB · 126 Teaching Laboratory 1|I|1840 1843 1844 1848|1107 1112 1113 1114|maps_earth:12|由一层横廊经六级踏步到讲台和侧道|B侧廊、门阶与讲堂类型|教学桌与走道长度推估，机械升降机仅外表|无需进入教学区，从临街一侧取高窗间距
earth-common|KLB · G01 与 G25|I|1827 1832 1835|1108 1109 1110 1111|maps_earth:8|地面层两间地学空间分别通向展柜讨论桌和 Natural Sciences 窗边|A房间号与用途|相邻关系和柜体数量推测，Rock Room 仅限虚拟参观|仅从街面看窗台及柱距
housman|Housman Room · ASCR|M|1767 1768 1773 1774|1102 1103 1104 1105|maps_earth:6|北连接楼和有顶通道分别到休息厅及餐饮区|B旧厅与上层餐饮空间关系、八角桌|室内许可受现实限制，服务区未建|仅由公共庭院拍凸窗和高低两段檐口
@D 图书馆与大型学习设施
student-centre|Student Centre|M|900 52 917 915|99 100 1159 1165|Learn:7|Gordon Street 进挑空门厅，经阅读台阶上行，另一侧通花园|B剖面、门厅和露台关系|选取部分 B2 至四层，未复制每间预约室|从入口及花园各拍一次大台阶全高
bentham-case|Jeremy Bentham Auto-Icon|I|901 50|~99|Learn:3|Student Centre 地面层门厅独立展柜，和 Jeremy Bentham Room 分处两座楼|A展柜已迁至 Student Centre|人物、座椅和衣饰为示意，柜位有推定|只拍获准的空旷门厅和展柜外框
student-study|Student Centre 学习区|M|910 911 907 908 916 909|98 1166 1161 1162 1163 1164|Learn:6|地下一层、二层小组及电脑学习室、三层静读空间|A学习室编号与预约类型|座位数和相互间距近似|空场取桌面相对窗台的高度
student-support|Student Centre · 公共服务及静思区|M|906 910 912|1160 98|Learn:5|G 层转往一层公共服务或 B2 静思间|A服务楼层及安静空间功能|办公室、会谈及个人资料未重现|仅从室外拍入口至楼梯关系
science|Science Library · DMS Watson|M|921 56 923 925 930|101 102 1167 1168 1171|Learn:14|Malet Place 入口通咨询台、上层学习廊和数学书架|B正式馆图、学科位置与夹层楼梯|馆藏顺序及侧厅深度推估|从门厅看楼梯和夹层，侧拍典型书架
science-grid|Research Grid 与学科阅览室|M|939 933 932 929|1174 1172 1173 1169 1170|Learn:16|研究生区、医学及理化阅览区和四层研究空间|B分区、隔间和屋架|电脑数量和书库边缘未逐项复原|许可空场拍顶梁、吊灯和隔板收口
cruciform|Cruciform Building|M|70 859 865 866 872|1197 1198 1199 1200 1201|cruciform:1|Gower Street 侧入口至砖廊、折返梯与 101、102、201 等房间|B红砖外形、旧病房窗列与楼梯|未恢复全部分支和上层房间|由校门对面取塔楼与两个斜翼，再侧拍门阶
cruciform-hub|Cruciform Hub 与 B304、B404|I|73 875 880 890|90 91 1205 1202 1203 1204|cruciform:3|学习中心接阅读室、玻璃讨论室与两间讲堂|B学习场地和讲堂分布|部分房间与前厅连接为推算|空场取阅读区、门框和入座台阶
hub-reading|Cruciform · 旧病房学习廊|I|73 890|1206 1207 91|cruciform:3|中央廊进入阅读室、玻璃讨论间和静读区|B典型阅读与小组空间|隔间数量、桌面与吊顶位置推估|空场获准时斜拍玻璃隔墙和外窗
archaeology|Institute of Archaeology|M|940 943 946 950|1175 1177 103 1176|Learn:20|Gordon Square 门厅至 Leventis Gallery、G6、209 及五层图书馆|B入口、展厅用途及讲堂照片|陈列架、器物和教学层平面局部补全|由广场拍入口雨棚及上方窗格
arch-library|Archaeology Library 考古图书馆|I|952 956 954 957|103 1178 1179 1180 1181|Learn:29|五层入口、主书架、505、506 与 Kenyon Study Room|B平面图和阅览室照片|书架数量、窗侧桌距与安静室门向待校|门外回望楼梯转角，空场拍阅览窗列
ioe|IOE · Institute of Education|M|64 65 965 68|104 1184 1193|Learn:32|20 Bedford Way 由 Level 3 入厅，Thornhaugh 一侧抬升至 Level 4|B双入口层差、混凝土体量和大厅|支翼、未建教室及室外绝对坡度推定|从两条街拍同一组平台和楼梯
newsam|IOE · Newsam Library|M|972 973 975 978|105 1188 1189 1190 1191 1192|IOE_Archaeology:7|Level 4 入馆，连接开放楼梯、学习舱、儿童图书及期刊区|B平面、开架区与顶部采光|夹层踏步和具体架位近似|空场由楼梯平台向天窗及书架取景
bartlett|Bartlett · 22 Gordon Street|M|151 152 153 155|321 322 323|bartlett_sources:1|从街门经展厅与公共梯上行到设计工作室|B中庭、折板梯和沿街开间|作品、教学摆设及部分楼层推算|入口外对拍挑空和沿街钢窗
bartlett-library|Central House · Bartlett Library|I|166 167 168|328 329|bartlett_sources:15|Upper Woburn Place 入馆，通阅览桌与期刊区|B馆内导览与临街入口|其他楼层未做|许可空场从中间过道看后窗
ssees|SSEES Library · 16 Taviton Street|M|159 164 162|324 325 326|bartlett_sources:7|入口、采光井、楼梯与地下一层阅读区|B波状砖墙、采光井及馆藏用途|外围办公室和其余楼层局部简化|从对街拍门洞进深与波状墙
queen|Queen Square Library and Archives|M|610 613 615 618|1134 1135|Queen:12|由 23 Queen Square 入口上至一层图书与档案阅览区|A馆址与阅览功能|档案、办公室和医疗空间未复原|广场公开一侧拍窗框及台阶
ich|Child Health Library|M|600 603 605 606|1132 1133|Queen:7|Guilford Street 入口通二层图书馆、隔间与电脑区|A图书馆与学校位置|只做学习区，未建医疗区|只拍街边屋面和立面，不拍出入人员
pharmacy|School of Pharmacy Library|M|625 630 635|1139 1140|Queen:24|由 Brunswick Square 经大厅与楼梯到一层馆藏区|B馆内陈列、书架与楼梯|仅主要动线，未做科研区|广场对面拍门厅及一层窗带
@E 学生会、剧院及餐饮
union|Students’ Union UCL · 25 Gordon Street|M|501 503 1493|312 313 314|Union:2|学生会正门通 The Hanger、咖啡馆及三层活动场地|A楼层与现有功能|店内商品、陈列及局部隔断设计性补全|从人行道拍门头及沿街窗列
union-service|Advice Service · Social Impact|M|1741 1748 1754 1757|1094 1095 1096 1097 1098 1099 1100|maps_union:7|一层等候接待和二层志愿服务公共区|A公开楼层与服务类型|会议间关门，无个案资料或真实办公室，未重现旧 D103|仅在街对面拍建筑转角，无需内部照片
lewis|Lewis’s · 134–136 Gower Street|M|510 511 513|319 320|Union:5|Gower Street 入内至地面餐饮区和地下酒吧|B街角位置及公共用途|较高楼层和地面通道长度未逐一复原|由对街看店面、转角和檐口
huntley|The Huntley|M|1501 1502 515 1508|319 315 316 317|Union:7|Lewis’s 内至木吧台、卡座，再上楼看沙发、壁炉及侧室|B学生会照片中可见的吧台与陈设|壁炉楼层、侧室关系及内楼梯为推演|只取允许公开拍摄的空场墙裙、壁炉与开间
phineas|Phineas|I|1515 508 1516|314 311|Union:4|由 25 Gordon Street 上三楼至主吧、演出台及娱乐区|B楼层、舞台、体育活动区|隔断、球桌数量与舞台布置为示意|空场获准后沿吧台方向拍转角与舞台
mullys|Richard Mully’s Basement Bar|I|516 517 519|320|Union:8|由 Lewis’s 下楼至地下演出台及发光吧台|A地下室场地及用途|舞台和软座尺度估计|只在允许时拍空场吊顶和墙面收口
theatre|Bloomsbury Theatre|M|1302 1303 79 1320 2080 2084 2089|114 115 1213 1215|westend:3|Gordon Street 雨棚下入前厅，经主层、楼座或台阶至舞台，也可从右侧楼梯下到乐池|B公开平面图、技术规格、剧场导览和照片|乐池高度、楼梯细部和乐手席位置为推定|外拍入口雨棚与灯牌，剧场内仅按许可空场取景
studio|Bloomsbury Studio|I|1340 1342 1343|1209|westend:10|从街道到小剧场前厅与黑匣子空间|A场馆功能及主入口|座席、灯具和布景可随演出改变|仅取允许的空场侧墙和座席高度
gym|TeamUCL Gym · Bloomsbury Fitness|I|560 562 563|1130 1131|Gym:0|由剧院入口上至三层接待、力量及有氧区|A楼层和器械类别|未做更衣室，器械为场景道具|仅拍公开街面及窗带
terrace-link|Bloomsbury · Wilkins Terrace Link|W|1385 1390 1396|1211 1212 1210|westend:14|从剧院侧梯或咖啡区到 Wilkins Terrace 通道|B通行方向及抬升关系|北侧坡度、梯段长度及店内接缝估计|从公共通道两端各看一侧
refectory|Wilkins Lower Refectory 主食堂|I|1600 1609 1610|1125 1127 1128 1126|food:0|北廊或花园经露台下行到供餐台和共享长桌|B建筑师剖面、项目摄影及标高|后厨、排队、餐品和营业配置为示意|在空场从上层拍低庭与餐厅玻璃立面
lower-garden|Wilkins · 花园桥下采光庭|W|1617 1618 1612|1129|food:1|沿主食堂外的低庭走到日式花园桥下|B花园下方的下沉庭院|桥底净空与挡墙轮廓推估|从已开放的花园步道看桥栏及下层窗面
south-cafe|Main Quad · South Café|W|24 772 790|~116|Axis:0|主庭院小亭及户外座席，靠近南草坪|B亭体及户外休息功能|未建完整室内店面，主轴线仅经过附近|由草坪外侧拍小亭与坐凳关系
gordons|Gordon’s Café|I|504 1523 1524|313 310|Union:1|25 Gordon Street 地面层至餐台、冷柜及外带岛|B橙色框架、柜面与货架|食物、价牌和摆设为示意|空场侧拍餐柜转角和吊轨
george-farha|George Farha Café|I|512 513|318|Union:6|Lewis’s 内至热食柜与外带区|A场地用途和楼层|餐具、柜台长度与排队空间推定|沿街看店面和橱窗分隔
print-room|Print Room Café|I|581 582 598|350 1116|medical:12|South Quad 进玻璃门厅和咖啡吧，另有至 Graduate Hub 的连接|B翻新后入口与吧台照片|服务后场、家具和植物局部拟设|从 South Quad 取玻璃厅与砖墙同框
bloomsbury-cafe|Bloomsbury Café|I|1331 1333 1334|1212 1208|westend:1|剧院沿街咖啡馆，穿过餐吧可到 Terrace Link|B窗边座席和侧入口|店内分区及餐具拟设|沿外窗取高差和桌面标高
sc-cafe|Student Centre Café|I|53 913|~100|Learn:8|三层花园侧饮品台和休息位|A楼层与使用功能|上行路线走中庭，柜台细节示意|由公开花园看咖啡区窗带
engineering-cafe|Engineering Café|I|202 201|335 334|eng_sources:12|工程楼入口内的共享桌和餐饮区|C与接待和楼梯的关系|桌数、柜后范围估计|空场拍桌凳与楼梯相对位置
ioe-cafe|IOE Café|I|960 962|1182|Learn:34|Bedford Way 主入口右手的咖啡柜台与窗边长椅|B浅木斜柜、陈列及窗侧座席|柜长、桌数和餐品示意|窗外拍台面与入口朝向
ioe-concourse|Canteen on the Concourse|W|963 964 965|1183 1184|Learn:35|Thornhaugh Street 抬升步道至三个餐屋和 Level 4 入口|A室外餐屋数量与布局|摊位内部及供应内容未还原|同框拍餐屋全列和广场台阶
institute-bar|The Institute Bar|I|967 969 970|1185 1186 1187|Learn:39|Thornhaugh 一侧另上露台，由双门进入吧台及台球区|B所在楼层和露台入口|座椅和侧厅尺寸推算|只拍许可开放的空露台与入口
research-grid-tea|Science Library · Research Grid 茶水点|I|936 935|~1174|Learn:16|四层研究生区的茶水台和休息位|B茶水点与四层学习用途|非独立食堂，柜体和小电器拟设|许可空场取柜台与屋架同框
graduate-tea|Graduate Hub 公共厨房|I|1731 1732|1119|graduate:1|从南翼研究生学习区至饮水与加热区|A茶水设施及公共功能|柜位与设备尺寸为推定，未做真实使用功能|许可空场取上柜和吊顶接缝
maths-tea|Maths 606 茶歇间|I|1468 1469|1085|maps_faculty:23|六楼教职员茶歇与学术交流空间|A公开学术活动中的茶歇房号|布置推定，不代表学生餐厅或对外开放空间|不需入内，只拍街对面的楼层窗轴
museum-food|British Museum · Court Restaurant|I|442 441|1000 1001|Museum:0|大中庭两侧经楼梯至餐厅和北桥|B上部餐厅与阅览室外圆相邻|校外场所，菜单及后台未建|仅拍公开楼梯平台与弯墙衔接
ramsay-food|Ramsay Hall Refectory|I|747 748|372|ramsay:6|从 London Block 下行到宿舍餐厅|B餐厅位置与供餐场景|后勤路线及餐品未建|无需进入宿舍，街上取窗台高差
dillons|Dillons Coffee · Waterstones|I|180 177|330 331|gower:4|书店入口经过书架至咖啡区|B书店转角与地面层用途|校外场所，铺位和餐品示意|从两条街看转角及橱窗
tropea|Caffè Tropea · Russell Square|I|654 655|1144|Squares:6|从园内对角步道到遮篷下及窗边座席|B公园中的咖啡亭位置和外观|校外店铺，后勤空间未建|取遮篷和园路交接
@F 教学楼、院落、医学与工程
chadwick|Chadwick Building|M|540 541 546 547|1005 1006 1007 1008 1009 1010 1011|teaching:6|从主庭院或 Gower Street 到学生服务、地面教室、一层 102 及二层学习区|B教室表、入口和楼层|有限教室与梯段，未逐室恢复全楼|从人行道拍外门、台阶和栏杆
pearson|North-West Wing · 原 Pearson Building|M|548 550 553 555|1012 1013 1014 1018 1020|teaching:11|由庭院斜坡或 Gower Street 入 G22、Geography 及上层教学区|A正式更名及教学空间用途|历史名称用于检索，装饰位置及楼梯拟合|由庭院拍斜坡、窗列及入口退台
geography|Geography · Drawing Office|I|551 552 554|1015 1016 1017 1019|teaching:17|系部入口、G26、绘图室和公共间|B教室类型与绘图教学空间|地图、模型和设备布局示意|许可空场拍窗间距与工作台比例
darwin|Darwin Building|M|217 410 411 413|340 341|eng_sources:17|由 Malet Place 转入 Darwin Walk 到接待与 B40 阶梯讲堂|B入口方向及讲堂照片|临 Gower Street 的旧门未作通道，其他楼层未建|从公开步道看入口及旧门朝向
anatomy|Anatomy Building|I|215 216 415|339|eng_sources:3|由 Gower Street 进入橡木门厅|B门套、石雕及入口木作|限门厅，未复原其他教学及科研区|仅在街面对准门套和台阶
roberts|Roberts Building · Engineering Front Building|M|200 201 204 206|334 336|eng_sources:11|经 Malet Place 一侧到接待、共享楼梯及 Roberts 106|B玻璃前楼、红砖旧楼与楼梯连接|未复制整栋工程系或设备房|从 Torrington Place 拍遮阳板及楼道退距
making|Malet Place Engineering · Institute of Making|I|210 211 212 214|338 337|eng_sources:15|沿 Malet Place 入材料陈列及工作台区|B入口、样品架和典型空间关系|器物为陈设，后勤及其他楼层未做|只拍公开外墙和获准的陈列架轮廓
malet-place|Malet Place|W|26 572 591|343 342 109|eng_sources:11|从南庭院拱道至图书馆、工程楼与博物馆|B步行通道及沿线建筑次序|各入口高差和临时设施近似|从拱口沿整条巷道取景
petrie|Petrie Museum|I|33 34 35|110 111|Petrie:0|Malet Place 进入陶器、铭文及长展柜区|B展柜、入口和陈列类型|器物均为模型示意，未逐件复原馆藏|仅取许可的室外入口和展厅通道
rockefeller|Rockefeller Building · Grant Museum|I|416 37 38 39|112 113|Grant:2|从 University Street 转入 Grant 展厅，经过展柜与 Micrarium|B馆址、入口和外立面|Gower Street 历史门关闭，其他院系楼层及馆藏细部未做|拍大学街入口至外墙转角
south-quad|South Quadrangle · South Quad|W|570 571 580|343 349 356|medical:10|拱道连 Malet Place，院内可去临时 Learning Hub 和 Huxley Court|B庭院边界和临时教学用途|临时建筑会变动，未覆盖所有周边通道|从拱下取院内高低建筑及铺装
medical|Medical Sciences Building|M|574 575 577 579|344 345 346 347 348|medical:3|South Quad 经双跑梯到门厅、G46 及 A V Hill 讲堂|B楼梯、入口和典型教学空间|非公开教学与研究空间省略|从广场侧面拍楼梯及砖石转折
foster|Foster Court|M|585 586 589|351 352 353|medical:15|由 Malet Place 或 South Gate 到时钟、中庭和 114|B钟面位置、院落与教室形式|侧翼进深和连通层简化|从公共拱口看钟和楼梯窗
huxley|Andrew Huxley Building|I|556 557 559|1021 1022|teaching:23|Huxley Court 入接待与访客门厅|B多个朝向不同的入口|上部办公、科研及高架廊未开放|只取室外砖墙、雨棚和花槽
medawar|Medawar · Henry Morley · MRC|I|592 595 596|354 355 356 357|medical:6|Foster Quad 至 Lankester G01，外部经花园至相邻院落|B讲堂与院落相邻关系|仅讲堂有室内，Henry Morley 和 MRC 仅至院外|从公开花园朝树池和拱廊拍摄
@G Gordon Street 与花园周边的院系
gordon-street|Gordon Street|W|494 496 499|395 396 397 398|endsleigh:19|由 25 号到 Bartlett、化学楼、Gordon House 和 Student Centre|B2026 年更新后的步行区和种植带|固定一组临时摊位与橙色桌椅|从街口向化学楼拍路缘和家具分界
campus-walk|Gordon Street 至 IOE|W|1302 900 940 64|118 107 108|Learn:32|剧院到 Student Centre，继续到考古学院与 20 Bedford Way|B学院与街区相对位置|不同建筑的沿路立面精度有别，过街标线估计|从人行道在三处街口沿街同高拍摄
endsleigh|Endsleigh Gardens 与 Taviton Street|W|156 158 159|327|bartlett_sources:9|从 Bartlett 向北折向 SSEES 街面|B两座楼与街角关系|路沿、树池和设备位置推估|人行道斜看 Bartlett 与街口退界
laws|Bentham House · Faculty of Laws|I|237 241 242 244|383 382 384|endsleigh:3|由 Endsleigh Gardens 经接待到模拟法庭、Student Hub 及研讨间|B街面浮雕、法庭桌列和玻璃顶|内部高差与廊道推演，主梯到平台为止|拍街面至进门后首处转折
economics|Drayton House · Economics|M|246 249 251|386 385 387 388|endsleigh:8|入口通门厅、一层和下层 B19、B18|B门廊、砖墙及教学用途|房间朝向和桌位推算，Friends House 只建外部|由街角拍两楼交接与双门廊
gordon-house|Gordon House · Greek and Latin|M|253 255 257 258|389 390 391|endsleigh:11|沿坡道进入古典学接待、旧议事厅和三层休息室|B正面退台、楼上教学和临时休息功能|议事厅装饰与所在开间推算|斜拍黑栏坡道及后退段层差
chemistry|Christopher Ingold Building · Chemistry|M|482 485 487 489|392 393 394|endsleigh:12|Gordon Street 进入接待、G20 和 XLG1、XLG2|B十二开间、装置与两座讲堂|梯级、排距和座数近似，未做上部研究区|对拍立面与绿色墙面交界
gordon-garden|Gordon Square 花园|W|640 642 645|1141 1142|Squares:1|考古学院门外至园内亭子，另一方向通 Byng Place|B园门、斜路及林缘|树形、花境及座椅间距近似|从考古学院门外拍园门与斜路
gordon-terraces|Gordon Square 周边 UCL 排屋|E|667 668 670|~1142|Squares:21|外看 16–25 号和 36–53 号，含 STS、哲学及艺术史街面|B地址、窗跨及灰泥立面|31–34 号考古学院与 50–51 号另列，其余仅街面|沿同侧人行道连续拍檐口与门窗
americas|Institute of the Americas · 50–51 Gordon Square|M|671 673 675|1149 1150|Squares:19|51 号入厅及 105 研讨室，横向连到 50 号|B入口踏步及两栋横廊|室内柱距与 105 的开间推测|拍两户正面门廊和窗台高度
williams|Dr Williams’s Library · 14–15 Gordon Square|H|679 680 682|1151 1152 1153|Squares:23|按历史状态入讲厅、双层高阅览室及夹层书廊|B售前照片、书廊和外墙塔柱|现状与修缮后用途待核，楼层对应推定|从广场拍现有窗列和入口，无需入内
christ|Christ the King · Byng Place|E|660 664 666|1148|Squares:8|沿外侧步道看礼拜堂、十字翼与塔楼|B屋脊、玫瑰窗与转角塔|仅外观，北面与窗格推测|从人行道取中央塔与两翼同框
woburn|Woburn Square|W|647 648 677|1143 1154|Squares:2|穿过长园和木亭，看乔治时期排屋及 SOAS 方向|B园形、围栏与木亭|住家仅外观，花木分布近似|从园门沿长轴拍亭子与树列
soas|SOAS Gallery|M|685 686 687|1154 1155 1156|Squares:27|由 Thornhaugh Street 入 Foyle Gallery，向上到日式屋顶花园|B展厅公开图与花园形状|邻校场地，地下展厅及大部分教室未做|在准许开放处拍展厅向天井的转角
@H 大学街、托灵顿广场及西侧街区
torrington|Torrington Place|W|176 189 219 465 476|362 365|torrington:2|由 Gower Street 的书店和 Roberts 转角延伸至西侧教学楼、Chenies Mews|B沿街立面次序及校园入口位置|标线、停车与行人设施为示意|拍道路两侧的转角退让及檐高
waterstones|Waterstones Gower Street|I|171 177 179 183|330 331 332|gower:0|经 Gower Street 入书店和 Dillons，穿过书架到 Malet Street|B书店轮廓及两侧入口|校外商业场所，书架、商品和上层未完整复原|两侧各拍一张与街面相接的门廊
mullard|Mullard House · 1–19 Torrington Place|M|465 468 471|358 359 360 363|torrington:7|由入口梯入接待、G09 及下层 B17 讲堂|B绿色石材台基、透空雨棚与讲堂内景|房间方位、门间距离推估，上部办公层未建|从人行道看门前踏步和雨棚相接
tcr|188 Tottenham Court Road|I|474 479 475|361|torrington:8|由临街门洞进入短段前厅|C按上楼办公入口的用途推演接待区|未核实室内构造或上部办公室|只拍沿街立面与相邻橱窗
huntley-st|Huntley Street|W|477 478 526 528|366|torrington:11|从 Gordon Mansions 沿街到 Grant Museum|B转角陶土砖、酒馆与街道走向|校外店铺为外观，店名与家具可能变动|由对街看转角凸窗及相邻砖墙
ogorman|Paul O’Gorman Building · 72 Huntley Street|I|521 522 523|364|torrington:16|从街面至前厅，沿 Chenies Mews 看相邻建筑|C临街入口及砖石分段|院内医疗和科研空间未做|只拍街面上方檐口，避开到访人员
university-st|University Street|W|37 126 418|117 379|ramsay:0|Gower Street 过 Grant Museum，沿西侧到 Maple Street|B街向与路口、博物馆入口相对关系|过街细节与坡度推定，Rayne 等以外景为主|从路口顺街取景，避免拍到医院出入口人员
ramsay|Ramsay Hall 与 Ian Baker House|M|740 745 750 754|370 371 372 373 374 375|ramsay:6|由 Maple Street 至门厅、餐厅、学习卧室和庭院图书室|B楼翼关系、绿网与公共功能|示例房间和通道，未复原住户或所有床位|仅从街边取绿色网面和上层窗格
ramsay-community|Ramsay Hall 公共设施|I|746 754 755 756|371 376 377 378|ramsay:6|由庭院到学习室、电脑区和音乐室|A公共设施类型|各房间相互位置为示意，未重建真实居住安排|无需进入宿舍，只能从公共街面远拍
maple|Maple Street 与 Fitzroy Street|W|760 765 766|380 381|ramsay:9|由 The Court 或 Indian YMCA 经过街区转往 Ramsay Hall|B角楼与沿街轮廓|其余宿舍及商家仅作外观|从人行道取转角和楼顶轮廓
swc|Sainsbury Wellcome Centre|E|220 222 225|367|fitz_sources:6|沿 Howland Street 的五处展窗走到口袋公园|B褶皱玻璃与展窗形式|未进入科研楼，陈列内容示意|从人行道侧拍玻璃波纹与底部收口
astor|Astor College|M|228 229 230|368 369|fitz_sources:10|由 Charlotte Street 至接待、休息室及庭院|B沿街基座和公共区关系|住宿层未逐间制作|只从街边取蓝绿基座和窗格
terraced|Georgian Terraces · Gower Street|E|184 185 187|333|gower:15|沿 Gower Street 外看联排门廊、铁艺阳台与地下采光井|B多组历史名录及当代街景|门色、窗纱和细部锈蚀有推算，未建卧室|正对相邻三至四户取立面比例
@I 花园、博物馆及伦敦远景
queen-garden|Queen Square Gardens|W|619 620 623|1136 1137 1138|Queen:16|由南门沿园路至雕像和西侧门|B雕像所在位置与步道|雕塑外形和周围植物简化|沿园中长轴取雕像与树冠
russell|Russell Square|W|658 651 652 656|1158 1145 1146 1147|Squares:3|沿园路到喷泉、东南门和 Bedford 纪念碑|B园路、喷泉和纪念碑位置|喷泉水流为静态，植被与树冠估计|从两条园路对拍喷泉和地面排水
malet-st|Malet Street|W|81 173 430|1157 1002|Museum:0|Torrington Square 接 Malet Street，转往 Montague Place 的博物馆北门|C街道相对位置与展馆方位|部分路段仅铺面和建筑体量，未做每家商铺|从路口拍街线和邻接立面
museum|British Museum · 大英博物馆|M|449 436 443|1004 1002 399 1000 1003|Museum:3|由北门经 24 厅至 Great Court、圆形阅览室参观段、上层桥与南门|B庭院玻璃网壳、楼梯和阅览室弧形桌|仅主要参观线与展厅片段，非完整藏品或建筑|在允许位置拍中庭楼梯与网壳边界
euston-road|Euston Road|W|193 272 280|~1214|CORE:31|路口外看 Wellcome 与 210 Euston Road 等临街建筑|B沿街玻璃与石材立面|不同年代施工状态混合，车流为布景，未做沿街室内|从人行道拍同一转角的檐口和窗格
euston-square|Euston Square Underground|W|274 275 276|1214|CORE:24|从地铁站 A 口沿 Gower Street 回 Main Quad 与图书馆|B地铁站阶梯、雨棚与街角|仅地表和近街阶梯，不含站台、隧道或列车|只拍街面以上的公开雨棚外形
euston-rail|Euston Station · 国铁总站方向|V|196 272|~1214|CORE:4|可从北部街景辨认 Euston Road 方向|D远景地块作为位置参照|无总站入口、站厅、站台或专属镜头，所列路线从地铁侧出发|在公共街道远拍建筑轮廓即可
skyline|周边街区与伦敦天际线|V|266 268 271|-|CORE:0|用高位镜头看 Bloomsbury、Fitzrovia 与 BT Tower 的相对位置|A城市底图与一米高程资料|非重点地块多为体量，树木和屋面设备会干扰测高|从有权到访的地面公共区域沿街拍远景
@J UCL East 独立工程
east|UCL East · Waterworks River|W|3 4 5 8 49|90 91 135 136 133|EAST:2|两岸经 Thornton Bridge 相接，可从 Marshgate 中庭走到 One Pool Street 中庭|B总平面、水道及校舍关系|与主校区独立，未模拟铁路换乘或所有未来建筑|从公共桥面向两岸各取一张
marshgate|Marshgate|M|3 10 11 1|92 94 97 98 99 100|EAST:4|沿柱廊进双门斗至接待、中庭、展廊与扶梯|B平面、折面天窗、斜交体量和扶梯|部分高层仅外壳与连桥，地下及上层实验室未复原|从河岸看柱廊全高，获准后从门厅朝上拍连桥
gaia|Marshgate · Gaia|I|1 12 38|~94 ~108|EAST:20|可从中庭及上方连桥看悬吊地球和公共艺术|C悬挂位置及尺度关系|吊点及球面纹理近似，未仿原作声画|从公共展廊拍球体相对桥底高度
marshgate-teaching|Marshgate · 教室与讲堂|M|16 201 30 31|95 112 110 111|EAST:6|接待至 Community Classroom，一层讲堂和三层 303、304|B公开楼层及空间用途|座席密度与教室内部布置推测，工坊仅门外可看|许可空场取讲台至侧墙及采光面
east-library|UCL East Library|M|20 21 23 25|101 102 103 136|EAST:8|二层扶梯口至欢迎台、学习隔间、黑梯及三层阅览桌|B上下层关系、窗侧挑空与木饰面|藏书和家具数未逐项核，未做职员区|从楼梯旁拍挑空与书桌边界
marshgate-lab|Marshgate · Project Space 与 Design Studio|I|34 35 37 48|107 108 104 109|EAST:3|乘扶梯到四层学习区，经过桥面到设计室与北露台|B建筑师平面和功能分区|项目布置、作品和操作桌推定|公开区取连桥和露台窗边地面
marshgate-cafe|Marshgate Café|I|15 27|96|EAST:3|从中庭往河畔进入底层咖啡座|C餐饮点与河面朝向|台面、家具及菜单示意|室外拍沿河窗列和柱距
marshgate-food|Marshgate Refectory|I|26 27|105 106|EAST:3|由二层到供餐和就座区，再至东面有顶露台|B餐厅层位和露台关系|后勤和菜单未建，桌椅估排|空场从窗侧拍用餐区进深
ops|One Pool Street|M|52 62 63 65|93 113 118 119 134|EAST:11|北门前庭至接待、中庭、Hear Now 和弧形中间平台|B平面、入口和公共楼梯|低区仅短梯及走廊，后侧服务空间与楼上大部分房间未建|对准前庭门斗，许可时再取近侧平台
urban-room|Urban Room 与 Memory Workshop|I|66 67|114|EAST:11|从中庭转到展示和工作坊空间|C两室所在翼及相邻关系|家具、临展和材料样本均为推测|只拍公开展厅的窗格与固定隔墙
ops-cafe|One Pool Street Café|I|59 68|115|EAST:13|由中庭去沿街餐饮台与就座区|C沿街铺面及朝向|食品、柜长和就座尺度近似|从外墙取台面相对玻璃窗的高度
ops-slade|One Pool Street · Slade Studio G20|I|69 70|116|EAST:16|经过工坊门面到东区艺术工作室|A教学用途及房号|展品原创示意，工坊后部未复原|只拍获准外部构件，无需拍作品
ops-study|One Pool Street · Learning Hub|M|71 72 76 77|117 124 125 126|EAST:13|中庭上行至学习中心、卡座与第二教学室|C公共学习区用途和楼梯|桌椅分组及分隔推定，第三教学室仅门面|沿中庭取卡座、吊顶与平台轮廓
ops-cinema|UCL East Cinema|M|73 74 75|121 122 123|EAST:14|由下层侧廊进入阶梯席，经上层出口回廊|A公开席位数与放映功能|十排十六座及楼内位置为推测，未重现实际放映系统|仅在许可空场拍台阶与侧壁灯带
ops-garden|One Pool Street · 三层花园|W|78 79 87|120 127 129|EAST:17|楼梯上至两塔之间的平台花园和种植床|B平台层位与两塔关系|植物、设备和座椅概化|从公共河岸远拍平台退台与两翼关系
ops-halls|One Pool Street Accommodation|M|81 82 84 85|128 129 130 131 132|EAST:18|一塔接待至样板学习卧室和共享厨房，二塔仅公共休息厅|C按住宿介绍推演典型层|未复原私人房间或每层宿舍，未做音乐室和夜读室|仅从室外公共步道拍上层遮阳构件，不拍住户
olympic|Queen Elizabeth Olympic Park 远景|V|204 205 206|-|EAST:27|远看游泳中心、体育场与两栋校舍|B场馆轮廓和相对位置|体育场馆与公园远景仅作体量衬景|由公开园路远拍屋面线与河岸
"""
CITATIONS = {
    "Axis:0": ("research/Axis.md", "https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade"),
    "Axis:7": ("research/Axis.md", "https://neilcott.co.uk/project-completion-ucl-main-quad-wilkins/"),
    "bartlett_sources:1": ("research/bartlett_sources.md", "https://www.hawkinsbrown.com/projects/the-bartlett-school-of-architecture/"),
    "bartlett_sources:15": ("research/bartlett_sources.md", "https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/bartlett-library"),
    "bartlett_sources:7": ("research/bartlett_sources.md", "https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/ssees-library"),
    "bartlett_sources:9": ("research/bartlett_sources.md", "https://www.accessable.co.uk/ucl/access-guides/ssees"),
    "CORE:0": ("CORE.md", "https://www.data.gov.uk/dataset/cf3f1137-c12b-44a1-a835-e80fe4a60b92/lidar-composite-dsm-2022-1m"),
    "CORE:24": ("CORE.md", "https://www.geograph.org.uk/photo/4771327"),
    "CORE:31": ("CORE.md", "https://www.tatehindle.co.uk/projects/210-euston"),
    "CORE:4": ("CORE.md", "https://www.openstreetmap.org/copyright"),
    "CORE:6": ("CORE.md", "https://www3.camden.gov.uk/westendproject/the-project/"),
    "cornice:0": ("research/cornice.md", "https://historicengland.org.uk/listing/the-list/list-entry/1113056"),
    "cornice:8": ("research/cornice.md", "https://neilcott.co.uk/project-completion-ucl-main-quad-wilkins/"),
    "cruciform:1": ("research/cruciform.md", "https://www.accessable.co.uk/ucl/ucl/access-guides/cruciform-building"),
    "cruciform:3": ("research/cruciform.md", "https://www.burwellarchitects.com/content-item/cruciform-hub-ucl"),
    "EAST:11": ("east/README.md", "https://lds-uk.com/wp-content/uploads/2016/12/UCL-One-Pool-Street_ground-floor-plan.png"),
    "EAST:13": ("east/README.md", "https://www.accessable.co.uk/ucl/access-guides/one-pool-street"),
    "EAST:14": ("east/README.md", "https://www.ucl.ac.uk/creative-cultural-industries/spaces-and-facilities/ucl-east-cinema"),
    "EAST:16": ("east/README.md", "https://www.humanities.org.uk/infrastructures/5167"),
    "EAST:17": ("east/README.md", "https://www.accessable.co.uk/ucl/access-guides/one-pool-street-accommodation"),
    "EAST:18": ("east/README.md", "https://www.ucl.ac.uk/study/one-pool-street"),
    "EAST:2": ("east/README.md", "https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east/masterplan-and-build"),
    "EAST:20": ("east/README.md", "https://www.ucl.ac.uk/engage/public-art-cultural-and-community-engagement/public-art/public-art-commissions/gaia"),
    "EAST:27": ("east/README.md", "https://www.archdaily.com/161116/london-aquatics-centre-for-2012-summer-olympics-zaha-hadid-architects"),
    "EAST:3": ("east/README.md", "https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east/spaces-and-facilities"),
    "EAST:4": ("east/README.md", "https://www.archdaily.com/1007563/marshgate-ucl-east-building-stanton-williams"),
    "EAST:6": ("east/README.md", "https://www.accessable.co.uk/ucl/access-guides/marshgate"),
    "EAST:8": ("east/README.md", "https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/ucl-east-library"),
    "endsleigh:11": ("research/endsleigh.md", "https://studentsunionucl.org/articles/more-space-to-study-this-exam-season"),
    "endsleigh:12": ("research/endsleigh.md", "https://www.accessable.co.uk/ucl/access-guides/christopher-ingold-building"),
    "endsleigh:19": ("research/endsleigh.md", "https://www.ucl.ac.uk/news/2026/sep/ucl-celebrates-gordon-street-and-gordon-square-west-transformation"),
    "endsleigh:3": ("research/endsleigh.md", "https://www.accessable.co.uk/ucl/access-guides/bentham-house"),
    "endsleigh:8": ("research/endsleigh.md", "https://www.accessable.co.uk/ucl/ucl/access-guides/drayton-house"),
    "eng_sources:11": ("research/eng_sources.md", "https://www.ucl.ac.uk/engineering/about-ucl-engineering/getting-here"),
    "eng_sources:12": ("research/eng_sources.md", "https://www.accessable.co.uk/ucl/access-guides/engineering-front-building"),
    "eng_sources:15": ("research/eng_sources.md", "https://www.instituteofmaking.org.uk/about/locations/bloomsbury"),
    "eng_sources:17": ("research/eng_sources.md", "https://www.accessable.co.uk/ucl/access-guides/darwin-building"),
    "eng_sources:3": ("research/eng_sources.md", "https://www.accessable.co.uk/ucl/access-guides/anatomy-building"),
    "fitz_sources:10": ("research/fitz_sources.md", "https://www.levittbernstein.co.uk/portfolio/astor-college/"),
    "fitz_sources:6": ("research/fitz_sources.md", "https://www.ritchie.studio/projects/sainsbury-wellcome-centre/"),
    "food:0": ("research/food.md", "https://www.burwellarchitects.com/content-item/lower-refectory-wilkins-building-ucl"),
    "food:1": ("research/food.md", "https://www.levittbernstein.co.uk/project-stories/wilkins-terrace/"),
    "gallery:11": ("research/gallery.md", "https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=107"),
    "gallery:12": ("research/gallery.md", "https://www.accessable.co.uk/ucl/access-guides/wilkins-building-gustave-tuck-lecture-theatre"),
    "gallery:19": ("research/gallery.md", "https://www.ucl.ac.uk/estates/our-services/room-bookings/wilkins-flexible-spaces/north-cloister"),
    "gallery:2": ("research/gallery.md", "https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=87"),
    "gallery:20": ("research/gallery.md", "https://www.ucl.ac.uk/estates/our-services/room-bookings/wilkins-flexible-spaces/south-cloister"),
    "gallery:21": ("research/gallery.md", "https://www.ucl.ac.uk/estates/our-services/room-bookings/book-room/wilkins-flexible-spaces"),
    "gallery:31": ("research/gallery.md", "https://www.accessable.co.uk/ucl/access-guides/wilkins-building-garden-room-meeting-room"),
    "gallery:34": ("research/gallery.md", "https://www.accessable.co.uk/ucl/access-guides/jeremy-bentham-room"),
    "gallery:35": ("research/gallery.md", "https://www.ucl.ac.uk/engage/museums-collections/ucl-art-museum/visit-prints-drawings-room"),
    "gallery:4": ("research/gallery.md", "https://www.ucl.ac.uk/museums-collections/ucl-art-museum/flaxman-gallery"),
    "gallery:5": ("research/gallery.md", "https://www.burwellarchitects.com/content-item/oculus-and-octagon-gallery-ucl"),
    "gallery:6": ("research/gallery.md", "https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/main-library"),
    "gallery:7": ("research/gallery.md", "https://www.ucl.ac.uk/library/sites/library/files/self-guided-tour-main.pdf"),
    "gallery:8": ("research/gallery.md", "https://www.ucl.ac.uk/library/sites/library/files/main-self-guide.pdf"),
    "gateway:0": ("research/gateway.md", "https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=19"),
    "gateway:10": ("research/gateway.md", "https://www.accessable.co.uk/ucl/access-guides/front-lodges"),
    "gateway:2": ("research/gateway.md", "https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=103"),
    "gower:0": ("research/gower.md", "https://historicengland.org.uk/listing/the-list/list-entry/1379009"),
    "gower:15": ("research/gower.md", "https://historicengland.org.uk/listing/the-list/list-entry/1113047"),
    "gower:4": ("research/gower.md", "https://fitzrovianews.com/2025/10/27/licensing-application-waterstones-82-gower-street/"),
    "graduate:1": ("research/graduate.md", "https://www.ucl.ac.uk/library/news/2024/feb/graduate-hub-review"),
    "Grant:2": ("../19_Campus/Grant.md", "https://www.ucl.ac.uk/engage/museums-collections/grant-museum-zoology/visit-grant-museum-zoology/getting-here"),
    "grove:15": ("research/grove.md", "https://www.ucl.ac.uk/news/sites/news/files/commemorative-stone-in-quad.jpeg"),
    "Gym:0": ("research/Gym.md", "https://studentsunionucl.org/teamucl-gym/"),
    "IOE_Archaeology:7": ("../19_Campus/IOE_Archaeology.md", "https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/ioe-library"),
    "Learn:14": ("research/Learn.md", "https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/science-library"),
    "Learn:16": ("research/Learn.md", "https://www.ucl.ac.uk/library/news/2016/jan/new-research-grid-science-library-opens-graduate-students"),
    "Learn:20": ("research/Learn.md", "https://www.ucl.ac.uk/social-historical-sciences/archaeology/research/our-facilities-and-archaeology-collections"),
    "Learn:29": ("research/Learn.md", "https://www.ucl.ac.uk/library/sites/library/files/archaeology-floorplan.pdf"),
    "Learn:3": ("research/Learn.md", "https://www.ucl.ac.uk/news/2020/feb/jeremy-bentham-finds-new-home-ucls-student-centre"),
    "Learn:32": ("research/Learn.md", "https://www.ucl.ac.uk/ioe/about-ioe/contact-ioe/visitor-accessibility"),
    "Learn:34": ("research/Learn.md", "https://www.accessable.co.uk/ucl/access-guides/institute-of-education-bedford-way-20-ioe-cafe"),
    "Learn:35": ("research/Learn.md", "https://www.ucl.ac.uk/news/2025/feb/canteen-concourse-arrives-20-bedford-way"),
    "Learn:39": ("research/Learn.md", "https://studentsunionucl.org/eat-drink-shop/bars/institute-bar/"),
    "Learn:5": ("research/Learn.md", "https://www.ucl.ac.uk/study/international/international-support/international-student-drop-ins-and-appointments"),
    "Learn:6": ("research/Learn.md", "https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/bookable-study-spaces-help/bookable-study-spaces-list"),
    "Learn:7": ("research/Learn.md", "https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/student-centre"),
    "Learn:8": ("research/Learn.md", "https://www.ucl.ac.uk/library/news/2024/jun/student-centre-review"),
    "maps_earth:10": ("research/maps_earth.md", "https://www.levittbernstein.co.uk/project-stories/kathleen-lonsdale-building/"),
    "maps_earth:12": ("research/maps_earth.md", "https://workshop.palaeoverse.org/UCL2023/location.html"),
    "maps_earth:6": ("research/maps_earth.md", "https://www.ucl.ac.uk/staff-common-room/facilities"),
    "maps_earth:8": ("research/maps_earth.md", "https://www.ucl.ac.uk/prospective-students/open-days/sites/prospective_students_open_days/files/ucl-od_programme_29june.pdf#page=24"),
    "maps_faculty:10": ("research/maps_faculty.md", "https://www.accessable.co.uk/ucl/access-guides/physics-a1-3"),
    "maps_faculty:15": ("research/maps_faculty.md", "https://www.ucl.ac.uk/mathematical-physical-sciences/laboratory-skills-year-two"),
    "maps_faculty:18": ("research/maps_faculty.md", "https://www.ucl.ac.uk/mathematical-physical-sciences/news/2015/mar/old-lab-instruments-go-display"),
    "maps_faculty:19": ("research/maps_faculty.md", "https://www.ucl.ac.uk/mathematical-physical-sciences/maths/contact-information/how-find-us"),
    "maps_faculty:20": ("research/maps_faculty.md", "https://www.ucl.ac.uk/mathematical-physical-sciences/news/2020/mar/4th-floor-opening-30th-october-2019"),
    "maps_faculty:22": ("research/maps_faculty.md", "https://www.ucl.ac.uk/mathematical-physical-sciences/maths/study-us/msc-mathematics/library-computing-and-other-resources"),
    "maps_faculty:23": ("research/maps_faculty.md", "https://www.ucl.ac.uk/mathematical-physical-sciences/events/2018/jun/lagrangian-mean-curvature-flow-progress-and-problems"),
    "maps_faculty:3": ("research/maps_faculty.md", "https://www.accessable.co.uk/ucl/access-guides/physics-building"),
    "maps_faculty:7": ("research/maps_faculty.md", "https://discovery.ucl.ac.uk/10195088/1/Pitt_lyu-pitt_The%20impact%20of%20IEQ.pdf#page=16"),
    "maps_faculty:8": ("research/maps_faculty.md", "https://www.accessable.co.uk/ucl/access-guides/gordon-street-25-lecture-theatre-maths-500"),
    "maps_union:7": ("research/maps_union.md", "https://studentsunionucl.org/advice-and-support/advice-service"),
    "medical:10": ("research/medical.md", "https://www.accessable.co.uk/ucl/access-guides/south-quad-pop-up-learning-hub"),
    "medical:12": ("research/medical.md", "https://studentsunionucl.org/articles/print-room-cafe-has-reopened"),
    "medical:15": ("research/medical.md", "https://www.accessable.co.uk/ucl/access-guides/foster-court"),
    "medical:3": ("research/medical.md", "https://www.accessable.co.uk/ucl/access-guides/medical-sciences-building"),
    "medical:6": ("research/medical.md", "https://www.accessable.co.uk/ucl/access-guides/medawar-building-lankester-lecture-theatre-g01"),
    "Museum:0": ("research/Museum.md", "https://www.britishmuseum.org/visit/museum-map/text-alternative-museum-map"),
    "Museum:3": ("research/Museum.md", "https://www.accessable.co.uk/the-british-museum/the-british-museum/access-guides/the-great-court"),
    "north:13": ("research/north.md", "https://www.ucl.ac.uk/mathematical-physical-sciences/physics-astronomy/research/research-groups/high-energy-physics/how-find-us"),
    "north:22": ("research/north.md", "https://www.fbmarchitects.com/project/slade-school-of-fine-art-university-college-of-london/"),
    "north:9": ("research/north.md", "https://www.levittbernstein.co.uk/project-stories/kathleen-lonsdale-building/"),
    "Order:0": ("research/Order.md", "https://commons.wikimedia.org/wiki/File:Corinthian_capital,_University_College_London.jpg"),
    "PeaceGarden:16": ("research/PeaceGarden.md", "https://magazine.ucl.ac.uk/the-choshu-five/"),
    "Petrie:0": ("../19_Campus/Petrie.md", "https://www.ucl.ac.uk/engage/museums-collections/petrie-museum-egyptian-and-sudanese-archaeology/visit-petrie-museum"),
    "Queen:12": ("research/Queen.md", "https://www.ucl.ac.uk/library/news/2023/aug/queen-square-library-review"),
    "Queen:16": ("research/Queen.md", "https://historicengland.org.uk/listing/the-list/list-entry/1245488"),
    "Queen:24": ("research/Queen.md", "https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/school-pharmacy-library"),
    "Queen:7": ("research/Queen.md", "https://www.ucl.ac.uk/population-health-sciences/child-health/about/library/library-essentials"),
    "ramsay:0": ("research/ramsay.md", "https://www.accessable.co.uk/ucl/access-guides/route-5-quad-to-ramsay-hall"),
    "ramsay:6": ("research/ramsay.md", "https://www.ucl.ac.uk/estates/news/2026/jul/estates-tour-inside-ramsay-hall"),
    "ramsay:9": ("research/ramsay.md", "https://historicengland.org.uk/listing/the-list/list-entry/1113000"),
    "Squares:1": ("research/Squares.md", "https://bloomsburysquares.com/the-squares/gordon-square/"),
    "Squares:19": ("research/Squares.md", "https://www.accessable.co.uk/ucl/access-guides/gordon-square-50-51"),
    "Squares:2": ("research/Squares.md", "https://bloomsburysquares.com/the-squares/woburn-square/"),
    "Squares:21": ("research/Squares.md", "https://www.ucl.ac.uk/mathematical-physical-sciences/sts/about-sts/history-22-gordon-square-stss-home"),
    "Squares:23": ("research/Squares.md", "https://www.ucl.ac.uk/news/2024/may/ucl-acquires-dr-williamss-library-and-henry-morley-building"),
    "Squares:27": ("research/Squares.md", "https://www.soas.ac.uk/gallery-accessibility"),
    "Squares:3": ("research/Squares.md", "https://historicengland.org.uk/listing/the-list/list-entry/1000213"),
    "Squares:6": ("research/Squares.md", "https://caffetropea.co.uk/contact/"),
    "Squares:8": ("research/Squares.md", "https://historicengland.org.uk/listing/the-list/list-entry/1113038"),
    "teaching:11": ("research/teaching.md", "https://www.ucl.ac.uk/news/2020/jun/ucl-dename-spaces-named-after-prominent-eugenicists"),
    "teaching:17": ("research/teaching.md", "https://www.ucl.ac.uk/social-historical-sciences/geography/engagement/drawing-office"),
    "teaching:23": ("research/teaching.md", "https://www.accessable.co.uk/ucl/access-guides/andrew-huxley-building"),
    "teaching:6": ("research/teaching.md", "https://www.accessable.co.uk/ucl/access-guides/chadwick-building-classroom-g07-london"),
    "torrington:11": ("research/torrington.md", "https://www.camden.gov.uk/documents/d/guest/ld53-bloomsbury-conservation-area-appraisal-and-management-strategy-adopted-2011#page=44"),
    "torrington:16": ("research/torrington.md", "https://www.accessable.co.uk/ucl/access-guides/paul-o-gorman-building"),
    "torrington:2": ("research/torrington.md", "https://www.accessable.co.uk/ucl/access-guides/torrington-place-1-19"),
    "torrington:7": ("research/torrington.md", "https://www.accessable.co.uk/ucl/access-guides/torrington-place-1-19-lecture-theatre-b17-london"),
    "torrington:8": ("research/torrington.md", "https://lewisandpartners.com/wp-content/uploads/2024/08/LP-Tottenham-Court-Road.pdf#page=7"),
    "Union:1": ("research/Union.md", "https://studentsunionucl.org/eat-drink-shop/cafes/gordons-cafe"),
    "Union:2": ("research/Union.md", "https://studentsunionucl.org/articles/new-and-improved-hanger"),
    "Union:4": ("research/Union.md", "https://studentsunionucl.org/eat-drink-shop/bars/phineas"),
    "Union:5": ("research/Union.md", "https://www.accessable.co.uk/ucl/ucl/access-guides/lewis-building-gower-street-134-136"),
    "Union:6": ("research/Union.md", "https://studentsunionucl.org/eat-drink-shop/cafes/george-farha-cafe"),
    "Union:7": ("research/Union.md", "https://studentsunionucl.org/eat-drink-shop/bars/huntley"),
    "Union:8": ("research/Union.md", "https://studentsunionucl.org/eat-drink-shop/bars/richard-mullys-basement-bar"),
    "westend:1": ("research/westend.md", "https://studentsunionucl.org/eat-drink-shop/cafes/bloomsbury-cafe"),
    "westend:10": ("research/westend.md", "https://www.ucl.ac.uk/bloomsbury-theatre/sites/bloomsbury_theatre/files/ucl_su_theatre_and_studio_guide_2023_v2.pdf#page=16"),
    "westend:14": ("research/westend.md", "https://www.ucl.ac.uk/estates/case-studies/2021/aug/wilkins-terrace"),
    "westend:3": ("research/westend.md", "https://www.accessable.co.uk/ucl/access-guides/bloomsbury-theatre"),
}
KEYS = {
    "Ac": {
        "1": "Gower Street",
        "2": "The Portico",
        "3": "Crossing the Square",
        "4": "Under the Abacus",
        "5": "West from the Steps",
        "6": "Acanthus",
        "8": "Ginkgo Walk",
        "16": "Slade School",
        "17": "Lantern Study",
        "18": "The South Range",
        "23": "Bicentennial lime",
        "24": "The Observatory café",
        "26": "Malet Place",
        "33": "Petrie • from Malet Place",
        "34": "Petrie • the long cases",
        "35": "Petrie • inscriptions",
        "37": "Rockefeller | University Street",
        "38": "Grant Museum | collection hall",
        "39": "Grant Museum | gallery press",
        "40": "Wilkins · open portico",
        "41": "Flaxman · the oculus",
        "42": "Donaldson · law reading room",
        "43": "Donaldson · study places",
        "44": "Octagon · Two Centuries Here",
        "45": "Jeremy Bentham Room · lecture",
        "46": "Garden Room · chamber recital",
        "47": "Wilkins · North Cloisters",
        "48": "Main Library · gallery stair",
        "49": "Wilkins · South Cloisters",
        "50": "Student Centre | Gordon entrance and forum",
        "52": "Student Centre | suspended stairs",
        "53": "Student Centre | cafe above the garden",
        "56": "Science Library | library help",
        "64": "20 Bedford Way • evening entrance",
        "65": "Lasdun • split-level hall",
        "68": "Concrete stair • western spur",
        "70": "Cruciform • from Gower Street",
        "73": "Cruciform • quiet study",
        "79": "Bloomsbury Theatre · from the circle",
        "81": "Malet Street to Bedford Way",
        "121": "Gower Street · to Euston Square",
        "122": "The lodges · across the carriageway",
        "126": "East pavement · University Street",
        "130": "Gower St · southbound",
        "131": "Gower Place • 1913 frontispiece",
        "134": "Earth sciences • reception",
        "136": "KLB • stair and gilt ironwork",
        "137": "KLB • study commons",
        "138": "KLB • practical classroom",
        "139": "Physics • Gower Court approach",
        "140": "Physics • 2023 corridor",
        "147": "Slade • bow and front door",
        "151": "Bartlett | Twelve openings on Gordon Street",
        "152": "Bartlett | Gallery and reception",
        "153": "Bartlett | Folded plate and oak",
        "155": "Bartlett | First-year pin-up",
        "156": "Bartlett | Endsleigh return",
        "158": "SSEES | Undulating brickwork",
        "159": "SSEES | Taviton Street",
        "162": "SSEES | Reading below the well",
        "164": "SSEES | The library door",
        "166": "Central House | Upper Woburn Place",
        "167": "Bartlett Library | Coral and birch",
        "168": "Bartlett Library | Reading by the windows",
        "171": "Waterstones • Gower Street and Torrington Place",
        "173": "Malet Street • shop entrance",
        "176": "Torrington Place • under the canopy",
        "177": "Waterstones • arrival",
        "179": "Fiction • new writing",
        "180": "Dillons • coffee at the bookshop",
        "183": "Malet Street • classics",
        "184": "The Arosfa • Gower Street hotels",
        "185": "Blue doors • 74 to 80 Gower Street",
        "187": "Arthur Tattersall House • tall sashes",
        "189": "Torrington Place • the two returns",
        "193": "Along Euston Road",
        "196": "The north wall of London",
        "200": "Grimshaw • Torrington Place",
        "201": "UCL Engineering • reception",
        "202": "Engineering Café • the student tables",
        "204": "EFB • steel stair and double-height slot",
        "206": "Roberts 106 • first floor lecture theatre",
        "210": "Grimshaw • Malet Place Engineering",
        "211": "Institute of Making • Malet Place entrance",
        "212": "Materials Library • from glass to steel",
        "214": "Institute of Making • the workshop",
        "215": "Anatomy • Gower Street",
        "216": "Simpson • the carved doorcase",
        "217": "Darwin • along Gower Street",
        "219": "Roberts • corner of Torrington Place",
        "220": "Howland Street • glass pleats",
        "222": "Howland Street • the five vitrines",
        "225": "Cleveland Street • pocket park",
        "228": "Astor College • blue-green plinth",
        "229": "Astor • arrival lounge",
        "230": "Astor • common room",
        "234": "Slade • sculpture hall",
        "235": "Physics • historic instruments",
        "236": "KLB • collections and Gower Place",
        "237": "Bentham House · Endsleigh Gardens",
        "241": "Bentham House · reception",
        "242": "Moot Court · body of the court",
        "244": "Bentham House · student hub",
        "246": "Drayton House · from the junction",
        "249": "Drayton House · entrance hall",
        "251": "Drayton House · B19",
        "253": "Gordon House · Gordon Street",
        "255": "Greek and Latin · reception",
        "257": "Former council chamber · plasterwork",
        "258": "Gordon House · wellbeing space",
        "260": "Northward · Gower Place",
        "266": "Over Fitzrovia · beyond the BT Tower",
        "268": "The rooftops of Bloomsbury",
        "271": "3 × 3 km · national grid",
        "272": "Euston Road · the west approach",
        "274": "Euston Square · entrance A",
        "275": "South entrance • shelter from the rain",
        "276": "North entrance • station steps",
        "280": "Euston Road • Wellcome and 210",
        "290": "Photo study · 002",
        "293": "Photo study · April",
        "296": "Architecture of the order",
        "297": "Quadrangle at four",
        "298": "Eight metres above the quad",
        "299": "West flight",
        "410": "Darwin Walk • entrance court",
        "411": "Darwin • the split stair",
        "413": "Darwin B40 • auditorium",
        "415": "Anatomy • oak lobby",
        "416": "Rockefeller • University Street and Gower Street",
        "418": "University Street • the medical school",
        "430": "Malet Street • the museum turn",
        "436": "Queen Elizabeth II Great Court",
        "441": "Williams lattice • looking north",
        "442": "The court restaurant",
        "443": "Radial desks from the visitor bay",
        "449": "The British Museum • Great Russell Street",
        "465": "Torrington Place • the main entrance",
        "468": "Torrington Place • G09 seminar room",
        "471": "B17 • lecture theatre",
        "474": "Tottenham Court Road • upper university offices",
        "475": "The Heal’s corner",
        "476": "Torrington Place • Brook House",
        "477": "Marlborough Arms • Huntley Street",
        "478": "Gordon Mansions • terracotta bays",
        "479": "188 Tottenham Court Road • entrance",
        "482": "Department of Chemistry · entrance",
        "485": "Christopher Ingold · reception",
        "487": "Auditorium XLG2 · front",
        "489": "Chemistry Lecture Theatre XLG1",
        "494": "Gordon Street · UCL 200",
        "496": "Gordon Street · between lectures",
        "499": "Gordon Street · into the Student Centre",
        "501": "25 Gordon Street • Students’ Union UCL",
        "503": "The Hanger • University colours",
        "504": "Gordon’s Café • all-day servery",
        "508": "Phineas • the stage",
        "510": "Lewis’s • junction of Gower Street and Gower Place",
        "511": "134–136 Gower Street",
        "512": "George Farha Café • hot counter",
        "513": "Gower Place • Grab & Go",
        "515": "The Huntley • hearth",
        "516": "Down to Richard Mully’s",
        "517": "Mully’s • from the stage",
        "519": "Mully’s • the light box bar",
        "521": "Paul O’Gorman Building • 72 Huntley Street",
        "522": "Paul O’Gorman Building • towards reception",
        "523": "Chenies Mews • Hatter Institute",
        "526": "Huntley Street • London stock",
        "528": "Huntley Street • Ridgmount Gardens",
        "535": "Mathematics · study room 503",
        "539": "25 Gordon Street · upper landing",
        "540": "Chadwick · Gower Street entrance",
        "541": "Chadwick · Student Information",
        "546": "Chadwick · classroom 2.18",
        "547": "Chadwick · computer room 2.23",
        "548": "North-West Wing · the quadrangle ramp",
        "550": "North-West Wing · Lecture Theatre G22",
        "551": "G22 · cartography and visualisation",
        "552": "Geography · G26",
        "553": "Drawing Office · Bloomsbury model",
        "554": "Geography · common room",
        "555": "North-West Wing · Astrophysics",
        "556": "Andrew Huxley · South Quadrangle",
        "557": "Andrew Huxley · Huxley Court",
        "559": "Andrew Huxley · student service counter",
        "560": "Bloomsbury Theatre • upper sports entrance",
        "562": "TeamUCL Gym • reception",
        "563": "TeamUCL Gym • from the cardio deck",
        "570": "South Quadrangle • Institute of Physiology",
        "571": "South Quadrangle • arch and ironwork",
        "572": "Malet Place • return elevation",
        "574": "Medical Sciences • the double flight",
        "575": "Institute • the mosaic stair hall",
        "577": "G46 • curved oak benches",
        "579": "A V Hill • raked desks",
        "580": "South Quad • Pop-Up Learning Hub",
        "581": "Print Room • glass lobby and ivy",
        "582": "Print Room • after the 2025 refit",
        "585": "Foster Court • former Shoolbreds courtyard",
        "586": "Foster Court • the 1937 clock",
        "589": "Foster Court • seminar 114",
        "591": "Malet Place • campus route",
        "592": "Medawar • Lankester lecture theatre",
        "595": "Henry Morley • garden front",
        "596": "MRC • entrance court",
        "598": "Print Room • coffee bar",
        "600": "Guilford Street • Institute of Child Health",
        "603": "GOS ICH • second floor",
        "605": "GOS ICH • the reading room",
        "606": "GOS ICH • enquiry point",
        "610": "23 Queen Square",
        "613": "The Library on the first floor",
        "615": "Neurology • archive portraits",
        "618": "The reading room",
        "619": "Queen Square Gardens • the long path",
        "620": "Queen Square • the lead statue",
        "623": "The west side of Queen Square",
        "625": "Brunswick Square • UCL School of Pharmacy",
        "630": "First floor • the glazed staircase",
        "635": "School of Pharmacy • the bookcases",
        "640": "Gordon Square • the archaeology gate",
        "642": "Gordon Square • the kiosk",
        "645": "Gordon Square • tree canopy",
        "647": "Woburn Square • shelter",
        "648": "Woburn Square • the long path",
        "651": "Russell Square • garden path",
        "652": "The fountain at the centre of the square",
        "654": "Caffè Tropea • tables beneath the awning",
        "655": "A window seat in Russell Square",
        "656": "Russell Square • Bedford monument",
        "658": "From the western gate",
        "660": "Byng Place • Christ the King",
        "664": "Lady Chapel and entrance",
        "666": "Spires and the crossing",
        "667": "Gordon Square • the STS terrace",
        "668": "Gordon Square • Philosophy and History of Art",
        "670": "Gordon Square • the Bloomsbury plaques",
        "671": "51 Gordon Square • red doors",
        "673": "Institute of the Americas • entrance hall",
        "675": "Gordon Square • seminar 105",
        "677": "Woburn Square • Georgian sashes",
        "679": "14–15 Gordon Square • historical frontage",
        "680": "Dr Williams’s Library • historical lecture room",
        "682": "Dr Williams’s Library • gallery",
        "685": "Foyle Gallery • the display plinth",
        "686": "Foyle Gallery • cabinets",
        "687": "Japanese roof garden • chequerboard",
        "690": "Donaldson · Survey of London fig. 38  [1 × 1]",
        "695": "Flaxman · towards the portico  [1 × 1]",
        "699": "Flaxman · across the oculus",
        "700": "Octagon · Two Centuries Here",
        "702": "Octagon · archive cases",
        "704": "North Cloister • fanlights and marble",
        "707": "Yellow Room · G17",
        "708": "Haldane Room · G18",
        "709": "Rajani Room · G06",
        "710": "Blue Room · G07",
        "712": "Garden Room · looking back towards Wilkins",
        "714": "Jeremy Bentham Room · terrace windows",
        "716": "Main Library · glass bridge to the Flaxman Gallery",
        "718": "Main Library · book returns",
        "719": "Main Library · Literature corridor",
        "720": "Main Library · Ancient History",
        "723": "Main Library · second floor computer cluster",
        "724": "Main Library · Scandinavian Reading Room",
        "725": "Gustave Tuck · oak benches beneath the lantern",
        "726": "South Wing · approach to G17",
        "727": "Prints & Drawings Room · from the entrance",
        "728": "Prints & Drawings Room · the Wilkins model",
        "730": "Cut letters, four courses",
        "731": "West nosing",
        "740": "Ramsay Hall • arrival",
        "745": "Ramsay Hall • reception",
        "746": "London • the games room",
        "747": "Ramsay Hall • refectory",
        "748": "Ramsay Hall • lower ground",
        "750": "Ramsay Hall • a study bedroom",
        "754": "Ramsay • the library",
        "755": "Ramsay • computer study",
        "756": "Ramsay • music room",
        "760": "Fitzroy Square • Indian YMCA",
        "765": "Tottenham Court Road • the crossing",
        "766": "The Court • Maple Street",
        "770": "Under the Indian bean",
        "772": "South café • after lunch",
        "780": "Window light",
        "782": "Courtyard façade",
        "786": "Stone • close study",
        "787": "Stone • sightlines to the south lodge",
        "788": "Stone • rain clears",
        "789": "Passing the stone at dusk",
        "790": "South café • notes",
        "792": "Between lectures",
        "794": "Portico • late lunch",
        "801": "Main Library · English collection",
        "802": "Main Library · Philosophy",
        "803": "Main Library · reading Hebrew",
        "804": "Main Library · American History",
        "808": "Main Library · the Scandinavian gallery",
        "810": "Main Library · the oak stair",
        "811": "Gustave Tuck · the entrance",
        "813": "Gustave Tuck · aisle",
        "815": "South Cloister · Japanese Garden approach",
        "821": "Jeremy Bentham Room · vestibule",
        "822": "Whistler Room · medallions",
        "859": "Cruciform • changing levels",
        "865": "Foyer 102 • Gower-facing sashes",
        "866": "Foyer 101 • seminar room 1",
        "872": "Waterhouse • chimneys and belfry",
        "875": "B304 • front row",
        "880": "B404 • central rake",
        "890": "Cruciform • journals and daylight",
        "900": "Student Centre | Recessed entrance",
        "901": "Student Centre | Museum cabinet in the forum",
        "906": "Student Centre | Support and Wellbeing",
        "907": "Student Centre | 2.04 • PC desks",
        "908": "Student Centre | 2.07 • individual desks",
        "909": "Student Centre | 3.03 • quiet computer room",
        "910": "Student Centre | Study booth in B1",
        "911": "Student Centre | B1.01 • computer cluster",
        "912": "Student Centre | Room for contemplation",
        "913": "Student Centre | Refreshments above the garden",
        "915": "Student Centre | Fourth floor terrace",
        "916": "Student Centre | Glazed study room 2.03",
        "917": "Student Centre | View over grand stairs",
        "921": "Science Library | Entrance canopy",
        "923": "Science Library | Glass group pods",
        "925": "Science Library | Mezzanine above computing",
        "929": "Science Library | Third floor • physics and chemistry",
        "930": "Science Library | Periodicals and mathematics",
        "932": "Science Library | Postgraduate cluster",
        "933": "Science Library | Research Grid • felt enclosures",
        "935": "Science Library | Social alcove",
        "936": "Science Library | Tea point",
        "939": "Science Library | Research Grid • the entrance",
        "940": "Archaeology | Canopy and lettering",
        "943": "Archaeology | Leventis Gallery",
        "946": "Archaeology | G6 • tiered seating",
        "950": "Archaeology | Teaching room 209",
        "952": "Archaeology | Library entrance",
        "954": "Archaeology | 505 • quiet study",
        "956": "Archaeology | Reading aisle",
        "957": "Archaeology | Kenyon Study Room",
        "960": "IOE Café | collection and drinks",
        "962": "IOE Café | window seats",
        "963": "IOE | Canteen on the Concourse",
        "964": "IOE | market stall",
        "965": "IOE | Level 4 entrance",
        "967": "Institute Bar | Roof terrace",
        "969": "Institute Bar | Back bar",
        "970": "Institute Bar | Games room",
        "972": "IOE | Newsam entrance",
        "973": "IOE | Open stair",
        "975": "IOE | Children’s Book Corner",
        "978": "IOE | Upper gallery rooflights",
        "980": "Survey • principal gate",
        "983": "Gower • fanlight and brasswork",
        "984": "Gower • folded iron",
        "985": "The reverse • exit to Cruciform",
        "986": "The drum, western rolls",
        "992": "Light upon the lantern",
        "1302": "Bloomsbury Theatre • street elevation",
        "1303": "Bloomsbury Theatre • entrance hall",
        "1320": "Bloomsbury • from row E",
        "2080": "Orchestra • Two curves",
        "2084": "Orchestra • A seat at the keys",
        "2089": "Orchestra • A two-page score",
        "1331": "Bloomsbury Café • in the window",
        "1333": "Bloomsbury Café • espresso",
        "1334": "Bloomsbury Café • street stair",
        "1340": "Studio • from the door",
        "1342": "Studio • the house",
        "1343": "Studio • foyer and bar",
        "1385": "Wilkins Terrace Link • side stair from Gordon Street",
        "1390": "Wilkins Terrace Link • the two lanes",
        "1396": "Wilkins Terrace Link • from the terrace passage",
        "1400": "Gower Court | three banks of blue doors",
        "1401": "Gower Court | central entrance",
        "1402": "Harrie Massey | inside the west door",
        "1404": "E28 | inclined blue seating",
        "1409": "E28 | lecturer at the bench",
        "1410": "Physics | Gower Court undercroft",
        "1413": "Physics E | reception and lift",
        "1415": "Physics E3 and E7 | seminar",
        "1417": "Physics D | year one lab",
        "1418": "Physics D | collection outside Lab 1",
        "1420": "Physics | Lab 2 electronics",
        "1423": "Physics | year three project benches",
        "1427": "Physics | upper gallery",
        "1429": "Physics A1/3 | from the back",
        "1431": "Physics A1/3 | lecturer at the board",
        "1433": "Physics A13 | common room",
        "1435": "Physics E | from the departmental office",
        "1440": "25 Gordon Street | Mathematics",
        "1445": "Mathematics | doctoral workstation",
        "1449": "Mathematics | the tutorial table",
        "1450": "Mathematics | fourth floor social room",
        "1456": "Maths 500 | side aisle",
        "1460": "Maths 505 | side aisle",
        "1461": "Maths 505 | from the lectern",
        "1465": "Maths 502 | common room and seminar groups",
        "1467": "Maths 503 | study cluster",
        "1468": "Mathematics 606 | staff tea",
        "1469": "Mathematics 606 | tea service",
        "1473": "Mathematics 610 | geometric model",
        "1475": "Maths 706 | Geometry and Topology Seminar",
        "1480": "Maths 707 | group work",
        "1487": "Mathematics 8 | by the dormers",
        "1493": "25 Gordon Street | student entrance",
        "1501": "The Huntley | Curved oak counter",
        "1502": "The Huntley | The snug",
        "1508": "The Huntley | The side room",
        "1515": "Phineas | Across the floor",
        "1516": "Phineas | Games room",
        "1523": "Gordon’s Café | Fresh counter",
        "1524": "Gordon’s Café | Refrigerated shelves",
        "1600": "Wilkins Refectory · Long tables",
        "1609": "Wilkins Refectory · ready for service",
        "1610": "Wilkins Refectory · counter selection",
        "1611": "Wilkins Terrace · towards Gordon Street",
        "1612": "Wilkins Terrace · lower court",
        "1615": "Wilkins Terrace · the two levels",
        "1617": "Japanese Garden · the concealed stair",
        "1618": "South Cloister · garden bridge from below",
        "1620": "Wilkins Terrace · stair and dome",
        "1660": "Japanese Garden • South Cloisters approach",
        "1665": "Japanese Garden • Japan Monument • the kanji face",
        "1675": "Japanese Garden • Bernard Katz • Garden Room",
        "1680": "Japanese Garden • From the Student Centre landing",
        "1720": "South Wing  /  junction with the lower corridor",
        "1724": "Graduate Hub  /  entrance",
        "1728": "Graduate Hub  /  Seminar room • 24 places",
        "1731": "Graduate Hub  /  Kitchen • hot drinks and microwaves",
        "1732": "Graduate Hub  /  Kitchen • return units",
        "1735": "Graduate Hub  /  High counter and PCs",
        "1741": "Advice Service | Reception from the entrance",
        "1748": "Advice Service | Public side of the four meeting rooms",
        "1754": "Volunteering | Shared library",
        "1757": "Volunteering | Social Impact",
        "1765": "Earth Sciences | the end of the bridge",
        "1767": "Housman Room | The staff lounge",
        "1768": "Housman Room | Jeffery octagonal table",
        "1773": "Housman Room | Facing the bar",
        "1774": "Housman Room | The bow window",
        "1776": "Time at the South Lodge",
        "1827": "KLB | Rock Room / Entrance",
        "1829": "KLB | Rock Room / Glass cases",
        "1832": "KLB | Rock Room / Teaching tables",
        "1835": "KLB | Natural Sciences / Common Room",
        "1840": "KLB | Teaching Laboratory 1 / Six steps",
        "1841": "KLB | Teaching Laboratory 1 / Way in",
        "1843": "KLB | Teaching Laboratory 1 / Side aisle",
        "1844": "KLB | Teaching Laboratory 1 / Board and front row",
        "1848": "KLB | Teaching Laboratory 1 / Looking up the central aisle",
        "P1877": "Lights on the drum",
        "P1861": "Copper and apron · high lights",
        "P1865": "Gauged sash · south",
        "P1857": "North Cloister · from the Quad",
        "P1864": "Exhibition · west face",
        "P1879": "The north exhibition doorway",
        "P1858": "South Cloister · from the Quad",
        "P1878": "Exhibition entrance · south",
        "P1874": "Scandinavian Library · roof lantern",
        "P1859": "Gustave Tuck · roof light",
    },
    "Ar": {
        "90": "Cruciform • lodge to collection",
        "91": "Cruciform • silent reading wing",
        "92": "Wilkins · Portico to Donaldson",
        "93": "Wilkins · North Cloisters to Octagon",
        "94": "Main Library · Membership to Flaxman",
        "95": "Jeremy Bentham Room · from Octagon",
        "96": "Wilkins · South Cloisters to Octagon",
        "97": "Garden Room · from Japanese Garden",
        "98": "Student Centre | lower commons and contemplation room",
        "99": "Student Centre | Gordon Street to the Japanese Garden",
        "100": "Student Centre | rising through the atrium",
        "101": "Science Library | Malet Place to the Research Grid",
        "102": "Science Library | mathematics stacks to reading room",
        "103": "Gordon Square • street to archaeology library by stair",
        "104": "20 Bedford Way • reception, Level 4 and Newsam Library",
        "105": "Newsam • three-level study stair",
        "106": "Japanese Garden • terrace to Garden Room",
        "107": "Gordon Street • Student Centre to Institute of Archaeology",
        "108": "Gordon Square • Institute of Archaeology to Bedford Way",
        "109": "Malet Place • Science Library to the Petrie",
        "110": "Petrie • Malet Place to pottery cases",
        "111": "Petrie • pottery to inscriptions",
        "112": "Grant Museum | University Street to the gallery",
        "113": "Grant Museum | From Quagga to Micrarium",
        "114": "Bloomsbury Theatre · Gordon Street to stalls",
        "115": "Bloomsbury Theatre · Foyer to circle",
        "116": "Gower Street • Main Quad, portico and Donaldson",
        "117": "Gower Street • Cruciform to Grant Museum",
        "118": "Gordon Street • Theatre to Student Centre",
        "119": "North Cloisters • Octagon to Jeremy Bentham Room",
        "300": "KLB • Gower Place to the returning stair",
        "301": "KLB • Earth Sciences teaching spaces",
        "302": "KLB • study commons to mineral cases",
        "303": "Wilkins • North Cloisters to Physics",
        "304": "Gower Place • Kathleen Lonsdale to Physics",
        "305": "Physics • Gower Court through the E gallery",
        "306": "Physics • E gallery to study tables",
        "307": "Physics • staircase and practical laboratory",
        "308": "Slade • the Quad to the sculpture studio",
        "309": "Slade • exhibition to the studio mezzanine",
        "310": "Gordon’s Café • browse, order and collect",
        "311": "Phineas • stage to sports lounge",
        "312": "Students’ Union • 25 Gordon Street to The Hanger",
        "313": "Students’ Union • main entrance to Gordon’s Café",
        "314": "Students’ Union • Gordon Street to Phineas on level 3",
        "315": "The Huntley • booths to upstairs lounge",
        "316": "The Huntley • upstairs tables",
        "317": "The Huntley • snug and main bar",
        "318": "Students’ Union • George Farha Café and takeaway counter",
        "319": "Students’ Union • Gower Street to the Huntley",
        "320": "Students’ Union • Gower Street to Mully’s basement stage",
        "321": "Bartlett | Gordon Street to a design studio",
        "322": "Bartlett | The exhibition gallery",
        "323": "Bartlett | Social stair to the sixth floor",
        "324": "SSEES | Taviton Street to the first-floor collections",
        "325": "SSEES | Lower-ground reading below the lightwell",
        "326": "SSEES | Brick stair to the lightwell gallery",
        "327": "Endsleigh Gardens | From the Bartlett to Taviton Street",
        "328": "Bartlett Library | Upper Woburn Place to the rear windows",
        "329": "Bartlett Library | From the collection to the journals room",
        "330": "Waterstones • Gower Street to Dillons coffee",
        "331": "Dillons • through the Gower Street shop door",
        "332": "Waterstones • new writing to Malet Street",
        "333": "Gower Street • the hotel terrace",
        "334": "Engineering • Malet Place to Roberts 106",
        "335": "Engineering Café • between the benches",
        "336": "Roberts 106 • climbing the central aisle",
        "337": "Institute of Making • Materials Library and worktables",
        "338": "Malet Place • Engineering to the Materials Library",
        "339": "Anatomy • oak-panelled entrance hall",
        "340": "Darwin Walk • Malet Place to B40",
        "341": "Darwin B40 • down the stepped aisle",
        "342": "Malet Place • Engineering to the Science Library",
        "343": "South Quadrangle • through the barrel vault to Malet Place",
        "344": "Medical Sciences • up the double stair",
        "345": "Medical Sciences • terrazzo hall to first floor",
        "346": "Medical Sciences • from the ground gallery to G46",
        "347": "Medical Sciences • the gallery at 131",
        "348": "A V Hill • 131 to the upper benches",
        "349": "South Quad • Learning Hub theatre 01",
        "350": "Print Room Café • South Quad to the counter",
        "351": "Foster Court • Malet Place through to the clock",
        "352": "Foster Court • covered way to seminar 114",
        "353": "Gower Street • South Gate to Foster Court 114",
        "354": "Foster Quad • Lankester G01",
        "355": "Medawar • the passage to Henry Morley",
        "356": "Huxley Court • South Quad to the MRC",
        "357": "Huxley Court • MRC and the garden gate",
        "358": "Torrington Place • steps to the G09 seminar",
        "359": "Mullard House • street to lecture theatre B17",
        "360": "Lecture theatre B17 • along both aisles",
        "361": "Tottenham Court Road • No. 188",
        "362": "Torrington Place • Gower Street to B17",
        "363": "Mullard House • Tottenham Court Road to reception",
        "364": "Paul O’Gorman Building • steps into the foyer",
        "365": "Chenies Mews • Torrington Place to Huntley Street",
        "366": "Huntley Street • Gordon Mansions to the Grant Museum",
        "367": "Howland Street • entrance, five windows and Cleveland Street pocket park",
        "368": "Charlotte Street • Bedford Passage to Astor College reception",
        "369": "Astor College • stair to common room and birch courtyard",
        "370": "20 Maple Street • steps to the reception desk",
        "371": "London Block • reception to the games room",
        "372": "Ramsay Hall • down to the dining hall",
        "373": "London Block • from Maple Street to a study bedroom",
        "374": "Ramsay Hall • shared kitchen",
        "375": "Ian Baker House • the courtyard and library",
        "376": "Ramsay Hall • computer study",
        "377": "Ramsay Hall • the music room",
        "378": "Hertford Place • the old quadrangle",
        "379": "University Street • Grant Museum to 20 Maple Street",
        "380": "Maple Street • The Court to Ramsay Hall",
        "381": "Fitzroy Street • the hostel and the corner block",
        "382": "Laws • common room to Student Hub and seminar",
        "383": "Faculty of Laws • portico to Moot Court",
        "384": "Bentham House • study booths",
        "385": "Economics • portico to research area",
        "386": "Economics • departmental reception",
        "387": "Drayton House • lower-ground teaching",
        "388": "Economics • common room",
        "389": "Gordon House • Classics",
        "390": "Gordon House • council chamber",
        "391": "Gordon House • third-floor wellbeing space",
        "392": "Chemistry • Gordon Street to G20",
        "393": "Chemistry • XLG2 to the front",
        "394": "Chemistry • XLG1 upper lobby",
        "395": "Gordon Street • from the Union to the Bartlett",
        "396": "Gordon Street • from the Bartlett to Chemistry",
        "397": "Gordon Street • Chemistry to the Student Centre",
        "398": "Gordon Street • crossing to Gordon House",
        "399": "British Museum • from Great Court to the Reading Room viewing bay",
        "1000": "British Museum • east stair to the restaurant and north bridge",
        "1001": "British Museum • west stair to the restaurant and north bridge",
        "1002": "British Museum • Malet Street, Montague Place and Room 24 to Great Court",
        "1003": "British Museum • Great Court out through the southern portico to Great Russell Street",
        "1004": "British Museum • the Great Russell Street arrival",
        "1005": "Chadwick • from the Quad to G04",
        "1006": "Chadwick • from the gate to Student Information",
        "1007": "Chadwick • Gower Street to G07",
        "1008": "Chadwick • Gower Street to G08",
        "1009": "Chadwick • south stair to 102",
        "1010": "Chadwick • second floor 2.18",
        "1011": "Chadwick • computer teaching 2.23",
        "1012": "North-West Wing • from the Main Quad up the ramp",
        "1013": "North-West Wing • G22 via Gower Street",
        "1014": "North-West Wing • classroom G23",
        "1015": "North-West Wing • five steps to G26",
        "1016": "Geography • pavilion entrance to department",
        "1017": "Geography • teaching and fieldwork",
        "1018": "Geography • stairs to the Drawing Office",
        "1019": "Geography • the common room",
        "1020": "North-West Wing • second floor Astrophysics",
        "1021": "Andrew Huxley • Huxley Court office lobby",
        "1022": "Andrew Huxley • approach from Huxley Court",
        "1023": "Mathematics • Gordon Street to the fourth floor",
        "1024": "Mathematics • fourth floor to the lecture corridor",
        "1025": "Mathematics • lecture theatre 500",
        "1026": "Mathematics • lecture theatre 505",
        "1027": "Mathematics • quiet study and computing",
        "1028": "Mathematics • common room and post",
        "1029": "Mathematics • to the sixth floor office",
        "1030": "Main Library • Donaldson to the law collection",
        "1031": "Flaxman • the gallery circuit",
        "1032": "Main Library • Returns and History stairs",
        "1033": "Main Library • the bridge behind the dome",
        "1034": "Main Library • the wooden stairs to English",
        "1035": "Main Library • book returns and laptop loans",
        "1036": "Main Library • Literature to English",
        "1037": "Main Library • Philosophy to Art",
        "1038": "Main Library • History to Palaeography",
        "1039": "Main Library • Hebrew and Jewish Studies",
        "1040": "Main Library • Ancient History",
        "1041": "Main Library • Hebrew Reading Room",
        "1042": "Main Library • American History",
        "1043": "Main Library • Short loans",
        "1044": "Main Library • the computer cluster",
        "1045": "Main Library • the Scandinavian Reading Room",
        "1046": "Main Library • the German book gallery",
        "1047": "Gustave Tuck • from the History corridor",
        "1048": "Wilkins • North Cloister exhibition",
        "1049": "Wilkins • South Cloister exhibition",
        "1050": "Yellow Room • from the Cloisters",
        "1051": "Haldane Room • from the Cloisters",
        "1052": "Rajani Room • from the Cloisters",
        "1053": "Blue Room • from the Cloisters",
        "1054": "Garden Room • north-west windows and lobby",
        "1055": "Wilkins • the Whistler Room",
        "1056": "Jeremy Bentham Room • the lectern",
        "1057": "UCL Art Museum • from South Junction to G17",
        "1058": "Harrie Massey | middle doors to the front row",
        "1059": "Harrie Massey | demonstration and momentum wheel",
        "1060": "Harrie Massey | up the curved tiers",
        "1061": "Physics | level D to level C",
        "1062": "Physics | level C to level B",
        "1063": "Physics | level B to level A",
        "1064": "Physics | through the teaching floors to A1/3",
        "1065": "Physics A1/3 | oak benches",
        "1066": "Physics A1/3 | from door to lecturer",
        "1067": "Physics | A13 common room",
        "1068": "Physics | C teaching lab and electronics",
        "1069": "Physics | C teaching lab and electronics | from the west aisle",
        "1070": "Physics | B teaching lab and project work",
        "1071": "Physics | B teaching lab and project work | from the west aisle",
        "1072": "Physics | teaching collection outside Lab 1",
        "1073": "Physics | lab from the D display",
        "1074": "Physics E | Wilkins corridor to E15",
        "1075": "Physics E | lift lobby to the departmental office",
        "1076": "Physics E3 and E7 | from the board to the gallery",
        "1077": "Mathematics | floor 6 to floor 7",
        "1078": "Mathematics | floor 7 to floor 8",
        "1079": "Mathematics | fourth floor gallery",
        "1080": "Mathematics | twenty PhD desks",
        "1081": "Mathematics | AV tutorial and the saddle surface",
        "1082": "Mathematics | staff and PhD common room",
        "1083": "Mathematics 502 | student mail to the window",
        "1084": "Mathematics 503 | quiet room and library",
        "1085": "Mathematics 606 | staff tea",
        "1086": "Mathematics | office reception and model",
        "1087": "Mathematics 706 | seminar and trefoil",
        "1088": "Mathematics 707 | postgraduate group work",
        "1089": "Mathematics | between 706 and 707",
        "1090": "Mathematics | tutorial under the eaves",
        "1091": "Mathematics | top-floor study to the dormer",
        "1092": "Physics | Gower Court to 25 Gordon Street",
        "1093": "Physics | from the E gallery to Harrie Massey",
        "1094": "Advice Service | Gordon Street to reception",
        "1095": "Advice Service | visitor seating by the corner bay",
        "1096": "Advice Service | waiting area and meeting room doors",
        "1097": "Volunteering | one flight from the Advice Service",
        "1098": "Volunteering | shared resources and briefing table",
        "1099": "Volunteering | between the tables and the corner bay",
        "1100": "Volunteering | Social Impact and volunteering sessions",
        "1101": "KLB | covered passage from Physics",
        "1102": "Housman Room | ASCR from the covered passage",
        "1103": "Housman Room | from the North Junction to the bar",
        "1104": "Housman Room | periodicals and Jeffery tables",
        "1105": "Housman Room | dining alcove",
        "1106": "KLB | from the passage to the imperial stair",
        "1107": "KLB | first floor to Teaching Laboratory 1",
        "1108": "KLB | G01 and the geological collections",
        "1109": "KLB | G01 discussion area",
        "1110": "KLB | G25 Natural Sciences from the Wilkins link",
        "1111": "KLB | G25 front windows",
        "1112": "KLB | 126 via the six steps",
        "1113": "KLB | teaching laboratory to lecturer position",
        "1114": "KLB | return from the front to the side aisle",
        "1115": "Graduate Hub • from the South Junction",
        "1116": "Graduate Hub • from the Print Room Café",
        "1117": "Graduate Hub • passage to the study room",
        "1118": "Graduate Hub • quiet study and computers",
        "1119": "Graduate Hub • tea point and kitchenette",
        "1120": "Graduate Hub • seminar room and projector",
        "1121": "Wilkins Terrace · North Cloisters to lunch",
        "1122": "Wilkins Terrace · Gordon passage to the lower court",
        "1123": "Wilkins Terrace · Gordon passage to North Cloisters",
        "1124": "Wilkins Terrace · Bentham Room to the covered walk",
        "1125": "Wilkins Refectory · From the cloister to the serving island",
        "1126": "Wilkins Refectory · Along the two aisles",
        "1127": "Wilkins Refectory · From the entrance to the central tables",
        "1128": "Wilkins Refectory · Japanese Garden to the dining hall",
        "1129": "Wilkins Refectory · South lightwell beneath the garden bridge",
        "1130": "TeamUCL Gym • Gordon Street via the Theatre and third-floor reception",
        "1131": "TeamUCL Gym • weights, benches and cardio",
        "1132": "Guilford Street • Institute of Child Health and library",
        "1133": "Child Health Library • shelves, study pod and PC cluster",
        "1134": "23 Queen Square • Library and Archives",
        "1135": "Queen Square Library • desks overlooking the garden",
        "1136": "Queen Square Gardens • south gate to the cross path",
        "1137": "Queen Square Gardens • north circuit",
        "1138": "Queen Square Gardens • west gate to 23 Queen Square",
        "1139": "Brunswick Square • School of Pharmacy and first-floor library",
        "1140": "School of Pharmacy • archive exhibit and book aisles",
        "1141": "Gordon Square • archaeology to the kiosk and Woburn Square",
        "1142": "Gordon Square • from the church gate through the garden",
        "1143": "Woburn Square • across the garden",
        "1144": "Russell Square • from the diagonal to Caffè Tropea",
        "1145": "Russell Square • from the SOAS gate to the fountain",
        "1146": "Russell Square • the fountain and south-east gate",
        "1147": "Russell Square • across the lawn to the Bedford monument",
        "1148": "Byng Place • the transept and Gordon Square",
        "1149": "Institute of the Americas • Gordon Square to room 105",
        "1150": "Gordon Square • link to number 50",
        "1151": "Dr Williams’s Library • historical reconstruction • from Gordon Square to the lecture hall",
        "1152": "Dr Williams’s Library • historical reconstruction • the reading room",
        "1153": "Dr Williams’s Library • historical reconstruction • the gallery",
        "1154": "Thornhaugh Street • from Woburn Square past SOAS to the gallery",
        "1155": "SOAS Gallery • front entrance and Foyle Gallery",
        "1156": "SOAS Gallery • the Japanese roof garden",
        "1157": "SOAS • Torrington Square, Malet Street to the British Museum turn",
        "1158": "Thornhaugh Street • SOAS to Russell Square",
        "1159": "Student Centre | Open lounge and reading steps",
        "1160": "Student Centre | Student Support and Wellbeing",
        "1161": "Student Centre | 2.04 • computing room",
        "1162": "Student Centre | 2.03 • project tables",
        "1163": "Student Centre | 2.07 • north reading tables",
        "1164": "Student Centre | 3.03 • computing and individual study",
        "1165": "Student Centre | Social study at roof level",
        "1166": "Student Centre | B1 • from the landing to B1.01",
        "1167": "Science Library | atrium and computing gallery",
        "1168": "Science Library | Pods and postgraduate study",
        "1169": "Science Library | Graduates • first floor reading",
        "1170": "Science Library | Medicine and anatomy",
        "1171": "Science Library | De Morgan and Massey",
        "1172": "Science Library | Graduate computing suite",
        "1173": "Science Library | Graduate seminar room",
        "1174": "Science Library | Research Grid • booths",
        "1175": "Archaeology | Gordon Square to Leventis and G6",
        "1176": "Archaeology | G6 rear landing to lectern",
        "1177": "Archaeology | second-floor stair to 209",
        "1178": "Archaeology | library door to 505",
        "1179": "Archaeology | aisle to 506",
        "1180": "Archaeology | aisle to Kenyon Study Room",
        "1181": "Archaeology | collections to adjustable desks",
        "1182": "IOE Café | Bedford Way to the café",
        "1183": "IOE | Thornhaugh Street to Canteen on the Concourse",
        "1184": "IOE | market to Level 4 and Newsam entrance",
        "1185": "The Institute Bar | Thornhaugh Street to the roof terrace",
        "1186": "The Institute Bar | kitchen, counter and sofas",
        "1187": "The Institute Bar | through to the pool table",
        "1188": "Newsam | Help Point and the teaching collections",
        "1189": "Newsam | Learning pods A to G",
        "1190": "Newsam | Children’s Book Corner to group study",
        "1191": "Newsam | Main Education and dissertations",
        "1192": "Newsam | Open PC desks to journal stacks",
        "1193": "IOE | Bedford Way to the upper library balcony",
        "1194": "Japanese Garden • South Cloisters to the Lower Refectory turn",
        "1195": "Japanese Garden • Japan Monument and the Garden Room",
        "1196": "Japanese Garden • Upper terrace, the four steps and cherry seats",
        "1197": "Cruciform • ramp and porch",
        "1198": "Cruciform • eight steps to the tiled gallery",
        "1199": "Cruciform • Foyer stair to 102",
        "1200": "Cruciform • seminar room 101",
        "1201": "Cruciform • second return to room 201",
        "1202": "Cruciform • B304 from the former wards",
        "1203": "Cruciform • B304 across the front",
        "1204": "Cruciform • B404 centre aisle",
        "1205": "Cruciform • from the Hub to the theatres",
        "1206": "Cruciform • reading room via the central gallery",
        "1207": "Cruciform • glass seminar rooms",
        "1208": "Bloomsbury Café • the window seats and side entrance",
        "1209": "Bloomsbury Studio • street to the black box",
        "1210": "Gordon Street • café stair and Wilkins Terrace link",
        "1211": "Bloomsbury Theatre • side stair to the Terrace link",
        "1212": "Bloomsbury Café • from the bar to the Terrace passage",
        "1213": "Bloomsbury Theatre • six steps to the curtain call",
        "1214": "Euston Square • the commute to Main Library",
        "1215": "Bloomsbury Theatre • down into the orchestra pit",
        "PN": "Wilkins • Main Quad to North Cloister via the exhibition doors",
        "PS": "Wilkins • Main Quad to South Cloister via the exhibition doors",
    },
    "Ec": {
        "1": "Marshgate • Atrium and Gaia",
        "3": "Marshgate • from Thornton Bridge",
        "4": "One Pool Street • arrival",
        "5": "A campus across water",
        "8": "Site plan • north",
        "10": "Marshgate • The double doors",
        "11": "Marshgate • Reception",
        "12": "Marshgate • Public art in the concrete court",
        "15": "Marshgate • Coffee by the river",
        "16": "Marshgate • Community Classroom",
        "20": "East Library • entrance from the escalator",
        "21": "East Library • Help Desk",
        "23": "East Library • two-storey reading room",
        "25": "East Library • quiet desks",
        "26": "Marshgate • Refectory",
        "27": "Marshgate • Across the river",
        "30": "Marshgate • Teaching Room 303",
        "31": "Marshgate • Teaching Room 304",
        "34": "Marshgate • Project Space entrance",
        "35": "Marshgate • The tables",
        "37": "Marshgate • Design Studio",
        "38": "Marshgate • Gaia from the bridge",
        "48": "Terrace • Project Space",
        "49": "UCL East • two sites from the Aquatics Centre",
        "52": "One Pool Street · north entrance",
        "59": "One Pool Street · café windows",
        "62": "One Pool Street reception",
        "63": "Round half landing",
        "65": "Atrium from the ground",
        "66": "Urban Room",
        "67": "Memory Workshop",
        "68": "One Pool Street Café",
        "69": "Slade Studio • East",
        "70": "Lower ground • four steps",
        "71": "OPS Learning Hub",
        "72": "Upper landing and desk booths",
        "73": "UCL East Cinema",
        "74": "Community screenings",
        "75": "Cinema aisle",
        "76": "OPS Teaching Room 2",
        "77": "Atrium circulation",
        "78": "Roof garden",
        "79": "Garden lab",
        "81": "Accommodation Office",
        "82": "Common room",
        "84": "A sample bedroom",
        "85": "Kitchen in a corner bay",
        "87": "Raised beds",
        "201": "Marshgate • Lecture Theatre",
        "204": "Olympic Park • the wave roof",
        "205": "Olympic Park • past the stadium",
        "206": "UCL East • across the rooftops",
    },
    "Er": {
        "90": "Thornton Bridge • Marshgate to One Pool Street",
        "91": "Iron Bridge • towards Marshgate",
        "92": "Marshgate | river entrance",
        "93": "One Pool Street · north forecourt",
        "94": "Marshgate | into the atrium",
        "95": "Marshgate | reception and the Community Classroom",
        "96": "Marshgate | café",
        "97": "Marshgate | to the First Floor Galleries",
        "98": "Marshgate | lower escalators",
        "99": "Marshgate | from the rear entrance",
        "100": "Marshgate | from the west entrance",
        "101": "Marshgate | East Library and the help point",
        "102": "Marshgate | between the library levels",
        "103": "Marshgate | the quiet study carrels",
        "104": "Marshgate | Project Space to north terrace",
        "105": "Marshgate | refectory at Level 2",
        "106": "Marshgate | the East Balcony",
        "107": "Marshgate | upper escalators and Project Space",
        "108": "Marshgate | bridge to the Design Studio",
        "109": "Marshgate | media corridor via the Project Space stair",
        "110": "Marshgate | from the library gallery to 303",
        "111": "Marshgate | from the library gallery to 304",
        "112": "Marshgate | gallery to Lecture Theatre",
        "113": "One Pool Street | inside the atrium",
        "114": "One Pool Street | Urban Room and Memory Workshop",
        "115": "One Pool Street | atrium to Café",
        "116": "One Pool Street | past the workshops to Slade Studio",
        "117": "One Pool Street | atrium stair to Learning Hub",
        "118": "One Pool Street | ground to lower lobby",
        "119": "One Pool Street | upper stair",
        "120": "One Pool Street | terrace stair",
        "121": "One Pool Street | Community Cinema lower aisle",
        "122": "One Pool Street | Cinema steps and upper exit",
        "123": "One Pool Street | Community Cinema upper aisle",
        "124": "One Pool Street | Learning Hub",
        "125": "One Pool Street | Teaching Room 2",
        "126": "One Pool Street | study booths by the atrium",
        "127": "One Pool Street | garden to Tower 1",
        "128": "One Pool Street | Accommodation Office",
        "129": "One Pool Street | terrace to Tower 2 common room",
        "130": "One Pool Street | sample residential landing",
        "131": "One Pool Street | student bedroom study",
        "132": "One Pool Street | shared kitchen",
        "133": "Waterworks River | from promenade into Marshgate",
        "134": "Waterworks River | footbridge into One Pool Street",
        "135": "UCL East | atrium to atrium",
        "136": "UCL East | along the river to East Library",
    },
}


def require(test, message):
    if not test:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "重复的 JSON 键 " + k)
        result[k] = v
    return result


def read(path):
    return json.loads(path.read_text("utf-8"), object_pairs_hook=unique)


def rel(path):
    return Path(os.path.relpath(path, BASE)).as_posix()


def xyz(a):
    require(len(a) == 3 and all(math.isfinite(x) for x in a), f"非法坐标 {a}")
    return [round(x, 5) for x in a]


def legacy_titles():
    """Read the older static registry as a literal, without importing Blender."""
    tree = ast.parse(LEGACY.read_text("utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "CAMS" for t in node.targets):
            return {i: camera[0] for i, camera in enumerate(ast.literal_eval(node.value), 1)
                    if i not in (11, 21, 28)}
    raise ValueError(f"找不到 CAMS 列表 {LEGACY}")


def nearest(eye, points):
    """Closest point on raw control polyline. Not an animation frame or a visibility test."""
    cumulative = 0.0
    best = (float("inf"), 0)
    for a, b in zip(points, points[1:]):
        v = [end - start for start, end in zip(a, b)]
        n2 = sum(d*d for d in v)
        if not n2:
            continue
        t = sum((x-p)*d for x, p, d in zip(eye, a, v)) / n2
        u = min(1.0, max(0.0, t))
        d2 = sum((x - p - u*d)**2 for x, p, d in zip(eye, a, v))
        length = n2**.5
        best = min(best, (d2, cumulative + u*length))
        cumulative += length
    require(cumulative > 0, "路径仅含重复控制点")
    return best[0]**.5, best[1]


class Scene:
    """Join names and geometry to the audit of this exact build, with no ID fallback."""
    def __init__(self, campus, path):
        raw = read(path)
        sibling = path.with_name(path.stem + "_walk.json")
        audit = read(sibling) if sibling.exists() else None
        self.campus = campus
        self.tag = "A" if campus == MAIN else "E"
        self.partial = campus == MAIN and raw["name"] == "Rain19" and "cornice" not in raw["modules"]
        self.pending = read(DOORS) if self.partial else {}
        self.views = defaultdict(list)
        self.routes = {}
        self.points = raw["routes"]
        self.manual = set()
        self.issued = set()
        self.selected = {"c": set(), "r": set()}
        self.has_audit = audit is not None
        digest = raw.get("sha256")
        require(digest and re.fullmatch("[0-9a-f]{64}", digest), f"缺工程 SHA-256 {path}")
        require(self.points and self.points.keys() == raw["tracks"].keys(), f"缺路线或录制记录 {path}")
        if audit is not None:
            require(digest == audit["sha256"], f"工程与复核摘要不一致 {sibling}")
            require(audit["traces"].keys() == self.points.keys(), f"复核的路线名不一致 {sibling}")
        shots = audit["shots"] if audit is not None else {}
        self.shots = shots
        cameras = {int(k): cam for k, cam in raw["cameras"].items()}
        require(len(cameras) == len(raw["cameras"]), "相机编号重复")
        if campus == MAIN:
            for i, title in legacy_titles().items():
                if i in cameras:
                    require(cameras[i]["name"] == title, f"基础相机编号冲突 {i}")
                else:
                    self.manual.add(i)
                    cameras[i] = {"name": title}
        for i, cam in cameras.items():
            self.claim(i)
            title = cam["name"]
            self.views[title].append((i, cam))
            if i not in self.manual:
                xyz(cam["eye"])
                xyz(cam["target"])
                require(cam["lens"] > 0, f"相机缺焦距 {i}")
            if audit is not None:
                require(str(i) in shots, f"静态机位未列入同版本复核 {i} {title}")
        issues = []
        frames = 0
        for title, track in raw["tracks"].items():
            i = track["id"]
            self.claim(i)
            points = self.points[title]
            count = track["frames"]
            length = track["length"]
            require(count > 0 and length > 0 and len(points) >= 2, "无效路线 " + title)
            for p in points:
                xyz(p)
            frames += count
            trace = audit["traces"][title] if audit is not None else None
            row = dict(id=i, name=title, frames=count, length_m=length,
                       first_eye=xyz(points[0]), last_eye=xyz(points[-1]), status="registered")
            if trace is not None:
                require(count == trace["frames"], f"帧数不符 {title}")
                kinds = Counter(flag["type"] for flag in trace["flags"])
                row.update(status="flagged" if kinds else "checked", flags=len(trace["flags"]))
                if kinds:
                    issues.append(dict(id=i, name=title, flags=row["flags"], types=dict(sorted(kinds.items()))))
            self.routes[title] = row
        if audit is not None:
            require(frames == audit["sample_count"], f"总帧数不符 {sibling}")
            require(sum(i["flags"] for i in issues) == audit["events"], f"提示数量不符 {sibling}")
        self.info = dict(scene=raw["name"], log=rel(path), scene_sha256=digest,
                         walk_audit=rel(sibling) if audit is not None else None,
                         tracks=len(self.routes), frames=frames, flagged=sorted(issues, key=lambda x: x["id"]))

    def claim(self, i):
        require(isinstance(i, int) and i > 0 and i not in self.issued, f"{self.campus} 编号重复或无效 {i}")
        self.issued.add(i)

    def resolve(self, kind, key, name=None):
        if name is None:
            name = KEYS[self.tag + kind][key]
        if kind == "c":
            candidates = self.views.get(name, [])
            if self.tag == "A" and key in OCTAGON and len(candidates) > 1:
                # Do not exchange front/side views even if their numerical IDs swap.
                candidates = [(i, c) for i, c in candidates if
                              sum((x-y)**2 for x, y in zip(c["eye"], OCTAGON[key])) < .25**2]
            if candidates:
                require(len(candidates) == 1, "相机重名未能判别 " + name)
                i, cam = candidates[0]
                self.selected[kind].add(i)
                view = dict(id=i, name=name, status="checked" if self.has_audit else "registered")
                if i in self.manual:
                    view["registry"] = rel(LEGACY)
                else:
                    view.update(eye=xyz(cam["eye"]), target=xyz(cam["target"]), lens_mm=cam["lens"])
                return view
        elif name in self.routes:
            row = self.routes[name].copy()
            self.selected[kind].add(row["id"])
            return row
        if self.partial and key and key.startswith("P"):
            if kind == "c":
                require(any(c["name"] == name for c in self.pending["cameras"].values()),
                        "中门局部测试无此机位 " + name)
            else:
                require(name in self.pending["walk"] and name in self.pending["routes"], "中门局部测试无此路线 " + name)
            return dict(id=None, name=name, status="local_test_only")
        raise ValueError(f"{self.campus} 缺少机位或路线 {name}。请按标题核对新日志。")

    def entries(self, kind, tokens):
        present, pending = [], []
        if tokens != "-":
            for token in tokens.split():
                item = self.resolve(kind, token.lstrip("~"))
                if kind == "r":
                    item["nearby_only"] = token.startswith("~")
                if item["id"] is None:
                    pending.append(item["name"])
                else:
                    present.append(item)
        require(len({p["id"] for p in present}) == len(present), f"同一行重复引用 {tokens}")
        return present, pending


def portals(scene):
    results = []
    for slug, (side, route, *views) in PORTALS.items():
        item = scene.resolve("r", route)
        cams, pending = scene.entries("c", " ".join(views))
        require((not pending and item["id"] is not None) or
                (not cams and item["id"] is None), "中门机位与路线分属不同版本 " + side)
        row = dict(place=slug, label=side, route=item, camera_ids=[c["id"] for c in cams])
        if item["id"] is None:
            trace = scene.pending["walk"][item["name"]]
            row.update(local_check=rel(DOORS), test_frames=trace["frames"], test_metres=trace["metres"])
        results.append(row)
    return results


def closest_view(row, scene):
    # Only match a camera whose subject was manually verified for this row.
    candidates = []
    for view in row["cameras"]:
        if "eye" not in view:
            continue
        for walk in row["routes"]:
            if walk["nearby_only"] or walk["status"] != "checked":
                continue
            dist, offset = nearest(view["eye"], scene.points[walk["name"]])
            candidates.append((dist, view["id"], walk["id"], offset))
    if not candidates:
        return None
    dist, i, j, offset = min(candidates)
    return dict(camera_id=i, route_id=j, distance_m=round(dist, 3), along_polyline_m=round(offset, 3))


def tourlist(scenes):
    tours = []
    for campus, label, route_keys in TOURS:
        scene = scenes[campus]
        segs = [scene.resolve("r", k) for k in route_keys.split()]
        points = [scene.points[s["name"]] for s in segs]
        gaps = [sum((x-y)**2 for x, y in zip(x_path[-1], y_path[0]))**.5
                for x_path, y_path in zip(points, points[1:])]
        status = "checked" if max(gaps) < .001 and all(s["status"] == "checked" for s in segs) else "review"
        tours.append(dict(campus=campus, label=label, route_ids=[s["id"] for s in segs],
                          length_m=round(sum(s["length_m"] for s in segs), 1),
                          max_gap_m=round(max(gaps), 5), status=status))
    return tours


def compile_index(main, east):
    scenes = {MAIN: Scene(MAIN, main), EAST: Scene(EAST, east)}
    source_text = {}
    sections, places, used = {}, [], set()
    group = None
    for line in ROWS.splitlines():
        if line.startswith("@"):
            group, name = line[1:].split(" ", 1)
            require(group not in sections, "重复章节 " + group)
            sections[group] = name
            continue
        key, label, access, cams, routes, src, reach, fact, gap, photo = line.split("|")
        require(key and key not in used and group, "地点名重复 " + key)
        used.add(key)
        scene = scenes[EAST if group == "J" else MAIN]
        path, url = CITATIONS[src]
        if path not in source_text:
            source_text[path] = (BASE / path).read_text("utf-8")
        require(url.startswith("https://") and url in source_text[path], f"原始出处与本地笔记不符 {path} {url}")
        views, p_views = scene.entries("c", cams)
        for name in STUDIES.get(key, ()):
            if name in scene.views:
                views.append(scene.resolve("c", None, name))
        walks, p_walks = scene.entries("r", routes)
        require(views, "缺实用机位 " + key)
        require(walks or access == "V", "缺路线 " + key)
        require(fact[0] in EVIDENCE and access in STATES, f"分类错误 {key}")
        selected = next((t["id"] for t in walks if not t["nearby_only"] and t["status"] == "checked"), None)
        record = dict(key=key, label=label, group=group, campus=scene.campus, scope=STATES[access],
                      entry_and_spaces=reach, evidence=fact[0], observed=fact[1:], limits=gap, field_view=photo,
                      note=path, source=url, cameras=views, routes=walks, suggested_camera=views[0]["id"],
                      suggested_checked_walk=selected)
        if p_views or p_walks:
            record["local_test_only"] = dict(cameras=p_views, routes=p_walks)
        record["closest_checked_pair"] = closest_view(record, scene)
        places.append(record)
    doors = portals(scenes[MAIN])
    tours = tourlist(scenes)
    for scene in scenes.values():
        scene.info.update(cited_cameras=len(scene.selected["c"]), cited_tracks=len(scene.selected["r"]),
                          uncited_tracks=[{"id": t["id"], "name": title}
                                          for title, t in scene.routes.items() if t["id"] not in scene.selected["r"]])
    return dict(schema="ucl.access/1", sections=sections, evidence=EVIDENCE,
                scenes={s.campus: s.info for s in scenes.values()},
                scope="场景探索记录。编号仅在各自工程中有效。室内均为局部。不可作现场通行、权限或测量依据。",
                fieldwork="只在允许公开拍摄的场所记录空场建筑细节。避开人员、屏幕、档案、住宅内部、医疗科研区与安全设施。",
                coordinates="各场景独立米制坐标。closest_checked_pair 为本行候选静态机位眼点与已复核直达路线控制折线的最近组合。不能判断遮挡、实际可走距离或时间帧。",
                provenance="log、walk_audit、registry、local_check、note 路径均相对 20_London。checked 仅指同场景 SHA 的记录中有机位或零提示路线。registered 仅登记。flagged 需复核。local_test_only 仅有分部测试。",
                portals=doors, tours=tours, places=places)


def md(source):
    return os.path.relpath(BASE / source, DOCS).replace(os.sep, "/").replace(" ", "%20")


def mark(item):
    prefix = "邻" if item.get("nearby_only") else ""
    suffix = {"flagged": "⚠", "registered": "?", "checked": ""}[item["status"]]
    return f"{prefix}{item['id']}{suffix}"


def markdown(data):
    out = []
    add = out.append
    all_places = data["places"]
    by_id = {p["key"]: p for p in all_places}
    scenes = data["scenes"]
    add("# UCL 校园模型 · 去哪里，能走多远")
    add("")
    add(f"下列 {len(all_places)} 条记录按空间拆分，同一栋楼可能有多个条目。**所有室内均为局部复原**。"
        "所列路线只在模型中成立。场地的现实开放条件、楼层高差和无障碍通行请另查校方公告。")
    add("")
    add("先选工程，再选编号。Bloomsbury 使用 Blender 内置的 **00 • UCL Studio.py**，"
        "UCL East 使用 **00 • View.py**。在对应文本中把 CAMERA 设为所选编号再运行。"
        "也可在 Outliner 里直接选相机。**CAM 看静态画面，路线号用于播放时间线**。"
        "两个工程的编号彼此独立，不能从一处直接走到另一处。英国楼层 G 表示地面层，1 表示上一层。")
    add("")
    add(" · ".join(f"[{g}　{title}](#area-{g.lower()})" for g, title in data["sections"].items()))
    add("")
    add("## 第一次打开时")
    add("")
    add("| 想看什么 | 工程 | 先看 CAM | 试走路线 |")
    add("|---|---|---|---|")
    for key, title in [
        ("quad", "从校门上台阶，经 Flaxman 进入 Donaldson"),
        ("maths", "25 Gordon Street 学生会至数学系四层"),
        ("massey", "Physics 教学廊至 E28 讲堂"),
        ("jbr", "Octagon 至 Jeremy Bentham Room"),
        ("garden-room", "从日本花园到 Garden Room"),
        ("student-centre", "Student Centre 街口至日本花园"),
        ("science", "Science Library 入口至 Research Grid"),
        ("arch-library", "考古学院街口至五层图书馆"),
        ("refectory", "回廊至主食堂供餐台"),
        ("huntley", "Gower Street 至 The Huntley"),
        ("phineas", "学生会至三层 Phineas"),
        ("theatre", "Gordon Street 至剧院主层座席"),
        ("east", "跨河串联两座中庭"),
        ("east-library", "河岸至 East Library"),
    ]:
        row = by_id[key]
        # Explicit route titles for the two through-walks, not fixed numbers.
        if key in ("east", "east-library"):
            pick = KEYS["Er"]["135" if key == "east" else "136"]
            track = next(t for t in row["routes"] if t["name"] == pick)
        else:
            track = row["routes"][0]
        visit = mark(track) if track["status"] == "checked" else "待复核，请先用静态机位"
        add(f"| [{title}](#area-{row['group'].lower()}) | {row['campus']} | {mark(row['cameras'][0])} | {visit} |")
    add("")
    add("## 按顺序切换路线")
    add("")
    add("下表只列有同版复核、各段均无提示、相邻控制点首尾间距小于 1 毫米的组合。"
        "距离为日志中各段长度之和。每段需要单独选取，切换时朝向和镜头速度可能改变。")
    add("")
    add("| 工程 | 行程 | 依次选择路线号 | 约长 |")
    add("|---|---|---|---|")
    for tour in data["tours"]:
        if tour["status"] == "checked":
            ids = " → ".join(str(v) for v in tour["route_ids"])
            add(f"| {tour['campus']} | {tour['label']} | {ids} | {tour['length_m']:.1f} 米 |")
    add("")
    add("## 读表与复核")
    add("")
    add("- **多层局部**表示能探索不同高度的主要楼层或平台，可能分段提供。**局部室内**可进入列出的房间或片段。"
        "**历史室内**按早期材料复原。**外观**和**远景**不设参观内室。**室外步行**可在所示路段或平台移动。")
    add("- **A** 有校方、正式记录或测量支持，**B** 有多项资料相互印证，**C** 从照片比例、用途或相邻构件推断，"
        "**D** 表示仅有占位。字母只适用于紧随其后的特征。每行的“待核或省略”同时列出估算、未覆盖或会变动之处。"
        "研究笔记保留完整依据，外链选取其中一项。记录以地点为单位，重叠路线不作总里程相加。")
    add("- 每行选取能看清该处的近旁机位，路线号为独立片段，通常不必依次播放。"
        "**邻**表示仅在附近经过，**⚠** 表示该路线有间隙或遮挡提示，**?** 表示仅登记，尚无同版复核。"
        "无后缀的静态机位在复核记录中存在，无后缀的路线在逐帧记录中未触发提示。"
        "检测针对几何位置，不能保证每帧构图、材质或细节与实景相同。")
    add("")
    add("| 工程对应的日志 | 本页引用的静态机位与路线 | 全工程步行复核 |")
    add("|---|---|---|")
    for campus, info in scenes.items():
        path = info["walk_audit"]
        result = ("尚无同版复核记录" if not path else
                  f"[{info['tracks']} 条共 {info['frames']:,} 帧]({md(path)})，{len(info['flagged'])} 条有提示")
        add(f"| {campus} · [{info['scene']}]({md(info['log'])}) | {info['cited_cameras']} 个机位，"
            f"{info['cited_tracks']} 条路线 | {result} |")
    add("")
    for campus, info in scenes.items():
        if info["uncited_tracks"]:
            add(f"**{campus}** 有 {len(info['uncited_tracks'])} 条新增路线尚未归入地点，详见结构化记录中的 uncited_tracks。")
            add("")
        if info["flagged"]:
            add(f"**{campus} 建议先看同名地点的静态机位或无提示路线。** "
                "下列数字分别是路线编号与复核触发次数。")
            add("")
            for e in info["flagged"]:
                add(f"- {e['id']}　{e['name']}，{e['flags']} 次")
            add("")
    add("### Wilkins 两个新增中门")
    add("")
    add("站在 Main Quad 面向主楼，左侧为北，右侧为南。两个中门分别通过小桥与内部斜坡通往展览段。"
        "门的外观有实景比对，内坡和门槛高差为拟合。[局部几何与照片依据](cornice.md) · [门洞与走线剖面](cornice_walk.jpg)")
    add("")
    add("| 方向 | 由庭院进门的路线 | CAM 与当前状态 |")
    add("|---|---|---|")
    for door in data["portals"]:
        route = door["route"]
        if route["id"] is None:
            start = f"[分部检查]({md(door['local_check'])})约 {door['test_metres']:.1f} 米，{door['test_frames']} 帧"
            ids = "该版总装未登记，不分配机位或路线号"
        else:
            start = "路线 " + mark(route)
            current = {c["id"]: c for c in by_id[door["place"]]["cameras"]}
            ids = "CAM " + "、".join(mark(current[i]) for i in door["camera_ids"])
        add(f"| {door['label']} | {route['name']}<br>{start} | {ids} |")
    add("")
    if any(d["route"]["id"] is None for d in data["portals"]):
        add("此版主校区索引沿用原端门。中门、新高窗与天窗机位仅在分部检查中存在，下表只列总装已登记的编号。")
        add("")
    add("## 最值得补充的现场资料")
    add("")
    add("优先拍能把相邻空间连起来的少量照片。使用同一焦段，在正常站立高度保持手机水平，"
        "相邻两张保留一根相同的柱、同一扇门或一组地砖作尺度线索。无需购买扫描设备。")
    add("")
    add("1. 在 Main Quad 对正南、北中门，各拍桥面、门槛与檐口。若入口允许公开拍摄，再从内侧回看跨门高差。")
    add("2. 在花园外侧拍 Garden Room 转角窗和门厅，另从 Wilkins Terrace 取 Jeremy Bentham Room 窗列。"
        "这样能同时校正外墙位置和两个室内朝向。")
    add("3. 在 Gower Court 公开步道拍三组蓝门与院口高差。再从 Gordon Street 对街拍 25 号整立面。"
        "有额外许可时，空场拍 Maths 500、505 与 E28 的侧走道和窗侧。")
    add("4. 图书馆最缺各层转角的相对位置。若空场且允许拍摄，优先取 Main Library 的桥与楼梯、"
        "Science Library 的夹层梯口、Archaeology Library 的入口窗列及 IOE 两侧的门厅高差。")
    add("")
    add("**仅限允许公开拍摄的建筑构件。** 无需为补拍进入限制区域。跳过有人的室内场景，避开人脸、"
        "证件、屏幕、档案、个案信息、门禁和安保设施。不要拍摄住宅内部、医疗区、实验研究区、"
        "后台或非公开办公室。不需要登高、使用无人机或拍摄学生私人房间。各行建议都以此前提为限。")
    add("")
    for group, title in data["sections"].items():
        add(f'<a id="area-{group.lower()}"></a>')
        add("")
        add(f"## {group}　{title}")
        add("")
        if group == "J":
            add("本节已切换至 **UCL East**。Waterworks River 是两座楼之间的水道。两岸餐饮点均有独立机位。")
            add("")
        if group == "E":
            add("Wilkins Lower Refectory 为主食堂。另见 [Housman Room](#area-c) 的餐饮区和"
                " [UCL East](#area-j) 的河畔咖啡馆与二层餐厅。茶水点、宿舍食堂、校外餐馆和酒吧分别列出。")
            add("")
        add("| 地点与依据 | 可探索部分 | CAM 与路线 | 对照特征 · 待核或省略 | 许可时的补拍角度 |")
        add("|---|---|---|---|---|")
        for p in all_places:
            if p["group"] != group:
                continue
            views = "、".join(mark(v) for v in p["cameras"])
            tracks = "、".join(mark(t) for t in p["routes"]) or "无专线"
            add(f"| **{p['label']}**<br>[研究]({md(p['note'])}) · [原始资料]({p['source']}) "
                f"| **{p['scope']}**<br>{p['entry_and_spaces']} | CAM {views}<br>路线 {tracks} "
                f"| **{p['evidence']}** {p['observed']}<br>待核或省略　{p['limits']} | {p['field_view']} |")
        add("")
    add("## 更新与交叉检查")
    add("")
    add("[结构化索引](access.json)保留每处机位与路线全名、独立工程标识和核验状态。"
        "有完整坐标时，closest_checked_pair 记录本行候选机位眼点与本行已核直达路线控制折线的最近组合，单位为米。"
        "它仅是空间邻近参考，忽略墙体与视线，不是走路距离或时间帧。未找到合适组合时留空。")
    add("")
    add("在 20_London 目录用 Python 3 运行[更新工具](../tools/access_index.py)，无需启动 Blender。"
        "省略路径时优先选 logs/UCL_011.json，尚未生成时选 Rain19。重新生成后再用 --check 比对两个文件。")
    add("")
    add(chr(96)*3 + "sh")
    add("python3 -B tools/access_index.py")
    add("python3 -B tools/access_index.py --check")
    add("python3 -B tools/access_index.py logs/UCL_011.json --dry-run")
    add(chr(96)*3)
    add("")
    add("工具按完整标题匹配，不按旧版数字或登记顺序猜测新编号。相同题名的两张 Octagon 镜头另核对眼点。"
        "基础镜头来自 [04_Scripts 的静态相机表](../../04_Scripts/cameras.py)。"
        "有同名后缀 _walk.json 时，脚本核对两份记录的工程 SHA-256、路线、帧数和提示总数，"
        "不重新计算模型文件摘要或重新执行碰撞测试。--strict 要求全场逐帧记录齐全，所有路线零提示，且两个中门已接入。")
    return "\n".join(out) + "\n"


def atomic_write(path, content):
    if path.is_file() and path.read_bytes() == content:
        return
    with tempfile.NamedTemporaryFile("wb", dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(content)
    try:
        tmp.chmod(0o644)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def locate(arg):
    return arg if arg.is_absolute() or arg.exists() else BASE / arg


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    choose = BASE / "logs/UCL_011.json"
    parser.add_argument("main", nargs="?", type=Path,
                        default=choose if choose.is_file() else BASE / "logs/Rain19.json")
    parser.add_argument("--east", type=Path, default=BASE / "east/logs/UCL_East_002.json")
    parser.add_argument("--strict", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    data = compile_index(locate(args.main), locate(args.east))
    files = {DOCS / "Access.md": markdown(data).encode("utf-8"),
             DOCS / "access.json": (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")}
    pending = sum(d["route"]["id"] is None for d in data["portals"])
    print(f"{len(data['places'])} 个地点或空间，{pending} 个中门仅经分部检查")
    for s in data["scenes"].values():
        state = f"{len(s['flagged'])} 条路线需复核" if s["walk_audit"] else "未找到同版复核记录"
        print(f"{s['scene']}  引用 {s['cited_cameras']} 个机位与 {s['cited_tracks']} 条路线，"
              f"{len(s['uncited_tracks'])} 条未归类，{state}")
        if args.strict:
            require(s["walk_audit"] and not s["flagged"] and not pending, "严格检查未通过")
    if args.check:
        for path, content in files.items():
            require(path.is_file() and content == path.read_bytes(), f"文件需更新 {path}")
    elif not args.dry_run:
        for path, content in files.items():
            atomic_write(path, content)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run())
    except (OSError, KeyError, TypeError, ValueError, SyntaxError, IndexError) as exc:
        sys.exit(f"access_index  {exc}")
