"""Half Past Seven / 七点半. Six movements, 48 bars of 4/4.
Every trim is inclusive, from the unlettered camera or Cycles exposure.
No handheld effect, time remapping, optical flow, or simulated 2.5D.
The third number places the scope gate vertically, from 0 to 1.
"""
from pathlib import Path
import hashlib,json,sys,os,argparse,math,subprocess as sp,csv
import numpy as np
os.environ['UCL_HALLS16']='1'
import lecture_cameras15 as A
import lecture_scout15 as scout
from credits15 import CREDITS
from letterpress15 import Frame
from PIL import Image,ImageDraw,ImageOps
D=A.D; J=A.J;V=D/'video';T=D/'tmp/films/Seven';L=A.L/'Seven'
SHOW=V/'Campus/Half Past Seven';TEST=D/'tests/Seven'
TEST.mkdir(exist_ok=True,parents=True);T.mkdir(exist_ok=True,parents=True);L.mkdir(exist_ok=True,parents=True)
FF=A.P.c.FF
BEG=[FF,'-loglevel','error','-xerror','-nostdin','-y']
W=2048;H=858;SIZES=((W,H),(1920,804))
MASTER=V/'Half Past Seven.mp4';POST=SHOW/'七点半.mp4'
SUITE='Evening Bell'
SONG=D/'score'/(SUITE+'.wav')
PART=576;RATE=24;LENGTH=6*PART;SECONDS=LENGTH//RATE
MOTIONS=['After rain|雨后','Under the dome|穹顶之下','The south passage|穿过南院','Over the water|河的那一边',
  'A ticket for tonight|今晚的票','House lights|开场']
CUTS=[
 [(6021,108,.085,12),(6023,54,.57),(6024,36,.32),(6025,81,.02),(6014,63,.35),
  (6012,45,.52),(6016,45,.46),(6017,54,.44),(6026,36,.43),(6031,54,.39)],
 [(6032,45,.58),(6034,54,.55),(6035,45,.50),(6036,36,.42),(6037,90,.63),
  (6041,45,.29),(6044,36,.47),(6043,45,.48),(6046,36,.51),(6047,36,.52),
  (6052,45,.57),(6054,63,.54)],
 [(6061,45,.5),(6062,54,.50),(6063,63,.49),(6065,45,.34),(6067,54,.42),(6071,36,.49),
  (6072,45,.43),(6073,45,.47),(6074,36,.5),(6075,63,.56),(6076,45,.45),(6078,45,.39)],
 [(6081,36,.54),(6082,36,.10),(6083,63,.51),(6085,63,.43),(6086,36,.58),(6087,54,.61),
  (6104,63,.45),(6102,45,.295),(6103,63,.385),(6105,36,.37),(6095,45,.42),(6097,36,.58)],
 [(1,72,None),(6092,45,.16),(2,72,None),(3,72,None),(6056,54,.37),(6057,63,.185),
  (4,72,None),(5,72,None),(6055,54,.52,1)],
 [(6111,27,.44),(6112,36,.56),(6113,36,.47),(6115,63,.104),(6,72,None),(6124,54,.55),(6123,36,.52),
  (7,72,None),(8,72,None),(6126,36,.45),(6127,72,.135,34)]]
# Location strings are shared by the editable place subtitles, edit decision
# list and the social post. A repeated location is intentionally held over
# its sequence of inserts, with the lettering disappearing into the shot.
VENUES={
 6021:'UCL Main Quad|伦敦大学学院 · 主庭院',6023:'The Portico|科林斯柱廊',6024:'The Portico|科林斯柱廊',
 6025:'Wilkins Building|威尔金斯楼',6016:'Grant Museum of Zoology|格兰特动物博物馆',
 6026:'The Portico Steps|柱廊前的台阶',6036:'Donaldson Reading Room|唐纳森阅览室',6034:'Wilkins Dome|威尔金斯穹顶',
 6044:'Physics & Astronomy|物理与天文系',6043:'Harrie Massey Lecture Theatre|马西讲堂',
 6046:'Mathematics, 25 Gordon Street|戈登街 25 号 · 数学系',
 6047:'Mathematics, 25 Gordon Street|戈登街 25 号 · 数学系',6052:'Lower Refectory|校园餐厅',
 6062:'South Gate|高尔街南门',6063:'Malet Place|马利特巷',6073:'Science Library|科学图书馆',
 6075:'Institute of Making|材料库与工坊',6076:'Materials Library|材料库',
 6085:'Institute of Education|教育学院',6086:'Institute of Education|教育学院',
 6097:'The Bartlett|巴特莱特建筑学院',6104:'UCL East, Waterworks River|东校区 · 水厂河',
 6103:'Marshgate, Gaia|马什盖特 · 地球装置',6057:'Japanese Garden|日本花园',6055:'Garden Room|花园厅',
 6111:'Gower Place|高尔坊',6124:'Bloomsbury Theatre|布卢姆斯伯里剧院',6123:'Orchestra pit|乐池',6126:'Wilkins Building|威尔金斯楼',6127:'Main Quad|主庭院',
 1:'Student Centre|学生中心',6092:'Student Centre|学生中心',2:'Student Centre|学生中心',3:'Student Centre|学生中心',
 4:'Jeremy Bentham Room|边沁厅',5:'Jeremy Bentham Room|边沁厅',
 6:'Bloomsbury Theatre|布卢姆斯伯里剧院',7:'Orchestra pit|乐池',
 8:'Stalls, C8|池座 · C 排 8 座'}
def read(p):return json.loads(p.read_text())
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,v,check=False):
 data=json.dumps(v,ensure_ascii=False,indent=1)+'\n'
 if check:assert p.read_text()==data,p
 else:
  k=p.with_suffix(p.suffix+'.incoming');k.write_text(data);k.replace(p)
def identity(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def files():
 return {f.name:sha(f)for f in [Path(__file__),A.RECORD,A.CHECK,A.L/'film_lectures.json']}
def negative(j,n=36):
 base=D/'tmp/films'
 return base/('Interiors/print'if j in (2,4,7)else'C8/cycles/print')/f'{j:02d}/F{n:03d}.png'

def edit(full=False):
 cam=read(A.RECORD);house=read(A.L/'film_lectures.json');sweep=read(A.CHECK)
 assert house['sources']==cam['sources'] and house['edit']==sha(A.RECORD)==sweep['edit']
 assert sweep['samples']==55296 and not sweep['alerts']
 if full:assert A.source_info()==cam['sources']
 stations={item['shot']:item for item in cam['items']}
 safety={item['shot']:item for item in sweep['checked']}
 engine={}
 for g in house['parts']:
  section=[r for r in cam['items'] if r['section']==g['section']]
  for r,v in zip(section,g['engines'],strict=True):
   assert v in ('London016','LondonCamera016')
   engine[r['shot']]=v
 seq=[];seen=set();first=1;group=0;lastsite=''
 for k,part in enumerate(CUTS,1):
  assert sum(r[1]for r in part)==PART,(k,sum(r[1]for r in part))
  for i,t in enumerate(part):
   j,n,y,*start=t
   assert j not in seen and n>0 and n%9==0
   seen.add(j)
   if j<10:
    assert n==72 and y is None
    label=VENUES[j]
    test=A.L/('Tracks/Roll%d.json'%j if j in (2,4,7)else'C8/Edit.json')
    if j in (2,4,7):
     record=read(test);assert record['roll']==j and record['pixel_error']<.02
    else:assert read(test)['frames']==576
    site='Cycles';exe='Cycles';offset=1;section=0
    stamp=sha(test);steps=None;source='Three Interiors'if j in (2,4,7)else'C8'
   else:
    a=stations[j];section=a['section'];exe=engine[j];site=A.stage(section).name
    label=VENUES.get(j,a['label'])
    offset=start[0]if start else 1+(a['end']-n)//2
    assert 0<=y<=1 and offset>=1 and offset+n-1<=a['end']
    assert a['taps']==8 and a['sha256']==sha(A.stage(section)/a['file'])
    assert safety[j]['samples']==a['end']*8 and not safety[j]['contact']
    stamp=a['sha256'];steps=(a['first']+offset-2)*2000
    source=cam['sources'][site]['source']
   if i==0 or site!=lastsite:group+=1
   assert len(label.split('|'))==2 and all(label.split('|')),(j,label)
   seq.append(dict(number=len(seq)+1,section=k,scene=section,shot=j,place=label,begin=first,end=first+n-1,n=n,
                   start=offset,stop=offset+n-1,vertical=y,site=site,engine=exe,take=group,source=source,
                   location_audio=steps,negative=stamp))
   lastsite=site;first+=n
 assert first==LENGTH+1 and len(seq)==len(seen)and set(range(1,9)).issubset(seen)
 assert sum(x['n']for x in seq if x['site']=='Cycles')==576
 return seq
def location_list(seq):
 result=[]
 for r in seq:
  label=r['place']
  if result and result[-1][2]==label:
   result[-1][1]=r['end']
  else:result.append([r['begin'],r['end'],label])
 return result
def contact(x,proof=True):
 j=x['shot']
 if j>10:
  a=sorted((A.W/'scout').glob('LondonCamera-%d-*.png'%j))
  assert len(a)==3,j
  return a[1]
 p=negative(j)
 if p.exists():return p
 assert proof,p
 # Earlier frames are used only for thumbnail inspection of the crop.
 return T.parent/'Interiors'/('TestD'if j==2 else'TestE')/f'{j:02d}/F001.png'
def crop_box(size,y):
 w,h=size
 if y is None:return 0,0,w,h
 hh=2*round((1608*w/3840)/2)
 top=2*round((h-hh)*y/2)
 return 0,top,w,top+hh
def scope(p,vertical,w=350):
 with Image.open(p)as im:
  return im.convert('RGB').crop(crop_box(im.size,vertical)).resize((w,round(w*H/W)),Image.Resampling.LANCZOS)
def proof(seq,sz=297):
 for k in (1,3,5):
  rows=[x for x in seq if x['section']in (k,k+1)]
  w=sz;h=round(sz*H/W)
  b=Image.new('RGB',(4*(w+3),math.ceil(len(rows)/4)*(h+19)),(19,20,18));g=ImageDraw.Draw(b)
  for i,r in enumerate(rows):
   p=contact(r);q=scope(p,r['vertical'],w)
   x=(i%4)*(w+3);y=i//4*(h+19)
   b.paste(q,(x,y))
   g.text((x+5,y+h+2),f"{r['shot']}     {r['n']}f   /   "+r['place'].split('|')[0],fill='#e4d2b9')
  b.save(TEST/f'Gate{k}.jpg',quality=93,subsampling=0)
def sheet(seq,check=False):
 rec=dict(script=files(),title='Half Past Seven',music=SUITE,fps=RATE,seconds=SECONDS,frames=LENGTH,
     cuts=len(seq),labels=len(location_list(seq)),cameras=seq)
 dump(L/'Camera.json',rec,check)
 print(len(seq),'cuts',len(location_list(seq)),'subtitles',seq[-1]['take'],'continuous timecode blocks',LENGTH,'frames')
def test():
 opt=argparse.ArgumentParser()
 for k in ['proof','check','full']:opt.add_argument('--'+k,action='store_true')
 o=opt.parse_args();a=edit(o.full)
 if o.proof:proof(a)
 sheet(a,o.check)
if __name__=='__main__':test()
