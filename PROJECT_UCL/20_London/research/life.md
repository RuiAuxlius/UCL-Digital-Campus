# 从校门到阅览室

## 人物来源

行走、骑车、等人、坐在台阶上和在 Donaldson 学习的角色是为作品安排的群演。模型未采集任何 UCL 学生或员工的影像。人体和服装以 [Digital Reality Lab 的 HSRD-100](https://huggingface.co/datasets/digitalrealitylab/HSRD-100) 为基础，沿用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。每一份所选样本的来源网址、原作者、许可和 ZIP 校验值保存在 data/performers 中同编号的 JSON 里。处理包括网格修补、贴图缩放和色彩处理、附加服装和遮雨用品、重新放置关节点、蒙皮、动作、布料压缩、不同角色的调色和路径。模型在校园里的身份、时间和位置均为虚构。校内家具、车辆和道具由项目脚本制作。更多来源见 [CORE](../CORE.md)。

## 同一副骨架的不同坐姿

台阶、圆桌、橡木靠背椅采用不同动作库。座面高度和桌面高度独立量取自模型，人物以髋部、肩、肘、手腕和落脚点约束。手臂动作按桌面任务区分。后背和椅面接触处的衣服由形态键轻微压平，原有静态网格仍在基础形状中。靠近镜头时可以停止时间线，在各个 Rest 骨架上进入姿态模式并覆盖动作。

* Rehearsal.blend 包含步行和等候。步幅按角色调整，动作者的落脚标高以路面和台阶为准。
* Break.blend 包含门廊台阶和 Main Quad 咖啡座。行李、杯子和笔记是单独的集合实例。
* Runners.blend 保存踏板、前后轮、车架、穿过路口和停下时的独立动作。
* Pages.blend 对应图书馆的 14 个座位。以 0.474 m 座面、0.776 m 桌面为基准，七套姿势各抽查 24 帧。数字是场景约束。真实桌椅尚无实测。读书、打字、写字、短暂休息和相互看向对方分配在两侧，保留两条通向书架的走道。

图书馆近景为 CAM 1790–1793，横穿阅览室的镜头为 CAM 1811。下方链接可检查从姿态试验到实际放置的差别。

[坐姿几何测试](../tests/reading_check.jpg) · [桌、椅和地面约束统计](../data/cast/Pages.json) · [房间与资料](gallery.md)

角色已在工程中完成绑定。本地源资产有需要时才重建。在新项目副本的 20_London 目录执行下列命令会替换本地演员库，重新构建主场景时可以使用新库。保留 data/cast/marks.json 和 extras.json 中的人工修订。

```sh
PY=../../.venv/bin/python
"$PY" tools/company.py
"$PY" tools/seating.py --save
"$PY" tools/cycling.py
"$PY" tools/reading.py --save
"$PY" tools/readers_place.py
```

## 街道与路径

[Camden 的 West End Project](https://www3.camden.gov.uk/westendproject/the-project/) 是 Gower Street 双向与自行车设施的依据。公交车安排在 Euston Road，校门前为出租车、其他小型车辆和骑车者。站牌、车辆尺寸、车型和线路参考见 [CORE](../CORE.md)。路线、车流密度、停留时间和随机相位是艺术调度。车辆不读取交通数据。

检测分为三层。第一层利用脚底几何与预设场地做接触检查。第二层在 Blender 动作曲线的实际帧上，用方向包围盒、圆盘或胶囊体检测群演、车辆和活动机位之间的距离。第三层用相机到静态网格的距离检测建筑和家具。下载版漫游器对车轮、转向和路口停走另做复核。检测结果覆盖脚本规定的路径。任意自由漫游和个别衣褶仍可能穿模。
