# Reading Rooms · 五处馆藏与学习空间

[打开离线导览](index.html)　[打开 Blender 工程](Reading%20Rooms.blend)　[模型规范](SPEC.md)　[原卷的图书馆登记](../00_Project_Management/LONDON_REGISTRY.md#library)

本增补卷对应原登记的 L06、L07、L10、L14、L17。五个 Blender 场景各自使用米制坐标，独立设置采光和行走相机。空间只延伸到资料能支持的公共入口、阅览区或学习室。伦敦各个校址之间没有虚拟通道，旧卷 UCL_011 与原登记均保留原状。原卷的「无专门室内」仍准确描述原卷。

## 选择一段路线

下表的帧号在各自场景内从 1 开始。图书馆名称进入网页导览，机位号可直达相应平面，末列记录证据、参考年代与推定内容。

| 参考场所 | 固定机位 | 每段步行帧号 | 模型路径长度 | 依据 |
|---|---|---|---:|---|
| [L06 眼科联合图书馆 · 巴斯街旧藏](index.html#L06/W1) | [601–608](index.html#L06/602) | 1–240、241–838、839–1193 | 47.43 m | [2023 布置](research/L06.md) |
| [L07 Chandler House 语言与言语科学图书馆](index.html#L07/W2) | [701–710](index.html#L07/703) | 1–429、430–847、848–1279 | 49.46 m | [改造与座席](research/L07.md) |
| [L10 皇家自由医院医学图书馆](index.html#L10/W3) | [1001–1010](index.html#L10/1001) | 1–344、345–877、878–1632 | 68.69 m | [两层关系](research/L10.md) |
| [L14 Wilkins 南连接楼特藏阅览室](index.html#L14/W1) | [1401–1409](index.html#L14/1402) | 1–472、473–704 | 27.60 m | [服务点与开馆照片](research/L14.md) |
| [L17 惠廷顿健康图书馆](index.html#L17/W1) | [1701–1710](index.html#L17/1701) | 1–775、776–1078、1079–1415 | 60.23 m | [学习区与独立小室](research/L17.md) |

双击本地 index.html 即可使用，无网络请求即可看到模型剖面、拍摄朝向和逐帧行走。图下 CAM 按钮可直接选取 12 个有渲染图的机位。其余机位在平面中显示位置和朝向，配图标注为同馆参考图。页面中的机构资料和地址定位链接另需联网。英国楼层沿用 Ground、First、Level 1 的原义。图中 +Y 朝上，坐标、净高与尺度代表模型。定位点只表示馆舍或楼栋的近似地理位置。

## 在 Blender 里步行和编辑

使用 Blender 5.2.5 LTS 打开 [Reading Rooms.blend](Reading%20Rooms.blend)，无需外接库、图片、插件或自动执行脚本。

1. 在界面右上角 Scene 菜单选馆。将时间线设到该馆首帧或表中任一分段的起始帧。用视图菜单的 Active Camera 或小键盘 0 进入当前机位，按空格播放。不同路线之间为剪切切换。各段长度合计约 4 分 19 秒，24 帧每秒。
2. 静态摄影可选用工程内文本 01 · View.py。在文本编辑器选中该脚本，核对内容，将 SITE 设为馆号、CAMERA 设为纯数字机位号，例如 L14 与 1401，再执行。该操作将暂时解除该馆时间线的相机绑定。将 CAMERA 设回 0，WALK 改成 1、2 或 3（L14 到 2），重新执行即可恢复步行。副本见 [select_view.py](select_view.py)。选好静态画面后按 F12 出图。
3. 进入场景的 Walks 集合可查行走镜头，Photographs 为静态镜头，Daylight and fittings 为采光及灯具采样面。工作视口默认实体材质色，玻璃外观应以 Cycles 为准。编辑时可重新开启 Overlays 和 Gizmos。柜体、窗架、封面、椅子等按材质及分区合批或由本地集合实例复制，共享部件修改会影响其余实例。
4. 渲染预设为 1920 × 1080、AgX、Cycles CPU 双线程、32 采样与去噪。整段动画输出至工程旁 frames 目录，采用分馆前缀和逐帧 PNG。建议先试几帧，确认机位和存储空间。随卷的是可编辑的相机动画和用于比对的小图。

## 比对小图

| [旧藏书架](proofs/L06_602.png) | [语言科学低书架](proofs/L07_703.png) |
|---|---|
| ![眼科旧藏](proofs/L06_602.png) | ![语言科学阅览区](proofs/L07_703.png) |
| [皇家自由阅览厅](proofs/L10_1001.png) | [南连接楼窗井](proofs/L14_1401.png) |
| ![皇家自由阅览区](proofs/L10_1001.png) | ![南连接楼桌灯](proofs/L14_1401.png) |
| [惠廷顿阅览区](proofs/L17_1701.png) | [特藏阅览室入口](proofs/L14_1402.png) |
| ![惠廷顿阅览区](proofs/L17_1701.png) | ![特藏入口](proofs/L14_1402.png) |

## 复现

命令在本目录内执行。项目虚拟环境提供 Python、bpy、NumPy 及 Pillow。Node 只用于可选的无浏览器回归。保留同级项目目录结构使 [几何函数](../04_Scripts/geo.py)、[相机和灯具登记](../19_Campus/campus_api.py)、[动画关键帧](../20_London/fastcurves.py) 可被导入。

只检查文件或重建局部数据的命令如下。

~~~sh
../../.venv/bin/python -B check.py
../../.venv/bin/python -B build.py --only L07 --audit
node verify_reader.cjs
~~~

若需重建，请把编辑过的工程另存一份。--save 会覆盖本目录同名工程和源几何记录，verify.py 会重开所得工程并写入报告。以下渲染选项中 1401 为静帧，@455 为动画中的单帧。

~~~sh
../../.venv/bin/python -B build.py --save --threads 2
../../.venv/bin/python -B verify.py
../../.venv/bin/python -B tests/L06_controls.py
../../.venv/bin/python -B tests/table_checks.py
../../.venv/bin/python -B build.py --only L14 --proof 1401,@455 --width 576 --samples 6
../../.venv/bin/python -B rrplans.py
~~~


导览使用小图集 [proofs](proofs/) 内的文件。局部试片写入 tests。若要同步重渲整套小图，在执行 reader.py 前运行下列首行，再按后续命令复核。proofs.py render 按馆串行启动子进程，完成后复制成品并写入图像哈希。只汇入已有 Final_ 小图时用 collect 代替 render。

~~~sh
../../.venv/bin/python -B proofs.py render
../../.venv/bin/python -B proofs.py check
../../.venv/bin/python -B reader.py
../../.venv/bin/python -B reader.py --check
node verify_reader.cjs
~~~

## 核验范围

[查看运行记录、版本指纹和修正过程](research/Release.md)　[检查脚本](check.py)

- [源网格与相机记录](research/verification.json)列出五个局部坐标原点、外包围范围、材料、机位、路径控制点及主要源文件哈希。全书共 373,350 个原型及非实例面，计入层级实例展开后为 3,033,882 个基础面。分馆直接挂在各场景的物件共 4,175 个，含 189 个照明采样面。实例内物件不重复计数，实际屏幕三角面数会受文字和倒角影响。
- [网格检查器](rrcheck.py)对 6,223 帧步行眼点和 47 个静态机位各采样一次。在原始网格与嵌套实例中，步行用半径 0.175 米的竖直圆柱，检查眼点下方 1.27 米至上方 0.115 米，另向下检查地面。眼点离承托面 1.374 至 1.814 米时判为有效。静态机位只检查眼点半径 0.11 米、上下各 0.095 米的局部净空。6,270 个采样未出现圆柱触碰或承托缺失。测试未计入倒角和文字，部分路径紧贴家具，不能用于判断真实疏散、轮椅通过或建筑合规。
- [重开记录](research/reopened.json)核实 5 个场景、相机、运动曲线、时间线切换和端点，逐馆测试一台静态相机和恢复步行。文件内无链接库和未打包外部贴图。另有[三所医学相关图书馆的陈设复核脚本](tests/L06_controls.py)，含实例椅支撑高度和关键图像比例。
- [桌椅与画面位置](tests/table_checks.py)检查嵌套座椅、地面及构图。[L07](tests/L07_controls.json) 统计 57 席，其中 24 席在窗侧，另有小组室 6 席和前台工作椅 1 把。[L14](tests/L14_controls.json) 共 8 把木框椅与 4 盏桌灯，采用照片中一个桌组作为重复单元。此处对座椅的检查仅比较轴线位置的地面与最低构件标高。
- [小图登记](research/proofs.json)保存最终采样尺寸和逐张指纹。图像用于查看遮挡、用材和明暗，低采样下仍会有噪声、去噪涂抹和小字模糊。医学馆舍的历史比较见 [L06、L10、L17 资料指纹](tests/L06_visual_sources.json)，另见 [L07、L14 资料对应表](research/visual_sources.json)。参考照片和网页无须在本地保留，不参与几何生成、材质或导览。模型不含从实景提取的人员、病例或可读档案。
- 网页检查会核对各图层和路径是否来自同版源文件、各机位与每帧是否在平面范围内、动线的首尾和时长是否匹配。[Node 测试](verify_reader.cjs)使用模拟文档对象检查切换、选帧和播放行为，不验证不同浏览器的实际排版。

