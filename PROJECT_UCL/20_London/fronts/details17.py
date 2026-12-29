"""Build the local catalogue of four full-scene studies and previous prints.
The shapes are current raw raster sizes. No sharpening or stretching of the
originals. Only the contact-strip thumbnails are scaled by this script.
"""
import argparse,hashlib,io,os,json
from pathlib import Path
from PIL import Image,ImageOps
F=Path(__file__).resolve().parent
D=F.parent;P=D.parent
STUDIO=P/'17_Exports/London/Workshop'
H=D/'logs/Halls16'
OUT=D/'proofs/Halls';SMALL=D/'tests/Prints17';FIRST=D/'tests/Forum16'
NAME='Details';PAGE=F/(NAME+'.html')
CAT=F/'details-index.js';CACHE=OUT/'Details'
PREV={3001:('Viewfinder',2702,'从新机位重拍，视点和焦距也有调整'),3109:('Viewfinder',2705,'沿用原来从露台看入室内的机位'),3203:('Horseshoe',2807,'沿用原来横看池座的机位')}
# Workprints are strictly temporary and never credited with the negative
# dimensions. The final book is selected exclusively from 16 bit PNGs.
ROUGH={3001:FIRST/'Mezzanine 3001 H.png',**{j:FIRST/f'{j}-G.png' for j in range(3002,3007)},
  **{j:SMALL/f'{j}-{s}.png' for j,s in [(3101,'C'),(3102,'A'),(3107,'F'),(3108,'F'),(3109,'E'),(3201,'H'),(3202,'I'),(3203,'G'),(3204,'C'),(3205,'F'),(3206,'F'),(3207,'F'),(3208,'E'),(3209,'D'),(3210,'F')]}}
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sig(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rel(p):
 assert p.is_file()and p.resolve()==p,p
 return Path(os.path.relpath(p,F)).as_posix()
def publish(p,blob,test=False):
 if test:
  assert p.is_file()and p.read_bytes()==blob,p
 elif not p.is_file()or p.read_bytes()!=blob:
  t=p.with_suffix(p.suffix+'.pending');t.parent.mkdir(parents=True,exist_ok=True)
  t.write_bytes(blob);t.replace(p)
def jsonblob(r):return (json.dumps(r,ensure_ascii=False,indent=1)+'\n').encode()
def chapters():
 t=read(F/'terrace17.json');arc=read(F/'bentham16_arc.json')
 q=read(D/'tests/HouseReview17/CircleCamera.json')['sources']
 return [
  dict(code='Mezzanine',name='Student Centre',cn='学生中心',en='Mezzanine',count=6,
   lead='楼梯在中间停下来，给坐下的人留出了一排木台。',
   detail='楼梯有 21 级。先走九级，经过平台，再走十二级到达夹层。俯视时，可以沿扶手找到两段楼梯的接缝。',
   basis='两段梯的比例取自建筑师的平面与剖面。家具、人物与日光是一次想象的午间场景。',
   routes=[99,100,1159],movement='在 Blender 里播放第 1 至 72 帧，两人从夹层走下台阶。初始画面停在第 36 帧。',
   plate=3001,compare=3001,ref=[['建筑师的平面图',read(F/'forum_plan16.json')['source']],['建筑师的剖面图',read(F/'forum_section16.json')['source']]]),
  dict(code='Windows',name='Jeremy Bentham Room',cn='边沁厅',en='High Windows',count=9,
   lead='在第一排坐下，窗框里多出了对面的一栋楼。',
   detail='厅内八道拱跨中，一跨由升降机围护封住。往露台走，砖石开口、对面楼层和人影会在扇形窗里交换位置。',
   basis='内拱有两道能从历史活动照片中辨认，其余六道据此推定。露台台阶与树池的位置仍有估计成分。',
   routes=[95,119,1056,1122,1123],movement='在 Blender 里播放第 1 至 72 帧，可分别查看厅内五位听众和露台上的八人。',
   plate=3108,compare=3109,ref=[['厅内活动照片',arc['source']],['Wilkins Terrace',t['project']],['当代布置',arc['modern']]]),
  dict(code='Circle',name='Bloomsbury Theatre',cn='剧院 · 乐池',en='Circle Slips',count=10,
   lead='从最后一排到指挥台，中间隔着一道亮起的弧线。',
   detail='楼座左右各有九级下降。台口的钢琴下方是打开的乐池，两个升降台分别伸到舞台下方和观众席前。',
   basis='音乐会布置保留 497 席。场馆参考照片中另有投影和访谈椅。近处座排、侧廊标高与音响吊点仍是估计。',
   routes=[114,115,1213,1215],movement='在 Blender 的大纲视图中搜索 Pivot，绕 Z 轴可小幅转动 24 个侧座。此工程只保留一个时间点。',
   plate=3202,compare=3203,ref=[['楼座照片',q[1]['url']],['池座照片',q[2]['url']],['座椅指南',q[3]['url']],['楼层图',q[4]['url']]]),
  dict(code='Panel',name='Bloomsbury Theatre',cn='剧院 · 常规',en='House Lights',count=6,
   lead='把前两排放回来，C 排和舞台之间多了四十八把椅子。',
   detail='一号升降台停在舞台高度，二号台升到池座的地坪。拖动分界线，比较访谈和音乐会两种布置。',
   basis='幕布的边缘和两把椅子从一幅场馆照片反推。照片只拍到部分幕布。D 排靠背与实景有明显差异，升降台停靠标高也是估计。',
   routes=[114,115,1213,1215],movement='这是常规布置的独立静态工程。在这里打开乐池对照只切换同一机位的两张渲染，不会操作升降设备。',
   plate=3303,compare=3303,ref=[['官方照片',q[1]['url']],['升降台与投影',read(D/'tests/HouseReview17/Sound.json')['source'].split('#')[0]+'#page=7'],['座椅指南',q[3]['url'].split('#')[0]+'#page=1']])]
ROUGH.update({k:SMALL/f'{k}-{v}.png'for k,v in [(3301,'D'),(3302,'C'),(3303,'C'),(3304,'D'),(3305,'D'),(3306,'B')]})

COPY={
3001:('午后的大阶梯','沿木扶手向上看，楼梯中间有一段平地。穿过两层玻璃，能看到夹层后面的栏杆。'),
3002:('两道扶手之间','站在挑空上方，两道楼梯的方向连成了一条直线。'),
3003:('折上去的光','转角处的铜件把扶手和清水混凝土分开。抬头，另一部楼梯横穿过画面。'),
3004:('还有一个空位','三本书、一只杯子、一台打开的电脑。橡木长凳一直延伸到扶手转弯的地方。'),
3005:('走下夹层','跟着两个人回到入口。顺着扶手一路向下，玻璃门外正好有人经过。'),
3006:('从戈登街进来','刚进门，从楼梯的一角向上望。能看到长凳收边和夹层的灯带。'),
3101:('拱下的座席','从听众席一侧看过去，内拱与外面的扇形窗相互错开，日光落在靠背上。'),
3102:('站上讲台','面对听众席，抬头看吊杆上的乳白色灯罩。机位与《一张票》第四镜中段对应。'),
3103:('窗边的一道空隙','站在拱脚和窗台之间。木桌贴着墙走，到柱子旁边留出一小段空隙。'),
3104:('曲木和钢管','避开椅背的遮挡，从靠背的开孔、椅脚和相邻座排之间看向讲台。'),
3105:('遗落在窗边的票','这张虚构的音乐会票先落在学生中心的长凳上，又出现在讲堂窗边。'),
3106:('在书摊旁边','升降机围护占住了一跨。沿墙边的桌子向上看，拱脚还留在原位。'),
3107:('走到 Wilkins Terrace','从浅色石阶看对面的一列竖窗。远端开口的方向通往 Gordon Street。'),
3108:('开讲前几分钟','座位还没坐满。有人低头，有人回头，第一排安静地对着讲台。'),
3109:('从露台往里看','站在门外，让视线从砖缝、辐射状窗棂穿过玻璃，落在讲堂里的一排椅子上。'),
3201:('弧线转弯的地方','视线沿着黄铜扶手绕过池座，在最远处接上三段逐级下降的侧廊。'),
3202:('最后一排','E 排的端板下方是空的。看过道对面，扶手每隔几级就会平缓下来。'),
3203:('一排接着一排','走到池座中央。黑色包边、铰链和绒面分开受光，远处的两道门缩在楼座下。'),
3204:('台口的另一层','从侧面俯看。舞台地板在琴凳前收住，下一层才能看到谱架和乐器。'),
3205:('演出还没开始','从楼座中轴看过去，敞开的琴盖反出一片金色，乐池藏在钢琴下方。'),
3206:('面对观众席','回到舞台，仰头看挑出的楼座。镶在护墙里的小灯沿木饰面转过一圈。'),
3207:('C 排八座','票根旁的穿孔可以数清。和《一张票》里的最后一个镜头共用这处座席。'),
3208:('弦乐手的视线','目光越过打开的琴盒和小谱灯，能看到隔音屏后面的鼓。'),
3209:('两段升降台','从上方辨认接缝。指挥台在前，键盘在台唇下，楼梯落在乐池右侧。'),
3301:('第八页的光','在 E 排一端，透过两段黄铜护栏和一排排椅背，看一场还没开始的谈话。'),
3302:('在同一个位置','这台相机留在 3202 的原位。打开对照，台上的钢琴变成两把橙色扶手椅，身旁的 E 排依然在原地。'),
3303:('前排是怎样消失的','左边的乐池里有大提琴和指挥谱。拖动分界线，让第二段平台和前两排座位出现在原处。'),
3304:('两个人的舞台','两把弧背椅略微朝向对方。桌面从中间露出一线浅色，蓝光落在地板上。'),
3305:('台上的视线','从圆桌旁回望，视线越过 A 排，向后抬升到最后一排。'),
3306:('台口一端','前两排椅背顺着舞台弯下去，椅脚固定在可以升降的灰色台面上。'),
3210:('指挥台','视线越过两盏谱灯，正对隐藏在台口下方的键盘。')}
ORDER=[[3001,3006,3003,3002,3004,3005],[3108,3101,3104,3102,3106,3103,3105,3107,3109],
       [3202,3201,3203,3207,3205,3204,3209,3208,3210,3206],[3303,3301,3302,3304,3305,3306]]
def plate(pic,meta=None):
 assert pic.is_file(),pic
 with pic.open('rb')as s:
  assert s.read(8)==b'\x89PNG\r\n\x1a\n';s.seek(24);bits,typ=s.read(2)
 assert typ in (2,6),pic
 with Image.open(pic)as im:w,h=im.size
 hsh=sig(pic)
 if meta:assert hsh==meta.get('image',meta)['sha256'],pic
 return dict(image=rel(pic),w=w,h=h,depth=bits,sha=hsh,bytes=pic.stat().st_size)
def thumbnail(pic,r,key,test):
 t=CACHE/(str(key)+'-'+r['sha'][:10]+'.jpg')
 with Image.open(pic)as im:
  im=ImageOps.fit(im.convert('RGB'),(272,184),method=Image.Resampling.LANCZOS)
  out=io.BytesIO();im.save(out,'JPEG',quality=91,subsampling=0,optimize=True)
 publish(t,out.getvalue(),test)
 r['small']=rel(t)
def old(i,w,h):
 if i not in PREV:return
 sub,pre,note=PREV[i];base=OUT/sub/(sub+' '+str(pre)+'.png')
 m=plate(base,read(base.with_suffix('.json')))
 assert max(m['w'],m['h'])==3840 and m['depth']==16 and abs(m['w']/m['h']-w/h)<.0047,(i,w,h,m)
 return dict(m,label=sub+' · '+str(pre),note=note)
def selected(number,key,mode):
 final=OUT/key/(key+' '+str(number)+'.png')
 if mode=='draft':return ROUGH.get(number)
 if mode=='pilot':return (FIRST if key=='Mezzanine'else SMALL)/(key+' '+str(number)+' L.png')
 return final if final.exists() else None


def catalogue(mode,check):
 body=dict(mode=mode,sets=chapters(),total=0,compares=0)
 for s,order in zip(body['sets'],ORDER):
  key=s['code'];report=H/(key+'.json');r=read(report)
  path=STUDIO/r['file']
  assert path.stat().st_size==r['bytes']and sig(path)==r['sha256']
  s.update(blend=rel(path),sha=r['sha256'],bytes=r['bytes'],report=rel(report),reportSha=sig(report),faces=r['faces'],views=[],plates=[])
  assert len(order)==len(r['cameras'])==s['count']
  for i in order:
   cam=r['cameras'][str(i)]
   title,caption=COPY[i]
   native=cam.get('scene',cam['camera'])
   lens=cam['angle_mm']if key=='Mezzanine'else cam['camera']['lens']
   assert native.startswith(str(i))
   file=selected(i,key,mode)
   s['views'].append(dict(id=i,scene=native.split('/')[-1].strip(),title=title,shown=file!=None))
   if file is None:continue
   if mode=='draft':
    p=plate(file)
    p.update(samples=None)
   else:
    m=read(file.with_suffix('.json'))
    st=m['state'];p=plate(file,m)
    assert st.get('master',st.get('study'))==s['reportSha']and st.get('camera',st.get('shot'))==i
    assert [p['w'],p['h']]==m['image']['dimensions']and p['depth']==st['depth']
    assert st['width']==max(p['w'],p['h'])and st['metal']
    if mode=='print':
     assert st['spp']>=24 and st['width']==3840 and st['bounces']>=7 and st['depth']==16
    p.update(samples=st['spp'])
   thumbnail(file,p,i,check)
   pair=old(i,p['w'],p['h'])
   if i in (3302,3303):
    ref=3202 if i==3302 else 3209
    older=next(x for t in body['sets']if t['code']=='Circle'for x in t['plates']if x['id']==ref)
    assert abs(older['w']/older['h']-p['w']/p['h'])<.006
    if mode=='print':assert [older['w'],older['h']]==[p['w'],p['h']]
    cam=read(H/'Circle.json')['cameras'][str(ref)]['camera']
    assert all(cam[k]==r['cameras'][str(i)]['camera'][k]for k in ['eye','basis','lens','shift','size'])
    pair=dict({k:older[k]for k in ['image','w','h','sha','depth']},alternate=True,reference=ref,label='乐池 · 497 席',note='相机和焦距相同，台面、座椅和灯光随布置变化')
   if pair:body['compares']+=1
   p.update(id=i,title=title,text=caption,lens=round(lens,1),prior=pair)
   s['plates'].append(p)
  nums=[x['id']for x in s['plates']]
  assert s['plate']in nums and s['compare']in nums and len(nums)>=(3 if key=='Panel'else 5)
  if mode=='pilot':assert len(nums)==s['count']
  assert all(k.startswith('https://')for _,k in s['ref'])
  body['total']+=len(nums)
  print(key,len(nums),'prints from',s['count'],'verified scenes',flush=True)
 assert body['compares']==5 and body['total']>=18
 publish(CAT,b'const HALLS = '+jsonblob(body)+b';\n',check)
 if PAGE.is_file():
  entry=dict(mode=mode,index=sig(CAT),code={p.name:sig(p) for p in [Path(__file__).resolve(),PAGE,F/'details.js',F/'details.css']},
             files=[i['image']for s in body['sets']for i in s['plates']],counts=[len(s['plates'])for s in body['sets']])
  publish(H/('Details-'+mode+'.json'),jsonblob(entry),check)
 print('Verified'if check else 'Issued',body['total'],mode,'images, 31 cameras and 5 pairs.')
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--mode',choices=['draft','pilot','print'],default='print')
 a.add_argument('--check',action='store_true')
 options=a.parse_args()
 catalogue(options.mode,options.check)
