# TeamUCL Gym · Bloomsbury

场景从 Gordon Street 的原有剧院入口上行。在售票处与酒吧之间进入新门，转上三组折返楼梯，穿过三楼接待厅到达训练场。两条新路线首尾相接。独立机位为 560–569，推荐 563 观察训练场全貌、564 看力量区和 568 看自由重量区。

## 依据与限度

- [学生会场馆主页](https://studentsunionucl.org/teamucl-gym/)和[更名说明](https://studentsunionucl.org/articles/teamucl-gym-members-app)确认这里是原 Bloomsbury Fitness，位于 15 Gordon Street 剧院楼的英国三楼。2025 年 1 月翻修后的[健身区照片与设施说明](https://studentsunionucl.org/teamucl-gym/facilities)用于比对深色金属顶棚、线形灯、绕柱白环灯、发光柱套、高窗、器材分区与白色端墙标志。图片仅作研究参考，场景使用自建三维件及程序材质。
- [Survey of London, University College London](https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=271) 印刷页 252–253，图 168–169 的门厅平面与剧院剖面用于确定门厅和与舞台塔的相对关系。图中观众席上方的划艇训练池反映历史层叠方式。现状器材位置依据学生会照片推定。[UCL Estates 的剧院改造介绍](https://www.ucl.ac.uk/estates/case-studies/2021/sep/bloomsbury-theatre)补充了历史背景。
- 建筑底图采用 [OSM way 383553353](https://www.openstreetmap.org/way/383553353)，© OpenStreetMap contributors，ODbL。高度参照英国 Environment Agency 1 米 DSM 与 DTM，按原楼剧院天花顶面 14.913 米确定三层走面 15.125 米。现有总装坐标高度以校园基准面为零，训练厅约 29 × 15 米，顶约 19.7 米，屋顶设备约 21.6 米，临街高体量约 24 米。屋顶分区与室内净高为估算，不能据此推定真实结构尺寸。
- 自建跑步机、阶梯机、单车、配重塔、拉索训练站、腿部训练器、高位下拉、举重台、哑铃架和训练凳等装配件。真实场地有 80 多件器材，本模型只重建代表性器材和通行间距。Mandela、MPR 教室、独立划船与单车区、壁球场、更衣与淋浴区未开放。上层入口仅留导向。
- 尚无当代竣工图。门厅分流、门位、78 级踏步、接待台、楼层过渡和器材数量均为可通行的建筑推演。真实开放时间、会员资格和入馆路线请以现场为准。若获许可，可优先补拍无人的入口公共导向牌、楼梯上下平台、训练场对角全景和高窗一侧的梁柱节点，以校正后续版本。

## 复现和检查

在 `20_London` 执行以下命令即可单独加载旧楼、剧院和训练场。脚本只写入 `tests/gym_*`，无需运行完整城市。剧院在旧楼上的挖空保持原样，新增挖空仅作用于旧底模。

```sh
../../.venv/bin/python -B tests/gym_qa.py all final --audit --views 563,564 --width 764 --spp 10
```

在本地低采样图中核对 560–569 全部机位以及剧院门厅与观众席，再对接待厅、照明、器材间距和机位执行两轮调整。以原路线插值逐帧对局部网格和实例作地板射线、眼部轨迹和眼胸膝三处邻近测试。剧院两条路线 752、940 帧，训练场入口 89.19 米 / 1741 帧，室内巡回 49.95 米 / 975 帧。共 4408 帧，通过上述局部检验。临街人行道在局部试验中以统一地坪近似，未开网格倒角。详见 `tests/gym_final.json`。全场的街具和地面仍需总装验证。
