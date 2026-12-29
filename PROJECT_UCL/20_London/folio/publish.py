"""Offline bilingual screening room. Run this after printing.
All contact prints derive from the real films or the signed photographic ledger.
No remote player, telemetry, service worker, web server or external type is used.
"""
from pathlib import Path
import json,hashlib,subprocess,sys,re,time,argparse,math,os
from PIL import Image
import imageio_ffmpeg
D=Path(__file__).resolve().parent.parent
F=D/'folio';C=F/'covers';C.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(D/'tools'))
from press import INDEX
ff=imageio_ffmpeg.get_ffmpeg_exe()
FILMS=[
 ('shower','After the Shower','雨过之后',11.314,
 '一场雨后，从纪念石上的水珠穿过庭院，走进图书馆与剧场，天黑时回到高尔街。','From drops on the foundation stone through the library and the theatre, back to Gower Street at dusk.',
 'Blender Cycles','Borrowed Light'),
 ('call','Before the Call','开演之前',22.48,
 '剧场还没开门。排椅撤去，升降台下降，空乐池逐渐有了声音。','Before the house opens, two rows give way to the lift and an empty pit fills with sound.',
 'Blender Cycles','Before the Call'),
 ('fields','Weather in the Quad','庭院的天气',27.1,
 '从清晨的入射短波、午间的绕流到午后的表面温度。三段使用同一份庭院几何。','Sun on the paving, wind around the colonnade and the afternoon warmth of stone. Three computations on one courtyard.',
 'Metal','The Weatherglass'),
 ('walk','Gower to Donaldson','从街道到书桌',97.56,
 '从高尔街进门，登上台阶，穿过 Flaxman Gallery，一镜走进 Donaldson 阅览室。','A continuous walk from Gower Street, through the Portico and Flaxman Gallery to the Donaldson Reading Room.',
 'Metal',''),
 ('bedford','From Bedford Way','从贝德福德路起飞',43.9,
 '从教育学院到戈登广场，沿屋顶掠过剧场和主楼。','From the Institute of Education and Gordon Square to the roofs of the theatre and the Wilkins Building.',
 'Metal','College Air'),
 ('orbit','Above the College','穹顶上方',24.7,
 '沿主院上空绕行，到翼楼背后看这组建筑如何嵌入街区。','Circle the court and look beyond the wings to the streets behind them.',
 'Metal','Borrowed Light'),
 ('day','One Day','九月的一天',33.57,
 '同一段轨道，太阳从早晨移到傍晚，树影从铺石上走过。','An accelerated September day, with moving shadows across the paving.',
 'Metal','Meridian'),
 ('turn','On the Steps','站在台阶上',5.13,
 '在柱廊回望高尔街和十字楼。','Turn from the Portico towards Gower Street and the Cruciform Building.',
 'Metal',''),
 ('east','The Two Atria','两座中庭',42.8,
 '来到东校区，从一座中庭走向另一座。','Walk between the two atria on the Stratford campus.',
 'Metal',''),
 ('thornton','Waterworks River','沿河而行',34.93,
 '在东伦敦沿河行至桑顿街桥。','Walk the river edge at Thornton Street Bridge in east London.',
 'Metal','')]
CATS={'Court':('主庭院','Main Quad'),'Study':('教学与阅读','Study'),'Life':('学生生活','Student life'),'Theatre':('剧场','Theatre'),'City':('街区','Streets')}
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rel(p):
 return os.path.relpath(p,D)
def read(p):return json.loads(p.read_text())
def atomic(p,v):
 t=p.with_name('~'+p.name);t.write_text(v,encoding='utf8');t.replace(p)
def jpg(src,slug,w=1280,seek=None,h=0):
 # Preserve the original colour interpretation of the embedded video.
 dst=C/(slug+'.jpg')
 key=fp[src] if src in fp else fp.setdefault(src,sha(src))
 recipe=[key,w,h,seek]
 if dst.exists() and cache.get(slug)==recipe:return rel(dst)
 opts=[] if seek==None else ['-ss',str(seek)]
 filt=f'scale={w}:-2:flags=lanczos'
 if h:filt=f'crop=iw:{h},'+filt
 code=[ff,'-hide_banner','-loglevel','error','-y','-threads','1','-filter_threads','1',*opts,'-i',str(src),'-frames:v','1','-vf',filt,'-an','-q:v','2','-pix_fmt','yuvj444p','-update','1',str(dst)]
 subprocess.run(code,check=True)
 assert dst.exists() and Image.open(dst).size[0]==w
 cache[slug]=recipe
 return rel(dst)
def stream(path):
 x=subprocess.run([ff,'-hide_banner','-i',path],capture_output=True,text=True).stderr
 d=re.search(r'Duration: (\d+):(\d+):([.\d]+)',x);assert d,path
 sec=float(d[3])+int(d[2])*60+int(d[1])*3600
 res=re.search(r'Video: .+? (\d{3,4})x(\d{3,4})',x);assert res and 'Audio: ' in x
 chapters=[[float(t),n.strip()]for t,n in re.findall(r'Chapter #[^\n]*?start ([.\d]+),[^\n]+\n\s*Metadata:\s*title\s*:\s*([^\n]+)',x)]
 return round(sec,3),[int(res[1]),int(res[2])],chapters
def captions(p):
 if not p.exists():return []
 src=p.read_text().replace('\r','')
 def ts(t):
  h,m,s=map(float,t.split(':'));return round(h*3600+m*60+s,3)
 return [[ts(st),ts(en),n.strip()]for st,en,n in re.findall(r'([0-9:.]+) --> ([0-9:.]+)\s*\n([^\n]+)',src)]
def reel(a):
 movies=[]
 for i,(slug,name,cn,seek,zh,en,engine,music) in enumerate(FILMS):
  p=D/'video'/(name+(' 4K' if i>=2 else '')+'.mp4')
  proof=False
  if not p.is_file():
   if not a.preview:raise FileNotFoundError(p)
   if i>=2:continue
   p=D/'video'/['04-Wilkins.mp4','dress-1-72.mp4'][i];proof=True
   if i==1:
    if (D/'video/Inside the Theatre.mp4').exists():
     p=D/'video/Inside the Theatre.mp4';seek=16.12
    elif (D/'video/dress-1-432.mp4').exists():
     p=D/'video/dress-1-432.mp4';seek=16.12
    else:seek=1.92
  sec,size,chapters=stream(p)
  if i==1 and p.name not in ('dress-1-432.mp4','dress-1-72.mp4'):
   zh+=' 默认立体声。支持切轨的播放器还可选剧场 5.1。'
   en+=' Stereo with an alternate 5.1 theatre mix.'
  if not proof:
   assert size==([1920,1080]if i<2 else [3840,2160]),(p,size)
   if i<2:assert abs(sec-[60,42][i])<.051,(p,sec)
  art=jpg(p,slug,1920 if i<3 else 1248,min(seek,max(.1,sec-.6)),[816,960,0][i]if i<2 and size[1]==1080 else 0)
  cc=[captions(p.with_suffix('.'+l+'.vtt')) for l in ('zh','en')]
  if cc[0] and cc[1] and len(cc[0])==len(cc[1]):
   chapters=[[r[0],r[2],q[2]]for r,q in zip(*cc)]
  else:chapters=[[t,n,n]for t,n in chapters]
  movies.append(dict(id=slug,art=art,name=name,cn=cn,music=music,zh=zh,en=en,sec=sec,size=size,format=engine,
        file=rel(p),hash=fp[p],chapters=chapters,proof=proof))
 return movies
def prints(a):
 plates=[];by={}
 for index in sorted((D/'stills').glob(a.source+'_*.json')):
  q=read(index)
  if 'record'not in q or 'image_sha256'not in q:continue
  r=q['record'];p=D/r['file'];k=r['camera']
  assert p.exists() and fp.setdefault(p,sha(p))==q['image_sha256']
  assert q['key']['master']==a.source and r['width']>=3840
  by[k]=(p,r,q['key']['card'])
 for k,c in INDEX.items():
  if k not in by:continue
  p,r,card=by[k];category='Theatre' if 2051<=k<=2064 or k>=2080 else 'City' if k>=2070 else 'Study' if 2000<=k<=2039 else 'Life' if 1600<=k<=1612 or 1990<=k<=1999 else 'Court'
  plates.append(dict(id=k,cat=category,file=rel(p),art=jpg(p,'plate-'+str(k),1120),size=[r['width'],r['height']],
   weather=r['weather'],engine=r['engine'],name=card['en'],cn=card['title'],lens=round(r['lens'],1),place=card['place'],hash=fp[p]))
 if a.preview and len(plates)<6:
  for k,file in [(1881,'proofs/StageD_1881.png'),(1998,'proofs/Rain21_neg13_1009_public.png'),(2015,'proofs/Rain21_neg12_0955_public.png'),(2080,'tests/PitB_2080.png'),(2081,'tests/PitB_2081.png'),(2071,'proofs/Rain21_neg16_1225_cruciform.png')]:
   if k in by:continue
   c=INDEX[k]
   plates.append(dict(id=k,cat='Court' if k==1881 else 'Study' if k==2015 else 'Life' if k==1998 else 'City' if k==2071 else 'Theatre',file=file,art=file,size=list(Image.open(D/file).size),weather=c.sky,engine='Cycles · test',name=c.en,cn=c.title,lens=None,place=c.place))
 if not a.preview:assert len(plates)>=12
 return plates
def waveform(p):
 # 256 RMS bars from the actual two-channel mix.
 import array
 pcm=subprocess.check_output([ff,'-threads','1','-loglevel','error','-i',p,'-ac','1','-ar','4000','-f','s16le','-'])
 q=array.array('h',pcm)
 l=len(q);vals=[]
 for i in range(256):
  z=q[i*l//256:(i+1)*l//256];vals.append((sum(x*x for x in z)/len(z))**.37)
 return [round(100*v/max(vals))for v in vals]
def records():
 for score,style in [('Borrowed Light',['雨过之后','After the Shower']),('Before the Call',['开演之前','Theatre']),('The Weatherglass',['庭院的天气','Weather in the Quad']),('Meridian',['九月的一天','One Day']),('College Air',['从贝德福德路起飞','From Bedford Way'])]:
  p=D/'score'/score
  yield dict(title=score,about=style,audio=rel(p.with_suffix('.m4a')),midi=rel(p.with_suffix('.mid')),master=rel(p.with_suffix('.wav')),bars=waveform(p.with_suffix('.wav')))
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--source',default='UCL_011');parser.add_argument('--preview',action='store_true')
 parser.add_argument('--current',action='store_true',help='Publish the available selections under London.html with a preview label')
 a=parser.parse_args();fp={}
 installed=D/'London.html'
 if a.current and a.preview and installed.exists()and '"preview":false' in installed.read_text():
  raise FileExistsError('The final collection is already installed')
 f=F/'frames.json';cache=read(f)if f.exists()else {}
 street=a.source
 for master in ('UCL_012','UCL_013'):
  if (D/'fronts'/(master+'.md')).is_file() and (D.parent/'10_Master_Scenes'/(master+'.blend')).is_file():
   west=read(D/'logs'/(master+'.json'))
   walk=read(D/'logs'/(master+'_walk.json'))
   motion=read(D/'logs'/(master+'_motion.json'))
   assert west['sha256']==walk['sha256']==motion['sha256']
   assert not (walk['events'] or motion['flags'])
   street=master
 data=dict(street=street,movies=reel(a),plates=prints(a),categories=CATS,scores=list(records()),source=a.source,preview=a.preview)
 atomic(f,json.dumps(cache,indent=1))
 x='const PROGRAM = '+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';\n'
 page=(F/'layout.html').read_text().replace('/*PROGRAM*/',x).replace('/*SCREEN*/',(F/'screen.js').read_text()).replace('/*STYLE*/',(F/'house.css').read_text())
 output=D/('London-preview.html' if a.preview and not a.current else 'London.html')
 if a.preview:
  if not (D/'README.md').is_file():page=page.replace('href="README.md"','href="Explore/Start.html"')
  page='\n'.join(s for s in page.split('\n')if not (s.strip().startswith('["') and '","'in s and s.strip().endswith('"],')and ('"Rebuild.md"'in s and not (D/'Rebuild.md').is_file() or '"../17_Exports/London/Workshop/Wilkins.blend"'in s and not (D.parent/'17_Exports/London/Workshop/Wilkins.blend').is_file())))
 atomic(output,page)
 if output==installed:
  theatre=D/'stage/index.html'
  layout=theatre.read_text().replace('../London-preview.html','../London.html')
  if (D/'video/Before the Call.mp4').is_file():
   layout=layout.replace('aria-pressed="false" hidden>看成片</button>','aria-pressed="false">看成片</button>')
   layout=layout.replace('../video/Inside%20the%20Theatre.mp4','../video/Before%20the%20Call.mp4').replace('../video/dress-1-72.mp4','../video/Before%20the%20Call.mp4').replace('../video/dress-1-432.mp4','../video/Before%20the%20Call.mp4').replace('片头样片','短片')
  elif (D/'video/Inside the Theatre.mp4').exists():
   layout=layout.replace('../video/dress-1-72.mp4','../video/Inside%20the%20Theatre.mp4').replace('../video/dress-1-432.mp4','../video/Inside%20the%20Theatre.mp4')
  elif (D/'video/dress-1-432.mp4').exists():
   layout=layout.replace('../video/dress-1-72.mp4','../video/dress-1-432.mp4')
  for resource in ('desk.js','theatre.css'):
   import re
   layout=re.sub(re.escape(resource)+r'\?v=[0-9a-f]+',resource+'?v='+sha(theatre.parent/resource)[:8],layout)
  if layout!=theatre.read_text():atomic(theatre,layout)
 print(output,len(data['movies']),'films',len(data['plates']),'stills',len(data['scores']),'scores',flush=True)

