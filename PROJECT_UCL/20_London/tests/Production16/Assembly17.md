# 三处精修场景与校园母版的衔接

<!-- studies -->
**实施记录**　原方案下方保留。现可用[同机位对照台](../../fronts/Details.html)、[独立三维漫游](../../sections/rooms/index.html)和[室内摄影机表](../../../00_Project_Management/ROOM_STUDIES_017.json)联查。新增的[常规座席](<../../../17_Exports/London/Workshop/House Lights.blend>)与音乐会另存。

[位置试验](../../logs/Halls16/Passage17.json)把 12 条路线里的校园视点传给三个精修模型。坐标按米，Z 轴向上，采用世界视线方向。接入前重新检查脚下支撑，找到地面后将眼高固定在 1.575 米。剧院中一些位置有座椅、台阶或栏杆，进入时会落到指定机位。[脚本](../../tools/entry17.cjs)读取真实的 144 字节相机记录和新版行走数据。
<!-- /studies -->

**建议用独立入口，每次打开一份完整的 Blender 工程。** 在校园导览旁放一页“建筑精读”，用地点、原漫游路线、精修文件和机位把两者关联起来。看完一处，回到原导览选另一处。这个方案不改 [UCL_016.blend](../../../10_Master_Scenes/UCL_016.blend)、已签名的 UCL London、现有电影或它们的依据文件。它提供跨工程定位，暂不支持在同一条 WASD 路线上无缝切入精修场景。

Mezzanine、High Windows、Circle Slips 都已分别保存并用独立进程复开核验。目录中的“17”用于区分研究批次，校园母版保持在 `UCL_016`。

## 入口怎样设计

| 校园中的位置 | 进入精修工程后 | 时间线 | 证据 |
|---|---|---|---|
| Student Centre，路线 99、100、1159 | [Mezzanine.blend](<../../../17_Exports/London/Workshop/Mezzanine.blend>)，3001 看公共大阶梯，3002 看交叉梯，3005 从夹层回望 | 24 fps，1–72 帧，初始 36 | [复开记录](../../logs/Halls16/Mezzanine.json) 和 [检查日志](../../logs/MezzanineCheck.log) |
| Jeremy Bentham Room，路线 95、119、1056。Wilkins Terrace，路线 1122、1123 | [High Windows.blend](<../../../17_Exports/London/Workshop/High Windows.blend>)，共九个场景。3101 横看讲堂，3102 从讲台看观众，3107 看露台，3109 从扇窗回望 | 24 fps，1–72 帧，初始 36。保留听众与露台人物动作 | [复开记录](../../logs/Halls16/Windows.json) 和 [检查日志](../../logs/WindowsCheck.log) |
| Bloomsbury Theatre，路线 114、115、1213、1215 | [Circle Slips.blend](<../../../17_Exports/London/Workshop/Circle Slips.blend>)，共十个场景。3202 在 E 排尽头，3203 横看池座，3209 俯看两个平台，3210 看总谱 | 单帧。挑选 Pivot 控制器可转动两边的侧座 | [复开记录](../../logs/Halls16/Circle.json) 和 [检查日志](../../logs/CircleCheck.log) |

三个文件都放在 [Workshop](../../../17_Exports/London/Workshop/)。以下规则适合做成项目里的简短目录，也适合将来在独立的 Blender 启动工程里实现。

1. **按文件寻址。** 用“工程文件名 + 场景的 `Study index`”作为定位键。Mezzanine 的 3001–3006 已与西区联程号重叠。东区联程也占用 3201–3208。不要把研究机位加入 [journeys.py](../../viewer/journeys.py) 或改写原导览里的编号。
2. **按整份场景切换。** 先打开文件，用 Blender 顶栏的场景选择器换机位，每个场景自带相机、画幅、移轴、曝光和 World。只换活动相机会漏掉场景级设置。多个机位由同一批几何派生，编辑其中一个场景的共享网格可能影响其他机位。改动前另存工作副本。
3. **按核验结果显示入口。** 从制作报告读 `file`、`bytes`、`sha256` 和 `cameras`，相机名称取 `camera` 字符串或 `scene` 字段。Mezzanine 与新版的字段结构不同。文件或报告缺失时显示“制作中”，摘要不符时显示“版本待核对”，避免自动改开旧版。源文件和报告须来自同一批次。
4. **保持低内存。** 8 GB 机器一次只打开一处。若要做 Blender 内的选择页，另建空白工程，仅放说明和手动运行的选择器。保存检查通过后，按 [finder16.py](../../tools/finder16.py) 的做法用 `bpy.ops.wm.open_mainfile` 打开新文件并禁用自动运行。该操作会替换当前会话，有未保存改动时必须停止切换。无需常驻回调、启动脚本、插件或场景预加载。

若美术协作确实需要同一份文件中的多个场景，可另做只供检查的工作工程，按需从一份精修文件链接完整 Scene，保留原 Scene 的世界、相机和帧设置。链接工程依赖外部文件，不能当作已打包的独立母版。不要把三个房间的 Collection 一起挂到校园场景，也不要对已发布母版执行追加、链接或保存操作。即使集合被隐藏，保存过的母版仍需要新的摘要与验证。

### 轻量文件检查

下面的例子从 `PROJECT_UCL/20_London` 运行，只读一份报告和该报告指向的文件，不启动 Blender。替换第一行的报告路径即可检查另一处。请在单独的复开测试通过后再登记文件。字节检查只能确认文件与报告一致。

```sh
../../.venv/bin/python -B - logs/Halls16/Mezzanine.json <<'PY'
from pathlib import Path
import hashlib, json, sys

record = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
name = record["file"]
if name not in {"Mezzanine.blend", "High Windows.blend", "Circle Slips.blend"}:
    raise SystemExit("未登记的工程名")
root = Path("../17_Exports/London/Workshop").resolve(strict=True)
path = (root / name).resolve(strict=True)
if path.parent != root or path.stat().st_size != record["bytes"]:
    raise SystemExit("路径或文件长度不符")
with path.open("rb") as stream:
    if hashlib.file_digest(stream, "sha256").hexdigest() != record["sha256"]:
        raise SystemExit("工程摘要不符")
print(path)
for key, view in record["cameras"].items():
    label = view.get("scene") or view.get("camera")
    if not isinstance(label, str):
        raise SystemExit("请检查机位字段")
    print(key, label)
PY
```

## 为什么需要保留独立场景

西区母版与研究文件的定位都采用校园局部米制坐标。对照时使用场景中已求值的世界变换，勿再按街道朝向、真北或 GLB 根节点旋转第二次。**共享坐标只解决位置问题。** 三份研究从已含旧楼板、座椅、灯光和周边构件的场景派生，重新摆放时会产生重复表面、重叠碰撞和重复照明。以下数值用于定位需复核的区域。

### Student Centre

[forum16.py](../../tools/forum16.py) 从 `Gordon Street at Noon.blend` 的 2902 场景派生。它移除旧梯、木平台与部分灯具，调整楼板、柱子、管线、夹层走廊、栏杆和人物。新梯从 z = 0.045 米升到 3.080 米，分 9 级和 12 级。依据 [阶梯参数](../../logs/Halls16/MezzanineLens.json) 与 [木作和石阶](../../tools/forumjoinery16.py) 可复算以下差异。

- 旧路线 99 在 x ≈ 35.182 米上行，路线 1159 也停在这一带。木平台侧缘 x ≈ 35.094 米，横向余量约 88 毫米，小于 [行走碰撞体](../../viewer/walk3.hpp) 的 142 毫米半径。还要考虑高度和纵向距离，目前只能判定有风险。研究里的 282 次梯面采样在扶手另一侧，x ≈ 36.204、36.968、37.737 米。可以从中线开始重排上下梯的引入段，并检查两端转弯。
- [forumcross16.py](../../tools/forumcross16.py) 将首段上层斜梯选定构件向负 X 移了 1.145 米。路线 100 在这一段仍经过 x ≈ 42.923 米，应单独重算。若修改路线 99，同时检查联程 3005、3024 和邻接的日本庭园路线。
- 已记录 439 条构件检测射线、282 次向下梯面采样和 5 人座面、脚底接触。向下采样时临时隐藏了下梯人物。这些检查未覆盖全身圆柱、两人迎面交会或 016 的实时人物路径。并入校园前要同步调整 29–32 号读者及相邻座位，核对夹层行人、两名下梯人物与旧角色库是否重叠。

### Jeremy Bentham Room 和 Wilkins Terrace

[windows17.py](../../tools/windows17.py) 选用 `C8/Jeremy Bentham Room.blend` 的 04 场景，保留 110 把讲座椅与 23 盏乳白玻璃灯，添加 5 位听众。复开时检查了 440 个椅脚、35 个身体样本和 70 个鞋底样本，抽检未发现人物重叠。露台另有 4 人坐着、4 人走动。虽然 [edition17.py](../../tools/edition17.py) 初始化为单帧，[listeners17.py](../../tools/listeners17.py) 的 `import_cast` 会恢复 1–72 帧并定位到第 36 帧。

- 纯室内修改中，最适合单独移植的是 [内拱](../../tools/arcade16.py)。把吸音板裁切和拱带作为一项处理，保留七处通口与一处遮挡电梯间的盲拱。不能只把曲面盖在旧吸音板上。内拱和外窗的中心线各有用途，保留外窗的日光定位。
- [terrace17.py](../../tools/terrace17.py) 的 `restore` 移除旧石屏并平移整段 Gordon Street 通道和成对玻璃门。复开记录中洞口 x 约为 −28.455 至 −24.367 米，通道偏移约 +1.578 米。016 的 1122、1123 在 y ≈ 55.193 米处经过 x ≈ −27.952 米。旧线仍在洞口内，但偏离新中心约 1.54 米。场景通过了 18 次局部通道检查，移植时仍需检查门后全深、门扇、标高和两端转向。
- 布景中的后立面有依据照片推断的部分，午后天空和补光为这一处视图设计。保留校园原有太阳、天气和室外坐标。复查 95、119、1056、1121–1125、1210、1211 以及联程 3004。[lecturetest17.py](../../tools/lecturetest17.py) 的座椅和人物抽帧测试可作为局部参考。

### Bloomsbury Theatre

[Circle Slips](../../tools/circle17.py) 保留了 [Horseshoe](../../tools/seating16.py) 的主弧线及池座轮廓，按[侧廊与台口复核](../HouseReview17/README.md)重建两段侧廊与三条楼梯。独立复开检查覆盖 1,539 个座脚支撑点、978 个楼板样本，以及 24 张转椅各 5 个角度。只验证模型内部的相对位置。下面的路线数据用于判断旧导览的相机能否平移至此。

- 现有精修楼座使用 [分段弧线](../../fronts/theatre16_arc.json)。把 016 的 `route_115.ucl` 每帧 36 个小端浮点值中的第 33–35 个取为世界眼位。按距中心的横向位置 `abs(x + 2.018)` 在 `facade.half_m` 线性插值，再把纵坐标加 75.457 米。落在半幅内的最后 130 帧中，95 帧的眼位投影越过前沿，末帧前探约 1.184 米。此处要重做楼座入口、过道与停留点。投影检查不代替三维碰撞测试。
- [house16.py](../../tools/house16.py) 同时调整控台、楼座、座席、侧廊与灯位。已有 1,491 次椅脚支撑检测，不覆盖观众通行。检查 114、115、1213、1215 以及联程 3001、3002，保留乐池楼梯、升降状态和台口净空。
- [circle16.metal](../../viewer/circle16.metal) 按旧抛物线、36 段栏板和 z = 7.108 米的灯位计算光晕。Horseshoe 中央两盏灯的记录为 y ≈ 63.765、z = 6.920 米。若复用新轮廓，必须同时改灯具位置、楼座下的遮挡和反射。保留近看座椅滚边和面料的原始 Blender 材质，另做适合实时渲染的简化件。

## 哪些操作会使现有导出失效

| 操作 | 影响与处理 |
|---|---|
| 在母版外增加目录、查看独立工程 | 无需重烘焙校园。检查独立工程与报告，确认 016 受保护文件未变。 |
| 只在独立工程改相机、灯光、动作或材质 | 更新该工程的报告和引用它的交付物。不要覆盖原始研究或电影引用的版本。 |
| 在新校园分支调整镜头、路线、动作或灯位 | 母版摘要会变化。重建对应轨迹、导航、人物库或照明数据，并按新摘要生成完整配套清单。现有组装器要求同版来源，不能用新摘要给旧网格重新贴标签。 |
| 在新校园分支更改地面、台阶、开口、座席、外墙或遮挡 | 重新导出几何与碰撞，复核脚底、净距和人物。重算局部光照、反射、阴影、热学表面与墙体边界，再验证风、日照和热平衡。受影响的联程与地图也需重新生成。 |
| 修改 016 的底层程序、Metal 源或应用包资源 | 会影响已记录的程序摘要、应用签名或电影来源。新分支应使用独立输出目录、程序名、应用标识和验收报告。 |

[export3.py](../../viewer/export3.py) 会跳过带人物运动标记的对象，并按专用材质类别导出。新骨架若沿用旧标记，可能被跳过，若缺少标记，可能被当作静态网格。需要单独登记动作和 [表面类别](../../fronts/coatings.py)。Blender 节点、World 及现场补光不会自动变成实时材质、灯光表或气候边界。

若未来确实要做连续自由漫游，先从 **内拱和吸音板** 在独立分支上试装，再依次处理楼梯、室外通道和整座剧院。不要把新编号直接传入 016 的命令。装配器、光照表、材质例外、分区深度、程序选择和打包器都按编号分支。016 的室内表已占 2,046 层，增加区域须重新规划容量。详见 [既有构建流程](../../Building016.md)、[版本检查](../../tools/staging.py) 与 [室内分区](../../viewer/venues16.py)。

## 交付前的最小验证

1. 入口逐项打开，核对场景编号、相机画幅、世界、曝光、帧范围和当前帧。检查自包含工程没有外链库或未打包的文件贴图。动画至少查看第 1、36、72 帧，单帧文件按本身时间线检查。
2. 对来源和依赖完整的制作副本，按需运行 `tools/forum16.py --check`、`tools/edition17.py windows --check` 和 `tools/edition17.py circle --check`。这些步骤会加载 Blender，逐个运行。只分发成品工程的环境可先用上面的字节检查。
3. 从 [016 构建说明](../../Building016.md) 核对母版与程序。按 [现有电影校验逻辑](../../tools/accept15.py) 中的 `lecture_sources()` 对照 `logs/Halls16/LectureCameras15.json` 的 `sources`，确认西区、东区输入与三个原生程序文件的摘要仍一致。无需为独立入口重新制作原电影、重新签名或替换校园应用。
