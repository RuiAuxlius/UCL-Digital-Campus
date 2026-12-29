"""Press materials for the 24 s C8 film. Stills from the native Cycles
sequence only. All typography is drawn at the publication size.
"""
from c8film16 import *
from PIL import ImageDraw,ImageFont,ImageFilter
from zipfile import ZipInfo,ZipFile,ZIP_STORED
from functools import lru_cache
from letterpress16 import F as DM
FILES=['C8.jpg','一张票海报.jpg','一张票横封面.jpg','一张票文案.txt','C8.srt']
KIT='C8.zip'
copy="""一张票　/　A Seat in Bloomsbury
独立三维短片　·　24 秒　·　原创配乐 Counterfoil

小红书

在 UCL 捡到一张不存在的戏票

假如今天在 Student Centre 的木阶上，捡到一张晚上七点半的票。

先带它去一趟 Jeremy Bentham Room。再沿 Gordon Street 走到剧院，经过售票窗，找到池座 C 排 8 座。今晚开了乐池，C 排竟然就是第一排。

这趟路只走了 24 秒。搭它的时候却连票根上的 25 个小孔都在 Blender 里打穿了。

八个镜头，576 帧，全部在 Cycles 里逐帧渲染。戴上耳机听，每隔四拍，这张票就换一个镜头。

#UCL #伦敦留学 #Blender #三维动画 #BloomsburyTheatre

朋友圈

从 Student Centre 到 Bloomsbury Theatre，晚上七点半，C 排 8 座。
我给自己做了一张戏票，也给它拍了一部 24 秒的小电影。

B 站

我把 UCL 的一张戏票放进了 Blender｜一张票 A Seat in Bloomsbury

木阶上、窗边、红绒座椅。纸还是那张纸，光已经换了三次。
这是一部在三维校园里拍的小片。八组运动镜头，每小节换一个位置。票根的压印、纸边的翘曲、楼座前沿的弧线都能在工程里找到。
音乐　Counterfoil
摄影　Blender Cycles，2048 × 858，24 fps

Instagram

A ticket for a concert that never happened.

I left it on the oak steps at the Student Centre, took it to the Jeremy Bentham Room and found its seat at the Bloomsbury Theatre. Stalls, C8. With the orchestra pit open, that's the front row.

A Seat in Bloomsbury. Eight shots, 24 seconds, 576 frames rendered in Blender Cycles. Original music, Counterfoil.

#UCL #Bloomsbury #Blender #ArchitecturalFilm

发布说明

一张票.mp4　带片名和片尾的分享版。保留原声即可。海报适合竖向封面，横封面为 16∶9。另附没有片名遮挡的 C8.jpg、可选地点字幕、原声和剪辑用音乐文件。工程内的 video/C8.mp4 是全画幅无字版。

请在简介或置顶评论保留以下说明和署名。演出 Overtones 和戏票均为虚构，片中房间、布置和座号按公开资料重建及推断。个人作品，与学校和剧院没有官方合作关系。票面仅为道具。

"""+NOTE+'\n'
places=['学生中心　/　Student Centre','木阶　/　Oak steps','戏票　/　The invitation','边沁厅　/　Jeremy Bentham Room','窗边　/　Window desk','售票窗　/　Box office','布卢姆斯伯里剧院　/　Bloomsbury Theatre','池座　/　Stalls C8']
def srt():
 return ''.join(f'{j+1}\n00:00:{j*3:02d},125 --> 00:00:{j*3+2:02d},875\n{st}\n\n'for j,st in enumerate(places))
@lru_cache(None)
def font(name,size):
 if name=='sans':
  f=ImageFont.truetype(str(DM),size)
  if hasattr(f,'set_variation_by_axes'):f.set_variation_by_axes([14,606])
  return f
 file,idx={'book':('Baskerville',0),'ital':('Baskerville',2),'zh':('Songti',1),'roman':('Baskerville',4)}[name]
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+file+'.ttc',size,idx)
PAPER='#FAEDDA';FOIL='#FCB894';RED='#80261F';INK='#201313'
def typein(im,xy,t,size,name='sans',ink=PAPER,anchor='ls',limit=None):
 draw=ImageDraw.Draw(im);f=font(name,size)
 if limit:
  while f.getlength(t)>limit:size-=1;f=font(name,size)
 b=draw.textbbox(xy,t,font=f,anchor=anchor)
 assert 0<=b[0]and b[2]<im.width and 0<=b[1]and b[3]<im.height,(b,t)
 draw.text(xy,t,ink,font=f,anchor=anchor)
 return b
def print_ticket():
 p=Image.open(T/'Overtones.png').convert('RGB')
 assert sha(T/'Overtones.png')==read(L/'Letterpress.json')['sheets']['Overtones.png']
 mask=Image.new('L',p.size,0);pen=ImageDraw.Draw(mask)
 pen.rounded_rectangle((0,0,p.width-1,p.height-1),26,fill=255)
 for y in(0,1056):pen.ellipse((1990,y-26,2042,y+26),0)
 for y in range(48,1009,40):pen.rounded_rectangle((2013,y-11,2019,y+11),3,0)
 p.putalpha(mask);return p
def red(plate):
 x=np.linspace(0,1,1800)[None,:];y=np.linspace(0,1,2400)[:,None]
 l=np.clip(1.-.42*x-.55*y-.22*np.sqrt((x-.37)**2+(y-.18)**2),0.,1.).astype('f')
 out=Image.fromarray(np.dstack((34+102*l,16+21*l,21+16*l)).astype('u1'))
 pen=ImageDraw.Draw(out)
 pen.line((102,156,1698,156),fill='#CD7260',width=2)
 typein(out,(102,113),'PROJECT UCL     /     FILM STUDIES',35,ink=FOIL)
 typein(out,(1698,113),'24 SEC.      ·      2K SCOPE',35,ink=FOIL,anchor='rs')
 typein(out,(88,408),'A Seat in',259,'book')
 typein(out,(1692,392),'一 张 票',114,'zh',anchor='rs')
 typein(out,(72,680),'Bloomsbury',345,'ital',limit=1634)
 scene=plate.resize((1800,754),Image.Resampling.LANCZOS)
 out.paste(scene,(0,799))
 p=print_ticket().resize((1301,544),Image.Resampling.LANCZOS).rotate(7.1,resample=Image.Resampling.BICUBIC,expand=True)
 px,py=(1800-p.width)//2,1416
 soft=Image.new('L',out.size,0);soft.paste(p.getchannel('A'),(px+6,py+34))
 out=Image.composite(Image.new('RGB',out.size,'#160A0D'),out,soft.filter(ImageFilter.GaussianBlur(31)))
 out.paste(p,(px,py),p)
 pen=ImageDraw.Draw(out);pen.line((102,2184,1698,2184),fill='#A46B5B',width=2)
 typein(out,(101,2260),'Student Centre      /      Jeremy Bentham Room      /      Bloomsbury Theatre',51,'book',limit=1580)
 typein(out,(104,2334),'A BLENDER FILM     ·     BLOOMSBURY, LONDON',30,ink=FOIL)
 typein(out,(1697,2334),'MUSIC     /     COUNTERFOIL',30,ink=FOIL,anchor='rs')
 return out
def wide(plate):
 out=Image.new('RGB',(2048,1152),'#190e11');out.paste(plate,(0,294))
 ramp=np.clip(1.-np.arange(560)/478,0.,1.)
 alpha=Image.fromarray(np.broadcast_to(255*(ramp[:,None]**.9),(560,2048)).astype('u1'))
 out.paste(Image.new('RGB',alpha.size,'#190e11'),(0,279),alpha)
 typein(out,(83,95),'U C L      /      B L O O M S B U R Y',32,ink=FOIL)
 b=typein(out,(73,259),'A Seat in',168,'book')
 typein(out,(b[2]+39,259),'Bloomsbury',180,'ital',limit=876)
 typein(out,(1969,246),'一 张 票',82,'zh',anchor='rs')
 return out
def jpeg(q):
 b=io.BytesIO();q.save(b,'JPEG',quality=96,subsampling=0,optimize=True);return b.getvalue()
def write(path,buf,test):
 if test:assert path.read_bytes()==buf,path
 else:path.write_bytes(buf)
def publish(o):
 folder=TEST if o.proof else A
 folder.mkdir(parents=True,exist_ok=True)
 if o.proof:
  pic=T/'cycles/trial/07/F001.png'
  if o.pilot:pic=T/'cycles/pilot/07/F036.png'
  if (ORIG/'07/F001.png').is_file():pic=ORIG/'07/F001.png'
 else:
  pic=ORIG/'07/F001.png'
  assert sha(pic)==read(pic.with_suffix('.json'))['sha256']
  assert read(REC)['video'][1]['sha256']==sha(MOBILE)
 art=Image.open(pic).convert('RGB')
 if not o.proof:assert art.size==PLATE
 if art.size!=PLATE:art=art.resize(PLATE,Image.Resampling.LANCZOS)
 for name,x in zip(FILES,[jpeg(art),jpeg(red(art)),jpeg(wide(art)),copy.encode(),srt().encode('utf-8-sig')]):
  write(folder/name,x,o.check)
  print(name,len(x),flush=True)
 if o.proof:return
 docs={f:A/f for f in FILES}
 docs[MOBILE.name]=MOBILE
 for k in ('wav','m4a','mid'):
  name='Counterfoil.'+k;docs[name]=D/'score'/name
 path=A/KIT
 if not o.check:
  tmp=path.with_suffix('.pending.zip')
  with ZipFile(tmp,'w',compression=ZIP_STORED)as z:
   for n,x in docs.items():
    item=ZipInfo(n,(2026,12,18,0,0,0));item.external_attr=0o100644<<16
    with x.open('rb')as p,z.open(item,'w')as q:shutil.copyfileobj(p,q)
  tmp.replace(path)
 content={n:sha(f)for n,f in docs.items()}
 with ZipFile(path,'r')as z:
  assert z.namelist()==list(content)
  for k,h in content.items():
   with z.open(k)as q:assert hashlib.file_digest(q,'sha256').hexdigest()==h
 save(L/'Press.json',dict(files=content,source=sha(pic),archive=sha(path),bytes=path.stat().st_size,
       export=sha(REC),script=sha(Path(__file__))),o.check)
 print('Nine files verified',path.stat().st_size)
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 for k in ('proof','pilot','check'):parser.add_argument('--'+k,action='store_true')
 publish(parser.parse_args())
