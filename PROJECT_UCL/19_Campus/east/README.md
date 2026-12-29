# UCL East · On two banks

[打开本地图集](East.html)　·　[可编辑场景](../../10_Master_Scenes/UCL_East_001.blend)　·　[过桥影片](Thornton_Bridge_4K.mp4)　·　[Mac 自由漫游](开始探索.txt)

[校方到访介绍](https://www.ucl.ac.uk/engage/ucl-east/about-ucl-east/visit-us)确认这两处地址和临河关系。参见 [Marshgate 的证据与假设](East_Marshgate.md) 和 [One Pool Street 的证据与假设](East_Pool.md)。两栋楼是可绕行的外部研究，入口有玻璃和局部近景结构。住宅、实验室与完整室内尚未重建。Marshgate 西侧门和西南底座窗段仍需复核。

## 场地

[OSM 原始区域](https://api.openstreetmap.org/api/0.6/map?bbox=-0.0199,51.5320,-0.0030,51.5438) 的几何数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，遵循 [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。本地快照 park.osm 的 SHA-256 为 deca7b0d1a7a8aaf5590b69e2eebb73f649ce9cf8b5ea46c2080dea271d81524。[parse.py](parse.py) 输出 [ways.json](ways.json) 与 [points.json](points.json)。位置原点为西经 0.011°、北纬 51.5384°，原点对应模型坐标 0,0。X 向东，Y 向北，Z 向上，单位为米，局地经度每度取 69,383 米、纬度取 111,260 米。与 Bloomsbury 采用独立原点，两地间的城区未建。

两栋主体采用 way 964277509、964277508，水线采用 59041927、59042050，桥面采用 646441277、757878340。支撑、桥栏、平台高差和桥下结构按视觉需求近似。现场绿地以地块轮廓和树点种植，树种、长势和铺装几何需现场校准。343 个远景楼体为分层体块，不归入校区建筑统计。场外红色塔体参照 [Olympic Park 介绍](https://www.queenelizabetholympicpark.co.uk/explore-park/venues/arcelormittal-orbit) 和 [结构资料](https://industry.arcelormittal.com/market-segments/construction/42/orbit) 做成简化空间桁架，曲率和支撑位置为推定。水岸步道、远景建筑、铁路线、看台、泳馆及周边工业区没有逐项精建，远端留有地块空白。这份模型不能作为通行、测量或设施管理依据。

## 动线

在 Blender 的 Scripting 工作区将 00 • View.py 里的 CAMERA 改成编号后运行。01 • Views.txt 可查号码。CAM 02 到 08 看校园关系，40 至 47 看 Marshgate，50 至 59 看 One Pool Street。CAM 90 记录 3,912 帧沿河过桥的步行，从第一栋楼开始，经过公园一角和桥面抵达第二栋楼。CAM 91 走 Iron Bridge，92 和 93 分别看两个入口。全部四条路线的中心线都在[重新打开的场景](../logs/UCL_East_001_walk.json)中完成眼高、身体与支撑检查。首版 Iron Bridge 出桥处有一棵树挡路，后续改线绕开。

[生成脚本](build_east.py)组合上述子模块和[滨水场地](riverside.py)，在独立文件里打包建筑几何、阳光、HDR 天空和贴图。相机行进保持约 1.23 m/s，[取景控制](east_camera.py)把视线从门廊移向东岸。25 张 4K 图及长镜头均由场景导出的 Metal 几何渲染。离线行走程序额外调整了水面与路线菜单。详见[总说明](../README.md)。
