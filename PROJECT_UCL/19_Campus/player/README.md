# UCL Inside 的构建和批量渲染

双击运行和键盘说明见 [开始探索](../Explore/开始探索.txt)。下面命令均在项目的 19_Campus 目录运行。应用为 Apple Silicon 构建，最低目标系统为 macOS 13。开发机需有 Xcode Command Line Tools。随包原生应用读取旁边的 data 目录，无需在运行时导入 Blender。

## 从归档工程复现

```sh
../../.venv/bin/python player/export.py UCL_010
../../.venv/bin/python player/build.py
BIN="Explore/UCL Inside.app/Contents/MacOS/UCLInside"
"$BIN" --probe Explore/data player/preview
"$BIN" --ui-check Explore/data
```

导出程序读取 ../10_Master_Scenes 下的同名 blend 和 ../19_Campus/logs 下的 JSON。SHA-256 检查用于匹配场景与摄影机、灯具记录。使用现有 Python 环境中的 bpy、NumPy 和 Pillow，纹理依赖 ../08_Textures。导出其他草稿可加 --test --output player/preview_data，数据源切换到 tests 目录。只更新轨迹与机位时可用 --tracks-only，已有网格和相机仍须对应同一个工程。默认 --leaf-fraction 为 0.78，完整叶片可设为 1。

构建程序复用 ../04_Scripts/motion.mm、motion.metal、viewer_weather.metal、viewer_surface.metal 和 motion_export.py 的格式。基础脚本保持只读。位置图从 geo/ways.json 提取街道、公园与建筑平面，保留 OSM 数据的 ODbL 署名。应用在临时目录进行本机签名与严格签名验证，移动到 Explore 后再次验证。它没有经 Apple 公证，适合本机复现。

--probe 在离屏环境下渲染指定预览并打印摄影机、支撑与路径检查。末尾的图片前缀可省略。--ui-check 在隐藏的原生窗口检查每条菜单命令和起步动作，尾部可加 PNG 路径保存位置图。它们的日志均输出到标准错误流。

## 渲染和拼接

```sh
BIN="Explore/UCL Inside.app/Contents/MacOS/UCLInside"
"$BIN" --view Explore/data 42 3840 0 Donaldson.png
"$BIN" --video Explore/data 120 1 1440 3840 0 | ffmpeg -f rawvideo -pixel_format rgba -video_size 3840x2160 -framerate 24 -i - -an -c:v libx264 -crf 16 -pix_fmt yuv420p Inside.mp4
printf '%s\n' '-42 1 1' '92 1 96' '-214 1 1' > edit.txt
"$BIN" --sequence Explore/data 1920 0 edit.txt | ffmpeg -f rawvideo -pixel_format rgba -video_size 1920x1080 -framerate 24 -i - -an -c:v libx264 -crf 16 -pix_fmt yuv420p Example.mp4
```

示例中的 ffmpeg 可替换为主项目使用的可执行文件。输出为每像素 4 字节、逐行 RGBA8、从上至下的未压缩帧序列。选用宽度必须是 16 的倍数，高度自动取宽度的 9/16。建议 1920 或 3840。

| 命令 | 参数 |
|---|---|
| --view | 数据目录、机位编号、宽度、天气编号、PNG 路径 |
| --video | 数据目录、路线编号、起始帧、结束帧、宽度、天气编号 |
| --sequence | 数据目录、宽度、天气编号、剪辑表路径 |

剪辑表每行三个整数。正数编号后跟起始帧和结束帧，从 1 开始并含终点。负数编号取对应正号机位，只输出一张静帧，后两个整数以 1 占位。机位和路线见 data/inside.json。201–252 中的额外楼层站见 landings.hpp。编号 120 为一分钟短片，编号 28 为前一版短片，这两段镜头包含剪辑跳转。

天气编号 0–8 依次为雨后、夏日、金秋、蓝调、夜景、阴天、小雨、冬晨和降雪。路线 11 在天气 0 的尾段含昼夜转换。降水的离屏时间由帧号决定。渲染时无需打开图形界面。

## 技术边界

- walk_grid.hpp 将场景三角面划分成三种尺度的空间网格。移动时按当前位置选择附近支撑，检查不同高度的截面，并按小步长滑过墙边。细小零件、植被和发光板会从碰撞体中过滤，穿越狭小几何时可能存在偏差。
- landings.hpp 从连续路径里选择各层稳定的样本。它不生成新的建筑空间。
- inside.mm 保留网格实例，进行相机视锥筛选和动态阴影投影。interior.metal 从附近选取最多 20 个矩形灯的近似贡献。floor.metal 和 room_apply.metal 根据当前楼板上方的实际家具生成局部接触图。透明玻璃在单独的深度只读通道绘制。
- 应用按 1440 × 810 的目标尺寸绘制，目标刷新率 30 fps，实际速度由 GPU、内存压力和可见几何决定。大幅提高离屏分辨率会增加渲染目标内存。

© OpenStreetMap contributors，ODbL 1.0。环境图和纹理由 Poly Haven 按 CC0 提供。详细建筑来源见主项目资料。

## 本机验收记录

本次归档对应 UCL_010.blend。实际硬件为 Apple M2。在 [图形界面日志](checks/interface.log) 中，隐藏窗口逐项触发了 84 个摄影机位、27 个楼层定位和 34 个播放条目。位置图的 12 个按钮已经校验，初始位置模拟前进 2 秒约 3.10 米。图形界面测试调用原生控件动作，没有模拟用户手动操作所有鼠标和触控板组合。

[三角网格检查](checks/geometry.log) 对照了 111 个视点，92 个可直接步行，19 个采用飞行视角。对 CAM 90–119 的 40,285 个原始轨迹帧逐帧正反各检查一次。80,570 个采样结果均有预期楼板支撑，无碰撞和楼层漂移。CAM 11、21、28 的附加抽样单独记录，不计入本次双向步行验收。CAM 120 作为剪辑镜头只检查数据及播放。此检查限于注册路径的中心线，未覆盖整个场景中的任意自由移动路径。

| 参考画面 | 参考画面 |
|---|---|
| [主庭院](checks/sample_02.png) | [Donaldson](checks/sample_42.png) |
| [Jeremy Bentham Room](checks/sample_45.png) | [Student Centre](checks/sample_50.png) |
| [Science Library](checks/sample_58.png) | [Archaeology Library](checks/sample_62.png) |
| [Newsam Library](checks/sample_66.png) | [Cruciform](checks/sample_72.png) |

在 19_Campus 下使用 ../../.venv/bin/python player/check.py 可核对签名、场景版本、轨迹长度、上述日志和 [校验清单](checks/manifest.json)。本地重新构建后，可将 --probe 和 --ui-check 标准错误流分别保存到 player/checks/geometry.log 和 player/checks/interface.log，审核通过后使用 check.py --record 为新版本建立清单。
