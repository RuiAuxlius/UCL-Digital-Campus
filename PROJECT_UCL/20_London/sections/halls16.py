"""Match the movable sections to the actual 016 matrices used in the film.
Geometry is rebuilt only from validated whole-study GLBs. The older atlas
and section book keep their own scene version and all their original routes.
"""
from build import W,D,G,read,sha,put,encode,decode,pack,np,json
import argparse,os,sys,math
LOG=D/'logs';H=LOG/'Halls16'
WK=G/'Workshop/Three Halls'
BASE=D/'viewer/build/UCL_016/bloomsbury'
NEG=D/'tmp/films/Lectures16/negatives/West'
CAMPUS=D/'video/Campus'
EDIT=H/'LectureCameras15.json'
MOVIE=CAMPUS/'UCL Between Lectures.mp4'
RECEIPT=LOG/'HallsSections16.json'
MODELS=['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre']
ZONES=[[9,40,-10,62,110,31],[-54,0,-6,24,61,30],[-28,48,-5,25,110,26]]
WALKS={
98:'下层公共区与静思室',99:'从戈登街穿向日式庭院',100:'沿中庭主梯向上',
1159:'休息区与阅读阶梯',1160:'学生支持服务',1161:'2.04 计算机房',1162:'2.03 小组讨论',
1163:'2.07 靠窗长桌',1164:'3.03 独立学习位',1165:'顶层讨论区',1166:'B1 休息区到 B1.01',
95:'从八角厅走进边沁厅',119:'北回廊与门廊一侧',1055:'惠斯勒壁画前厅',1056:'从过道走上讲台',
114:'从戈登街进池座',115:'经门厅上楼座',1210:'从咖啡厅去露台',1211:'剧院侧梯',1212:'酒吧到露台连廊',
1213:'台口的六级踏步',1215:'从池座下到乐池'}
LENSES={6051:'边沁厅的侧廊',6091:'沿戈登街走近',6092:'门楣与玻璃',6093:'阅读阶梯',6094:'抬头看天窗',
 6115:'剧院灯牌',6116:'穿过门厅',6117:'售票窗',6121:'从楼座看乐池',6122:'开场前的弦乐器',
 6123:'在键盘前落座',6124:'从舞台回望',6125:'沿楼座望去'}
def output(p,content,check):
 if not check:put(p,content)
 assert p.read_text('utf8')==content,p
def negatives():
 master=read(LOG/'UCL_016.json');inj=read(LOG/'Inside16.json')
 current=master['sha256']
 shots=read(EDIT);map3d=read(BASE/'inside.json')
 assert current==inj['master']==shots['sources']['West']['sha256']==map3d['sha256']
 assert read(H/'LectureSafety15.json')['edit']==sha(EDIT)
 routes={r['id']:r for r in map3d['walks']}
 stations={r['id']:r for r in map3d['shots']}
 film={r['shot']:r for r in shots['items'] if r['shot']in LENSES}
 assert set(film)==set(LENSES)
 stock={};plates=[];captions={}
 for i,(name,rec) in enumerate(inj['scenes'].items()):
  assert MODELS[i]in name
  for tid in rec['walks']+[n for n in LENSES if (1 if n==6051 else 0 if n<6100 else 2)==i]:
   if tid in film:
    src=film[tid];f=NEG/src['file'];assert sha(f)==src['sha256'] and src['taps']==8
    start=src['first']-1;n=src['end'];label=src['source']
    captions[tid]=f"片中　{start//1440:02d}′{start//24%60:02d}″  {LENSES[tid]}"
   else:
    src=routes[tid];assert not src['jumps']
    n=src['frames'];f=BASE/src['file'];label=src['name'];start=None
    captions[tid]='步行　'+WALKS[tid]
   rows=np.fromfile(f,'<f4').reshape(-1,36).astype('d')
   assert len(rows)==n
   x=rows[:,32:35];g=rows[:,[3,7,11]];h=rows[:,[0,4,8]]
   assert np.max(abs(np.linalg.norm(g,axis=1)-1))<.0001
   assert np.min(x-ZONES[i][:3])>0 and np.max(x-ZONES[i][3:])<0,(tid,x.min(0),x.max(0))
   length=float(np.linalg.norm(np.diff(x,axis=0),axis=1).sum())
   if start is not None:
    assert np.max(abs(h[:,2]))<.0001
    assert not src['east']
   lens=np.linalg.norm(h,axis=1)
   pack7=np.rint(np.column_stack((x*1.e3,g*1.e4,lens*1.e4))).astype(int)
   angle=pack7[:,3:6]*.0001
   angle=angle/np.linalg.norm(angle,axis=1,keepdims=True)
   err=float(np.linalg.norm(pack7[:,:3]*.001-x,axis=1).max())
   deg=float(np.max(np.rad2deg(np.arccos(np.clip(np.sum(angle*(g/np.linalg.norm(g,axis=1,keepdims=True)),1),-1,1)))))
   slope=float(np.max(abs(lens-pack7[:,6]*1.e-4)))
   assert err<.00088 and deg<.006 and slope<=.0000501,(tid,err,deg,slope)
   stock[tid]=dict(id=tid,venue=i,title=label,length=round(length,5),frames=n,file=str(f.relative_to(D)),
        sha256=sha(f),first=start,samples=pack7.ravel().tolist(),error=round(err,8),angle=round(deg,8),scale=round(slope,8))
 assert set(stock)==set(WALKS)|set(LENSES) and len(stock)==35
 def add(key,title,zh,zone,cam,focus,span,cut,look,steps,tracks,note):
  assert cam in stations and cut in steps and all(stock[k]['venue']==zone for k in tracks)
  plates.append(dict(key=key,title=title,zh=zh,site=MODELS[zone],parts=['H16'+str(zone+1)],camera=stations[cam],
      box=ZONES[zone],focus=focus,span=span,cut=cut,angle=look,stops=steps,tours=[[k,captions[k]]for k in tracks],note=note))
 add('student','Student Centre','学生中心 · 阅读阶梯',0,2631,[35,74,2.05],40,4.9,[146,54],[-5.15,-1.7,2.48,4.9,8.88,13.05,17.19,21.15,26.1],
     [6093,6091,6092,6094,1159,99,98,100,1166],
     '从戈登街入口望向木座阶梯。切到平面，拖动时间轴，看镜头如何越过门厅走进中庭。')
 add('sky','Under the skylight','学生中心 · 上层连桥',0,2604,[35,69,10.7],52,17.15,[33,48],[-5.2,-1.55,2.52,6.05,9.85,13.48,17.15,21.4,25.5],
     [6094,100,1160,1161,1162,1163,1164,1165],
     '沿橡木扶手向上，逐层露出阅览区和连桥。选择中庭主梯的步行路线，可以跟随视点升高切面。')
 add('bentham','Jeremy Bentham Room','边沁厅 · 拱窗与讲台',1,2642,[.3,43.1,2.15],35,4.54,[-27,48],[2.55,3.48,4.54,5.85,7.1,10.1,18.2],
     [6051,1056,1055,95,119],
     '平面里可以数出两列方墩。顺着房间长轴找到讲台，再把高度降到椅背，查看中间留出的过道。')
 add('theatre','Bloomsbury Theatre','剧院 · 池座与楼座',2,2696,[-.65,69.05,5.6],40,9.22,[-26,42],[2.96,4.63,7,9.22,11.6,14,18.5],
     [6124,6125,6121,115,114,1213,1215],
     '从舞台回看红色座椅。把剖面降到 7 米，检查挑台下方的观众席，再抬高切面看弧形栏杆。')
 add('pit','Orchestra pit','剧院 · 乐池与台口',2,2084,[-.5,73,2.65],21,4.63,[-18,55],[2.28,2.96,3.8,4.63,7,9.4,13.8],
     [6121,6122,6123,6124,6125,1215,1213],
     '从楼座看清两道弧线，再到键盘前环视。把切面降到 2.96 米，可以看到台口下的乐器和谱架。')
 add('foyer','Box office','剧院 · 售票窗与楼梯',2,2698,[1,85.7,3.65],46,5.85,[164,51],[2.75,3.83,5.85,7.51,10.2,17.1],
     [6116,6117,6115,114,115,1210,1211,1212],
     '沿玻璃窗走到售票处。两条从门厅起步的路线，分别通向首层池座和上方楼座。')
 assert {k for v in plates for k,n in v['tours']}==set(stock)
 return dict(source='UCL_016.blend',sha256=current,credit=map3d['attribution'],fps=24,plates=plates,tracks=stock,
            edit=sha(EDIT),work=inj['sha256'])
def totals(b):
 tracks=b['tracks'];clip=[r for r in tracks.values()if r['first'] is not None]
 return dict(plates=len(b['plates']),routes=len(tracks)-len(clip),shots=len(clip),
      seconds=sum(v['frames']for v in clip)/24,frames=sum(t['frames']for t in tracks.values()),
      max_m=max(t['error']for t in tracks.values()),max_deg=max(t['angle']for t in tracks.values()),
      max_scale=max(t['scale']for t in tracks.values()))
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--check',action='store_true')
 parser.add_argument('--lenses',action='store_true')
 parser.add_argument('--drawings',action='store_true')
 parser.add_argument('--reuse',action='store_true')
 opts=parser.parse_args()
 stock=negatives();print(totals(stock),flush=True)
 if not opts.lenses:
  import pages16
  if opts.drawings:pages16.workshop(opts.reuse)
  else:pages16.exhibit(stock,opts.check,opts.reuse)
