"""A second house setting. Independent, editable and fully packed."""
from edition17 import *
from forumjoinery16 import collection
from forestage17 import CX,CY,H as FLOOR,A
import forestage17 as change
import tub17
SRC=ROOT/'Circle Slips.blend';PRE=H/'Circle.json';SURVIVE='3202 '
SHORT='Panel';OUT=ROOT/'House Lights.blend';REPORT=H/'Panel.json'
SOURCE=D/'tests/HouseReview17'
REF=SOURCE/'Flown.json'
CODE=['forestage17','tub17','panel17','forumjoinery16','gallery17','chairs17','seating16','masonry16']
INPUTS=[REF,SOURCE/'Landing.json',SOURCE/'CircleCamera.json',SOURCE/'forumfit17.py',D/'fronts/theatre16_arc.json',
  D/'architecture/pit_shell.py',D/'architecture/westend_house.py']
VENUE='https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf'
def views():
 data=read(REF);photo=data['photo']['url'];p=read(PRE)['cameras']
 def match(n,title,ev):
  d=p[str(n)]['camera'];return measured(title,d,ev,'Circle Slips / '+str(n))
 return {
 3301:measured('The interval',data,.31,photo),
 3302:match(3202,'Row E as in the concert',.31),
 3303:match(3209,'Rows A and B',.498),
 3304:axis('The conversation',(3840,2160),1.627,(.123,70.198,4.192),(-2.43,76.172,3.851),52.437,.015,.034),
 3305:axis('From the platform',(3840,1904),.353,(-1.829,75.998,4.442),(-2.406,66.073,5.633),20.534,.002,.007),
 3306:axis('First two rows',(3840,2560),.407,(-8.317,72.572,4.142),(-4.314,70.12,2.793),30.5,.014,.002)}
def construct(s):
 m=change.finishes();c=collection(s.collection,change.SC)
 k=change.change(s);bay=change.apron(c,m);r=change.seating(s,c,m)
 data=read(REF)
 furniture=collection(c,'205   /   A pair of chairs')
 seats=tub17.fit(furniture,m,data)
 screen=tub17.flown(furniture,m,data)
 tub17.monitors(furniture,m)
 ceiling=tub17.roof(furniture,m)
 lights=tub17.lightplot(s,k)
 s.view_layers[0].update()
 return dict(lift=k,lip=bay,stalls=r,chairs=seats,screen=screen,lighting=lights,overhead=ceiling,
     geometry=sha(REF),aperture=[9.13,7.235],units='metres')
def measure(s,record):
 floor=change.floor(s);stand=tub17.audit(s,record)
 table=views();control=read(PRE)['cameras']
 for j,k in [(3302,'3202'),(3303,'3209')]:
  a=table[j];b=control[k]['camera']
  for name in ['size','eye','basis','lens','shift']:assert a[name]==b[name],(name,a[name],b[name])
 assert not any(o.get('Seat')=='Stalls C8'for o in s.objects)
 return dict(support=floor,stage=stand,ceiling=tub17.rays(s),photograph=read(REF)['camera_fit'],same_views=[[3202,3302],[3209,3303]])
def notes():
 rec=read(REF)
 return """HOUSE LIGHTS     /     BLOOMSBURY THEATRE

楼座末端摆着一把写有 E 的座椅。视线越过弯曲的扶手，掠过池座，落在台上的
两把橙椅和投影幕上。场景菜单里有六个角度。默认用一半尺寸试渲，完整图请用
100％。工程只保留本次布置。要看乐池，请打开同目录下的 Circle Slips.blend。

3301    以剧院照片导览第八页为参考，重新估计最近的 E 排椅与幕布边缘
3302    与音乐会版 3202 使用同一相机
3303    与音乐会版 3209 使用同一相机。比较第二段升降台和前两排
3304    两把扶手椅，三脚圆桌，后投蓝幕
3305    从谈话席看楼座
3306    从台口一端看 A 和 B 排

The apron remains at stage level. The second deck is at audience level.
The A/B seating plot follows the symbols in the Visual Story, including
22 seats in A and 26 in B. 545 is an interpreted full seating state,
not a capacity for a particular performance. No working lift or rigging
instructions are implied. The earlier concert study retains the open pit.

References in metres and pixels
The proscenium, lift depths and maximum viewing surface follow the venue
specification. The crop, furnishings, seam layout, lights, level stops and
actual spacing are estimates. The far D-row outlines in the foreground
do not line up with the photograph. Do not use as a measured section.

"""+'\n'.join([rec['photo']['url'],VENUE+'#page=7',VENUE+'#page=9',
 'https://www.bloomsburytheatre.com/sites/default/files/2026-05/Our%20Seats.pdf#page=1',
 '20_London/tests/HouseReview17/Flown.json','20_London/logs/Halls16/Panel.json',''])
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key,n in [('width',614),('spp',4),('threads',1),('bounce',4),('plate',None)]:p.add_argument('--'+key,type=int,default=n)
 for k in ['reopen','metal','survey','check']:p.add_argument('--'+k,action='store_true')
 p.add_argument('--trial',type=int,nargs='*');p.add_argument('--suffix',default='A')
 o=p.parse_args();assert o.suffix.isalnum()
 TEST.mkdir(parents=True,exist_ok=True)
 v=sys.modules[__name__]
 if o.trial!=None:trial(v,o)
 elif o.plate:print_plate(v,o)
 else:issue(v,o)
if __name__=='__main__':main()
