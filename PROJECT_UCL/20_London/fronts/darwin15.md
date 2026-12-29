# Darwin Building　·　两处入口和通往 B40 的楼梯

[两面立面、平面与纵剖](../tests/Darwin15/sections.png)　·　[模型入口脚本](darwin15.py)　·　[入口取点](../tests/Darwin15/fit.json)　·　[西立面取点](../tests/Darwin15/gower.json)　·　[逐帧检查](../tests/Darwin15/check.json)

![Darwin Building 的 Gower Street 立面、Darwin Walk 入口、坡道平面和通往 B40 的剖面](../tests/Darwin15/sections.png)

Gower Street 上有 UCL 铜徽和四扇木门。要进模型里的教学楼，沿 Malet Place 走到科学图书馆与工程楼之间，转入 Darwin Walk。左边是工程楼的金属百叶，右边是图书馆的砖墙。走到尽头，六级台阶的中线向右偏，登上平台后要往左走几步才到玻璃门。进门右手是接待窗，左边有两部电梯。前方两侧楼梯向上，中间向下通往 B40。

## 可以走的路线

| 编号 | 起止点 | 长度 | 帧数 | 模型内最小横向净距 |
|---|---|---:|---:|---:|
| 340 | Malet Place 经台阶、门廊和分叉楼梯到 B40 | 74.37 m | 1,452 | 0.333 m |
| 2438 | 侧坡道底端经上平台和门厅到分叉楼梯前 | 35.20 m | 687 | 0.360 m |

- **2420、2421** 沿 Darwin Walk 靠近入口。**2422** 对应实景照片的近似机位，原图为 4∶3，宽屏会裁去部分上下画面。**2435** 更靠近踏步、中央扶手与上平台。
- **2423、2424** 从雨篷外看进门厅，再站到门口看向分叉梯。**2425** 看接待台的弧形台面、玻璃隔断和资料架。**2426、2427** 分别看电梯厅和楼梯高窗。**2437** 反向看回入口。
- **2428、2429** 分别看长坡道和 Malet Place 方向。**2430–2434** 是 Gower Street 的连续窗列、旧门廊、镶字、展柜与蓝牌。原有的 **218、410、411** 重新取景，**412–414** 保留讲堂机位。

## 从照片到几何

**Darwin Walk。** [UCL 的 AccessAble 楼宇指南](https://www.accessable.co.uk/ucl/access-guides/darwin-building)列出主入口双扇门洞宽 1.80 m，门向外开，门前有六级台阶、两端触觉铺装和侧扶手。左侧坡道宽 1.34 m，顶端为水平平台。另一个 Malet Place 入口有双门和八级台阶，最后一级有短坡。模型把这两处入口分开处理。入户门和闸机固定在开放位置，次入口、电梯及设备间保留关闭状态。

拟合时从入口照片上读出门洞四角，以及首级、顶级的左端、中点和右端，共十个点。用门宽和原模型的楼层标高限定尺度，先估计视角，再把台阶和平台约束在两栋现有建筑之间。在 200 × 150 像素的同一张图上，014 旧布局的重投影误差中位数为 **6.79 像素**，采用的新布局为 **1.40 像素**。完全放开位置限制虽能进一步降低误差，却会将拍照位置推入图书馆。最后采用台阶中心与门中心错开 1.965 m，顶级前缘至门面约 5.12 m。每级高度 0.161 m、进深 0.317 m，六级总高 0.966 m。坡道沿工程楼转角布置，纵向长度按现有场地推算。

**Gower Street。** [《Survey of London》第 19 号专著](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=193)第 174–176 页和图 122 给出约 75 米、21 跨的波特兰石立面，以及旧入口改作展示空间的历史。按 [Pi Media 的正立面照片](https://uclpimedia.com/online/professor-of-genetics-at-ucl-faces-accusations-of-scientific-misconduct)核对临近窗口、门廊开口与地面标高后，将中央七跨的节距调整到约 3.57 m。在这张 1280 × 1036 像素的照片上，同一组取点的误差中位数由本轮早期草稿的 9.03 像素降至 2.63 像素，比较对象为 015 的两个方案。模型两端仍接原有转角。门廊宽和街面纵深也参考了 [UCL 互动地图](https://viewer.mapme.com/d1ed4db2-1873-4dfb-b3b1-892a0e0341f4)及[生命科学学院的入口细部](https://www.ucl.ac.uk/life-sciences/smb/facilities)。旧门保留四扇木框、横向推板、铜字和两侧展柜，橱窗内的陈列、海报与讲解牌为简化创作。

[English Heritage 的蓝牌记录](https://production.english-heritage.org.uk/visit/blue-plaques/charles-darwin/)确认纪念牌于 1961 年安装，对应原 Gower Street 110 号。用 [Historical Marker Database 记录的坐标](https://www.hmdb.org/m.asp?m=115339)换算后，取附近石墙窗间垛的中心，位置仍有估计误差。蓝牌、门廊铜字、各层钢窗框和楼梯踏步均为可编辑几何。

**精度边界。** 两组取点都在用于建模的照片上核对，像素误差只衡量该视角下的构图。照片之间存在年代差异。门厅深度、接待台内部、部分窗格、立面风化、侧坡道长度和次入口位置均为估算。蓝牌所在窗间垛及陈列物若有现场测量可继续校正。这份作品不用于实际通行、无障碍或消防判断。模型采用校园局部标高。

### 高尔街的旧门廊

机位 2527 配合 [UCL 导览照片](https://viewer.mapme.com/d1ed4db2-1873-4dfb-b3b1-892a0e0341f4)使用。现行步行入口在 Darwin Walk，这张图用于观察旧入口的凹进深度、石材框边和铭刻。[透视检查](detail_fit.json)用 12 个轮廓点拟合相机，在 640 × 428 像素图上均方根残差为 7.0 像素。未参与拟合的两处告示和过梁点分别相差约 6.5、11.7 和 11.6 像素。浮雕、铭刻笔画和告示内容经过简化。

## 编辑与复查

[几何与材料工具](darwin15_parts.py)使用校园米制坐标，输出局部原点为 (169.184, −53.517, 0)。[西立面](darwin15_front.py)、[通道和入口](darwin15_walk.py)、[门厅](darwin15_hall.py)分别生成。屋顶设备、Roberts 转角、原分叉楼梯主体和 B40 仍从原校园模型继承。旧转角组中两段延伸到 Darwin 的挡墙、压顶和排水槽按范围裁去，旧楼梯上的蓝色平板换成了分格高窗。

在 `20_London` 下运行以下脚本即可复查模型，四项均不读取 Blender 工程。图纸按实际三角面投影切取，路线取自导出的关键帧。图上北向取自校园 GIS 坐标变换。

```sh
../../.venv/bin/python -B fronts/darwin15_survey.py
../../.venv/bin/python -B fronts/darwin15_gower.py
../../.venv/bin/python -B fronts/darwin15_check.py
../../.venv/bin/python -B fronts/darwin15_drawing.py
```

[检查脚本](darwin15_check.py)在 340 和 2438 上逐帧测试从眼位下方 1.313 m 到上方 0.17 m、水平半宽 0.228 m 的包围盒，包含透明件。另用与工程楼相同的垂直范围，计算眼位以下 1.212 m 至以上 0.236 m 内，路线中线与几何的最小水平距离。340 从本模块铺地开始的 1,365 个地面点和 2438 的 687 个点均有支撑，未检出穿模。原有路线和移动物体使用 014 眼位库及运动库筛查。检查范围为新模块及相关保留楼梯、讲堂，整座校园的联测由宿主工程完成。

### 地下一层的回转平台

从 [Darwin B40](https://www.accessable.co.uk/ucl/access-guides/darwin-building-lecture-theatre-b40) 往上看，模型保留了分叉楼梯、木扶手和高窗。往下看时能见到踏步边缘的防滑条、踢脚、墙裙收口与低位灯。机位 2439 用来检查转角和下行标识。部分面板、插座、灯光配置与尺寸由可见部分推断。地下的外部光照衰减已单独处理，避免墙面在相同海拔突然变黑。

平面底图依据 [© OpenStreetMap contributors，ODbL](https://www.openstreetmap.org/copyright)。沿用校园 GIS 的 [Darwin](https://www.openstreetmap.org/way/27702973)、[DMS Watson](https://www.openstreetmap.org/way/849005554) 和 [Malet Place Engineering](https://www.openstreetmap.org/way/27703019) 轮廓，门洞定位参考[入口节点](https://www.openstreetmap.org/node/510786052)。所有参考图片仅用于观察和取点。
