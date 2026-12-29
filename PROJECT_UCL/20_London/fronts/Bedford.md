# IOE ／ Bedford Way 的六级楼梯

[同机位对照](Bedford.html)　·　[双场景 Blender 工程](<../../17_Exports/London/Workshop/Bedford Landing.blend>)　·　[原有三栋楼](WalkingIn.html)

在 [AccessAble 的 IOE 导览](https://www.accessable.co.uk/ucl/access-guides/institute-of-education-bedford-way-20) 中找 Getting Around 一节，从较低的三层面向 Bedford Way。以照片中九个台阶角点拟合相机，另用两个栏杆底座检验对齐。单张透视图不能同时独立解出绝对尺度、焦距和楼梯深度。

| 在建模时固定的宽度 | 每个方案分别拟合机位后，九个角点的均方根误差 |
|---|---|
| 3.440 m | 1.14 像素 |
| 4.997 m | 10.03 像素 |

原照片按 1200 × 900 取点。第一个方案的两个底座分别相差约 0.99 和 1.02 像素。先让宽度参与优化，再把结果取整至厘米，以相同的固定宽度流程比较。假定每级高 0.148 米、进深 0.300 米。改变步高、进深后的七次敏感性计算给出约 3.31–3.95 米。这一范围描述模型对输入假设的反应，无法代替现场量尺或统计置信区间。[点位与计算](entrance_fit.py) · [参数](entrance_fit.json)

工程中的两个场景共用已标定的相机和光照，以便只看几何变化。切换右上角场景选择器即可比较。每个方案用 96 条垂线复核六级台阶，另查 104 与 1193 路线各 43 个位置和 233 个设施近邻样本。[复开报告](../logs/BedfordLanding.json)

014 的母版、实时漫游及短片仍沿用 4.997 米方案。下一次若在现场取证，最有用的是正对整段台阶、能看到左右栏杆底脚和踏步前缘的照片，再加任一处已知尺寸。

## 三张独立的 Cycles 图

[IOE](<../proofs/WalkingIn/Cycles/Walking In 2300.png>)　·　[Ramsay Hall](<../proofs/WalkingIn/Cycles/Walking In 2325.png>)　·　[25 Gordon Street](<../proofs/WalkingIn/Cycles/Walking In 2363.png>)

三张都来自同一个 [Walking In 工程](<../../17_Exports/London/Workshop/Walking In.blend>)，以 3840 × 2160、28 样本曝光。这组图与楼梯宽度实验分别保存。
