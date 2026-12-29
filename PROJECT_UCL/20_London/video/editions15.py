"""Small offline press kit. One source for the copy buttons and plain text."""
from pathlib import Path
import json
F=Path(__file__).resolve().parent/'Share'
F.mkdir(exist_ok=True)
posts=[
 ('小红书','把在 UCL 赶课的路做成了 3D',
'''在 UCL，哪段路你闭着眼都能走？

我把伦敦雨后的一小段校园做进了 Blender。从主楼前的水光，到 Gower Street 那扇木门，再跟着绿色的 B40 指示牌往下走。

最喜欢的一幕在后半段。工坊的灯照亮了一整面材料柜，玻璃后面还藏着一双绿色手套。出门天快黑了，Malet Place 的两盏灯正好亮着。

48 秒的三维重建。戴上耳机，能听见开头的木门和结尾的铁门，声音不太一样。

#UCL #伦敦大学学院 #伦敦留学 #Blender #建筑可视化'''),
 ('朋友圈','两扇门之间',
'''把 UCL 做成了 3D。雨后的主楼、去 B40 的楼梯、Malet Place 的两盏灯，剪在了这 48 秒里。你是从哪个镜头认出来的？'''),
 ('English','Between Two Gates · UCL',
'''How many seconds before you recognise the next turn?

The dome reflected in a wet Main Quad. The stairs down to Darwin B40. A pair of green gloves in the Materials Library.

I put these little pieces of UCL back together in Blender and made a 48-second film. Listen for the oak doors on Gower Street and the iron gates on Torrington Place.

A personal 3D reconstruction of Bloomsbury. Original score · Refrain.

#UCL #Bloomsbury #London #Blender #ArchViz'''),
 ('横版长文','两扇门之间｜用 Blender 重建一段 UCL',
'''从 Gower Street 推开南门，沿着绿白相间的通道走到南院，钻过砖拱，镜头再转进 Darwin 和 Institute of Making。

我想拍下的，是一扇门打开之后才看得见的东西。比如扶手后面还有一级平台，柜子尽头搭着梯子，街道拐到 Torrington Place，校门正好被两盏灯框住。

这支 96 秒的影片在可漫游的三维校园里取景。建筑几何在 Blender 中搭建，参考了公开照片、地图和通行资料。人物、天气和这一天的光线都是场景设计，室内部分细节经过推定。

00:00　South Gate
00:24　Darwin Building
00:48　Institute of Making
01:12　Malet Place

原创配乐《Lanterns》。个人创作，非 UCL 官方影像。'''),
 ('15 秒','绕一圈，还是 UCL',
'''下课要走好几分钟的路，装进了 15 秒。看到最后，试试能不能找到循环的接缝。

UCL in 15 seconds. Back where we started.
Blender · 原创配乐《Crossing》''')]
credit='''Map data © OpenStreetMap contributors · ODbL · https://www.openstreetmap.org/copyright
© Environment Agency. Contains OS data © Crown copyright and database right.
People adapted, rigged and animated from Digital Reality Lab, HSRD-100 · https://huggingface.co/datasets/digitalrealitylab/HSRD-100 · CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/
Textures and light · Poly Haven. Instrument samples · Versilian Studios, VSCO 2 CE. Field sounds · Joseph Sardin, BigSoundBank. CC0.
PROJECT UCL · Independent 3D reconstruction. No university affiliation implied.'''
def build():
 (F/'发布文案.txt').write_text('\n\n\n'.join('【'+t+'】\n'+c+'\n\n'+p for t,c,p in posts)+'\n\n\n【素材署名 · 可放在简介或置顶评论】\n'+credit+'\n',encoding='utf8')
 (F/'copy.js').write_text('const copyDeck='+json.dumps(dict(posts=posts,credit=credit),ensure_ascii=False,indent=1)+';\n',encoding='utf8')
if __name__=='__main__':build()
