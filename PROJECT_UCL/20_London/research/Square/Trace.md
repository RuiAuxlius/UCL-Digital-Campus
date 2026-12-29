# Gordon Square 后院两处独立外壳

2026-12-16 核对。A004 与 A034 是前卷的登记行号，校方楼号另有一套。两处均可加入外部场景。下图按原项目坐标旋转到校图方向，只表示楼体位置。

![21 号后为 L 形楼，18 与 19 号后为矩形组合楼](Trace.svg)

|登记|外观对应|平面与高度|可据此建模的范围|
|---|---|---|---|
|A004 · Anechoic Room|[w875290550](https://www.openstreetmap.org/way/875290550)，21 号后|约 39.4 m²，P50 7.45 m|地点与轮廓对应较强。紧实的高体块，朝排屋一侧有缺角。折角短翼可能较低，边缘回波有限。|
|A034 · Contemplation Room|[w875290549](https://www.openstreetmap.org/way/875290549)，18–19 号后|约 88.8 m²，P50 3.57 m|Hut 34 的院落和组合外壳可信。采用低矮单层、平顶、轻质拼板，保留分段接缝。没有足够证据把整个矩形都划给同一间静思室。|

## 位置证据

- [UCL 2012 校图第 2 页](https://bpb-eu-w2.wpmucdn.com/blogs.ucl.ac.uk/dist/1/251/files/2013/11/campus-map-2012.pdf#page=2) 和 [2018 年 11 月版第 2 页](https://cpb-eu-w2.wpmucdn.com/blogs.ucl.ac.uk/dist/c/679/files/2019/06/campus-map.pdf#page=2) 都把 Quiet Contemplation Room 索引到 D4 的 Hut 34，并把长方形小屋画在 18–19 号背后。两图还在 21 号背后绘有同侧缺角的 L 形楼。后者没有标上室名，需合用地址和历史资料。两版校图沿用相似底图，不可按图中色块量尺寸。[2024 年开放日校图第 25 页](https://www.ucl.ac.uk/prospective-students/open-days/sites/prospective_students_open_days/files/ucl-openday-friday-programme-2024-final_1.pdf#page=25) 仍列 Hut 34。
- [UCL Estates 设施管理表](https://www.ucl.ac.uk/estates/our-services/area-facilities-management) 明确将消声室置于 21 号后院。[ISCA 建筑史线索，第 2–3 页](https://www.isca-archive.org/hscr_2024/ashby24_hscr.pdf#page=3) 指向至迟 1948 年在该址建成的设施。[2024 年 UCL 学位论文，第 77 页](https://discovery.ucl.ac.uk/id/eprint/10201402/1/Alampounti__thesis.pdf#page=77) 也明确写到 21 号。[UCL PALS](https://www.ucl.ac.uk/brain-sciences/pals/research/research-facilities/chandler-house-research-facilities/chandler-house-facilities) 说明 Chandler House 负责管理，该设施在主校区。不能由管理单位的名称推断室址，也不能断定今日外壳保持了 1948 年原貌。
- 设施管理表对静思室只列通用的 Gower Street 地址。[UCL 平等与包容办公室](https://www.ucl.ac.uk/equality-diversity-inclusion/equality-areas/religion-and-belief-equality/quiet-contemplation-rooms-and-around-ucl) 另有明确描述，静思室位于 Gordon Square 背后、MRC 旁的活动房，与 Student Centre B2 分列。[UCL 公共设施索引](https://www.ucl.ac.uk/estates/our-work/inclusive-environments/inclusive-facilities-ucl/toilets-ucl) 还列出 Contemplation Room 1 [34]，与旧校图一致。

## 为什么保留组合外壳

[Camden 公开规划库](https://opendata.camden.gov.uk/Environment/Planning-Applications/2eiu-s2cw) 的[五项筛选记录](https://opendata.camden.gov.uk/resource/2eiu-s2cw.json?$select=application_number%2Cdevelopment_address%2Cdevelopment_description%2Cdecision_type%2Cdecision_date&$where=application_number%20in%28%272015%2F7218%2FP%27%2C%272016%2F3185%2FP%27%2C%272016%2F3769%2FP%27%2C%272021%2F3196%2FP%27%2C%272017%2F0856%2FT%27%29&$limit=22)显示，主案 **2015/7218/P** 于 2016-03-21 获批，地址为 18–19 号后方，涉及在原静思室旁新建单层设施并扩建原有设施。相关条件案 2016/3185/P、2016/3769/P 的地址改写为 20–21 号，原案号一致，不能据后两行把 21 号消声室改标成静思室。2017/0856/T 又直接出现 Gordon Square 的 Hut 34。2021/3196/P 把第二静思室称为旧址，该申请已撤回，不据此判断拆改完成。规划库公开点位不代表建筑边界。复核用的是公开登记摘要，未见可核验的竣工图。

## 建模边界

面积按 [19 卷地图轮廓](../../../19_Campus/geo/ways.json) 计算，与 [OSM 原始提取](../../../02_GIS/campus.osm) 逐点换算最大偏差约 0.51 mm，仅说明坐标转换一致。两条 way 均见 2025-07-14 的 v2 记录，编辑日期不等于现场调查日。P50 取[前卷 1 m 高程统计](../../survey/levels.json)中有效相对高度中位数。消声室和组合房主屋面绝对高程中位数约为 31.07 m 和 27.49 m，不能用零星高回波推楼层。颜色、墙材、窗数和入口均未核实。图示不说明公众准入，无室内或设备推断。

[图示生成脚本](trace_map.py)　·　© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) / ODbL 1.0　·　© Environment Agency 2022 / [OGL v3](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Contains OS data © Crown copyright and database right.
