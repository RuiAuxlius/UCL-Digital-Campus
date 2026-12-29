"""Before the Curtain. Two film covers and a portable posting kit.
All pictures are frames from the actual 016 cameras. The full-sensor cover
uses the picture before the widescreen gate. The player uses the same crop
as the film. --proof is reserved for composition checks on the low-res scout.
"""
import os,sys,hashlib,math,argparse,tempfile,shutil,json,subprocess as sp
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
from PIL import Image
import overtones16 as R, overture16 as movie
from overtones16 import D,J,P,W,LOG,FF,PCM,FILM,PUB
from letterpress15 import Frame
from credits15 import CREDITS
T=PUB.parent
A=D/'acoustics/Halls'
BILL='Before the Curtain.jpg';POST='Overtones.jpg';NOTICE='开场前.txt';KIT='Before the Curtain.zip'
SHOT=8025;REPORT=LOG/'Book16.json'
NOTE="""开场前  /  Before the Curtain
UCL · 48 秒 · 2.39∶1

小红书

你在 Bloomsbury Theatre 的第一排看过乐池吗？

在 Student Centre 找座位，在 Jeremy Bentham Room 听讲座。到了晚上，又绕回 Gordon Street，推开剧院的门。

平时进场总顾着看票找座位。这次想在第一排多待一会儿，看看灯还亮着、观众还没到的样子。

最想给你看的是第 37 秒。镜头低过舞台边缘，能看见乐池里摊开的谱子、大提琴和那台键盘。

花了点时间，在 Blender 里重建了这三个地方。我也想知道，如果在这三间屋子里弹同一句钢琴，尾音会差多少。所以还用模型算了反射声，悄悄混进了配乐里。

《开场前》 · 原创配乐 Overtones
#UCL #伦敦大学学院 #BloomsburyTheatre #Blender #伦敦留学

朋友圈

有时坐在台下，最喜欢的反而是灯暗下来之前那几秒。
把 UCL 的三间屋子做成了一段小片子。48 秒，开声音看。

Instagram

Before the Curtain · UCL

A coffee cup on the steps. Light coming through the tall arches of the Jeremy Bentham Room. Then the red seats of the Bloomsbury Theatre, just before the house lights go down.

At 0:37 the camera slips below the stage. That little keyboard in the pit is the reason I wanted to make this shot.

Three rooms rebuilt in 3D. Original score, Overtones.
#UCL #Bloomsbury #Blender #ArchitecturalFilm

发布时请保留素材署名，可放在视频简介末尾

个人三维重建。陈设和部分室内尺度依据公开资料推估。声音反射由模型计算，未经现场测量。本片与 UCL 无官方隶属关系。
"""+CREDITS+'\n'
def cover():
 f=Frame(1920,1080)
 tint='160F15';gold='F9D4A0';chalk='FFF7E8'
 f.block(-210,-208,1460,848,tint,77,186)
 f.rule(115,137,79,gold)
 f.print('UCL    /    BLOOMSBURY',226,137,35,gold,'caption',6,4)
 f.print(r'Before the {\i1}Curtain',103,274,155,chalk,align=4,fx=r'\blur.31\shad1.6')
 f.print('开场前',118,419,68,chalk,'zh',13,4,fx=r'\shad1.4')
 return f
def visuals(edit,folder,proof=False,layout=False,shot=SHOT):
 r=next(r for r in edit['items']if r['shot']==shot);section=r['section']
 tick=round((r['end']-1)*.5)
 path=W/('scout'if proof else'compare3840')
 img=path/f"{'LondonCamera'if proof else'London'}-{shot}-{tick+1:03d}.png"
 if layout:
  assert proof
  img=D/'tests/Venues16C'/f"016-{r['rule'][0]}-0.png"
 else:
  rec=J.load(path/'frames.json')[str(shot)]
  assert rec['optical']['lens']==r and rec['images'][img.name]==J.sha(img)
 w=960 if proof else 3840
 with Image.open(img)as im:assert im.size==(w,w*9//16);im.verify()
 folder.mkdir(exist_ok=True,parents=True)
 gate=movie.rawgate(r,section,w);look=movie.appearance(R,section)
 if section==2:
  ix=2*sum(int((r['first']-1)%576+tick>=n)for n in [162,234,306,450])
  look=[a.split(':enable=')[0]for a in look[ix:ix+2]]
 f=cover();(folder/'head.ass').write_text('\n'.join(f.lines)+'\n','utf-8')
 frames={}
 for tagged,name in [(True,BILL),(False,POST)]:
  extra=[]if tagged else [gate]
  filters=extra+[movie.base(),*look]
  if tagged:filters.append('ass=head.ass')
  filters+=['scale=out_range=full:out_color_matrix=bt601','format=yuvj444p']
  dst=folder/name
  sp.run([FF,'-nostdin','-v','error','-y','-threads','1','-framerate','24','-i',img,'-filter_threads','1',
   '-vf',','.join(filters),'-frames:v','1','-threads','1','-q:v','1',dst],check=True,cwd=folder)
  with Image.open(dst)as im:
   assert im.size==(w,w*9//16 if tagged else w*1608//3840);im.verify()
  frames[name]=J.sha(dst)
 return dict(shot=shot,frame=r['first']+tick,render=J.sha(img),images=frames)
def put(data,dst,checking):
 if not checking:data.replace(dst)
 else:assert J.sha(data)==J.sha(dst)
def publish(edit,checking):
 printbook=J.load(LOG/'Print16.json');release=J.load(LOG/'Post16.json')
 assert printbook['sha256']==release['negative']==J.sha(FILM)
 assert release['edit']==printbook['edit']==J.sha(LOG/'Cameras.json') and J.sha(PUB)==release['sha256']
 score=J.load(PCM.with_suffix('.print.json'));wet=J.load(LOG/'Mix16.json')
 ears=J.load(LOG/'Ears16.json')
 assert score['edit']==release['edit']and score['preview']==J.sha(PCM.with_suffix('.m4a'))
 assert wet['source']['score']==score['sha256'] and wet['sha256']==printbook['audio']==release['audio']
 assert ears['field']==wet['source']['ir'] and len(ears['takes'])==7
 for item in ears['takes']:assert J.sha(A/item['file'])==item['sha256']
 with tempfile.TemporaryDirectory(dir=W)as tmp:
  folder=Path(tmp);art=visuals(edit,folder)
  (folder/NOTICE).write_text(NOTE,encoding='utf-8')
  for name in (NOTICE,BILL,POST):put(folder/name,T/name,checking)
  files=[PUB,T/BILL,T/NOTICE,PCM.with_suffix('.m4a')]
  contents={p.name:J.sha(p)for p in files}
  if not checking:
   with ZipFile(folder/KIT,'w',compression=ZIP_STORED)as z:
    for p in files:z.write(p,p.name)
   (folder/KIT).replace(T/KIT)
  with ZipFile(T/KIT)as z:
   assert list(contents)==z.namelist()
   for k,d in contents.items():
    with z.open(k)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==d
 starts={str(r['shot']):(r['first']-1)/24 for r in edit['items']if r['shot']in (8011,8017,8024)}
 assert list(starts.values())==[0.,15.75,30.75]
 book=dict(edit=release['edit'],release=J.sha(LOG/'Post16.json'),negative=J.sha(LOG/'Print16.json'),starts=starts,
     score=J.sha(PCM.with_suffix('.print.json')),ear=J.sha(LOG/'Ears16.json'),art=art,contents=contents,
     kit=KIT,sha256=J.sha(T/KIT),bytes=(T/KIT).stat().st_size)
 if not checking:J.save(REPORT,book)
 assert J.load(REPORT)==book
 print('Saved and checked',KIT,book['bytes'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ['--proof','--layout','--check']:p.add_argument(arg,action='store_true')
 p.add_argument('--shot',type=int,default=SHOT)
 options=p.parse_args();R.setup();edit=R.ready()
 if options.proof or options.layout:print(visuals(edit,W/('cover'+str(options.shot)),True,options.layout,options.shot))
 else:publish(edit,options.check)
