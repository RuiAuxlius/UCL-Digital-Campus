"""Press card, score materials and publication copies for Doors Open."""
from interiors17 import *
from c8press16 import typein,font,jpeg,write
from c8film16 import TRACK
from zipfile import ZipFile,ZipInfo,ZIP_STORED
from PIL import Image,ImageOps,ImageDraw
import shutil
PDFILES=['门里.jpg','门里横版.jpg','门里竖屏.jpg','门里文案.txt','Doors Open.srt','Doors Open.vtt']
KIT=SHOW/'Doors Open.zip'
PRESS=camera.LOG/'Press.json'
TRIAL=D/'tests/Production16/Doors'
text="""一张票 · 门里　 /　Doors Open
24 秒　·　Blender Cycles　·　原创配乐 Counterfoil

小红书

在 UCL，C 排什么时候成了第一排？

下午，Student Centre 的大台阶上。
两个人从楼上走下来。旁边有人在用电脑，木阶上摊着一张票。

它去了一趟 Jeremy Bentham Room，最后停在 Bloomsbury Theatre 一把红椅子上。
今晚乐池打开，前两排收走。C 排 8 座，正好是第一排。

演出是虚构的。楼梯上的两个人、票根的 25 个小孔，还有指挥台前的总谱，都可以在 Blender 里找到。

#UCL #伦敦留学 #Blender #建筑可视化 #三维动画

朋友圈

今晚，七点半。
从 Student Centre 的木台阶，一路走到 Bloomsbury Theatre 的红椅子。
给一个没发生过的夜晚，留一张 C 排 8 座的票。

B 站

我在 Blender 里重建了 UCL，给自己留了一张第一排的票

从 Student Centre 的大阶梯走下来，经过讲堂里刚坐下的几个听众，再从楼座往下看。舞台上只有一架三角钢琴，台口却藏着一整个乐池。最后一镜，去找 C 排 8 座。
八个移动镜头，576 帧。三处室内各有一套独立的场景，票根、窗框和座椅的细节都可以拆开看。
音乐《Counterfoil》。钢琴弹过四拍，镜头换一次景。

Instagram

How did row C end up at the front?

A ticket turns up on the oak steps at UCL, by a window in the Jeremy Bentham Room and, finally, on a red seat at the Bloomsbury Theatre. For tonight’s imaginary concert the pit is open. Rows A and B are gone. The best seat in the house might just be C8.

Doors Open. A 24-second Blender short with an original score, Counterfoil.

#UCL #BloomsburyTheatre #Blender #London

使用说明

「一张票 · 门里.mp4」为宽银幕分享版。横向视频用「门里横版.jpg」作 16∶9 封面，笔记封面用「门里.jpg」，短视频竖向封面用「门里竖屏.jpg」。地点字幕可单独导入。音频已经混入视频。剪辑版保存在工程内的 video/Doors Open.mp4。
三个新镜头采用了单独精修的场景。学生中心的木阶和戏票在特写与远景中的位置有细微差异。影片由多处素材剪接，无需把故事顺序当作实际通行路线。

请在简介或置顶评论保留以下署名。独立三维创作，未获学校或场馆背书。乐票、演出和人物情节均为虚构。人物模型由开放数据集改编。建筑依据公开资料和照片估算。

"""+ACK+'\n'
subtitles=['戈登街　·　Gordon Street','学生中心　·　Student Centre','木阶上的票　·　The invitation',
           '边沁厅　·　Jeremy Bentham Room','窗边　·　By the window','售票窗　·　Box office',
           '布卢姆斯伯里剧院乐池　·　Orchestra pit','池座 C 排 8 座　·　Stalls C8']
def captions(web=False):
 s='WEBVTT\n\n'if web else''
 for i,a in enumerate(subtitles):
  x=i*3
  pos=f'00:00:{x:02d},125 --> 00:00:{x+2:02d},875'
  if web:pos=pos.replace(',','.')
  s+=f'{i+1}\n'+pos+'\n'+a+'\n\n'
 return s.encode('utf-8'if web else'utf-8-sig')
MOSS='#17312D';INK='#1A2F2E';RUST='#A03524';GLASS='#EBE2CD';CREAM='#F9F4E7'
def title(front,start,y,size,colour,limit):
 x=start
 t=typein(front,(x,y),'Doors',size,'ital',colour,'ls',limit*.504)
 return typein(front,(t[2]+int(size*.169),y),'Open',size,'book',colour,'ls',limit-(t[2]-x)-int(size*.169))
def still(roll,n,proof):
 if proof:
  file=STUDIO/('TestD'if roll==2 else'TestE')/f'0{roll}/F{n:03d}.png'
 else:file=take.paths(roll,n)[0]
 tag=read(file.with_suffix('.json'))
 assert tag['sha256']==sha(file)
 im=Image.open(file).convert('RGB')
 if not proof:assert im.size==SIZES[0] and tag['state']['depth']==16
 return im
def fill(field,image,x,y,w,h,centre=(.5,.5)):
 if image.width>=1920:assert max(w/image.width,h/image.height)<=1.011
 plate=ImageOps.fit(image,(w,h),method=Image.Resampling.LANCZOS,centering=centre)
 field.paste(plate,(x,y))

def vertical(pictures,tall):
 w=1350 if not tall else 1080;h=1800 if not tall else 1920
 size=w,h
 out=Image.new('RGB',size,GLASS);p=ImageDraw.Draw(out)
 x=round(.055*w);r=w-x
 titles=307 if not tall else 388
 footer=132 if not tall else 313
 y0=titles
 third=(h-footer-y0)//3
 top=53 if not tall else 158
 p.line((x,top+26,r,top+26),width=2,fill=INK)
 typein(out,(x,top),'UCL      /      BLOOMSBURY',27 if not tall else 21,ink=INK)
 typein(out,(r,top),'C     08     /     19.30',27 if not tall else 21,ink=RUST,anchor='rs')
 title(out,x-12,y0-63,187 if not tall else 144,INK,w*.661)
 typein(out,(r,y0-82),'一张票',65 if not tall else 59,'zh',RUST,'rs')
 typein(out,(r,y0-28),'门   里',34,'zh',RUST,'rs')
 for j,img in enumerate(pictures.values()):
  left=y0+third*j
  fill(out,img,0,left,w,third-5,[(.5,.523),(.505,.52),(.52,.713)][j])
 # One uninterrupted strip of three real moving pictures, with generous
 # quiet head/foot on the tall phone cover to clear the controls.
 y1=y0+3*third
 typein(out,(x,y1+57),'A SEAT IN BLOOMSBURY',26,ink=INK)
 typein(out,(r,y1+57),'24 s    /    24 fps',27,ink=RUST,anchor='rs')
 if tall:
  p.line((x,y1+89,r,y1+89),fill=INK,width=1)
  typein(out,(x,y1+143),'Music by Project UCL',36,'book',INK)
  typein(out,(r,y1+143),'Counterfoil',38,'ital',RUST,'rs')
 else:
  typein(out,(x,y1+98),'Student Centre    /    Jeremy Bentham Room    /    Bloomsbury Theatre',36,'book',INK,limit=w-2*x)
 return out
def wide(pic):
 w,h=2048,1152
 out=Image.new('RGB',(w,h),MOSS);p=ImageDraw.Draw(out)
 fill(out,pic,0,0,2048,858)
 typein(out,(92,956),'U C L    /    BLOOMSBURY',31,ink=GLASS)
 title(out,86,1090,143,CREAM,1110)
 typein(out,(1954,1051),'一 张 票    ·    门 里',83,'zh',GLASS,'rs')
 return out
def bundle(folder,check):
 files=[*PDFILES,COVER.name,'Counterfoil.m4a','Counterfoil.wav','Counterfoil.mid']
 def src(name):return (D/'score'if name.startswith('Counterfoil.')else folder)/name
 contents={f:sha(src(f))for f in files}
 assert contents['Counterfoil.wav']==sha(TRACK)
 if not check:
  tmp=KIT.with_suffix('.pending.zip')
  with ZipFile(tmp,'w',compression=ZIP_STORED)as z:
   for name in files:
    info=ZipInfo(name,(2026,12,18,12,0,0));info.external_attr=0o100644<<16
    with src(name).open('rb')as f,z.open(info,'w')as item:shutil.copyfileobj(f,item)
  tmp.replace(KIT)
 with ZipFile(KIT)as z:
  assert z.namelist()==files and z.testzip()is None
  for f,v in contents.items():
   with z.open(f)as fd:assert hashlib.file_digest(fd,'sha256').hexdigest()==v
 return dict(zip=KIT.name,sha256=sha(KIT),bytes=KIT.stat().st_size,files=contents)
def release(o):
 base=TRIAL if o.proof else SHOW;base.mkdir(parents=True,exist_ok=True)
 samples={2:72,4:72,7:1}
 if not o.proof:
  edits=read(EDIT);assert edits['movies'][1]['sha256']==sha(COVER)
  assert read(LEVELS)['export']==sha(EDIT)
 shots={j:still(j,n,o.proof)for j,n in samples.items()}
 cards=(jpeg(vertical(shots,False)),jpeg(wide(shots[7])),jpeg(vertical(shots,True)),
        text.encode('utf-8'),captions(),captions(True))
 for n,raw in zip(PDFILES,cards,strict=True):
  p=base/n;write(p,raw,o.check)
  print(n,len(raw),flush=True)
 if not o.proof:
  content=bundle(base,o.check)
  content.update(export=sha(EDIT),inputs=[dict(roll=k,frame=n,sha256=sha(take.paths(k,n)[0]))for k,n in samples.items()],
       program=sha(Path(__file__)),graphics=sha(D/'video/c8press16.py'))
  save(PRESS,content,o.check)
  print(KIT.name,content['bytes'])
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--proof',action='store_true');p.add_argument('--check',action='store_true')
 release(p.parse_args())
