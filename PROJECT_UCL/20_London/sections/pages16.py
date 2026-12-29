"""Build a separate local six-plate reader. No changes to the 011 edition."""
from halls16 import *
from pathlib import Path
def exchange16(check):
 result=read(LOG/'Whole16.json')
 assert result['study']==read(LOG/'Inside16.json')['sha256']
 packets={}
 for i,name in enumerate(MODELS):
  tag='H16'+str(i+1);file=WK/(name+'.glb');meta=file.with_suffix('.json')
  q=result['files'][file.name]
  assert sha(file)==q['sha256'] and sha(meta)==q['record']
  comp=dict(file=str(file.relative_to(G)),sha256=q['sha256'],placedTriangles=q['triangles'])
  bank=pack(tag,comp,check)
  assert bank['triangles']==q['triangles'] and bank['file']==comp['file'] and bank['max_error_m']<.006
  print(tag,bank['placements'],bank['triangles'],bank['max_error_m'],flush=True)
  packets[tag]=bank
 return packets
def page():
 t=(W/'index.html').read_text()
 def swap(a,b):
  nonlocal t
  assert t.count(a)==1,a
  t=t.replace(a,b)
 swap('打开楼层 · UCL in Section','从成片走进三维剖面 · Three Halls')
 swap('href="folio.css">','href="folio.css"><link rel="stylesheet" href="film16.css">')
 swap('UCL <i>in Section</i>','Three <i>Halls</i>')
 swap('伦敦大学学院　/　建筑剖面集','伦敦大学学院　/　镜头与剖面')
 swap('../London.html','../fronts/Three%20Halls.html')
 swap('../stage/index.html">乐池升降','../video/Campus/index.html">课间')
 swap('../wake/index.html">风过主院','index.html">剖面集')
 swap('<div class="screen" id="screen">','<div class="screen" id="twins"><div id="screen">')
 swap('<footer>',"""<section id="picture" hidden aria-label="同步电影片段">
   <div id="slate"><span id="take"></span><button id="unpair" aria-label="关闭同步影片">×</button></div>
   <video id="print" preload="none" playsinline muted disablepictureinpicture aria-label="课间 · 1080p 同步影片"></video>
   <div id="reports"><span id="reel">拖动时间轴可定位画面</span><button id="sound" aria-pressed="false">开启声音</button><a id="uhd" target="_blank" rel="noopener">4K ↗</a></div>
  </section>
 </div>
 <footer>""")
 swap('<button id="csv"','<button id="pair" aria-pressed="false">对照片段</button><button id="csv"')
 swap('UCL 011','UCL 016')
 swap('橙线标出相机实际走过的路线。','选择标有「片中」的路线，点「对照片段」，即可把横版《课间》和模型放在一起看。暂停后用左右键逐帧查看。视频默认静音。橙线标出相机实际走过的路线。')
 swap('构件从三维分区逐帧裁切，不补画截断面；装饰、室内尺寸与部分楼层关系按公开资料推定，不能用作测绘或通行依据。','剖面取自独立的室内模型，玻璃默认隐藏。室外背景和相邻楼栋有意省略。薄片模型不补截面。装饰、室内尺寸与部分楼层关系依照公开资料推定，不能用作测绘或通行依据。')
 swap('href="README.md"','href="Halls.md"')
 swap('src="book.js"','src="venues.js"')
 swap('src="reader.js"','src="mirror16.js"')
 swap('src="graph.js"','src="views16.js"')
 return t
def script():
 t=(W/'reader.js').read_text()
 def swap(a,b):
  nonlocal t
  assert t.count(a)==1,a
  t=t.replace(a,b)
 swap("encodeURIComponent(file);q('part').download=file;", "file.split('/').map(encodeURIComponent).join('/');q('part').download=file.split('/').pop();")
 swap("const find=()=>Math.max(0,views.findIndex(v=>v.key===location.hash.slice(1)));","const find=()=>{const hash=location.hash.slice(1);const named=({6094:'sky',6121:'pit',6122:'pit',6123:'pit'})[hash];return Math.max(0,views.findIndex(v=>named?v.key===named:v.key===hash||v.tours.some(t=>t[0]===Number(hash))));};")
 swap("index=(i+total)%total;plate=views[index];","const requested=Number(location.hash.slice(1));\n index=(i+total)%total;plate=views[index];")
 swap("home(true);\n for(const name", """home(true);
 if(plate.tours.some(([id])=>id===requested)){
  track(requested,false);
  const start=Number(new URLSearchParams(location.search).get('frame'));
  if(course.first!=null&&start>0){
   f=clamp(Math.floor(start)-1,0,steps.length-1);pairView(true);
  }
  history.replaceState(null,'','#'+requested);
 }
 for(const name""")
 swap("q('walk').title=course.title;","q('walk').title=course.title;\n assignPrint();")
 swap("if(lastTime)f+=Math.min(.5,(now-lastTime)/1000)*S.fps*Number(q('rate').value);","advancePrint(now);")
 swap("draw(playing||forced);","alignPrint();draw(playing||forced);")
 swap("function button(){","function button(){\n if(!playing&&!film.paused)film.pause();")
 swap("button();redraw();\n}\nfunction seek","button();alignPrint();redraw();\n}\nfunction seek")
 swap("q('walk').onchange=()=>track(Number(q('walk').value),true);","q('walk').onchange=()=>{track(Number(q('walk').value),true);if(course.first!=null)history.replaceState(null,'','#'+course.id);};")
 swap("'UCL_011_'","'UCL_016_'")
 swap("UCL 011     /","UCL 016     /")
 swap("observe('trackTag','路线 '+id+'　·　'+stamp(steps.length));","observe('trackTag',(course.first!=null?'镜头 ':'路线 ')+id+'　·　'+stamp(steps.length));")
 swap("if(find()!==index)enter(find());", "if(find()!==index||Number(location.hash.slice(1))&&Number(location.hash.slice(1))!==course?.id)enter(find());")
 swap("function setup(){",(W/'synchronise16.js').read_text()+"\nfunction setup(){\n connect();")
 return t
def graph():
 t=(W/'graph.js').read_text()
 def swap(a,b):
  nonlocal t
  assert t.count(a)==1,a
  t=t.replace(a,b)
 swap('class Renderer {',(W/'frustum16.js').read_text()+'\nclass Renderer {')
 swap('const vbo=g.createBuffer(),ibo=g.createBuffer();',"""const vbo=g.createBuffer(),ibo=g.createBuffer(),dynamic=g.createBuffer();
   const rows=surveyRows(block.packets);""")
 swap('vbo);g.bufferData(g.ARRAY_BUFFER,vlen,g.STATIC_DRAW);','vbo);g.bufferData(g.ARRAY_BUFFER,vlen-rows.data.byteLength,g.STATIC_DRAW);')
 swap('g.bufferSubData(g.ARRAY_BUFFER,iv,raw,off,48*k);',"""const first=addRows(rows,raw,off,k);
    g.bindBuffer(g.ARRAY_BUFFER,dynamic);""")
 swap('false,48,iv+16*j','false,48,48*first+16*j')
 swap('off+=48*k;iv+=48*k;', 'off+=48*k;')
 swap('items.push({label,nx,k,vao,','items.push({label,nx,k,first,vao,')
 swap('items,buffers:[vbo,ibo]','items,rows,dynamic,buffers:[vbo,ibo,dynamic]')
 swap('let drawn=0,calls=0;',"""let drawn=0,calls=0;
  for(const b of this.banks.values()){
   gatherInstances(v,b,!!this.uncut);
   g.bindBuffer(g.ARRAY_BUFFER,b.dynamic);g.bufferData(g.ARRAY_BUFFER,b.rows.front,g.DYNAMIC_DRAW)
  }""")
 swap('if((m.glass&&!v.glass)||!crossing(m.bounds,v.box))continue;', 'if(!m.count)continue;')
 swap('m.ii,m.k);','m.ii,m.count);')
 swap('calls++;drawn+=m.k*m.nx/3;','calls++;drawn+=m.count*m.nx/3;')
 return t
def workshop(reuse=False):
 parts=exchange16(reuse)
 early(D/'tests/Pages16/Geometry',parts,negatives())
def early(folder,parts,book):
 folder.mkdir(exist_ok=True,parents=True)
 book['files']={k:r['file']for k,r in parts.items()}
 book['parts']={k:r['sha256']for k,r in parts.items()}
 for extra in ['data/type','observatory/mark.svg']:
  item=folder.parent/extra;item.parent.mkdir(exist_ok=True,parents=True)
  if not item.exists():item.symlink_to(os.path.relpath(D/extra,item.parent))
  assert item.resolve()==(D/extra).resolve()
 for name in ['parts','folio.css','film16.css']:
  item=folder/name
  if not item.exists():item.symlink_to(os.path.relpath(W/name,folder))
  assert item.resolve()==(W/name).resolve()
 for filename,s in [('Halls.html',page()),('mirror16.js',script()),('views16.js',graph()),('venues.js',encode('SectionBook',book))]:
  output(folder/filename,s,False)
 print('Wrote separate geometry test',str(folder.relative_to(D)),flush=True)
def exhibit(b,check,reuse=False):
 packets=exchange16(check or reuse)
 assert b['work']==read(LOG/'Whole16.json')['study']
 videos={}
 for f,manifest in [(MOVIE,'LecturePost15'),(D/'video/Between Lectures 4K.mp4','film_lectures')]:
  m=read(H/(manifest+'.json'))
  assert m['decode']['decoded_frames']==6912 and m['sha256']==sha(f)
  videos[f.name]=m['sha256']
 assert read(H/'film_lectures.json')['edit']==b['edit'] and read(H/'LecturePost15.json')['source']==videos['Between Lectures 4K.mp4']
 b['files']={k:r['file']for k,r in packets.items()};b['parts']={k:r['sha256']for k,r in packets.items()}
 output(W/'venues.js',encode('SectionBook',b),check)
 output(W/'Halls.html',page(),check)
 output(W/'mirror16.js',script(),check)
 output(W/'views16.js',graph(),check)
 items=['Halls.html','mirror16.js','film16.css','folio.css','synchronise16.js','venues.js','graph.js','frustum16.js','views16.js','Halls.md']+['parts/'+n+'.js'for n in packets]
 details=dict(master=b['sha256'],study=b['work'],edit=b['edit'],videos=videos,geometry=packets,
    files={k:sha(W/k)for k in items},**totals(b))
 output(RECEIPT,json.dumps(details,ensure_ascii=False,indent=1)+'\n',check)
 print('Verified',len(items),'local components',flush=True)

