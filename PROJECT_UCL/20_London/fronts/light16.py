"""Eight Cycles originals and matched details. Offline full-resolution inspection.
The only matching source for 2905 is a locally stored UCL Estates reference.
Do not include third-party photography in any social or video output.
"""
from three16 import *
from PIL import Image
H=L/'Halls16'
OUTPUT=H/'Light16.json'
NOON=WORK/'Gordon Street at Noon.blend'
LAND=WORK/'Upper Landing.blend'
GUIDE=R/'Light.html'
JS=R/'light-catalogue.js'
PLATES=[
 (2902,'Student Centre','阶梯上的天光','从左边的混凝土柱看到右侧长凳。日光穿过两层顶窗玻璃，刚好落在坐着看书的学生脚边。','两次渲染沿用大阶梯机位。后一个版本改了太阳方位、玻璃、庭院植物和曝光。光照按夏至前后伦敦的太阳位置估算。',[.794,.712],'Viewfinder.html#2702',NOON),
 (2901,'Student Centre','折檐下','浅砖包住了垂直窗间墙。沿着屋顶往剧院看，几个折角的阴影在立面上断开。','同一个移轴机位，前后两次成像。砖的明暗、黑色窗框和屋顶反光可以一起比较。',[.628,.227],'Viewfinder.html#2701',NOON),
 (2903,'Gordon Street','课间十分钟','坐到橙色桌椅旁，玻璃幕墙里又出现了对街的窗。杯盖、笔和笔记本都放在分开的木板上。','这组花箱采用 2026 年街道改造后的布置。树种、桌面物件和行人是场景设计。',[.522,.864],'Viewfinder.html#2701',NOON),
 (2904,'Bloomsbury Theatre','日场开幕前','从花穗上方看剧院。离开这张桌子，穿过街道，就能在亮着的门楣下找到售票处。','小桌上是《一张票》里那张演出票。剧院与学生中心之间的砖墙、收边和转角做了立体补全。',[.692,.359],'Viewfinder.html#2706',NOON),
 (2905,'Wilkins Building','拱窗与楼梯口','窗框、扶手、铜色护板围住这段平台。看扶手下面的灯带，光到固定支架处会断一下。','按 UCL Estates 的公开照片选择门套和楼层牌上的 16 个参照点。窗的朝向、井道外的结构和楼梯转向均为推定。',[.278,.385],'Viewfinder.html#2703',LAND),
 (2906,'Wilkins Building','映在门上的树','走近电梯。右门的一小条深色玻璃里映着刚刚见过的拱窗，白色窗格背后还看得到几片树叶。','上层平台的两台相机共用墙体和灯光。门玻璃斜边是根据照片推定的光学做法。可和较早的 2703 版对照。',[.703,.338],'Viewfinder.html#2703',LAND),
 (2804,'Jeremy Bentham Room','两道弧线','从讲台回头，先是粉刷的内拱，再往里才看见朝露台开的窗。近看可以分清侧廊厚度与窗格。','内拱根据公开活动照片和历史平面重建，六跨形状沿用可辨认的两跨。旧版只保留 768 像素的试渲。',[.715,.435],'Arcade.html',WORK/'Viewfinder/Jeremy Bentham Room.blend'),
 (2807,'Bloomsbury Theatre','帷幕升起前','视线沿绒面座椅一直走到楼座。把画面放大，黑漆边缘有凸起的号码牌，扶手下面能看到金属紧固件。','乐池全部打开，池座从 C 排开始。座椅和楼座弧线参照剧院平面及照片。对照图与成图的曝光和机位相同。',[.362,.876],'Horseshoe.html',WORK/'Horseshoe.blend')]
def where(i,trial):
 if trial and i in (2905,2906):return D/('tests/Landing16/D2905.png'if i==2905 else'tests/Landing16/E2906.png')
 if trial and i==2804 and not (P/'Arcade/Arcade 2804.png').is_file():return D/'tests/Arcade16/New.png'
 s='Horseshoe'if i==2807 else'Arcade' if i==2804 else'Noon'if i<2905 else'Landing'
 return P/s/(s+' '+str(i)+'.png')
def previous(i):
 vf=P/'Viewfinder'
 return {2901:(vf/'Viewfinder 2701.png','较早的光照'),2902:(vf/'Viewfinder 2702.png','较早的光照'),
         2905:(D/'tests/Bentham16/lift3.jpg','现场 · UCL Estates'),2906:(vf/'Viewfinder 2703.png','较早的平台'),
         2804:(D/'tests/Arcade16/Old.png','补内拱前'),2807:(D/'tests/C8/Return/Before/Horseshoe 2807.png','修订椅背前')}.get(i)
def catalogue(proof,check):
 data=[];files={};studies={};parts={}
 def use(p,external=False):
  if not p.exists():raise FileNotFoundError(p)
  key=src(p);digest=sha(p)
  if not external:files[key]=digest
  return key,digest
 def image(p,external=False):
  k,h=use(p,external)
  with Image.open(p)as im:
   width,height=im.size;im.verify()
  return dict(src=k,sha=h,w=width,h=height)
 for i,site,title,lead,method,focus,context,blend in PLATES:
  full=where(i,proof);im=image(full);before=previous(i)
  if not proof or max(im['w'],im['h'])==3840:
   k=full.with_suffix('.json');use(k)
   meta=read(k);assert im['sha']==meta.get('image',meta)['sha256']
   assert max(im['w'],im['h'])==3840
   f=meta.get('state',meta.get('spec'))
   im['spp']=f.get('spp',f.get('samples'))
   assert im['spp']>=24
  if before:
   old=image(before[0],i==2905)
   assert abs((old['w']/old['h'])/(im['w']/im['h'])-1)<.004
   if i==2905:assert old['sha']==read(H/'Recess.json')['photo']
   old['label']=before[1]
  else:old=None
  assert (R/context.split('#')[0]).is_file()
  if blend not in studies:studies[blend]=use(blend)[0]
  data.append(dict(id=i,site=site,title=title,lead=lead,note=method,focus=focus,context=context,blend=studies[blend],original=im,compare=old))
 doc=dict(proof=proof,plates=data,estates=read(H/'Recess.json')['url'])
 save(JS,'const DAYLIGHT = '+json.dumps(doc,ensure_ascii=False,separators=(',',':'))+';\n',check)
 if not proof:
  for p in (GUIDE,JS,R/'light.js',R/'light.css',Path(__file__),D/'tools/check_light16.cjs',H/'Recess.json',H/'Reflection.json',H/'Sunroom.json'):use(p)
  save(OUTPUT,json.dumps(dict(files=files,frames=[q['id']for q in data],pairs=sum(bool(q['compare'])for q in data),workfiles=len(studies)),indent=1,ensure_ascii=False)+'\n',check)
 print('Light',len(data),len(files),len(studies),[v['original']['w']for v in data])
if __name__=='__main__':catalogue('--proof'in sys.argv,'--check'in sys.argv)

