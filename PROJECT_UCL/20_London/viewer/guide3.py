"""Compile a local, indexable guide for the London player. No Blender, no network.

A destination is a hand-picked view, paired where appropriate with an authored
entrance and/or a walking route. Route numbers are assigned at scene assembly,
so these links use distinctive fragments of the original walk titles.
"""
from pathlib import Path
from math import dist, isfinite, radians, cos, sin
import gzip
from unicodedata import normalize, category
import argparse
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
# camera [fallback] / category and access type / title / subtitle / aliases /
# corresponding route / optional entrance. * = its first frame; numeric = camera.
# ~text requests the start of another route. A walk is never inferred from proximity.
TAGS = dict(q='校园', b='图书馆', a='教学', d='餐饮', c='文化', l='生活', s='街区')
KINDS = dict(i='室内选区', o='户外', x='仅外观', v='远景', m='示意内景', h='历史复原')
MAIN = """
297,2|qo|Main Quad|主庭院|quad;main quadrangle;大草坪;主楼;ucl;大门|main quad portico and donaldson|980
40|qo|Wilkins Building|主楼柱廊|portico;柱子;威尔金斯;台阶;wilkins portico|portico to donaldson|297
691,42|bi|Main Library|主图书馆 · Donaldson 阅览室|main;ML;主图;文图;文科图书馆;donaldson library;donaldson reading room;law library;法律;主馆;图书室|main quad portico and donaldson|40
1734|bi|Graduate Hub|南翼 · 研究生学习中心|graduate hub;grad hub;postgraduate hub;研究生中心;研究生自习;研究生学习中心|graduate hub from the south junction|1724
1728|ai|Graduate Hub · Seminar|研讨室与活动隔断|graduate hub seminar;研究生研讨室|seminar room and projector|1724
1736|bi|Graduate Hub · Study Area|研究生学习中心 · 自习与电脑|quiet study area;grad hub study;研究生电脑;研究生自习区|graduate hub quiet study and computers|1724
1725|li|Graduate Hub · Print@UCL|研究生学习中心 · 打印机|print at ucl;print@ucl;graduate printer;研究生打印;打印机|graduate hub from the print room cafe|1722
1731|di|Graduate Hub · Kitchen|热饮区与微波炉|graduate hub kitchen;microwave;研究生茶水间;微波炉|tea point and kitchenette|1724
2604,902,50|qi|Student Centre|学生中心 · 中庭与阅读台阶|SC;student center;study centre;学生活动中心;自习;student support|gordon street to the japanese garden|*
922,56|bi|Science Library|科学图书馆 · 服务台|SL;sci lib;scilib;理图;理科图书馆;science lib;科学馆|malet place to the research grid|*
888,73|bi|Cruciform Hub|十字楼 · 藏书和自习区|cruci;cruciform library;医学图书馆;十字楼图书馆;hub;医图;silent reading;安静自习|silent reading wing|~lodge to collection
2679,1327,89|ci|Bloomsbury Theatre|剧院 · 正厅与舞台|BT;bloomsbury theater;布卢姆斯伯里剧院;剧场;大剧院;theatre;theater|gordon street to stalls|*
1600,1601|di|Lower Refectory|Wilkins · 主楼食堂|refectory;dining hall;Wilkins refectory;canteen;food hall;食堂;主食堂;餐厅;主楼食堂;饭堂;午餐|from the entrance to the central tables|1607
2640,714,45|qi|Jeremy Bentham Room|边沁厅 · Wilkins|JBR;jeremy bentham;边沁室;哲学家;演讲厅|jeremy bentham room from octagon|821
711,46|qi|Garden Room|花园厅 · 临日式庭园|GR;garden;花园房;花园室;音乐厅|garden room from japanese garden|818
956,62|bi|Archaeology Library|考古图书馆 · 5 楼|ioa library;arch library;archaeology lib;考古系图书馆;考古馆|street to archaeology library by stair|*
65|ai|IOE · Institute of Education|教育学院 · 20 Bedford Way|ioe;教育学;bedford;lasdun;贝德福德;师范;institute of education|20 bedford way reception|*
1515,508|di|Phineas|学生会酒吧 · 25 Gordon Street 三楼|phi;phineas bar;phin;union bar;酒吧;菲尼亚斯|gordon street to phineas|*
1501,514|di|The Huntley|学生会酒吧 · Gower Street|huntley;huntley bar;the huntley bar;酒吧;pub;亨特利|gower street to the huntley|*
1514|di|Phineas · Stage|学生会酒吧 · 演出台|phineas stage;phineas DJ;学生会舞台;调音台|stage to sports lounge|~gordon street to phineas
1516,509|di|Phineas · Sports Lounge|学生会酒吧 · 球桌休息区|phineas sports bar;运动酒吧;台球|stage to sports lounge|~gordon street to phineas
969,970,967|di|The Institute Bar|IOE · 酒吧与露台|institute;ioe bar;the institute;酒吧;台球|thornhaugh street to the roof terrace|*
598,582|di|Print Room Café|南庭院 · 咖啡吧|PRC;print room;printroom;印刷室;咖啡店;打印室|print room cafe south quad|581
1331|di|Bloomsbury Café|剧院沿街 · 咖啡馆|BT cafe;bloomsbury cafe;剧院咖啡;union cafe|bloomsbury cafe the window seats|1334
504|di|Gordon’s Café|学生会 · 25 Gordon Street|gordons;gordon cafe;gordons cafe;学生会咖啡|main entrance to gordons cafe|*
1523|di|Gordon’s Café · Food Counter|学生会 · 取餐台|gordons food;gordon food counter;学生会餐台|browse order and collect|~main entrance to gordons cafe
512|di|George Farha Café|Gower Place · 热食吧|GFC;farha;george;takeaway;外卖;早餐|george farha cafe and takeaway|513
518|di|Richard Mully’s|学生会 · 地下酒吧与舞台|mully;mullys;mulleys;richard mullys;酒吧;地下室;open mic|gower street to mullys|*
53|di|Student Centre Café|学生中心 · 花园上方|SC cafe;sc coffee;学生中心咖啡|rising through the atrium|~gordon street to the japanese garden
963|do|Canteen on the Concourse|教育学院 · 露天餐档|canteen;ioe food;食堂;餐厅;午餐;市集|thornhaugh street to canteen|*
962|di|IOE Café|教育学院 · Bedford Way|ioe coffee;教育学院咖啡;早餐|bedford way to the cafe|*
202|di|Engineering Café|Roberts · 工程楼咖啡馆|engineering cafe;roberts cafe;工程咖啡|engineering cafe between|~engineering malet place to roberts
747|di|Ramsay Hall Refectory|拉姆齐宿舍 · 餐厅|ramsay dining hall;refectory;食堂;饭堂;宿舍餐厅|down to the dining hall|~20 maple street steps
790|do|South Café|主庭院 · 户外小桌|observatory cafe;quad coffee;南咖啡;主庭院咖啡
655|di|Caffè Tropea|罗素广场 · 咖啡馆|tropea;russell square cafe;咖啡|from the diagonal to caffe tropea|654
502|li|Students’ Union UCL|学生会 · 25 Gordon Street|SU;uclu;students union;student union;union;25gs;25 gordon street;学生联盟;学生会大楼|gordon street to the hanger|*
1741|li|Advice Service|一楼 · 学生会咨询处接待厅|advice;academic advice;su advice;advice service;advice team;support hub;咨询处;学生咨询;学生会咨询;学业咨询;咨询中心|advice service gordon street to reception|1740
1743|li|Advice Service · Waiting Area|一楼 · 临街等候区|advice waiting;advice lounge;咨询处等候区|visitor seating by the corner bay|1740
1748|li|Advice Service · Public Corridor|一楼 · 会谈室外的公共走廊|public corridor;advice visitor waiting;会谈室外;访客走廊|waiting area and meeting room doors|1740
1751|li|Volunteering|二楼 · 志愿服务接待与共用桌|volunteer;volunteering service;student volunteering;volunteering centre;su volunteering;志愿服务;志愿者;志愿活动;义工;志愿中心|one flight from the advice service|1750
1754|li|Volunteering · Shared Library|二楼 · 项目与资料角|volunteering library;student led projects;资源角;志愿项目|shared resources and briefing table|1750
1755|li|Volunteering · Lounge|二楼 · 志愿服务休闲区|volunteer lounge;volunteering lounge;志愿者休息区|between the tables and the corner bay|1750
1757|li|Social Impact|二楼 · 社会影响项目公共区|social impact;social impact team;社会影响;社会实践;志愿合作|social impact and volunteering sessions|1750
503|li|The Hanger|学生会 · 校园周边店|hanger;su shop;ucl shop;礼品店;纪念品|gordon street to the hanger|*
564|li|TeamUCL Gym|健身房 · 剧院楼上|gym;team ucl;bloomsbury fitness;健身;运动;体育馆|gordon street via the theatre|*
515|di|The Huntley · Lounge|楼上休息区|huntley lounge;壁炉;楼上酒吧|booths to upstairs lounge|~gower street to the huntley
1998|di|The Huntley · Fireplace|楼上 · 111C 奖杯与壁炉|111c;hearth;the huntley fireplace;奖杯墙;酒吧壁炉;奖杯柜|booths to upstairs lounge|~gower street to the huntley
1502|di|The Huntley · Snug|卡座与主吧台|huntley snug;酒吧|snug and main bar|~gower street to the huntley
1342|ci|Bloomsbury Studio|剧院 · 黑匣子小剧场|studio;black box;黑盒;黑匣子;小剧场|street to the black box|*
1300|co|Bloomsbury Theatre · Gordon Street|剧院 · 霓虹灯与入口|theatre entrance;theatre neon;剧院入口;剧院招牌|gordon street to stalls|*
1313|ci|Bloomsbury Theatre · Circle Lounge|剧院 · 楼座休息厅|circle lounge;theatre lounge;楼座休息厅|foyer to circle|1303
1323,79|ci|Bloomsbury Theatre · Circle|剧院 · 楼座|theatre balcony;楼座;二层观众席|foyer to circle|*
1324|ci|Bloomsbury Theatre · Stage|剧院 · 返场与钢琴|curtain call;theatre stage;舞台;钢琴|six steps to the curtain|*
2602|qo|Student Centre · Gordon Street|学生中心 · 戈登街正门|SC street;SC facade;学生中心正门;中心入口;学生中心外墙|gordon street to the japanese garden|*
2605|qi|Student Centre · Rooflight|学生中心 · 中庭天窗|SC rooflight;屋架;采光顶;学生中心天窗|rising through the atrium|2602
2641|qi|Jeremy Bentham Room · Lectern|边沁厅 · 从讲台看向露台|jbr stage;边沁厅讲台;边沁厅拱窗|jeremy bentham room from octagon|821
2643|qi|Bentham · Lift Lobby|威尔金斯楼 · 近边沁厅电梯|jbr lobby;边沁厅门厅;铜色电梯厅|jeremy bentham room from octagon|821
2678|ci|Bloomsbury Theatre · From the stage|剧院 · 台口望向观众席|red seats;curtain call;剧院红座;台口;观众席|gordon street to stalls|*
2081|ci|Bloomsbury Theatre · Orchestra Pit|剧院 · 乐池|pit;pitch;orchestra;orchestra pit;theatre pit;乐池;樂池;下沉乐池;乐队席;乐团;乐池楼梯|down into the orchestra pit|~down into the orchestra pit
2084|ci|Bloomsbury Theatre · Pit keyboard|剧院 · 乐池键盘席|pit keys;keyboard;pit keyboard;keyboard chair;键盘;键盘席;合成器;电子琴;电钢琴;音乐剧|down into the orchestra pit|~down into the orchestra pit
1311|di|Bloomsbury Theatre · Bar|剧院 · 正厅酒吧|interval;theatre bar;剧院酒吧|foyer to circle|1303
1304|ci|Bloomsbury Theatre · Box Office|剧院 · 售票处|box office;购票;剧院门厅|gordon street to stalls|*
856,71|ai|Cruciform Building|十字楼 · 门厅|cruciform;cruci;cruci building;十字楼;医学楼;waterhouse|eight steps to the tiled gallery|~ramp and porch
877,75|ai|Cruciform · B304|第一讲堂 · LT1|LT1;lt 1;cruciform 1;b304;十字楼讲堂|b304 from the former wards|*
880|ai|Cruciform · B404|第二讲堂 · LT2|LT2;lt 2;cruciform 2;b404;十字楼讲堂|b404 centre aisle|879
866|ai|Cruciform · Foyer 101|研讨室 1|cruci 101;foyer 101|seminar room 101|*
864|ai|Cruciform · Foyer 102|研讨室 2|cruci 102;foyer 102|foyer stair to 102|*
867|ai|Cruciform · Room 201|上层研讨室|cruci 201;201|second return to room 201|*
887|bi|Cruciform · Study Rooms|玻璃研讨室|cruciform study;小组学习;讨论室|glass seminar rooms|*
891|bi|Cruciform · Collection|十字楼 · 服务台与藏书|cruciform collection;medical books;医学藏书|lodge to collection|*
884|ai|Cruciform · Theatre Approach|十字楼 · 地下讲堂前厅|cruciform lecture theatres;十字楼前厅|from the hub to the theatres|~lodge to collection
890|bi|Cruciform · Reading Room|期刊与阅览灯|cruciform reading;十字楼阅览室|reading room via the central gallery|*
703,47|qi|North Cloisters|主楼 · 北回廊|north cloister;北廊;wilkins north|north cloisters to octagon|*
705,49|qi|South Cloisters|主楼 · 南回廊|south cloister;南廊;wilkins south|south cloisters to octagon|*
700,44|qi|Octagon Gallery|主楼 · 八角展厅|octagon;八角厅;wilkins octagon;八角大厅|south cloisters to octagon|*
699,41|qi|Flaxman Gallery|主楼 · 雕塑与采光井|flaxman;穹顶下;雕塑厅|flaxman the gallery circuit|40
732|qv|Wilkins Dome|主楼 · 穹顶上方|dome;圆顶;穹顶;lantern
1611,19|qo|Wilkins Terrace|主楼 · 露台|terrace;平台;露台;主楼露台|gordon passage to north cloisters|1616
1612|qo|Lower Terrace|主楼 · 露台下坪|lower terrace;下坪;下层露台|gordon passage to the lower court|1614
1608|di|Wilkins Refectory · Servery|主楼食堂 · 取餐区|servery;food counter;serving island;取餐;自选餐;餐台|from the cloister to the serving island|1607
1602|di|Wilkins Refectory · Aisles|主楼食堂 · 长廊与座席|cloister tables;食堂座位;午餐座位|along the two aisles|1607
1614|qo|Wilkins Terrace · North Stair|主楼北侧 · 露台到食堂|露台台阶;露台楼梯;露台到食堂;cloisters to lunch|north cloisters to lunch|1619
1683|qo|Japanese Garden|日式庭园 · 樱树与主楼穹顶|日本花园;日式花园;日式庭院;日式庭园;日本庭院;樱花;cherry;sakura|upper terrace the four steps and cherry seats|1660
1665|co|Japan Monument|日式庭园 · 日本纪念碑|japan memorial;japan monument;chōshū;choshu five;satsuma;日本纪念碑;长州五杰|japan monument and the garden room|1660
1673|co|Fragments of Memory|学生中心 · 庭院雕塑|fragments;garden sculpture;记忆碎片;庭院雕塑|gordon street to the japanese garden|*
1671|qo|Japanese Garden · Refectory Turn|南回廊至食堂转角|refectory turn;garden turn;花园转角|south cloisters to the lower refectory turn|1660
1617|qo|Japanese Garden · South Stair|花园侧 · 下行到食堂|garden stair;日式花园楼梯;花园到食堂|japanese garden to the dining hall|*
1618|qo|South Cloisters · Lightwell|南回廊 · 花园桥下|lightwell;采光井;花园桥|south lightwell beneath the garden bridge|*
1621|qo|Wilkins Terrace · Planting|主楼露台 · 花槽和长椅|露台花槽;露台座椅;花架
1390|qi|Wilkins Terrace Link|剧院北侧 · 穿堂与坡道|terrace link;侧门;穿堂;露台入口;露台通道;gordon link|cafe stair and wilkins terrace link|*
1391|qi|Theatre · Terrace Stair|剧院北侧 · 内梯|terrace stair;通道楼梯;内梯|side stair to the terrace link|1388
1388|qi|Bloomsbury Café · Terrace Entrance|咖啡馆 · 通往露台|cafe passage;咖啡馆通道|from the bar to the terrace passage|1387
725|ai|Gustave Tuck Lecture Theatre|主楼 · 阶梯讲堂|GT;GTLT;gustave tuck;gustav tuck;古斯塔夫;讲座|gustave tuck from the history corridor|811
822|qi|Whistler Room|主楼 · 接待厅|whistler;惠斯勒|wilkins the whistler room|*
707|qi|Yellow Room|主楼 · G17|yellow;黄厅|yellow room from|*
708|qi|Haldane Room|主楼 · G18|haldane;霍尔丹|haldane room from|*
709|qi|Rajani Room|主楼 · G06|rajani;拉贾尼|rajani room from|*
710|qi|Blue Room|主楼 · G07|blue;蓝厅|blue room from|*
727|ci|UCL Art Museum|南翼 G17 · 版画与素描室|art museum;prints and drawings room;艺术博物馆;美术馆;south wing g17;版画|south junction to g17|*
38|ci|Grant Museum of Zoology|洛克菲勒楼 · 动物学博物馆|grant;grant museum;rockefeller;动物标本;格兰特|university street to the gallery|*
34|ci|Petrie Museum|马利特巷 · 埃及考古博物馆|petrie;egyptian archaeology;埃及馆;皮特里|malet place to pottery cases|*
942,61|ai|Institute of Archaeology|考古学院 · Gordon Square|ioa;arch;考古院;archaeology;31 34 gordon square|street to archaeology library by stair|*
943|ci|Leventis Gallery|考古学院 · 陶器展|leventis;考古展厅|gordon square to leventis|*
946|ai|Archaeology · G6|考古学院 · 阶梯教室|ioa g6;g6|g6 rear landing|~gordon square to leventis
950|ai|Archaeology · 209|考古学院 · 研讨室|ioa 209;209|second floor stair to 209|*
957|bi|Kenyon Study Room|考古图书馆 · 阅览室|kenyon;ioa study|aisle to kenyon|952
954|bi|Archaeology Library · 505|考古图书馆 · 安静自习|ioa 505|library door to 505|*
955|bi|Archaeology Library · 506|考古图书馆 · 自习间|ioa 506|aisle to 506|952
67|bi|Newsam Library|教育学院 · 阅览区|ioe library;newsam;纽萨姆;教育图书馆;教育学院图书馆|20 bedford way reception|*
972|bi|Newsam · Help Point|教育图书馆 · 服务台|ioe help;newsam help;咨询台|help point and the teaching collections|*
974|bi|Newsam · Learning Pods|教育图书馆 · 自习舱|ioe pods;newsam pods;自习舱|learning pods a to g|*
975|bi|Newsam · Children’s Book Corner|教育图书馆 · 儿童读物区|children;ioe children;童书;儿童图书|childrens book corner to group study|*
976|bi|Newsam · Group Study|教育图书馆 · 小组自习|ioe group;newsam group study;小组学习|childrens book corner to group study|*
977|bi|Newsam · Periodicals|教育图书馆 · 活动期刊书架|ioe journals;newsam journals;期刊|open pc desks to journal stacks|*
978|bi|Newsam · Upper Gallery|教育图书馆 · 顶层展廊|ioe upper;newsam upper;天窗|bedford way to the upper library balcony|*
718|bi|Main Library · Returns|借还书与电脑借用|图书归还;book returns;借电脑|book returns and laptop loans|*
722|bi|Main Library · History|历史藏书与楼梯|history;历史;历史系|history to palaeography|*
723|bi|Main Library · PCs|主图书馆 · 电脑区|computer cluster;主图电脑|main library the computer cluster|*
800|bi|Main Library · Art|艺术藏书|art collection;艺术书籍|philosophy to art|*
801|bi|Main Library · English|英文文学|english;英语|literature to english|*
802|bi|Main Library · Philosophy|哲学藏书|philosophy;哲学|philosophy to art|*
803|bi|Main Library · Hebrew|希伯来阅览室|hebrew;希伯来|hebrew reading room|*
804|bi|Main Library · American History|美国历史|american;美国史|main library american history|*
724|bi|Main Library · Scandinavian|北欧阅览室|scandinavian;北欧|scandinavian reading room|*
809|bi|Main Library · German|德文书廊|german;德语|german book gallery|*
915,905|qo|Student Centre · Terrace|学生中心 · 屋顶平台|sc roof;roof terrace;天台|rising through the atrium|~gordon street to the japanese garden
906|li|Student Support & Wellbeing|学生中心 · 支持与服务|SSW;wellbeing;student support;学生服务|student support and wellbeing|*
911|bi|Student Centre · B1.01|地下一层 · 电脑区|sc b1;b101;地下电脑|from the landing to b1|*
912|qi|Room for Contemplation|学生中心 · 静思室|contemplation;prayer;冥想;静思|lower commons and contemplation|*
907|bi|Student Centre · 2.04|二楼 · 电脑室|sc 204;2.04;room 2.04;教室 2.04|2 04 computing room|*
908|bi|Student Centre · 2.07|二楼 · 独立自习|sc 207;2.07|2 07 north reading|*
916|bi|Student Centre · 2.03|二楼 · 小组项目|sc 203;2.03|2 03 project tables|*
909|bi|Student Centre · 3.03|三楼 · 安静自习|sc 303;3.03|3 03 computing|*
914|bi|Student Centre · Social Study|顶层 · 社交学习|sc social study;社交自习|social study at roof level|*
933,59|bi|Science Library · Research Grid|科学图书馆 · 研究自习区|research grid;grid;研究生|malet place to the research grid|*
923|bi|Science Library · Pods|科学图书馆 · 小组讨论舱|pods;讨论间;讨论舱|pods and postgraduate|*
927|bi|Science Library · Graduates|一楼 · 研究生阅览区|postgraduate;研究生自习|graduates first floor|*
928|bi|Science Library · Medicine|二楼 · 医学与解剖学|medicine;医学|medicine and anatomy|*
929|bi|Science Library · Physics|三楼 · 物理与化学|chemistry books;physics books;科学书架
930,58|bi|Science Library · Mathematics|科学图书馆 · 数学与期刊|数学书架;数学图书馆;periodicals;maths library|mathematics stacks|*
931|bi|Science Library · Massey|科学图书馆 · 小组自习|massey;de morgan;小组自习|de morgan and massey|*
932|bi|Science Library · PCs|研究生 · 电脑区|graduate computing;研究生电脑|graduate computing suite|*
1760|qi|North Junction|主楼北侧 · 通向地球科学楼|north junction;北连接厅;北厅;主楼北厅|klb covered passage from physics|*
1767|li|Housman Room|教职工休息室 · ASCR|ascr;housman;staff lounge;教职工休息厅;教职工休息室;豪斯曼厅|ascr from the covered passage|1766
1769|li|Housman Room · Periodicals|教职工休息室 · 报刊角|housman papers;jeffery table;ascr periodicals;报刊角|periodicals and jeffery tables|1766
1773|di|Housman Room · Bar|教职工休息室 · 吧台|ascr bar;housman bar;教职工吧台|from the north junction to the bar|1764
1774|di|Housman Room · Dining Alcove|教职工休息室 · 弧窗餐区|ascr dining;housman dining;弧窗餐区|housman room dining alcove|1764
1821|ai|KLB · Ground Floor|地球科学楼 · 主楼连廊入口|klb lobby;klb entrance;地球科学楼门厅|passage to the imperial stair|1820
1825|ai|KLB · Teaching Wing|地球科学楼 · 实验室外走廊|klb teaching wing;earth sciences corridor;地球科学走廊|first floor to teaching laboratory 1|1824
134|ai|Kathleen Lonsdale Building|地球科学 · 接待大厅|KLB;earth sciences;地球科学系;凯瑟琳;恐龙;dinosaur|klb gower place to the returning|*
135|ci|Deinonychus · KLB|地球科学 · 恐龙展|恐龙骨架;拉姆齐;dinosaur|klb study commons|~klb gower place to the returning
1413,142|ai|Physics & Astronomy|物理与天文|physics;physics and astronomy;物理系;物理;物理楼;物理与天文;天文系;phys astro;physics building|physics staircase|~gower court through the E gallery
1404|ai|Harrie Massey Lecture Theatre|E28 · 物理大讲堂|massey theatre;HMLT;E28;E 28;physics E28;E28教室;教室 E28;room E28;E28讲堂;物理大教室;梅西讲堂|middle doors to the front row|1401
1415|ai|Physics · E3 and E7|物理楼 · 研讨课|E3;E7;physics E3;physics E7;E3教室;E7教室;物理研讨|from the board to the gallery|1413
1417|ai|Physics · Lab 1|D 层 · 一年级实验室|physics lab 1;D lab;year one lab;物理实验;大一实验室|lab from the d display|1418
1420|ai|Physics · Lab 2|C 层 · 电子实验室|physics lab 2;electronics;C lab;二年级实验室;电子学|C teaching lab and electronics from the west aisle|*
1423|ai|Physics · Project Lab|B 层 · 三年级实验室|physics lab 3;B lab;year three;大三实验室;项目实验室|B teaching lab and project work from the west aisle|*
1430|ai|Physics · A1/3|物理楼 · 阶梯教室|A1/3;教室 A1/3;room A1/3;physics A1/3;A1;A3;物理讲堂;物理阶梯教室|A1/3 from door to lecturer|1428
1433|li|Physics · A13|物理楼 · 公共休息室|A13;room A13;physics A13;A13 common room;物理休息室|A13 common room|*
1435|ai|Physics · Departmental Office|物理系 · 系办一侧|E15;departmental office;physics office;物理办公室|lift lobby to the departmental office|1413
235|ci|Physics · E Gallery|物理楼 · 仪器展|physics gallery;historic instruments;物理仪器|gower court through the E gallery|*
234,149|ai|Slade School of Fine Art|美术学院 · 雕塑工作室|Slade;斯莱德;fine art;艺术学院|slade the quad|*
155|ai|Bartlett School of Architecture|建筑学院 · 设计工作室|bartlett;BSA;22 gordon street;22gs;巴特莱特;建筑系|bartlett gordon street|*
152|ci|Bartlett · Gallery|建筑学院 · 展廊|bartlett gallery;建筑模型|bartlett the exhibition|151
161|ai|SSEES|斯拉夫与东欧研究学院|school of slavonic and east european studies;斯拉夫;东欧;Taviton|ssees taviton|*
163|bi|SSEES Library|东欧研究 · 书库|ssees lib;斯拉夫图书馆;东欧图书馆|ssees taviton|*
162|bi|SSEES · Lower Library|天井下 · 阅览区|lower ssees;天井|lower ground reading|*
168|bi|Bartlett Library|Central House · 建筑图书馆|central house;bartlett lib;建筑馆;建筑学院图书馆|upper woburn place to the rear|*
201|ai|Roberts Building|工程学院 · 接待大厅|roberts;efb;engineering front building;engineering building;工程楼;罗伯茨|engineering malet place to roberts|*
206|ai|Roberts · 106|工程楼一楼 · 阶梯教室|106;roberts 106;工程讲堂|roberts 106 climbing|205
210|ax|Malet Place Engineering|工程楼 · 外立面|MPEB;mpe;马利特;格里姆肖;grimshaw|engineering to the materials library
2451,212|ai|Institute of Making|材料图书馆与工坊|iom;materials library;创客空间;maker space;材料馆|institute of making materials library|211
415|ai|Anatomy Building|解剖楼 · 橡木门厅|anatomy;解剖楼;解剖学|anatomy oak panelled|*
216|ax|Simpson Building|Gower Street · 石雕门楣|simpson;辛普森
2424,411|ai|Darwin Building|达尔文楼 · 楼梯|darwin;生物科学;达尔文|darwin walk malet place|*
413|ai|Darwin · B40|达尔文楼 · 阶梯讲堂|B40;darwin b40;生科讲堂|darwin b40 down|412
224|ax|Sainsbury Wellcome Centre|神经科学中心|SWC;sainsbury;wellcome centre;神经科学|howland street entrance
241|ai|Bentham House|法学院 · 接待大厅|laws;faculty of laws;law school;法学;边沁楼|faculty of laws portico|*
242|ai|Moot Court|法学院 · 模拟法庭|Bentham moot;法庭|faculty of laws portico|*
249|ai|Drayton House|经济系 · 入口大厅|economics;econ;drayton;经济学;经济学院|economics portico|*
251|ai|Drayton House · B19|经济系 · 地下教室|b19;economics b19|drayton house lower|*
255|ai|Gordon House|希腊文与拉丁文系|classics;greek and latin;希腊;拉丁;古典学|gordon house classics|*
257|ai|Gordon House · Council Chamber|前议会厅|council;议会|gordon house council|*
485|ai|Christopher Ingold Building|化学系 · 接待厅|CIB;chemistry;chem;ingold;化学楼;化学系|chemistry gordon street to g20|*
489|ai|Chemistry · XLG1|化学楼 · 阶梯教室|xlg1;ingold xlg1|xlg1 upper|*
487|ai|Chemistry · XLG2|化学楼 · 礼堂|xlg2;ingold xlg2|chemistry xlg2|*
490|ai|Chemistry · G20|化学楼 · 电脑室|g20;ingold g20|chemistry gordon street to g20|*
531,1440|ai|Mathematics|数学系 · 25 Gordon Street|maths;math;数学;数学系;mathematics department;数学楼;25 gordon street|mathematics gordon street|*
1456,532|ai|Mathematics · 500|数学系 · 阶梯教室|500;maths 500;500教室;教室 500;room 500;maths lecture theatre;数学讲堂|lecture theatre 500|*
1460,534|ai|Mathematics · 505|数学系 · 研讨室|505;maths 505;505教室;教室 505;room 505;数学教室|lecture theatre 505|*
1466,535|bi|Mathematics · 503|数学系 · 自习区|503;maths 503;503自习室;room 503|mathematics quiet study|*
1465,536|li|Mathematics · 502|数学系 · 休息室|502;maths 502;502休息室;room 502;maths common room|mathematics common|*
1443|bi|Mathematics · Doctoral Study|四楼 · 博士工作区|maths doctoral study;PhD desks;博士生;研究生工作区|twenty PhD desks|*
1447|ai|Mathematics · AV Tutorial|四楼 · 小班教室|maths AV;AV tutorial;数学小班课;曲面|AV tutorial and the saddle surface|*
1450|li|Mathematics · Fourth Floor|四楼 · 教职工与博士生休息室|maths staff and phd;博士休息室|staff and phd common room|*
1468|li|Mathematics · 606|数学系 · 教职工休息室|606;maths 606;room 606;senior common room;数学茶水间|606 staff tea|*
1477|ai|Mathematics · 706|七楼 · 研讨课与三叶结|706;maths 706;706教室;教室 706;room 706;seminar;trefoil;三叶结|706 seminar and trefoil|*
1480|ai|Mathematics · 707|七楼 · 研究生小组课|707;maths 707;707教室;教室 707;room 707;postgraduate group;数学小组课|707 postgraduate group work|*
1486|am|Mathematics · Attic|八楼 · 屋檐下的办公室|eaves;maths tutorial;顶层;老虎窗|tutorial under the eaves|1485
1471,538|ai|Mathematics · 610|数学系 · 办公室|610;maths office;room 610|mathematics to the sixth floor|*
541|li|Chadwick Building|学生咨询处|chadwick;student information;student centre help;查德威克;学生服务|chadwick from the gate|*
542|ai|Chadwick · G07|底层教室|g07;chadwick g07|chadwick gower street to g07|*
543|ai|Chadwick · G08|底层教室|g08;chadwick g08|chadwick gower street to g08|*
545|ai|Chadwick · 102|一楼工作室|chadwick 102;room 102|chadwick south stair|*
546|ai|Chadwick · 2.18|二楼教室|chadwick 218;2.18;room 2.18;教室 2.18|chadwick second floor|*
547|ai|Chadwick · 2.23|二楼电脑室|chadwick 223;2.23;room 2.23;教室 2.23|chadwick computer|*
549|ai|North-West Wing|地理系 · 西北翼|NWW;geography;地理学;地理楼;north west wing|north west wing from the main quad|*
550|ai|North-West Wing · G22|地理系 · 阶梯讲堂|g22;geography g22;cartography|g22 via gower street|*
552|ai|Geography · G26|地理系 · 教室|g26;geography g26|five steps to g26|*
553|ai|Drawing Office|地理系 · 校园模型|geography drawing;绘图室|geography stairs to|*
555|ai|Astrophysics|天体物理 · 西北翼|astrophysics;天文;天体物理|north west wing second floor|*
559|li|Andrew Huxley Building|学生服务 · 接待处|AHB;andrew huxley;赫胥黎;学生服务|andrew huxley approach|*
575|ai|Medical Sciences Building|生理学研究所 · 楼梯厅|med sci;MSB;physiology;生理学;医学科学;medical sciences|medical sciences up the double|*
577|ai|H O Schild Lecture Theatre|医学科学楼 · G46|g46;schild;HO Schild;医学讲堂|ground gallery to g46|*
579|ai|A V Hill Lecture Theatre|医学科学楼 · 131|av hill;hill;131|131 to the upper benches|*
599|ai|Pop-Up Learning Hub|南庭院 · 临时讲堂 01|pop up;learning hub;临时教学楼;theatre 01|south quad learning hub|*
589|ai|Foster Court|福斯特庭院 · 114 教室|foster;FC;seminar 114;selcs;114;语言文化|covered way to seminar 114|*
592|ai|Medawar · Lankester G01|福斯特庭院 · 阶梯讲堂|g01;medawar building;lankester;梅达沃|lankester g01|*
595|ax|Henry Morley Building|花园一侧|henry morley;莫利|passage to henry morley
596|ax|MRC|Huxley Court · 入口庭院|医学研究委员会;medical research council|huxley court south quad
466|ai|1–19 Torrington Place|Mullard House · 接待厅|torrington;1 19 torrington place;1-19;1 to 19;mullard;托灵顿|tottenham court road to reception|465
468|ai|Torrington Place · G09|研讨室|G09;1 19 g09|steps to the g09 seminar|*
471|ai|Torrington Place · B17|阶梯讲堂|B17;mullard b17|street to lecture theatre b17|*
474|ax|188 Tottenham Court Road|大学办公室|188;TCR;托特纳姆|tottenham court road no 188
522|ai|Paul O’Gorman Building|Huntley Street · 接待厅|POG;ogorman;72 huntley street|paul ogorman building steps|*
523|ax|Hatter Institute|Chenies Mews|hatter;哈特
524|ax|Roger Williams Building|Chenies Mews|roger williams;威廉姆斯
769|ax|Rayne Institute|University Street|rayne building;雷恩
602|ai|Institute of Child Health|儿童健康研究所|GOS ICH;ICH;gosh;guilford;儿童健康|guilford street institute|*
605|bi|Child Health Library|儿童健康研究所 · 阅览室|ich library;儿童健康图书馆;gosh library|guilford street institute|*
614|bi|Queen Square Library|神经学图书馆与档案馆|qsl;neurology;23 queen square;神经学;女王广场图书馆|23 queen square library|*
628|ai|School of Pharmacy|药学院 · 门厅|pharmacy;SOP;药学;Brunswick square|brunswick square school|*
633|bi|School of Pharmacy Library|药学院 · 图书馆|SOP library;pharmacy library;药学图书馆|brunswick square school|*
673|ai|Institute of the Americas|美洲研究所|UCLIA;IA;americas;美国研究|institute of the americas gordon|*
669|ax|Gordon Square · Terraces|联排住宅与院系立面|cubitt;联排住宅
667|ax|Science & Technology Studies|科学技术研究系|STS;科学技术史
668|ax|Philosophy & History of Art|哲学与艺术史|哲学系;艺术史系
681|bh|Dr Williams’s Library|历史场景 · 书库|dr williams library;威廉斯图书馆;历史藏书|historical reconstruction the reading|*
685|ci|SOAS · Foyle Gallery|伦敦大学亚非学院 · 展厅|SOAS;foyle;brunei gallery;亚非学院|soas gallery front entrance|*
687|co|Japanese Roof Garden|亚非学院 · 日式屋顶花园|SOAS garden;日本庭园;枯山水|soas gallery the japanese|*
436|ci|British Museum|大英博物馆 · 大中庭|british museum;BM;great court;大英;大中庭|great russell street arrival|*
434|ci|British Museum · Room 24|大英博物馆 · 24 号展厅|living and dying;room 24;wellcome trust|montague place and room 24|*
442|di|Court Restaurant|大英博物馆 · 餐厅|museum restaurant;博物馆餐厅|east stair to the restaurant|*
443|ci|Round Reading Room|大英博物馆 · 参观区|british museum reading;圆形阅览室|from great court to the reading|*
178|li|Waterstones Gower Street|迪伦书店 · 一层|waterstones;waterstone;dillons;书店;bookshop|waterstones gower street|*
180|di|Dillons Coffee|Waterstones · 咖啡馆|dillons cafe;waterstones cafe;书店咖啡|waterstones gower street|*
745|li|Ramsay Hall|学生宿舍 · 20 Maple Street|ramsay;ramsay halls;london block;拉姆齐;宿舍;学生公寓|20 maple street steps|*
750|lm|Ramsay · Study Bedroom|宿舍 · 样板间|ramsay room;单人间;宿舍房间|from maple street to a study|*
753|li|Ian Baker House|学生宿舍 · 门厅|IBH;ian baker;宿舍|ian baker house the courtyard|*
754|bi|Ramsay Library|宿舍 · 图书室|ramsay lib;宿舍图书馆|ian baker house the courtyard|*
756|li|Ramsay · Music Room|宿舍 · 音乐室|ramsay music;琴房|ramsay hall the music room|*
229|li|Astor College|学生宿舍 · 前厅|astor;宿舍;charlotte street|bedford passage to astor|*
186|lx|College Hall|学生宿舍 · Gower Street|college hall;宿舍
187|lx|Arthur Tattersall House|学生宿舍 · Gower Street|ATH;arthur;tattersall;宿舍
188|lx|Newman House|Gower Street · 礼拜堂翼楼|newman;纽曼
760|lx|Indian YMCA|Fitzroy Square · 宿舍|ymca;印度基督教青年会;宿舍
570|qo|South Quad|南庭院 · 拱廊|south quadrangle;南广场;南区|south quadrangle through
586|qo|Foster Quad|钟楼下的庭院|foster court clock;福斯特广场|foster court malet place
594|qo|Medawar Gardens|Pewterers’ Gate · 花园|medawar garden;梅达沃花园|mrc and the garden gate
2465,591|qo|Malet Place|工程楼到科学图书馆|malet;马利特巷|engineering to the science library
498|qo|Gordon Street|校园步行街|gordon st;戈登街|gordon street theatre to student centre
980,1|so|Gower Street|学校正门与门房|gower;gower st;正门;学校大门;高尔街|main quad portico and donaldson
275|sx|Euston Square Station|地铁南口 · 通往主图书馆|euston square;tube;station;underground;地铁;尤斯顿|the commute to main library
893,190|sx|University College Hospital|Gower Street · 医院街角|uch;uclh;医院;大学医院
894|sx|Elizabeth Garrett Anderson Wing|Grafton Way · 雨棚下|ega;uclh;医院
192|sv|Wellcome Collection|Euston Road|wellcome;惠康
248|sx|Friends House|Euston Road|friends;贵格会
641|so|Gordon Square|花园与小亭|gordon sq;戈登广场;公园|church gate through the garden
648|so|Woburn Square|林下小径|woburn sq;沃本广场;广场花园|woburn square across the garden
652|so|Russell Square|中心喷泉|russell sq;罗素广场;喷泉;公园|soas gate to the fountain
619|so|Queen Square Gardens|女王广场 · 花园|queen square;皇后广场;花园|south gate to the cross path
660|sx|Christ the King|Byng Place · 教堂|church;基督君王;教堂|byng place the transept
765|so|Tottenham Court Road|与 Maple Street 交汇|TCR;托特纳姆;托登罕;枫叶街|maple street the court to
2101|sx|74 Huntley Street|旧护士宿舍 · 爱奥尼式入口|nurses home;nurses' home;74 huntley;旧护士宿舍;亨特利街74号|university street past the ionic porch|*
2141|sx|Block U · Malet Place|旧仓库 · 朝向 Foster Court|ford warehouse;fords warehouse;malet place block u;仓库;福特仓库|torrington place past block u|*
2147|sx|33 & 35 Torrington Place|联排立面与转角|33 torrington place;35 torrington place;托灵顿街33号;托灵顿街35号|torrington place past block u|2146
2180|sx|16–25 Gordon Square|白色门廊与下沉采光井|cubitt terrace;gordon square 16;戈登广场16号;戈登广场排屋|nos 16 to 26 by the area railings|*
2182|sx|16 Gordon Square · Door|16 号门楣与台阶|16 gordon square;pediment;门楣|nos 16 to 26 by the area railings|*
2194|sx|26 Gordon Square|早期排屋 · 街角门牌|gordon square 26;26 gordon square;戈登广场26号|nos 16 to 26 by the area railings|2196
2300|ai|IOE · Reception|教育学院 · 门厅与闸机|ioe lobby;ioe reception;ioe大堂;教育学院大堂;ioe前台;ioe闸机|20 bedford way reception|2305
2301|ai|IOE · Main Stair|教育学院 · 主楼梯与转台|ioe stair;ioe楼梯;教育学院楼梯;lasdun stair|20 bedford way reception|2300
2303|ai|IOE · Level 4|教育学院 · 四层图书馆通道|ioe corridor;ioe走廊;教育学院走廊;newsam corridor|20 bedford way reception|2305
2305|ax|IOE · Bedford Way|教育学院 · 临街入口|ioe door;ioe入口;ioe正门;20 bedford way|20 bedford way reception|*
2308|ai|IOE · Lower Level 3|教育学院 · 下沉门厅|lower level 3;下沉门厅;ioe台阶|20 bedford way reception|2305
2322|lx|Ramsay · Maple Street|拉姆齐宿舍 · 入口|ramsay entrance;ramsay门口;宿舍入口;20 maple street|20 maple street steps|*
2325|li|Ramsay · Reception|拉姆齐宿舍 · 前台与等候区|ramsay reception;ramsay lobby;ramsay大堂;宿舍大堂;宿舍前台|20 maple street steps|2322
2326|li|Ramsay · Courtyard Stair|拉姆齐宿舍 · 庭院楼梯|ramsay stair;ramsay楼梯;宿舍楼梯;庭院楼梯|from maple street to a study|2322
2327|li|Ramsay · First Floor|拉姆齐宿舍 · 卧室走廊|ramsay corridor;ramsay走廊;宿舍走廊|from maple street to a study|2322
2328|li|Ramsay · Lower Landing|拉姆齐宿舍 · 餐厅楼梯|dining stair;餐厅楼梯;ramsay dining|ramsay hall down to the dining hall|2325
2342|ax|25 Gordon Street · Door|数学楼 · 学生会正门|maths building;mathematics building;maths entrance;数学楼;数学楼入口;25号|gordon street to the fourth floor|*
2344|li|Students’ Union · Welcome|25 号 · 接待前台|maths reception;maths lobby;数学楼大堂;学生会前台|gordon street to the fourth floor|2342
2347|ai|Maths · Lifts|数学系 · 底层双梯|maths lifts;maths lift;数学楼电梯;数学系电梯|gordon street to the fourth floor|2342
2360|ai|Maths · Union Stair|数学楼 · 蓝色楼梯|maths stair;数学楼楼梯;蓝色楼梯;主楼梯|gordon street to the fourth floor|2342
2363|ai|Maths · Fourth Floor|数学系 · 梯井与展板|maths stairwell;数学系四楼;数学楼梯间|fourth floor to the lecture corridor|2364
2366|ai|Maths · Lecture Corridor|数学系 · 五楼讲堂走廊|maths corridor;maths lecture;数学楼走廊;数学系五楼|fourth floor to the lecture corridor|2365
2367|ai|Maths · Office Passage|数学系 · 六楼办公室走廊|maths office corridor;数学系六楼;办公室走廊|to the sixth floor office|2366
2400|sx|South Gate|高尔街 · 1923 年石门|south gate;gower gate;southgate;南门;高尔街南门;gower street south gate|south gate gower street to torrington place|*
2406|so|South Gate · Passage|门廊 · 南庭院入口|gate passage;南门通道;门廊|south quad back to gower|2400
2409|qo|South Gate · Yard|解剖楼 · 后院|service court;anatomy building;解剖楼|south gate to foster court|2400
2420|so|Darwin Walk|达尔文楼 · 入口巷道|darwin entrance;达尔文楼入口;达尔文小巷;达尔文入口|darwin walk ramp to split stair|*
2423|ai|Darwin · Lobby|达尔文楼 · 接待处和闸机|darwin reception;darwin lobby;达尔文大堂;达尔文前台;达尔文楼大堂|darwin walk ramp to split stair|2420
2427|ai|Darwin · Stair|达尔文楼 · 分叉楼梯|darwin stairs;darwin stair;达尔文楼梯|south gate through to darwin walk|2422
2431|ax|Darwin · Gower Street|达尔文楼 · 高尔街旧门|darwin door;darwin facade;生物科学楼;达尔文旧门|darwin walk malet place to b40|2420
2443|ax|Malet Place Engineering · Door|工程楼 · 玻璃入口|mpeb entrance;mpeb door;mpeb入口;工程楼玻璃门|malet place engineering entrance to level one|*
2445|ai|MPEB · Lobby|工程楼 · 门厅与钢梯|mpeb reception;mpeb lobby;工程楼大堂|malet place engineering entrance to level one|2443
2447|ai|MPEB · Stair|工程楼 · 楼梯与夹层|mpeb stair;工程楼楼梯|malet place engineering entrance to level one|2443
2450|ax|Institute of Making · Door|工坊 · 入口|making entrance;making door;iom entrance;工坊入口;材料馆入口|iron gates to the institute of making|*
2453|ai|Making · Samples|材料图书馆 · 木柜里的样品|materials cabinet;samples;样品;材料柜;材料样品;材料图书馆|institute of making materials library|2450
2455|ai|Making · Workshop|工坊 · 起重机与工作台|workshop;worktables;iom workshop;工坊;车间;工作台|iron gates to the institute of making|2450
2459|ai|Making · Mezzanine|工坊 · 夹层工作室|making mezzanine;工坊夹层|institute of making materials library|2450
2460|sx|Malet Place Gates|托灵顿街 · 铁门与双灯|malet gate;malet place gate;malet gates;铁门;马利特巷入口;马莱特巷入口|iron gates to the institute of making|*
2466|ax|Engineering Front Building · Door|工程学院 · 雨篷下的入口|efb door;roberts entrance;罗伯茨入口|engineering malet place to roberts|*
2473|bx|Science Library · Door|科学图书馆 · 坡道|science library entrance;science entrance;科学图书馆入口;理图入口|malet place to the research grid|*
2475|qo|Malet Place · Archway|医学楼下的拱门|malet arch;malet place archway;medical sciences arch;马利特拱门;医学楼拱门;拱门|south quadrangle through the barrel|*
2479|ax|Foster Court · Malet Place|福斯特庭院 · 马利特巷入口|foster court entrance;foster door;foster malet;福斯特门厅;福斯特入口|covered way to seminar 114|*
2497|ao|Foster Court · Street windows|福斯特楼 · 沿街窗廊|foster street;foster windows;福斯特窗廊|south gate gower street to torrington place|2479
2481|dx|Street Slice|Petrie 博物馆旁的披萨店|pizza;披萨;比萨|the arch to the petrie galleries|2480
2482|cx|Petrie · Door|埃及考古博物馆 · 门口|petrie entrance;petrie door;埃及馆入口|the arch to the petrie galleries|*
2485|so|Anatomy Yard|解剖楼 · 侧巷|anatomy yard;解剖楼侧巷;解剖巷|anatomy yard from the arch|*
2487|ax|Anatomy · Screen|解剖楼 · 穿孔铝板|anatomy screen;穿孔铝板|anatomy yard from the arch|2485
2368|ai|Maths · Upper Stair|数学系 · 七楼俯瞰梯井|maths upper;数学系七楼;楼梯井|floor 7 to floor 8|*
477|sx|Marlborough Arms|Huntley Street · 酒馆|marlborough;酒吧;pub
767|sx|The Court|Maple Street · 酒馆|court pub;酒吧
194|sv|BT Tower|城市天际线|观景;电视塔;英国电信塔
267|sv|St Pancras|伦敦北面 · 火车站屋顶|圣潘克拉斯;火车站;station
82|sv|Bloomsbury|空中看校园|aerial;roof;俯瞰;航拍;全景;鸟瞰
"""

EAST = """
1|qi|Marshgate|中庭 · 地球艺术装置|mg;marsh gate;gaia;地球;中庭;东校区主楼;marshgate building|promenade into marshgate|*
65|qi|One Pool Street|北入口 · 中庭|ops;one pool;1 pool street;泳池街;1 pool st;pool street;一号楼|inside the atrium|~north forecourt
23|bi|UCL East Library|Marshgate · 双层阅览室|east library;mg library;library;东图;图书馆;东校区图书馆|along the river to east library|20
3|qo|Thornton Bridge|横跨河道 · 两楼间的人行桥|thornton;bridge;索顿桥;人行桥;连桥|thornton bridge marshgate
26|di|Marshgate Refectory|二楼 · 食堂|refectory;canteen;mg food;dining hall;食堂;餐厅;饭堂;午餐|refectory at level 2|*
73|ci|UCL East Cinema|One Pool Street · 电影厅|cinema;ops cinema;community cinema;电影;影院;放映厅|community cinema lower aisle|*
15|di|Marshgate Café|河畔 · 咖啡馆|mg cafe;coffee;咖啡|marshgate cafe|*
68|di|One Pool Street Café|中庭旁 · 咖啡馆|ops cafe;coffee;咖啡|atrium to cafe|*
201|ai|Marshgate Lecture Theatre|阶梯讲堂|mg lt;lecture theater;lt;大教室;讲座;大讲堂|gallery to lecture theatre|*
21|bi|East Library · Help Desk|图书馆 · 咨询台|help point;咨询;help desk|east library and the help|*
25|bi|East Library · Quiet Study|图书馆 · 安静自习|quiet desks;carrels;书桌;自习室|the quiet study carrels|*
11|li|Marshgate · Reception|入口 · 接待处|mg reception;前台;咨询台|reception and the community|10
16|ai|Community Classroom|Marshgate · 社区教室|community;公共教室|reception and the community|*
17|ci|Institute of Making · Wall|Marshgate · 展示墙|iom;创客展示;材料墙|marshgate from the west entrance|*
18|ci|First Floor Galleries|Marshgate · 回廊|mg gallery;展览;展廊|to the first floor galleries|*
28|qi|Marshgate · Escalators|中庭 · 扶梯|mg escalators;自动扶梯|marshgate lower escalators|*
30|ai|Marshgate · 303|三楼 · 教室|303;teaching room 303|library gallery to 303|*
31|ai|Marshgate · 304|三楼 · 教室|304;teaching room 304|library gallery to 304|*
35|ai|Project Space|Marshgate · 项目工作区|mg project;项目空间|upper escalators and project space|*
37|ai|Design Studio|Marshgate · 设计工作室|studio;设计室|bridge to the design studio|*
38|ci|Gaia · Upper Bridge|Marshgate · 高架连桥看地球|gaia;地球仪;地球;艺术|bridge to the design studio|*
48|qo|North Terrace|Marshgate · 北面露台|mg north terrace;露台|project space to north terrace|*
203|qo|South Roof Terrace|Marshgate · 南面屋顶|mg roof;屋顶;天台
27|qi|East Balcony|Marshgate · 河景露台|阳台;mg east balcony|marshgate the east balcony|*
62|li|One Pool Street · Reception|北门 · 接待处|ops reception;前台|inside the atrium|52
61|ci|Hear Now|One Pool Street · 公共艺术|emma hart;艺术品|inside the atrium|52
66|ci|Urban Room|One Pool Street · 城市展室|urban;展览;城市空间|urban room and memory|*
67|ai|Memory Workshop|One Pool Street · 工作室|memory;记忆工坊|urban room and memory|*
69|ai|Slade Studio East|One Pool Street · 美术工作室|slade;艺术;斯莱德|past the workshops to slade|*
71|bi|OPS Learning Hub|One Pool Street · 自习区|OPS hub;learning hub;自习;学习中心|atrium stair to learning hub|*
72|bi|OPS Study Booths|One Pool Street · 独立自习位|study;自习;书桌|study booths by the atrium|*
76|am|OPS Teaching Room 2|One Pool Street · 教室|ops 2;教室2;teaching 2|one pool street teaching room 2|*
78|qo|OPS Roof Garden|One Pool Street · 空中花园|garden;楼顶;屋顶花园;屋顶露台|garden to tower 1
81|li|Accommodation Office|One Pool Street · 宿舍接待|住宿;宿舍;前台;ops accommodation|one pool street accommodation office|80
82|lm|Tower 2 · Common Room|宿舍 · 休息室|ops common room;公寓;宿舍二号楼|terrace to tower 2|*
84|lm|Tower 1 · Study Bedroom|宿舍 · 样板间|ops bedroom;样板房;宿舍一号楼;学生公寓|student bedroom study|83
85|lm|Tower 1 · Kitchen|宿舍 · 公用厨房|ops kitchen;厨房;宿舍|one pool street shared kitchen|*
7|so|Iron Bridge|滨河步道 · 铁桥|iron;小桥;铁桥|iron bridge towards
46|qo|Waterworks River|河岸步道|river;河边;河岸;河滨|ucl east atrium to atrium
204|sv|London Aquatics Centre|奥林匹克公园 · 游泳馆|olympic pool;水上运动中心;游泳馆
205|sv|London Stadium|奥林匹克公园 · 体育场|olympic stadium;体育场;运动场
6|sv|Queen Elizabeth Olympic Park|空中看东校区|qeop;olympic park;奥运;奥林匹克公园;全景;俯瞰;鸟瞰;航拍
"""

# Stable order for campus-scale labels. The map culls collisions in this order.
MAJOR = {
    'bloomsbury': {297:'Main Quad', 2:'Main Quad', 902:'Student Centre', 50:'Student Centre',
        888:'Cruciform', 73:'Cruciform', 922:'Science Library', 56:'Science Library',
        65:'IOE', 1327:'Theatre', 89:'Theatre',1600:'Refectory', 1611:'Terrace', 691:'Main Library', 42:'Main Library',
        38:'Grant', 956:'Archaeology', 62:'Archaeology', 275:'Euston Square',
        1515:'Phineas',508:'Phineas', 1501:'Huntley',514:'Huntley',
        436:'British Museum', 155:'Bartlett', 201:'Roberts', 178:'Waterstones',
        745:'Ramsay Hall', 161:'SSEES', 241:'Bentham House', 641:'Gordon Sq',
        652:'Russell Sq', 619:'Queen Sq', 602:'Child Health', 628:'Pharmacy',
        134:'KLB', 411:'Darwin', 224:'SWC', 229:'Astor', 466:'Torrington',
        685:'SOAS', 575:'Medical Sciences', 234:'Slade', 1413:'Physics', 142:'Physics', 485:'Chemistry',
        531:'Maths', 249:'Economics', 648:'Woburn Sq', 570:'South Quad',1683:'Japanese Garden'},
    'east': {1:'Marshgate',65:'One Pool Street',3:'Thornton Bridge',23:'East Library',
        7:'Iron Bridge', 73:'Cinema',26:'Refectory',78:'Roof Garden',46:'River walk',
        37:'Design Studio',69:'Slade',15:'Café',81:'Accommodation',201:'Lecture Theatre'}
}


def fold(text):
    text = normalize('NFKD',text.lower().replace('’','').replace("'",''))
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in text if category(c) != 'Mn').split())


def coordinates(xyz):
    if len(xyz) != 3 or any(not isfinite(t) or abs(t)>1e5 for t in xyz):
        raise ValueError(f'Bad map coordinates {xyz}')
    return [round(float(t),3) for t in xyz]


def static_views(meta, root, east):
    # The first edition's original cameras are not repeated in the insert manifests.
    views = {}
    if not east:
        file = root/'12_Cameras'/'Camera_Book.json'
        if file.is_file():
            for cam in json.loads(file.read_text(encoding='utf8')):
                match = re.fullmatch(r'CAM (\d+)\s*·\s*(.*)',cam['name'])
                if not match or cam.get('keyframed'):
                    continue
                k = int(match.group(1))
                if k <= 32 and k not in {11,21,28}:
                    views[k] = dict(key=k,title=match.group(2),at=coordinates(cam['location_m']))
    for key,cam in meta['cameras'].items():
        key = int(key)
        if not east and key in {11,21,28,120,1799}: continue
        views[key] = dict(key=key,title=cam['name'],at=coordinates(cam['eye']))
    return dict(sorted(views.items()))


def walks(meta, audit, east):
    rows, missing = {}, []
    if audit is not None:
        if audit.get('sha256') and audit['sha256'] != meta.get('sha256'):
            raise ValueError('Camera manifest and walking audit refer to different scenes')
        if 'traces' not in audit: raise ValueError('Missing walk audit traces')
    for name,track in meta['tracks'].items():
        key, frames = int(track['id']), int(track['frames'])
        if not east and key in {11,21,28,120,1799}: continue
        if key in rows: raise ValueError(f'Repeated walk ID {key}')
        if audit is not None:
            test = audit['traces'].get(name,{})
            if test.get('frames') != frames or test.get('flags') != []:
                missing.append(key)
                continue
        raw = [coordinates(p) for p in meta['routes'][name]]
        length = sum(map(dist,raw,raw[1:]))
        if frames < 2 or length<0.01 or abs(length-track['length']) > max(0.05,len(raw)*0.002):
            raise ValueError(f'Malformed walk {name!r}')
        rows[key] = dict(key=key,title=name,at=raw[0],frames=frames,length=round(track['length'],2),
                         line=[coord for point in raw for coord in point])
    return dict(sorted(rows.items())), sorted(missing)


def named_walks(routes):
    normal = {k:fold(v['title']) for k,v in routes.items()}
    def find(fragment):
        if not fragment: return None
        q = fold(fragment)
        matches = [k for k,t in normal.items() if ' '+q+' ' in ' '+t+' ']
        if len(matches) > 1:
            anchored = [k for k in matches if normal[k].startswith(q)]
            if len(anchored) == 1: return anchored[0]
            # A missed link is safer than an unintended destination in a different wing.
            return None
        return matches[0] if matches else None
    return find


def point_at(route, portion):
    """Return an actual sample on the polyline and its closest playback frame."""
    line = route['line']
    pts = [line[i:i+3] for i in range(0,len(line),3)]
    lengths = [dist(a,b) for a,b in zip(pts,pts[1:])]
    frame = int(round(portion*(route['frames']-1)))
    d = sum(lengths)*frame/(route['frames']-1)
    for a,b,span in zip(pts,pts[1:],lengths):
        if d <= span and span>0:
            return coordinates([u+(v-u)*(d/span) for u,v in zip(a,b)]), frame
        d -= span
    return pts[-1], frame


def destinations(views, routes, campus):
    find = named_walks(routes)
    major = MAJOR[campus].copy()
    if campus=='bloomsbury' and 2460 in views:
        major={ {411:2424,591:2465,212:2451}.get(k,k):v for k,v in major.items()}
        major.update({2400:'South Gate',2460:'Torrington Pl',2451:'Making'})
    if campus=='bloomsbury' and 2604 in views:
        major={ {902:2604,1327:2679,714:2640}.get(k,k):v for k,v in major.items()}
    result, gaps = [], []
    def register(row):
        assert not any(p['title']==row['title'] for p in result),row['title']
        result.append(row)
    for line in (EAST if campus=='east' else MAIN).strip().splitlines():
        keys,flags,name,subtitle,aliases,link,door = (line.split('|')+['',''])[:7]
        key = next((int(k) for k in keys.split(',') if int(k) in views),None)
        if not key: continue
        row = dict(title=name,zh=subtitle,cat=TAGS[flags[0]],kind=KINDS[flags[1]],aliases=aliases.split(';'),
                   key=key,at=views[key]['at'],action=[0,key,0])
        if campus=='bloomsbury' and 2460 in views:
            if key==2451: door='2450'
            if key==2424: door='2420'
            if key==2465:
                subtitle='马利特巷 · 从南门走到托灵顿街'
                row['zh']=subtitle
                row['aliases']+=['马莱特巷','托灵顿街','malet place walk','南门到托灵顿街']
                link='south gate gower street to torrington place'
                door='2460'
            if key==2475 and 2495 in views:
                row.update(key=2495,at=views[2495]['at'],action=[0,2495,0])
        r = find(link)
        if key in major:
            row.update(short=major[key],priority=list(major).index(key))
        if r: row['route']=r
        elif link: gaps.append((key,link))
        if door.isdecimal() and int(door) in views and int(door)!=key:
            row.update(door=[0,int(door),0],entry=views[int(door)]['at'])
        if door=='*' or door.startswith('~'):
            arrival = r if door=='*' else find(door[1:])
            if arrival:
                row.update(door=[2,arrival,0],entry=routes[arrival]['at'])
            elif door.startswith('~'): gaps.append((key,door))
        register(row)
    if campus=='bloomsbury':
        # The first and second floor landings at No.25 are also present
        # in earlier scenes. Reach the signed door only, never an unbuilt
        # interior. A newer, explicitly authored room takes precedence.
        arrival=find('gordon street to phineas on level 3')
        if arrival:
            route=routes[arrival]
            line=route['line']
            pts=[line[i:i+3] for i in range(0,len(line),3)]
            for i,(title,zh,aliases,z) in enumerate([
                    ('Advice Service','一楼 · 学生会咨询处门外',['advice','academic advice','咨询处','学生咨询'],5.265),
                    ('Social Impact','二楼 · 学生会项目部门外',['volunteering','社会影响','志愿活动'],8.834)]):
                if any(p['title'].startswith(title) for p in result):continue
                ref=(-81.168,79.993,z)
                ix=min(range(len(pts)),key=lambda j:dist(pts[j],ref))
                if dist(pts[ix],ref)>.23:continue
                portion=sum(map(dist,pts[:ix],pts[1:ix+1]))/sum(map(dist,pts,pts[1:]))
                at,frame=point_at(route,portion)
                marker=dict(title=title,zh=zh,cat='生活',kind='仅到门外',aliases=aliases,
                            key=arrival,at=at,action=[2,arrival,frame],route=arrival)
                if 502 in views:marker.update(door=[0,502,0],entry=views[502]['at'])
                register(marker)
        r = find('japanese garden terrace to garden room')
        if r and not any(p['title']=='Japanese Garden' for p in result):
            at, frame = point_at(routes[r],0.48)
            register(dict(title='Japanese Garden',zh='日式庭园 · 通往花园厅',
                          cat='校园',kind='户外',aliases=['日本花园','日式花园','日式庭院'],
                          short='Japanese Garden',priority=42,key=r,at=at,
                          action=[2,r,frame],route=r))
        # Keep the first screen navigable when a new room acquires multiple
        # independent details. Ties preserve the original, hand-edited order.
        front = ('Main Quad','Wilkins Building','Main Library','Student Centre','Science Library',
                 'Cruciform Hub','Bloomsbury Theatre','Lower Refectory','Jeremy Bentham Room',
                 'Garden Room','Archaeology Library','IOE · Institute of Education','Physics & Astronomy',
                 'Mathematics','Students’ Union UCL','Graduate Hub','Phineas','The Huntley',
                 'Advice Service','Volunteering','Wilkins Terrace','Japanese Garden','Petrie Museum',
                 'Grant Museum of Zoology')
        order = {name:index for index,name in enumerate(front)}
        result.sort(key=lambda row:order.get(row['title'],len(front)))
    return result,gaps


def plan_sources(root, east, places, angle):
    """Supplement the campus extract with the project's wider London street survey."""
    source = root/'19_Campus'/('east' if east else 'geo')/'ways.json'
    city = root/'20_London'/'survey'/'city.json.gz'
    if east or not city.is_file():
        yield from json.loads(source.read_text(encoding='utf8'))
        return
    # The long axis of London is not parallel to the quad. Crop in true easting
    # and northing to keep Russell Square, Queen Square and the Museum on the plan.
    c, s = cos(radians(angle)), sin(radians(angle))
    anchors=[(c*x+s*y,s*x-c*y) for r in places if r['kind']!='远景' for x,y,z in (r['at'],)]
    eastings, southings = zip(*anchors)
    x0,x1=min(eastings)-475,max(eastings)+410
    y0,y1=min(southings)-370,max(southings)+370
    def within(xy):
        return any(x0<=c*x+s*y<=x1 and y0<=s*x-c*y<=y1 for x,y in xy)
    visited=set()
    with gzip.open(city,'rt',encoding='utf8') as f:
        survey=json.load(f)
    for row in survey['buildings']:
        if not row.get('rings') or not within(row['rings'][0]): continue
        visited.add(row['id'])
        yield dict(xy=row['rings'][0],closed=True,building=row['kind'] or 'yes',holes=row['rings'][1:])
    for ident,kind,name,xy in survey['roads']:
        if not within(xy): continue
        visited.add(ident)
        yield dict(xy=xy,highway=kind,name=name)
    for ident,kind,name,rings in survey['open']:
        if not rings or not within(rings[0]): continue
        visited.add(ident)
        yield dict(xy=rings[0],closed=True,leisure=kind,landuse=kind,natural=kind)
    for w in json.loads(source.read_text(encoding='utf8')):
        if w['id'] not in visited and (w.get('highway') or w.get('leisure')): yield w


def geometry(root, east, places, angle):
    """Return metre-grid plan layers. OSM linework is illustrative, not navigation."""
    layers = {name:[] for name in ('park','water','road','street','path','block','campus','court')}
    indoors = [p['at'][:2] for p in places if p['kind'] in {'室内选区','示意内景'}]
    streets = []
    def houses_room(pts):
        xs,ys = zip(*pts)
        x0,y0,x1,y1 = min(xs),min(ys),max(xs),max(ys)
        for x,y in indoors:
            if x0<=x<=x1 and y0<=y<=y1:
                if sum((a[1]>y)!=(b[1]>y) and
                    x < a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
                    for a,b in zip(pts,pts[1:]+pts[:1])) % 2:
                    return True
        return False
    for w in plan_sources(root, east, places, angle):
        p = w['xy']
        road = w.get('highway')
        if len(p)<2 or w.get('indoor') or w.get('tunnel') in {'yes','building_passage'}: continue
        if east and all(x<-360 or x>340 or y<-300 or y>350 for x,y in p): continue
        if w.get('closed') and w.get('building'):
            if w['building'] in {'no','roof','air_shaft','construction','garage','shed'}: continue
            k = 'campus' if houses_room(p) else 'block'
        elif w.get('closed') and (w.get('natural')=='water' or w.get('water')):
            k = 'water'
        elif w.get('closed') and (w.get('leisure') in {'park','garden','pitch','playground','nature_reserve'}
            or w.get('landuse') in {'grass','forest','meadow'} or w.get('natural') in {'grassland','wood','scrub'}):
            k = 'park'
        elif road in {'trunk','primary','secondary','primary_link','trunk_link'}:
            k = 'road'
        elif road in {'residential','unclassified','tertiary','living_street','pedestrian'}:
            k = 'street'
        elif road in {'service','footway','steps','cycleway','path','track'}:
            k = 'path'
        else:
            continue
        if k in ('road','street') and w.get('name'):
            for a,b in zip(p,p[1:]):
                if dist(a,b)>=12: streets.append([w['name'], *[round(v,1) for v in a+b]])
        pts = []
        for x,y in p:
            if pts and dist(pts[-1],(x,y))<.075: continue
            pts.append((round(x,1),round(y,1)))
        if len(pts)>2 and pts[-1]==pts[0] and k in {'campus','block','park','water'}: pts.pop()
        if len(pts)<(3 if k in {'campus','block','park','water'} else 2): continue
        layers[k].append([coord for pt in pts for coord in pt])
        for hole in w.get('holes',[]):
            if len(hole)>2: layers['court'].append([round(v,1) for pt in hole for v in pt])
    return layers, sorted(streets,key=lambda r:-dist(r[1:3],r[3:5]))


def build(meta, root=ROOT, campus='auto', audit=None, verbose=False):
    root = Path(root).resolve()
    if campus=='auto':
        campus = 'east' if ('east' in meta.get('name','').lower() or
            any('Marshgate' in v['name'] for v in meta['cameras'].values())) else 'bloomsbury'
    if campus not in MAJOR: raise ValueError('Unknown campus')
    east = campus=='east'
    shots = static_views(meta,root,east)
    tracks,excluded = walks(meta,audit,east)
    if set(shots)&set(tracks): raise ValueError('Camera and walk IDs overlap')
    places,gaps = destinations(shots, tracks, campus)
    if verbose:
        print('Unresolved optional walking links:',gaps,file=sys.stderr)
    if not places: raise ValueError('No indexed destinations for this build')
    angle = 0.0
    if not east:
        angle = json.loads((root/'02_GIS'/'transform.json').read_text(encoding='utf8'))['y_bearing_from_true_north_deg']
    layers, streets = geometry(root,east,places,angle)
    return dict(schema=3,scene=meta.get('name',''),sha256=meta.get('sha256',''),campus=campus,
        label='UCL East' if east else 'Bloomsbury',bearing=angle,
        audited=audit is not None,excluded=excluded,categories=list(TAGS.values()),
        attribution='© OpenStreetMap contributors · ODbL 1.0',
        licence='https://www.openstreetmap.org/copyright',
        places=places,views=list(shots.values()),walks=list(tracks.values()),
        layers=layers,streets=streets)


def load(path, root=ROOT, campus='auto', audit=None, verbose=False):
    path = Path(path)
    candidate = path.with_name(path.stem+'_walk.json')
    if audit is None and candidate.exists(): audit = candidate
    if audit:
        audit = json.loads(Path(audit).read_text(encoding='utf8'))
    return build(json.loads(path.read_text(encoding='utf8')),root,campus,audit,verbose)


def write(data, out):
    out = Path(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--root',type=Path,default=ROOT,help='PROJECT_UCL directory')
    parser.add_argument('--campus',choices=['auto','east','bloomsbury'],default='auto')
    parser.add_argument('--audit',type=Path,help='Optional route check JSON. Defaults to adjacent *_walk.json if present.')
    parser.add_argument('--verbose',action='store_true')
    args = parser.parse_args()
    data = load(args.manifest,args.root,args.campus,args.audit,args.verbose)
    if args.output.resolve()==args.manifest.resolve():
        parser.error('Select a separate guide output path')
    write(data,args.output)
    print('{} · {} places, {} static views, {} walks, {} entrances, {} KiB'.format(
        data['label'],len(data['places']),len(data['views']),len(data['walks']),
        sum('door' in p for p in data['places']),args.output.stat().st_size//1024))
    if data['excluded']: print('Walk audit excluded:',data['excluded'])
    if not data['audited']: print('No adjacent *_walk.json. Walks labelled as previews.',file=sys.stderr)


if __name__=='__main__':
    main()
