"""Bloomsbury Theatre, an editable view of the circle and stage from inside."""
from edition17 import *
from forumjoinery16 import collection
from refit16 import world
from mathutils.bvhtree import BVHTree
import riser17,seats16,stock16,promenade17,silk17,soundhouse17,chairs17,gallery17,seating16,portal17
from seating16 import CX,CY,U,E,at
SRC=ROOT/'Horseshoe.blend';PRE=H/'C8/Horseshoe.json'
SURVIVE='2807 ';SHORT='Circle';OUT=ROOT/'Circle Slips.blend'
REPORT=H/'Circle.json'
CODE=['riser17','stock16','letterpress16','promenade17','silk17','soundhouse17','portal17','circle17','gallery17','chairs17','seating16','forumjoinery16','masonry16']
INPUTS=[H/'C8/Letterpress.json',H/'C8/Location3.json',D/'fronts/theatre16_arc.json',H/'C8/TheatreCamera.json',
 *(chairs17.C/(k+'.json')for k in ('Slips','Drops','Pivots','Portal','Sound','Light','CircleCamera','Landing'))]
def views():
 q=chairs17.spec('CircleCamera');link=q['sources'][1]['url'];ref=q['sources'][2]['url']
 m=seats16.pose({2807:read(H/'C8/TheatreCamera.json')},8,17,read(H/'C8/Location3.json')['prop']['centre'])
 return {
 3201:measured('From the circle',q['architecture'],.346,link),
 3202:measured('End of row E',chairs17.spec('Landing'),.353,link),
 3203:measured('Across the stalls',read(H/'C8/TheatreCamera.json'),.426,ref),
 3204:axis('Orchestra pit',(3840,2160),.449,(*at(-6.41,-7.348),8.23),(*at(-.319,-3.652),2.154),29.42,.026,.041),
 3205:axis('House lights',(3840,1608),.382,(*at(.024,-15.238),10.283),(*at(.01,-1.158),5.617),24.98,.0,-.034),
 3206:axis('Looking up',(3840,2560),.36,(*at(3.285,.614),4.012),(*at(-1.131,-9.388),6.523),24.94,-.053,-.041),
 3207:axis('Counterfoil',(3840,2560),-1.31,m['eye'],None,m['lens'],*m['shift'],'C8 at frame 17',m['basis']),
 3208:axis('From the strings',(3840,2160),-.146,(*at(1.724,-3.228),2.597),(*at(-3.743,-2.052),2.017),24.393,.058,-.095),
 3209:axis('Both lifts',(3840,2040),.079,(*at(.013,-9.206),9.223),(*at(.012,-2.638),2.373),20.794,-.001,.016),
 3210:axis('The conductor',(2688,3840),-.439,(*at(-.189,-4.979),2.848),(*at(.005,-4.339),2.355),29.61,-.016,.189)
 }
def construct(s):
 c=collection(s.collection,gallery17.ROOT)
 m={t.name.split('bt16')[-1]:t for t in bpy.data.materials if t.name.startswith('Theatre 16 •')and'bt16'in t.name}
 a=gallery17.build(s,c,m)
 a['rests']=riser17.proof();a['upper']=riser17.stairs(c,m);a['repositioned']=riser17.patch(s)
 b=chairs17.place(s,c,m)
 g=portal17.build(s,collection(s.collection,portal17.S),m)
 snd=soundhouse17.build(s,collection(s.collection,soundhouse17.TITLE),m)
 pro=promenade17.build(s,c,m)
 lit=silk17.build(s,c,m)
 s.view_layers[0].update()
 card=stock16.place(s,3)
 return dict(ticket=card,gallery=a,seats=b,portal=g,sound=snd,light=lit,aisles=pro)
def measure(s,record):
 return dict(support=chairs17.audit(s),pivots=chairs17.sweep(s),rig=chairs17.rig(s),paths=promenade17.audit(s,record['gallery']),jamb=portal17.audit(s),sound=soundhouse17.audit(s,record['sound']))
def notes():
 photography=chairs17.spec('CircleCamera')['sources']
 sound=chairs17.spec('Sound')
 return """CIRCLE SLIPS     /     BLOOMSBURY THEATRE
GORDON STREET     •     UNIVERSITY COLLEGE LONDON

在上方场景菜单切换十个镜头，数字键盘 0 进出相机视角。默认按 50% 试拍，
长边 3840 像素的成图请用 100%。场景共用建筑和座椅，各自保留构图及曝光。
这是独立的剧院研究工程。修改不会传回校园母版或已经拍摄的电影。

3201   在楼座后方观察远侧包厢、弧形栏杆与台口
3202   站在 E 排尽头，最近的座位前有通往楼座的踏步
3203   横穿池座的视线，与 Horseshoe 的 2807 使用同一机位
3204   从左上方俯看乐池
3205   两段乐池上方的舞台
3206   站在舞台上看观众席
3207   C 排第八座的音乐会票，与《一张票》第八镜第 17 帧相同
3208   弦乐手的视角
3209   同一画面内的两段升降台、指挥台和乐器
3210   指挥台上的总谱

座席保持乐池完全敞开的音乐会布置。前两排 A、B 收起。池座余 341 席，
楼座主区 132 席，另有 24 席沿两侧分布。演出、乐票和乐池里的摆设均为虚构。
搜索 Pivot   /   可选中侧座的 24 个控制器。R、Z 后输入角度即可连同号码转动，
圆脚保持原位。模型只允许相对初始方向各转 4 度。现场可转的角度未测。
201   看九级侧阶、黄铜扶手、三条楼梯和分段护墙
202   看斜切木饰面、前沿和台口转角
203   看扬声器阵列与补声箱

Geometry and staging
The public plan supplies the arcs, stair ends and level marks. The diagonal
view was fitted to the venue guide with a second view from the stalls.
Risers on the slips, seat pitch, soffits and lighting are estimates. The
nominal seat sizes informed the cushions within the available width.
The orchestra is set for a concert with both lifts lowered. The page 8
photo has a different stage setting. Loudspeaker quantities and sizes
follow the technical specification and catalogue. Mountings and aiming
are a visual interpretation. No rigging or acoustic conclusions follow.

References and local trail
""" + '\n'.join([photography[4]['url']+'#page=5' if '#' not in photography[4]['url']else photography[4]['url'],
   photography[1]['url'],photography[2]['url'],chairs17.PAPER,sound['source'],
   *[i['source']for i in sound['catalogue']if i['count']],
   '20_London/tests/HouseReview17/README.md',
   '20_London/logs/Halls16/Circle.json',''])

