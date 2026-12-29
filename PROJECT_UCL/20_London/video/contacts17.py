"""Four independent 1:1 enlargements for the C8 sequences.
All photography comes from the frame ledger. For the PNG output on the
right the high byte of every source channel is copied with no resampling.
The release for a phone is kept apart from the 16 bit master sequences.
"""
from pathlib import Path
import argparse,json,hashlib,io,math,struct
from PIL import Image,ImageDraw
from c8press16 import font
D=Path(__file__).resolve().parents[1]
M=D/'tmp/films';H=D/'logs/Halls16';OLD=M/'C8/cycles/print';NEW=M/'Interiors'
OUT=D/'proofs/Halls'
T=D/'tests/Counterfoil';SURF=(1600,2000);THUMB=(678,284);BOX=(770,284)
PAPER='#F7F0E4';INK='#241D1C';RED='#9B3427';FAINT='#BEAEA0';MUTED='#685C51'
CARD={2:('Student Centre','学生中心','层板与扶手',(1076,252)),
 4:('Jeremy Bentham Room','边沁厅','扇形窗与拱券',(914,229)),
 7:('Bloomsbury Theatre','布卢姆斯伯里剧院','池座与过道',(1194,451)),
 8:('Stalls, C8','池座 C 排 8 座','戏票与面料',(652,379))}
ADJUST={2:('橡木看台',(1107,324)),4:('厅内与露台',(249,194)),7:('台口与乐池',(720,543))}
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def file(p,b,check):
 if check:assert sha(p)==hashlib.sha256(b).hexdigest(),p
 else:
  p.parent.mkdir(exist_ok=True,parents=True)
  tmp=p.with_suffix('.part');tmp.write_bytes(b);tmp.replace(p)
def save(p,x,check):
 buf=io.BytesIO();x.save(buf,'PNG',compress_level=5)
 file(p,buf.getvalue(),check);return sha(p)
def region(f,x,y,w=BOX[0],h=BOX[1]):
 assert min(x,y)>=0 and x+w<=f.width and y+h<=f.height
 return f.crop((x,y,x+w,y+h))
def picture(f):
 r=read(f.with_suffix('.json'));q=r['state'];s=sha(f)
 assert r['sha256']==s and f.stat().st_size==r['bytes']and q['backend']=='METAL'and q['engine']=='CYCLES'
 with f.open('rb')as stream:
  raw=stream.read(26)
  assert list(struct.unpack('>II',raw[16:24]))==q['dimensions']and raw[24:]==bytes([q['depth'],2])
 with Image.open(f)as pic:
  assert list(pic.size)==q['dimensions'];x=pic.convert('RGB')
 return x,r
def label(img,xy,text,size=25,style='sans',ink=INK,anchor='ls',limit=None):
 d=ImageDraw.Draw(img)
 f=font(style,size)
 while limit and f.getlength(text)>limit:
  size-=1;f=font(style,size)
 b=d.textbbox(xy,text,font=f,anchor=anchor)
 assert b[0]>8 and b[1]>8 and b[2]<img.width-8 and b[3]<img.height-8,(text,b)
 d.text(xy,text,font=f,anchor=anchor,fill=ink)
 return b
def mark(canvas,x,y,roi,view):
 # Thin double frame in the reduced location view only.
 ax,ay=x+round(roi[0]*view[0]/2048),y+round(roi[1]*view[1]/858)
 bx,by=ax+round(roi[2]*view[0]/2048),ay+round(roi[3]*view[1]/858)
 pen=ImageDraw.Draw(canvas)
 pen.rectangle((ax-1,ay-1,bx+1,by+1),outline='#472622',width=4)
 pen.rectangle((ax,ay,bx,by),outline='#FFFCED',width=2)
 for px,dx in ((ax,-8),(bx,8)):
  for py,dy in ((ay,-8),(by,8)):
   pen.line([(px,py+dy),(px,py),(px+dx,py)],fill='#FFFCED',width=2)
def make(det,check):
 image=Image.new('RGB',SURF,PAPER);pen=ImageDraw.Draw(image)
 book='Doors Open' if det else 'A Seat in Bloomsbury'
 plate='Interiors' if det else 'C8'
 d=OUT/plate
 name=d/(book+' • 1 to 1.png')
 label(image,(62,66),'PROJECT UCL     /     BLOOMSBURY, LONDON',21,'sans',RED)
 label(image,(1536,66),'BLENDER CYCLES      •      24 FPS',21,'sans',RED,'rs')
 pen.line((64,88,1536,88),fill=RED,width=2)
 label(image,(58,194),book,108,'ital',INK,limit=1070)
 label(image,(1536,191),'一张票 · 门里' if det else '一张票',62,'zh',RED,'rs')
 label(image,(64,253),'全幅取景',27,'zh',INK)
 label(image,(742,253),'2048 × 858',22,'sans',MUTED,'rs')
 label(image,(766,253),'原帧局部',27,'zh',INK)
 label(image,(1536,253),'1 : 1     /     770 × 284 PX',22,'sans',MUTED,'rs')
 rows=[];test=[]
 for ix,(j,(title,zh,note,pos)) in enumerate(CARD.items()):
  k=36;source=OLD
  if det and j in ADJUST:
   source=NEW/'print';note,pos=ADJUST[j]
  fn=source/f'{j:02d}'/f'F{k:03d}.png'
  im,r=picture(fn);state=r['state']
  assert state['mode']=='print'and state['shot']==j and state['frame']==k and state['depth']==16
  assert im.size==(2048,858) and state['spp']==16 and state.get('bounces',state.get('bounce'))==6
  view=im.resize(THUMB,Image.Resampling.LANCZOS);cut=region(im,*pos)
  y=282+ix*391
  image.paste(view,(64,y));mark(image,64,y,(*pos,*BOX),THUMB)
  image.paste(cut,(766,y))
  test.append((766,y,cut.tobytes()))
  label(image,(64,y+331),'0'+str(j),31,'sans',RED)
  label(image,(130,y+332),title,40,'book',INK,limit=573)
  label(image,(766,y+330),zh+'　/　'+note,27,'zh',INK,limit=565)
  seconds,fr=divmod((j-1)*72+k-1,24)
  tc=f'00:{seconds:02d}:{fr:02d}'
  label(image,(1536,y+329),tc,24,'sans',MUTED,'rs')
  if ix!=3:pen.line((64,y+359,1536,y+359),fill=FAINT,width=1)
  rows.append(dict(shot=j,frame=k,timecode=tc,rectangle=[*pos,*BOX],raw=fn.relative_to(D).as_posix(),
       sha256=r['sha256'],display=hashlib.sha256(cut.tobytes()).hexdigest()))
 pen.line((64,1848,1536,1848),fill=RED,width=2)
 label(image,(64,1914),'Independent 3D reconstruction',36,'ital',RED)
 label(image,(64,1956),'Student Centre    /    Jeremy Bentham Room    /    Bloomsbury Theatre',26,'book',INK)
 label(image,(1536,1911),'四个镜头的第 36 帧',27,'zh',INK,'rs')
 label(image,(1536,1956),'16 SPP     /     RGB 16 → 8 BIT',21,'sans',MUTED,'rs')
 output=save(name,image,check)
 with Image.open(name)as proof:
  assert proof.size==SURF
  for x,y,blob in test:assert region(proof,x,y).tobytes()==blob
 print(book,name.name,'native crop samples',len(rows)*BOX[0]*BOX[1],flush=True)
 return dict(path=name.relative_to(D).as_posix(),sha256=output,frames=rows)

def comparison(check):
 sheet=Image.new('RGB',(1600,1454),PAPER)
 label(sheet,(61,76),'PROJECT UCL    /    THREE INTERIORS',22,'sans',RED)
 label(sheet,(1538,75),'BLENDER CYCLES     •     F036',22,'sans',RED,'rs')
 ImageDraw.Draw(sheet).line((62,96,1538,96),fill=RED,width=2)
 label(sheet,(62,184),'Pilot',76,'ital',INK)
 label(sheet,(783,180),'804 × 336    /    5 SPP',25,'sans',INK,'rs')
 label(sheet,(823,184),'Print',76,'ital',INK)
 label(sheet,(1538,180),'2048 × 858    /    16 SPP',25,'sans',INK,'rs')
 tracks=[]
 for ix,(j,(note,(x,y)))in enumerate(ADJUST.items()):
  rel=f'{j:02d}/F036.png'
  a,r=picture(NEW/'pilot'/rel);b,s=picture(NEW/'print'/rel)
  assert a.size==(804,336)and b.size==(2048,858) and r['state']['spp']==5 and s['state']['spp']==16
  assert r['state']['bounce']==5 and s['state']['bounce']==6
  for key in ['camera','volume','frame','shot','engine','backend','seed','code']:
   assert r['state'][key]==s['state'][key]
  assert max(abs(u-v)for u,v in zip(r['eye'],s['eye'],strict=True))<.00001
  sx=x+25
  # Only the left workprint is magnified. The print on the right is
  # copied exactly in display RGB, without interpolation or sharpening.
  left=region(a.resize(b.size,Image.Resampling.BILINEAR),sx,y,720)
  right=region(b,sx,y,720)
  py=220+ix*365
  sheet.paste(left,(62,py));sheet.paste(right,(818,py))
  label(sheet,(62,py+328),CARD[j][0],35,'book')
  label(sheet,(1538,py+325),CARD[j][1]+'　/　'+note,26,'zh',RED,'rs')
  assert region(sheet,818,py,720).tobytes()==right.tobytes()
  tracks.append(dict(reel=j,frame=36,pilot=r['sha256'],print=s['sha256'],rectangle=[sx,y,720,284],pixel=hashlib.sha256(right.tobytes()).hexdigest()))
 pen=ImageDraw.Draw(sheet);pen.line((62,1315,1538,1315),fill=RED,width=2)
 label(sheet,(62,1372),'同一工程、机位和帧。左侧把小样放大到相同取景范围，右侧按原帧像素截取。',28,'zh',INK,limit=1458)
 label(sheet,(62,1416),'左侧为 5 次反弹、8 位输出，右侧为 6 次反弹、16 位输出。此页显示为 8 位。',23,'zh',MUTED)
 target=OUT/'Interiors/Pilot and Print.png'
 return dict(path=target.relative_to(D).as_posix(),sha256=save(target,sheet,check),rows=tracks)
if __name__=='__main__':
 arg=argparse.ArgumentParser(description=__doc__)
 arg.add_argument('--doors',action='store_true');arg.add_argument('--check',action='store_true')
 a=arg.parse_args()
 receipt=dict(script=sha(Path(__file__)),fonts=sha(D/'video/c8press16.py'),enlargements=make(a.doors,a.check))
 if a.doors:receipt['compare']=comparison(a.check)
 p=H/'Tracks'/('Grain-Doors.json'if a.doors else'Grain-C8.json')
 file(p,(json.dumps(receipt,ensure_ascii=False,indent=1)+'\n').encode('utf8'),a.check)
