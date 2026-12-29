# Malet Place　·　街道与博物馆

[双灯门立面与街道展开](../tests/Malet15/sections.png)　·　[Petrie 和 Anatomy Yard](../tests/Petrie15/sections.png)　·　[南区全线](South.md)

从 Torrington Place 站在路对面看，铁门中间的开口与远处拱洞并不重合。入巷先经过灯柱，贴近地面看得到格栅和铺装交界。走到第一组升降柱，两旁立面开始依次退进。Petrie 亮橙色的侧招牌从街上就能看见，楼梯要走到门洞跟前才会露出来。再向前，砖拱下能看到院子里的坡道。

## 两座不同的门

| 机位 | 实景约束 | 建模取舍 |
|---|---|---|
| 2400、2401、2414 | Gower Street 的 [1923 年石门](south15.md) | 门扇沿两根铰轴向内转。模型默认可走通。 |
| 2460、2461、2462 | [AccessAble 步行路线](https://www.accessable.co.uk/ucl/ucl/access-guides/route-2-quad-to-malet-place) 的 Malet Place Entrance 小节分别给出 85 cm 的行人门和 330 cm 的大门。 | 用中间净宽定标。两边铸铁件、插销、脚座、乳白灯罩、灯室压条与尖饰分别建模。铁门有两根转轴，默认打开。到街对面按 U 合拢，向入口走近时门扇会让开。 |
| 2465、2470 | 同一指南记录步行街长约 120 m，路桩在进门约 15 m 处，间隔约 1.20 m。 | 两根较粗的升降柱中心距 1.412 m，黄色圈直径 0.212 m。配有柱套、反光环与检修边框。格栅、落水口、街面补丁、引导线的位置取近似值。 |

[从东南看铁门的街景](https://commons.wikimedia.org/wiki/File:UCL_Engineering_and_Malet_Place.jpg) 和 [UCL 发布的 33–35 Torrington Place 街景](https://www.ucl.ac.uk/arts-humanities/sites/arts_humanities/files/2025-08/33-35%20Torrington%20Place.jpg) 提供了两个角度。先在两图中标记门柱上的共同点，再加入工程楼角点，同时拟合两台相机、两盏灯的高程和整道铁门的平面位置。两柱中心距约 4.57 m、顶部约 4.72 m，门线与街道横截面夹角约 9.36°。模型中的铰轴保留了前后约 6 cm 的错位。2521 和 2522 在 Blender 中默认闭门，2460 可以直接看通街道。

把街角作为约束后，两个裁切坐标系中角点的重投影均方根误差从 224.66、100.55 像素降为 32.02、12.20 像素。两盏灯与门柱的残差由 6.32、6.29 变成 8.00、5.97 像素。取舍的原因是只拟合门柱时，楼角会从相机的一侧遮住灯罩。图像中的残差描述的是画面吻合程度，实物尺寸仍需现场核对。

[初始拟合](lantern_fit.py)　·　[门柱与楼角联立](corner15_fit.py)　·　[坐标、焦距和重投影记录](lantern_fit.json)　·　[铸件与门扇](lane15_gate.py)　·　[铺装与路桩](lane15_ground.py)

## 沿街的深度

| 站位 | 依据 | 现场可核对的变化 |
|---|---|---|
| 2466、2467 | [Engineering Front Building](https://www.accessable.co.uk/ucl/access-guides/engineering-front-building) | 玻璃雨篷下的入口、侧墙与台阶。向内走的路线见[工程楼和 Making](making15.md)。 |
| 2473 | [DMS Watson](https://www.accessable.co.uk/ucl/access-guides/dms-watson-building) | 保留 Science Library 已有入口路径，按实际通行面裁开街道，接上扶手和坡道。 |
| 2478、2479、2497 | [Foster Court](https://www.accessable.co.uk/ucl/access-guides/foster-court) | 重排窗洞、竖帘和百叶，两扇窗之间留实体墙，补地下层气窗、黑色招牌、门斗、扶手、管槽。临街窗后仅还原可见深度。 |
| 2475、2493–2496 | [面向拱门的照片](https://londonwithlittles.com/visiting-the-petrie-museum/) 和 [从拱门回望](https://soundcloud.com/uclsound/malet-place-archway) | 以旧模型拱口和檐线约束视点，反投影窗洞，补拱券砖、钢窗、逃生阳台、水斗、排水管、女儿墙和坡道侧面。高处和背面细节含推断。 |
| 2480–2483、2490 | [Petrie Museum 通行指南](https://www.accessable.co.uk/ucl/ucl/access-guides/petrie-museum-of-egyptian-archaeology) | 现有资料为双扇门、其中一扇锁住时开口 69 cm。模型按相同宽度推算另一扇，两扇都打开。楼梯接续原有上层展厅。沿街加入卷帘、金属窗格、侧向馆牌与披萨店橱窗。 |
| 2484–2489 | [UCL 博物馆实用信息](https://www.ucl.ac.uk/engage/museums-collections/petrie-museum-egyptian-and-sudanese-archaeology/visit-petrie-museum) 与[场地高程处理](../survey/topography.py) | 降低旧版过高的博物馆体量，在临街一层以上排七樘窗，补屋面、天窗、山墙和 Anatomy Yard 一侧的设备。屋顶边缘受栅格混合像元影响，未据此反推每个天窗的精确位置。 |

[沿街组织](lane15.py)　·　[Foster Court](lane15_foster.py)　·　[砖拱计算](vault_fit.py)　·　[拟合](vault_fit.json)　·　[拱顶构造](lane15_vault.py)　·　[Petrie 临街面](petrie15_front.py)　·　[屋面与后院](petrie15_yard.py)

### 从砖拱下回头看

[UCL Sound 的拱门现场照](https://soundcloud.com/uclsound/malet-place-archway)给出了从拱下往巷口看的低角度。机位 2526 的 10 个参照点落在灯圈和栏杆等轮廓上，616 像素方图的拟合均方根残差约为 11.6 像素。四个检修盖角点没有参与这组机位拟合，回投后相差 4.2、13.4、5.2 和 7.9 像素。盖板本身的位置参考过这张照片，因此这里检验的是同一画面的透视自洽程度，无法独立验证实地尺寸。

[斜坡铺装](lane15_incline.py)沿坡面放置嵌灯、检修盖、排水格和骨料。灯圈和盖板在表层留孔，拱底砖券的灰缝有连续基层。上口布置了带后筐的单车和垃圾桶。灯具深度、紧固件、石子尺寸和局部磨损都是推定值。机位 2523 可核对另一侧的拱顶与阳台。

## 修改与复现

在 `20_London` 下运行下列命令。拟合使用保存在脚本中的读数，可以离线重算。几何只读取拟合参数，重建步骤见 [Rebuild](../Rebuild.md)。切换地面、灯具、拱门和后院各组的可见性即可分层编辑。

```sh
"$PY" -B fronts/lantern_fit.py
"$PY" -B fronts/vault_fit.py
"$PY" -B fronts/detail_fit.py
"$PY" -B fronts/lane15_drawing.py
```

街道底图来自 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。铺地边界取自 [849005549](https://www.openstreetmap.org/way/849005549) 和 [878165843](https://www.openstreetmap.org/way/878165843)，博物馆轮廓参考 [27703085](https://www.openstreetmap.org/way/27703085)。现场照片仅供比对，未作为贴图分发。视线之外的服务区、告示文字、陈列物和设备配置有艺术处理。门的开合与路线仅说明三维模型的玩法，现实开放状态应另查学校当日安排。
