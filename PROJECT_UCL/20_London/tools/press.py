"""Proof and publish the London photographic plates.
Run ../../.venv/bin/python -Bu tools/press.py UCL_011 1881 2023 --proof
A separate Cycles process per print releases all unchanged, full-resolution
render buffers. Boxes are for shooting copies only. Sizes are native pixels.
"""
from pathlib import Path
from dataclasses import dataclass,asdict
from PIL import Image,ImageStat
import json,os,sys,math,hashlib,subprocess,time,shlex,argparse,shutil
D=Path(__file__).resolve().parents[1]
# include rooflines and distant returns, invisibles are isolated again in context
WEST='-75:-87:-6:75:58:72'
SKY='-127:-117:-6:155:121:83'
FOOD='-23:22:-8:23:69:23'
CLOISTER='-18:0:-5:54:48:34'
@dataclass
class Card:
 cam:int
 title:str
 en:str
 place:str
 box:str
 sky:str
 frame:int
 distance:float
 guard:float
 ev:float=0.
 ratio:float=16/9
 samples:int=18
 detail:float=.005
 tex:int=2048
 path:int=2
 width:int=3840
CARDS=[
 Card(1881,'四月，主院重开','The West Court in April','main-quad',WEST,'april',284,102,14,0,1350/1012,18,.009,1024),
 Card(1880,'从北草坪上空望向南翼','North Lawn','main-quad',SKY,'april',284,172,18,0,1.5,16,.013,1024),
 Card(1884,'扇形石铺与校庆石','The fan of setts','main-quad',WEST,'overcast',267,55,6,.05,1.5,18,.006,1024),
 Card(1899,'西侧台阶与两口采光井','The two light wells','wilkins-building',WEST,'rain',466,66,9,.27,16/9,16,.007,1024),
 Card(1910,'夏日的南入口','The south entrance','wilkins-building',CLOISTER,'summer',493,84,10,0,1.5,18,.007,1024),
 Card(1911,'暮色中的旱生花园','The dry garden at dusk','main-quad',WEST,'blue',65,53,8,.394,1.5,22,.003,1024),
 Card(1952,'把照片寄回家','Sending a picture','main-quad',WEST,'april',213,68,9,.04,1.5,22,.004,2048),
 Card(1862,'石刻莨苕叶','Acanthus','wilkins-building',CLOISTER,'rain',461,55,9,.16,1.5,24,.0025),
 Card(1876,'风化的壁带','A weathered spray','wilkins-building',WEST,'autumn',467,54,8,.2,1.5,24,.0015),
 Card(2023,'抬头看 Flaxman 内穹顶','Flaxman Gallery','wilkins-building','10','autumn',832,27,9,0,1.,22,.0021),
 Card(2024,'柱廊的倒影','Reflected arches','wilkins-building','10','autumn',832,36,10,0,1.5,22,.003),
 Card(2033,'Donaldson 阅览室的钟','The Donaldson clock','main-library','11','autumn',935,52,9,0,1.5,24,.0028),
 Card(2034,'黄铜与橡木','Oak and brass','main-library','11','autumn',872,47,10,.05,1.5,24,.002),
 Card(2015,'Student Centre 的阶梯','The forum','student-centre','12','autumn',960,62,11,-.17,1.5,20,.0045),
 Card(2003,'在平台上停一停','At the landing','student-centre','12','overcast',998,68,10,-.097,16/9,20,.005),
 Card(1998,'Huntley 的壁炉','The hearth room','the-huntley','13','autumn',1027,35,9,.03,1.5,24,.003),
 Card(1992,'奖杯柜里的银器','Silver behind glass','the-huntley','13','autumn',1053,29,8,.06,1.5,28,.0015),
 Card(1601,'食堂的北天窗','The north oculus','lower-refectory',FOOD,'overcast',901,53,9,0,1.5,26,.004),
 Card(1608,'午餐时间','Lunch service','wilkins-refectory-servery',FOOD,'overcast',905,51,9,0,16/9,24,.003),
 Card(1600,'长桌','Long tables','lower-refectory',FOOD,'summer',952,54,11,0,16/9,22,.004),
 Card(2062,'戈登街，亮灯时分','The blue canopy','bloomsbury-theatre-gordon-street','14','blue',1087,66,12,.08,1.5,22,.004,1024),
 Card(2080,'舞台下的两道弧线','Two curves','bloomsbury-theatre','15','blue',1121,49,11,.119,16/9,26,.002),
 Card(2081,'坐进乐池','In the band','bloomsbury-theatre','15','blue',1137,43,9,.24,16/9,28,.002),
 Card(2089,'摊开的两页乐谱','A two-page score','bloomsbury-theatre','15','blue',1148,36,7,.25,1.5,32,.00025),
 Card(2090,'开演前的弦乐','Strings before the call','bloomsbury-theatre','15','blue',1162,32,8,.23,1.5,26,.001),
 Card(2073,'Waterhouse 的两座塔冠','Two lanterns','cruciform-building','16','blue',1243,115,14,.07,16/9,22,.007,1024),
 Card(2071,'街灯下的十字楼','Waterhouse at dusk','cruciform-building','16','blue',1261,118,14,.2,16/9,22,.007,1024)]
INDEX={c.cam:c for c in CARDS}
def digest(p):
 with open(p,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def inspect(p,cam,width,height):
 with Image.open(p) as im:
  assert im.size==(width,height) and im.mode=='RGB',(im.size,im.mode)
  im.draft('RGB',(356,244));im.thumbnail((512,320))
  grey=im.convert('L');mean=ImageStat.Stat(grey)
  assert mean.stddev[0]>5 and 5<mean.mean[0]<246,(cam,mean.stddev,mean.mean)
  return dict(average=round(mean.mean[0],3),contrast=round(mean.stddev[0],3),
              white=sum(grey.histogram()[254:])/math.prod(grey.size),black=sum(grey.histogram()[:2])/math.prod(grey.size))
def write(p,b):
 q=p.with_suffix('.tmp');q.write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n');q.replace(p)
def run(a):
 output=D/('proofs/printing' if a.proof else 'stills');output.mkdir(parents=True,exist_ok=True)
 if not a.proof and (a.width or a.spp):raise ValueError('Only proof sizes can be overridden')
 doc=json.loads((D/'logs'/(a.src+'.json')).read_text());ref=D.parent/'10_Master_Scenes'/(a.src+'.blend')
 if not ref.exists():ref=D/'tests'/ref.name
 assert digest(ref)==doc['sha256']
 for i in a.ids or INDEX.keys():
  c=INDEX[i]
  w=(a.width or 864) if a.proof else c.width
  spp=(a.spp or 6) if a.proof else c.samples
  tag=('_'+a.tag if a.tag else '')+('_study' if a.proof else '')
  name=f'{a.src}_{i:03d}{tag}';path=output/(name+'.png');index=path.with_suffix('.json')
  cmd=[sys.executable,'-Bu','plates20.py',a.src,str(i),'--folder',str(output.relative_to(D)),
       '--width',str(w),'--ratio',repr(c.ratio),'--spp',str(spp),'--bevel',str(c.detail),
       '--quality',str(c.path),'--radius',str(c.distance),'--guard',str(c.guard),
       '--isolate','--weather',c.sky,'--frame',str(c.frame),'--ev',str(c.ev)]
  if tag:cmd+=['--tag',tag]
  if not a.full:cmd+=['--zone='+c.box]
  # The first plate (2080) was printed with the original catalogue. Keep
  # its complete render identity intact, including the older bay policy.
  if i!=2080:cmd.append('--pair-bays')
  if a.cpu:cmd.append('--cpu')
  if a.proof:cmd+=['--scout']
  else:cmd+=['--print-limit',str(c.tex),'--print-tile','1536']
  if a.show:print(shlex.join(cmd));continue
  source=dict(card=asdict(c),master=a.src,sha256=doc['sha256'],args=cmd[1:])
  if index.exists() and path.exists():
   old=json.loads(index.read_text())
   assert old['key']==source and digest(path)==old['image_sha256'],f'{name} print changed, check before selecting another tag'
   print('Checked',name,flush=True);continue
  if path.exists()or index.exists():raise ValueError('Incomplete print. Use another tag for the retry. '+name)
  if __package__:from .pressure import wait_for_view
  else:from pressure import wait_for_view
  wait_for_view(halt=output/'HOLD')
  if (output/'HOLD').exists():raise SystemExit(58)
  if shutil.disk_usage(D).free<4.3e9:raise SystemExit('Insufficient scratch space')
  start=time.monotonic()
  print(time.strftime('%H:%M:%S'),name,w,'px',spp,'samples',flush=True)
  subprocess.run(cmd,cwd=D,check=True)
  stats=inspect(path,i,w,round(w/c.ratio))
  info=next(json.loads(row)for row in reversed((D/'logs/plates.jsonl').read_text().splitlines()) if json.loads(row)['file']==str(path.relative_to(D)))
  assert info['camera']==i and info['samples']==spp and info['width']==w
  write(index,dict(key=source,image_sha256=digest(path),record=info,quality=stats,seconds=time.monotonic()-start))
  print('Released',path.name,int(time.monotonic()-start),'s',stats,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('src');p.add_argument('ids',type=int,nargs='*',choices=None)
 p.add_argument('--tag',default='');p.add_argument('--proof',action='store_true')
 p.add_argument('--width',type=int);p.add_argument('--spp',type=int);p.add_argument('--full',action='store_true')
 p.add_argument('--show',action='store_true');p.add_argument('--cpu',action='store_true')
 run(p.parse_args())

