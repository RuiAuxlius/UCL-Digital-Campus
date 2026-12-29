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

- **Student Centre, Jeremy Bentham Room and Bloomsbury Theatre** · drag to look, WASD to move, Shift for faster movement, Space for a route, C for cameras. Use the on-screen controls on a touch device. T switches theatre layouts.
- **Weather Room** · select wind, sunlight, temperature or heat flow. Change time, wind and conditions and compare the two probes. The simulation runs locally. Background tabs can pause.
- **Film gallery** · use the search box to look up a location in English or Chinese. The list groups different formats of the same edit. Some earlier views have no audio.

图形较复杂时，一次只打开一个三维页面。开场画面、室内模型与影片分别加载。若文字正常而模型没显示，请用支持 WebGL 2 与浏览器解压功能的现代浏览器，或改看[影片](FILMS.md)。网站和桌面应用各有独立的内容选择，网页采用适合浏览器的简化几何与光照。
