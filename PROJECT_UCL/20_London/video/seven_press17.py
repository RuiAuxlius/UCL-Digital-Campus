"""Posters, exact-time audio-visual cue sheets, covers and share copies.
The negative is published without embedded location labels. Either mono-
lingual set or the bilingual VTT can be selected independently.
"""
from seven_light17 import *
from zipfile import ZipFile,ZIP_STORED,ZipInfo
from c8press16 import typein,font,jpeg,write
from PIL import ImageChops
import re
PROOF=TEST/'Release';PRESS=L/'Posters.json';KIT=SHOW/'七点半.zip'
MARKET='''七点半   /   Half Past Seven
UCL   ·   2 分 24 秒   ·   原创配乐 Evening Bell

小红书

把 UCL 放进 Blender，给自己留了张七点半的票

伦敦刚下过雨。走进主庭院，地砖里还映着一排柱子。
我想沿着下课的路，再多走一会儿。从 Donaldson 阅览室的长桌，到数学系的楼梯，再去 Malet Place 看看那双绿色的手。

留意 1 分 44 秒。Student Centre 的木台阶上有一张票。
下一次看见它是在 Jeremy Bentham Room。再过一会儿，它就躺在 Bloomsbury Theatre 的红椅子上了。

C 排 8 座，今晚七点半。你会带谁来坐旁边？

独立三维重建，演出和戏票都是为短片设计的。戴上耳机，票每出现一次，乐曲里都会响起同一个音。
#UCL #伦敦留学 #Blender #建筑可视化 #校园日常

朋友圈

我把 UCL 的屋顶、走廊和一场还没开演的音乐会，装进了两分多钟。
七点半，Bloomsbury Theatre 见。记得带上那张木台阶上的票。

B 站

我在 Blender 里重建了 UCL，还悄悄放进去一张戏票

雨后的主庭院先出场。穿过回廊和图书馆，拐进南院，再到 UCL East 的河边。最后回到戈登街，找一张 C 排 8 座的票。
66 个运动镜头，3,456 帧。校园大景由 Blender 模型通过 Metal 离线渲染，学生中心、边沁厅、剧院和票根等八个镜头用 Cycles 逐帧算光。配乐《Evening Bell》从第一小节就为画面写好。

00:00   高尔街的雨，威尔金斯楼，十字楼，Ramsay Hall
00:24   穹顶、Donaldson、物理和数学
00:48   从 South Gate 到 Institute of Making
01:12   Gordon Square、IOE、UCL East 和 Bartlett
01:36   Student Centre 木阶上的票
02:00   The Huntley、Phineas 和 Bloomsbury Theatre
02:13   乐池里的指挥谱
02:19   回到穹顶

Instagram

A seat for half past seven.

There’s a ticket on the oak steps at the Student Centre. Listen for a high A. You’ll hear it again by the window in the Jeremy Bentham Room, and once more on a red seat at the Bloomsbury Theatre.

Half Past Seven is my 3D walk through UCL, from a wet morning on the Quad to the first notes of an imaginary concert. 66 moving shots. 144 seconds. Original music by Project UCL.

#UCL #Blender #Bloomsbury #ArchViz #London

发布说明

横版视频「七点半.mp4」已混入音乐和环境声。笔记封面用「七点半.jpg」，横向封面用「七点半横版.jpg」，全屏竖向封面用「七点半竖屏.jpg」。后者是竖版海报。影片按宽银幕构图。地点字幕任选其一，需要双语用 Locations.srt。单独的音乐文件供试听，发布时无需重复混入。

请在简介或置顶评论保留以下署名。独立三维作品，学校及场馆均未为本片背书。建筑、人物与空间布局为根据公开资料所作的近似重建。演出情节与座票均为虚构。影片以蒙太奇连接不同地点，场景切换不代表可直接通行。

'''+NOTE+'\n'
def mark(n,web=False):
 ms=round(n*1000/24);a,b=divmod(ms,60000);c,d=divmod(b,1000)
 return f'00:{a:02d}:{c:02d}'+('.'if web else',')+f'{d:03d}'
def captions(seq,lang='both',web=False):
 a=location_list(seq);z='WEBVTT\n\n'if web else''
 prev=-1
 for i,(f,b,t)in enumerate(a):
  en,zh=t.split('|')
  st=f-1+2;end=min(b-2,st+98)
  assert st>prev and end-st>=22 and end<=LENGTH
  if lang=='both':content=zh+'\n'+en
  else:content=en if lang=='en'else zh
  z+=str(i+1)+'\n'+mark(st,web)+' --> '+mark(end,web)+'\n'+content+'\n\n'
  prev=end
 assert len(a)==49
 return z.encode('utf-8'if web else'utf-8-sig')
def tc(frame):return f'00:{(frame//1440):02d}:{frame//24%60:02d}:{frame%24:02d}'
def list_of_shots(seq):
 s=io.StringIO();writer=csv.writer(s)
 writer.writerow(['Order','From 24p','Until exclusive','Length','Section','Location','中文','Camera',
  'Renderer','Source','In frame (1+)','Out frame inclusive','Grade'])
 for r in seq:
  writer.writerow([r['number'],tc(r['begin']-1),tc(r['end']),r['n'],r['section'],*r['place'].split('|'),
    r['shot'],r['engine'],r['source'],r['start'],r['stop'],recipe(r)])
 return s.getvalue().encode('utf-8-sig')
def daybook(seq):
 # Edit against the clean master. Image is cut at every actual camera.
 # Audio stays continuous on a separate pair.
 notes=['TITLE: HALF PAST SEVEN   /   MASTER RECONFORM','FCM: NON-DROP FRAME','']
 for i,r in enumerate(seq,1):
  a=tc(r['begin']-1);b=tc(r['end'])
  notes.extend([f'{i:03d}  CAMPUS   V     C        {a} {b} {a} {b}',
    '* FROM CLIP NAME: Half Past Seven.mp4','* CAMERA '+str(r['shot'])+'   /   '+r['place'].split('|')[0],''])
 notes.extend([f'{len(seq)+1:03d}  CAMPUS   AA    C        {tc(0)} {tc(LENGTH)} {tc(0)} {tc(LENGTH)}',
    '* FROM CLIP NAME: Half Past Seven.mp4',''])
 return '\r\n'.join(notes).encode('ascii')
def art(j,k,test):
 if test:
  if j>10:
   p=next((A.W/'compare3840').glob(f'London-{j}-*.png'))
   r=next(x for x in edit()if x['shot']==j)
   out=TEST/f'Plate-{j}.png';still(p,r,0,k,out)
  else:out=contact(next(x for x in edit() if x['shot']==j))
  with Image.open(out)as im:return im.convert('RGB')
 else:
  r=next(x for x in read_gate()if x['shot']==j);assert k<=r['n']
  n=r['begin']-2+k
  raw=sp.check_output([*BEG,'-ss',f'{n/24:.9f}','-threads','2','-i',MASTER,
    '-vf',TO_RGB,'-filter_threads','1','-frames:v','1','-f','rawvideo','-'])
  assert len(raw)==W*H*3
  return Image.frombytes('RGB',(W,H),raw)

PAPER='#F9ECD3';GOLD='#F8BA75';BLUE='#152B31';RED='#9E3334'
def printcode(q,x,y,w,h,big=False):
 d=ImageDraw.Draw(q);b=q.width
 d.rectangle((x,y,x+w-1,y+h-1),fill=RED)
 c=x+w//2
 def ink(t,u,z,face='sans',col=PAPER):
  return typein(q,(c,y+round(h*u)),t,round(h*z),face,col,'mm',w*.87)
 ink('B L O O M S B U R Y',.117,.047)
 d.line((x+int(w*.139),y+round(h*.202),x+int(w*.861),y+round(h*.202)),PAPER,2)
 ink('C',.378,.269,'roman')
 d.ellipse((c-6,y+h//2-6,c+6,y+h//2+6),GOLD)
 ink('08',.642,.252,'book')
 d.line((x+int(w*.139),y+round(h*.813),x+int(w*.861),y+round(h*.813)),PAPER,2)
 ink('S T A L L S',.907,.053)
 r=max(4,round(h*.011))
 for v in np.linspace(.034,.966,23):
  k=y+round(h*v)
  d.ellipse((x-r,k-r,x+r,k+r),BLUE)
 for k in [y,y+h-1]:
  d.ellipse((x-r*2,k-r*2,x+r*2,k+r*2),BLUE)
def header(q,y,w,h):
 d=ImageDraw.Draw(q);d.rectangle((0,y,w-1,y+h-1),fill=PAPER)
 code=round(.223*w);x=round(.046*w);z=w-code-x
 def put(a,v,t,s,f,c,a1='ls',maxi=None):
  return typein(q,(a,y+round(v*h)),t,round(s*w),f,c,a1,maxi or z-x)
 put(x,.132,'UCL    /    LONDON',.027,'sans',BLUE)
 put(z,.132,'19.30',.029,'sans',RED,'rs')
 d.line((x,y+round(h*.192),z,y+round(h*.192)),BLUE,width=2)
 put(x-4,.575,'Half Past',.095,'ital',BLUE,maxi=(z-x)*.546)
 t=font('ital',round(.095*w)).getlength('Half Past')
 sec=round(x+min((z-x)*.55,t)+.014*w)
 put(sec,.578,'Seven',.101,'book',BLUE,maxi=z-sec)
 d.line((x,y+round(.729*h),z,y+round(.729*h)),BLUE,width=2)
 put(x,.917,'七 点 半',.052,'zh',RED)
 put(z,.901,'A FILM IN SIX MOVEMENTS     /     02·24',.0174,'sans',BLUE,'rs',w*.431)
 printcode(q,w-code,y,code,h)
def panel(q,p,box,cent=(.5,.5)):
 x,y,w,h=box
 assert max(w/p.width,h/p.height)<1.001,(box,p.size)
 q.paste(ImageOps.fit(p,(w,h),Image.Resampling.LANCZOS,centering=cent),(x,y))
def posters(images):
 # Landscape. Image strip and paper beneath. The title is set to remain
 # legible without the text of the surrounding post.
 wide=Image.new('RGB',(1920,1080),BLUE)
 panel(wide,images[6021],(0,0,1920,641),(.5,.175))
 header(wide,644,1920,436)
 result=[wide]
 for tall in [False,True]:
  w,h=(1080,1920)if tall else(1500,2000)
  p=Image.new('RGB',(w,h),BLUE)
  a=790 if tall else 829;b=397 if tall else 479;c=h-a-b-10
  panel(p,images[6127],(0,0,w,a),(.5,.22))
  header(p,a+5,w,b)
  panel(p,images[6124],(0,h-c,w,c),(.54,.53))
  result.append(p)
 return result
def contacts(post):
 b=Image.new('RGB',(1352,733),BLUE)
 for j,field in enumerate(post):
  pix=field.copy()
  if not j:pix.thumbnail((548,731),Image.Resampling.LANCZOS);x=0
  else:
   pix.thumbnail((451 if j==1 else 341,731),Image.Resampling.LANCZOS);x=555 if j==1 else 1011
  b.paste(pix,(x,(733-pix.height)//2))
 b.save(TEST/'Covers.jpg',quality=93,subsampling=0)
def preview():
 a={i:art(i,36,True)for i in [6021,6124,6127]}
 p=posters(a);contacts(p)
 return a,p

def texts(seq):
 return {'七点半文案.txt':MARKET.encode('utf8'),
  '七点半.srt':captions(seq,'zh'),'Campus.srt':captions(seq,'en'),
  'Locations.srt':captions(seq),'Locations.vtt':captions(seq,web=True),
  '66 Shots.csv':list_of_shots(seq),'Half Past Seven.edl':daybook(seq)}
def verify_file(p):
 n=p.name
 if p.suffix=='.jpg':
  ref={'七点半.jpg':(1500,2000),'七点半横版.jpg':(1920,1080),'七点半竖屏.jpg':(1080,1920)}
  with Image.open(p)as m:
   assert m.size==ref[n] and m.mode=='RGB'
   m.load()
 if p.suffix in ('.srt','.vtt'):
  blob=p.read_text(encoding='utf-8-sig')
  assert blob.count(' --> ')==49
  times=re.findall(r'00:(\d\d):(\d\d)[.,](\d\d\d)',blob)
  t=[(int(a)*60+int(b))*1000+int(c)for a,b,c in times]
  assert len(t)==98 and 0<=t[0]<t[-1]<144000 and min(np.diff(t))>0
 if p.suffix=='.csv':
  with p.open(encoding='utf-8-sig')as f:c=list(csv.reader(f))
  assert len(c)==67 and c[1][1]=='00:00:00:00'and c[-1][2]=='00:02:24:00'
  assert all(len(q)==13 for q in c)
def pack(files,check):
 data={p.name:sha(p)for p in files}
 assert len(data)==len(files)
 new=KIT.with_name('Print.pending.zip')
 if not check:
  with ZipFile(new,'w',compression=ZIP_STORED)as dest:
   for p in files:
    item=ZipInfo(p.name,(2026,12,18,15,30,0))
    item.external_attr=0o100644<<16
    with p.open('rb')as s,dest.open(item,'w')as t:
     for q in iter(lambda:s.read(1<<20),b''):t.write(q)
 with ZipFile(KIT if check else new)as z:
  assert z.testzip()==None and z.namelist()==list(data)
  for n,h in data.items():
   with z.open(n)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
 if not check:new.replace(KIT)
 return dict(sha256=sha(KIT),bytes=KIT.stat().st_size,items=data)
def release(proof=False,check=False):
 seq=read_gate()
 binding(seq,True)
 loc=PROOF if proof else SHOW
 loc.mkdir(exist_ok=True,parents=True)
 if not proof:
  film=read(L/'Picture.json')
  assert [sha(f)for f in (MASTER,POST)]==[a['sha256']for a in film['print']]
  assert film['code']['grade']==sha(L/'Grade.json')
  track=SONG.with_suffix('.m4a')
  assert sha(track)==read(SONG.with_suffix('.print.json'))['audio']
  data={6021:54,6124:29,6127:42}
  a={j:art(j,n,False)for j,n in data.items()};p=posters(a);contacts(p)
 else:a,p=preview()
 output={n:jpeg(p[i])for i,n in enumerate(('七点半横版.jpg','七点半.jpg','七点半竖屏.jpg'))}
 output.update(texts(seq))
 files=[]
 for key,b in output.items():
  file=loc/key;write(file,b,check);verify_file(file);files.append(file)
 print('Inspected',len(files),'print and text files',flush=True)
 if proof:return
 bundle=pack([POST,*files,track],check)
 bundle.update(script=sha(Path(__file__)),fonts=sha(D/'video/c8press16.py'),source=sha(L/'Picture.json'),
     images={str(i):dict(index=data[i],rgb=hashlib.sha256(im.tobytes()).hexdigest())for i,im in a.items()})
 dump(PRESS,bundle,check)
 print('Archive verified',KIT.name,KIT.stat().st_size,len(files)+2,flush=True)
if __name__=='__main__':release('--proof'in sys.argv,'--check'in sys.argv)
