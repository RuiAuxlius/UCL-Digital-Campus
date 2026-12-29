# UCL Walk · 离线校园探索

在配备 Apple 芯片、运行 macOS 13 或更高版本的 Mac 上双击 **UCL Walk.app**。请让应用和 **data** 文件夹保持并列，移动时复制整个 Walkable 目录。无需安装 Blender、Python 或联网。这个本机构建版本使用临时本地签名，未通过 Apple 公证。

按 **1** 传送到 Gower Street，向前穿过两座门房。到达庭院后，向右前方靠近门廊右侧的短阶。上至平台后左转，沿横向台阶回到中央，再转向主楼登上宽阶。按 **4** 可直接在柱廊下回望入口。按 **P** 会从当前书签附近开始回放。若想观看完整路线，先按 **R**，再按 **P**。

按 **0** 到达南门。沿 Anatomy Building 下方通道继续向里，在 South Quad 先向左绕过建筑，再向右穿过 Medical Sciences 下方通廊，抵达 Malet Place 后还可沿步行通道继续向南。两条路线通过 Gower Street 人行道相连。按 **M** 可以直接切换主庭院和南门的摄影机回放。

| 操作 | 按键 |
| --- | --- |
| 前进、后退、左右平移 | W、S、A、D |
| 环视，调整焦距 | 按住鼠标左键拖动或用方向键，滚轮缩放 |
| 加速 | 按住 Shift |
| 切换步行和自由飞行 | F，飞行中 E 上升，Q 下降 |
| 回放或接管摄影机 | P 或空格，移动也可接管 |
| 切换光照 | T 循环雨后、夏日、金秋、蓝调、夜景、阴天、小雨、冬晨、降雪 |
| 快速机位 | 0 南门，1 正门，2 庭院，3 南侧台阶，4 柱廊回望，5 北翼，6 东南斜视，7 高空，8 夜景，9 对街 |
| 返回街道起点、隐藏提示、退出 | R、H、⌘Q |

程序读取 Blender 实际求值后的场景网格、链接实例，以及 CAM 11 和 CAM 21 两条摄影机路径。实时画面以 Metal 绘制，使用天空环境、阴影、根据几何计算的接触阴影、环境遮蔽、地面倒影和边缘抗锯齿。主线回放包含延时段。小雨和降雪使用世界空间粒子，表面覆盖和积水按材质、位置及朝向近似处理。实时光照近似 Blender 的构图和材质，不能直接替代 Cycles 输出。

步行高度取自转折台阶和柱廊的模型参数。门房、主楼、树池和两座观象亭设有主要通行边界。小型家具、行人等未逐一设置碰撞体，人物和树木采用导出时的静态几何。冬季会隐藏落叶树叶片，保留实际分枝。飞行可越过墙面和屋顶。室内、模型边界及远景可能露出未建区域。任意时间按 **2** 可返回庭院。模型用于建筑可视化，不作为实际通行指引。

地理数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。矿物纹理与环境贴图来自 [Poly Haven](https://polyhaven.com/license)，CC0。研究资料和坐标转换见项目的 01_Research 与 02_GIS。

## 重新生成

在包含 .venv 和 PROJECT_UCL 的工作目录下执行下列命令。首行默认读取最近保存的 .blend，亦可手动选择同时具备 CAM 11 和 CAM 21 动画的工程版本。需要项目 Python 依赖、Apple 芯片与 Xcode Command Line Tools。运行前请关闭已打开的 UCL Walk。

```sh
SCENE="$(ls -t PROJECT_UCL/10_Master_Scenes/*.blend | head -1)"
.venv/bin/python PROJECT_UCL/04_Scripts/motion_export.py "$SCENE" PROJECT_UCL/17_Exports/Walkable/data --no-bevel
TRACK_DIR="$(mktemp -d)"
.venv/bin/python PROJECT_UCL/04_Scripts/motion_export.py "$SCENE" "$TRACK_DIR" --track-only --cam 21 --end 3840
cp "$TRACK_DIR/track.ucl" PROJECT_UCL/17_Exports/Walkable/data/south.ucl
.venv/bin/python PROJECT_UCL/04_Scripts/viewer_build.py --probe
```

上面的南门导出命令适用于 3840 帧的延长路线。旧版工程可按其 CAM 21 的末帧调整参数。无窗口验证会加载本地网格、生成九种光照结果，检查十个机位、导航和南门回放采样点，再保存 Viewer_Check.png。它不测试窗口焦点、真实鼠标拖动或显示器缩放。

只重编应用时，使用含 Pillow 的 Python 环境执行最后一行即可。要跳过离屏测试，可省去 --probe。构建过程在系统临时目录先完成本地签名，随后将应用复制到 Walkable。未使用 Xcode 项目。Objective-C++ 源码在 viewer.mm，渲染器公共部分在 motion.mm、motion.metal，季节材质和动态降水由 viewer_surface.metal 与 viewer_weather.metal 提供。

## 检查已交付的应用

无需重新编译。在终端中进入本目录后执行以下命令，可重新加载数据并运行离屏验证。预览图会写入本目录，分别显示雨后、小雨和积雪。动态降水的粒子位置随运行时刻而变。

```sh
codesign --verify --verbose=2 './UCL Walk.app'
UCL_VIEWER_WEATHER_QA=1 './UCL Walk.app/Contents/MacOS/UCLWalk' --probe data Viewer_Check.png
```

本次随附的 007 数据补充了南门外街景与远景。两条回放路径沿用第六版坐标，共有 2,688 帧主庭院路线和 3,840 帧南门路线。以每秒 24 帧回放时，两段分别持续 1 分 52 秒和 2 分 40 秒。界面使用 1600 × 900 渲染，离屏测试用 1024 × 576。实际显示速度取决于系统负载。


如需复查应用程序、依赖、着色器和相机矩阵，请在包含 .venv 和 PROJECT_UCL 的工作目录下执行下列命令。脚本会自动读取当前缓存对应的工程版本，将完整记录写入 02_GIS/QA。此处使用 Apple 命令行工具、NumPy 与 Pillow，日常双击运行探索器无须这些开发依赖。

```sh
.venv/bin/python PROJECT_UCL/04_Scripts/viewer_audit.py
```
