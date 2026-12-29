# Gower Place、Physics 与 Slade

## 场景边界

北区在原校园坐标系中建模，1 Blender 单位对应 1 米。入口以开门参观的情境呈现，真实校园可能需要预约或刷卡。这里的走线用于看模型，实际到访应按校方指引。模型没有纳入非公开空间的平面资料。

| 楼宇 | 建出的范围 | 仍需实地核实的部分 |
| --- | --- | --- |
| Kathleen Lonsdale Building | 约 96 米街面、山墙、两列凹槽柱、铁艺楼梯、门厅、化石展柜、回转楼梯、楼上前室、学习区和教学室 | 柱头雕刻取照片比例。后立面、机房形态和教学室位置按可用空间推定 |
| Physics Building | Gower Court 台阶、入口、北翼和 Gordon Street 临街段、E 层翻新走廊、学习室、上层教学实验室、通往 North Cloisters 的楼梯 | 教学室的平面、桌位及实验器材均为代表性布置。连接段按两个入口之间的距离和高差拟合 |
| 25 Gordon Street | 原 University Hotel 的 L 形高层、两端凸窗、双层折线屋顶、后院 Harrie Massey 讲堂投影室 | 建外观和门窗，室内及剧场不开放 |
| 3 Gower Place | 旧 Health Centre 的四层架空玻璃体量、两层圆角裙楼、柱下通道、临街入口 | 上层办公室和裙楼内部不开放 |
| Slade School of Fine Art | 保留 Main Quad 旧北翼的外壳，开通弧形入口，新增内楼梯、接待、展厅、雕塑工作室和夹层 | 美术作品为本模型原创。后方工作室在既有 008 屋面内重建弧形内顶。实际屋顶接驳、采光带和夹层具体位置待测 |

### 导览

| 镜头 | 内容 |
| --- | --- |
| 131–133 | Gower Place 中轴、街面回望和 KLB 门槛 |
| 134–136、236 | 金属扶栏、地学标本、恐爪龙骨架、楼梯上下两方向 |
| 137–138 | 学习区、声学吊片和带木桌的教学室 |
| 139–144、235 | Physics 门口、E 层走廊、学习室、实验室、光学台、North Junction、陈列柜 |
| 145–146 | Gordon Street 街角、Harrie Massey 与 Gower Court |
| 147–149、234 | Slade 弧形门廊、楼梯、展览空间、后部雕塑工作室 |

入口与室内可以连续步行。十条路径按名称注册，由总工程分配动态编号。较长的跨楼走线从 KLB 正门前沿 Gower Place 出发，穿过 3 号楼下公共步行侧进入 Gower Court，再沿台阶进入 Physics。另一条从 Wilkins 的 North Cloisters 进入 Physics。第三条从 Main Quad 进入 Slade，再走到雕塑工作室。

## 资料和取舍

### 地形和轮廓

[OpenStreetMap 的数据许可及署名](https://www.openstreetmap.org/copyright) 适用于 © OpenStreetMap contributors 的轮廓及入口锚点。参考校园底图中的 [40269405](https://www.openstreetmap.org/way/40269405)、[847530492](https://www.openstreetmap.org/way/847530492)、[50059491](https://www.openstreetmap.org/way/50059491)、[40205767](https://www.openstreetmap.org/way/40205767)、[847530475](https://www.openstreetmap.org/way/847530475)。前四处替换旧体量，最后一处改正原来会挡住通道的实心体量。低部穿廊沿步行线 [595571802](https://www.openstreetmap.org/way/595571802) 和车行线 [1182205019](https://www.openstreetmap.org/way/1182205019) 的关系布局。

在本地 survey/topography.py 中按建筑坐标抽取英国 Environment Agency 的 1 米 DSM 和 DTM。相关来源及校验记录在 survey/*.source.json。以下数值使用 ODN 海拔。校园工程沿用旧地面零点，因此表中的楼高依据临街高差换算，楼内外没有精确的路面坡度。

| 横断面 | 典型观测 | 建模处理 |
| --- | --- | --- |
| Gower Place | 通行面 DSM 中位数 26.00 米，KLB 屋脊一带 47.15 米，局部 47.7 米 | 屋脊约 21.42 米。沿街 DTM 中位数只有 24.35 米，包含低于路面的区域，因此没有直接采用全楼 DSM 减 DTM 的数值 |
| Gower Court | 从入口向院内渐低，约 25.3 到 23.7 米。Physics 教学楼屋顶约 45.2 米 | 屋面 20.38 米，上有屋灯和设备。楼梯间和二期接驳处更高 |
| 原旅馆 | 路面约 25.4 米，主屋面约 56.9 米，投影室约 33.6 米 | 主屋脊 31.73 米，细烟囱略高。讲堂后凸体约 8.5 米 |

### Kathleen Lonsdale Building

[Historic England 名录 1322169](https://historicengland.org.uk/listing/the-list/list-entry/1322169) 记录 F. M. Simpson 在 1912–13 年建造的化学楼。按名录和照片设置两侧八开间、前突端部、双列柱、Tower of Winds 柱头、窗下花饰和双向台阶。两端的附加回折墙及屋顶扩建来自地块和测高推断。

[Levitt Bernstein 的改造项目](https://www.levittbernstein.co.uk/project-stories/kathleen-lonsdale-building/) 提供正面大图、入口和现代教学空间的摄影参考。入口展柜内骨架采用独立三维关节、肋骨、脊柱和支架。[Survey of London 第 19 号专著中的 KLB 章节](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=220) 将实物描述为 Deinonychus 骨架翻模。模型表现其尺度、朝向与展示方式，骨骼形态有艺术简化，不能作为科学图鉴使用。

[AccessAble 的 KLB 实景](https://www.accessable.co.uk/ucl/access-guides/kathleen-lonsdale-building) 用于核对两侧台阶数、门宽、接待位置和楼梯扶手。[UCL Earth Sciences 的 Rock Room 资料](https://www.ucl.ac.uk/mathematical-physical-sciences/earth-sciences/facilities-and-infrastructure/rock-room) 提供藏品主题。可走到的矿物柜属于本场景学习区，Rock Room 本身尚未完整复原。

### Physics 与 Gordon Street

[UCL 的 Physics 到访说明](https://www.ucl.ac.uk/mathematical-physical-sciences/physics-astronomy/research/research-groups/high-energy-physics/how-find-us) 说明了 Gower Court、North Cloisters 和楼层字母之间的关系。[AccessAble Physics 实景](https://www.accessable.co.uk/ucl/access-guides/physics-building) 用来核对外部七级折角楼梯、黄色踏步边沿、雨棚标识、玻璃入口、旧木门和 Wilkins 一侧的七级台阶。部分旧图中地面呈绿色。[UCL Physics & Astronomy 2023–24 年报第 27 页](https://www.ucl.ac.uk/mathematical-physical-sciences/sites/mathematical_physical_sciences/files/annual_review_2023-24.pdf#page=27) 有修缮前后对照，E 层走廊采用较新的浅木拼花、深灰周边、明亮拱顶、借光窗、吊灯及木格栅展柜。

[Survey of London 第 19 号专著第 203–207 页](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=223) 说明了 Richardson 的早期 Ramsay Laboratory、战后教学楼、1960 年代接驳段与 Harrie Massey 讲堂的关系。Gordon Street 的历史方案图曾画有大型雕刻饰带，建成时方案简化。本模型采用底层 Portland stone、上部砖墙，保留无主门的临街面。实验教学空间设于上一层，展陈器材是静态模型。

[原 University Hotel 楼史](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=277) 及 [Triton 修缮照片](https://www.tritonrestoration.co.uk/wp-content/uploads/2026/01/25-Gordon-st-Data-Sheet-Approved-1.pdf) 用于核对 25 号楼的红砖、白色分格窗、端部凸窗、屋面和细烟囱。[原 Health Centre 楼史及图 131–132](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=210) 确认了 3 Gower Place 的架空设计及转角，采用近年照片中的浅色裙楼。

### Slade

[Historic England 名录 1113056](https://historicengland.org.uk/listing/the-list/list-entry/1113056) 用于外部北翼位置。[AccessAble North Wing 入口照片](https://www.accessable.co.uk/ucl/ucl/access-guides/north-wing) 用于门扇、花盆、弧形入口台阶和内楼梯。[Fraser Brown MacKenna 的改造说明](https://www.fbmarchitects.com/project/slade-school-of-fine-art-university-college-of-london/) 提供了高空间、局部夹层、弧形金属屋面和钢结构工作室的参考。作品、展签、挂画顺序和展厅内墙为开放日情境中的设计。参考照片均只用于人工观察，未作为模型纹理或交付资产。

## 复建与检查

在 20_London 目录并使用总工程的 Python 环境。脚本只跑局部模型，输出写在 tests/north_*，可将 python 换成已安装 bpy 的项目解释器。

~~~sh
python tests/north_levels.py
python tests/north_test.py north --geom --legacy
python tests/north_test.py north 131,134,139,140,142,145,149,234 --legacy --audit --width 640 --samples 4 --tag review
~~~

几何模块由 architecture/north.py 组织。north_parts.py 管理方向、表面和公共细节，north_klb.py、north_hotel.py、north_physics.py、north_slade.py 各自管理楼体。全场合成时在旧楼生成前调用 campus_api.begin，生成旧楼后调用 finish，再先执行 wilkins_inside.build 和 links.build，后执行 north.build。网格生成后用 north.apply_materials 设置肌理。旧 Wilkins 和 Slade 源文件无需修改。

局部测试的 --legacy 加载毗邻的旧体量、原入口铺装和原有 North Cloisters 内衬。导通接缝时程序会按材质、组名及八角坐标定位原内衬的一块板，命中后日志出现 NORTH • Wilkins lining connected。若旧版几何升级导致未命中，先核实这块板的位置。不会注册跨楼步行段。走线测试用 Blender 场景射线约每 8.7 厘米取样，在眼、胸、膝三个高度检查障碍，向下检查地表。通过代表这些采样点的局部净空正常。额外人物、树木和总工程的最终灯光需在合并后复检。局部测试只设简化地台，外围街区由总工程补齐。

本次摄像机复核使用 22 个建筑机位、3 个诊断机位以及十条步行路径。在旧楼接入和街道铺装后，tests/north_court_walk.json 共记录 5,224 个检查点，未发现脚下悬空、超过阈值的高差或近身碰撞。局部测试保留 008 的简化树木，外围街区和街道人物由全场合成阶段加入。

## 后续实拍优先级

1. KLB 从入口正面、两扇门之间、接待台斜向楼梯和半层回望各拍一张。另拍一张骨架侧面，便于核对标本底座和尾部角度。
2. Physics 从院内对准门檐并拍到两侧楼体，再从走廊首尾朝内各拍一张，核对拱数、木门间距和标本柜。教学室若能在开放日获准拍摄，优先取门口左右角和窗边回望。
3. Slade 若开放参观，补拍入口楼梯向上、楼梯上平台回望，以及后方工作室和旧楼接缝。拍摄中避开人脸、屏幕内容、门禁和非公开实验空间。
