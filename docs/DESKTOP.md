# Walking through London · 桌面漫游

[Online campus](https://ruiauxlius.github.io/UCL-Digital-Campus/)　·　[Get the Mac apps · 746 MB](https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/download/v1.1.0/UCL-Desktop.zip)　·　[Downloads](DOWNLOADS.md)　·　[Source](../PROJECT_UCL/20_London/viewer)

## A first walk · 从主庭院开始

For continuous travel between buildings, start in **UCL London**. On an Apple Silicon Mac, unpack the desktop archive into a new folder and keep the numbered directories together. Open `PROJECT_UCL/20_London/Explore/UCL London.app`. Select Bloomsbury and press **G** to find Main Quad. Leave the gates behind you and follow the paving to the steps. Press **F** to rise above the dome in flight mode. Try Stratford separately for Marshgate and One Pool Street.

解压后进入 `PROJECT_UCL/20_London/Explore`，主程序叫 **UCL London**。按 **G** 搜地点，**X** 看帧率与实际渲染尺寸。小内存 Mac 可以先关掉 Blender，按 **L** 切到流畅档。想看一张清楚的成图时，调整机位后按 **⌘ S** 单独渲染。手机、Windows 和 Linux 访客可直接使用[网页导览](https://ruiauxlius.github.io/UCL-Digital-Campus/)。

| In UCL London | Controls |
| --- | --- |
| Walk, run, look closely | WASD · hold Shift to run or Option to slow down · Z cycles speeds |
| Look and frame | Drag or use arrows · wheel to zoom · F switches walk/flight · Q/E change height |
| Locate or follow a route | G for search · I for labels · Space to play/pause nearby walk · Esc to exit |
| Quality and capture | L cycles quality · X shows frame statistics · H hides controls · ⌘ S for a separate 4K still |
| Weather | T changes conditions · Y plays daylight · M toggles sound |

The [browser theatre](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/sections/rooms/index.html#3209) assigns **T** to the two auditorium layouts. The keys above are for the native app.

## What's in the archive

| App and folder below `PROJECT_UCL` | What it contains |
| --- | --- |
| UCL London 3.7 · `20_London/Explore` | The packaged Bloomsbury 014 and East 002 scenes, programme routes, crowds, traffic and climate layers |
| UCL Field Lab 3.2 · `20_London/Explore` | A separate environment study built on the 011 grids. In Main Quad, press F to compare walls, 3 for shortwave, 6 for surface temperature and 7 for the inner heat flux. |
| UCL Inside 2.0 · `19_Campus/Explore` | An earlier tour. Preserve its neighbouring `data` directory. |
| UCL Walk 1.0 · `17_Exports/Walkable` | The first walkthrough. Preserve its neighbouring `data` directory. |

模型、影片和应用保留了不同制作阶段。**016** 是主校区可编辑工程。桌面漫游内置 **014** 的场景数据，替换外部 `.blend` 不会自动更新应用。部分后续室内精修可在网页中看到。**UCL East** 的早期独立版本保存在 [UCL-Archive.zip](https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/download/v1.1.0/UCL-Archive.zip) 中。

The apps target arm64 macOS 13 or later with Metal. The builds have local ad hoc signatures and have not been Apple-notarized. macOS may prevent a downloaded bundle from opening. You can build a new copy from the source and packaged data or use the site. Keep system security protections enabled.

## Rebuild on Apple Silicon

Start from the source checkout with Apple's command line developer tools and Python 3.10 or later. These commands verify the packaged resources against the release manifest and compile a new bundle into an unused destination. The app packaging step uses local signing. It does not require a developer identity.

```sh
python3 tools/campus.py fetch apps
python3 tools/campus.py restore apps --into .
python3 tools/build_macos.py --app london --out ../UCL-rebuilt
```

Use `--app field`, `inside` or `walk` for individual builds, and `--app all` for all four. Choose a fresh output folder for each run. The builder compiles the Objective-C++ source and copies precomputed geometry, shaders and other resources. Re-exporting geometry from Blender is a separate production step.

### What was tested

On Apple M2 the rebuilt London renderer loaded both districts and passed its interface probes for 1,357 views and 384 routes in Bloomsbury, and 95 views and 55 routes in Stratford. The Field Lab test ran 378 frames, including pause, time changes, probe comparison and export. The counts describe packaged viewpoints and paths. They include different ways of looking at the same room. Results depend on hardware and available memory.

[Scene assembly](BUILD.md) · [Field solver](../PROJECT_UCL/20_London/climate) · [Web Weather Room](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/windroom/) · [Terms](../LICENSING.md)
