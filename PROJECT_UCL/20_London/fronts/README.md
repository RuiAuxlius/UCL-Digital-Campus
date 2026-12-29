# 74 Huntley Street　·　一日西光

[打开独立 Blender 工程](<../../17_Exports/London/Workshop/Huntley Street.blend>)　·　[另一段街面 · Malet Place](Malet.md)　·　[在浏览器里选点](index.html)　·　[与周围楼体共用坐标的 GLB](<../../17_Exports/London/Workshop/Huntley Street.glb>)　·　[默认测点 CSV](example.csv)　·　[数值检查](measurements.json)　·　[171 条设施记录](../../22_Estates/Crosswalk.md)

在街角转弯，先看到一组弧形窗，再看到带题字的拱门。两扇窗原来分别朝向起居室和餐室。按「原墙面」能看到 UCL_011 沿街局部原有的素墙和路灯位置。「复原立面」叠入 74 号的三维构件。比较模式保留同一相机和同一时刻，默认隐藏路灯以避开构图中线，勾选「街灯」可调出。场地四周按街角范围截断，灰色底座是图版托板。

## 对应到哪一栋

[UCL Medical School 联系地址](https://www.ucl.ac.uk/medical-sciences/divisions/medical-school/contact-us)给出门牌。[Survey of London 第 19 册第十一章](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=407)区分 1906–07 年联合建筑东端原医学院和西端护士宿舍的名称沿革。再对读[底层平面](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=410)和[图 253 的历史街景](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=417)，可以落到 Huntley Street 与 University Street 街角。两条街交界处的两面墙沿用相同的楼体坐标。相邻的旧扩建楼没有照着历史照片重画。保留后建的 Paul O’Gorman Building。

[Historic England 1113060](https://historicengland.org.uk/listing/the-list/list-entry/1113060)描述这一面的下部两层水平凹槽、线脚、齿饰、圆拱和弧形窗之间的小柱。模型把渐收柱身、涡卷、拱石、天窗肋条、窗扇、开启部件、深窗台和砖缝分开构造。对照图用于确定结构顺序和相对尺度。题字按原用途重排，门扇细节、现状标牌、石材色差、顶层开口与屋顶设备关系仍是推定。没有还原室内、临床空间或真实墙体做法。这里与 [The Huntley 酒吧](../atlas/index.html#p-the-huntley) 不同址。

## 尺度和导入

|项目|核对值|
|---|---|
|主场景锚点|UCL_011 中 [OSM way 40916732](https://www.openstreetmap.org/way/40916732) 的两个端点，(48.573, −153.189) 和 (70.438, −153.890) 米|
|局部坐标|原点为 University Street 转角，+X 沿街面，+Y 向室内，+Z 向上。移到全局前绕 Z 旋转 −0.032049393 rad|
|沿街跨度|21.876 m，按平面相对跨度推定，不代表激光测距精度|
|独立资产|167 个网格，140 处实例，34 种饰面。计入实例 252,340 三角面，GLB 包含伦敦变换。Khronos 验证器 2.0.0-dev.3.10 无错误、警告、提示或信息项|
|步行检查|对照已有 306,715 个相机样本和 1,326,528 个表演者与车辆位置。用 3,211 组包围盒包住新增构件。按半径 0.405 m 与上下各 2.01 m 的保守检查范围，路线 366 和 364 最大接近处的剩余净空下界分别为 0.197 m 和 0.411 m。[输出](<Huntley Street.json>)。结果仅对该增补和记录的路径有效|

## 交互实验怎样重算

选择器里的五个点位可以重现结果。也可以在三维图上轻点。拾取直接打到三角面，框柱、石材和扇形窗都有厚度。温度只对面向街道的砖、石类取样展示，为比较采用下列假定墙体。如果点中门窗、金属、砂浆或斜边，只保留入射短波。相机透视和太阳方向互相独立。

- [局部光线树](optics.js)解码同一份 GLB，与邻楼及道路网格合并。阴影计算还加载 [UCL_011 地表](../climate/assets/surface.json)的相邻楼体。前景使用三维网格，近处高度场间隔 0.75 m，外圈为 1.5 m，平面覆盖约 244 × 184 m。为加速计算，较远轮廓按 0.1 m 合并等高连续段，忽略不足 3.05 m 的小体量和树冠。
- [太阳钟和墙体求解](thermal.js)沿用[主实验室](../climate/physics.hpp)的本地轴向、[NOAA 太阳几何近似](https://www.gml.noaa.gov/grad/solcalc/solareqns.PDF)和简化室外直散辐射。显示着色器使用太阳方向深度图，数值使用独立三角面求交。用余弦加权的 360 条半球射线估算天空与可见地面，地面单次反照率取 0.12。不包含多次反射、气溶胶变化、季节性叶片和显式湿迁移。
- 默认 2026 年 6 月 22 日，云量 27%，室内 21 °C，室外 17.5 °C，墙前风速 3.7 m/s。输入在一天内为常数。选择日期只改变太阳。室外对流换热系数取 5.7 + 3.8 v，线性长波交换取 5.32 ε，等效天空温降取 9 (1 − 云量) 乘以天空视因数。内表面换热系数 7.7 W/(m² K)。风速是用户给定的局部边界，完整三维风计算在 [Field Lab](../climate/README.md)。
- 墙厚方向用 16 个有限体积单元、全隐式时间步和三对角直接解。4 格外皮，4 格可调保温，8 格内衬。界面热阻为相邻两个半格的热阻之和。每步 300 秒，重复同一天到各格前后日同刻最大温差低于 2 × 10⁻⁶ K。温度为按室外半格热阻回推的表面值。背面热流指向室内为正。

|层|厚度 mm|导热系数 W/(m K)|体积热容 MJ/(m³ K)|短波吸收率|发射率|
|---|---:|---:|---:|---:|---:|
|红砖|104|0.74|1.619|0.695|0.916|
|石材|112|1.46|2.110|0.564|0.919|
|保温|78，可调|0.041|0.049|—|—|
|内衬|105|1.33|1.960|—|—|

## 与数值和画面交叉检查

[浏览器实际导出的表格](example.csv)有 288 行数据、44 列。时间为 UTC。默认凸窗上方测点位于局部 (3.793, −0.14644, 8.988) m。短波最高 551.49 W/m² 在 15:25 出现，外表温度在 16:30 达到 29.19 °C，朝内热流到 22:20 达到 0.41 W/m²。全天入射 2.643 kWh/m²。拱廊左墩相应全天入射 1.140 kWh/m²。

[独立试验](trial.cjs)检查 8 个位置、14 条光线的遍历结果，对比无温差、有太阳和冬季散热三种均匀稳态的串联热阻解析解，并对部分墙面用 32 格、60 秒重算。默认红砖点表温均方根差 0.153 K，朝内热流均方根差 0.015 W/m²。测试结果衡量数值实现，没有校内实测校准。门窗点测试中只使用短波项。

## 复现

在 20_London 目录，使用项目虚拟环境。先有 011 导出的 viewer/build/bloomsbury/scene.ucl 和 climate/assets 的两级格网，再运行下列命令。

```sh
PY=../../.venv/bin/python
mkdir -p tmp/Fronts
xcrun clang++ -std=c++17 -O3 fronts/envelope.cpp -o tmp/Fronts/envelope
xcrun clang++ -std=c++17 -O3 tools/stone_detail.cpp -o tmp/Fronts/stone
tmp/Fronts/envelope viewer/build/bloomsbury/scene.ucl tmp/Fronts/74.bin 48.573 -153.189 70.438 -153.890 -8 33 -11 15 -1 33
"$PY" -B fronts/archive.py school
node exchange/khronos.cjs "../17_Exports/London/Workshop/Huntley Street.glb"
"$PY" -B fronts/plates.py school 0 1 2 3 4 5 --tag Verify
"$PY" -B fronts/site_context.py school 74
node fronts/trial.cjs
"$PY" -B fronts/workshop.py school --build --images 2101 2102 2105 --metal
```

外部资料只作为研究依据。© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，衍生地图数据采用 ODbL 1.0。街景刻字由 [Shippori Mincho](../research/peacegarden_OFL.txt) 和 [DM Sans](../data/type/OFL.txt) 的字形轮廓生成。材质与天空采用 Poly Haven 的 [Sandstone Cracks](https://polyhaven.com/a/sandstone_cracks) 和 [Overcast Soil Pure Sky](https://polyhaven.com/a/overcast_soil_puresky) 等 CC0 素材。

