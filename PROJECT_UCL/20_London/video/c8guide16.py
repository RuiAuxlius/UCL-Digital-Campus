"""Local, file:// compatible film programme. All plates come from the film."""
from pathlib import Path
import os,sys,io,argparse,json
from PIL import Image
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'tools'))
from seats16 import SET,BASE,H,WS,entry,read,save,sha,L,T,A,group
ROWS=[
 (1,'戈登街','沿 Student Centre 的浅砖立面向上看。玻璃里映着蓝天，窗边的木饰面从暗处透出来。'),
 (72,'木阶','正午的光穿过天窗，移过栏杆，落在木阶上。隔着上层平台的玻璃门，还能看到日本庭园另一侧的南回廊。'),
 (72,'一张票','木阶上留着一张戏票。光掠过票根，焦点从纸边移向字迹。'),
 (72,'边沁厅','顺着 Jeremy Bentham Room 的拱窗望过去。近处的内拱和后面的窗格隔着一条侧廊，随着镜头横移，两道弧线慢慢错开。'),
 (1,'窗边的桌子','电脑和纸张之间，露出一角红色的票根。沿着那条细细的投影，能分清象牙色的票纸和白桌面。'),
 (72,'售票窗','推近售票窗。节目单的小画幅沿着柜台排开，玻璃下方留出传递槽，木格栅被一条藏起来的灯带照亮。'),
 (1,'回望观众席','从乐池边回望。楼座在头顶绕成一道弧，灯架跟着转弯。黑漆边上的座号，在一排红绒布中若隐若现。'),
 (1,'池座 C8','从绒布和纸张的交界处拉远。全乐池模式收走了 A、B 排，C 排现在就在最前面。')]
def out(path,buf,check):
 if check:assert path.read_bytes()==buf,path
 else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(buf)
def rel(f):return os.path.relpath(f,A)
def guide(o):
 if o.pilot:o.trial=True
 edit=L/'Edit.json'
 if not o.trial:
  assert read(edit)['sha256']==sha(WS/'C8 Edit.blend')
  for f in ['C8.zip','一张票.mp4','一张票海报.jpg','一张票文案.txt','C8.jpg','../../C8.mp4']:assert(A/f).stat().st_size>250
 proof=D/'proofs/Halls/C8'
 take=[];record={}
 out(A/'Ticket.png',(T/'Overtones.png').read_bytes(),o.check)
 for j,(f,title,note)in enumerate(ROWS,1):
  if o.pilot:f=36
  src=T/'cycles'/('pilot'if o.pilot else'trial'if o.trial else'print')/f'{j:02d}'/f'F{f:03d}.png'
  single,target=entry(group(j))
  assert sha(target)==read(single)['sha256']
  actual=src if o.trial else proof/f'C8 {j:02d}.png'
  tiny=actual
  if o.pilot:
   pilot=read(src.with_suffix('.json'))
   assert (pilot['state']['dimensions']==[2048,858] and pilot['state']['frame']==36 and pilot['state']['spp']>=10
       and pilot['state']['volume']==sha(single) and pilot['sha256']==sha(src))
  if not o.trial:
   row=read(src.with_suffix('.json'))
   assert row['sha256']==sha(src) and row['state']['volume']==sha(single)
   out(actual,src.read_bytes(),o.check)
   tiny=A/'frames'/f'{j:02d}.jpg';buf=io.BytesIO()
   with Image.open(src)as p:
    p.convert('RGB').resize((512,215),Image.Resampling.LANCZOS).save(buf,'JPEG',quality=92,subsampling=0)
   out(tiny,buf.getvalue(),o.check)
  for p in (tiny,actual):record[rel(p)]=sha(p)
  sid=(2701,2702,2702,2804,2705,2706,2807,2807)[j-1]
  folder={2804:'Arcade',2807:'Horseshoe'}.get(sid,'Viewfinder')
  ref=D/'proofs/Halls'/folder/(folder+' '+str(sid)+'.png')
  pair=D/'proofs/Halls/C8'/('Across the Japanese Garden.png','Through the Arcade.png','Velvet and Lacquer.png')[group(j)-1]
  allow=ref.is_file()and ref.with_suffix('.json').is_file()and sha(ref)==read(ref.with_suffix('.json'))['sha256']
  if sid==2807:allow=allow and read(ref.with_suffix('.json'))['spec']['blend']==read(L/'Horseshoe.json')['sha256']
  if not o.trial:assert allow and pair.exists(),ref
  if allow:record[rel(ref)]=sha(ref)
  if pair.exists():record[rel(pair)]=sha(pair)
  take.append(dict(studyID=sid,study=rel(ref)if allow else None,change=rel(pair)if pair.exists()else None,frame=f,site=group(j),title=title,en=SET[j],cam=BASE[j],note=note,tiny=rel(tiny),large=rel(actual)))
 body=dict(takes=take,pilot=o.pilot,ready=not o.trial,edit=edit.exists()and (WS/'C8 Edit.blend').exists())
 code='window.COUNTERFOIL='+json.dumps(body,ensure_ascii=False,separators=(',',':'))+';\n'
 out(A/'screening.js',code.encode(),o.check)
 for n in ('screening.js','Ticket.png','seat.js','seat.css','index.html'):
  record[n]=sha(A/n)
 if not o.trial:
  save(L/'Programme.json',dict(files=record,edit=sha(edit),export=sha(L/'Export.json'),press=sha(L/'Press.json'),script=sha(Path(__file__))),o.check)
 print('C8 programme',len(take),body['ready'],body['edit'],len(record))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--pilot',action='store_true');p.add_argument('--trial',action='store_true');p.add_argument('--check',action='store_true')
 guide(p.parse_args())
