# The web edition · 在本机运行网站

[Open the live site](https://ruiauxlius.github.io/UCL-Digital-Campus/) · [English landing page](https://ruiauxlius.github.io/UCL-Digital-Campus/?lang=en) · [Archive](DOWNLOADS.md)

The static site lives on the `gh-pages` branch. Its source lives in [PROJECT_UCL](../PROJECT_UCL) on `main`. It uses ordinary HTML, JavaScript, CSS and WebGL 2. No sign-in or external map key is needed. The landing page is bilingual. Some research interfaces and production notes are in Chinese.

## Start locally

Run the commands in the repository root. Python 3.10 or newer is sufficient for the basic export to an empty directory.

```sh
python3 tools/export_site.py ../ucl-web
python3 -m http.server 8000 --bind 127.0.0.1 --directory ../ucl-web
```

Visit [the local homepage](http://127.0.0.1:8000/). The export checks the relative references of the HTML pages and includes a `.nojekyll` marker. Use a new destination for each export. The downloadable film files and the optional web video encodes are separate from this basic build.

If you want just three indoor walks and a climate experiment, get [Open-House.zip](https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/download/v1.1.0/Open-House.zip), extract the folder and open `index.html`. It can run offline with its own bundled data.

## Walk across campus · 室外漫游

[Main Quad](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html#quad) · [South Gate](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html#south) · [Student Centre](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html#student) · [IOE](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html#ioe) · [UCL East](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html#east)

The outdoor viewer has 23 starting views and two 43-second aerial routes. The districts have independent coordinates. Choose a view in the menu or share its URL with the `#` fragment. A free camera can pass through walls. For interiors, use the purple links to the detailed studies. The four light settings are artistic choices. The separate Weather Room runs the numerical experiments.

The initial Main Quad uses about 13.6 MB of geometry data. Approaching the edge of the inner campus or flying above it loads another 27.4 MB for surrounding streets. UCL East uses about 6.7 MB including its shared tree library. These are approximate file sizes before HTTP compression. GPU memory use is higher.

The [packer](../tools/pack_campus.py) builds 48 m tiles from the two Field studies. It clips the old Chadwick end bay, adds the South Gate walk and theatre lettering from the Workshop models, and recovers tree positions from the scale study. The [renderer](../PROJECT_UCL/guide/campus/render.js) selects a level of detail per tree and uses WebGL instanced draws. The trees share templates and approximate the original canopies. Detailed district, street and room geometry lives in the full GLBs and Blender scenes.

To regenerate the outdoor and building assets, install NumPy in a Python environment and run these commands. This overwrites only the generated banks in `PROJECT_UCL/guide/campus/data`.

```sh
python3 tools/campus.py fetch glb
python3 tools/pack_campus.py --dir downloads
python3 tools/pack_visits.py --dir downloads
python3 tools/check_walk.py
```

The source images remain at their original sizes. To regenerate the responsive copies, run `sh tools/web_stills.sh` using FFmpeg with libwebp. Both sets of generated files are already included.

两个校区各有一条 43 秒的空中路线。菜单可跳转地点，分享链接时保留末尾的机位名。室外是简化比例模型，自由相机可以穿墙。打开紫色入口可以切换到独立的精细室内或天气实验。手机如果浏览器不支持三维显示，可以从首页直接看影片。

## Building studies · 走进楼里

Seven optional scenes provide 77 further starting points. For the source of these scenes, use `main`. They were added after the `v1.1.0` release. Select a building in the menu, use the purple link at its street entrance, or start with the [building directory](https://ruiauxlius.github.io/UCL-Digital-Campus/#visits). Each visit loads a single building group (about 3.9–17.1 MB) and the shared plane-tree templates. Use the arrows to switch views. Space starts a sequence. The share button copies a link to a selected starting point. Back outside returns to the associated street.

| Building · 建筑 | View · 机位 |
| --- | --- |
| [IOE](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=ioe#2300) | 接待厅和 Newsam 图书馆 · Reception and Newsam Library |
| [Mathematics](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=maths#2364) | 双曲面模型和四层走廊 · The hyperboloid and fourth floor |
| [Ramsay Hall](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=ramsay#2322) | 门廊、餐厅和琴房 · Passage, refectory and piano room |
| [Institute of Making](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=making#2452) | 材料图书馆和工作台 · Materials Library and benches |
| [Darwin Building](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=darwin#413) | 坐进 B40 阶梯教室 · A seat in B40 |
| [South Gate](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=south#2400) | 从刻字门楣走到南院 · From the frieze to South Quad |
| [Malet Place](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=malet#2460) | 从门柱灯走向拱门 · Lanterns and the archway |

The [building packer](../tools/pack_visits.py) places each Workshop component using its original glTF hierarchy and adds the adjoining rooms, street and paving needed at the door. Its camera coordinates come from the [016 ledger](../PROJECT_UCL/20_London/logs/UCL_016.json), with a small aisle adjustment in the Ramsay refectory. More distant surfaces and some neighbouring spaces are omitted. Independent scenes do not simulate collisions or form a continuous route between all rooms.

首页的「走进楼里」可以直达上表的七个地点。七组网页细模在 `v1.1.0` 发布后加入，下载源码请选 `main` 分支。每组按需载入，保留了对应的门厅、楼梯或周边街景。点箭头换机位，点「依次看」自动浏览。分享链接会打开所选机位的起点。部分外围空间做了简化，室内与街区通过链接切换。

## Add video playback

Install FFmpeg locally, or use the `imageio-ffmpeg` package from the [production environment](../PROJECT_UCL/20_London/requirements-apple.txt). This step needs only three specific source files from the release.

```sh
python3 tools/campus.py fetch Between-Lectures-1080p.mp4 Before-the-Call-Master.mp4 Weather-in-the-Quad-4K.mp4
python3 tools/web_video.py --dir downloads --out ../ucl-clips
python3 tools/export_site.py ../ucl-screening --videos ../ucl-clips
python3 -m http.server 8000 --bind 127.0.0.1 --directory ../ucl-screening
```

The script verifies original film digests, creates 1280-pixel-wide H.264/AAC files and converts the two subtitle tracks into WebVTT. The 4:48 film is set to request video on play. Use the [film catalogue](FILMS.md) for the original HD or 4K files.

## Browser controls

- **Outdoor walk** · drag to turn, use WASD or the joystick, hold Shift to run and use Q / E to descend or rise. R returns to the start, Space follows a tour and L changes the light. The mouse wheel changes the field of view. Click the map to jump above a point.
- **Student Centre, Jeremy Bentham Room and Bloomsbury Theatre** · drag to look, WASD to move, Shift for faster movement, Space for a route, C for cameras. Use the on-screen controls on a touch device. T switches theatre layouts.
- **Weather Room** · select wind, sunlight, temperature or heat flow. Change time, wind and conditions and compare the two probes. The simulation runs locally. Background tabs can pause.
- **Film gallery** · use the search box to look up a location in English or Chinese. The list groups different formats of the same edit. Some earlier views have no audio.

图形较复杂时，一次只打开一个三维页面。开场画面、室内模型与影片分别加载。若文字正常而模型没显示，请用支持 WebGL 2 与浏览器解压功能的现代浏览器，或改看[影片](FILMS.md)。网站和桌面应用各有独立的内容选择，网页采用适合浏览器的简化几何与光照。
