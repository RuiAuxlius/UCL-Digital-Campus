# 距离门廊还有几步

从 Gower Street 走进主庭院，最容易漏掉的是脚下的方向感。深色石条一层层环绕着 200 周年纪念石。站在低处看像同心圆，从屋顶看，靠近台阶的几道弧线逐渐变直。用等间隔的圆环会使最外圈穿入两侧的草坪。

[铺装分析图](../proofs/detail/Axis.png) 左右使用相同的位置、比例和朝向。左侧是从上方照片读出的局部明暗差异，右侧是实际生成的石块轮廓。照片没有投影到地面材质上。

## 四个方向的相机

| 相机 | 参考 | 采用的观测 | 局限 |
| --- | --- | --- | --- |
| 1880 | [UCL Estates 竣工页](https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade) 的 [高位照片](https://www.ucl.ac.uk/estates/sites/estates/files/2026-07/2.png) | 1620 × 1080，穹顶、柱廊、折返台阶、基座、石环与草坪 | 大树遮挡的局部以邻近边线延续 |
| 1881 | [Matt Brown，2026 年 4 月 27 日](https://commons.wikimedia.org/wiki/File:University_College_London_2026-04-27.jpg) | 1350 × 1012 工作图，32 个建筑点及地面标记 | 许多人在台阶上，靠近镜头的石环部分出画 |
| 1882 | [UCL News，庭院重新开放](https://www.ucl.ac.uk/news/2026/feb/getting-ready-enjoy-ucl-illuminated-main-quad-reopens) | 1280 × 830，低角度合影与 [纪念石特写](https://www.ucl.ac.uk/news/sites/news/files/commemorative-stone-in-quad.jpeg) | 人群遮挡大部分庭院和基座 |
| 1883 | [UCL News，三月庆典](https://www.ucl.ac.uk/news/2026/mar/princess-royal-joins-ucls-200th-anniversary-celebrations) | 920 × 645，反向朝门楼观察铺地和纪念石 | 相机和前景边缘的解依赖近似树位 |

另用 [The Cheese Grater 的现场报道](https://cheesegratermagazine.org/article/2026-02-09-pictured-refurbished-main-quad-and-wilkins-building/) 和 [Neilcott 的竣工照](https://neilcott.co.uk/project-completion-ucl-main-quad-wilkins/) 核对材料。相机是根据可识别的建筑点和地面边缘反求的视点。原图版权归各位作者。研究索引见 [本地清单](axis/contents.json)。工程可离线从保存的数字控制点重建。自行发布对照图时请保留署名并核实各图的授权。

## 建模依据和不确定性

本地原点位于前列十根柱子中点下方的庭院平面。+Y 朝 Flaxman Gallery，+X 朝 South Wing。图上正对门廊时朝右是 +X。以 2.54 m 的柱距作为尺度先验。平面上的坐标和高度都以米计，末位小数用于重复生成，不表示测量精度。

1. [单张相机](../tools/axis_fit.py) 联合估计视点、焦距和镜头的三维朝向。单独拟合 31 个高位控制点，平面投影距离的中位数为 7.31 px，均方根为 10.97 px。
2. [四视点联合调整](../tools/medallion_adjustment.py) 令同一块石头在四个方向共用圆心和半径，以稳健损失限制少数遮挡点的影响。调整后高位照 31 点残差中位数 6.88 px，均方根 10.79 px。四月正面 32 点中位数 5.07 px，均方根 9.75 px。取舍是允许正面建筑点的误差比只拟合正面时稍大，同时校正纪念石与台阶之间的距离。没有独立的留出点检验，故只报告拟合残差。
3. 在 [前次估计](../survey/stone.json) 中，前景圆心离柱列约 21.56 m。加入屋顶视角和四月照片后，采用 [联合解](../survey/axis_ties.json) 中的圆心 (−0.127, −25.173)，外半径 0.953 m。雨滴、铭文、排水和低机位均使用同一参考点。较早的试片和早期工程保留了原解。
4. [弧线追踪](../tools/axis_setts.py) 把屋顶相机光线与 z = 0 的交点带入庭院坐标。针对八道曲线和侧向扇面分别拟合圆心、半径与起止角。八个半径从约 1.91 m 增加到约 133.76 m。最后一段可见弧很浅，半径的绝对值尤其不可靠。拟合误差是对亮度峰值的局部偏离，不能换算成完工尺寸误差。记录在 [radials.json](../survey/radials.json)。
5. [生成器](../architecture/axis.py) 先建立石条的扫掠带，再裁剪其余矩形板和排水槽。几何测试核对了 2,065 块深色小料、3,286 块整板、1,005 块切边和 7 块嵌石，共 6,363 个轮廓。对相交包围盒逐对求多边形交集，未发现超过 1 mm² 的正面积相交，也没有板块压入纪念石。详见 [测试数据](../logs/axis_verify.json)。
6. 庭院最低点、铺装的真实排水坡向和不可见的切缝均缺少测量。水膜是视觉模型。气候求解网格的精度也不足以模拟单个石缝内的毛细流动。

## 抬头看门廊

[石作模块](../architecture/raking.py) 按航空照片可辨认的轮廓重建两侧下沉口，分别加入两道拱口、深色后窗、拉杆、管线、斜面采光罩和 18 块玻璃。18 条穿过玻璃跨中的垂直检测线都能从上方看到玻璃，穿过前版实心台基的假象已经排除。拱洞深度、内部承托和玻璃后方的用途尚无剖测资料，属于建筑解释。相机 1890、1891、1899 可核对。

三角墙进一步后退到有挑檐的位置。坡面沿落水方向做咬边和错缝，边缘转换为引水槽、压顶和深灰泛水。屋脊金属步板与栏杆收束到旗杆下方。浅绿色表层依照高位实拍取色，金属种类、老化程度及接合构造均为推测。相机 1892、1893、1896、1898 可核对。

纪念墙和侧墩的 189 块料石各有独立的切肩和边口。每个顶点写入到竖缝、横缝、上滴水边的距离，三组距离进入名为 Open bedding 的 Blender 着色属性，驱动石灰、渗流和侵蚀。划分为 38 个网格批次，检查了双向封边、法线、体积和属性长度。[几何检验](../logs/raking_verify.json) 只覆盖这一组料石。铭文是四行切入墙体的字槽。重建证据不足以确定每道加工痕迹、字槽深度或具体历史修补时间。

## 日期与外观

[April 27 正面实拍](https://commons.wikimedia.org/wiki/File:University_College_London_2026-04-27.jpg) 的 UCL 200 小标记为深底浅图。另一次竣工摄影中浅色标牌与图案的明暗关系相反。Neilcott 的图像 URL 含 2026/04，但下载的 007 和 011 照片所带拍摄元数据均标为 2026 年 8 月 12 日。文件夹名不能用于断定拍摄日期。工程的 `april` 灯光同时选择四月牌面，其余预设采用另一版本。切换效果是对照片的解释，不断言校园实际更换的日期。

摄影视角可在 Blender 的 00 • UCL Studio.py 中设置。相机 1880–1883 自动采用各自的宽高比。相机 1884–1889 检查地面，1894、1895、1897 检查石面。附有单独的 [局部建模工具](../tools/mason_shop.py)，只需观察基座时可用 `--lower` 降低内存需求，该选项在后台以简化柱列代替完整上部，仅用于工作检查。

从 20_London 工作目录使用依赖齐全的 Python 可重跑测试。只作日常建模时无需重新拟合。

```sh
python tools/axis_test.py
python tools/raking_test.py
python tools/mason_shop.py --lower 45 1894
```

