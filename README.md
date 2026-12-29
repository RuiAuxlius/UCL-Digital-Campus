# UCL Digital Campus

[中文介绍](README.zh-CN.md)　·　[Downloads](https://github.com/RuiAuxlius/UCL-Digital-Campus/releases)　·　[Building the model](docs/BUILD.md)　·　[Credits](PROJECT_UCL/CREDITS.md)　·　[Licences](LICENSING.md)

![The Wilkins Building across the wet paving of UCL’s Main Quad](PROJECT_UCL/stills/quad.jpg)

I started by asking whether I could rebuild the view from Gower Street in Blender, using GPT 6.3 in Codex’s Persistent Mode. Then I wanted to walk through the gate. A few days later I was counting steps in the Student Centre and trying to work out where the front two rows go when Bloomsbury Theatre opens its orchestra pit.

This is my independent 3D study of **University College London**. It covers the streets and interiors of Bloomsbury, a separate model of UCL East in Stratford, five further reading rooms and an atlas of the university’s other sites. You can edit the scenes, take a walk, change the weather or make your own film.

## Where to start

| I want to… | Start here |
| --- | --- |
| Walk through a building | Open `PROJECT_UCL/index.html` in a local checkout. Try the Student Centre stair, the windows of the Jeremy Bentham Room and the theatre. Use **WASD**, drag to look around and hold **Shift** to run. Press **T** over the pit to bring back the seats. |
| Edit the campus | Start small with [Wilkins.blend](PROJECT_UCL/17_Exports/London/Workshop/Wilkins.blend). Find the Bloomsbury and East masters under [Releases](https://github.com/RuiAuxlius/UCL-Digital-Campus/releases). The sites have separate coordinate systems. |
| Change the weather | Open [Weather Room](PROJECT_UCL/20_London/windroom/index.html) locally. Change the hour or wind direction and compare a sunny wall with a shaded one. [Numerical methods](PROJECT_UCL/20_London/climate) |
| Explore the source | [Geometry](PROJECT_UCL/20_London/architecture) · [Scene assembly](PROJECT_UCL/20_London/studio.py) · [Metal viewer](PROJECT_UCL/20_London/viewer) · [Survey and source ledger](PROJECT_UCL/20_London/CORE.md) |
| Look behind the camera | [Shot list](PROJECT_UCL/20_London/video/Campus/Release/镜头表.csv) · [Location guide](PROJECT_UCL/20_London/video/Campus/Release/沿途地点.md) · [Original music](PROJECT_UCL/20_London/score) · [Editing notes](PROJECT_UCL/20_London/Filming017.md) |

GitHub displays HTML as source. Download the files first, or serve the checkout on your own computer with the command below. Open [the local campus](http://127.0.0.1:8000/) in a WebGL 2 browser.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory PROJECT_UCL
```

## Across Bloomsbury

|  |  |
| --- | --- |
| ![A carved acanthus capital on the portico](PROJECT_UCL/stills/portico.jpg) | ![The Octagon from below](PROJECT_UCL/stills/light.jpg) |
| **The Portico** · From the paving, look up at the acanthus leaves. | **The Octagon** · A circle of light on the way to the library. |
| ![Red brick and stonework at the Cruciform Building](PROJECT_UCL/stills/cruciform.jpg) | ![Wilkins Building seen from the courtyard garden](PROJECT_UCL/stills/garden.jpg) |
| **Cruciform** · Across Gower Street from the Main Quad. | **Behind Wilkins** · The familiar dome from the garden. |
| ![The central wooden stair of the Student Centre](PROJECT_UCL/stills/stair.jpg) | ![Looking down into the orchestra pit](PROJECT_UCL/stills/theatre.jpg) |
| **Student Centre** · Nine steps, a landing, twelve more. | **Bloomsbury Theatre** · Two layouts of the same auditorium. |
| ![The workshop at the Institute of Making](PROJECT_UCL/stills/workshop.jpg) | ![Another view from UCL East](PROJECT_UCL/stills/east.jpg) |
| **Malet Place** · The workbenches at the Institute of Making. | **Stratford** · A second campus beside the Waterworks River. |

### What is modelled

The Bloomsbury [016 scene](docs/blender-checks.json) holds **99,423 objects**, 33,537 meshes and 80 packed images. The [production guide](PROJECT_UCL/20_London/Building016.md) records 326 destinations and 359 walking routes for this edition. UCL East has a separate model with 6,587 objects. The counts describe different things. A camera, landmark or room can be a destination.

The [room studies](PROJECT_UCL/20_London/Study017.md) have more detail than the corresponding district models. The [reading rooms](PROJECT_UCL/21_Reading_Rooms) and [estates](PROJECT_UCL/22_Estates) are separate volumes. Geometry comes from mapped footprints, surface and terrain heights, public photographs and architectural references. Some spaces have only an exterior. Furnishings, dimensions, occupants, weather and lighting include interpretation.

## From model to film

*Between Lectures · Open House* (《课间 · 门里》) is one of the films made inside the model. The 4:48 cut follows 55 places in 87 shots. The [edit list](PROJECT_UCL/20_London/video/Campus/Release/镜头表.csv), [subtitles](PROJECT_UCL/20_London/video/Campus/Release/English.srt) and [Concertino score](PROJECT_UCL/20_London/score/Concertino.md) share the same timeline. The films combine procedural Blender scenes, a custom Metal renderer and selected Cycles inserts.

![The flag above the Wilkins dome at dusk](PROJECT_UCL/stills/dusk.jpg)

## Reuse

Original code is available under the [MIT licence](LICENSE). Original models, rendered images and films are shared under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). See [licensing by material](LICENSING.md) and [source credits](PROJECT_UCL/CREDITS.md) for attribution requirements and exceptions.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · Environment Agency and Ordnance Survey data · human models adapted from [Digital Reality Lab, HSRD-100](https://huggingface.co/datasets/digitalrealitylab/HSRD-100), CC BY 4.0.

Independent work by [RuiAuxlius](https://github.com/RuiAuxlius). Unaffiliated with UCL. The model and simulations are illustrative. Please use official campus information for navigation and access.
