# 离线复现与续建

全部造型、地理坐标、天空和材质输入都在工程目录内。建模无需联网。下面从 PROJECT_UCL 的上一级目录运行。生成动作使用全新进程，以便重置 Blender、几何缓存和固定随机种子。请在自己的副本中使用未占用的版本名，避免覆盖已验收的照片和报告。

## 环境与建模

已验证的组合是 Apple Silicon、macOS、Python 3.13.3、bpy 5.2.5 LTS。仓库外层已有 .venv 时可直接使用。若是从源代码归档重新部署，先解压，创建虚拟环境并安装依赖。顶层项目采用已创建的数字目录。需要另行安装依赖的只有干净环境。

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r PROJECT_UCL/04_Scripts/requirements.txt
P=PROJECT_UCL
S=$P/04_Scripts
PY=.venv/bin/python
$PY "$S/studio.py" --build UCL_009 --width 3840 --samples 24 --cpu
$PY "$S/studio.py" --load UCL_009 --shots 2,5,10 --width 960 --samples 4 --cpu
$PY "$S/studio.py" --load UCL_009 --shots 2 --weather rain --final --samples 12 --cpu --suffix _new
```

现有工程可直接打开。重建时脚本依次生成真实地表、庭院、两翼、门房、Wilkins、Cruciform、生活配景、中央及外围街区，编译网格，创建材质、灯光、摄影机、动画、天气与控制文本，最后执行 pack_all 并保存。--draft 供查看体量。--load 与 --clay 或 --wire 同用可临时覆盖材质。省略 --cpu 会尝试 Metal，第一次使用可能编译很久。日期和太阳方向见 weather.py，细节为近似值。

## 资产、相机与验证

```sh
$PY "$S/studio.py" --load UCL_009 --export assets --cpu
$PY "$S/checkroute.py" UCL_009 --full-bevel
$PY "$S/checkroute.py" UCL_009 --full-bevel --cam 21 --last 3840
$PY "$S/interchange.py" UCL_009 --output "$P/17_Exports/Model_009.glb"
$PY "$S/interchange.py" UCL_009 --output "$P/17_Exports/Model_009.glb" --verify
$PY "$S/studies.py" UCL_009
```

export assets 会更新独立库、材质名录、相机表和主工程审计。studies.py 跳过已经存在的技术图。只在发布副本中使用上述写入操作。若需复核 008 的旗面变形，可用 check_flag.py。已发行的 GLB 及探索器采用 007 静态快照。交换版本省略一部分小倒角，并烘入可移植材质，完整节点、文字、动画保存在 Blender 中。

## 从 Blender 导出动画

影片实际使用项目自带的 Apple Metal 渲染器。要求 Apple Silicon、Xcode Command Line Tools 与系统 VideoToolbox。着色器编译和视频编码均本地完成。以下步骤从新工程提取相机、网格和贴图。三条路线可以共用场景文件。适用于 macOS 终端的 zsh 或 bash。

```sh
CACHE=$P/16_QA
$PY "$S/motion_export.py" UCL_009 "$CACHE/review009" --no-bevel
$PY "$S/motion_export.py" UCL_009 "$CACHE/branch009" --cam 21 --track-only --end 3840
$PY "$S/motion_export.py" UCL_009 "$CACHE/film009" --cam 28 --track-only --end 1440
for d in branch009 film009; do
  for f in scene.ucl atlas.ucl skies.ucl; do
    ln -s "../review009/$f" "$CACHE/$d/$f"
  done
done
$PY "$S/score.py"
$PY "$S/motion.py" "$CACHE/review009" "$P/13_Animation/Main_009.mp4" -width 3840 --codec h264_videotoolbox --bitrate 62M
$PY "$S/motion.py" "$CACHE/branch009" "$P/13_Animation/South_009.mp4" -width 3840 -weather 1 --codec h264_videotoolbox --bitrate 52M
$PY "$S/motion.py" "$CACHE/film009" "$P/13_Animation/Short_009.mp4" -width 3840 --codec h264_videotoolbox --bitrate 68M --film
$PY "$S/motion.py" "$CACHE/review009" "$P/14_Preview_Renders/Walk_009.png" -start 1441 -end 1441 -width 1920
```

主片在 2401–2688 帧呈现日照变化，短片在 1153–1440 帧重映射同一时段。非零天气代码依次是夏日、秋天、蓝调、夜景、阴天、小雨、冬晨和雪。0 为雨后及主片指定延时。8 GB 机型推荐串行输出，先加 -end 48 -width 960 测试。默认重名视频会停止。每部片先写入 .part.mp4，编码结束后用 FFmpeg 复查帧数并完成改名。

只用 Blender 的方案是打开主工程、运行内嵌控制文本选择路线与天气、设置新的输出目录并执行 Render Animation。也可使用 studio.py --load UCL_009 --movie 11 --width 1920 --samples 8 --cpu 写出 Cycles PNG 序列。该方案耗时更长，可以呈现运动的旗面和完整材质。

## 复现已发行的摄影与导览

- 原生正面与仰视为 studio.py --load UCL_004 --shots 2 --final --cpu --samples 12 和 --load UCL_005 --shots 4 --final --cpu --samples 6。实际源文件均保留。
- 16_QA 中的 main006、south007、cinema006 是三部成片的原始拍摄路径。用上面的 motion.py 命令和这些缓存目录可输出独立副本。006 的短片相机来自 film.py，已存于 12_Cameras/After_Rain.blend，之后纳入 007、008。缓存是实际几何快照，视频没有采用二维图片投影。
- 4K 图集流程为 plates.py 006、extended_views.py、survey_pass.py 和 last_details.py。后两步会刷新正射与近景照片。详细镜头和源版本见 15_Final_Renders/Campus_4K/Plates.json。8K 图使用 catalogue007 缓存和 motion.py 的 -start 2 -end 2 -width 7680 -shadow 6144。几何重新导出的缓存若要生成正射图，需保持相机号与路径记录号一致。
- 摄影机导出顺序可使用 motion_export.py 的 --plates 选项。008 近景专用缓存按 22,27,29,30,2,4,5,6,8,10,14,17 排列。地图校正会使用与 motion.metal 同目录的两个 viewer 着色器。切换场景时，先备份上一版缓存。
- 用 campus_map.py 生成离线地图，exhibit.py 生成 Start.html 和缩略图，media_audit.py 逐片验证。查看器构建、数据与签名方法见 [单独说明](../17_Exports/Walkable/使用说明.md)。新的完整构建不依赖旧版试渲缓存。
- 坐标由 02_GIS/survey.py 及已保存的 campus.osm 产生。额外视廊包含在 malet_vista.json。只需重建时不要刷新在线数据。建筑名录用 building_registry.py --check 校验，材质来源和散列见 08_Textures 中各同名 JSON。

### 从源包重新建立摄影缓存

在新解压的项目副本中，在环境段定义 P、S、PY 后执行下列命令。它们依次建立 006 的 27 机位、007 的完整地块和 008 的近景输入。旧照片已留存的完整工作区不需要执行这些命令。脚本生成的中间文件可达数 GB。

```sh
CACHE=$P/16_QA
$PY "$S/motion_export.py" UCL_006 "$CACHE/plates006" --no-bevel --plates "$($PY -c 'print(",".join(map(str,range(1,28))))')"
$PY "$S/motion_export.py" UCL_007 "$CACHE/cache007" --no-bevel
$PY "$S/motion_export.py" UCL_008 "$CACHE/cache008" --no-bevel --plates 22,27,29,30,2,4,5,6,8,10,14,17
$PY "$S/plates.py" 006
$PY "$S/extended_views.py"
$PY "$S/survey_pass.py"
$PY "$S/last_details.py"
$PY "$S/motion.py" "$CACHE/catalogue007" "$P/15_Final_Renders/Quadrangle_8K.png" -start 2 -end 2 -width 7680 -shadow 6144
```

这组命令恢复 36 张网格视图和 8K 总景。另两张原生 Cycles 的命令见上一节。展示网页引用原始私人研究照片，源包只提供 03_References/photos.txt 链接。若未另行取得图片，复现展示时应省略实景对照部分。
