# Bloomsbury Theatre · Gordon Street 15 号

[theatre.py](theatre.py) 将主剧场嵌入街区原有外壳，入口与 Student Centre 沿 Gordon Street 并列。场景表现开演前、观众尚未进场时的灯光。载入整合工程后，在集合「30 Bloomsbury Theatre」中可分别编辑入口、门厅、楼梯、两层座椅、声学构件及舞台。摄影机 78 观察门厅，79 从楼座俯看台口，88 从舞台朝向观众，89 由池座侧面看幕布。两条轨迹分别由街侧上台阶进入池座、从门厅经折返梯进入楼座。

## 公开资料与建模取舍

| 核实依据 | 在三维模型中的处理 |
|---|---|
| [UCL Estates 改建项目](https://www.ucl.ac.uk/estates/case-studies/2021/sep/bloomsbury-theatre)与[重新开幕报道](https://www.ucl.ac.uk/news/2019/feb/bloomsbury-theatre-reopens-following-major-renovation)记载 1968 年初次开放、2019 年重新启用以及 541 席大剧场。 | 541 个可编辑的座椅实例共用四种椅面。池座 13 排共 355 席，楼座 6 排共 186 席。座位分区按模型空间拟合。[场地租用页面](https://bloomsburytheatre.com/venue-hire)另列 545 人，学校资料之间存在差异。本版采用场方 2026 年技术说明中的 541 席。 |
| [剧院 Visual Story，图页 4、7、12、13](https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=4)说明入口的 11 级踏步、蓝色招牌、玻璃门、门厅、咖啡区、酒吧、两层座席及红色软包。 | 保持台阶级数与门厅至池座的转向关系。侧边入口、检票口、通道长度、蓝色字牌形式、楼梯坡度及各层精确高度按建筑外壳估算。实际售票处与吧台设备尚需现场核对。 |
| [剧院技术说明，Revision K，2026 年 6 月，第 2、7 页](https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=7)列出座位数与舞台尺寸。 | 舞台墙间距 24.240 米，台口宽 9.130 米、高 7.235 米。台后墙至台口 9.350 米，至伸出式前台边缘 11.910 米。模型使用黑色舞台面，前台固定于舞台高度，麦克风、凳子、蓝幕和红帷幕是展示布置。 |
| [《Survey of London》专题 19，第 274 页](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=274)介绍曲面反射板和黑色木饰面。另参照 Nicholas Hare Architects 的[主剧场](https://www.nicholashare.co.uk/projects/view/bloomsbury-theatre)及[前厅和咖啡区](https://www.nicholashare.co.uk/projects/view/bloomsbury-theatre-foyer-and-bloomsbury-caf%C3%A9)改建项目。 | 以分段弧形顶板、竖向木条、暗色墙板、暖色筒灯和楼座弧形栏板表现声学构件。仅为视觉重建，未建立声学模拟。 |
| [街区数据与授权](geo/LICENSE.md)，© OpenStreetMap contributors，way 383553353 与相邻 681098586。 | 保留旧立面的大部分混凝土拱券、幕墙和上部砖体。依据观众动线图选择台口方向，舞台塔在模型中的位置未获实测支持。地下 Studio、运动设施、后台工作间、升降设备、乐池、复杂吊挂系统与其他楼层未完整建模。 |

## 验证与重新生成

在 `19_Campus` 内用项目 Python 环境执行，保留上级目录中的几何脚本、投影资料、材质贴图和本地街区数据。纯几何预检只检查本次新增实体，整合工程需再对原建筑壳体与实际相机路线检测。两条路线的折线长度约为 38.50 米与 48.13 米。数字用于在模型中验证动线，不能作为现场导航资料。

```sh
PY=../../.venv/bin/python
PYTHONPATH=tools "$PY" -c "import aisle_probes; aisle_probes.run('theatre','theatre_preflight.json')"
"$PY" build_campus.py TheatreReview --draft --modules theatre,bloomsbury --start 79
"$PY" audit_walk.py TheatreReview --full
"$PY" make_plates.py TheatreReview 78,79,88,89 --width 960 --spp 8
```

## 现场校准建议

从街对面拍下招牌、雨棚、台阶及相邻 Student Centre 的完整关系。经剧院允许，在空场期间从门厅两端、池座和楼座中轴各拍一次平视及仰视，并从前排侧边回拍楼座栏板。最有价值的尺度参照是相邻双座的中心距、两排间距和门厅地砖尺寸。请避开观众、工作人员、票面和进行中的演出。
