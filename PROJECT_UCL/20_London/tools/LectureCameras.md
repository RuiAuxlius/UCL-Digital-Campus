# 《课间》在 Blender 中改镜头

[打开相机剪辑](<../../17_Exports/London/Workshop/Between Lectures Edit.blend>)　[导入脚本](lecture_drop15.py)　[逐镜数据](../logs/LectureCameras15.json)　[复开校验](../logs/LectureRig15.json)

这份轻量工程把全片镜头、场记和立体声混音放在一起。打开后看到的是随音乐切换的场记卡。要看镜头穿过校园，请把相机导入对应的建筑工程。画面不依赖外部视频贴图。

## 先试一个镜头

1. 打开 [UCL_015.blend](../../10_Master_Scenes/UCL_015.blend) 或文件名中保留 `UCL_015` 的工作副本。切到 Scripting 工作区，在文字编辑器中打开 [lecture_drop15.py](lecture_drop15.py)。
2. 将脚本开头的 `SHOT = 0` 改为 `SHOT = 6011`，保留 `CHAPTER = 0`，点击 Run Script。此镜从 Bloomsbury 上空开场。脚本会切入新增的 BL15 工作场景。
3. 回到 3D 视图，按数字键盘 0 进入相机视角，或在 View 菜单选择 Cameras → Active Camera。先用实体模式拖动时间线，确认建筑位置和视角，再按需要换材质预览。
4. 要保留新场景，用 File → Save As 另存一份。脚本只在内存中运行，不执行保存。新场景共享原来的建筑、灯和材质，修改这些对象也会影响同一文件中其他场景。追加的相机、焦点和切点单独管理。

只有相机库时，也可在主工程中使用 File → Append，进入 `Between Lectures Edit.blend` 的 Text，追加 `lecture_drop15.py`，在文字编辑器选择它再运行。若相机库已移动，把 `LIBRARY` 填成相机库的完整路径。两个主工程保持各自的原点、朝向和米制比例。

## 选整段、章节或单镜

| 打开的工程 | CHAPTER | SHOT | 导入内容 |
| --- | ---: | ---: | --- |
| [UCL_015](../../10_Master_Scenes/UCL_015.blend) | 0 | 0 | 当前校区全部镜头，按东区转场断开为两个工作场景 |
| UCL_015 | 6 | 0 | 从 South Gate 到 Darwin 的整章 |
| UCL_015 | 12 | 0 | 乐池、舞台和返回 Wilkins 的结尾 |
| [UCL_East_002](../../10_Master_Scenes/UCL_East_002.blend) | 10 | 0 | UCL East 跨河段 |
| UCL_East_002 | 0 | 6103 | Marshgate 中庭的 Gaia |

只选一项时，另一项保持 0。重复导入同一版同一范围会切回已有的工作场景，保留已改动的镜头。跨校区选错编号会在追加相机前停止。标记的帧号始终对应成片，含首帧和末帧。脚本不把东区段重新编号到第 1 帧。

## 查场记、改相机

- **00** 的第 1 轨是打包的 48 kHz、24 位双声道混音。上方各轨显示地点、章节、片名和镜头信息。场记卡的数字依次为镜号、入点时间码、全片帧区间、焦距及可选光圈。时间码从零起算，Blender 帧从 1 起算。
- **01 至 03** 按此次剪辑顺序分别是 Bloomsbury、UCL East、晚归 Bloomsbury。各场景按章节分集合。切到 Modeling 或 Animation 工作区，拖至对应时间线标记。空库里能看相机位置和焦点，建筑在上述主工程中。音乐仅放在 00，导入主模型时不会重复添加。
- 在 Graph Editor 里选相机对象可改位置和四元数。连续变焦的镜头另有 Camera 数据动作，展开 `lens` 看焦距曲线。固定镜头可在相机数据面板直接改毫米值。对焦镜头对应同编号的 Focus point 空物体，可移动焦点或修改景深光圈。
- 工程采用 24 fps、16∶9、方形像素与 36 mm 水平传感器。输出设置为 3840 × 2160 的 50%，导出 4K 时改为 100%。独立镜头之间靠标记切换，没有跨镜头插值。
- 影片的实时天气、行人、车流、门扇时序、调色和片上字幕由成片流程控制。导入脚本保留相机和焦点，不会给主模型重做这些效果。在主场景里重渲染时，需另行检查开门和人物动画时机。运动总表与母版相机的来源记录保存在库内的 `02   /   LectureCameras15.json`。

## 从成片数据重建

在 `PROJECT_UCL/20_London` 目录用项目的 Python 环境运行。构建与复开用 Blender 5.2 的 bpy，建议关闭自己正在编辑的相机库副本。

```sh
../../.venv/bin/python -B tools/lecture_rig15.py --audit
../../.venv/bin/python -B tools/lecture_rig15.py
../../.venv/bin/python -B tools/lecture_rig15.py --check
```

`--audit` 仅读取镜头清单、主场景记录、安全检测记录和两校区的 `cam*.ucl`。它验证时长和编号、切点连续性、帧矩阵、变焦与焦点，并预测单精度下的构图误差。不导入 bpy，不要求音频，不写文件。

构建前由 [摄影脚本](../video/lecture_cameras15.py) 和 [混音脚本](../video/lecture_ambience15.py) 准备同版素材。构建程序从 `tmp/films/Lectures/negatives/{East,West}` 读取运动，从 `tmp/films/Lectures/mix.wav` 读取最终混音。它在独立进程里新建空场景，不要在正在编辑的 Blender 窗口内执行构建或校验脚本。

构建时先存临时工程，再重开并核验每帧关键帧。每镜另取首、中、末帧，用 Blender 实际相机矩阵核对取景中心和四角、切换、焦点及变焦。还会用两个小型测试场景检查重复导入和原相机标记保留情况。只有通过后才发布相机库并写入 `logs/LectureRig15.json`。复查用 `--check`，会读取原始输入和已存成品，核对打包声音及文件哈希，不重新生成素材。
