# 离开 Waterhouse · 从 Gower Street 看旧医院

新版由 `architecture/cruciform_detail.py` 加载 `cruciform_waterhouse.py` 和 `cruciform_waterhouse_mats.py`。沿用原灯具、室内、影片、路径和旧版文件。新组件在 `85 Waterhouse / 16 • …` 中，重复构件沿用少量共享原型。相较于相同测试范围的外立面，净增 20,249 个源面、100 个网格批次、67 个实例。灯数未变。

## 实景与推断

- [Historic England 1113059](https://historicengland.org.uk/listing/the-list/list-entry/1113059?section=official-list-entry) 记载了交叉病房、尖顶楼梯间与后方带百叶的塔楼。[AccessAble 的入口与坡道图组](https://www.accessable.co.uk/ucl/ucl/access-guides/cruciform-building) 中，门房上方是两重塔尖和一对透空烟道帽。按门外正视图保留左侧弧窗与右侧补砖拱的差异，补上小尖山墙、通风孔、分段石板瓦、压缝铅皮和雨水斗。侧视图显示彩色券石、隔着门廊可见的铁栅、嵌砖洞口和开孔坡道。坡道保留原承重面，顶层开槽钢板高出约 4 毫米。
- OSM 27432119 的 0、6、110、116 边与旧坡屋面的前檐局部相差约 2.3–3.1 米。收回两条坡面的前缘，露出两翼老虎窗，保留原后檐和屋脊。第 118 段原有两扇隐藏老虎窗会穿过八角屋面，构建时仅过滤这两处。按既有 1 米 DSM 约束双烟道的位置和高度，烟道顶约 25.85 米，街面参考约 27.22 米 ODN。窄构件、装饰、百叶、风化和交叉拱曲面依据可见尺度推演。现场并未逐件测绘。
- 砖行沿各面水平切线排布，避免斜向墙面按 x+y 取纹理时砖缝被拉长。雨水膜和积雪使用工程原有控制。门房窗的透射随视角变化，楼上窗后仍是原教学空间。坡屋顶的两扇窗另有不同高度的卷帘。材质参数和室内亮度属于艺术设定。
- 平面数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，ODbL 1.0。高程数据 © Environment Agency 2022，Contains OS data © Crown copyright and database right，OGL 3.0。参考照片仅用于观察。基础模型来源见[原有研究](cruciform.md)。

## 拍摄与验证

短片第 16 镜由 `reel.py` 控制，蓝调、14.94 mm、垂直移轴 0.065、1920 × 816、24 fps。CAM 2070、2071、2072 复现第 1225、1261、1296 帧的构图与对焦。2073 为双塔，2074 为北面山墙，2075 为门房，2076 从坡道望向侧拱。静机不含影片中随时间变化的灯光环境和交通。

下列单线程 CPU 验证在 `20_London` 内运行，使用 `tools/peacegarden_cpu.c` 编译的测试库。无需打开工程。

```sh
cc -std=c11 -O1 -dynamiclib tools/peacegarden_cpu.c -o tests/peacegarden_cpu.dylib
../../.venv/bin/python -B tests/cru16_projection.py --phase masks --width 1920 --measure --survey logs/Rain19.json
../../.venv/bin/python -B tests/cru16_projection.py --phase final --foyer --width 1280 --cameras 2076,2075,36 --survey logs/Rain19.json
```

- 三帧的深度标签分别覆盖双烟道帽 3,195、3,349、3,367 像素，覆盖新坡面及老虎窗 30,079、36,213、36,217 像素。见 `tests/cru16_masks.json`。标签测试将薄玻璃视为不透明表面，含门厅的测试则将它隐藏，以便检查后方的真实房间。
- 结合 `tests/cru_wide.json` 与 `logs/Rain19.json` 检查 8,152 个路径采样、72 个影片机位和 89 个固定位置。其中 Grant 有一段重叠的历史抽查线。按眼高、低 0.59 米和低 1.09 米的三个采样点，新增三角面未触发 0.298 米净距报警。坡道的最小眼部距离为 0.537 米。
- CPU 投影只检查本楼构图、遮挡和新增几何的通行净距，省略邻楼、字体、交通、实际光照与视效。静态测试未执行 Blender、Metal 或最终调色。试映优先复查门房卷帘亮度、塔顶在蓝天前的轮廓和第 1296 帧的入口下缘。

