# Wilkins Building · 从 Main Quad 到两层公共空间

在 Blender 的「27  /  Inside Bloomsbury」集合里预览 40–49 号镜头。在「28  /  Walkthroughs」里选同名漫游摄影机，设为活动摄影机后从第 1 帧播放。轨迹在本地模型坐标中以米为单位，模型会保持门扇打开，实际开放区域和参观时间以学校通知为准。

| 镜头 | 空间与观察点 | 建模依据与不确定性 |
|---|---|---|
| 40、41 | 门廊、Flaxman Gallery、天眼与环形长椅 | [UCL Art Museum 的馆藏说明](https://www.ucl.ac.uk/museums-collections/ucl-art-museum/flaxman-gallery)记载穹顶下的石膏模型与圣米迦勒群像。[UCL 的 2012 改建记录](https://www.ucl.ac.uk/library/flaxman-gallery-oculus-and-new-exhibition-gallery)和[竣工相册](https://www.flickr.com/photos/uclnews/albums/72157632059332766/)说明玻璃基座、环椅及上下视线。模型的翅羽、衣褶、人物和墙面浮雕是简化造型，数量和细节未经馆藏逐一比对。 |
| 42、43 | Donaldson 法律阅览室中轴与桌边 | [Main Library 简史](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/main-library)记录最初馆舍于 1849 年启用。[法律馆藏指南](https://library-guides.ucl.ac.uk/law)和[图书馆自导游](https://www.ucl.ac.uk/library/sites/library/files/main-self-guide.pdf)确定楼层及上台阶的位置。拱券、长桌与端墙参见[馆舍历史资料](https://www.ucl.ac.uk/library/sites/library/files/resource-amenities.pdf#page=2)。七开间、拱壳和采光带取估计尺寸，端墙装饰、绿台灯、书序及桌位采用展示布置。 |
| 44、47、49 | 地面层 Octagon 与南北回廊 | [UCL200 展览平面与无障碍说明](https://about.ucl.ac.uk/ucl200-exhibition/access-resources/access-and-sensory-map/index.html)核对回廊、展览与花园关系，另参见[校方工程记录](https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade)。展柜里的书、陶器、画面和年代展板为示意。 |
| 45 | Jeremy Bentham Room 经侧门至 Wilkins Terrace | [学生会场地表](https://studentsunionucl.org/how-to/clubs-and-societies/how-to-book-union-room)列出木地面、投影、两种到达方向和 110 人场地安排。模型采用 11 行、每行两组五席。讲台、顶棚、挂灯、讲座内容和家具位置为演示设定。 |
| 46 | Garden Room 小型室内乐演出布置 | [室内乐会演出信息](https://www.ucl.ac.uk/chamber-music/concert-diary)标明地面层 South Cloisters。[钢琴说明](https://www.ucl.ac.uk/chamber-music/piano-hire)确认室内的 Steinway。三角钢琴长约 2.22 米，36 个座位，摆位、盖板角度及音响装饰均为估计。 |
| 48 | Membership 入口、折返梯与上层平台 | [校方 2026 年 2 月通告](https://www.ucl.ac.uk/library/news/2026/feb/main-library-entrance-reinstated-following-refurbishment-works)记录主入口恢复使用。[校内标识手册](https://www.ucl.ac.uk/estates/sites/estates/files/ucl_signage_manual.pdf#page=81)与[伦敦建筑调查第 19 号专题](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=109)用于判断相邻空间。梯段、前室、柜台及门洞位置需要现场校准。 |

## 阅读模型

[模型脚本](wilkins_inside.py)中 `G`、`B`、`F`、`D` 分别表示回廊 0.704、Jeremy Bentham Room 1.214、Flaxman Gallery 5.445、Donaldson 6.565 米的模型标高。基准面为门廊前庭，数值精度用于让台阶和楼板对齐。既有壳体与门廊见[两翼研究](../01_Research/wings.md)和[门廊研究](../01_Research/portico.md)。调整标高后也要检查门楣、楼板、灯具和相机控制点。

六条漫游分别从门廊到 Donaldson、北门到 Octagon、南门到 Octagon、Membership 到 Flaxman、Octagon 经 Jeremy Bentham Room 至露台、日式花园经南廊到 Garden Room。局部镜头可穿过实际几何门洞。室内大部窗采用带实体窗棂的发光漫射面，窗外景物未逐窗贯通。二层其他学科馆藏、全套展厅、升降机运行、地下餐厅及非公共房间仍待建。不要据此判断楼宇的真实通行或无障碍条件。

## 恢复与复检

以项目内配置好 bpy 的 Python 为准，在 `19_Campus` 中执行。以下命令使用新草稿名，重建不会写入正式主工程。保留相对目录、`../04_Scripts`、GIS 数据和材质资源。若只改摄影机，无需再构建前几代 .blend。

```sh
PY=../../.venv/bin/python
"$PY" tools/test_wilkins.py
"$PY" build_campus.py WilkinsReview --draft --modules wilkins_inside --start 40
"$PY" audit_walk.py WilkinsReview --full
"$PY" make_plates.py WilkinsReview 40,41,42,43,44,45,46,47,48,49 --width 960 --spp 8
```

纯几何预检沿六条折线每隔约 12 厘米检查一次，结果写入 `logs/wilkins_preflight.json`。它只检查新增模块中的实体，无法检测原有栏杆与墙体。对比过早期试片后，降低了 Donaldson、回廊与两个活动室的照度，改了 JBR 侧门绕柱路线，增设南门门厅，截短前庭两端挡住台阶的铁栏，并清理日式花园桥头旧玻璃。最终以同一版本 `logs/*_walk.json` 中的逐帧检测和实拍对照为准。

## 最有价值的补拍

1. 地面层从南北回廊各拍一组沿轴线的正反向照片，再拍 Octagon 四个开口。画面保留墙地交界、门口、窗台和顶棚。南门转角至 Garden Room 及花园连桥处优先。
2. 在可拍摄的时段记录 Flaxman 环椅、玻璃基座、石膏群像正侧面，以及向上看穹顶和向下看 Octagon 的视角。记录相机离地高度与一段可量取的椅面宽度。
3. Donaldson 两端各一张平视全景、一张侧拱与顶棚接缝、一个桌灯和椅子的近景。JBR 与 Garden Room 各拍四角、门对侧、灯具和地板。保留原始焦距与拍摄日期，避免广角拉伸。允许测量时记一段柱距或地砖边长。拍摄前遵守场地规定，避开人物、证件和电脑画面。
