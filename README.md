# Between Lectures · UCL

**课间 · 门里**　[中文介绍](README.zh-CN.md)　·　[Film & downloads](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/tag/v1.0.0)　·　[Making the model](docs/BUILD.md)

[![An aerial view over the Wilkins Building, with the opening title of Between Lectures](PROJECT_UCL/stills/aerial.jpg)](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/tag/v1.0.0)

I started with one question. Could I rebuild UCL's Main Quad in Blender with GPT 6.3 running in Codex's Persistent Mode? A few days later I was checking the stairs in the Maths building and asking where the orchestra pit had gone.

*Between Lectures* follows a day at University College London, from the front steps of Ramsay Hall to a seat in Bloomsbury Theatre. It runs for **4 minutes 48 seconds**. The models are editable, and you can take a different route through three of the interiors yourself.

## Take a look

| Download | What to do |
| --- | --- |
| [Watch the film · MP4](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/Between-Lectures-1080p.mp4) | 1080p, 24 fps, stereo. Follow the [55 stops](PROJECT_UCL/20_London/video/Campus/Release/沿途地点.md) or use the [English subtitles](PROJECT_UCL/20_London/video/Campus/Release/English.srt). |
| [Open House · ZIP](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/Open-House.zip) | Unzip and open `Open-House/index.html`. Explore the rooms, browse 27 camera studies or change the wind over the quad. Requires a WebGL 2 browser. |
| [Bloomsbury · Blender](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/UCL_016.blend) | The district master, with 99,423 objects and 80 packed images. Start in solid mode. |
| [UCL East · Blender](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/UCL_East_002.blend) | A separate scene around Marshgate and One Pool Street. |
| [Ten smaller scenes · ZIP](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/UCL-Studios.zip) | For a lighter start, try the [Wilkins façade](PROJECT_UCL/17_Exports/London/Workshop/Wilkins.blend) or open the two arrangements of the theatre side by side. |

Blender 5.2.5 LTS was used to reopen each published scene with automatic scripts disabled. [File checks](docs/blender-checks.json) · [Download checksums](docs/SHA256SUMS.txt)

## From Gower Street to the orchestra pit

![The Main Quad after rain, framed by the trees at the entrance](PROJECT_UCL/stills/quad.jpg)

|  |  |
| --- | --- |
| ![Carved capital on the portico](PROJECT_UCL/stills/portico.jpg) | ![Looking straight up into the Octagon](PROJECT_UCL/stills/light.jpg) |
| **Wilkins Building** · A close look at the portico. | **The Octagon** · Looking up on the way to the library. |
| ![Wooden stair at the Student Centre](PROJECT_UCL/stills/stair.jpg) | ![View from above the orchestra pit](PROJECT_UCL/stills/theatre.jpg) |
| **Student Centre** · Nine steps, a landing, then twelve more. | **Bloomsbury Theatre** · Press **T** in the tour to put the front rows back. |

The film uses Blender geometry, a custom Metal renderer and selected Cycles inserts. The main stage, library, street and teaching spaces have different levels of detail. Some buildings are represented by their exteriors alone. Furnishings, occupants and lighting include interpretation. The project is independent of UCL.

## Inside the project

- **Model** · [Scene assembly](PROJECT_UCL/20_London/studio.py), [architecture](PROJECT_UCL/20_London/architecture), [interior studies](PROJECT_UCL/20_London/Study017.md), [maps and sources](PROJECT_UCL/20_London/CORE.md).
- **Weather** · [Wind, sun and surface temperature](PROJECT_UCL/20_London/windroom) in the browser and [the Metal implementation](PROJECT_UCL/20_London/climate). These are illustrative experiments.
- **Film** · [87-shot edit list](PROJECT_UCL/20_London/video/Campus/Release/镜头表.csv), [original score](PROJECT_UCL/20_London/video/Campus/Release/Concertino.m4a), [MIDI](PROJECT_UCL/20_London/score/Concertino.mid) and [score notes](PROJECT_UCL/20_London/score/Concertino.md).

The public edition includes the production scripts, selected build inputs, the local browser tour and stills from the film. Personal research photographs, render caches, native app bundles, previous masters and the full-resolution film master stay outside the repository. See [the build guide](docs/BUILD.md) for dependencies and limits.

![Wilkins dome and flag at dusk](PROJECT_UCL/stills/dusk.jpg)

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · Environment Agency and OS data · People adapted from [Digital Reality Lab, HSRD-100](https://huggingface.co/datasets/digitalrealitylab/HSRD-100) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Full credits and terms](PROJECT_UCL/CREDITS.md).
