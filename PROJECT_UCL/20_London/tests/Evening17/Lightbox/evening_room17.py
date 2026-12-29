"""Offline projection room for the evening films. Build after the export,
or pass --stage rush / ticket / doors to review only the finished volumes.
The catalogue pins all cuts, links and source frames. It never renders a
picture by animating a still or saves a new compressed copy of a movie.
"""
from pathlib import Path
import sys,os,hashlib,json,argparse,subprocess as sp,io
from PIL import Image
from imageio_ffmpeg import get_ffmpeg_exe
D=Path(__file__).resolve().parents[1]
V=D/'video'; P=V/'Campus'; IMG=P/'edition'
H=D/'logs/Halls16'; LOG=H/'Evening'
B=D.parent/'17_Exports/London/Workshop'
ORIG=D/'tmp/films/C8/cycles/print'
NEW=D/'tmp/films/Interiors/print'
STAGES=['rush','ticket','doors','premiere']
ALT={2,4,7}
WALK={1:3006,2:3001,3:3004,4:3101,5:3105,6:3205,7:3202,8:3207}
TITLES=[
 ('Gordon Street','戈登街'),('Oak steps','学生中心 · 木阶'),
 ('The invitation','七点半的票'),('Jeremy Bentham Room','边沁厅'),
 ('Window desk','窗边的桌子'),('Box office','剧院售票处'),
 ('The rake','池座与楼座'),('Stalls, C8','池座 · C 排 8 座')]
CHANGE={2:('Student Centre','学生中心 · 大阶梯'),4:('First listeners','边沁厅 · 入场'),7:('Orchestra pit','乐池')}
CHAPTERS=[('First light','主庭院'),('The stacks','回廊与图书馆'),('Malet Place','南门与马利特巷'),('Two campuses','两个校区'),('The invitation','一张票'),('House lights','开场')]
def r(f):return json.loads(f.read_text())
def sha(f):
 with f.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
def encoded(s):return json.dumps(s,ensure_ascii=False,separators=(',',':'))
def save(p,data,check):
 if check:assert p.read_bytes()==data,p
 else:
  f=p.with_name(p.name+'.next')
  f.write_bytes(data);f.replace(p)
def rel(f):
 assert f.is_file() and f.stat().st_size>8,f
 return os.path.relpath(f,P)
def mini(k):
 out=[]
 for j in range(1,4 if k=='street'else 9):
  newer=k=='doors'and j in ALT
  title=(CHANGE[j]if newer else TITLES[j-1])
  out.append(dict(a=(j-1)*72,n=72,title=title,seg=1+(j>3)+(j>5),room=({4:3108,7:3209}.get(j,WALK[j]) if newer else WALK[j]),
           cam=j,plate='new' if newer else 'orig',engine='Cycles',edition='Three Interiors'if newer else 'C8'))
 return out
def whole():
 out=[]
 for row in r(H/'Seven/Camera.json')['cameras']:
  k=row['shot'];ray=row['engine']=='Cycles';newer=ray and k in ALT
  if ray:
   assert row['n']==72 and row['source']==('Three Interiors'if newer else 'C8')
  room={4:3108,7:3209}.get(k,WALK[k]) if ray else {48:3001,59:3202,61:3201,62:3209}.get(row['number'])
  out.append(dict(a=row['begin']-1,n=row['n'],title=row['place'].split('|'),seg=row['section'],room=room,cam=k,
          plate=('new' if newer else 'orig')if ray else None,engine='Cycles' if ray else 'Metal',edition=row['source']))
 return out
def curtain():
 items=r(H/'Overtones/Cameras.json')['items']
 titles=['学生中心入口','木阶','中庭','扶手','楼梯平台','顶光','庭院一侧','花饰','边沁厅 · 讲台',
       '声场','反光','圆灯','戈登街','剧院观众席','乐谱','大提琴','黑白键','开场']
 return [dict(a=row['first']-1,n=row['end']-row['start']+1,title=[row['label'],title],seg=1+(j>=6)+(j>=12),
        room=3001 if j<6 else 3101 if j<12 else 3202 if j<14 else 3209,cam=row['shot'],
        plate=None,engine='Metal',edition='UCL_016.blend')for j,(row,title)in enumerate(zip(items,titles,strict=True))]
def book(k):
 opts=dict(title={'seven':['Half Past Seven','七点半'],'ticket':['A Seat in Bloomsbury','一张票'],'doors':['Doors Open','一张票 · 门里'],
        'street':['Gordon Street','戈登街'],'house':['Before the Curtain','开场前']}[k],
        key=k,music='Evening Bell'if k=='seven'else 'Overtones'if k=='house'else 'Counterfoil',
        chapters=CHAPTERS if k=='seven'else [('Student Centre','学生中心'),('Jeremy Bentham Room','边沁厅'),('Bloomsbury Theatre','剧院')])
 if k=='seven':
  m=P/'Half Past Seven'
  return dict(**opts,frames=3456,shots=whole(),links=dict(movie=V/'Half Past Seven.mp4',scope=V/'Half Past Seven Wide.mp4',social=m/'七点半.mp4',kit=m/'七点半.zip',
        caption=m/'七点半文案.txt',subtitle=m/'Locations.srt',edit=B/'Half Past Seven Edit.blend',
        portrait=m/'七点半.jpg',wide=m/'七点半横版.jpg',tall=m/'七点半竖屏.jpg',cuts=m/'66 Shots.csv'),
        sentence='从主庭院走出去，绕到东校区，赶回戈登街看一场七点半的演出。')
 if k=='house':
  return dict(**opts,frames=1152,shots=curtain(),links=dict(movie=V/'Before the Curtain 4K.mp4',social=P/'Before the Curtain.mp4',
      kit=P/'Before the Curtain.zip',caption=P/'开场前.txt',wide=P/'Before the Curtain.jpg',edit=B/'Before the Curtain Edit.blend'),
      sentence='同一句钢琴旋律经过三间屋子。走到剧院前排，低头听乐池的回声。')
 if k=='street':
  opts['chapters']=opts['chapters'][:1]
  return dict(**opts,frames=216,shots=mini(k),links=dict(movie=D/'proofs/Halls/C8/Gordon Street.mp4',edit=B/'Gordon Street Edit.blend'),
       sentence='穿过戈登街的光影。学生中心的木阶上，有人留下了一张票。')
 if k=='ticket':
  m=P/'C8'
  return dict(**opts,frames=576,shots=mini(k),links=dict(movie=V/'C8.mp4',social=m/'一张票.mp4',kit=m/'C8.zip',
        caption=m/'一张票文案.txt',subtitle=m/'C8.srt',edit=B/'C8 Edit.blend',negative=V/'C8 ProRes 4444.mov',
        crop=D/'proofs/Halls/C8/A Seat in Bloomsbury • 1 to 1.png',
        portrait=m/'一张票海报.jpg',wide=m/'一张票横封面.jpg'),
        sentence='木阶、窗前、红色座椅。跟着一张印有 C 08 的票，在三座建筑间穿行。')
 assert k=='doors'
 m=P/'Interiors'
 return dict(**opts,frames=576,shots=mini(k),links=dict(movie=V/'Doors Open.mp4',social=m/'一张票 · 门里.mp4',
        kit=m/'Doors Open.zip',ten=V/'Doors Open Main 10.mov',
        crop=D/'proofs/Halls/Interiors/Doors Open • 1 to 1.png',pair=D/'proofs/Halls/Interiors/Pilot and Print.png',caption=m/'门里文案.txt',subtitle=m/'Doors Open.srt',
        edit=B/'Doors Open Edit.blend',portrait=m/'门里.jpg',wide=m/'门里横版.jpg',tall=m/'门里竖屏.jpg'),
        sentence='换三个角度再走一遍。先上学生中心的台阶，等边沁厅的听众入座，再走进乐池。')

def inspect(f,short):
 p=sp.run([get_ffmpeg_exe(),'-hide_banner','-i',f],stderr=sp.PIPE,text=True)
 stream=next(i for i in p.stderr.splitlines()if 'Video: 'in i)
 assert short in stream and '24 fps'in stream and 'h264'in stream and 'Audio: aac'in p.stderr,(f,stream)
def still(f,number,w,h):
 # Accurate input seek. The seek is inside the first half-frame and
 # image2 decodes the first display sample on or after that time.
 start=max(0,(number-.25)/24)
 filter='scale=%d:%d:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_range=pc,format=rgb24'%(w,h)
 data=sp.check_output([get_ffmpeg_exe(),'-loglevel','error','-xerror','-nostdin','-filter_threads','1','-threads','1','-accurate_seek',
    '-ss','%.9f'%start,'-i',f,'-vf',filter,'-frames:v','1','-an','-sn','-threads','1','-c:v','rawvideo','-f','rawvideo','pipe:1'])
 assert len(data)==w*h*3
 return Image.frombytes('RGB',(w,h),data)
def jpeg(x,q):
 b=io.BytesIO();x.save(b,format='JPEG',quality=q,subsampling=0,optimize=True);return b.getvalue()
def framefiles(folder,check,ledger):
 seen=[]
 for j in range(1,73):
  f=folder/f'F{j:03d}.png';rec=f.with_suffix('.json')
  q=r(rec);assert q['bytes']==f.stat().st_size and q['state']['depth']==16
  assert q['state']['dimensions']==[2048,858] and q['state']['frame']==j
  assert q['state']['spp']>=12 and q['state']['shot']==int(folder.name)
  if check:assert sha(f)==q['sha256']
  seen.append(q['sha256'])
 assert len(set(seen))==72
 ledger[os.path.relpath(folder,D)]=hashlib.sha256(''.join(seen).encode()).hexdigest()
def optical_reference(cam,ledger):
 # These are independent exposures with the same virtual lens. They
 # replace neither the movie frame nor the 2048-wide reference on disk.
 title,u,v={2:('Oak and stone',.7384,.3984),4:('First listeners',.28945,.29757),
            7:('Before the downbeat',.56653,.64024)}[cam]
 image=D/'proofs/Halls/Interiors/At the Gate'/(title+' 3840.png')
 metadata=image.with_suffix('.json')
 source=NEW/f'{cam:02d}'/'F036.json'
 ref=r(metadata);org=r(source)
 assert ref['state']['dimensions']==[3840,1608]and ref['state']['depth']==16
 assert ref['state']['frame']==36 and ref['state']['shot']==cam
 for field in ('camera','volume','spp','seed','bounce','frame','shot'):
  assert ref['state'][field]==org['state'][field]
 assert ref['eye']==org['eye']
 with Image.open(image)as pic:
  assert pic.size==(3840,1608)and pic.mode=='RGB'
  pic.verify()
 for path in (image,metadata,source):ledger[os.path.relpath(path,D)]=sha(path)
 assert ledger[os.path.relpath(image,D)]==ref['sha256']
 return dict(f=36,png=rel(image),size=[3840,1608],focus=[u,v])
def emit(k,check,ledger,used):
 doc=book(k);l=doc['links'];movie=l['movie']
 print('Read',movie.name,flush=True)
 if k=='house':doc['size']=[3840,1608]
 else:doc['size']=[2048,858]
 l['music']=D/'score'/(doc['music']+'.m4a')
 inspect(movie,'%dx%d'%tuple(doc['size']))
 if 'scope'in l:inspect(l['scope'],'3840x1608')
 if 'social'in l:inspect(l['social'],'1920x804')
 doc['sources']={}
 for name,src in l.items():
  h=sha(src);doc['sources'][name]=[src.stat().st_size,h]
  ledger[os.path.relpath(src,D)]=h
 if 'caption'in l:doc['text']=l['caption'].read_text(encoding='utf-8-sig')
 doc['links']={name:rel(path)for name,path in l.items()}
 if k=='street':assert sha(movie)==r(H/'C8/Gordon.json')['sha256']
 if k=='house':assert sha(movie)==r(H/'Overtones/Print16.json')['sha256']
 total=0
 for i,q in enumerate(doc['shots']):
  assert q['a']==total and q['n']>0
  q['index']=i+1;total+=q['n']
  assert 1<=q['seg']<=len(doc['chapters'])
  mid=q['a']+q['n']//2
  if q['plate']=='new':q['photo']=optical_reference(q['cam'],ledger)
  if q['plate']:
   folder=(NEW if q['plate']=='new'else ORIG)/f"{q['cam']:02d}"
   q['folder']=os.path.relpath(folder,P)
   if folder not in used:framefiles(folder,check,ledger);used.add(folder)
  # Film-strip thumbs come from the encoded film, not from the live geometry.
  stillfile=IMG/f'{k}-{i+1:02d}.jpg'
  pic=still(movie,mid,416,174)
  save(stillfile,jpeg(pic,90),check)
  q['thumbnail']=rel(stillfile)
  ledger[os.path.relpath(stillfile,D)]=sha(stillfile)
 assert total==doc['frames']
 pos={'seven':0,'house':14,'street':1,'ticket':7,'doors':6}[k]
 start=doc['shots'][pos]
 main=still(movie,start['a']+start['n']//2,1920,804)
 file=IMG/f'{k}.jpg';save(file,jpeg(main,95),check)
 ledger[os.path.relpath(file,D)]=sha(file)
 doc['poster']=rel(file)
 return doc
def main():
 a=argparse.ArgumentParser();a.add_argument('--stage',choices=STAGES,default='premiere')
 a.add_argument('--check',action='store_true')
 o=a.parse_args()
 IMG.mkdir(exist_ok=True);LOG.mkdir(exist_ok=True)
 index=STAGES.index(o.stage)
 order=(['seven']if index>=3 else[])+(['doors']if index>=2 else[])+(['ticket']if index>=1 else[])+['street','house']
 ledger={};used=set()
 records=[emit(k,o.check,ledger,used)for k in order]
 info=dict(fps=24,stage=o.stage,records=records)
 file=IMG/'programme.js'
 save(file,('window.PROGRAMME='+encoded(info)+';\n').encode(),o.check)
 ledger[os.path.relpath(file,D)]=sha(file)
 for asset in ['Evening.html','edition/projection.js','edition/projection.css']:
  f=P/asset
  if f.is_file():ledger[os.path.relpath(f,D)]=sha(f)
 ledger['video/evening_room17.py']=sha(Path(__file__))
 result=dict(stage=o.stage,films=len(records),frames=sum(q['frames']for q in records),
     shots=sum(len(q['shots'])for q in records),plates=72*len(used),files=ledger)
 save(LOG/(o.stage+'.json'),(json.dumps(result,ensure_ascii=False,indent=1)+'\n').encode(),o.check)
 print('Evening',o.stage,'frames',result['frames'],'shots',result['shots'],'exposures',result['plates'])
if __name__=='__main__':main()
