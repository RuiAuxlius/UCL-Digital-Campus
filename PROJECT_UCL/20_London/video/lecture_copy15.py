"""Ready-to-post copy. Stored locally. No network calls or social logins."""
from pathlib import Path
import json,sys
T=Path(__file__).resolve().parent/'Campus'
posts=[
 ('小红书','在 UCL 赶课，哪有空抬头看穹顶',
'''这次终于有空了。我把 UCL 搬进了 Blender，给自己留了 4 分 48 秒，慢慢走一次。

从 Ramsay Hall 的蓝门出发。雨刚停，主庭院里有两个穹顶，一个在天上，一个在脚下。

平时进图书馆总是直奔座位，这次想看看钟底下那排长桌。经过边沁厅，里面在讲声学。从 Darwin B40 出来，顺便拐进工坊，玻璃柜里有一双绿色手套。后来还跑了一趟东校区，去看 Marshgate 中庭的地球。

私心把最后一章留给了 Bloomsbury Theatre。镜头越过第一排红椅子，能看见乐池里的键盘和摊开的谱子。

戴上耳机。走进楼里，还能听见身后高尔街的车声一点点变远。

你在哪个镜头认出了自己每天走的路？

《课间》Between Lectures
三维校园重建 · 原创配乐 Concertino

#UCL #伦敦大学学院 #伦敦留学 #Blender #校园日常'''),
 ('96 秒竖版','UCL 同学，看几秒能认出自己的教室？',
'''把平时赶课的路做成了 3D。

喜欢下过雨的主庭院，尤其是脚下多出来的那排柱子。还想记住主图书馆的挂钟、Darwin 楼梯口那块绿色的牌子，和工坊的一双手套。

这次也去了趟东校区。最后十二秒，回到 Bloomsbury Theatre，看看第一排座椅前面有什么。

《课间》Between Lectures
96 秒 · 40 个三维镜头 · 原创配乐 Intermezzo
个人作品，部分室内根据公开资料推演。

#UCL #伦敦大学学院 #UCLEast #伦敦留学 #Blender'''),
 ('朋友圈','课间',
'''把每天赶课的 UCL 做成了 3D。这回不用赶时间，可以在主楼前等雨停，看完一整排书架，再去剧场找乐池里的那台键盘。

4 分 48 秒，最后一段记得开声音。'''),
 ('B 站','我在 Blender 里重建了 UCL，给自己放了 4 分 48 秒的课间',
'''从 Bloomsbury 的屋顶到 Stratford 的河边，再回到剧场的第一排。

84 个镜头里，有最容易认出来的柱廊和穹顶，也有地图不会标出来的小东西。一块蓝色书架牌，一双绿色手套，乐池里一份摊开的谱子。

建筑在 Blender 里搭建。画面从可漫游的三维场景逐帧渲染，配乐《Concertino》按 12 章写成。戴上耳机能听到高尔街的车流、开门和脚步。

00:00　Ramsay Hall、十字楼和高尔街
00:24　主庭院与柱廊
00:48　穹顶之下，走进主图书馆
01:12　物理与数学
01:36　边沁厅、食堂、花园厅和日本花园
02:00　从南门到 Darwin B40
02:24　皮特里博物馆、科学图书馆和工坊
02:48　戈登广场、考古和 IOE
03:12　学生中心与 Bartlett
03:36　UCL East
04:00　The Huntley、Phineas 和剧场
04:24　乐池、舞台与回程

个人三维作品，部分室内布局、陈设与光线基于公开资料推演。跨校区的行程经过剪辑。'''),
 ('English','Between Lectures · UCL',
'''When was the last time you looked up on the way to the library?

I rebuilt a little of my London in Blender and took the long way to class. There are two domes in the Quad after rain. One above the steps, one under your feet.

From the blue gates at Ramsay Hall to the water at UCL East, then back to Bloomsbury for my favourite view. Look just beyond the front row of red seats. There’s a keyboard waiting in the orchestra pit.

4:48 · 84 shots · Original music, Concertino
An independent 3D interpretation of UCL. Some interiors are reconstructed from partial references.

Which turn did you recognise first?

#UCL #Bloomsbury #UCLEast #London #Blender #ArchViz'''),
 ('短标题','你能在第几秒认出 UCL？',
'''雨后的主庭院，主图书馆的挂钟，还有第一排座椅前面的乐池。在 Blender 里，重走一次去上课的路。'''),
 ('素材署名','Image and sound credits',
'''Independent 3D reconstruction. Not an official UCL film.
Map data © OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright
© Environment Agency. Contains OS data © Crown copyright and database right.
People adapted, rigged and animated from Digital Reality Lab, HSRD-100. https://huggingface.co/datasets/digitalrealitylab/HSRD-100
CC BY 4.0. https://creativecommons.org/licenses/by/4.0/
Marshgate globe study after Gaia by Luke Jerram. Earth imagery by Reto Stöckli (NASA/GSFC), NASA Earth Observatory and NASA Scientific Visualization Studio. Cloud composite by NOAA CPC and NASA SVS. https://svs.gsfc.nasa.gov/2915/  https://svs.gsfc.nasa.gov/4439/
Textures and lighting from Poly Haven, CC0. Instrument samples from Versilian Studios, VSCO 2 CE, CC0. Field recordings by Joseph Sardin, BigSoundBank, CC0. Original scores Concertino and Intermezzo, created for Between Lectures.''')]
guide='''课间   /   BETWEEN LECTURES

先看 UCL Between Lectures.mp4，横屏 1920 × 1080。成片自带双语地名、环境声与配乐。播放器支持时，可在章节菜单选看任意一章。
横版母片 Between Lectures 4K.mp4、竖版母片 Between Lectures Tall 4K.mp4 请在电脑工程的 video 目录打开。为方便传输，这个压缩包只放入两个 1080p 版本。影片都是 24 帧每秒。横屏长片保留 16∶9 画面，可以上传 B 站、YouTube 或横屏视频平台。
将开头和结尾的音乐余韵保留下来。发片时保留视频原声，避免再叠平台配乐。素材署名可放在简介或置顶评论。

封面   /   WIDE · 16∶9       Between Lectures.jpg
竖封   /   FEED · 3∶4        Between Lectures Feed.jpg
长图   /   CONTACT SHEET     Twelve Chapters.jpg
音乐   /   ORIGINAL MUSIC    Concertino.m4a
剪辑   /   EDIT LIST          Shots.csv

片内已有设计好的地名。仅在需要完整地名列表或无障碍文本时外挂 UCL.srt。也可选 Locations.srt 或沿途地点.srt，三份文件对应同一时间线。它们只含地点，没有旁白。
手机竖屏

选 UCL Between Lectures Tall.mp4。9∶16，1080 × 1920，96 秒。独立编排的 40 个三维镜头从雨后主庭院走到东校区，再回剧场。使用 Between Lectures Tall.jpg 作封面，「发布文案.txt」里选「96 秒竖版」。配乐 Intermezzo 已混在原声里，附带 M4A 可单独听。
竖片先用独立的竖屏摄影机逐帧渲染 2160 × 3840，再导出手机版本。两个版本均内嵌八段章节信息和立体声。
另有沿南门一线拍摄的 15、48 秒竖版和 96 秒横版，放在 video/Share。
'''
def write(check=False):
 T.mkdir(exist_ok=True)
 data={'发布文案.txt':'\n\n\n'.join('【'+k+'】\n'+h+'\n\n'+body for k,h,body in posts)+'\n',
       '发布说明.txt':guide,'posts.js':'window.LECTURE_POSTS='+json.dumps(posts,ensure_ascii=False,indent=1)+';\n'}
 for k,text in data.items():
  out=T/k
  if not check:out.write_text(text,encoding='utf-8')
  assert out.read_text(encoding='utf-8')==text
if __name__=='__main__':write('--check'in sys.argv)
