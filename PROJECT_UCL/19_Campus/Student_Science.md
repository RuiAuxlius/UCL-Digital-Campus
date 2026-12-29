# Student Centre 与 Science Library

建筑研究模块 [student_science.py](student_science.py) 随校园构建器运行。分组 23 是 Student Centre，24 是 DMS Watson Building 内的 Science Library。场景使用米，按 Gordon Street、Malet Place 两处实地入口和各自建筑底图定向。[OSM 底图说明](geo/LICENSE.md) 列有来源和授权。模型在原校园轮廓内单独重做了两栋建筑，重复组件保留为可编辑的实例。灯光功率、各层高度和镜头由脚本控制。

## 可核对的内容

| 参考 | 在模型中如何使用 |
|---|---|
| [Student Centre 建筑师项目](https://www.nicholashare.co.uk/projects/view/new-student-centre-ucl)、[Nicholas Hare 平剖面](https://atlive-wp.s3.eu-west-2.amazonaws.com/wp-content/uploads/ATWEB-NickHareArchitects-UCL-DRGS.pdf) | Gordon Street 主立面、层次、错层中庭、穿堂和采光顶，结合 [681098586](https://www.openstreetmap.org/way/681098586) 的轮廓拟合 |
| [UCL Estates 项目介绍](https://www.ucl.ac.uk/estates/case-studies/2021/jun/ucl-student-centre)、[Student Centre 服务页面](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/student-centre) | B2、B1、G、M 和 1–4 层的活动类型，庭院一侧的夹层出入口、三楼咖啡、四楼露台与 B2、M、2、4 层寄存柜 |
| [Science Library 官方介绍](https://www.ucl.ac.uk/library/using-library/libraries-and-study-spaces/science-library)、[馆藏分层表](https://www.ucl.ac.uk/library/sites/library/files/subject-locations.pdf)、[自助导览](https://www.ucl.ac.uk/library/sites/library/files/self-guided-tour-science.pdf) | 基于 [849005554](https://www.openstreetmap.org/way/849005554) 生成五层楼体，进门右侧主楼梯、学习舱、借阅服务、一楼生命科学、二楼医学、三楼数学与物理、四楼工程及研究生区域 |
| [AccessAble DMS Watson 建筑照片](https://www.accessable.co.uk/ucl/ucl/access-guides/dms-watson-building) | 核对入口石门洞与并排金属扶手、前台红色铺地、木衬板及红色楼梯挡板。现场照片只作研究，没有贴在模型上 |
| [Research Grid 介绍](https://www.ucl.ac.uk/library/news/2016/jan/new-research-grid-science-library-opens-graduate-students)、[2025 年改造说明](https://www.ucl.ac.uk/library/news/2025/oct/facilities-and-accessibility-improved-multiple-libraries-following-summer-refurbishment-works) | 视听讨论间、共同工作台、储物柜和茶水区，入口层增加研究生与社交学习空间 |

## 在模型中查看

- 相机 50–54 观察 Student Centre 门厅、阅读台阶、中庭、咖啡区和 Gordon Street。三条眼高路线通往下层安静空间、Japanese Garden 和屋顶。
- 相机 55–59 观察 Malet Place 门洞、Help Point、木饰面楼梯、三层书库和 Research Grid。两条路线从坡道进入四楼，或在三楼从楼梯间走到数学书架与阅览桌。
- [快速检查](tests/student_geometry.py) 在独立模块中用几何包围盒筛查动线，不读 Blender。整合后请以 audit_walk.py 的真实网格检查为准。

## 准确性边界与下次现场核对

两栋楼都是依据公开资料重构的可探索版本。没有竣工测量、室内扫描或校方最新改造图。各楼层标高、楼梯折返、分间、座位数量及特定书架均有推定。电梯为静态门面，卫生间、后勤区、专用办公室及真实展品未详建。Student Centre 的 Auto-icon 仅示意展柜。室外连接沿用既有校园地坪，夹层通向 Japanese Garden 的标高差用台阶消化。校方说明所述无障碍连接尚待现场复核。不能据此推断现实中的无障碍路线或开放权限。

若方便补拍，最有帮助的是从 Gordon Street 对街正视完整立面，夹层望向花园的门槛、转折与地面接缝，中庭同一角度向上及向下的照片，以及 Malet Place 两端坡道与门洞关系、科学图书馆三层书架末端和四层学习区各一组。每组保留一张含已知尺寸参照物的原图及拍摄楼层、朝向。只在获准拍摄的公共区域记录，避开访客、个人物品及亮屏。
