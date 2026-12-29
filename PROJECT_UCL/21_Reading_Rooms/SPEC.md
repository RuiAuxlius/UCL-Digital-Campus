# 图书馆增补卷 · 模型规范

五处场地使用独立的 Blender Scene，均为米制。每馆只沿一处局部平面断开，入口附近地坪 z=0，+y 朝室内，x 向右，z 向上。LONLAT 用于定位校址，在本项目中不是门口控制点。每个文件说明原点，场景之间没有虚拟通道。该卷只读前卷几何函数和相机工具，不合并修改 UCL_011，也不替换原文件。

## 模块约定

在本目录建立 l06.py、l07.py、l10.py、l14.py、l17.py，各自提供 build()、TITLE、ZH、ADDRESS、LONLAT、DATUM、PALETTE 和 STYLE。可另设 def finish(key, material) 调整当前材质。通过 04_Scripts/geo.py 的 box、cyl、beam、mesh、label、prism、group、prototype 和 instance 批处理。每种材质、层名、原型名称应包含对应场所前缀。层级分隔符为「 / 」。重复部件使用局部原点的三维原型，实例绕 z 旋转，或使用 XYZ 欧拉角。

PALETTE 为 6 位 sRGB 十六进制。STYLE 以相同键查找下列类型。wood、plaster、paint、carpet、fabric、metal、ceramic、glass、frost、light、screen、paper、rubber、plastic、stone、tile。未指定时使用 paint。元组第 2 项可设置粗糙度或 light / screen 的自发光强度。

使用 19_Campus/campus_api.py 的 camera(编号,名称,眼点,目标,焦距毫米)、area(名称,灯位,瓦数,宽度,深度,目标,线性颜色) 与 route(路线名,眼点列表)。机位从服务序号 ×100+1 起编。方向由相邻坐标决定。可选模块级 LOOK_END 字典在末段转头看目标。镜头运动为每秒 24 帧。每条路径按拐弯、坡度和角速度独立排序，不能跨场景拼接。人工检查门框实宽、弯道、台阶与桌边。数字检查将实例矩阵展开至本地数据，逐帧查找地面、躯干与相机附近的网格。

## 验证

在本目录用项目 Python 环境运行，示例为语言与言语科学图书馆。此命令不加载 Blender。

~~~sh
../../.venv/bin/python -B build.py --only L07 --audit
~~~

模型按公开证据建立。现有照片只用于观察，不把照片插进场景、烘焙贴图或再发布。未核实的长度、楼层高差、设备状态和隔间位置应标明。校内受限制区域、医疗场地的病患空间、书库后勤与办公室不属于本次复原范围。
