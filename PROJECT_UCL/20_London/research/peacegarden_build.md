# 从局部剖切图找到现场机位

[进入离线图册](peacegarden_guide.html) 后可依次查看日本庭园、Student Centre、Science Library、考古学院、IOE、25 Gordon Street 与 Lewis’s 的 31 组楼层切片。图中角度和位置从相机脚本生成。查看器能在图上选择镜头和路线，并用哈希记住选择。若没有小图，仍可在原工程中按固定编号找镜头。

## 建议先看的四段

| 入口 | 现场可核对项 |
| --- | --- |
| [庭园双面碑](peacegarden_guide.html#garden/1665) | 以公共步道为基准记录碑、花坛和斜坡的相对位置 |
| [Huntley](peacegarden_guide.html#lewis/515) | 沿窗口侧看吧台转角、墙面图案和楼梯入口 |
| [IOE](peacegarden_guide.html#ioe/972) | 对照低位广场、教学楼入口和露台标高 |
| [Phineas](peacegarden_guide.html#gordon/504) | 按窗间柱定位舞台、饮品台和休息区 |

图面是从原模型提取的建筑剖切及投影，局部验证照片是计算机渲染。邻区只画与步行有关的部分。循环浏览楼层可以看出哪些门洞和楼梯连在一起。颜色、家具及沿街临时设施可能已变化。固定镜头以全工程版本为准，图中路线编号仅用于本图册内部切换。

## 重建图册

在 `PROJECT_UCL/20_London` 中使用项目 Python 环境和 C11 编译器。剖面生成器每次单独重建一个区域，避免一次加载完整街区。要检查页面交互可在 Node.js 中执行校验脚本。

```sh
../../.venv/bin/python -B tools/peacegarden_guide.py
node tests/peacegarden_interface.cjs
```

若缓存齐全，更新单栋只需重建其剖面，再重新装订。可选区域为 `garden`、`centre`、`science`、`arch`、`ioe`、`gordon` 与 `lewis`。

```sh
../../.venv/bin/python -B tools/peacegarden_guide.py --section garden
../../.venv/bin/python -B tools/peacegarden_guide.py --cached
```

脚本会比对 `tests` 内相应局部测试报告中的镜头位置、焦距、俯仰、方位。若相机已移动，旧图不再插入。已有交付 HTML 内嵌切片及匹配的小图，重新查看时无需保留渲染缓存。

研究依据分别见 [庭园](PeaceGarden.md)、[学生中心与图书馆](Learn.md)、[学生会](Union.md)。[现场配准说明](../../17_Exports/London/Field/README.md) 提供双面碑坐标样表，可按同样方法另选门洞和柱脚建立校准点。
