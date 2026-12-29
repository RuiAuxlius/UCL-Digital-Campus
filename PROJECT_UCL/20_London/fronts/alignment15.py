"""Camera plates, measurement grids and relative research paths. Pixels are
read only on this workstation. No reference images go to the distribution.
"""
from pathlib import Path
import json,hashlib,math,sys
F=Path(__file__).resolve().parent;D=F.parent
sys.path.insert(0,str(D/'tools'))
from registration15 import PLATES,read
from PIL import Image
REFS=[
 ('research/south15/gate.jpg','Shadowssettle', '门墩、格窗、檐线和门板。不同年份的防护网、金属附件和路障会有变化。'),
 ('research/lane15/gate4.jpg','Shadowssettle','从较大的街景中选取铁门区域。观察铸铁柱的倾角、车道净宽和远处墙角。'),
 ('research/lane15/gate9.jpg','UCL','这里取另一张街景的左下区域。两张照片共用同一组门扇、铰轴和灯柱。'),
 ('research/lane15/laneDetail1.jpg','London with Littles','门洞和檐线由照片反推。可检查拱口两边的砖墙、橱窗和雨水管。图中 7 点用于定义轮廓，不能另作精度估计。'),
 ('tests/eng_dar59.jpg','AccessAble','200 × 150 的通行照片提供门扇、踏步和视角线索。踏步进深和连廊高度依然有估计成分。'),
 ('research/making15/ML-overveiw_2024-03-27-104121_fkpk.webp','Institute of Making','用梯子和矮柜确定视角。吊车铭牌也曾用于调整模型。展柜的内容、玻璃反射和灯具功率为创作处理。'),
 ('research/lane15/laneNorth2.jpg','UCL Sound','栏杆和灯圈帮助确定视角。检修盖四角只用于检查相机，盖板位置本身参考过这张图。'),
 ('research/darwin15/base0.jpg','Mapme · UCL','高尔街一侧的旧入口。近处的铭刻、碑牌、展柜和门扇有独立厚度。雕塑和徽章只保留主要形体。'),
 ('research/making15/090324_ucl_bloomsbury_overview_152_cabinet_2_square_2024-03-27-113737_rzhh.webp','Institute of Making','比较四格柜的分隔、器皿和两只手套。部分样本参考其他陈列，品种和陈列顺序未逐件验证。')]
LABEL=['南门石刻','从西看铁门','从东看铁门','医学楼砖拱','Darwin 主入口','材料库长梯','拱下坡道','Darwin 旧门廊','材料柜近景']
def marks(k):
 if k==2520:
  for label,ww,im,uv in read('entry15')['gower']['points']:
   yield im,uv,label in ('hatch','cap','rosette','stile')
 elif k in (2521,2522):
  t=read('lantern');z=t['fits'][k-2521];width=z['grid'][4];scale=width/z['grid'][-1]
  for a,b in zip(t['measurements'][k-2521],z['reprojected'],strict=True):
   yield [x*scale for x in a],[x*scale for x in b],False
 elif k==2523:
  for a in PLATES[k]['target']:yield a,a,False
 elif k==2524:
  picks=[[68.5,78.5],[86.,78.7],[68.5,57.2],[86.,57.4],[92.,108.2],[96.1,86.3],
        [50.,107.],[66.,85.4],[137.1,110.8],[132.8,86.9]]
  for a,b in zip(picks,PLATES[k]['target'],strict=True):yield a,b,False
 elif k==2525:
  t=read('library')
  for i,(a,b)in enumerate(zip(t['pixels'],t['projected'],strict=True)):yield a,b,i not in t['fit']
 else:
  d=read('detail')[str(k)]
  for a,b,t in zip(d['readings'],d['reprojected'],d['labels'],strict=True):yield a,b,t.startswith('!')
def data(verify):
 out=[]
 for i,(name,owner,desc)in enumerate(REFS):
  k=i+2520;c=PLATES[k];w,h=c['size']
  if k in (2521,2522):
   fw,fh,x,y=read('lantern')['fits'][k-2521]['grid'][:4]
   crop=[x/fw,y/fh,w/fw,h/fh]
  else:crop=[0,0,1,1]
  if verify:
   with Image.open(D/name)as img:
    assert abs(img.width/img.height*crop[2]/crop[3]*h/w-1.)<.003,(name,img.size)
    img.verify()
  points=[]
  for j,(a,b,test)in enumerate(marks(k)):
   assert math.dist(b,c['target'][j])<.1
   points.append([*(round(u,3)for u in [*a,*b]),int(test)])
  assert all(-.05*w<r[0]<w*1.05 and -.05*h<r[1]<h*1.05 for r in points)
  assert len(points)==len(c['points'])
  fit=[math.dist(m[:2],m[2:4]) for m in points if not m[-1]]
  metric=round((sum(d*d for d in fit)/len(fit))**.5,2) if k!=2523 else None
  out.append(dict(id=k,ref='../'+name,author=owner,photo=c['photo'],title=LABEL[i],note=desc,
    width=w,height=h,crop=crop,marks=points,rms=metric,count=len(fit),open=i<=1))
 return out
if __name__=='__main__':
 dst=F/'Registration.js'
 v=data('--local'in sys.argv)
 code='const PLATE_BOOK = '+json.dumps(v,ensure_ascii=False,separators=(',',':'))+';\n'
 if '--check'in sys.argv:assert dst.read_text()==code
 else:dst.write_text(code)
 print(sum(len(q['marks'])for q in v),'marks',[(x['id'],x['rms'])for x in v])

