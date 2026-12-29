# UCL Digital Campus · 伦敦大学学院三维校园

[**直接逛三维校园 ↗**](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html#quad)　·　[在线导览](https://ruiauxlius.github.io/UCL-Digital-Campus/)　·　[English](README.md)　·　[下载中心](docs/DOWNLOADS.md)　·　[影片目录](docs/FILMS.md)　·　[制作手记](docs/PROCESS.md)　·　[搭建与校验](docs/BUILD.md)　·　[使用许可](LICENSING.md)

[![雨后的主庭院](PROJECT_UCL/stills/quad.jpg)](https://ruiauxlius.github.io/UCL-Digital-Campus/)

最早只是想试试，用 GPT 6.3 的 Persistent Mode，能不能把站在 Gower Street 门口看到的 UCL 做进 Blender。

做到后来，门口那张图倒没再纠结多久。沿着熟悉的路往里走，总觉得哪里还差一点。IOE 的楼梯转过去是什么样，Student Centre 的木台阶到底有几级，Bloomsbury Theatre 开乐池时前两排座位又去了哪里。这个项目就这样从一张图，慢慢变成了一座能走进去的校园。

## 先去哪里逛

网页版有 23 个室外起点和[七组建筑细模](https://ruiauxlius.github.io/UCL-Digital-Campus/#visits)的 77 个机位。右上角的分享按钮可以复制所选机位的起点链接。

用手机或电脑直接打开[在线导览](https://ruiauxlius.github.io/UCL-Digital-Campus/)。三维场景需要支持 WebGL 2 的浏览器。室外可以从一栋楼走到另一栋。更多室内路线和气候实验也收录在 [Mac 版 UCL London](docs/DESKTOP.md)。

| 地方 | 可以试试 |
| --- | --- |
| [主庭院](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html#quad) · [南门](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html#south) · [东校区](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html#east) | 拖动转身，左下角摇杆或 WASD 移动。按 Q / E 升降，按空格跟着镜头看一圈，按 L 切换晨光、午后、黄昏和阴天。 |
| [IOE](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=ioe#2300) · [数学楼](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=maths#2364) · [Ramsay Hall](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=ramsay#2322) | 在 IOE 看折返楼梯，去数学楼四层找双曲面模型，或从 Maple Street 走到 Ramsay 的接待厅。 |
| [Darwin B40](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=darwin#413) · [Institute of Making](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=making#2452) · [South Gate](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=south#2400) · [Malet Place](https://ruiauxlius.github.io/UCL-Digital-Campus/guide/campus/index.html?visit=malet#2460) | 点「依次看」浏览各处，或用箭头自己选机位。「回到街上」返回室外场景。 |
| [Student Centre](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/sections/rooms/index.html#3001) | 从平台回看门口，沿着木阶往上走。用 WASD 移动，拖动鼠标转身，按住 Shift 加速。 |
| [Jeremy Bentham Room](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/sections/rooms/index.html#3109) | 站在露台上，隔着一排拱窗往大厅里看。 |
| [Bloomsbury Theatre](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/sections/rooms/index.html#3209) | 在 3209 号机位按 **T**，看乐池收起后前两排座位的位置。 |
| [主庭院的天气](https://ruiauxlius.github.io/UCL-Digital-Campus/20_London/windroom/) | 调整时间和风向，观察门廊附近的风迹、日照和墙面温度。这里用的是数值实验，没有连接实时气象站。 |
| [五处阅览室](https://ruiauxlius.github.io/UCL-Digital-Campus/21_Reading_Rooms/) 和 [校址图集](https://ruiauxlius.github.io/UCL-Digital-Campus/22_Estates/) | 翻看图书馆、宿舍和其他校址的独立研究。距离较远的校区分开建模。 |

也可以把仓库下载到本地，在仓库根目录运行下面的命令，再访问 [本机预览](http://127.0.0.1:8000/)。

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory PROJECT_UCL
```

## 模型里有什么

|  |  |
| --- | --- |
| ![Wilkins 门廊柱头的卷叶](PROJECT_UCL/stills/portico.jpg) | ![图书馆的书架与红色走道](PROJECT_UCL/stills/light.jpg) |
| 主楼门廊的柱头 | 主图书馆的书架之间 |
| ![Student Centre 木阶](PROJECT_UCL/stills/stair.jpg) | ![剧院乐池](PROJECT_UCL/stills/theatre.jpg) |
| Student Centre 的木台阶 | 乐池里的谱架和乐器 |
| ![Institute of Making 工作台](PROJECT_UCL/stills/workshop.jpg) | ![UCL East](PROJECT_UCL/stills/east.jpg) |
| Malet Place 的工坊 | Marshgate 中庭悬挂的地球 |

主校区的 016 版有 99,423 个对象、33,537 个网格和 80 张打包图片。这个版本的导览数据收录 326 个地点和 359 条步行线。UCL East 用独立工程，围绕 Marshgate 和 One Pool Street 展开。导览地点包括室内房间、地标和机位，不能直接当作楼栋数。

- 想先改一小块，可以直接打开 [Wilkins.blend](PROJECT_UCL/17_Exports/London/Workshop/Wilkins.blend)。大工程建议先用实体模式。
- 想看建筑怎么搭起来，可以从 [主庭院](PROJECT_UCL/04_Scripts/REBUILD.md)、[分区建筑代码](PROJECT_UCL/20_London/architecture)、[场景组装](PROJECT_UCL/20_London/studio.py) 和 [三处室内精修](PROJECT_UCL/20_London/Study017.md) 看起。
- 想研究实时漫游和天气，可以看 [Metal 渲染器](PROJECT_UCL/20_London/viewer)、[风场、日照和传热](PROJECT_UCL/20_London/climate)，以及 [地图与高程资料](PROJECT_UCL/20_London/CORE.md)。

## 可以下载什么

[下载中心](docs/DOWNLOADS.md)按用途列出了单独下载链接和文件大小。源码与附件合计有 **81 个不同的 Blender 文件**，含历次模型、组件库、灯光、场景研究和剪辑工程。另有 63 个 GLB 交换文件分装在两个压缩包里。桌面漫游内置主校区 014 和东校区 002，主校区的可编辑模型更新到 016。可以按需取用。

[Mac 按键和重新编译](docs/DESKTOP.md) · [网站构建](docs/WEB.md) · [完整性校验表](docs/SHA256SUMS-All.txt) · [GitHub Release](https://github.com/RuiAuxlius/UCL-Digital-Campus/releases/tag/v1.1.0)

## 在校园里拍片

[在线播放《课间 · 门里》](https://ruiauxlius.github.io/UCL-Digital-Campus/#cinema)　·　[30 个剪辑及各自画质选择](docs/FILMS.md)　·　[4K 母版合并方法](docs/FILMS.md#uhd)

《课间 · 门里》是用这套模型拍摄的一部短片。4 分 48 秒，87 个镜头，经过 55 处地点。从 Ramsay Hall 出门，到剧院开场前的乐池。可以沿着 [地点清单](PROJECT_UCL/20_London/video/Campus/Release/沿途地点.md) 走，也可以翻 [镜头表](PROJECT_UCL/20_London/video/Campus/Release/镜头表.csv)、[双语字幕](PROJECT_UCL/20_London/video/Campus/Release/双语.srt) 和 [配乐工程](PROJECT_UCL/20_London/score)。

![傍晚的穹顶](PROJECT_UCL/stills/dusk.jpg)

## 说明与许可

项目由 [RuiAuxlius](https://github.com/RuiAuxlius) 独立创作，与 UCL 官方无隶属关系。建模参考了公开地图、高程、照片和建筑资料。部分楼宇只做了外立面，室内尺寸、陈设、天气和人物含推定。模型不用于实际导航或工程计算。

原创代码使用 [MIT](LICENSE)。原创模型、渲染图和影片使用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.zh-hans)，限署名非商用。地图数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，另含英国环境署、Ordnance Survey 和 Digital Reality Lab 的资料。[许可范围与署名示例](LICENSING.md) · [完整来源](PROJECT_UCL/CREDITS.md)。
