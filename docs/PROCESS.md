# Making UCL Digital Campus · 制作手记

[Open the campus](https://ruiauxlius.github.io/UCL-Digital-Campus/)　·　[中文首页](../README.zh-CN.md)　·　[Project files](DOWNLOADS.md)

## 从 Gower Street 往里走

走到主庭院门口，第一眼是穹顶。再往前走，柱头像是挤在一起，直到站在台阶侧面，才看出柱子有多深。于是第一张图做完之后，接下来要解决的是镜头往旁边挪几米还能不能成立。

This project began as an experiment with GPT 6.3 and Codex Persistent Mode. The brief grew from a view of the Wilkins Building into a sequence of familiar walks. Moving the camera made some of the most useful mistakes obvious. An entrance can look convincing from the street while the turn into the stair is wrong. A lecture theatre and a musical share an auditorium, but the two layouts put the audience in different places.

[![The college from above](../PROJECT_UCL/stills/aerial.jpg)](https://ruiauxlius.github.io/UCL-Digital-Campus/)

## A map of the work

| Question | Where to look |
| --- | --- |
| Where does the model sit in London? | [Map frame and height data](../PROJECT_UCL/02_GIS/README.md) · [Sources and control points](../PROJECT_UCL/20_London/CORE.md) · [Interactive atlas](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/atlas/) |
| How was the stonework built? | [Early generator](../PROJECT_UCL/04_Scripts/REBUILD.md) · [Building modules](../PROJECT_UCL/20_London/architecture) · [Wilkins scene](../PROJECT_UCL/17_Exports/London/Workshop/Wilkins.blend) |
| Which files assemble a campus? | [Studio](../PROJECT_UCL/20_London/studio.py) · [Later revisions](../PROJECT_UCL/20_London/Building016.md) · [East campus](../PROJECT_UCL/20_London/east/README.md) |
| How do I move between applications? | [GLB export and coordinate systems](../PROJECT_UCL/20_London/exchange/README.md) · [Desktop build](DESKTOP.md) · [Website build](WEB.md) |
| What changes when the weather changes? | [Field Lab](../PROJECT_UCL/20_London/climate/README.md) · [Numerical tests](../PROJECT_UCL/20_London/climate/Validation.md) · [Browser comparison](../PROJECT_UCL/20_London/windroom/README.md) |
| How did the rooms change? | [Interior references](../PROJECT_UCL/20_London/Study017.md) · [Rendered comparisons](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/fronts/Details.html) · [Orchestra pit](../PROJECT_UCL/20_London/research/Pit.md) |
| How was the film edited? | [Camera and shot choices](../PROJECT_UCL/20_London/Filming017.md) · [Score](../PROJECT_UCL/20_London/score/Concertino.md) · [Films and cuts](FILMS.md) |

## Reading the model

Street and roof layouts draw on mapped footprints, local terrain and surface elevations. Architectural plans, photographs, venue information and public descriptions give additional constraints. The project records source links, geometric reasoning and uncertainty in the notebooks alongside the generators. The two districts use separate coordinate systems in their editable masters. The [exchange files](DOWNLOADS.md) document registration where needed.

The building studies follow a few different levels of detail. A block may be a roof and exterior, a crossing with a lobby and stairs or an interior prepared for close views. The [reading rooms](https://ruiauxlius.github.io/UCL-Digital-Campus/21_Reading_Rooms/) and [estates](https://ruiauxlius.github.io/UCL-Digital-Campus/22_Estates/) are additional studies. The set is incomplete. For routes, access or safety information use UCL's own guidance.

| Stage | Change to inspect |
| --- | --- |
| 001–010 | Main Quad, neighbouring blocks, early tours and modelling experiments |
| 011–013 | Wider district, environmental studies, theatre configurations and walks |
| 014 | IOE, Ramsay Hall and the Mathematics building. Inspect the stair landings and changes of level. This is the Bloomsbury base in UCL London 3.7. |
| 015 | South Gate, Malet Place, Darwin and the Institute of Making. Follow the entrances from the street. |
| 016 | Student Centre, Jeremy Bentham Room and Bloomsbury Theatre. The district file holds 13,322,171 unique mesh polygons before instance expansion. |
| Room studies 017 | Separate high-detail scenes, routes and lighting tests for the three interiors. These do not constitute a new district master. |
| East 001–002 | An independent Stratford model around Marshgate and One Pool Street |

The original environment was an Apple M2 with 8 GB of unified memory. Keeping the viewer, scene authoring and final render steps separate let a single machine handle the project in stages. The [small build](BUILD.md#build-a-small-campus-from-source) and the individual studios are useful starting points for other machines.

## Three things to try

**One hall, two audiences.** Open [camera 3209](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/sections/rooms/index.html#3209), look down at the music stands and press T. In 3303 the same part of the room holds seats. Compare the [stage study](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/stage/) and [listening positions](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/acoustics/).

**Two walls, one afternoon.** Open the [Weather Room](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/windroom/). Change the solar hour. Compare the immediate response in incident radiation with the delayed change in heat flux through the wall. The inputs are controlled scenarios. Neither the simulated field nor the simplified wall model is calibrated as a real-time campus observation or an engineering forecast.

**Follow the edit.** [Between Lectures · Open House](https://ruiauxlius.github.io/UCL-Digital-Campus/#cinema) covers 6,912 frames at 24 fps. Match the [shot list](../PROJECT_UCL/20_London/video/Campus/Release/镜头表.csv) to the [55 place cues](../PROJECT_UCL/20_London/video/Campus/Release/English.srt). Each shot ends at the frame where the next one begins. Some walking cycles, reflections and fine details remain experimental.

## 关于这次公开

这是独立制作的 UCL 印象。地图、现场照片和公开建筑资料可以约束很多位置，镜头没拍到的部分仍有推断。不能把项目中的机位数量当成建筑数，也不能把它当作完整测绘。历史笔记保留了当时的文件名与制作方法。公开版移除了私人路径、参考照片、缓存、备份和部分中间帧。下载前可以先看[授权范围](../LICENSING.md)、[参考资料和署名](../PROJECT_UCL/CREDITS.md)及[各文件包说明](DOWNLOADS.md)。
