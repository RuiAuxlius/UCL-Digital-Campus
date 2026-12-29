# 课间 · 门里

[English](README.md)　·　[下载成片、漫游和模型](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/tag/v1.0.0)　·　[源码说明](docs/BUILD.md)

![雨后的 UCL 主庭院](PROJECT_UCL/stills/quad.jpg)

最开始只想用 GPT 6.3 的 Persistent Mode 做个实验，看看能不能在 Blender 里把 UCL 的 Main Quad 搭出来。后来越做越远，开始跟它较真数学楼的楼梯长什么样，Bloomsbury Theatre 的乐池怎么没画出来。

平时总是赶着上课。这一次，从 Ramsay Hall 门口出发，在学校里慢慢走了一遍。

## 先看短片

**[《课间 · 门里》下载 · 04:48](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/Between-Lectures-1080p.mp4)**　·　[中文字幕](PROJECT_UCL/20_London/video/Campus/Release/中文.srt)　·　[双语字幕](PROJECT_UCL/20_London/video/Campus/Release/双语.srt)　·　[沿途地点](PROJECT_UCL/20_London/video/Campus/Release/沿途地点.md)

全片 12 章，87 个镜头。03:18 走进 Student Centre，04:24 从上方看进剧院乐池。影片以 Blender 场景为基础，结合 Metal 离线渲染与 Cycles 室内补拍。发布版为 1080p、24 帧、立体声，仓库保留了几张 [4K 母版截帧](PROJECT_UCL/stills)。

|  |  |
| --- | --- |
| ![Cruciform 的红砖立面](PROJECT_UCL/stills/cruciform.jpg) | ![从树枝后望向穹顶](PROJECT_UCL/stills/garden.jpg) |
| Cruciform Building | Wilkins Building |
| ![Institute of Making 工作台](PROJECT_UCL/stills/workshop.jpg) | ![学生中心的木台阶](PROJECT_UCL/stills/stair.jpg) |
| Institute of Making | Student Centre |
| ![乐池里的乐器和指挥台](PROJECT_UCL/stills/theatre.jpg) | ![从舞台看观众席与楼座](PROJECT_UCL/stills/house.jpg) |
| Bloomsbury Theatre · 乐池 | 从台上看回观众席 |

## 自己走进楼里

下载 [Open-House.zip](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/Open-House.zip)，完整解压后双击里面的 `index.html`。已经下载整个仓库的话，直接打开 `PROJECT_UCL/index.html`。需要支持 WebGL 2 的浏览器。

- **学生中心**　从木台阶往夹层走。用 WASD 移动，按住 Shift 加速，拖动转头，空格沿路线走。
- **Jeremy Bentham Room**　按 C 切换到拍摄机位，试试从露台向里看的 3109。
- **Bloomsbury Theatre**　到 3209 号机位看乐池。按 T 对照前两排恢复后的剧场。两种布置分别建模。
- **主庭院**　在 Weather Room 里调风向和时间，看看日照、风速和墙温的变化。模拟只用来观察趋势。

## 打开 Blender 工程

[布卢姆斯伯里主模型](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/UCL_016.blend)　·　[UCL East](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/UCL_East_002.blend)　·　[十份分场景工程](https://github.com/RuiAuxlius/UCL-Between-Lectures/releases/download/v1.0.0/UCL-Studios.zip)

用 Blender 5.2.5 LTS 打开，保持关闭自动执行脚本即可。内存有限时，建议先试约 30 MB 的 [Wilkins 门廊](PROJECT_UCL/17_Exports/London/Workshop/Wilkins.blend)。[工程复开结果](docs/blender-checks.json)与[下载校验值](docs/SHA256SUMS.txt)可供核对。

本项目由个人独立制作，与 UCL 官方无隶属关系。部分建筑只有外观，室内尺寸、陈设和人物活动有推定成分。请勿将模型用于实际导航、测绘或工程判断。

配乐 [Concertino](PROJECT_UCL/20_London/video/Campus/Release/Concertino.m4a)　·　[镜头表](PROJECT_UCL/20_London/video/Campus/Release/镜头表.csv)　·　[建模资料](PROJECT_UCL/20_London/CORE.md)　·　[素材署名与使用说明](PROJECT_UCL/CREDITS.md)
