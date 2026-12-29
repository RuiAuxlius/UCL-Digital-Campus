# Main Quad 北侧草坪 · 独居蜂巢与座墙

从主楼门廊朝 Gower Street 看，两排深色圆盒位于右手边的草坪边缘。1930 能看清转角，1931 能同时看到两种填芯，1932 适合看空心管端和细钢网。1933 从固定座凳前侧检查接缝，1934 沿长边观察排水。1931、1932 是低位特写。五个机位都位于铺装面上方。

## 照片能确认什么

[UCL Estates，Main Quad and Wilkins Building upgrade](https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade) 图集里的 “Bee hotels on the quad” 是主要依据。资料库中的 `axis/1x23_original.jpg` 对应 `_U8A3550.jpg`，竖幅 3779 × 5669，EXIF 记载 2026 年 5 月 26 日、24 mm 镜头。浅色墙块呈折线，接缝之间通常有三个深色圆盒。网后有整圆深色填芯，也有上深下浅的半圆分隔，钢圈与细网相对墙面后退。近处可读出一组三盒，后排显出约八盒，部分被前墙遮住。没有把原照片贴回场景。图集同组的 1x06 与 1x22 用于比对树木、临时活动帐篷和庭院关系。场景没有重建活动帐篷。

[UCL Portico，Foundations for the future](https://magazine.ucl.ac.uk/summer-2026/foundations-for-the-future-portico-magazine-ucl/index.html) 说明了昆虫栖息设施、为地栖蜂准备的沙床及透水铺装。单图无法判定盒内浅色部分是否就是沙床。模型用浅砂色衬面、空心的植物茎和黑色金属网表达不同深浅，内部构造按外观推断。[The Cheese Grater，2026 年 2 月 9 日](https://cheesegratermagazine.org/article/2026-02-09-pictured-refurbished-main-quad-and-wilkins-building) 的施工现场图 4x09、4x10 可看见转折座墙、两段高度和小型黑色连接件。[Neilcott 的施工照片](https://neilcott.co.uk/wp-content/uploads/2026/04/007-2048x1365.jpg) 用于区分南侧的活动钢丝家具。这些家具由原有 grove 层保留。

## 单幅校核与定位限度

按 1400 × 2100 的照片显示尺寸，人工读出近处三个圆盒的椭圆中心、竖径、后排可见部分、顶角和竖缝。以墙高为 1，假设两排平行，稳健最小二乘估算出圆心高约 0.490，半径约 0.313。这个简化拟合的加权像素残差均方根约 7.51 px。允许相机与两排的平面关系自由变化，也未校正镜头畸变。**它只支持相对比例，无法推导绝对尺度和地理位置。**

平面取自 [OpenStreetMap way 1487825300](https://www.openstreetmap.org/way/1487825300)，© OpenStreetMap contributors，[ODbL](https://www.openstreetmap.org/copyright)。本地数据位于 `02_GIS/main_quad.json` 的 Lawn 02。北侧草坪的 7.09 m 长边、向东的折角和幼树适合作为解释性定位。固定地图轮廓后，测试投影的残差增至约 27.4 px，焦距解偏离照片先验，所以没有用一幅图大幅移动整片草坪，也不能确认真实两排一定在这里。

实际模型选用 0.706 m 墙高、0.4424 m 开口、0.151 m 凹腔、0.286 m 墙厚和约 0.0206 m 细网节距。长边九盒、短边六盒，转角两块留空。超出实拍可见范围的数量、管径、里芯、座墙回边、托片、检修盖、排水条和小泄水孔是推测。固定座面标高仍为 0.478 m。若到现场，优先补一张同时包括巢墙、门廊和最近窗列的广角照片，再从两端正对墙面记录每段的孔数、接缝和排水，量出任意一块长宽高即可约束比例。请勿为取景触碰巢管。

## 工程组织与复核

- 入口 `architecture/pollinators.py`，加载于 `axis` 与 `gateway` 之间。集合前缀 `07 Gardens / North • Habitat wall`，西区交换分包 B03。仅在本层启用时，由 `prepare()` 包装 `grove.garden_beds()`，临时停造三段低边，并局部抬高原有草叶基准。不加载 terrace_lights 时，其他 69 段原有边线和固定座面继续由 grove 构建。加载相邻四块新草坪后，grove 剩余的 47 段也不受本层影响。
- 五块开孔、两块实心预制构件，带连续倒圆和实体凹槽。四种植茎排列、十组折叶和一个 1,020 肋六角网原型供实例复用。湿痕、墙脚深色过渡和细骨料由 Blender 节点按米制空间生成。交换文件保留几何和基础色。纯模块增加 33,470 源面、55,924 顶点、122 批网格、651 次实例放置，其中草丛 621 次。面数按源几何计算，完全展开的三角形数会更高。
- 从 `20_London` 运行以下命令。第一项用 SciPy 重算相对比例。第二项用当前脚本局部造型，用项目内的 C 工具在单 CPU 线程绘制五张检查图，可去掉 `--proof` 跳过出图。场景清单路径可换成更新的版本。

```sh
../../.venv/bin/python -B tests/pollinators_fit.py
../../.venv/bin/python -B tests/pollinators_qa.py logs/Rain19.json --proof
```

独立测试检查了七块墙的每条边都由两个相反方向的面环共用。金属外圈至多边形孔壁最小径向间隙约 0.235 mm，后盖余量 7.4 mm，斜切转角处保守余量 5.5 mm，均为模型几何。以草坪全轮廓外扩 0.25 m 作通行检查，Rain19 的 345 条路线折线最近为 14.32 m，原有离地 0–2.3 m 的固定机位最近为 6.41 m，新镜头最近为 0.93 m。新镜头至 terrace_lights 四块相邻草坪外扩 0.25 m 后的最小距离约 0.99 m。237 组演员位置或路线至镜头目标线的最小平面距离为 0.886 m。检查图仅含局部铺装、墙体、草丛和代示树干，无建筑背景、完整树冠、光照或景深。全场动画帧内净距与材质以主场景复核为准。
