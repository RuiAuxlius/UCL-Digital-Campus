# 校园漫游的实时环境声

默认静音。在探索窗口中按一次 **M** 开启环境声，再按一次淡出。窗口失去焦点时暂停。程序用六段 [CC0 录音和 84 个脚步片段](../score/library/Ambience/README.md) 叠加实时合成声，不采集麦克风，不联网，不读取或改动系统音量。无需单独下载声音素材，也不改动影片配乐。

站在 Gower Street 朝街道转身，能听到轮胎经过和车流声的位置变化。走到主庭院，街声变远，树叶和零星鸟鸣逐渐出现。在 Donaldson 阅览室，脚步变轻，偶尔传来纸张翻动声。Phineas 和食堂有低声交谈般的底噪和稀疏的杯碟声，街声经过低通和错时叠合。到东校区过 Thornton Bridge，可以听到河边的水声。

这是按地点与天气创作的声音设计。道路、树木、河道和室内区域的定位参考工程的本地坐标及机位。市声和鸟鸣各有自己的时间变化，没有逐辆绑定车辆。听感未通过实地声压或混响测量校准。

## 风声和日照

在 Bloomsbury 打开 **M** 和 **C**。站在庭院中央，保持机位朝向不变。可用分号和单引号减小或增大参考风速，逗号和句号改变来风方位。请以当地的模拟气流判断听感，不要把 10 m 边界速度当成耳边的风速。路边声和鸟鸣仍有各自的位置。

[hearing3.hpp](hearing3.hpp) 在流动求解后从相机所在的格点复制 16 字节。三重缓冲异步等候 Metal 已完成的帧，线程间只交换数值。耳边气流影响风声和树叶声的强弱。迎风侧由水平视轴和水平风矢量确定，方向转换以约 0.17 秒的时间常数平滑。太阳高度从 −5° 到 6° 时，鸟声权重从 4.7% 升至 100%。模型没有计算声波传播。数值无效、网格外、切区和遮盖位置会清除上一处气流。UCL East 没有接入求解器。

## 集成

在主渲染器的 Objective-C++ 文件里包含 `sound3.hpp`，使用 ARC、C++17，并链接 `-framework AVFoundation`。所有宿主调用在主线程执行。下面的 `walkedMetres` 是上一帧至当前帧实际走过的水平距离，单位米。原地转身、暂停、切镜、跳转时应传零。路线上连续步行时可传所走路段的水平长度。

```objective-c++
#include "sound3.hpp"
static CampusSound3 sound;

// Once per scene, false for Bloomsbury and true for Stratford.
sound.campus(east);

// Once per displayed frame, both vectors in local Blender axes.
sound.update(eye, forward, walkedMetres, weather, covered, flying);

// M key down. Let the guide and focused text fields process input first.
if (event.keyCode == 46 && !event.isARepeat) {
    bool enabled = sound.toggle();
    // Refresh the audio status shown by the host.
}
```

| 接口 | 行为 |
|---|---|
| `sound.enabled()` | 获取用户的声音开关状态 |
| `sound.pause(true)` | 窗口失焦或进入静音预览时淡出并暂停，保留用户开关 |
| `sound.pause(false)` | 恢复原先已开启的声音 |
| `sound.volume(1.f)` | 可选的应用内线性增益，范围 0 到 1.6，默认 1 |
| `sound.stop()` | 结束播放并释放引擎 |

使用 `worldGrid.covered(eye)` 或渲染器已经算出的屋顶遮盖结果。直接使用最新显示帧的实际前向向量。相机为任意投影时，可以由逆矩阵算出视轴。天气编号与先前播放器一致，0 雨后、1 夏日、2 秋天、3 蓝调、4 夜景、5 阴天、6 小雨、7 冬晨、8 降雪。飞行模式不触发脚步。大幅跳转会重置步幅计。坡度由相邻眼位的变化近似，平地上约每 72 厘米一步。

第一次明确开启后才创建 AVAudioEngine 和双声道 AVAudioSourceNode，连接应用自己的主混音器。未能启动时 `toggle()` 返回 false 并恢复静音。音频回调以 48 kHz 生成左右声道。主线程只写入固定容量的单生产者队列。音频回调不访问文件或窗口，不分配新内存。

## 离线验证

在 `PROJECT_UCL/20_London` 下执行。测试只生成临时文件，编译时排除 AVAudioEngine 宿主代码，不打开音频设备。

```sh
xcrun clang++ -std=c++17 -O3 -DUCL_SOUND3_OFFLINE -x c++ -include viewer/sound3.hpp /dev/null -o /tmp/ucl-sound3-test
/tmp/ucl-sound3-test /tmp/ucl-sound3-test.wav
```

测试包含全部九种天气、相反朝向、室内和室外、空中飞行、切镜、步距、静音及高频更新。旧合成器的 72 秒测试波形含 3,456,000 个双声道采样帧和 75 次脚步，积分响度 −37.7 LUFS，响度范围 10.3 LU，真峰值 −19.1 dBTP。Gower Street 相反朝向的右左声道能量比从 +1.28 dB 变为 −1.29 dB。雨天下从街面切换至有遮挡的位置，均方根电平下降约 13 dB。默认静音区段与淡出后的区段均为数字零。测试覆盖离线波形和宿主编译链接，未在用户设备上试播。

### 录音和风向测试

```sh
python score/walk_banks.py
xcrun clang++ -std=c++17 -arch arm64 -O3 viewer/hearing_check.cpp -o tmp/hearing
tmp/hearing viewer/build/Soundwalk.ucl score/library/Ambience/index.json tmp/listen.f32
python viewer/hearing_check.py tests/WindReview
```

前两项测试使用实际录音库和实时混音器，以一个错误的文件头核验读取保护，再检查静音、风向、日照、雨天遮盖和四种行进场合。在 [44 秒测试](../logs/ListeningBalance.log) 中，33 次脚步触发。使用同一组背景、同一时刻和同一机位，将横向风速从 +3.5 改成 −3.5 m/s 后，右声道相对左声道的电平从 −1.61 变为 +5.94 dB。这里测的是混音信号，不代表真实校园中的声压。

最后一行用已执行三维风动检查的工作目录，重新运行四次 GPU 计算，逐字节核对听点读值。每次独立预热。系统会同时验证无风、风向变化、同输入复现。
