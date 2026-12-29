# UCL East 原生探索器

[使用说明](../开始探索.txt)　·　[位置图](../东校区位置图.png)　·　[界面检查](checks/ui.log)　·　[几何检查](checks/probe.log)　·　[校验记录](checks/manifest.json)

本目录构建东校区专用的 Mac 应用。脚本将 19_Campus/player 作为只读模板，只在临时目录生成适配后的 Objective-C++ 与 Metal 文件，编译、签名并安装到东校区项目旁的 UCL East.app。工程不依赖 Bloomsbury 应用的可执行文件。运行时需要同目录的 data 文件夹。两款应用分别使用独立的包名与程序标识符。

## 复现

从 19_Campus 目录执行下列命令。需 Apple 芯片 Mac 和 Xcode Command Line Tools。第一次从工程导出 data 时才用到含 bpy、Pillow、NumPy 的 Python 环境。已有 data 时从第二行即可开始。

~~~sh
../../.venv/bin/python player/export.py UCL_East_001 --output east/data
../../.venv/bin/python east/viewer/build.py
APP="east/UCL East.app/Contents/MacOS/UCLEast"
"$APP" --ui-check east/data east/东校区位置图.png 2> east/viewer/checks/ui.log
"$APP" --probe east/data east/viewer/checks/sample 2> east/viewer/checks/probe.log
../../.venv/bin/python east/viewer/check.py --record
~~~

核验已有版本时运行 ../../.venv/bin/python east/viewer/check.py ，无需再次导出。应用采用本地签名，未经 Apple 公证。构建过程只替换东校区应用，不改动任何其他已安装程序。

## 实现与场景边界

- 地图直接读取东校区 ways.json 制成矢量底图。原点取经度 −0.011、纬度 51.5384，横向朝东，纵向朝北。河道取自两段 OSM 水面，桥位使用模型所用的 OSM 轮廓。数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。
- 原生版本的初始视点为 03，默认日照为夏日。V 从 90 号镜头起点播放，G 图层用实际摄影机位置和视向显示当前路线。12 个跳转点中包含多个观察同一栋建筑的不同角度。
- stops.hpp 取 9 个动画采样帧作为停靠点。river.metal 在模型水面标高 −4.21 米处用镜像投影近似河水反射，随时间改变波纹。此处理使用实时着色器，离线静帧和另行制作的视频可能有光线与反射差别。
- 全部 25 台摄影机、9 个沿河停靠点和 4 个播放条目已在隐藏的原生窗口触发，地图的 12 个跳转点均核验了目标。21 个视点支持步行，其余为飞行视角。启动后模拟前进 2 秒移动约 3.10 米。CAM 90–93 共 6,683 帧，逐帧正反两次支撑与碰撞检查合计 13,366 个样本。每条注册路径上均未发现失去支撑、碰撞或异常高度漂移。测试未覆盖所有自由移动位置。
- 两张离屏试片为 [CAM 03](checks/sample_03.png) 和 [CAM 06](checks/sample_06.png)。建筑外观和局部门厅的资料来源、测量假设与限制见 [Marshgate](../East_Marshgate.md) 与 [One Pool Street](../East_Pool.md)。
