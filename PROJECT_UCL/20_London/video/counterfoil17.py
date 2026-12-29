"""Counterfoil / two live pictures to a bar, for a phone.
All 576 frames in the lower window come from the eight 16-bit exposures
in Doors Open. The other window cuts three refocused cameras and five unlettered 4K shots on the
same beat. No resizing up, frame interpolation, or speed change.
"""
import sys,io,os,json,subprocess as sp,hashlib,time,math,zipfile,re,argparse
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
from c8press16 import typein,font,jpeg,write
from c8film16 import BEG,FF,read,sha,D,TRACK,NOTE,wait_for_view,ORIG
from functools import lru_cache
import numpy as np
TOP=996;BOTTOM=692;W=1080;H=1920;M=H-TOP-BOTTOM
ROOT=D/'logs/Halls16'
LAB=D/'tests/Counterfoil'
DIR=D/'tmp/films/TwoScreens'
SHOW=D/'video/Campus/Counterfoil'
MASTER=SHOW/'票根.mp4'
LIST=ROOT/'TwoScreens.json'
ZIP=SHOW/'Counterfoil.zip'
NEG=D/'tmp/films/Interiors'
# full-width film frame number, horizontal optical centre, second frame
# crop centre (2048 px), stamp, chapter and location label
ROLLS=[
 (6021,.500,1032,'Split Ticket','一 张 票   ·   两 条 路','MAIN QUAD'),
 (6091,.493,1180,'Student Centre','学 生 中 心','GORDON STREET'),
 (6094,.540,1056,'Oak & Paper','木 阶 上','STUDENT CENTRE'),
 (6057,.471,1244,'Jeremy Bentham Room','杰 里 米  ·  边 沁 厅','WILKINS BUILDING'),
 (8022,.527,1158,'Window Seat','窗 边','WILKINS TERRACE'),
 (6115,.477,1034,'Bloomsbury Theatre','布 卢 姆 斯 伯 里 剧 院','GORDON STREET'),
 (6124,.489,1024,'Before the Downbeat','乐 池 里','ORCHESTRA PIT'),
 (6126,.526,990,'Half Past Seven','晚 上 七 点 半','BLOOMSBURY')
]
FIRST=[6021,6022,6091,6094,6037,6057,8022,6115,6116,6124,6126,6127]
def sources():
 items={};m={}
 for section,folder,film in [(6,'LectureCameras15','film_lectures'),(8,'Overtones/Cameras','Overtones/Print16')]:
  q=read(ROOT/(folder+'.json'))
  f=read(ROOT/(film+'.json'))
  use=D/f['file']
  assert f['sha256']==sha(use)
  m[section]=dict(file=f['file'],sha256=f['sha256'],edit=sha(ROOT/(folder+'.json')))
  at=1
  for item in q['items']:
   n=item['end']-item['start']+1
   assert at==item["first"];at+=n
   if n<72:continue
   start=item['first']-1+(n-72)//2
   items[item['shot']]=(use,start,(3840,2160 if section==6 else 1608))
  assert at==q['frames']+1
 return items,m
def extract():
 # Proof with the real compressed 4K sources. Make a short contact book
 # before committing any vertical negative.
 files,_=sources();pages=[]
 for j in FIRST:
  wait_for_view()
  path,start,dim=files[j]
  targets=[]
  for i in (0,35,71):
   target=LAB/f'{j}-{i+1:02d}.jpg'
   if not target.exists():
    sp.run([*BEG,'-ss',f'{(start+i)/24:.8f}','-threads','1','-i',path,
      '-filter_threads','1','-frames:v','1','-vf','scale=768:-2:flags=lanczos:in_color_matrix=bt709',
      '-threads','1','-q:v','2','-update','1',target],check=True)
   with Image.open(target)as p:
    assert p.width==768 and abs(p.width/p.height-dim[0]/dim[1])<.01
    z=p.convert('RGB');z.thumbnail((330,184));targets.append(z)
  print(j,flush=True)
  pages.append(targets)
 canvas=Image.new('RGB',(1008,189*len(FIRST)),(31,29,27))
 for i,row in enumerate(pages):
  for m,a in enumerate(row):canvas.paste(a,(m*336,i*189))
 (LAB/'Selection.jpg').write_bytes(jpeg(canvas))


PAPER='#fff1d4';INK='#152f39';WINE='#87291f';PINK='#f4bf98';EDGE='#221a1d'
@lru_cache(None)
def paper(j):
 p=Image.new('RGB',(2*W,2*M),PAPER);g=ImageDraw.Draw(p)
 def line(a,b,c,d,col,thick=1):
  g.line((a*2,b*2,c*2,d*2),fill=col,width=2*thick)
 def label(text,x,y,size,face='sans',colour=INK,anchor='ls',limit=None):
  return typein(p,(x*2,y*2),text,size*2,face,colour,anchor,2*limit if limit else None)
 # Two independent views are clipped to native film gates. The paper
 # spine doubles as a clock. Each punch marks one of eight bars.
 _,_,_,caption,cn,place=ROLLS[j]
 g.rectangle((848*2,0,p.width,2*M),fill=WINE)
 line(0,1,W,1,EDGE,3);line(0,M-1,W,M-1,EDGE,3)
 for y in range(11,M,18):line(847,y,847,y+7,PINK,2)
 for y in (0,M):
  g.ellipse((2*(848-10),2*(y-10),2*(848+10),2*(y+10)),fill=EDGE)
 label('U C L',58,51,28)
 label('B L O O M S B U R Y',192,49,20)
 label(f'{j+1:02d}    /    08',781,50,22,'sans',WINE,'rs')
 for i in range(8):
  x=454+27*i
  g.ellipse(((x-5)*2,36*2,(x+5)*2,46*2),fill=WINE if i<=j else '#dbccb0')
 line(59,68,781,68,INK)
 label(caption,56,148,77 if j==0 else 71,'ital',INK,'ls',718)
 label(cn,62,202,32,'zh',WINE,'ls',440)
 if j!=7:label(place,783,201,21,'sans',INK,'rs',285)
 else:label('MUSIC    /    COUNTERFOIL',783,201,21,'sans',INK,'rs',314)
 label('S T A L L S',956,51,21,'sans',PINK,'ms')
 label('C',951,122,81,'roman',PAPER,'ms')
 line(902,141,1008,141,PINK)
 label('08',954,203,63,'book',PAPER,'ms')
 return p.resize((W,M),Image.Resampling.LANCZOS)


def proofpic(j,n):
 if j in [2,4,7]:
  prefix='TestD'if j==2 else'TestE'
  v=NEG/prefix/f'{j:02d}'/('F001.png'if n<37 else'F072.png')
 else:v=ORIG/f'{j:02d}'/('F%03d.png'%n)
 if not v.exists():v=ORIG/f'{j:02d}'/'F036.png'
 return v
def lower(j,n):
 p=(NEG/'print'if j in [2,4,7]else ORIG)/f'{j:02d}'/('F%03d.png'%n)
 return p
def crop(j,k,shape):
 # Return the gate directly in source pixels. No added camera motion.
 n,cx,point,*_=ROLLS[j]
 w,h=shape
 if k==0:
  box_w=2*round(h*W/(2*TOP));left=2*round((w*cx-box_w/2)/2)
  assert left>=0 and left+box_w<=w
  return left,0,box_w,h
 return point-670,0,1340,858
def preview(j,n,proof=True):
 roll=ROLLS[j][0]
 canvas=Image.new('RGB',(W,H),INK)
 plate=LAB/f'{roll}-{n:02d}.jpg'
 for k,f in enumerate((plate,proofpic(j+1,n)if proof else lower(j+1,n))):
  with Image.open(f)as a:
   w,h=a.size
   ref=(3840,2160 if roll<8000 else 1608)if not k else(2048,858)
   x,y,u,v=crop(j,k,ref)
   box=(x*w/ref[0],y*h/ref[1],(x+u)*w/ref[0],(y+v)*h/ref[1])
   pane=a.convert('RGB').resize((W,TOP if k==0 else BOTTOM),Image.Resampling.LANCZOS,box)
   canvas.paste(pane,(0,k*(TOP+M)))
 canvas.paste(paper(j),(0,TOP));return canvas
def proofs():
 out=Image.new('RGB',(4*316,2*561),INK);detail=Image.new('RGB',(3*328,3*214),INK)
 for j in range(8):
  s=preview(j,36)
  out.paste(s.resize((312,555),Image.Resampling.LANCZOS),((j%4)*316,(j//4)*561))
  if j in [2,4,7]:
   for idx,n in enumerate([1,36,72]):
    r=preview(j,n)
    q=r.crop((0,TOP+M,W,H)).resize((324,208),Image.Resampling.LANCZOS)
    detail.paste(q,(328*idx,214*[2,4,7].index(j)))
  paper(j).save(LAB/f'Band{j+1}.png')
 out.save(LAB/'Leaders.jpg',quality=97);detail.save(LAB/'Three.jpg',quality=96)


NEW={6021:.913,6091:.801,6115:.701}
NATIVE=DIR/'West'
def safe(f,d,check):
 data=(json.dumps(d,ensure_ascii=False,indent=1)+'\n').encode()
 if check:assert f.read_bytes()==data,f
 else:
  temp=f.with_suffix('.pending'+f.suffix);temp.write_bytes(data);temp.replace(f)
def glass(check=False):
 os.environ['UCL_HALLS16']='1'
 import lecture_cameras15 as A
 J=A.J
 from seven_gate17 import join
 nv=read(A.RECORD)
 assert A.source_info()==nv['sources']
 old=A.stage(1);NATIVE.mkdir(exist_ok=True,parents=True)
 for f in old.iterdir():
  if f.is_symlink()and f.is_file()and f.name!='inside.json':join(f,NATIVE/f.name,check)
 roots=read(old/'inside.json')
 roots['walks']=[r for r in roots['walks']if r['id']in NEW]
 assert len(roots['walks'])==3
 safe(NATIVE/'inside.json',roots,check)
 result={}
 for row in roots['walks']:
  n=row['id'];c=NEW[n]
  v=next(a for a in nv['items']if a['shot']==n)
  f=old/row['file'];assert sha(f)==v['sha256']
  fresh=NATIVE/f.name;assert not fresh.is_symlink()
  raw=np.fromfile(f,'<f4').reshape(-1,36)
  before=J.triad(raw);after=before.copy();after[:,6:8]*=c
  reel=J.camera(after);test=J.triad(reel)
  assert len(reel)==len(before)==v['end']==row['frames']
  assert np.array_equal(before[:,:3],test[:,:3])
  diff=np.max(np.abs(J.wrap(before[:,3:6]-test[:,3:6])))
  assert diff<.0000025 and np.max(np.abs(after[:,6:8]-test[:,6:8]))<.000001
  if not check:reel.tofile(fresh)
  assert reel.tobytes()==fresh.read_bytes()
  first=(len(reel)-72)//2+1
  job=A.job(v,first,first+71)
  assert job['taps']==8
  result[str(n)]=dict(source=v['sha256'],mm=[round(float(m[0,6]*18),5) for m in (before,after)],
    change=c,angle_delta=float(diff),sha256=sha(fresh),job=job,first_frame=v['first']+first-1,frames=72)
 meta=dict(renders=result,lenses=sha(A.RECORD),engine=nv['sources']['engine'],original=nv['sources']['West'],script=sha(Path(__file__)))
 safe(ROOT/'TwinLenses.json',meta,check)
 print('3 lenses',[r['mm']for r in result.values()],flush=True)
 return meta
def command(width,jobs):
 f=DIR/'jobs.json';safe(f,jobs,False)
 b=D/'viewer/build'
 return [b/'London016','--job',NATIVE,b/'london016.metal',str(width),f]
def trial():
 data=glass(True)
 jobs=[]
 for k,x in data['renders'].items():
  for i in [1,36,72]:
   f=x['job']['first']+i-1
   jobs.append(dict(x['job'],first=f,last=f,path=str(LAB/('New-%s-%02d.png'%(k,i))),taps=4))
 wait_for_view()
 sp.run(command(1264,jobs),cwd=D,check=True)
 # Check every frame edge at the final source aspect.
 sheet=Image.new('RGB',(3*350,3*326),INK)
 for row,j in enumerate([0,1,5]):
  for column,n in enumerate([1,36,72]):
   roll=ROLLS[j][0];f=LAB/('New-%s-%02d.png'%(roll,n))
   with Image.open(f)as im:
    x,y,w,h=crop(j,0,im.size)
    piece=im.convert('RGB').crop((x,y,x+w,y+h)).resize((348,321),Image.Resampling.LANCZOS)
    sheet.paste(piece,(350*column,326*row))
 sheet.save(LAB/'New.jpg',quality=97)
def verify_upper(path):
 data=sp.check_output([*BEG,'-threads','1','-i',path,'-filter_threads','1','-vf','scale=160:148:flags=area,format=gray',
   '-fps_mode','passthrough','-threads','1','-f','rawvideo','-'])
 frames=np.frombuffer(data,'u1').reshape(72,148,160).astype('f')
 mean=frames.mean((1,2));level=float(np.max(abs(np.diff(mean))))
 move=float(np.min(np.abs(np.diff(frames,axis=0)).mean((1,2))))
 assert level<12 and mean.min()>16 and mean.max()<232 and move>.001,(mean.min(),mean.max(),level,move)
 return dict(frames=72,sha256=sha(path),bytes=path.stat().st_size,highest_jump=round(level,4),
    least_change=round(move,5),small=hashlib.sha256(data).hexdigest())
def upper(check):
 shots=glass(True)['renders']
 w=2304;h=w*9//16
 for j in [0,1,5]:
  shot=ROLLS[j][0];a=shots[str(shot)]
  output=DIR/(str(shot)+'.mkv')
  stamp=DIR/(str(shot)+'.json')
  x,y,b,c=crop(j,0,(w,h));assert b>W and c>TOP
  v=f'crop={b}:{c}:{x}:{y},format=gbrp16le,zscale=w={W}:h={TOP}:f=lanczos:rin=full:r=limited:min=gbr:m=709:d=ordered,format=yuv444p10le,setsar=1'
  src=dict(lens=sha(ROOT/'TwinLenses.json'),filter=v,width=w,height=h,shot=shot)
  if stamp.exists()and output.exists()and read(stamp)['source']==src:
   record=read(stamp)['print']
   if sha(output)==record['sha256']:
    if check:assert verify_upper(output)==record
    print('Read',shot,record['frames'])
    continue
  if check:raise ValueError(shot)
  wait_for_view()
  start=time.monotonic();new=output.with_suffix('.tmp.mkv')
  cmd=[*BEG,'-f','rawvideo','-pixel_format','rgba','-video_size',f'{w}x{h}','-framerate','24','-i','pipe:0',
    '-filter_threads','1','-vf',v,'-an','-c:v','ffv1','-level','3','-threads','2','-fps_mode','passthrough',new]
  with sp.Popen(command(w,[a['job']]),stdout=sp.PIPE,cwd=D)as proc:
   sp.run(cmd,stdin=proc.stdout,cwd=D,check=True)
   assert not proc.wait()
  r=verify_upper(new);new.replace(output)
  safe(stamp,dict(print=r,source=src,seconds=round(time.monotonic()-start,2)),False)
  print('Rendered',shot,r['bytes'],read(stamp)['seconds'],flush=True)

def start_top(j,files):
 k=ROLLS[j][0];f,start,shape=files[k]
 if k in NEW:
  report=read(DIR/(str(k)+'.json'))
  r=read(ROOT/'TwinLenses.json')['renders'][str(k)]
  assert report['source']['lens']==sha(ROOT/'TwinLenses.json')
  assert start+1==r['first_frame'] and sha(DIR/(str(k)+'.mkv'))==report['print']['sha256']
  f=DIR/(str(k)+'.mkv');start=0;shape=(W,TOP)
 return f,start,shape
def encode(j,upper,low,dest,n=72,verbose=False):
 f,start,(width,height)=upper
 x,y,w,h=crop(j,0,(width,height)) if width!=W else (0,0,width,height)
 a,b,c,d=crop(j,1,(2048,858))
 assert 0<=a<=2048-c and c>=W and d>=BOTTOM and w>=W and h>=TOP
 assert abs(w/h-W/TOP)<.002 and abs(c/d-W/BOTTOM)<.002
 band=DIR/f'Band{j+1}.png';paper(j).save(band)
 reshape='zscale=w=%d:h=%d:f=lanczos:rin=full:r=limited:min=gbr:m=709,format=yuv444p10le'
 lines=[f'[0:v]crop={w}:{h}:{x}:{y},zscale=w={W}:h={TOP}:f=lanczos:rin=limited:r=limited:min=709:m=709,format=yuv444p10le',
   '[1:v]format=gbrp16le,'+(reshape%(W,M)),
   f'[2:v]crop={c}:{d}:{a}:{b},format=gbrp16le,'+(reshape%(W,BOTTOM))]
 for i,key in enumerate('ABC'):lines[i]+=f',trim=end_frame={n},settb=1/24,setpts=N,setsar=1[{key}]'
 lines.append('[A][B][C]vstack=inputs=3:shortest=1,zscale=d=ordered:min=709:m=709:rin=limited:r=limited,format=yuv420p[out]')
 graph=';'.join(lines)
 cmd=[*BEG,'-threads','1','-ss',str(start/24),'-i',f,'-loop','1','-framerate','24','-threads','1','-i',band,
  '-framerate','24','-start_number','1','-threads','2','-i',low/'F%03d.png','-an',
  '-filter_complex_threads','1','-filter_complex',graph,'-map','[out]','-frames:v',str(n),
  '-c:v','libx264','-threads','3','-preset','fast','-pix_fmt','yuv420p','-crf','13',
  '-g','72','-keyint_min','1','-movflags','+faststart','-slices','1','-colorspace','bt709','-color_primaries','bt709',
  '-color_trc','bt709','-color_range','tv','-fps_mode','passthrough','-video_track_timescale','24000',dest]
 sp.run(cmd,check=True)
 return dict(transfer=graph,paper=sha(band),file=str(f.relative_to(D)),start=start+1,gate=[x,y,w,h],frame=[a,b,c,d])
def inspect(p,count=72):
 from opening16 import coded
 from finish15 import chunks
 r=sp.run([FF,'-nostdin','-nostats','-hide_banner','-threads','2','-xerror','-i',p,
  '-map','0:v:0','-an','-map_chapters','-1','-filter_threads','1','-vf','scale=270:480:flags=area,format=gray,showinfo',
  '-threads','1','-f','rawvideo','-fps_mode','passthrough','pipe:1'],capture_output=True,check=True)
 text=r.stderr.decode(errors='replace')
 stream=next(z for z in text.splitlines()if 'Video: h264'in z)
 assert all(e in stream for e in ('1080x1920','24 fps','yuv420p','bt709')),stream
 records=[tuple(map(int,m)) for m in re.findall(r'\] n:\s*(\d+) pts:\s*(-?\d+) .*?iskey:(\d+)',text)]
 assert len(records)==count and all(x[:2]==(i,1000*i)for i,x in enumerate(records))
 assert all(records[j][2]==1 for j in range(0,count,72))
 assert 'moov'in chunks(p)
 raw=np.frombuffer(r.stdout,'u1').reshape(count,480,270)
 evidence=[]
 for s in range(0,count,72):
  high,card,low=np.split(raw[s:s+72].astype('f'),[TOP//4,(TOP+M)//4],axis=1)
  v=[]
  for items in (high,low):
   mean=items.mean((1,2));diff=np.abs(np.diff(items,axis=0)).mean((1,2));jump=abs(np.diff(mean))
   assert mean.min()>8 and mean.max()<247 and diff.min()>.001 and diff.max()<31 and jump.max()<14,(s,mean.min(),diff.min(),diff.max(),jump.max())
   v.append(dict(mean=round(float(mean.mean()),3),min_move=round(float(diff.min()),6),
            most_move=round(float(diff.max()),4),jump=round(float(jump.max()),4)))
  # All text is stationary within a measure. Test the paper away from the
  # boundary between the 4K and 16-bit sources.
  air=card[:,2:-2,4:-4];shiver=float(np.abs(air-air[:1]).mean((1,2)).max());assert shiver<1.3,shiver
  evidence.append(dict(top=v[0],bottom=v[1],paper=round(shiver,4)))
 desc=dict(frames=count,sha256=sha(p),bytes=p.stat().st_size,shots=evidence)
 if count==576:
  import campus
  assert text.count('Chapter #0:')==8
  from c8film16 import chapters_of
  meta=sp.check_output([*BEG,'-i',p,'-f','ffmetadata','-']).decode()
  chapters_of(meta,[a[3]for a in ROLLS])
  assert '48000 Hz, stereo' in text
  def sound(src):
   pcm=sp.check_output([*BEG,'-i',src,'-map','0:a:0','-vn','-ac','2','-ar','48000','-f','s16le','-'])
   return np.frombuffer(pcm,'<i2').reshape(-1,2)
  a=sound(TRACK);b=sound(p)
  assert len(a)==1152000<=len(b)<1153024
  assert np.max(abs(b.astype('i4')))<32767
  a=a.astype('d').flatten();bb=b[:len(b)].astype('d').flatten()[:len(a)]
  corr=float(a@bb/math.sqrt((a@a)*(bb@bb)));assert corr>.986
  loud=campus.levels(p)
  assert -18.1<loud['lufs']<-14.9 and loud['peak']<-1.
  desc.update(chapters=8,correlation=round(corr,6),sound=loud,samples=len(b),coded=coded(p))
 return desc
def short():
 files,_=sources();dest=LAB/'Test.mp4'
 encode(2,files[6094],lower(3,1).parent,dest,12)
 print(inspect(dest,12))
 sp.run([*BEG,'-threads','1','-i',dest,'-frames:v','1','-update','1',LAB/'Proof.png'],check=True)
def master(check=False):
 from opening16 import coded
 import interiors17
 files,r=sources()
 stack,data=interiors17.source()
 assert stack==[lower(j,n)for j in range(1,9)for n in range(1,73)]
 SHOW.mkdir(exist_ok=True,parents=True)
 tags=[';FFMETADATA1','title=Split Ticket    /    票根','artist=PROJECT UCL','composer=PROJECT UCL / Counterfoil','comment='+NOTE]
 lines=[];rolls=[]
 for j,(k,*_)in enumerate(ROLLS):
  tags.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={j*72}',f'END={j*72+72}','title='+ROLLS[j][3]])
  origin=start_top(j,files)
  plate=DIR/f'Duet {j+1}.mp4'
  lines.append("file '"+plate.name+"'")
  stamp=plate.with_suffix('.json')
  src=dict(j=j+1,upper=k,script=sha(Path(__file__)),from_film=sha(origin[0]),plates=data['takes'][j],key=ROLLS[j][3])
  if plate.is_file()and stamp.is_file()and (rec:=read(stamp))['source']==src and sha(plate)==rec['movie']['sha256']:
   assert inspect(plate)==rec['movie']
  else:
   if check:raise ValueError(stamp)
   wait_for_view()
   temp=plate.with_suffix('.next.mp4')
   scene=encode(j,origin,lower(j+1,1).parent,temp)
   rec=dict(source=src,crop=scene,movie=inspect(temp))
   temp.replace(plate);safe(stamp,rec,False)
  rolls.append(rec);print('Pair',j+1,rec['movie']['shots'],flush=True)
 listfile=DIR/'Duet.txt';tag=DIR/'Programme.txt'
 for f,d in [(listfile,lines),(tag,tags)]:
  raw='\n'.join(d)+'\n'
  if check:assert f.read_text()==raw
  else:f.write_text(raw)
 out=MASTER if check else MASTER.with_suffix('.pending.mp4')
 if not check:
  sp.run([*BEG,'-f','concat','-safe','1','-i',listfile,'-i',TRACK,'-f','ffmetadata','-i',tag,
   '-map','0:v:0','-map','1:a:0','-map_chapters','2','-map_metadata','2','-c:v','copy','-ar','48000','-c:a','aac',
   '-b:a','320k','-ac','2','-movflags','+faststart','-video_track_timescale','24000',out],check=True)
 result=inspect(out,576)
 assert result['coded']==coded(listfile,True)
 assert [a['movie']['shots'][0]for a in rolls]==result['shots']
 if not check:out.replace(MASTER)
 safe(LIST,dict(credits=sha(tag),versions=r,script=sha(Path(__file__)),lenses=sha(ROOT/'TwinLenses.json'),music=sha(TRACK),
     source=sha(ROOT/'Tracks/DoorsOpen.json'),rolls=rolls,file=MASTER.relative_to(D).as_posix(),print=result),check)
 print('Split Ticket, 576 frames',result['bytes'],result['sound'])


CARD="""票根  /  Split Ticket
24 秒   ·   竖屏   ·   配乐 Counterfoil

小红书
把 UCL 和一张演出票放在同一块屏幕里

第一次看，沿着上半屏走。大雨刚停，Main Quad 的地砖还映着柱子。
再看一遍，往下看。Student Centre 的木阶、边沁厅窗边的桌子，还有剧院 C 排的红椅子。你找到那张票了吗？

这是用 Blender 重建的伦敦大学学院。楼里那场演出，是我留给自己的一点想象。
🎧 原创配乐《Counterfoil》
#UCL #伦敦 #Blender #校园生活 #建筑可视化

朋友圈
一张票从木阶上出发，去了窗边，最后落在 C 排 8 座。
只用 24 秒，陪我再走一遍 UCL 吧。

Instagram / Reels
Look up for the campus. Look down for the ticket.
From the oak steps at the Student Centre to a red seat at the Bloomsbury Theatre. Row C, seat 08. Who would you save the next seat for?

An independent Blender reconstruction of UCL in London. Fictional concert. Original score, Counterfoil.
#UCL #Bloomsbury #ArchViz #Blender #London

制作说明
上半屏有三个为竖屏重新取景的镜头，另五个来自《课间》和《开场前》的 4K 成片。
下半屏使用《门里》八个镜头的 576 张 Cycles 原始渲染图。两个画面每三个整秒同时换镜。
上、下画面保留各自建模时的细节。视频展示了同一地点在不同制作阶段的样子。
演出和角色安排为虚构。片中参考的建筑、重建和人物资产信息见 Credits.txt。
"""
def portrait(j,n,still):
 dest=MASTER
 sp.run([*BEG,'-threads','1','-ss',str((j*72+n-1)/24),'-i',dest,'-filter_threads','1',
  '-frames:v','1','-update','1','-threads','1',still],check=True)
def release(check):
 q=read(LIST)
 assert q['print']['sha256']==sha(MASTER)
 still=DIR/'Plate.png'
 tiles=Image.new('RGB',(4*247,4*435),INK)
 for j in range(8):
  for index,n in enumerate((10,63)):
   portrait(j,n,still)
   with Image.open(still)as pic:
    assert pic.size==(W,H)
    thumb=pic.convert('RGB').resize((243,432),Image.Resampling.LANCZOS)
    tiles.paste(thumb,((j%4)*247,(2*(j//4)+index)*435))
 write(LAB/'Conform.jpg',jpeg(tiles),check)
 portrait(0,51,still)
 with Image.open(still)as p:a=p.convert('RGB')
 portrait(2,39,still)
 with Image.open(still)as p:b=p.convert('RGB')
 for name,sz in [('票根竖屏',1920),('票根封面',1440)]:
  top=TOP if sz==1920 else 653
  bot=sz-top-M
  card=Image.new('RGB',(W,sz),PAPER)
  card.paste(a.crop((0,(TOP-top)//2,W,(TOP-top)//2+top)))
  card.paste(paper(0),(0,top))
  y=(BOTTOM-bot)//2+TOP+M
  card.paste(b.crop((0,y,W,y+bot)),(0,top+M))
  write(SHOW/(name+'.jpg'),jpeg(card),check)
 write(SHOW/'票根文案.txt',CARD.encode(),check)
 from credits15 import CREDITS
 write(SHOW/'Credits.txt',(CREDITS+'\n\n'+NOTE+'\n'+'Upper image includes five movements from Between Lectures and Before the Curtain. Native and Cycles views come from different editions of the digital reconstruction.\n').encode(),check)
 inputs=[MASTER,SHOW/'票根竖屏.jpg',SHOW/'票根封面.jpg',SHOW/'票根文案.txt',SHOW/'Credits.txt',TRACK.with_suffix('.m4a')]
 records={p.name:sha(p)for p in inputs}
 if not check:
  t=ZIP.with_suffix('.pending.zip')
  with zipfile.ZipFile(t,'w')as z:
   for file in inputs:
    info=zipfile.ZipInfo(file.name,(2026,12,18,16,30,0));info.external_attr=0o100644<<16
    with file.open('rb')as f,z.open(info,'w')as out:
     import shutil;shutil.copyfileobj(f,out)
  t.replace(ZIP)
 with zipfile.ZipFile(ZIP)as z:
  assert z.testzip()is None and list(records)==z.namelist()
  for name,digest in records.items():
   with z.open(name)as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==digest
 safe(ROOT/'SplitTicket.json',dict(sha256=sha(ZIP),items=records,bytes=ZIP.stat().st_size,
       ledger=sha(LIST),proof=sha(LAB/'Conform.jpg')),check)
 print('Counterfoil.zip',ZIP.stat().st_size)
def teaser(check=False):
 folder=LAB/'Early';folder.mkdir(parents=True,exist_ok=True)
 out=folder/'Woodwind.mp4'
 pic=folder/'Take3.mp4'
 shots,film=sources()
 raw=[]
 for i in range(1,73):
  x=lower(3,i);meta=read(x.with_suffix('.json'))
  assert sha(x)==meta['sha256']and meta['state']['dimensions']==[2048,858]and meta['state']['depth']==16
  raw.append(meta['sha256'])
 assert len(set(raw))==72
 if not check:
  encode(2,shots[6094],lower(3,1).parent,pic)
  sp.run([*BEG,'-i',pic,'-ss','6','-t','3','-i',TRACK,'-map','0:v','-map','1:a','-c:v','copy','-af','afade=t=in:d=0.063,afade=t=out:st=2.804:d=0.196',
   '-c:a','aac','-ar','48000','-ac','2','-b:a','288k','-video_track_timescale','24000','-movflags','+faststart',
   '-metadata','title=Oak & Paper   /   Split Ticket','-metadata','comment='+NOTE,out],check=True)
 shot=inspect(out)
 assert shot['shots']==inspect(pic)['shots']
 from opening16 import coded
 assert coded(pic)==coded(out)
 wav=sp.check_output([*BEG,'-i',out,'-vn','-ac','2','-ar','48000','-f','s16le','-'])
 assert 144000<=len(wav)//4<145024
 content=dict(raw=raw,score=sha(TRACK),start=6,movie=shot,samples=len(wav)//4,source=film[6])
 safe(LAB/'Woodwind.json',content,check)
 if not check:sp.run([*BEG,'-ss','1.5','-i',out,'-frames:v','1','-update','1',folder/'Oak.png'],check=True)
 print('Oak & Paper',shot,len(wav)//4)

if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--check',action='store_true')
 for f in ['extract','proof','lens','trial','upper','test','movie','release','teaser']:p.add_argument('--'+f,action='store_true')
 arg=p.parse_args()
 LAB.mkdir(exist_ok=True);DIR.mkdir(exist_ok=True,parents=True)
 if arg.extract:extract()
 if arg.proof:proofs()
 if arg.lens:glass(arg.check)
 if arg.trial:trial()
 if arg.upper:upper(arg.check)
 if arg.test:short()
 if arg.teaser:teaser(arg.check)
 if arg.movie:master(arg.check)
 if arg.release:release(arg.check)

