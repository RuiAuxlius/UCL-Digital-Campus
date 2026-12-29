# PROJECT UCL　·　模型、代码与音乐的制作副本

这个本地源包用于直接修改建模脚本、节点、取景与配乐。它保留制作时的相对目录。完整工作目录另含已完成的工程、成片、照片、研究参考、交换格式和实时应用。只看作品可以直接打开完整目录中的 20_London/London.html。此压缩包未复制完整目录中的影片、个人研究照片、参考图册、客户端、测试缓存与分阶段母版。

第 014 版新增三栋楼的生成脚本与室内贴图制作、相机、光照、导航和音乐脚本。参见 [Walking In 重建与验收](Rebuild.md#walking-in)。保留 013 副本才能对照两个版本。源包中的 HTML 在生成各自的媒体后使用。

## 使用

1. 将压缩包解到新的空白文件夹。保留顶层 PROJECT_UCL 和子目录的编号，在解压后的 PROJECT_UCL 内运行 `shasum -a 256 -c LONDON_SOURCE_SHA256.txt`。文件清单使用原始数据的 SHA-256。
2. 按 `20_London/Rebuild.md` 配置 Python、bpy 与依赖。制作使用 macOS，原生部分依赖 Apple Silicon、Metal 与系统字体。已安装的 Mac 字体没有打包。相对路径从 20_London 开始。
3. 先生成未用过名称的校样。例 `../../.venv/bin/python -Bu studio.py Study --proof --quick`。正式建模去掉末尾的两个参数，保留动画、灯光和内置控制台。东校区见 `20_London/east/README.md`。21 和 22 各自独立。
4. 生成顺序为模型、校验、数据导出、应用或离线影片。新生成的文件有自己的摘要。沿用前期布景、旧分镜或几何校验时，应在完整工作副本中保留对应已有母版和日志。若模型已有变动，请重新导出相机轨迹、碰撞网格、天气网格及其余派生数据。
5. 原始研究相片、局部图纸、未加工人员扫描包和完整伦敦 PBF 不随源包分发。建模使用处理好的坐标、纹理、演员、门廊与乐池参数。测绘处理脚本只在重做上游资料时才需要原始数据。现有母版及静帧无需再次联网。

## 材料与署名

本项目为独立建筑可视化。资料年代、复建范围与近似值见 20_London/README.md 及 research 各项记录。来源、授权与衍生说明见 20_London/CORE.md、20_London/score/README.md、20_London/score/library/Ambience/README.md、02_GIS、19_Campus/geo、21_Reading_Rooms/research 及 22_Estates/sources。使用地图、声部或人物时应保留相应说明。请在正式发布前逐项核对。此包只用于本地工作。

- © OpenStreetMap contributors，ODbL 1.0。包含 Environment Agency、Ordnance Survey 与 London Borough of Camden 等公共部门资料，具体许可与日期见 CORE.md。
- Poly Haven 天空与纹理、tevy 造型研究、Versilian Studios Chamber Orchestra Community Edition 与所列环境音样本采用其各自记录的 CC0 条件。
- Digital Reality Lab 的 HSRD-100 公开资料采用 CC BY 4.0。保留了来源编号。本项目对其进行了几何、贴图、骨架和步态等改动。详见 CORE.md。
- DM Sans 随附 SIL Open Font License。程序创建的行人、演出、模拟时刻和可视化镜头为创作场景。
