"""Press photographs, timed itinerary and social kit for Open House.
The two mastheads are made from the checked 3D photography in this project.
The size of the window is a design reference to the Jeremy Bentham Room.
"""
from pathlib import Path
import csv,io,hashlib,argparse,re,zipfile,shutil,math,os
from PIL import Image,ImageDraw,ImageOps
from functools import lru_cache
from contacts17 import label, font
import campus17 as M
from campus17 import L,T,H,D,C,TEST,DEST,PLAN,PUBLIC,FULL,SCORE,sha,save,read,CREDIT,format_tc
ART=L/'Pictures.json';COPY=L/'Guide.json';PACKAGE=L/'Pack.json'
ARCHIVE=DEST/'Open House.zip';THUMB='主庭院 · 横版.jpg';COVER='门里 · 封面.jpg'
PAPER='#FBF2DE';MULBERRY='#491727';RUST='#A13C28';BRASS='#F1C994';MINT='#20403A'
def stamp(pic,p,txt,sz,face='sans',hue=MULBERRY,anchor='ls',limit=None):
 return label(pic,p,txt,sz,face,hue,anchor,limit)
def caps(pic,x,y,s,size,gap,colour,align='left',style='sans'):
 f=font(style,size);ws=[f.getlength(c)for c in s];full=sum(ws)+gap*(len(s)-1)
 x-={'left':0,'right':full,'mid':full*.5}[align]
 for v,c in zip(ws,s):
  if c!=' ':stamp(pic,(round(x),y),c,size,style,colour)
  x+=v+gap
 return x-gap
def mark(pic,xy,shade,scale=1.):
 """A line drawing of the dome, lantern and portico. Fractions of the
 cover are fixed so the hairlines remain visible at phone size."""
 p=ImageDraw.Draw(pic);cx,cy=xy
 def coord(x,y):return round(cx+x*scale),round(cy+y*scale)
 def line(nodes,width=3):
  p.line([coord(x,y)for x,y in nodes],fill=shade,width=max(1,round(width*scale)),joint='curve')
 for y,size in [(42,68),(47,73),(0,61),(4,61),(-4,63)]:
  line([(-size,y),(size,y)],2.3)
 for k in range(10):
  x=(k-4.5)*12
  line([(x-2,9),(x+2,9)]);line([(x,6),(x,39)],3.5)
 line([(-64,-4),(0,-25),(64,-4)])
 line([(-35,-14),(-35,-21),(35,-21),(35,-14)],2)
 for q in [32,22,10]:
  pts=[(q*math.cos(i*math.pi/48),-22-30*math.sin(i*math.pi/48))for i in range(49)]
  line(pts,2.2)
 line([(-5,-53),(-5,-60),(5,-60),(5,-53)])
 line([(-7,-61),(0,-66),(7,-61)]);line([(0,-66),(0,-75)])
def selected(j):
 if j>20:
  src=D/'proofs/film/Lectures16'/f'Camera {j}.jpg';rec=read(H/'LectureGallery15.json')['files']
  assert sha(src)==rec[str(src.relative_to(D))]['sha256']
  with Image.open(src)as a:
   assert a.size==(3840,2160);image=a.convert('RGB')
 else:
  src=M.gate.BOARD/(M.GATE[j]+' F036.png')
  # Read the exact same recovered scanlines as the film.
  from numpy import array_equal,asarray
  data=M.gate.full(j,36)[:,:,::2]
  with Image.open(src)as a:
   image=a.convert('RGB')
   assert image.size==(2048,1152)and array_equal(asarray(image),data)
 return image,dict(path=str(src.relative_to(D)),sha256=sha(src))
def fit(pic,wh,focus=(.5,.5)):
 assert min(pic.width/wh[0],pic.height/wh[1])>=.88
 return ImageOps.fit(pic,wh,Image.Resampling.LANCZOS,centering=focus)
def arch(dest,pic,box,focus=(.5,.5),trim=None):
 x,y,w,h=box;r=w//2
 assert h>=r
 k=3;mask=Image.new('L',(w*k,h*k),0);pen=ImageDraw.Draw(mask)
 pen.ellipse((0,0,w*k-1,(2*r)*k-1),fill=255);pen.rectangle((0,r*k,w*k-1,h*k-1),fill=255)
 dest.paste(fit(pic,(w,h),focus),(x,y),mask.resize((w,h),Image.Resampling.LANCZOS))
 if trim:
  d=ImageDraw.Draw(dest)
  for margin in (14,):
   d.arc((x-margin,y-margin,x+w+margin,y+w+margin),180,360,fill=trim,width=2)
   for xref in (x-margin,x+w+margin):d.line((xref,y+r,xref,y+h-1),fill=trim,width=2)
def title(pic,x,y,size,shade):
 f=font('book',size);s='Between'
 stamp(pic,(x,y),s,size,'book',shade)
 stamp(pic,(x+round(f.getlength(s)+size*.226),y),'Lectures',size,'ital',shade)
def landscape():
 im=Image.new('RGB',(3200,1800),MULBERRY)
 p=ImageDraw.Draw(im)
 main,src=selected(6021)
 arch(im,main,(1400,91,1696,1606),(.462,.5),BRASS)
 p.line((107,106,1238,106),BRASS,3)
 caps(im,112,194,'UNIVERSITY COLLEGE LONDON',39,4.9,PAPER)
 caps(im,110,582,'课 间',238,18,PAPER,style='zh')
 off=stamp(im,(97,862),'Between',247,'book',PAPER)
 stamp(im,(226,1083),'Lectures',260,'ital',BRASS)
 stamp(im,(118,1295),'门 里',67,'zh',PAPER)
 caps(im,359,1293,'OPEN HOUSE',46,10,BRASS)
 mark(im,(185,1582),BRASS)
 p.line((317,1511,317,1634),BRASS,2)
 caps(im,370,1557,'A CAMPUS FILM',39,6.4,PAPER)
 caps(im,371,1625,'LONDON    /    04:48',33,5,BRASS)
 p.line((107,1694,1238,1694),BRASS,3)
 return im,[src]
def portrait():
 im=Image.new('RGB',(1800,2400),PAPER);p=ImageDraw.Draw(im)
 p.line((75,76,1725,76),MULBERRY,3)
 caps(im,78,148,'UCL  /  LONDON',36,4.7,MULBERRY)
 caps(im,1725,148,'04:48',36,5,MULBERRY,'right')
 mark(im,(900,148),RUST,.74)
 size=243
 span=font('book',size).getlength('Between')+.226*size+font('ital',size).getlength('Lectures')
 title(im,round((1800-span)/2),417,size,MULBERRY)
 caps(im,900,550,'课 间   ·   门 里',63,10,RUST,'mid','zh')
 q,src=selected(6127)
 im.paste(fit(q,(1650,880)),(75,620))
 p.line((75,1528,1725,1528),RUST,3)
 sources=[src]
 for i,(j,focus,name)in enumerate([(2,(.53,.53),'Student Centre'),(4,(.45,.51),'Jeremy Bentham Room'),(7,(.47,.51),'Bloomsbury Theatre')]):
  image,ref=selected(j);sources.append(ref)
  x=80+i*560
  arch(im,image,(x,1573,520,592),focus)
  stamp(im,(x+260,2232),name,45,'ital',MULBERRY,'ms',517)
 p.line((75,2280,1725,2280),MULBERRY,3)
 caps(im,80,2344,'A BLENDER FILM',32,4,MULBERRY)
 caps(im,1720,2344,'SCORE   /   CONCERTINO',32,4,MULBERRY,'right')
 return im,sources
def graphics(check,trial):
 out=TEST if trial else DEST;data={}
 for stem,build in [(THUMB,landscape),(COVER,portrait)]:
  im,sources=build()
  f=out/stem;b=io.BytesIO();im.save(b,format='JPEG',quality=96,optimize=True,subsampling=0)
  blob=b.getvalue()
  if check:assert sha(f)==hashlib.sha256(blob).hexdigest()
  else:
   tmp=f.with_suffix('.pending');tmp.write_bytes(blob);tmp.replace(f)
  data[stem]=dict(dimensions=list(im.size),sha256=sha(f),images=sources)
  print(stem,im.size,len(blob),flush=True)
 if not trial:save(ART,data,check)

NOTICE="""课间 · 门里
Between Lectures / Open House

小红书

在 UCL，哪一扇门你推开过最多次？

在 Main Quad 拍一张穹顶很容易。可要是毕业时能带走一张照片，我可能会选学生中心那几级木台阶。

这次在 Blender 里把熟悉的校园重新搭了一遍，给那些门里面的地方留了一点时间。

01:36 先从露台望进 Jeremy Bentham Room。再往里一步，窗框后的楼也看得见了。
03:18 Student Centre。书和咖啡放在一级木阶上，旁边还空着一个位子。
04:24 低头看 Bloomsbury Theatre 的乐池。谱子翻开了，舞台上还空着。

最后一镜回到主庭院。天快黑了，还是忍不住又拍了一张穹顶。

《课间 · 门里》｜UCL 三维校园短片｜04:48
原创配乐 Concertino。戴耳机听，雨声里有脚步。
#UCL #伦敦大学学院 #Blender #伦敦留学 #校园日常

朋友圈

用 Blender 给自己留了一段不用赶课的课间。雨后从主庭院出发，去学生中心坐坐，再到剧院看看乐池。4 分 48 秒，刚好走到天黑。

B 站

标题　我在 Blender 里重建了 UCL，从下课走到剧院开场

简介　从 Ramsay Hall 出门，穿过主庭院和图书馆，一路走到 Malet Place。中途转到东校区，天快黑了再回来。片尾留给 Bloomsbury Theatre 的乐池和一架等着开场的钢琴。

全片 4 分 48 秒，12 章，87 个镜头。建筑根据公开资料重建，室内陈设、人物与活动经过艺术处理。音乐为这段旅程创作，曲名 Concertino。非校方作品。

Instagram

Everyone photographs the dome at UCL. The place I wanted to remember was a flight of stairs.

So I built a little more than the view from the gates. Come in through the tall windows of the Jeremy Bentham Room, find a seat in the Student Centre and look down into the orchestra pit just before the lights go out.

Between Lectures · Open House
A 4 min 48 sec walk through a 3D reconstruction of UCL in London.
Original score, Concertino. An independent Blender film.
#UCL #Bloomsbury #Blender #CampusLife #ArchitecturalVisualisation
"""
def time(n):
 assert (n%24)%6==0
 return f'{n//1440:02d}:{n//24%60:02d}'+(''if n%24==0 else f'.{n%24*100//24:02d}')
def route(edit):
 text=(C/'沿途地点.md').read_text()
 text=text.replace('# 课间 · Between Lectures','# 课间 · 门里　/　Between Lectures · Open House')
 text=text.replace('镜头沿两排座椅之间的过道走向讲台。','先看露台上的拱窗，再从室内的听众身后望向讲台。')
 text=text.replace('从学生中心的楼梯向上看，再去建筑学院看看桌上的小楼。','从门外走到木阶旁，再从楼上看向中庭。下一站是建筑学院的模型桌。')
 cue=[]
 def patch(m):
  r=edit['labels'][len(cue)];cue.append(r['shot'])
  old=m.group(1);v=float(old[:2])*60+float(old[3:])
  assert abs(v-r['start']/24)<1.51 or old==time(r['start']),(old,r)
  return '| '+time(r['start'])+' |'
 text=re.sub(r'^\| ([0-9]{2}:[0-9]{2}(?:\.[0-9]+)?) \|',patch,text,flags=re.M)
 assert len(cue)==55 and '01:41.25' in text and '03:18 |'in text
 return text
def subtitle(edit,code):
 rows=[]
 for n,row in enumerate(edit['labels'],1):
  a,b=format_tc(row['start'],True),format_tc(row['stop'],True)
  text=row['en']+'  ·  '+row['zh']if code=='both'else row[code]
  rows.extend([str(n),a+' --> '+b,text,''])
 return '\n'.join(rows)+'\n'
def cues(edit):
 buf=io.StringIO();w=csv.writer(buf)
 w.writerow(['Shot','Chapter','In 24p','Out exclusive','Frames','English','中文','Camera','Lens ID','Source','Source raster','First frame (1-based)'])
 for n,q in enumerate(edit['shots'],1):
  en,zh=(q['label']or'|').split('|')
  start=q['source']+1
  if q['shot'] in M.I.CUT:start=M.I.CUT[q['shot']][0]
  name={'Print':'Between Lectures 4K','Metal':'Open House · 4K return','Cycles':'Open gate · 16-bit RGB'}[q['stock']]
  w.writerow([n,q['part'],format_tc(q['start']),format_tc(q['stop']),q['n'],en,zh,q['shot'],q['rig'],name,
              ' × '.join(map(str,q['format'])),start])
 return '\ufeff'+buf.getvalue()
GUIDE="""课间 · 门里　/　Between Lectures · Open House
London　·　04:48　·　24 fps

放映
直接播放同目录下的《课间 · 门里.mp4》。横屏 1920 × 1080，已含中英文地点题字和音乐。
需要完整的地点索引时，另选同目录的一份 SRT。发布到会自动识别字幕的平台时可以单独上传字幕文件。影片已有题字，通常无需把整份字幕再压进画面。
两张 JPG 分别适合横屏和竖向信息流。竖图只作封面。配乐单曲另附 Concertino.m4a。片中还保留了校园环境声。

这次重剪
十二章仍各占 24 秒。第 5、9、12 章新增九个镜头，共 22.5 秒。先在边沁厅外看拱窗，下一镜来到听众背后。学生中心从入口切到木阶和中庭。剧院的钢琴在台上，键盘和谱架在台下。
原片的 6,372 帧取自 3840 × 2160 版本，另有 324 帧从三维场景重新输出到 3840 × 2160。三个室内镜头共 216 帧，取自 2048 × 1152、每色通道 16 位的 Blender Cycles 原图。发布版全程缩小至 1080p，24 个不同的画面组成一秒。镜头表中的结束时码为下一镜第一帧。
场景依据公开楼层资料、实景照片及建筑档案搭建。遮挡区域、室内陈设、声场、天气与人物活动包含推定。镜头在校区之间跳切，不能用于定位和导航。作品与 UCL 校方无隶属关系。

发布署名
建议保留以下署名与来源链接。若平台的说明栏较短，可放在置顶评论或随附说明中。
"""+CREDIT+'\n'
def writing(edit,check):
 chapter='\n'.join(f'{time(k*576)}  {name.split(" / ")[-1].strip()}    {name.split("/")[0].strip()[2:].strip()}'for k,name in enumerate(edit['names']))
 text=NOTICE.replace('Instagram\n',chapter+'\n\nInstagram\n')+'\n素材及改编署名\n\n'+CREDIT+'\n'
 data={'发布文案.txt':text,'放映与署名.txt':GUIDE,'沿途地点.md':route(edit),'镜头表.csv':cues(edit)}
 for code,name in [('en','English'),('zh','中文'),('both','双语')]:data[name+'.srt']=subtitle(edit,code)
 hashes={}
 for name,txt in data.items():
  f=DEST/name
  assert len(txt)>177 and '/Users/'not in txt
  if check:assert f.read_bytes()==txt.encode()
  else:f.write_bytes(txt.encode())
  hashes[name]=sha(f)
 song=C/'Concertino.m4a'
 assert sha(song)==read(D/'score/Concertino.print.json')['preview_sha256']
 if not check:shutil.copyfile(song,DEST/song.name)
 assert sha(DEST/song.name)==sha(song)
 hashes[song.name]=sha(song)
 save(COPY,dict(cut=sha(PLAN),files=hashes),check)
 print('12 chapters, 55 annotations, 87 rows, original soundtrack and 4 publication texts',flush=True)

def pack(check):
 data=read(M.journal(1920))
 assert data['sources']['cut']==sha(PLAN) and data['report']['frames']==6912
 members={PUBLIC.name:data['report']['sha256']}
 members.update({n:v['sha256']for n,v in read(ART).items()})
 members.update(read(COPY)['files'])
 assert len(members)==11
 for name,val in members.items():assert sha(DEST/name)==val
 z=ARCHIVE if check else ARCHIVE.with_suffix('.draft')
 if not check:
  assert shutil.disk_usage(DEST).free>PUBLIC.stat().st_size+3.7e9
  with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_STORED)as pack:
   for name in members:
    src=DEST/name;key=zipfile.ZipInfo(name,date_time=(2026,12,19,0,0,0))
    key.create_system=3;key.external_attr=0o100644<<16;key.file_size=src.stat().st_size
    with src.open('rb')as r,pack.open(key,'w')as dst:shutil.copyfileobj(r,dst,1024*1024)
 with zipfile.ZipFile(z)as pack:
  assert pack.namelist()==list(members)
  for key,expect in members.items():
   with pack.open(key,'r')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==expect
 result=dict(members=members,bytes=z.stat().st_size,sha256=sha(z),guide=sha(COPY),posters=sha(ART),movie=sha(M.journal(1920)))
 if not check:z.replace(ARCHIVE)
 save(PACKAGE,result,check)
 print(len(members),'files checked inside the archive',result['bytes'])
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--check',action='store_true')
 ap.add_argument('--kit',action='store_true')
 ap.add_argument('--trial',action='store_true')
 opt=ap.parse_args()
 edit=read(PLAN);assert edit==M.manifest()
 graphics(opt.check,opt.trial)
 if not opt.trial:
  writing(edit,opt.check)
  if opt.kit:pack(opt.check)
