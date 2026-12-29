"""Build the three-venue viewing room, using local comparisons only.
Gordon Street, Wilkins, Bloomsbury Theatre. No external requests or source
photography in the finished movies, social kit, materials or public posters.
"""
from pathlib import Path
import json,hashlib,sys,subprocess as sp,os,argparse,collections
R=Path(__file__).resolve().parent
D=R.parent;L=D/'logs';P=D/'proofs/Halls';WORK=D.parent/'17_Exports/London/Workshop'
def read(f):return json.loads(f.read_text('utf8'))
def src(f):return os.path.relpath(f,R)
def sha(f):
 with f.open('rb')as v:return hashlib.file_digest(v,'sha256').hexdigest()
def save(f,body,check):
 if not check:f.write_text(body,encoding='utf-8')
 assert f.read_text('utf-8')==body,f
SITES=[
 ('student16','Student Centre','学生中心','Gordon Street','砖墙、玻璃、石阶与橡木长凳',2604,[2601,2014,2604,2602,2603,2600,2605,2606,2609,2607,2005,2616,2619,2624,2631,2632,2633,2634,2635,2637,2638,2639]),
 ('bentham16','Jeremy Bentham Room','边沁厅','Wilkins Building','拱窗下的讲座与露台边的长桌',2642,[2642,2641,2640,2647,2651,2653,2646,2643,2645,2661,2655,2648,2654,2652]),
 ('theatre16','Bloomsbury Theatre','布卢姆斯伯里剧院','15 Gordon Street','从售票窗到乐池和舞台',2678,[2678,2679,2670,2674,2694,2675,2677,2680,2080,2084,2088,2090,2671,2673,2051,2696,2697,2698,2699])]
HINT={
 2051:('琴键旁','从琴键看向谱架和台口。乐谱按本项目的配乐制作。'),
 2604:('阶梯与天窗','看人坐下后的台阶尺度，以及透过高窗落到混凝土上的光。'),
 2602:('檐下入口','转过门斗，玻璃前的直棂与室内水平扶手在视野里交叠。'),
 2603:('从门厅向里看','入口、通道、大阶梯依次出现。'),
 2616:('工作台','从显示器边缘看过去，比较桌面的高度和座椅间距。'),
 2619:('回看阶梯','学生沿长凳落座，通道留在中间。'),
 2631:('走进大阶梯','从前厅看六层木座台阶，两侧是悬梯和小组座椅。'),
 2632:('林荫下的正门','石面立柱之间，双层高的玻璃隔着街道映出对面的建筑。'),
 2633:('门楣字样','从戈登街抬头看主入口。'),
 2634:('沿街走近','从斜向看三组折面玻璃与藏在女儿墙后面的锯齿形屋顶。'),
 2635:('折面与窗棂','从较高的位置看横向分格、竖向金属构件和玻璃折面。'),
 2637:('橡木和拉丝金属','木扶手和中心支架的收口。'),
 2638:('从下层向上','从靠近踏步的位置看连接各层的路径。'),
 2639:('上层连桥','天窗下面，栏杆的细柱和木扶手在顶层汇合。'),
 2640:('露台侧拱窗','几何开口穿过旧墙，白色窗格和窗台从两侧都可见。'),
 2641:('从讲台回望','从前排到出口，看看座椅排布和浅碗灯的间距。'),
 2642:('从侧廊望向讲台','浅色木地板、活动座椅和黑色讲台组成一场讲座的布置。'),
 2647:('走进边沁厅','沿着中间过道找到对面的讲台。'),
 2651:('观众席后排','比较不同位置的座壳、椅脚和地板反光。'),
 2653:('活动桌','展会和讲座可以换不同的布置。此处是其中一种想象。'),
 2654:('椅背与提手孔','查看座椅的厚度、弧度和排列。'),
 2675:('通往池座','看门上方的指示、扶手和入口的灯。'),
 2677:('楼座正中','池座的弧线在挑台底下折回。'),
 2679:('楼座俯瞰','从高处看台口和乐池之间的高差。'),
 2080:('乐池全景','舞台钢琴前方留出独立的乐池，下沉空间可以进入。'),
 2084:('键盘与谱架','乐器为这部影片的配器场景，实际演出可以重新布置。'),
 2088:('从上方望向乐池','台沿下方有谱架、乐器和座椅，前排座椅顺着舞台展开。'),
 2090:('弦乐声部','弦乐器与琴盒为演出布置，位置可以更换。')}
def references(validate=True):
 data={}
 for i,file in enumerate(('student16_refs','bentham16_references','theatre16_views')):
  pack=read(R/(file+'.json'))
  for row in (pack['references']if i==0 else pack):
   g=row['camera'];photo=D/row['photo']
   if validate:assert photo.is_file(),photo
   code=sha(photo) if validate else row['sha256']
   assert row.get('sha256',code)==code
   note=row.get('notes',row.get('caption',''))
   cap=row.get('limits',row.get('limit',row.get('note','')))
   data[g]=dict(venue=i,path=src(photo),sha=code,url=row['url'],title=row.get('title',row.get('label')),
           credit=row.get('credit',row.get('source',''))+((' · p. '+str(row['page']))if 'page'in row else''),
           copy=note,limit=cap)
 return data
def series():
 refs=references();extra=[]
 for i,(key,name,zh,place,idea,hero,items)in enumerate(SITES):
  ordered=[k for k,r in refs.items()if r['venue']==i]+items
  extra.append(list(dict.fromkeys(ordered)))
 return extra
def ids(where):
 pics=series();allcam=[k for keys in pics for k in keys]
 if where=='pair':return allcam
 if where=='print':return list(dict.fromkeys([2601,2602,2604,2605,2606,2619,2631,2632,2633,2634,2638,2639,2642,2641,2640,2645,2646,2653,2678,2679,2670,2674,2694,2080,2084,2090,2051,2696,2697,2698,2699]+list(references())))
 if where=='night':return [2601,2604,2605,2642,2641,2645,2670,2674,2678,2679,2080,2084,2699]
 raise KeyError(where)
def jobs():
 a,b,c=[' '.join(map(str,ids(k)))for k in ('pair','print','night')]
 return [f'fronts/venues16_test.py proofs/Halls/Pair {a} --width 1600 --samples 7'+v for v in ('',' --old')]+[
   f'fronts/venues16_test.py proofs/Halls/Metal {b} --width 3840 --samples 9',
   f'fronts/venues16_test.py proofs/Halls/Evening {c} --width 3840 --weather 2 --samples 9']
def verify_views(tag,source,master):
 data=read(source/(tag+'-verified.json'));cfg=data['settings'];which=tag[:3]
 assert cfg['lens']==master and cfg['master']==read(L/('UCL_'+which+'.json'))['sha256']
 assert str(cfg['width'])==tag.split('-')[-1]and tag.split('-')[1]=='w'+str(cfg['weather'])
 out={}
 for k,r in data['images'].items():
  p=source/r['path'];code=sha(p)
  assert code==r['picture']
  out[int(k)]=dict(file=src(p),matrix=r['matrix'],sha256=code)
 return out
def build(check,screen=None):
 refs=references();scene=read(L/'UCL_016.json');key=scene['sha256'];info=scene['street_studies']
 low=D/screen if screen else P/'Pair'
 q=960 if screen else 1600
 left,right=[verify_views(f'{i}-w0-{q}',low,key)for i in ['015','016']]
 high={}if screen else verify_views('016-w0-3840',P/'Metal',key)
 eve={}if screen else verify_views('016-w2-3840',P/'Evening',key)
 cycles={}
 if not screen:
  for f in (P/'Cycles').glob('Three Halls *.json'):
   item=read(f);k=int(item['camera']);png=f.with_suffix('.png')
   assert item['width']==3840 and item['height']==2160 and sha(png)==item['sha256'],f
   cycles[k]=dict(path=src(png),samples=item['samples'])
 panels=[];confirmed=[]
 for i,((tag,en,zh,street,hint,hero,main),rows)in enumerate(zip(SITES,series(),strict=True)):
  volume=info['fronts.'+tag];angles=[]
  for k in rows:
   if screen and (k not in left or k not in right):continue
   assert left[k]['matrix']==right[k]['matrix']
   for library in [high,eve]:
    if k in library:assert library[k]['matrix']==right[k]['matrix']
   c=scene['cameras'][str(k)];ref=refs.get(k)
   if ref:confirmed.append(k)
   title,body=HINT.get(k,(c['name'].split(' | ')[-1].split(' • ')[-1],''))
   if ref:title,body=ref['title'],ref['copy']
   angles.append(dict(id=k,name=title,caption=body,source=ref,trace=cycles.get(k),old=left[k]['file'],now=right[k]['file'],
      day=high.get(k,{}).get('file'),eve=eve.get(k,{}).get('file'),lens=round(c['lens'],2)))
  assert any(a['id']==hero for a in angles)
  glb=WORK/(volume['collection'].split(' / ')[-1].strip()+'.glb')
  assert glb.is_file(),glb
  solid=WORK/'Three Halls'/(en+'.glb')
  exhibit=D/'sections/Halls.html'
  local=WORK/'Viewfinder'/(en+'.blend')
  if not screen:assert sha(local)==read(L/'Halls16/Cases16.json')[local.name]['sha256']
  if not screen:
   rec=read(L/'Whole16.json')['files'][solid.name]
   assert sha(solid)==rec['sha256'] and exhibit.is_file()
  panels.append(dict(en=en,zh=zh,street=street,intro=hint,cover=hero,views=angles,
       solid=src(solid)if solid.is_file()else None,case=src(local)if local.is_file()else None,
       exhibit=src(exhibit)+'#'+['student','bentham','theatre'][i] if exhibit.is_file()else None,
       cameras=len(volume['installed_cameras']),faces=volume['polygons'],work=src(glb),info=tag+'.md'))
 if not screen:
  assert set(confirmed)==set(refs) and set(left)==set(right)==set(ids('pair'))
  assert set(high)==set(ids('print'))and set(eve)==set(ids('night'))
 show=None
 booklet=L/'Halls16/Overtones/Book16.json'
 if not screen or booklet.is_file():
  page=read(booklet);ac=read(booklet.with_name('Ears16.json'))
  assert sha(booklet.with_name('Ears16.json'))==page['ear']and len(ac['takes'])==7
  for name,sig in {**page['art']['images'],**page['contents'],page['kit']:page['sha256']}.items():
   where=D/('score'if name.endswith('.m4a')else 'video/Campus')
   assert sha(where/name)==sig
  show=dict(starts=page['starts'],takes=ac['takes'],booklet=sha(booklet))
 item=dict(master=key,show=show,sections=panels,pairs=len(confirmed),width=q)
 script='window.ROOMS='+json.dumps(item,ensure_ascii=False,indent=1)+';\n'
 dest=R/'three16.data.js';save(dest,script,check)
 docs=[R/'Three Halls.html',R/'three16.js',R/'three16.css',dest]
 record=dict(sha256=key,angles=ids('pair'),photos=confirmed,cycles=sorted(cycles),images=len(high),evening=len(eve),files={f.name:sha(f)for f in docs})
 if not screen:save(L/'HallsGallery16.json',json.dumps(record,indent=1)+'\n',check)
 print('Catalogued',len(confirmed),'original views and',sum(len(j['views'])for j in panels),'paired 3D views;',len(high),'day,',len(eve),'evening prints')
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--test');ap.add_argument('--jobs',action='store_true');ap.add_argument('--check',action='store_true')
 opts=ap.parse_args()
 if opts.jobs:print(json.dumps(jobs()))
 else:build(opts.check,opts.test)
