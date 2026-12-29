"""Local, self-contained Open House edition for UCL London and laptop use.
The application receives a sealed tree. Only the preview JPEGs are scaled.
The original meshes, step fields, shaders, lights and routes are identical.
"""
from pathlib import Path
import argparse,hashlib,json,shutil,zipfile,io,re,os,tempfile
from PIL import Image
D=Path(__file__).resolve().parents[1]
R=D/'sections/rooms'
L=D/'logs/Halls16'
TMP=D/'tmp/Rooms17'
ROOTS={'draft':TMP/'PocketDraft','pilot':TMP/'PocketPilot','print':D/'Explore/Open House'}
SHOW=D/'video/Campus'
ARCHIVE=SHOW/'Open House.zip'
APP=D/'Explore/UCL London.app/Contents/Resources/OpenHouse'
LOCATIONS=('Mezzanine','Windows','Circle','Panel')
def sha(f):
 with Path(f).open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
def digest(data):return hashlib.sha256(data).hexdigest()
def jsobj(file):
 v=file.read_text()
 return json.loads(v[v.index('=')+1:v.rindex(';')])
def serial(d):return (json.dumps(d,ensure_ascii=False,indent=1)+'\n').encode()
def source(f):
 values[f.relative_to(D).as_posix()]=sha(f)
 return f
def amended(string,old,new):
 assert string.count(old)==1,old
 return string.replace(old,new)
def portable():
 html=source(R/'index.html').read_text()
 js=source(R/'doors.js').read_text()
 for name in ['album','model','studio']:
  js,n=re.subn(r"^ el\('"+name+r"'\)\.href=.*\n","",js,flags=re.M)
  assert n==1
 html=amended(html,'../../observatory/mark.svg','mark.svg')
 html=amended(html,'../../fronts/details-index.js','guide.js')
 html=amended(html,'<a class="brand" href="../../fronts/Details.html" title="查看精修图册">','<a class="brand" href="#3001" title="回到学生中心大阶梯">')
 html=amended(html,'<a href="../../fronts/Details.html" hidden id="recovery">打开离线图册 ↗</a>','<a href="index.html" hidden id="recovery">重新打开</a>')
 a=html.index('  <div class="links">');b=html.index('  <h3>怎样走',a)
 links=['  <div class="links">']
 for x,name in [(3001,'大阶梯'),(3101,'拱窗'),(3209,'乐池')]:
  links.append(f'   <a class="destination" href="#{x}">{name}<svg><use href="#s-arrow"/></svg></a>')
 html=html[:a]+'\n'.join(links)+'\n  </div>\n'+html[b:]
 html=amended(html,'<a href="../../CORE.md">来源与说明</a>',
  '© OpenStreetMap contributors · ODbL 1.0。© Environment Agency 2022. Contains OS data © Crown copyright and database right. OGL 3.0. Textures by Poly Haven. 取景与表面拟合仅供研究。来源明细见同目录的 Credits.txt。')
 html=amended(html,'<script src="doors.js"></script>','<script src="doors.js"></script>\n<script src="local.js"></script>')
 js=amended(js,"new URL('../../fronts/'+n.image,location.href)","new URL(n.image,location.href)")
 js=amended(js,"'Cycles '+(Math.max(n.w,n.h)<2500?'试样':'原图')","'Cycles 对照图'")
 extra="""'use strict';
for(const a of document.querySelectorAll('.destination'))a.addEventListener('click',e=>{
 e.preventDefault();el('guide').close();
 const key=+a.getAttribute('href').slice(1);
 if(!loaded)return;
 if(STOPS[site].order.includes(key))beginGate(key);
 else openArea({key:sites.find(s=>STOPS[s].order.includes(key)),photo:key});
});
if(!document.fullscreenEnabled&&!document.webkitFullscreenEnabled)el('wide').hidden=true;
"""
 return html,js,extra
GUIDE="""Open House    /    UCL Bloomsbury
Student Centre    ·    Jeremy Bentham Room    ·    Bloomsbury Theatre

解压后双击 index.html。请把这个文件夹作为整体移动。
用近年的 Chrome 或 Safari，需启用 WebGL 2 和 DecompressionStream。
拖动转头。WASD 移动，Shift 加速。空格跟随路线。
C 切换三维摄影机。点「同机位对照」拖动滑杆。F 进入飞行。
在剧院按 T 切换乐池和前排座椅。H 隐藏操作栏，Esc 恢复。
人物停留在取样时刻。建筑基于公开资料和估算，部分细节有艺术处理。
同机位小图从本项目的 Cycles 画面输出。完整 Blender 工程单独存放。

Extract all files and open index.html. Keep this folder together.
Drag to look around, WASD to walk, Shift to run, Space for a guided walk.
C shows the camera, F toggles flight and H hides the interface.
Use T in the theatre to change between the orchestra pit and front rows.
The reconstruction depicts an imagined event. Use official venue plans for access.

PROJECT UCL   /   Study 017
"""
ATTR="""Credits for these reconstructions

Digital Reality Lab, HSRD-100 (CC BY 4.0).
https://huggingface.co/datasets/digitalrealitylab/HSRD-100
https://creativecommons.org/licenses/by/4.0/
Anonymous scanned figures have been edited, posed, simplified, relit and retextured for this project.
Scene placement and fictional events do not imply participation in, or endorsement of, any particular event.

Position data © OpenStreetMap contributors, ODbL 1.0
https://www.openstreetmap.org/copyright
© Environment Agency 2022. Contains OS data © Crown copyright and database right. OGL 3.0.
https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/
Poly Haven, CC0
https://polyhaven.com/

The room meshes and renderings are original interpretations based on architectural references.
Source photographs served as comparison material. No external photograph is used as the room or its background.

"""


def render(folder,check=False):
 html,code,extra=portable()
 result={};alone=set()
 def store(k,v):
  assert not Path(k).is_absolute()and '..' not in Path(k).parts and k not in result
  p=folder/k
  if isinstance(v,Path):
   source(v);h=sha(v)
   if not check:p.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(v,p)
  else:
   data=v.encode()if isinstance(v,str)else v
   h=digest(data)
   if not check:p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(data)
  assert p.is_file()and not p.is_symlink()and sha(p)==h,k
  result[k]=dict(sha256=h,bytes=p.stat().st_size)
 for k,v in (('index.html',html),('doors.js',code),('local.js',extra),('mark.svg',D/'observatory/mark.svg'),('Read me.txt',GUIDE)):
  store(k,v)
 for name in ['index17.js','echo.js','travel.js','arrival.js','room.css']:store(name,R/name)
 index=jsobj(source(D/'fronts/details-index.js'))
 assert index['mode']==mode
 sets=[];references=['Model references']
 shade='sampler2DArrayShadow direct'in(R/'echo.js').read_text()
 near='Silver.js'in (R/'echo.js').read_text()or 'samplerCube nearBox'in (R/'echo.js').read_text()
 for row,key in zip(index['sets'],LOCATIONS,strict=True):
  assert row['code']==key
  references.extend(['',row['name']]+[name+'   '+url for name,url in row['ref']])
  for suffix in ['','Field']+(['Silver']if near else [])+(['Direct']if shade else []):
   bank='banks/'+key+suffix+'.js';store(bank,R/bank)
  pictures=[]
  for view in row['plates']:
   n=view['id']
   if mode=='draft'and n in (3002,3004,3006,3108,3204):continue
   f=source((D/'fronts'/view['image']).resolve())
   assert f.is_relative_to(D)and f.suffix=='.png'and sha(f)==view['sha']
   assert n not in alone;alone.add(n)
   with Image.open(f)as im:
    assert im.size==(view['w'],view['h'])
    im.thumbnail((1920,1920),Image.Resampling.LANCZOS)
    a=io.BytesIO();im.convert('RGB').save(a,'JPEG',quality=95,subsampling=0,optimize=True)
    name='pictures/%d.jpg'%n;store(name,a.getvalue())
    pictures.append(dict(id=n,image=name,w=im.width,h=im.height))
  assert pictures
  sets.append(dict(code=key,routes=row['routes'],plates=pictures))
 store('Credits.txt',ATTR+'\n'.join(references)+'\n')
 store('guide.js',b'const HALLS = '+serial(dict(mode=mode,sets=sets)).rstrip()+b';\n')
 assert {3001,3101,3202,3209,3303}.issubset(alone)
 assert not set(f.relative_to(folder).as_posix()for f in folder.rglob('*')if f.is_file() and f.name!='.DS_Store')-set(result)
 return dict(mode=mode,files=result,bytes=sum(a['bytes']for a in result.values()),materials=near,shadows=shade,
     plates=sorted(alone),program=sha(Path(__file__)),sources=values)
def install(path,mode):
 path.parent.mkdir(parents=True,exist_ok=True)
 note=L/('Carry-'+mode+'.json')
 with tempfile.TemporaryDirectory(dir=path.parent,prefix='.open-house-')as tmp:
  new=Path(tmp)/'Open House';doc=render(new)
  old=Path(tmp)/'prior'
  if path.exists():
   assert not path.is_symlink() and note.is_file()
   verified_tree(path,json.loads(note.read_text()))
   path.rename(old)
  try:new.rename(path)
  except BaseException:
   if old.exists():old.rename(path)
   raise
 note.write_bytes(serial(doc))
 return doc
def verified_tree(folder,doc):
 assert folder.resolve()==folder
 files={p.relative_to(folder).as_posix():p for p in folder.rglob('*')if p.is_file() and p.name!='.DS_Store'}
 assert set(files)==set(doc['files'])
 for k,p in files.items():
  q=doc['files'][k]
  assert not p.is_symlink()and p.stat().st_size==q['bytes'] and sha(p)==q['sha256'],p
def published():
 f=L/'Carry-print.json';doc=json.loads(f.read_text())
 assert doc['mode']=='print'and doc['program']==sha(Path(__file__))
 assert all(sha(D/k)==v for k,v in doc['sources'].items())
 verified_tree(ROOTS['print'],doc)
 return doc
def compress(doc,path,check):
 files=sorted(doc['files'])
 archive=ARCHIVE if check else ARCHIVE.with_suffix('.next.zip')
 if not check:
  with zipfile.ZipFile(archive,'w')as z:
   for k in files:
    info=zipfile.ZipInfo('Open House/'+k,(2026,12,18,16,0,0))
    info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
    with (path/k).open('rb')as f,z.open(info,'w')as out:shutil.copyfileobj(f,out)
 with zipfile.ZipFile(archive)as z:
  assert z.namelist()==['Open House/'+k for k in files]
  for k in files:
   with z.open('Open House/'+k)as entry:assert hashlib.file_digest(entry,'sha256').hexdigest()==doc['files'][k]['sha256']
 if not check:archive.replace(ARCHIVE)
 stamp=dict(sha256=sha(ARCHIVE),bytes=ARCHIVE.stat().st_size,count=len(files),manifest=sha(L/'Carry-print.json'))
 p=L/'OpenHouseZip.json'
 if check:assert p.read_bytes()==serial(stamp)
 else:p.write_bytes(serial(stamp))
 print('Open House.zip',stamp['bytes'])
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--mode',choices=tuple(ROOTS),default='print')
 ap.add_argument('--app',action='store_true');ap.add_argument('--check',action='store_true')
 arg=ap.parse_args();mode=arg.mode;values={}
 dst=ROOTS[mode];docfile=L/('Carry-'+mode+'.json')
 if arg.check:
  doc=render(dst,True)
  assert doc==json.loads(docfile.read_text())
 else:doc=install(dst,mode)
 print('Open House',mode,len(doc['plates']),'images',doc['bytes'],'bytes')
 if mode=='print':
  compress(doc,dst,arg.check)
  if arg.app:verified_tree(APP,published())
 else:assert not arg.app
