# Graduate Hub 与 Print Room Café 对门

## 在模型里走

从 Wilkins 的 South Junction 走向 UCL Art Museum，沿南翼展墙到第一个开放侧门，经过四级台阶到下层。左转进 Graduate Hub，右转进 Print Room Café。也可以从 South Quad 的咖啡馆外门进，穿过咖啡馆和同一条走廊，进研究生学习区。

| 镜头 | 位置 | 可见的细节 |
|---|---|---|
| 1720–1724 | 南翼走廊、台阶、咖啡馆、Graduate Hub 入口 | 展墙上新开洞口、两侧扶手、对开门、外廊告示板、门牌 |
| 1725–1729 | 打印区和 24 座研讨室 | 打印扫描一体机、白板、投影仪、24 把叠放椅、嵌入式桌面电源 |
| 1730–1733 | 连接走廊、中部共享厨房 | 三台微波炉、三台柜下冰箱、热水装置、水壶、水槽、回收桶 |
| 1734–1739 | 学习室 | 15 台台式机、白色高台和金属高脚凳、8 个独立学习位、8 座共享长桌、两把高背椅及弯木边桌、桌面和落地供电 |

六条新路线分别从 South Junction 与 Print Room Café 进来，继而到研讨室、厨房、学习室和靠墙的独立学习位。原有 G17 与咖啡馆动线保持可走。桌椅、面板、书、电脑和插座都是立体构件。模型中的文字、草图及标识按展示需要新绘。

## 依据和把握程度

- [UCL Library Services 的研究生空间目录](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/postgraduate-spaces)给出 South Wing 地下一层、和 Print Room Café 相对的位置。以它公布的 24 座、15 台电脑、3 台冰箱、3 台微波炉、热水设备、2 把休闲椅与供电条件为准。8 个小隔间和共享桌的座位数是设计估计。照片中高背椅、黑色软包分节、红色侧翼、浅木弯桌、白高桌与黑凳是此次家具造型的依据。
- [研究生实地记录，2024 年 2 月](https://www.ucl.ac.uk/library/news/2024/feb/graduate-hub-review)说明从图书馆方向下楼后，South Junction 的走廊通往咖啡馆和 Hub，房间相连，厨房居中。依此安排从南翼、室外咖啡馆两种连续进入方式。
- [2013 年初版空间说明](https://www.ucl.ac.uk/library/news/2013/oct/graduate-student-ucl-visit-graduate-hub)及[2019 年翻新公告](https://www.ucl.ac.uk/library/news/2019/jun/investing-postgraduate-learning-space-ucl)用于辨别不同年代。选择翻新后的酒红、炭黑和白色家具。早年橙色沙发未照搬。
- [Print@UCL 设备目录](https://www.ucl.ac.uk/isd/services/print-copy-and-scan-services/about-printucl-service/student-printer-locations)列出该处有彩色 A4 打印服务。型号、朝向和墙上操作提示为示意。
- 现场尚缺标尺、近期平面和门洞全景。下层横廊的轴线、步数、吊顶高度、照明、柜体和隔断布局按既有建筑网格估计。真实楼层名沿用 South Wing basement。项目局部原点跟随低处的咖啡馆入口地面，模型内主走廊、厨房与咖啡馆地面标高依次为 0.704、0.054、0.032 米，咖啡馆铺面层另计。这里的高差只用于使虚拟步行连续，与校园测量高程有区别。开放门扇仅作展示。真实使用对象和入场条件以校方为准。

## 复现和校核

将 architecture/graduate.py 放在 medical、gallery、maps_faculty 之后注册，沿用校区的 prepare、build 和 apply_materials 三步。prepare 在构建南翼前声明地下空腔，建造咖啡馆及 G17 走廊时对新生成的指定墙段局部开门，随后恢复校园生成器原状态。物件集合以 62 Wilkins / 13 Graduate Hub 开头，家具原型以 Hub | 开头。独立检查命令从 PROJECT_UCL 目录执行，python 是已安装 bpy、NumPy、Shapely 的工程解释器。

~~~sh
python 20_London/tests/maps_test.py maps_Gtest --hub --dry
python 20_London/tests/maps_test.py maps_Gtest --hub --audit --views 1720,1722,1726,1732,1734,1735,1736,1738 --width 640 --samples 5
~~~

小场景包含南翼原始外壳、咖啡馆、G17 展室和 Graduate Hub。G17 老路线只校核进入本局部后的部分。单独调试阶段使用三角面预检，修正了研讨室开门回转处净距、打印区和休闲椅旁机位。局部预检不包含外部街景、相邻建筑对照明的影响或任意用户路径。

局部 Blender 路径复核见 [graduate_qa.json](graduate_qa.json)。以 24 帧每秒从实际相机动画曲线取点，对眼、胸、膝高度、逐帧位移和脚下地坪做相交检查。本轮为节约内存关闭倒角。8 条路径合计 2,727 帧无标记，含新增 6 条约 76.55 米、1,497 帧。新路径最近眼位与最近身体采样点距网格均约 0.205 米，视点至下方表面 1.512–1.763 米，最大逐帧转向约 2.33°。不涵盖自定义移动、个别角色的身体宽度及后续合并层可能造成的变动。

现场复核最有帮助的参考是南翼与 Print Room Café 对门的一张双向广角、依次从研讨室、厨房和学习室的门槛朝室内拍的三张照片，以及从学习室向门口拍的一张。最好能包含一个可换算尺度的门框或一排坐席。请遵循场馆拍摄要求并避开使用者及屏幕。
