# 漫游音效的来源

六段录音来自 Joseph Sardin 的 [BigSoundBank](https://bigsoundbank.com/)，采用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。公开版保留 [校验清单](index.json)，可查每个片段的起点、时长样本数和 SHA-256。影片和交互漫游使用同一组经过剪辑的素材。

| 录音 | 在校园模型中的用途 |
| --- | --- |
| [0376 · Footsteps, shoe on parquet](https://bigsoundbank.com/footsteps-shoe-on-parquet-s0376.html) | 木地板和室内脚步 |
| [0514 · Footsteps, shoe on concrete](https://bigsoundbank.com/footsteps-shoe-on-concrete-s0514.html) | 室外铺石脚步 |
| [0606 · Step, shoe on stone staircase](https://bigsoundbank.com/step-shoe-on-stone-staircase-s0606.html) | 台阶落脚声 |
| [0641 · London street](https://bigsoundbank.com/london-street-s0641.html) | 伦敦 Palace Theatre 附近的街声。将不同时间的片段叠合和低通，保留流动的人群底声 |
| [3576 · Birds in the city 2](https://bigsoundbank.com/birds-in-the-city-2-s3576.html) | 树冠附近鸟鸣，随太阳高度变化 |
| [0544 · Lecocq Garden in Clermont-Ferrand](https://bigsoundbank.com/lecocq-garden-in-clermont-ferrand-s0544.html) | 法国公园的水声，剪辑后用于 UCL East 河岸 |

这些是创作声景所用的录音，不能当作 UCL 现场采样或环境噪声测量。空间位置、脚步触发、室内衰减和风场调制由模型计算，和声音强弱的对应关系由听感决定。雨、积雪和部分近景细节仍由程序合成。

从 20_London 运行 `python score/walk_banks.py`。程序只读此文件夹中的六段原始录音。它按清单核对源文件，切出 84 个 48 kHz 单声道脚步样本，制作 112 秒街声、127 秒鸟鸣和 83 秒水声三个 24 kHz 双声道循环层，做三秒等功率淡化，生成 `viewer/build/Soundwalk.ucl`。未加载音色库时，漫游程序可用合成声降级播放。
