# Working with the public edition

The film, scene files and browser study have independent entry points. You can start with any one of them. Files with spaces or Chinese names should retain their original names.

## Browser

After downloading and extracting [Open-House.zip](https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/download/v1.1.0/Open-House.zip), open `Open-House/index.html`. The [online campus](https://ruiauxlius.github.io/UCL-Digital-Campus/) and `PROJECT_UCL/index.html` in a checkout include further experiments. See [publishing the site](WEB.md).

The rooms use WebGL 2 and load one set of geometry at a time. **WASD** walks, **Shift** accelerates, dragging turns, **Space** follows a path, and **C** selects a camera. At the theatre, **T** switches between camera 3209 looking down into the orchestra pit and 3303 with the front seats in place. People are posed in the browser models. The images in the gallery are test renders at their recorded resolutions.

Weather Room uses WebGL 2 and browser decompression. It illustrates wind, solar exposure, heat flux and surface temperature in the Main Quad. Try a different wind direction or hour and let the simulation develop before comparing probes. The exchanges are approximate. The experiment has no live weather feed.

If local file permissions interfere with loading, run the following command from the repository root and visit [the local preview](http://127.0.0.1:8000/). Stop with Ctrl+C.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory PROJECT_UCL
```

## Blender

The [release](https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/tag/v1.1.0) distributes Bloomsbury and East as individual files. They use different local origins. Save edits in a working copy. For a small first test, open [Wilkins.blend](../PROJECT_UCL/17_Exports/London/Workshop/Wilkins.blend) from the checkout.

All 16 core Blender files, including the cast libraries, were reopened using Blender 5.2.5 LTS with automatic script execution disabled. The [check report](blender-checks.json) records object and camera counts, missing image checks and file digests. The public copies have portable path fields. An archival digest from production may differ from the release digest even with matching scenes. The [full checksum list](SHA256SUMS-All.txt) covers every archive, film and master file. The [smaller list](SHA256SUMS.txt) covers just the five core downloads. The [library inventory](blender-libraries.json) covers another 65 Blender files inspected at the data-block level.

## Check a checkout

With Python 3.13 and the standard library, run these commands from the repository root.

```sh
python3 -B docs/verify.py
python3 -B tools/check_release.py
python3 -B tools/check_walk.py
python3 -B PROJECT_UCL/20_London/score/concerto15.py --check-score
```

The first command checks the film timeline, links, render references, browser assets and file digests in this checkout. You can also supply the directory containing the five downloaded release files as a positional argument to verify them. The release check reconciles the catalogue, inventory, links and file sizes. The walk check validates all scene banks, camera lists and links in the browser edition. The music check compares the supplied MIDI and score with their generator and instrument metadata. Playing the included M4A needs no sample library. The production commands `--check` and `--play` also require the instrument samples. See the [inputs bundle](DOWNLOADS.md) and [Mac guide](DESKTOP.md).

## Build a small campus from source

This example uses the checkout and the Python environment listed below. No release bundle, Mac viewer or Apple Metal renderer is needed. Run from the repository root after installing the Python dependencies.

```sh
.venv/bin/python -B PROJECT_UCL/20_London/studio.py Quad_Example --proof --quick --no-filming --base core --include gateway --start 980
```

Open `PROJECT_UCL/20_London/tests/Quad_Example.blend` in Blender. The sample assembles the courtyard terrain, wings, portico, Cruciform, entrance lodges, central buildings and street furniture. Camera 980 looks towards the gate. The sample run produced 1,251,340 unique source faces, 991 instances, 93 collections and 15 packed files. A JSON build report is written in `20_London/logs`. The same proof name is reusable and will overwrite a previous proof. Pick a different name before editing your own version.

The `gateway` module adjusts a base model. With `--base empty` it can supply cameras without the underlying geometry. For district-scale production and later venue changes, follow [the assembly notes](../PROJECT_UCL/20_London/Building016.md).

## Production source

The original environment used Python 3.13.3 on an Apple Silicon Mac, Blender's Python module and a Metal renderer. Keep the numbered directories together. Python dependencies are in [requirements-apple.txt](../PROJECT_UCL/20_London/requirements-apple.txt). Use a separate virtual environment if you want to run the production scripts.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r PROJECT_UCL/20_London/requirements-apple.txt
cd PROJECT_UCL/20_London
../../.venv/bin/python -B studio.py --help
```

| Work | Start here |
|---|---|
| Main Quad and survey data | [Early generator](../PROJECT_UCL/04_Scripts/REBUILD.md), [map frame](../PROJECT_UCL/02_GIS/README.md) |
| District | [Scene assembly](../PROJECT_UCL/20_London/studio.py), [building modules](../PROJECT_UCL/20_London/architecture), [street and room changes](../PROJECT_UCL/20_London/Building016.md) |
| Interior studies | [Modelling notes](../PROJECT_UCL/20_London/Study017.md), [theatre measurements](../PROJECT_UCL/20_London/tests/HouseReview17/README.md) |
| Native renderer | [Viewer source](../PROJECT_UCL/20_London/viewer), [field solver](../PROJECT_UCL/20_London/climate) |
| Film | [Camera and editing notes](../PROJECT_UCL/20_London/Filming017.md), [edit list](../PROJECT_UCL/20_London/video/Campus/Release/镜头表.csv), [Concertino](../PROJECT_UCL/20_London/score/Concertino.md) |

The production notebooks are retained in Chinese. They refer to the original working directory. Building the base scene does not replay all subsequent changes. The complete historical sequence and some links in the notebooks require earlier scene versions, temporary geometry, instrument samples, separate source imagery or renders that are outside this distribution. The native app and the offline film renderer also depend on macOS, Metal and Apple development tools. A byte-identical film rebuild from this checkout alone is unavailable.

See [credits and terms](../PROJECT_UCL/CREDITS.md) and [the source ledger](../PROJECT_UCL/20_London/CORE.md).
