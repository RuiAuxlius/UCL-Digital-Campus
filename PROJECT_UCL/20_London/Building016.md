# 从 014 到 016　校园母版与 UCL London 漫游

<!-- studies -->
四份精修工程使用校园局部坐标。完整场馆及参考请看 [Study017](Study017.md)。[几何、路线、摄影机和证据明细](../00_Project_Management/ROOM_STUDIES_017.json)独立登记。两种舞台状态互斥，导入时请先选一种。
<!-- /studies -->

**自由行走**请打开 [UCL London](<Explore/UCL London.app>)。**编辑模型**请打开 [UCL_016.blend](../10_Master_Scenes/UCL_016.blend)。只使用已安装的漫游无需 Blender 或 Python。已有 016 母版和完整导出时，升级按第一、五、六节做。第二至四节用于重建模型和补齐资源。

**升级前记录**　2026 年 12 月 18 日 12:18 UTC，[本机版本](<Explore/UCL London.app/Contents/Resources/Origin.json>) 和 [打包记录](logs/bundle_London.json) 均为 3.7，含 014 西区与 002 东区，484 个文件共约 1.46 GiB。016 西区已有基础导出和专用程序，气候、联程及应用验收尚待执行。下表是版本对应关系。[制作批次](tests/Production16/Batches.json) 的 `app39` 列出计划，安装后按第六节确认实际版本。新版 [三处精修场景](tests/Production16/Assembly17.md) 各自独立，尚未回写校园或接入步道。

| Bloomsbury 母版 | 本版主要变化 | 工程对象数 | 独立网格面数 | 导览地点 | 单段步道 | 对应联程版 |
|---|---|---:|---:|---:|---:|---|
| [014](../10_Master_Scenes/UCL_014.blend) | IOE、Ramsay Hall、数学楼的大堂与楼梯 | 92,518 | 11,774,293 | 297 | 351 | 3.7 |
| [015](../10_Master_Scenes/UCL_015.blend) | South Gate 至 Malet Place 的五组增补 | 96,607 | 12,590,821 | 321 | 359 | 3.8 |
| [016](../10_Master_Scenes/UCL_016.blend) | Student Centre、Jeremy Bentham Room、Bloomsbury Theatre | 99,423 | 13,322,171 | 326 | 359 | 3.9 |

面数按 `unique_mesh_polygons` 统计，未展开共享实例。步道按 `guide3.json` 中可选的步行线统计。015 和 016 的 `inside.json` 都有 367 段相机运动，其中 359 条进入步行检查。另有 [Stratford 母版](../10_Master_Scenes/UCL_East_002.blend)，导览收录 42 个地点、47 条单段步道。安装联程版会再加入西区 25 条、东区 8 条组合路线。

## 先走一圈

按 **G** 搜中英文地名或路线号，**⌥ 回车** 开始，空格暂停，**WASD** 接管。左键拖动转身，滚轮变焦。**R** 回到起点，**F** 切换飞行，飞行时 **Q / E** 降低或升高。靠近地面后再落地。**M** 切换环境声，**H** 隐藏界面，**?** 显示帮助。**⌘E** 在独立进程中打开另一校区。

- **走得快**　按 **Z** 换地面速度。快步、疾行、散步依次为 3.80、6.20、1.55 米/秒，按住 **Shift** 跑步为 8.60、14.00、3.61 米/秒。靠近门或楼梯按住 **Option** 慢行至 1.32 米/秒。联程自动播放时这两个修饰键分别为两倍速和半速。[速度设置](viewer/London.mm) 与画质分开保存。
- **走得顺**　8 GB Mac 先按 **L** 选流畅。按 **X** 看实际渲染尺寸、上屏与提交帧率、GPU 毫秒数和近两秒的 P90 上屏间隔。墙边和台阶会限制位移，单次停顿超过 0.25 秒时移动量也受限。画面卡顿时先退出气候图层、关闭另一校区窗口和其他渲染任务，再在同一路段比较。
- **看细节**　按 **L** 切精细，停稳约 0.36 秒后开始提高采样。**⌘S** 单独渲染 3840 × 2160 PNG，普通视图累积 8 次采样，气候图层采样 1 次并保留图例。

| [画质档位](viewer/focus3.hpp) | 移动中或显示气候图层 | 普通视图停稳后 |
|---|---:|---:|
| 自动 | 1440 × 810 | 2304 × 1296 |
| 流畅 | 1248 × 702 | 1664 × 936 |
| 精细 | 1920 × 1080 | 2560 × 1440 |

**西区室外模拟**　按 **C** 依次看风速、表面温度、短波辐照度、关闭，**B** 换西区或主院。逗号和句号每次调风向 15°，分号和单引号调风速 0.5 米/秒。减号和等号调 UTC 一小时，按住 Shift 调 15 分钟。**O** 换云量，**J** 在固定日照和每个计算帧推进 15、60、120 个模拟秒之间切换。改变范围或气象条件后等求解器重新预热，比较时以图例中的模拟时间为准。**T** 回到天气漫游，**Y** 切换艺术光线。详见 [按键与计算](viewer/climate3.md)。

在 [3.7 的 42 项离屏回放](viewer/Playback.md) 中，M2 8 GB 的默认步行与跑步分别为 3.800、8.599 米/秒，风、温度、日照三段平均提交帧率分别为 19.76、23.08、23.90。实际窗口还有同步与合成开销，3.9 需单测。016 的 [专用反射](viewer/gordon16.hpp) 会在部分 Gordon Street 和边沁厅视角增加绘制负担。学生中心中庭与剧院前厅的地面反射建议停稳后看。

## 一　先确认手里的文件

制作环境为 Apple M2、8 GB 统一内存、arm64 Python 3.13.3、bpy 5.2.5。使用已有的项目环境时，在包含 `PROJECT_UCL` 的目录执行下面的命令。新机器先按 [Rebuild 的运行环境](Rebuild.md#运行环境) 安装 [锁定的依赖](requirements-apple.txt)。原生步骤需要支持 Metal 的 Apple Silicon Mac、Xcode 命令行工具和可用的图形登录会话。Python 脚本调用 bpy，无需同时打开 Blender 窗口。

```sh
cd PROJECT_UCL/20_London
PY=../../.venv/bin/python
"$PY" -V
df -h .
```

所有后续命令都在这个目录执行。每条命令单独运行，上一步报错就先查对应的日志。保留完整目录层级，**在独立工作副本内执行所有写入步骤**。安装、预览和复核脚本会写入固定名称的清单，即使没有覆盖母版，也可能改变原有的检验依据。

以下检查只读文件，用 Python 标准库分块计算 SHA-256。它区分母版、同名预览副本和复开结果。只检查已有版本时，可把列表缩到手上的编号。

```sh
"$PY" -B - <<'PY'
from pathlib import Path
import hashlib, json

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

for key in ("UCL_014", "UCL_015", "UCL_016", "UCL_East_002"):
    east = key.startswith("UCL_East")
    logs = Path("east/logs" if east else "logs")
    doc = read(logs / (key + ".json"))
    source = Path("../10_Master_Scenes") / (key + ".blend")
    assert digest(source) == doc["sha256"], source
    print(key, "母版", doc["sha256"])
    if not east:
        preview = Path("tests") / source.name
        if preview.exists():
            assert digest(preview) == doc["sha256"], preview
        prior = doc["street_predecessor"]
        assert prior["sha256"] == read(logs / (prior["name"] + ".json"))["sha256"]
    for suffix in (["_walk"] if east else ["_open", "_walk", "_motion"]):
        item = logs / (key + suffix + ".json")
        if not item.is_file() or read(item).get("sha256") != doc["sha256"]:
            print("须重新生成", item)
PY
```

母版不符时先找回同批次的工程和清单。西区有一处容易弄混的顺序。[复开程序](tools/check_master.py) 和 [路线审计](audit_walk.py) 优先读取母版，[气候投影](climate/project.py) 优先读取 `tests/` 下的同名预览。两份文件同时存在时应逐字节一致。升级前记录中，015 发布摘要以 `f85ce774` 开头，旧 `UCL_015_open.json` 以 `80110cc3` 开头。如果仍有这项差异，先核实 015 母版，再依次按 [qInspect15](tests/Production16/Batches.json) 执行以下复开、汇总和检查。

```sh
"$PY" -Bu tools/check_master.py UCL_015
"$PY" -Bu fronts/review.py UCL_015
"$PY" -Bu tools/accept15.py site
```

**内存和磁盘**　016 母版约 494 MiB，西区导出约 1.35 GiB，其中 `scene.ucl` 约 935 MiB。磁盘还要容纳临时三角网、东区、气候网格和打包期间的新旧应用副本。打包器遇到 Finder 元数据时还可能再复制一份做严格签名检查。8 GB 机器上避免同时运行大场景复开、路线审计、GPU 回放和其他离线任务。先用 Blender 实体视图检查，局部可直接打开 [Between Two Gates](<../17_Exports/London/Workshop/Between Two Gates.blend>) 或 [Three Halls](<../17_Exports/London/Workshop/Three Halls.blend>)。

## 二　从哪里取得几何和定位

- **场地与地形**　保留 `../02_GIS/transform.json`、`../04_Scripts/`、`../19_Campus/`、本卷的 `architecture/`、`survey/`、`textures/`、`data/` 和上游索引。西区用米，局部 +Y 轴从真北向东转 55.7°。东区有自己的坐标系。导览地图读取 `../19_Campus/geo/ways.json`、`../19_Campus/east/ways.json` 和 `survey/city.json.gz`。导出时无需再次请求地图服务。
- **基础校园**　[studio.py](studio.py) 调用前两卷的生成器，叠加 [建筑模块](architecture/) 和 [城市背景](architecture/city.py)。城市阶段读取 `survey/field.npz`、`city.json.gz` 与 `outer_trees.gz`。环境署 2022 年合成 DSM、DTM 与 OSM 轮廓用于地形和建筑高度估计。外围地面以 8 米滤波结果过渡到校内基准面。不同时间的航测、树冠、屋顶设备和推断层高都会影响结果。详见 [测绘依据与授权](CORE.md) 和 [坐标报告](survey/report.json)。
- **室内与细部**　015 的门灯、拱顶拟合读取 [lantern_fit.json](fronts/lantern_fit.json) 和 [vault_fit.json](fronts/vault_fit.json)，铺地还读取 OSM 道路线。016 的剧院使用既有建筑模块及 [乐谱事件](score/orchestration.json)。保留字体、纹理和 [人物库](data/cast/)。[南区](fronts/South.md)、[学生中心](fronts/student16.md)、[边沁厅](fronts/bentham16.md) 和 [剧院](fronts/theatre16.md) 分别记录照片证据与推断。内景重点覆盖公开空间和可走路径。外壳、未公开房间和背景街区的细节层级各异，模型不适用于现场导航、施工或无障碍认证。

### 已有 014 时可以跳过的前置工作

若缺少 014，先读 [旧版构建说明](Rebuild.md)。从源代码重建需要项目整理过的 GIS、模型库和材质原料。只有 Python 文件时，无法还原整套输入。用空的目标目录按 011、012、013、014 的顺序准备，每一版都保留同名的母版和 `logs/` 清单。

| 阶段 | 关键命令与原料 |
|---|---|
| 011 | 完整场景入口为 `"$PY" -Bu studio.py UCL_011`。按 [从脚本建模](Rebuild.md#从脚本建模) 完成复开、步行与人物检查，再导出 011 西区数据。旧街面需要 `viewer/build/bloomsbury/scene.ucl` 和相应的采样记录。 |
| 012 | 按 [Huntley Street](fronts/README.md) 和 [Malet Place](fronts/Malet.md) 的范围裁出 `tmp/Fronts/74.bin`、`ford.bin`。分别执行 `"$PY" -B fronts/archive.py school`、`"$PY" -B fronts/archive.py ford` 生成 GLB 和清单，再用 `"$PY" -Bu fronts/workshop.py school --build`、`"$PY" -Bu fronts/workshop.py ford --build` 建小工程并复开。装配命令为 `"$PY" -Bu fronts/install.py UCL_011 UCL_012 school ford`。 |
| 013 | 完成 012 复核，按 [Gordon Square](fronts/Gordon.md) 裁出 `quoin.bin`。首次执行 `"$PY" -B fronts/archive.py quoin`，后续才加 `--check`。用 `"$PY" -Bu fronts/workshop.py quoin --build` 创建工程，再按 [街面步道说明](Rebuild.md) 做路缘检查，执行 `"$PY" -Bu fronts/install.py UCL_012 UCL_013 quoin`。 |
| 014 | 完成 013 复核，执行 `"$PY" -Bu fronts/install.py UCL_013 UCL_014 ioe14 ramsay14 maths14 landings14`，再按 [014 工程与实时漫游](Rebuild.md#014-工程与实时漫游) 复核。 |

前三个街面模块使用独立的 [archive.py](fronts/archive.py) 和 [workshop.py](fronts/workshop.py) 记录。自 014 起，带 `MATERIALS` 的新增模块由 `install.py` 调用 `workshop.make_layer()`，在装配中自动写入 `../17_Exports/London/Workshop/<建筑名>.glb` 与 `fronts/<建筑名>.json`。**不要对 015、016 的新增模块再单独运行 archive.py**，它的街面包络检查和清单格式与这里的流程不同。GLB 只包含增补层，根节点已有场地变换。整栋楼的旧部分、开口切割和人物在母版里。

## 三　重建 015 和 016

下面给出两条路径。每个版本选一条，先完成 015，再做 016。安装器按编号选择路线、人物和照明的处理方式，随意把编号改成 017 会走不同的代码分支。已有同名正式工程时，安装器拒绝生成新母版或预览。要改模型，请在只含前一版的新工作副本里操作。

### 路径 A　直接从源代码生成新母版

这条路径适合从整理好的原料开始重建。程序校验前一版摘要，调用各模块，处理旧墙、楼板和灯具，打包贴图并写出新工程和同名 JSON。它不会自动补齐历史制作阶段的检查报告。

```sh
"$PY" -Bu fronts/install.py UCL_014 UCL_015 south15 darwin15 making15 lane15 petrie15
```

做完下节的 015 复核与西区导出，再执行第二次装配。

```sh
"$PY" -Bu fronts/install.py UCL_015 UCL_016 student16 bentham16 theatre16
```

- 015 用 [street15.py](fronts/street15.py) 新建或调整 14 条路线，净增 8 条。可以沿 `2500` 看南门到 Torrington Place，沿 `2501` 进材料库，沿 `2502` 到 Darwin 的 B40。
- 016 沿用 015 的步行曲线，增加 92 个静态机位和 7 名落座读者。剧院保留乐池，替换可见座椅，484 把收起、13 把展开。旧椅仍可在隐藏层里对照。检查 `99`、`100` 的台阶，`95`、`119` 的拱间通路，`115` 的楼座与 `1215` 的乐池。每次改几何后都要重新测脚下高度、身体净距和路线接头。

### 路径 B　先做历史制作流程中的预览

在上面的安装命令末尾加 `--preview`，例如下面这条。工程写入 `tests/UCL_015.blend`。同编号的 `logs/`、GLB、`fronts/` 清单和漫游目录仍会更新。下一版装配要求输入为正式母版，不能把两版预览连续当作输入。

```sh
"$PY" -Bu fronts/install.py UCL_014 UCL_015 south15 darwin15 making15 lane15 petrie15 --preview
```

根据 [015 装配](logs/Build15I.log)、[015 导出](logs/Export15I.log)、[016 装配](logs/Build16B.log) 与 [016 导出](logs/Export16B.log)，先做第四节的路线审计与预览导出。已有历史制作证据时，发布步骤分别为下列命令。它们属于不同阶段，**不能直接连续执行**。

| 版本 | 发布命令 | 额外要求 |
|---|---|---|
| 015 | `"$PY" -Bu tools/proof15.py --release` | 必须有与预览版相符的铰链、弱光、净空记录和 `tests/SouthI`、`GateI`、`LensesI`、`LowLight15` 的校验文件。 |
| 016 | `"$PY" -Bu tools/proof16.py tests/Venues16C --release` | 必须先发布 015，并用 `"$PY" -Bu fronts/install.py UCL_015 UCL_016 student16 bentham16 theatre16 --preview` 生成 016。完成第四节预览导出后还需 [016 对照清单](logs/HallsProof16.json) 对应的两版数据、程序和三组已验证视图。 |

两份 proof 脚本去掉 `--release` 可只做发布前检查，016 仍会写入 `logs/HallsProof16.json`。发布时仅在目标不存在时复制，并比较 SHA-256。自建版本如果缺少同批证据，使用路径 A 在独立副本重建。不要把旧报告改成新摘要。

## 四　检查工程，导出原生漫游

### 复开与通行

下列命令以 015 为例。对 016 把首行换成 `NEW=UCL_016`。预览版和正式版都能使用。若只需修复同批母版的旧复开记录，可保留已经匹配的路线和运动结果，只执行第一、四个 Python 命令。

```sh
NEW=UCL_015
"$PY" -Bu tools/check_master.py "$NEW"
"$PY" -Bu audit_walk.py "$NEW" --spool --release-mesh
"$PY" -Bu tools/motioncheck.py "$NEW"
"$PY" -Bu fronts/review.py "$NEW"
```

1. 复开检查对象数、库、打包图像、相机、天气和场景控制，写入 `logs/<编号>_open.json`。先禁用自动运行，再执行工程内本项目生成的控制文本。只使用可信项目副本。
2. 路线审计先记录眼位和运动曲线，再检查身体、脚底及镜位。默认跳过宽度小于 3 厘米的倒角修改器。`--spool` 把候选几何暂存到 `tmp/`，`--release-mesh` 在建立 BVH 前释放内存中的 Blender 场景，均不会回存母版。016 的 [路线日志](logs/Walk16B.log) 记录了约 3,724 万个候选三角形。
3. `motioncheck.py` 使用 `_eyes.npz` 和 `_motion.npz` 检查人物与车流。汇总时需要 `_open.json`、`_walk.json`、`_feet.json` 和 `_motion.json`。复核无误后，`fronts/review.py` 写入 `fronts/<编号>.md`。已有报告时加 `--check` 比较。

### 两校区共用的输入

已有合格的东区母版与导出可直接复用。只有在缺少正式东区母版时才运行下面的第一条，生成器拒绝覆盖。东区试验另用 [East 说明](east/README.md) 中的 `--draft` 和独立名称。

```sh
"$PY" -Bu east/build_east.py UCL_East_002 --publish --bevel --audit
"$PY" -Bu tools/walk_release.py east scene walk light --east UCL_East_002
```

东区从 `east/logs/` 读取记录，写入 `viewer/build/east/`。西区的气候、人物和车流不复制到东区。以下准备适用于新的构建目录。已有本机动态库及通过校验的声库时，只需最后一条。

```sh
mkdir -p viewer/build
"$PY" -Bu climate/laboratory.py build --targets raster,walls
"$PY" -Bu score/walk_banks.py
"$PY" -Bu score/walk_banks.py --check
```

气候投影读取 `climate/checks/raster.dylib` 和 `walls.dylib`。环境声库从 [六份原料](score/library/Ambience/README.md) 生成 `viewer/build/Soundwalk.ucl`，人物动作依赖 `data/cast/` 里的 Rehearsal、Break、Runners 和 Pages。

### 西区按编号导出

**正式母版**可沿用当前的 `NEW` 值执行下面一条。只有 015 和 016 各自的场景数据需要更新时，才分别运行。

```sh
"$PY" -Bu tools/walk_release.py west scene walk light cast --west "$NEW"
```

**预览版**改用以下两条中的对应一条。历史流程复用了已有动作库，015 指向 011，016 指向 015。没有旧库时省略 `--bank` 及其路径。动作源变更时可用 `--recheck` 强制从人物原料重建和对照。

```sh
"$PY" -Bu tools/walk_release.py west scene light walk cast --west UCL_015 --preview --bank viewer/build/bloomsbury/players3.ucl
"$PY" -Bu tools/walk_release.py west scene walk light cast --west UCL_016 --preview --bank viewer/build/UCL_015/bloomsbury/players3.ucl
```

各步骤在 `viewer/build/<编号>/bloomsbury/` 留下以下文件。

| 步骤 | 重点检查 |
|---|---|
| `scene` | `scene.ucl`、`scene.json`、`inside.json`、地标相机、逐帧轨迹、纹理与天空。场景摘要必须与母版一致。 |
| `walk` | `guide3.json`、`walk3.ucl`、`walk3_probe.json`。检查经审计的路线集合、样本数、`issues` 与 `exceptions`。 |
| `light` | `lamps3.ucl` 和 `interiors.ucl`。015、016 的室内光照网格分别是 224 × 160 × 740 和 224 × 160 × 2046。016 含 14 个局部区域和 103 张反射图。 |
| `cast` | `players3.ucl`、`traffic3.ucl` 和 `traffic3_bikes.ucl`。只重做交通可选 `traffic`。 |

两个版本的西区步道各有 309,687 个轨迹样本，双向探测对应 619,374 次查询。保存的 `walk3_probe.json` 中最终 `issues`、`exceptions` 都为 0，原始字段 `raw_issues` 和 `raw_exceptions` 仍有记录。检查改线时请看对应的逐路线结果，不能从最终汇总推断所有自由行走位置都已验证。

保留原始制作证据时，可对已有工程执行下面的汇总核验。015 需要同批次的门扇、弱光与净空报告。016 需要对应的 `HallsProof16.json`。两条命令还会核对增补层 GLB。自建版本先按上表检查自己的导出，历史报告无法替代这一步。

```sh
"$PY" -Bu tools/accept15.py site
"$PY" -Bu tools/accept16.py venue
```

若需要重新提取局部 Blender 工程，可在母版完成后分别运行 `"$PY" -Bu tools/inside15.py` 或 `"$PY" -Bu tools/inside16.py`。已有工程时加 `--check` 做读回检查。015 生成连续的南区片段，016 生成含三个独立场景的 Three Halls。

## 五　选择匹配的原生程序

### 已经有完整的 016 二进制

建议先对照项目保存的程序摘要。下列脚本只读取已有文件，检查三份记录与三个程序文件一致。若只保留了模型、源码与整理后的原料，可走下方的全新编译路径。

```sh
"$PY" -B - <<'PY'
from pathlib import Path
import hashlib, json
base = Path("viewer/build")
receipts = Path("logs/Halls16")
names = {"London": "London016", "LondonCamera": "LondonCamera016",
         "london.metal": "london016.metal"}
for name, filename in names.items():
    with (base / filename).open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    for report in ("LectureCameras15.json", "Overtones/Cameras.json", "TallMaster16.json"):
        expected = json.loads((receipts / report).read_text())["sources"]["engine"][name]
        assert actual == expected, (report, filename)
    print(filename, actual)
PY
```

检查通过后跳过编译。3.9 打包取 `London016` 和 `london016.metal`，不依赖 `LondonCamera016`。以上同时核对三者是为了保护已有的制作记录。打包器把文件复制到临时应用再签名。对最终安装的可执行文件应比较 `logs/bundle_London.json` 的 `binary`，签名前后的文件摘要可能不同。

### 从干净的源码编译

按需选择下表中的命令。输出目录为 `viewer/build/`。仅制作 3.9 时，准备好校园数据和环境依赖后，只需要 `--venues` 这一行。

| 命令 | 输出与用途 |
|---|---|
| `"$PY" -Bu viewer/assembly.py` | `London`、`london.metal`，3.8 正式打包和旧版对照。 |
| `"$PY" -Bu viewer/assembly.py --preview` | `London015`、`london015.metal`，仅供 015 的 `fronts/views15.py --preview` 等工具选用。 |
| `"$PY" -Bu viewer/assembly.py --venues` | `London016`、`london016.metal`，启用 016 三座建筑的渲染分支。 |
| `"$PY" -Bu viewer/assembly.py --camera` | 可选的 `LondonCamera`，要求通用着色器已生成且与源码一致。 |
| `"$PY" -Bu viewer/assembly.py --venues --camera` | 可选的 `LondonCamera016`，先比对现有 016 着色器，匹配才编译。 |

安装器和此处的 `--preview` 含义不同。前者选择 `tests/` 下的母版，后者选择 015 专用可执行文件。016 预览也使用 `--venues`，不要把两个选项合用。单跑 `tools/walk_release.py west build` 只调用通用编译器。重新编译后的摘要可能变化，需用新程序重新生成相关检验记录。

若只想在打包前确认文件能加载，可对单个校区执行原生探测。第一条需要上表的 015 预览程序，第二条使用 016 主程序。按所需版本选一条。这只检查导出和着色器能否配合运行，正式联程和气候数据还要在下一节核验。

```sh
viewer/build/London015 --probe viewer/build/UCL_015/bloomsbury viewer/build/london015.metal 944
viewer/build/London016 --probe viewer/build/UCL_016/bloomsbury viewer/build/london016.metal 944
```

## 六　组装和复核双校区漫游

### 3.9 的准备顺序

确认 016 已发布，第四节的两校区导出、动态库、声库和第五节的原生程序已备齐。若 `tests/UCL_016.blend` 存在，先按第一节核对。下列步骤按 `app39` 分组列出。

```sh
"$PY" -Bu tools/walk_release.py west climate test --west UCL_016
"$PY" -Bu tools/staging.py UCL_016
"$PY" -Bu viewer/journeys.py UCL_016
"$PY" -Bu viewer/journeys.py UCL_016 --checked
"$PY" -Bu viewer/guide3_tests.py logs/UCL_016.json east/logs/UCL_East_002.json --native --journeys viewer/build/UCL_016
"$PY" -Bu tools/walk_cameras.py --edition UCL_016 --sheet-px 3840
```

- `climate` 写入 `viewer/build/UCL_016/Climate/`。核对 `assets/surface.json` 的西区母版、quad、campus、london 三个网格，以及 quad 和 campus 两组墙面。`test` 先查基础导览。`staging.py` 的版本是位置参数，它同时检查两校区的来源、路线、人物、交通、室内光照、气候资产与被替换集合。
- `journeys.py` 向 `Journeys/Bloomsbury/` 和 `Journeys/Stratford/` 输出联程并检测衔接。已有同批联程时可只运行 `--checked`。勿用 `--skip-probe` 打包。带 `--native --journeys` 的导览测试运行独立 AppKit 测试程序，包含乐池与键盘位置、楼层和搜索。
- `walk_cameras.py` 输出 `../17_Exports/London/Workshop/016/Walking Cameras.blend`、安装脚本、路线说明、`proofs/walks/016/` 两张 4K 平面图和 `logs/WalkCamera16.json`。仅复核现有工程可用 `--verify --sheet-px 0`，仍会更新报告。

### 从 3.7 升级前先备份

先退出两个校区的进程，等占用安装包的工作进程结束。保留 `viewer/build/UCL_014/Journeys/`，恢复后需要用它核对联程。下面只适用于当前已装 3.7 的副本。检查通过后记下打印出的备份目录，另开终端时要重新设置 `BACKUP`。

```sh
"$PY" -Bu tools/bundle.py london --edition UCL_014 --journeys --check --tag Before39 &&
BACKUP=$(mktemp -d "$PWD/tests/Before39.XXXXXX") &&
printf '%s\n' "$BACKUP" &&
cp -RX "Explore/UCL London.app" "$BACKUP/UCL London.app" &&
cp logs/bundle_London.json "$BACKUP/bundle_London.json" &&
codesign --verify --deep --strict --verbose=1 "$BACKUP/UCL London.app"
```

[打包器](tools/bundle.py) 使用本地临时签名，要求原应用、临时目录与目标目录可在同一卷改名。它会检查已有签名和进程锁。遇到占用、来源不符或签名错误时，查明原因再继续，勿手改包内文件。备份需另留约 1.46 GiB。

### 3.9 安装与回读

下列第一条命令会替换本工作副本的 `Explore/UCL London.app`。先退出旧应用。只验证已安装的 3.9 时，从第二条开始。**这里不要加 `--build`**，现有 016 文件已单独核对。**保留 `--journeys`**，否则这个版本会被标为 3.5 且不带联程。`walk_release.py` 的 `package` 和 `probe` 快捷步骤没有传这个开关。

```sh
"$PY" -Bu tools/bundle.py london --edition UCL_016 --journeys --test --tag Install39
"$PY" -Bu tools/bundle.py london --edition UCL_016 --journeys --check --tag Review39
"$PY" -Bu tools/walk_release.py west wind --west UCL_016 --proof tests/Wind016
"$PY" -Bu tools/laps15.py --venues
"$PY" -Bu tools/laps15.py --venues --check
"$PY" -Bu tools/accept16.py player
```

`--test` 在临时应用里验证签名、联程和两个校区的启动，成功后再换入。`--check` 检查已安装文件。风场测试需要新目录，已有完整的 `tests/Wind016` 时可用 `"$PY" -Bu viewer/wind_verify.py --check tests/Wind016` 从原始帧重算，**会重写报告和网页**。最后的 `accept16.py player` 是批次之外的附加核对，还读取 015、016 工程清单。

### 3.8 的独立复现

若只需 3.9，**不必先安装 3.8**。复现 3.8 要准备 015 西区导出、相同东区与声库、通用 `London` 及 `london.metal`。以下命令写入同一个应用路径及 `logs/bundle_London.json`，请在独立副本里运行。

```sh
"$PY" -Bu tools/walk_release.py west climate test --west UCL_015
"$PY" -Bu tools/staging.py UCL_015
"$PY" -Bu viewer/journeys.py UCL_015
"$PY" -Bu viewer/journeys.py UCL_015 --checked
"$PY" -Bu viewer/guide3_tests.py logs/UCL_015.json east/logs/UCL_East_002.json --native --journeys viewer/build/UCL_015
"$PY" -Bu tools/walk_cameras.py --edition UCL_015 --sheet-px 3840
"$PY" -Bu tools/bundle.py london --edition UCL_015 --journeys --test --tag Install38
"$PY" -Bu tools/bundle.py london --edition UCL_015 --journeys --check --tag Review38
"$PY" -Bu tools/laps15.py
"$PY" -Bu tools/laps15.py --check
"$PY" -Bu tools/accept15.py player
```

### 如何判断本次运行是否成功

1. 打开 `Explore/UCL London.app/Contents/Resources/Origin.json`，核对 `version` 和第一项 `inputs` 的源文件名及摘要。再看同目录 `Inputs.json` 的两校区、气候和联程来源。3.9 应指向 `UCL_016.blend` 和 `UCL_East_002.blend`。构建目录里有 `London016` 并不代表当前应用已经切换。
2. [风场对照](viewer/wind_verify.py) 用构建目录内的 `London016` 与专用着色器检查风向反转、静风与关闭时的几何、深度、颜色响应。查看 `tests/Wind016/index.html` 与 `report.json`，确认 `passed` 为真、`failures` 为空，并核对原生按键测试通过。
3. [打包后回放](tools/laps15.py) 使用实际安装的程序。对照 `logs/Laps39.json` 与 `Explore/inspection/3.9-venues.log`，预期南门 18、到达 13、移动 20、天气 11、场馆 12，共 74 次。核对 `solver` 中 `drive/wind`、`drive/heat`、`drive/sun` 更新次数均大于零，另看 [各档图层回放](viewer/check-sky.json)。初始宽度 1440，最终宽度随画质、运动和图层变化。3.8 的 `logs/Laps38.json` 与 `3.8-south.log` 对应 62 次，不含场馆组。
4. 按 **G** 搜 `3001` 从 Gordon Street 下乐池，搜 `3005` 经过学生中心去 Garden Room，搜 `3004` 经边沁厅去食堂，东区搜 `3201`。手动再查楼座 `115`，这条路线没有包含在 12 个场馆回放中。靠近南门或 Torrington Place 铁门时按 **U** 检查开合。完整操作见 [双校区导览](viewer/guide3.md)。

以上验证动态响应和求解进度。风场、太阳短波辐照与表面热平衡采用设定的边界条件，独立于室内光照缓存，未接校园传感器。旧版 [实验手册](climate/README.md) 和 [验证说明](climate/Validation.md) 可参考算法及其适用范围，016 尚无现场实测校准。

### 失败时恢复

换入或当场签名失败时，打包器会尝试把旧应用移回。换入成功后临时备份随即清理，后续风场、回放、验收失败不会自动回退。先看实际版本，保留错误日志和 `Explore/inspection/` 下可能留下的 `.incoming`。若仍是 3.7，重新执行备份段第一条检查即可。

若已换成 3.9 且需退回，退出所有校区和相关工作进程。再次检查备份的签名与 `Origin.json`，将现有应用和 `logs/bundle_London.json` 一起移入新的故障留档目录。确认两个目标位置均为空，再从原备份恢复。此处沿用上文记录的绝对路径。

```sh
test -n "$BACKUP" && test -f "$BACKUP/bundle_London.json" &&
test ! -e "Explore/UCL London.app" && test ! -e logs/bundle_London.json &&
codesign --verify --deep --strict --verbose=1 "$BACKUP/UCL London.app" &&
cp -RX "$BACKUP/UCL London.app" "Explore/UCL London.app" &&
cp "$BACKUP/bundle_London.json" logs/bundle_London.json &&
"$PY" -Bu tools/bundle.py london --edition UCL_014 --journeys --check --tag Restore37
```
