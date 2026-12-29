# Gordon Street, No. 15 · Bloomsbury Theatre

## How to read this model

An architectural interpretation of the public route in the Bloomsbury Theatre, its studio and the Students' Union café. The geometry was rebuilt for the London layer after inspecting the venue's 2026 Visual Story and public photographs. The original campus file is untouched. Include `westend` together with `gym` in the London assembly and retain the original campus layer. Early registration of the four existing views and two routes preserves their references. The new module replaces the old theatre shell inside the occupied part of the sports building. The gym staircase, hall and weight rooms retain their own geometry and address.

**The café and the Refectory are separate places.** UCL lists [the two on page 27 of its open-day programme](https://www.ucl.ac.uk/prospective-students/open-days/sites/prospective_students_open_days/files/ucl-openday-saturday-programme-2024-final_1.pdf#page=27). The [Students' Union](https://studentsunionucl.org/eat-drink-shop/cafes/bloomsbury-cafe) locates the café on upper ground between the theatre and gym. The Wilkins Refectory is built separately in the dining layer. The two meet inside the Wilkins Terrace passage.

## Evidence and interpretation

- [2026 Visual Story](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf), pp. 4–9 and 11–13. Street sign, glazing, brickwork, eleven steps, bronze ticket windows and lit pink markers, gallery and seating diagrams. The individual handwritten neon strokes, playbills and printed matter in the model are fresh drawings. No photograph is projected or embedded.
- [AccessAble's route and photographs](https://www.accessable.co.uk/ucl/access-guides/bloomsbury-theatre) inform the split between four steps outside and seven after the first doors, the tiered flights toward stalls, brass rails, contrasting step edges, slatted counters, slips, curving foyer and red button-backed banquette. The route heights are tied to the previous UCL ground-floor and gym threshold. Stair runs, exact landing widths, room adjacencies and the geometry of the circle return stair are approximate.
- Nicholas Hare Architects' [2019 theatre project](https://www.nicholashare.co.uk/projects/view/bloomsbury-theatre) and [2021 foyer and café project](https://www.nicholashare.co.uk/projects/view/bloomsbury-theatre-foyer-and-bloomsbury-caf%C3%A9) distinguish the refurbishment phases. Oak booths, red shades, high windows, tables and counters follow the available photographs. Locations of some seats, counters, storage, bar appliances and display contents are inferred.
- [Technical specifications, Rev K 003](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf), pp. 7, 11 and Studio section. The stage is 24.24 m wide, the portal opening 9.13 m × 7.235 m, the back wall 9.35 m from the opening and 11.91 m from the apron front. The overhead grid is approximated at 18 m above stage. This creates a distinct fly volume between the neighbouring gym blocks. The visible grand piano and lighting states suggest a recital. They are movable scenery, with no claims about a particular production.
- [Students' Union directions](https://studentsunionucl.org/getting-to-bloomsbury-theatre-studio) describe the immediate left turn after entry and descent, then the right turn for the Studio. The Studio is an 8 m × 10 m black box with a 6 m × 4.5 m marked performance area, dark sprung floor, side mirrors, curtains, overhead grid with 3.2 m clearance, ladder and technical shelf. Seventy movable chairs show one possible arrangement. The lower foyer is inferred to fit the surveyed building and preserve the TeamUCL approach above.
- [Building footprint](https://www.openstreetmap.org/way/383553353) © OpenStreetMap contributors, ODbL 1.0. Roof context from Environment Agency 1 m DSM/DTM, © Environment Agency 2022. Contains OS data © Crown copyright and database right. Open Government Licence 3.0. For alignment, see the survey notes in this project. External bays, canopy, structural ribs and roof details are interpreted from street views in the venue publications, within the local coordinate system. Heights above and below the architectural datum are model levels.

## Seat count and alternate layouts

[Venue overview](https://bloomsburytheatre.com/about-us) gives 545 in the main house and 70 in the Studio. [The production guide](https://www.ucl.ac.uk/bloomsbury-theatre/sites/bloomsbury_theatre/files/ucl_su_theatre_and_studio_guide_2023_v2.pdf#page=16) and technical guide also document a 541-seat arrangement. In the Visual Story there are 389 printed marks in the stalls and 156 in the circle, including the side positions. A count script and the PDF rasterisation parameters are recorded in `tests/we_count.py`. No plan dimensions were inferred from absolute page scale.

| Area | Visible places in the reconstructed room |
|---|---|
| Stalls A to N | 22, 26, 28, 29, 30, 31, 31, 31, 31, 31, 31, 30, 19, 19 |
| Circle A to E | 28, 28, 26, 24, 26 |
| Circle slips | 4 per side |
| Gallery slips | 8 per side |

The London scene is in full pit configuration, with 341 stalls and 156 circle seats. The [theatre workshop](<../../17_Exports/London/Workshop/Orchestra.blend>) carries two further scenes. Scene 02 restores the 48 places above Lift 2. Hiding the four places under **06 Front two rows / End pairs** illustrates a 541-seat arrangement. Their exact positions have not been established from the sources. Scene 03 shows a changeover with the deck empty. The two centre depths use the venue's dimensions. The other levels, sections, temporary stair, seat pitch, rake, balcony, booth, supports and lighting include interpretation. [Plans, lift profiles and assumptions](Pit.md) describe which measurements are supported. This is an architectural visualisation. It provides no venue operation or public access guidance.

## Where to look

- 2080–2093 and 2095 cover the band and stair. 2094 is the moving view in Scene 03 of the workshop.

- 1300–1305 and 78 cover the approach, canopy lettering, front stair, timber and brass welcome hall and ticket desk.
- 1310–1314 cover the poster gallery, bars and circle lobby. 560 leads toward TeamUCL Gym.
- 79, 88, 89 and 1320–1329 cover the main auditorium and concert setup. 1326 and 1327 pair a centreline push toward the stage.
- 1330–1334 cover the long café and its separate Gordon Street approach.
- 1340–1345 cover the Studio, counter and route down from the entrance.
- 1385–1396 follow the terrace entrance beside the café and its connecting passage.

## Gordon Street 与 Wilkins Terrace 的穿堂

剧院与咖啡馆共用的北侧入口见 Nicholas Hare Architects 的 [Camden 公开平面图第 2、3 页](https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=2)。入口注作 Wilkins Terrace link entrance，位于主剧院门右侧。门前是金属孔板衬面的石阶和浅色升降平台。[AccessAble 图集](https://www.accessable.co.uk/ucl/ucl/access-guides/bloomsbury-theatre)还给出一扇面向街面的门和转过直角后的两扇手动门、转角的砖面和露台侧隔栅。[学生会说明](https://studentsunionucl.org/articles/how-to-get-across-campus-with-new-building-work-underway)介绍了由剧院前往 Wilkins Terrace 和 JBR 的走法。沿街端由 westend 层制作，穿过北侧连廊后与 dining 层的[露台](https://www.ucl.ac.uk/estates/case-studies/2021/aug/wilkins-terrace)入口相接。

入口方向与折线参照 [OSM 680050670](https://www.openstreetmap.org/way/680050670)，并核对 680050669、845163824、845163825 和 845163826。联络楼体取代 845163822 的概略轮廓。其局部屋面高程依据 EA DSM/DTM 的 13.88 米中位相对高度、15.75 米 85 分位值和 16.24 米 95 分位值推估。地面与屋顶栅格不足以确定室内标高。

保留了既有剧院和露台的两个标高。模型由 Gordon Street 经 11 级外梯到 +1.795 米，再以约 1 比 13.5 的短坡道或并行的 7 级内梯通向 +0.802 米地砖。台阶数和内梯升降方向没有实测。AccessAble 对楼梯夹层的描述与这里的高差处理并不完全一致，仍需在现场核实。墙饰、门旁节目单、垃圾分类桶、坐凳、扶手、部分砖缝与吊灯均为近似重建。升降设备静止，常开门和坡度仅服务模型漫游。请勿将其用于现实无障碍通行判断。

三条新步道均在局部坐标 (−22.200, 64.757, 2.429) 结束，Z 为相机眼高。Gordon Street 路线从原咖啡馆步道终点出发，走外梯和坡道，约 36.75 米。剧院侧梯分支从两扇门内出发，约 24.85 米。咖啡馆室内分支从吧台附近起步，经门厅、侧梯和接缝，约 38.01 米。

## 校准和复验

[Survey of London, monograph 19, figures 167–169](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=270) 第 251–253 页将 Gordon Street 2024 年立面照片、历史平面及剖面排在一起。将照片与 EA DSM 对照后，沿街体量改成两层古铜色窗幕，上方十跨清水混凝土拱承托挑出的高大深砖体。高处屋面参考局部地面以上约 24.3 m，体块投影和细部并未实测。窗下自行车停放形式参考照片，十四组弯管和九辆车为示意，与现有 Gordon Street 步行工程共存。1350–1354 为蓝调时刻和街边仰看机位。

从池座路线尽头可上六级台步抵达舞台中央，也可走右侧楼梯进入[乐池](Pit.md)。用 `tests/we_records.py` 核对 341 个常驻池座、48 个活动座、132 个楼座、24 个侧席与 70 个小剧场座位，确认旧模型 144 片拱饰已过滤。舞台改动后，剧院模块录得 1,156 批网格、689 个实例、318 个文字对象和 148 盏光源。

独立复验使用 `walks3` 和校园通行检测程序，以镜头、胸、膝 0.298 米净距筛查运动。10 条路线含 TeamUCL Gym 入门接续段，总长约 312.11 米，6,096 帧无冲突。最小净距约 0.309 米。83 个书签的眼点最小净距约 0.276 米。加上 `--join` 的相邻露台双门测试，共 6,380 帧、0 条警报。见 [we_join.json](../tests/we_join.json)。本项只检查这组场景中的静态建筑和陈设。

```sh
../../.venv/bin/python -B tests/we_records.py
../../.venv/bin/python -B tests/we_motion.py Rain17
../../.venv/bin/python -B tests/we_test.py --legacy --probe --wide --cpu
../../.venv/bin/python -B tests/we_test.py --legacy --probe --wide --cpu --join
../../.venv/bin/python -B tests/we_test.py --legacy --street --cpu --weather blue --width 448 --samples 4 --phase sample_ 1300 1326 1330 1340 1351
```
