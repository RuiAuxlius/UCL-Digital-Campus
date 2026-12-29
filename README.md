# UCL Digital Campus

[**Explore in 3D ↗**](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?lang=en#quad)　·　[Campus guide](https://ruiauxlius.github.io/UCL-Digital-Campus/?lang=en)　·　[中文介绍](README.zh-CN.md)　·　[Downloads](docs/DOWNLOADS.md)　·　[Film archive](docs/FILMS.md)　·　[Build](docs/BUILD.md)　·　[Making of](docs/PROCESS.md)　·　[Licences](LICENSING.md)

[![The Wilkins Building across the wet paving of UCL’s Main Quad](PROJECT_UCL/stills/quad.jpg)](https://ruiauxlius.github.io/UCL-Digital-Campus/?lang=en)

I started by asking whether I could rebuild the view from Gower Street in Blender, using GPT 6.3 in Codex’s Persistent Mode. Then I wanted to walk through the gate. A few days later I was counting steps in the Student Centre and trying to work out where the front two rows go when Bloomsbury Theatre opens its orchestra pit.

This is my independent 3D study of **University College London**. It covers the streets and interiors of Bloomsbury, a separate model of UCL East in Stratford, five further reading rooms and an atlas of the university’s other sites. You can edit the scenes, take a walk, change the weather or make your own film.

## Where to start

| I want to… | Start here |
| --- | --- |
| Explore outdoors | Open the [Main Quad](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?lang=en#quad), [South Gate](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?lang=en#south) or [UCL East](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?lang=en#east). Choose a view or press **Space** for an aerial tour. Drag to look, use **WASD** or the touch joystick to move, and **Q / E** to change height. |
| Look inside a building | Open the [Newsam Library](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=ioe&lang=en#66), [Mathematics](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=maths&lang=en#2364), [Ramsay Hall](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=ramsay&lang=en#2322) or [Darwin B40](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=darwin&lang=en#413). [All seven building studies](https://ruiauxlius.github.io/UCL-Digital-Campus/?lang=en#visits) contain 77 camera positions, separate from the 23 outdoor starting views. |
| Walk through a building | Try the [Student Centre stair](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/sections/rooms/index.html#3001), the [Jeremy Bentham Room](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/sections/rooms/index.html#3109) and the [theatre](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/sections/rooms/index.html#3209). Use **WASD**, drag to look around and hold **Shift** to run. Press **T** over the pit to bring back the seats. |
| Edit the campus | Start small with [Wilkins.blend](PROJECT_UCL/17_Exports/London/Workshop/Wilkins.blend). Get the [Bloomsbury and East master scenes](docs/DOWNLOADS.md). The sites have separate coordinate systems. |
| Change the weather | Open the [Weather Room](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/windroom/). Change the hour or wind direction and compare a sunny wall with a shaded one. [Numerical methods](PROJECT_UCL/20_London/climate) |
| Travel between buildings | Open the [UCL London desktop app](docs/DESKTOP.md) for Apple Silicon. Find a place with **G**. Switch to flight with **F**. |
| Explore the source | [Geometry](PROJECT_UCL/20_London/architecture) · [Scene assembly](PROJECT_UCL/20_London/studio.py) · [Metal viewer](PROJECT_UCL/20_London/viewer) · [Survey and source ledger](PROJECT_UCL/20_London/CORE.md) |
| Look behind the camera | [Shot list](PROJECT_UCL/20_London/video/Campus/Release/镜头表.csv) · [Location guide](PROJECT_UCL/20_London/video/Campus/Release/沿途地点.md) · [Original music](PROJECT_UCL/20_London/score) · [Editing notes](PROJECT_UCL/20_London/Filming017.md) |

The share button links to the starting camera of the selected view. The [online guide](https://ruiauxlius.github.io/UCL-Digital-Campus/?lang=en) needs only a modern WebGL 2 browser. You can also run it locally. From the repository root, start the server below and open [the local campus](http://127.0.0.1:8000/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory PROJECT_UCL
```

## Across Bloomsbury

|  |  |
| --- | --- |
| ![A carved acanthus capital on the portico](PROJECT_UCL/stills/portico.jpg) | ![Book stacks on a red-carpeted aisle in the Main Library](PROJECT_UCL/stills/light.jpg) |
| **The Portico** · From the paving, look up at the acanthus leaves. | **Main Library** · A quiet aisle between the bookcases. |
| ![Red brick and stonework at the Cruciform Building](PROJECT_UCL/stills/cruciform.jpg) | ![Wilkins Building seen from the courtyard garden](PROJECT_UCL/stills/garden.jpg) |
| **Cruciform** · Across Gower Street from the Main Quad. | **Behind Wilkins** · The familiar dome from the garden. |
| ![The central wooden stair of the Student Centre](PROJECT_UCL/stills/stair.jpg) | ![A music stand in the orchestra pit](PROJECT_UCL/stills/theatre.jpg) |
| **Student Centre** · Nine steps, a landing, twelve more. | **Bloomsbury Theatre** · Two layouts of the same auditorium. |
| ![The workshop at the Institute of Making](PROJECT_UCL/stills/workshop.jpg) | ![The suspended globe in Marshgate](PROJECT_UCL/stills/east.jpg) |
| **Malet Place** · The workbenches at the Institute of Making. | **Stratford** · The globe suspended in Marshgate. |

### What is modelled

The Bloomsbury [016 scene](docs/blender-checks.json) holds **99,423 objects**, 33,537 meshes and 80 packed images. The [production guide](PROJECT_UCL/20_London/Building016.md) records 326 destinations and 359 walking routes for this edition. UCL East has a separate model with 6,587 objects. The counts describe different things. A camera, landmark or room can be a destination.

The [room studies](PROJECT_UCL/20_London/Study017.md) have more detail than the corresponding district models. The [reading rooms](PROJECT_UCL/21_Reading_Rooms) and [estates](PROJECT_UCL/22_Estates) are separate volumes. Geometry comes from mapped footprints, surface and terrain heights, public photographs and architectural references. Some spaces have only an exterior. Furnishings, dimensions, occupants, weather and lighting include interpretation.

## From model to film

[Watch the 4:48 film with subtitles](https://ruiauxlius.github.io/UCL-Digital-Campus/?lang=en#cinema)　·　[30 cuts and original encodes](docs/FILMS.md)　·　[Editing files and audio](docs/DOWNLOADS.md)

*Between Lectures · Open House* (《课间 · 门里》) is one of the films made inside the model. The 4:48 cut follows 55 places in 87 shots. The [edit list](PROJECT_UCL/20_London/video/Campus/Release/镜头表.csv), [subtitles](PROJECT_UCL/20_London/video/Campus/Release/English.srt) and [Concertino score](PROJECT_UCL/20_London/score/Concertino.md) share the same timeline. The films combine procedural Blender scenes, a custom Metal renderer and selected Cycles inserts.

![The flag above the Wilkins dome at dusk](PROJECT_UCL/stills/dusk.jpg)

## Contents of this edition

The [download guide](docs/DOWNLOADS.md) groups the assets by use. You can get one room, a historical scene, the still gallery, the viewer or a particular film. The collection includes **81 distinct Blender files** across the repository and the release, counting scene revisions, libraries and edits. The two GLB packs hold 63 exchange files. The [Mac viewer](docs/DESKTOP.md) ships with an earlier Bloomsbury scene, 014. The 016 master and later room studies are available separately.

[How it was made](docs/PROCESS.md) · [Web build](docs/WEB.md) · [SHA-256](docs/SHA256SUMS-All.txt) · [All release assets](https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/tag/v1.1.0)

## Reuse

Original code is available under the [MIT licence](LICENSE). Original models, rendered images and films are shared under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). See [licensing by material](LICENSING.md) and [source credits](PROJECT_UCL/CREDITS.md) for attribution requirements and exceptions.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · Environment Agency and Ordnance Survey data · human models adapted from [Digital Reality Lab, HSRD-100](https://huggingface.co/datasets/digitalrealitylab/HSRD-100), CC BY 4.0.

Independent work by [RuiAuxlius](https://github.com/RuiAuxlius). Unaffiliated with UCL. The model and simulations are illustrative. Please use official campus information for navigation and access.
