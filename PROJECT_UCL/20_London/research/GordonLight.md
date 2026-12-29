# 雨棚下的蓝光

[剧院总图与场地资料](westend.md)　·　[舞台与配乐](Recital.md)

从 Gordon Street 向南看，剧场有三种不同尺度的灯光。高处的混凝土拱下偏暖，窗间有较窄的竖向亮带，入口的蓝光集中在雨棚和手写字的侧面。下方能透过玻璃看到大厅里的暖光。片中镜头从街道向台口切换时，雨棚的蓝和窗内的暖色换成后幕和琴盖上的两种光。

## 观察

- [剧院的图像导览，第 4 页](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=4)用于门位、扶手、玻璃顶棚和楼梯关系。门外四级，过门后再上七级。导览只给出总级数。具体标高来自本项目的入口配准。
- [Dan Farrar 日间细部 25006-BBT-022](https://www.danfarrar.com.au/bloomsbury-theatre?itemId=q3cby648p5ry1d8ony2vv5rufdvage)显示招牌有白色前脸和较深的钴蓝色回边，背后由横杆和连接件承托。[夜间近景 041](https://www.danfarrar.com.au/bloomsbury-theatre?itemId=cn04iahj6lc14rfof7waxu707t7mjh)中，字面局部反射暖光，蓝光沿侧面和玻璃边缘透出。标牌不能用等粗、四面同亮的圆管表现。
- [027](https://www.danfarrar.com.au/bloomsbury-theatre?itemId=pqswu8yfrkquf3xp1cosi04fnz1lzt)用于拱下灯色和侧墙体量。[029](https://www.danfarrar.com.au/bloomsbury-theatre?itemId=7khb4utju93zl3z1q9ha8yp47m1njx)用于贯通的底层玻璃、两端入口、沿墙陈列区和车架关系。中央各幅画面是项目自制节目单。略去照片中的临时施工围栏。拍摄日期未独立确定。出版物和照片中的商户贴字、横幅与告示不完全一致，此处采用通透的晚间陈设。照片仅供观察。

## 建模

[原始笔画](../architecture/westend_arrival.py)是按照门头外观在立面里重新绘制的折线。[gordon_light.py](../architecture/gordon_light.py)修圆连接点，将宽度不同的笔画合并后保留相交处的轮廓与字腔。使用约束三角剖分封闭每层，分别挤出后壳、蓝色透光段与正面。悬臂、连接钢片、托片、螺头和线缆保留为几何。模型包围尺寸约 9.93 × 1.92 米，取字的大笔画作为对齐点，非测量值。高处设十个洗亮混凝土的光源，另加窗间竖灯。

两处雨棚有独立分片的薄玻璃和钢制边框。玻璃表面用世界坐标求到四边的最近距离，发光强度按距离指数衰减，叠加微小水痕与 Fresnel 反射。附近的墙、台阶和扶手由面光源照亮。玻璃厚度、材料、光源类型和功率为视觉解释。没有读取剧院照明控制系统。[光照控制](../architecture/optics.py)让蓝调、夜晚、日间与雨后使用不同强度，1981 摄影机日照动画中相同数值会随太阳高度变化。原生预览用光场和简化的高光、玻璃、发光回边代替路径追踪。

## 验证

[原来整面发亮的门头](../tests/we_T8_1351.png)　·　[修订后的玻璃和字壳试光](../tests/gdl_a_1093.png)　·　[剪辑画幅下的三个投影](../tests/GordonPost.jpg)　·　[几何检查记录](../logs/gordon_study.json)

试光文件只含入口、少量背景和简化天空。两幅不是同一机位的光度比较。正式第 14 镜覆盖第 1,063–1,116 帧，镜头移轴从 0.011 逐步增至 0.081。最早版本末帧的 B 字上缘超过取景框约 6.5%。修改后所有字形在 54 帧中的上下左右余量均大于画幅对应边长的 6.5%。几何检查另对每一条边做相反方向的配对，检查退化面、面积、挤出体积和相机深度。投影图只检查轮廓和构图，不作为效果图。

在 20_London 目录运行。第一行不调用 Blender。后两行仅渲染试光用的街景局部。

```sh
../../.venv/bin/python tools/gordon_study.py
../../.venv/bin/python tools/sign_light.py --width 960 --spp 9 --tag blue 1063 1093 1116 2059 2060 2062
../../.venv/bin/python tools/sign_light.py --width 960 --spp 9 --tag day --day 1093 2059
```
