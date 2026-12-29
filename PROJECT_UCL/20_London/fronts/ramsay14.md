# Ramsay Hall · 从 Maple Street 到 London 接待厅

新版沿用旧地图和校园步行线。模型局部坐标单位为米，X 正向沿 Maple Street 去 Whitfield Street，Y 正向朝 Grafton Way。入口平台高 0.938，示例房间楼面高 4.215，餐厅楼面高 −2.810。这些标高用于连接已有房间。脚本入口为 [ramsay14.py](ramsay14.py)。

## 从实景读到的空间

| 现场依据 | 建模取舍 |
| --- | --- |
| [UCL 的 Survey of London 第 427–429 页，图 273–275](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=446) | 对照 2025 年 Maple / Whitfield 转角照片、分翼总图和 1964 年 London 典型层平面。保留 London 的庭院楼梯、Paris 的填充位置、New York 折转的长边和顶层退台。按照片可读窗线，将 Whitfield 一排从旧模型 28 个改为约 24 个。街角短边使用一窄一宽两种三维窗洞，投影机位见 [拟合记录](../research/ramsay14/projection.json)。 |
| [AccessAble · Ramsay Hall London](https://www.accessable.co.uk/ucl/access-guides/ramsay-hall-london) 的 Main Entrance、Accessible Entrance、Reception and London Block Entrance | 参照门头金线、白柱蓝带、六级浅色踏步、斜坡格栅、深色地砖和白色铝框转折玻璃门。侧门保留坡道与小平台，主通道门扇保持打开。末端蓝色回转门以静态边架表示。 |
| 同一指南的 Reception (Main)、Getting Around、Other Floors | 从外门至服务台约 6 米。台面高 1.058 米，位于指南的高度范围内。候客沙发边桌高 0.66 米。还原木框窗、上悬服务窗、浅色台身、蓝灰地面、隔离带、深蓝靠背和黄绿坐垫。补入双门观察窗、楼梯两侧扶手、楼层标示和休息平台。 |
| [AccessAble · 从 Main Quad 到 Ramsay](https://www.accessable.co.uk/ucl/access-guides/route-5-quad-to-ramsay-hall) 与 [Rome、New York、Paris 图解](https://www.accessable.co.uk/ucl/access-guides/ramsay-hall-rome-new-york-and-paris) | 从步行高度复核街角比例、临时迎新牌、蓝门、压顶、临街坡道、架空的首层及院侧玻璃楼梯间。 |
| [UCL 住宿页](https://www.ucl.ac.uk/study/ramsay-hall) | 核对公共设施及典型房间类别。校方摘要写入口前有四级台阶，AccessAble 正门条目与所附照片显示六级。此模型采用六级的照片状态。现实出行须核对楼方现况。 |

参考照片只用于观察。新构件均由几何生成，未将实拍图贴到建筑或导视上。项目缓存的复核图包括 `tests/ramsay_pg446.png` 至 `pg448.png`、`tests/ramsay_2025.png`、`tests/ramsay_srl39.png`、`40`、`44`、`45`、`48`、`50`、`52`、`54`、`56`、`61`、`80`、`82`、`86` 和 `tests/ramsay_srr17.png`、`18` 等。

地面与屋顶参考项目已有的 `survey/levels.json`，© Environment Agency 2022，含 OS 数据 © Crown copyright and database right，OGL v3.0。London 屋面高度的中位数约 19.7 米，高位约 21.2 米。建筑外廓依据 `19_Campus/geo/ways.json` 的 [London](https://www.openstreetmap.org/way/1527797911) 和 [New York / Paris](https://www.openstreetmap.org/way/1527797910)，© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。

## 观察和推定的边界

- 图 275 是早期的典型层平面，现状内隔墙缺少竣工测绘。接待台、候客位和内窗的左右关系为接续既有游戏室和餐厅线路作了调整。楼梯宽度、踏步数、台阶高度、灯具间距和房门位置结合现场图、旧工程标高推定。
- 走廊房号、公告、柜台用品、机房设备与颜色为示意。门牌与图文均为新绘，不含真实住客信息。绿网与深色遮阳屏采用分层实体细条，孔距为适应实时浏览适当放大。
- 可走范围覆盖入口、接待厅、通往餐厅和一层样板房的两段折返楼梯及原有路径。未开放的翼楼和上层窗后以遮帘、窗格或深色反射面表现。保留的游戏室、餐厅、厨房、卧室、Ian Baker House、Rome 等依赖校园主工程，单独查看增量几何时不会出现。

## 相机与复核

| 编号 | 建议检查内容 |
| --- | --- |
| 2320、2321 | 转角实拍近似机位、Maple Street 网屏 |
| 2322、2323 | 入口踏步、门头、瓷砖、蓝色门架 |
| 2324、2325 | 斜角玻璃门、柜台木作和天花照明 |
| 2326、2327、2328 | 上行梯间、房间走廊、通往餐厅的下行平台 |

原 742、744、749、752 和 757 的编号均保留。752 向庭院移动以避开新增雨篷。几何脚本分别位于 [公共构件](ramsay14_parts.py)、[入口](ramsay14_arrival.py)、[接待及楼梯](ramsay14_foyer.py)、[立面和屋顶](ramsay14_shell.py)。共 12 个共享原型、710 个实例、84,529 个独立多边形，展开后 319,300 个三角面。灯光函数给出 19 个可独立调整的区域光位置。

从 `20_London` 执行如下命令即可在普通 Python 环境中重跑增量模型检查。

```sh
../../.venv/bin/python -B fronts/ramsay14_check.py
../../.venv/bin/python -B fronts/ramsay14_study.py 2323 2325 2327
```

[几何检查记录](ramsay14_audit.json) 对 12 条旧步行路径共 16,751 帧按原插值方式复采。先按包围盒剔除远处样本，再检测眼睛、躯干和膝部至新三角面的距离。最小值为 0.3175 米，新增机位均大于 0.5 米。仅计算新增几何及倒角前的距离，未计原校园环境。局部的 [2325 构图小样](../research/ramsay14/2325.png) 与相邻图片使用软件深度缓冲，仅用于查遮挡。小样不显示玻璃、原有场景或最终光照。`iterations` 存放早期试构图。
