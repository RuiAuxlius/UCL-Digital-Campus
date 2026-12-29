"""A single portable programme for UCL's current campus film series.
Local playback only. Masters, subtitles and archive packets stay in place.
Only signed-off films with a native AVFoundation readback can be listed.
"""
from pathlib import Path
import hashlib,json,os,sys,argparse,html,urllib.parse,collections
from PIL import Image
import evening_room17 as E
D=E.D;P=D.parent;H=E.H;V=D/'video';C=V/'Campus';AV=H/'AV'
OUT=P/'放映单.html';SHEET=H/'Showcase17.json'
def stat(f):
 with f.open('rb') as rd:return hashlib.file_digest(rd,'sha256').hexdigest()
def text(p):return Path(p).read_text(encoding='utf8')
def read(f):return json.loads(text(f))
def url(p):
 q=Path(p).resolve()
 assert q.is_relative_to(P) and q.is_file()and q.stat().st_size>8,q
 return urllib.parse.quote(q.relative_to(P).as_posix(),safe='/-.')
def tc(j):return f'{int(j/24)//60:02d}:{int(j/24)%60:02d}'
def route(first):
 a=read(H/'LectureCameras15.json');r=[]
 if first:
  r=[[x['first']-1,*x['label'].split('|')]for x in a['items']if x['label']]
  r.extend([[next(t['first']-1 for t in a['items']if t['shot']==k),en,zh]for k,en,zh in ((6126,'The Dome','主楼穹顶'),(6127,'Main Quad','回到主庭院'))])
  for item in r:
   if item[1]=='Flaxman Gallery':item[2]='弗拉克斯曼雕塑廊'
 else:
  r=[[q['start'],q['en'],q['zh']]for q in read(H/'OpenHouse/Cut.json')['labels']]
  r.append([2358,'First listeners','边沁厅 · 入场'])
  r.append([4824,'A pause','木阶上的书和咖啡'])
  r.append([4878,'Above the stairs','学生中心 · 上层'])
  r.append([6408,'Parts on the stands','乐池 · 乐谱'])
  r.append([6462,'Cello','乐池 · 大提琴'])
 k=next(x['first']-1 for x in a['items']if x['shot']==6123)
 if not first:k=next(x['start']for x in read(H/'OpenHouse/Cut.json')['shots']if x['shot']==6123)
 r.append([k,'Keyboard','乐池 · 键盘'])
 return sorted(r)
def old_tall():
 ans=[]
 for row in read(H/'TallFeature15.json')['chapters']:
  en,zh=row['name'].split('/')
  ans.append([row['frame']-1,en[2:].strip(),zh.strip()])
 return ans
def stage(n):
 r=E.mini(n)
 return [[q['a'],*q['title']]for q in r]
def films(o):
 sets=[];items={}
 def pin(f,want):
  key=url(f)
  assert len(want)==64
  if key not in items:
   if not o.quick:assert stat(f)==want,f
   items[key]=dict(bytes=f.stat().st_size,sha256=want)
  assert items[key]['sha256']==want
  return key
 def add(tag,reader,title,english,detail,tune,cover,link,article,table,kit,cut,pack=None,master=None,extra=None,sheet=None):
  log=read(AV/(reader+'.json'));film=D/log['item']
  n=log['decode']['video']['frames'];shape=log['decode']['video']['size']
  assert log['decode']['playable'] and log['bytes']==film.stat().st_size
  assert abs(log['decode']['audio']['stereo_samples']-2000*n)<=2048
  social=pin(film,log['sha256'])
  with Image.open(C/cover)as im:im.verify()
  more=[]
  for name,f in (extra or []):
   more.append([name,url(f)])
  if sheet:more.append(['地点字幕',url(C/sheet)])
  assert all(0<=x[0]<n and x[1]and x[2]for x in table),(tag,table)
  assert table[0][0]==0 and len({j[0]for j in table})==len(table)
  assert all(u[0]<v[0]for u,v in zip(table,table[1:]))
  if master:
   orig,pixels,key=master
   if len(key)==64:pin(orig,key)
   else:
    file=read(AV/(key+'.json'))
    assert file['decode']['video']['frames']==n and D/file['item']==orig
    pin(orig,file['sha256'])
   large=[url(orig),pixels,round(orig.stat().st_size*1.e-6)]
  else:large=None
  sets.append(dict(key=tag,kind=cut,title=title,en=english,reader=reader,frames=n,shape=shape,tune=tune,
        width='竖屏'if shape[1]>shape[0]else'宽银幕'if shape[1]*2<shape[0]else'横屏',
        duration=tc(n),mp4=social,mb=round(film.stat().st_size*1.e-6),
        summary=detail,cover=url(C/cover),link=url(C/link)if link else None,
        caption=url(C/article),bundle=url(C/kit),marks=table,master=large,extra=more,series=pack or title))
 if o.release:
  x=C/'Release'
  m=read(H/'Release/Plan.json')
  ref=[[p['start'],p['en'],p['zh']]for p in m['labels']]
  for shot,en,zh in [(4,'First listeners','边沁厅 · 入场'),(8013,'A pause','木阶上的书和咖啡'),(8015,'Above the stairs','学生中心 · 上层'),(8026,'Parts on the stands','乐池 · 乐谱'),(8027,'Cello','乐池 · 大提琴'),(6123,'Keyboard','乐池 · 键盘')]:
   ref.append([next(r['start']for r in m['shots']if r['shot']==shot),en,zh])
  add('release','release1920','课间 · 门里','Between Lectures','走进边沁厅，在学生中心的大阶梯坐一会儿。天黑之前从东校区赶回来，看看剧院开场前的乐池。','Concertino',
    'Release/主庭院 · 横版.jpg',None,'Release/发布文案.txt',sorted(ref),'Release/课间 · 发布包.zip','全长重剪','课间',
    (V/'Between Lectures - Release UHD.mp4','4K 混合画幅','release3840'),
    [('竖版封面',x/'门里 · 封面.jpg'),('镜头表',x/'镜头表.csv'),('画质说明',x/'放映与署名.txt')],'Release/双语.srt')
 if o.open:
  x=C/'Open Edit'
  add('open','open1920','课间 · 门里','Between Lectures','从拉姆齐宿舍出发，在边沁厅找个座位。经过两座校区，最后回到剧院的第一排。','Concertino',
    'Open Edit/主庭院 · 横版.jpg',None,'Open Edit/发布文案.txt',route(False),'Open Edit/Open House.zip','室内新版','课间',
    (V/'Between Lectures Open House UHD.mp4','UHD 混合画幅','open3840') if o.uhd else None,
    [('竖版封面',x/'门里 · 封面.jpg'),('镜头表',x/'镜头表.csv')],'Open Edit/双语.srt')
 add('quad','album','课间','Between Lectures','一场雨过后，沿着高尔街走进主庭院。从图书馆和实验室一路往东，到水边看看，再赶回来听晚上的演出。','Concertino',
   'Between Lectures.jpg','index.html','发布文案.txt',route(True),'UCL Film Kit.zip','校园长片',None,
   (V/'Between Lectures 4K.mp4','4K 原版',read(H/'film_lectures.json')['sha256']),[('竖版封面',C/'Between Lectures Dusk.jpg')],'UCL.srt')
 if o.seven:
  table=[[q['a'],*q['title']]for q in E.whole()]
  add('seven','public','七点半','Half Past Seven','捏着一张票过马路，赶在灯光暗下来之前坐下。六段音乐，从伦敦的午后走到剧场开灯。','Evening Bell','Half Past Seven/七点半横版.jpg','Evening.html','Half Past Seven/七点半文案.txt',
   table,'Half Past Seven/七点半.zip','晚场长片',None,(V/'Half Past Seven Wide.mp4','3840 宽混合画幅','wide'),[('2048 无字版',V/'Half Past Seven.mp4')],'Half Past Seven/Locations.srt')
 add('tall','tall','课间 · 竖剪','Intermezzo','为手机重新取景的四十个镜头。视线从古典柱廊向上，沿着台阶、高窗和天井穿过校园。','Intermezzo','Between Lectures Tall.jpg',None,
  '发布文案.txt',old_tall(),'UCL Film Kit.zip','手机竖剪','课间',(V/'Between Lectures Tall 4K.mp4','竖屏 4K',read(H/'TallFeature15.json')['negative']))
 add('house','curtain','开场前','Before the Curtain','同一句钢琴，在学生中心、边沁厅和剧院里，尾音会差多少？耳机里可以听到三个空间各自的回声。','Overtones',
  'Before the Curtain.jpg','Evening.html','开场前.txt',[[0,'Student Centre','学生中心'],[378,'Jeremy Bentham Room','边沁厅'],[738,'Bloomsbury Theatre','布卢姆斯伯里剧院'],[882,'Orchestra pit','乐池']],
  'Before the Curtain.zip','建筑与声音',None,(V/'Before the Curtain 4K.mp4','3840 宽母版',read(H/'Overtones/Print16.json')['sha256']))
 if o.doors:
  add('doors','release','一张票 · 门里','Doors Open','换到听众身后，看一眼拱窗外的露台。这一版还可以从楼座俯看钢琴和乐池。','Counterfoil',
   'Interiors/门里横版.jpg','Evening.html','Interiors/门里文案.txt',stage('doors'),'Interiors/Doors Open.zip','室内新版','一张票',
   (V/'Doors Open.mp4','2048 无字版','doors'),[('10 位母版',V/'Doors Open Main 10.mov')],'Interiors/Doors Open.srt')
 add('c8','seat','一张票','A Seat in Bloomsbury','八个机位串起一次入场。跟着一张小小的纸票，从街边走到观众席 C 排 8 座。','Counterfoil','C8/一张票横封面.jpg',
  'C8/index.html','C8/一张票文案.txt',stage('ticket'),'C8/C8.zip','室内首剪',None,
  (V/'C8.mp4','2048 无字版','ticket'),[('ProRes 4444',V/'C8 ProRes 4444.mov')],'C8/C8.srt')
 if o.split:
  add('strip','duet','票根','Split Ticket','横着看是一条路，竖起来看，上下两格能同时看见室外和室内。','Counterfoil',
    'Counterfoil/票根竖屏.jpg',None,'Counterfoil/票根文案.txt',stage('doors'),'Counterfoil/Counterfoil.zip','双画面')
 return sets,items

PAGE=r"""<!doctype html>
<html lang="zh-Hans"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="light">
<title>放映单 · PROJECT UCL</title>
<style>
:root{--plum:#491727;--rust:#a13c28;--paper:#fbf8f0;--ink:#281e20;--mute:#736565;--rule:#d9cfc1;--serif:Baskerville,'Songti SC','STSong',Georgia,serif}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);background:var(--paper);font:15px/1.6 'Avenir Next','PingFang SC',sans-serif;font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}
header,main,footer{width:min(1512px,91vw);margin:auto}
a,button,input{font:inherit;color:inherit;text-underline-offset:.31em}
button,input{border:0;border-radius:0;padding:0;background:none}
button,a{cursor:pointer;text-decoration:none}
button:disabled{cursor:default}
a:hover{text-decoration:underline;color:var(--rust)}button:hover{color:var(--rust)}
:focus-visible{outline:2px solid var(--rust);outline-offset:2px}
header,nav,.line,.links,.category,.stamp,.edge,.top,.mbar,.lower,footer,.found,.series{display:flex;align-items:center}
header,.line,.stamp,.top,.lower,footer,.series{justify-content:space-between}
header{border-bottom:1px solid var(--plum);padding:21px 0 15px;font-size:14px}
.bldg{width:40px;height:37px;display:block;color:var(--plum)}
.brand{gap:17px;display:flex;align-items:center;font-weight:600;letter-spacing:.17em;font-size:13px;color:var(--plum)}
.brand i{height:19px;border-left:1px solid var(--rule)}
.brand b{font-family:var(--serif);font-size:20px;font-weight:500;letter-spacing:.19em}
nav{gap:clamp(12px,2.3vw,46px);color:var(--plum)}
svg{display:inline-block;vertical-align:middle;fill:none;stroke:currentColor;stroke-linejoin:round;stroke-linecap:round;stroke-width:1.6;width:18px;height:18px}
.def{position:absolute;width:0;height:0}
main{padding:clamp(21px,2vw,36px) 0 36px}
.screen{display:grid;grid-template-columns:minmax(0,2.55fr) minmax(278px,1fr);gap:clamp(22px,2.9vw,55px);align-items:start}
.show,.line,.guide,.stops,.window{min-width:0}
.window{background:#151314;aspect-ratio:16/9;display:grid;position:relative;overflow:hidden}
video{display:block;background:#151314;width:100%;height:100%;object-fit:contain;position:absolute;inset:0}
.screen.tall .window{background:#241c1b}
.lead{display:flex;align-items:center;justify-content:center;gap:13px;position:absolute;inset:0;background:none;cursor:pointer}
.lead:hover .circle{background:#fff6e7;transform:scale(1.07)}
.circle{display:grid;width:clamp(54px,5.1vw,85px);aspect-ratio:1;place-items:center;border-radius:50%;border:1px solid #fffaf0cc;background:#fffaf0ee;color:var(--plum);box-shadow:0 4px 45px #1b071637;transition:.16s}
.circle svg{fill:currentColor;stroke:none;width:42%;height:42%;margin-left:6%}
.window[data-position=right] .circle{margin-left:41%}
[hidden]{display:none!important}
.top{margin:20px 0 10px;gap:10px;flex-wrap:wrap}
h1,h2,h3,p{margin:0}
h1,h2{font-family:var(--serif);font-weight:500;line-height:1.25;color:var(--plum)}
h1{display:flex;align-items:baseline;gap:.65em;flex-wrap:wrap;font-size:clamp(29px,2.45vw,46px)}
h1 em{letter-spacing:-.01em;font-size:.86em;font-weight:400}
h2{font-size:clamp(23px,1.9vw,35px)}
p{max-width:50em;line-height:1.85}
.small,.clock,.kind,.note,.fine{font-size:12px;letter-spacing:.057em}
.small,.kind,.note{color:var(--rust)}
.stamp{font-family:'Avenir Next',sans-serif;gap:10px;line-height:1.38}
.kind{font-size:13px;letter-spacing:.12em}
.dot{display:inline-block;width:3px;aspect-ratio:1;background:var(--rule);border-radius:50%}
#summary{font-size:15px;color:#584e4d}
.links{flex-wrap:wrap;gap:6px 19px;font-size:14px;margin-top:13px}
.links a{display:inline-flex;align-items:center;gap:6px;min-height:38px;color:var(--plum);text-decoration:underline;text-decoration-color:#cebbb9}
.links a:first-child{padding:2px 15px;color:var(--paper);background:var(--plum);text-decoration:none}
.links a:first-child:hover{background:var(--rust)}
.links small,.edge small{font-size:11px;color:inherit;opacity:.83}
.guide{display:flex;flex-direction:column;min-height:0;max-height:var(--limit,65vh)}
.guide h2{font-size:25px;letter-spacing:.045em}
.guide .head{display:flex;justify-content:space-between;align-items:center;min-height:40px}
.guide .head i{font:italic 22px var(--serif);color:var(--rust)}
.search{display:flex;align-items:center;gap:8px;border:1px solid var(--rule);background:#fffdf9;padding:0 13px;height:43px;margin-top:15px;flex-shrink:0;color:var(--mute)}
.search:focus-within{border-color:var(--rust)}
.search input{width:100%;height:100%;outline:none;min-width:0;color:var(--ink);font-size:14px}
.search svg{flex-shrink:0}
.hot{display:flex;gap:3px 13px;flex-wrap:wrap;font-size:13px;color:var(--rust);padding:10px 0}
.hot button{white-space:nowrap;padding:3px 0}
.hot button:hover{text-decoration:underline}
.stops{flex:1;overflow:auto;min-height:0;scrollbar-width:thin;scrollbar-color:#bca999 transparent;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);overscroll-behavior:contain}
.stops button{display:grid;grid-template-columns:51px minmax(0,1fr) 14px;align-items:center;width:100%;text-align:left;gap:6px;min-height:61px;line-height:1.38;padding:8px 11px 8px 9px;border-top:1px solid #e6dfd4}
.stops button:first-child{border:0}
.stops button[aria-current=true]{background:#f0e5d5;box-shadow:inset 3px 0 var(--rust);color:var(--plum)}
.stops button:focus-visible{outline-offset:-3px}
.stops strong{font-weight:500;display:block;font-size:15px}
.stops small{display:block;font:italic 16px/1.18 var(--serif);color:#706364;margin-top:3px;overflow-wrap:anywhere}
.stops svg{width:14px;opacity:.45;fill:currentColor;stroke:none}
.stops button:hover svg,.stops button[aria-current=true] svg{opacity:1}
.clock{font-family:Menlo,monospace;color:var(--rust);letter-spacing:0}
#nohits{padding:24px 4px;color:var(--mute);font-size:14px}
.mbar{font-size:13px;gap:8px;padding-top:13px;justify-content:space-between;flex-wrap:wrap}
.mbar button{display:inline-flex;align-items:center;gap:6px;min-height:30px}
.mbar button:disabled{opacity:.35}
.mbar .clock{margin:0 auto}
.switch{margin-top:31px;border-top:1px solid var(--plum);padding-top:21px}
.category{align-items:baseline;gap:16px}
.category em{font:italic 21px var(--serif);color:var(--rust)}
.choices{display:flex;align-items:center;gap:clamp(14px,1.9vw,32px);flex-wrap:wrap;font-size:14px}
.choices button{padding:6px 0;border-bottom:2px solid transparent}
.choices button[aria-pressed=true]{border-color:var(--rust);color:var(--rust)}
.queue{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:26px 19px;margin-top:19px}
.tile{display:block;text-align:left;min-width:0}
.poster{display:block;aspect-ratio:16/9;position:relative;background:#21191d;overflow:hidden}
.poster img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .25s}
.tile:hover img{transform:scale(1.023)}
.tile[data-form=竖屏] img{object-fit:contain}
.poster .length,.poster .watch{position:absolute;right:8px;bottom:8px;background:#191314d9;color:#fffaf0;padding:2px 8px;font-size:12px;letter-spacing:.02em}
.poster .watch{right:auto;left:0;bottom:auto;top:0;display:none;padding:4px 10px;background:var(--plum)}
.tile[aria-current=true] .watch{display:block}
.tile[aria-current=true] .poster{outline-offset:3px;outline:1px solid var(--plum)}
.series{margin-top:11px;gap:6px;align-items:baseline;flex-wrap:wrap}
.series b{font:500 clamp(18px,1.43vw,25px)/1.5 var(--serif)}
.fine{color:var(--mute);letter-spacing:0}
footer{border-top:1px solid var(--rule);padding:19px 0 37px;flex-wrap:wrap;gap:8px;font-size:12px;color:var(--mute)}
footer a{color:var(--plum);margin-right:16px}
@media(max-width:1120px){.screen{grid-template-columns:minmax(0,2fr) minmax(271px,1fr)}.brand{gap:12px}.stops strong{font-size:14px}.stops small{font-size:15px}.hot{gap:3px 11px}.queue{gap:19px 13px}.links{gap:6px 12px}.guide h2{font-size:23px}}
@media(max-width:870px){header{padding:15px 0 10px}.brand{font-size:12px}.brand b{font-size:18px}.brand svg{width:33px;height:31px}nav{font-size:13px}.screen{display:block}.guide{margin-top:23px;max-height:441px;padding-top:15px;border-top:1px solid var(--rule)}.guide .head{min-height:30px}.stops button{min-height:56px}.queue{grid-template-columns:repeat(2,minmax(0,1fr))}.links{font-size:14px}h1{gap:4px 13px}.top{margin-top:17px}.hot{gap:4px 18px}.hot button{min-height:32px}.stamp{margin-right:0}.switch{margin-top:22px}.screen.tall .window{aspect-ratio:3/4;max-height:72vh;width:100%}.choices{font-size:13px}.links a{min-height:40px}.category em{display:none}.edge{gap:8px;flex-wrap:wrap}}
@media(max-width:620px){nav .atlas,.brand i,.brand b{display:none}nav{gap:15px}.brand{gap:7px;letter-spacing:.11em}main{padding-top:16px}.top{margin:12px 0 8px}h1{font-size:26px;gap:3px 12px}h1 em{font-size:21px}.kind,.small{font-size:12px}#summary{font-size:14px}.stamp{gap:8px}.search input{font-size:16px}.queue{gap:17px 14px}.series{gap:2px;margin-top:6px}.guide{max-height:437px}.switch .line{align-items:baseline;flex-wrap:wrap;gap:7px 15px}.fine{font-size:12px}.hot{gap:3px 15px}.poster .length{font-size:11px;padding:1px 5px;right:5px;bottom:5px}.poster .watch{font-size:11px;padding:2px 6px}.links a:first-child small{display:none}.tile[aria-current=true] .poster{outline-offset:2px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style>
<body>
<svg xmlns="http://www.w3.org/2000/svg" class="def" aria-hidden="true">
<symbol id="triangle" viewBox="0 0 24 24"><path d="M5 3 21 12 5 21Z"/></symbol>
<symbol id="glass" viewBox="0 0 24 24"><circle cx="10" cy="10" r="7.2"/><path d="m15.5 15.5 6 6"/></symbol>
<symbol id="arrow" viewBox="0 0 24 24"><path d="M12 2V16M6.5 11.5 12 17l5.5-5.5M4 17v4h16v-4"/></symbol></svg>
<header><a class="brand" href="#home" aria-label="放映单首页"><svg class="bldg" viewBox="0 0 64 53" aria-hidden="true"><path d="M2 49h60M6 45h52M9 24h46M6 21l26-9 26 9H6ZM19 16Q21 4 30 4v-2h4v2q10 0 11 12M25 14q1-10 7-10t7 10M32 5v7M10 26v16m5-16v16m5-16v16m5-16v16m5-16v16m5-16v16m5-16v16m5-16v16m5-16v16m5-16v16"/></svg>PROJECT UCL<i></i><b>放映单</b></a>
<nav><a href="#playlist">本辑影片</a><a class="atlas" href="20_London/video/Campus/Evening.html">晚场</a><a href="20_London/sections/rooms/index.html">走进室内 ↗</a></nav></header>
<main id="home">
<section class="screen" aria-label="当前影片">
<div class="show">
<div class="window"><video id="film" playsinline preload="metadata" aria-label="影片"></video><button type="button" class="lead" aria-label="播放"><span class="circle"><svg aria-hidden="true"><use href="#triangle"/></svg></span></button></div>
<p id="error" role="status" hidden>浏览器没有载入影片，请点下方的 MP4 用本机播放器打开。</p>
<div class="top"><h1><span id="title"></span><em id="en" lang="en"></em></h1><div class="stamp"><span class="kind" id="kind"></span><span class="dot"></span><span class="small" id="length"></span></div></div>
<p id="summary"></p><div class="links" id="links"></div>
</div>
<aside class="guide" aria-label="按地点跳转">
<div class="head"><h2>沿途地点</h2><i lang="en">On screen</i></div>
<label class="search"><svg aria-hidden="true"><use href="#glass"/></svg><input type="search" id="query" placeholder="输入地点或英文名" autocomplete="off" autocapitalize="off" aria-label="查找片中地点"></label>
<div class="hot"></div><div class="stops" id="marks"></div>
<div class="mbar"><button id="prev" type="button">← 上一处</button><span class="clock" id="index"></span><button id="next" type="button">下一处 →</button></div>
</aside>
</section>
<section id="playlist" class="switch">
<div class="line"><div class="category"><h2>本辑影片</h2><span class="fine" id="filmcnt"></span></div><div class="choices" aria-label="影片格式"></div></div>
<div class="queue"></div>
</section>
</main>
<footer><span>PROJECT UCL　·　独立三维重建，地点顺序按剪辑编排。</span><div><a href="20_London/video/Campus/index.html">《课间》专题</a><a href="影片总目.html">影片总目与前作</a><a href="20_London/London.html">早期影集</a><a href="20_London/Study017.md">房间建模记录</a></div></footer>
<noscript>请在本机打开 <a href="20_London/video/Campus/UCL%20Between%20Lectures.mp4">《课间》全长版</a>。</noscript>

<script id="films" type="application/json">FILM_DATA</script>
<script>
'use strict';
const el=q=>document.querySelector(q),nodes=q=>Array.from(document.querySelectorAll(q)),id=x=>document.getElementById(x);
const films=JSON.parse(id('films').textContent),v=id('film'),list=id('marks'),query=id('query');
let current=null,spot=-1,started=false,markKeys=[],manual=0,pending=-1,remembered='',category='全部';
const html=(s)=>String(s).replace(/[&<>"']/g,key=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[key]));
const button=(root,txt,fun)=>{let b=document.createElement('button');b.type='button';b.textContent=txt;b.addEventListener('click',fun);root.append(b);return b};
const tc=f=>[Math.floor(f/1440),Math.floor(f/24)%60].map(i=>String(i).padStart(2,'0')).join(':');
function fit(){el('.guide').style.setProperty('--limit',Math.max(370,Math.round(el('.show').getBoundingClientRect().height))+'px')}
function intoView(){
 let item=markKeys[spot];if(!item||item.hidden||Date.now()-manual<5100)return;
 const p=item.getBoundingClientRect(),r=list.getBoundingClientRect();
 if(p.bottom>r.bottom||p.top<r.top)list.scrollTop+=p.top-r.top-r.height*.33;
}
function sync(force=false){
 if(!current)return;
 const frame=pending<0?Math.floor(v.currentTime*24+.001):pending;
 let n=current.marks.reduce((k,m,i)=>frame>=m[0]?i:k,0);
 if(n===spot&&!force)return;
 spot=n;markKeys.forEach((b,k)=>b.setAttribute('aria-current',k===n));
 id('index').textContent=String(n+1).padStart(2,'0')+' / '+String(markKeys.length).padStart(2,'0');
 id('prev').disabled=n===0;id('next').disabled=n===markKeys.length-1;
 intoView()
}
function seek(){
 if(pending<0||v.readyState<1)return;
 const k=pending;pending=-1;
 v.currentTime=Math.min((k+.10)/24,Math.max(v.duration-1/48,0));
 sync(true)
}
function start(){
 started=true;el('.lead').hidden=true;v.controls=true;seek();
 const prom=v.play();if(prom)prom.catch(err=>{if(err.name!=='AbortError'){v.controls=true;if(v.error)id('error').hidden=false}})
}
function playmark(n,manualSearch=false){
 if(n<0||n>=current.marks.length)return;
 manual=0;
 if(!manualSearch){query.value='';filter()}
 pending=current.marks[n][0];seek();sync(true);start();
 if(window.innerWidth<=870&&el('.window').getBoundingClientRect().top<0)el('.window').scrollIntoView({block:'center',behavior:'instant'})
}
function simplify(text){return text.toLowerCase().normalize('NFKD').replace(/[\s&.,/:·_()’\u0300-\u036f-]+/g,'')}
const aliases={
 'Jeremy Bentham Room':'JBR 杰里米边沁厅 jeremy bentham seminar',
 'Student Centre':'SC student center 学生中心',
 'Institute of Education':'IOE 教育学院',
 '20 Bedford Way':'IOE 教育学院',
 'Mathematics':'maths building 数学楼',
 'Physics & Astronomy':'physics building 物理楼',
 'Orchestra Pit':'pit pitch 乐池 music',
 'Bloomsbury Theatre':'blooms theatre 剧场 戏院',
 'Main Quad':'Main quadrangle 主院 大庭院',
 'Cruciform Building':'Cruciform 十字楼',
 'Phineas':'phynieas',
 'Lower Refectory':'食堂 食堂餐厅 canteen',
 'The Dome':'dome 穹顶',
 'The Bartlett':'建筑学院'
};
function filter(){
 const term=simplify(query.value);
 let matches=0;
 for(let b of markKeys){b.hidden=!b.dataset.search.includes(term);if(!b.hidden)matches++}
 list.scrollTop=0;id('nohits').hidden=!!matches;
 if(!term)intoView();
}
function indexPlaces(){
 el('.hot').replaceChildren();list.replaceChildren();query.value='';manual=0;
 markKeys=current.marks.map(([f,en,zh],i)=>{
   const b=button(list,'',()=>playmark(i,true));
   b.dataset.frame=f;b.dataset.search=simplify(zh+' '+en+' '+(aliases[en]||''));
   b.innerHTML='<time class="clock">'+tc(f)+'</time><span><strong>'+html(zh)+'</strong><small lang="en">'+html(en)+'</small></span><svg aria-hidden="true"><use href="#triangle"/></svg>';
   return b;
 });
 let empty=document.createElement('p');empty.id='nohits';empty.hidden=true;empty.textContent='这部片里没找到这个地点。可切换到《课间》长片试试。';list.append(empty);
 const shortcut=current.key==='tall'?['主庭院','上课路上','课间','剧场与回程']:['主庭院','边沁厅','学生中心','乐池','C 排','剧院'];
 for(let name of shortcut){
  const i=current.marks.findIndex(q=>q[2].includes(name));
  if(i>=0&&el('.hot').childElementCount<4)button(el('.hot'),name,()=>playmark(i))
 }
 list.scrollTop=0;spot=-1;
}
function link(txt,href,small='',download=false){
 const a=document.createElement('a');a.href=href;a.textContent=txt;
 if(download){a.download='';a.innerHTML='<svg aria-hidden="true"><use href="#arrow"/></svg>'+html(txt)}
 if(small){let span=document.createElement('small');span.textContent=small;a.append(span)}
 id('links').append(a);
}
function choose(key,auto=false,fromGrid=false){
 let m=films.find(f=>f.key===key)||films[0];
 if(current!==m){
  v.pause();current=m;pending=-1;v.controls=false;el('.lead').hidden=false;started=false;
  el('.window').dataset.position=['open','release'].includes(m.key)?'right':'centre';
  el('.screen').classList.toggle('tall',m.width==='竖屏');
  id('error').hidden=true;
  v.poster=m.cover;v.src=m.mp4;v.setAttribute('aria-label',m.title);v.load();
  id('title').textContent=m.title;id('en').textContent=m.en;id('summary').textContent=m.summary+'　';
  const music=document.createElement('span');music.style.whiteSpace='nowrap';music.textContent='原创配乐《'+m.tune+'》';id('summary').append(music);
  id('kind').textContent=m.kind;id('length').textContent=m.duration+'   /   '+m.shape.join(' × ');
  id('links').replaceChildren();
  link('下载 MP4',m.mp4,m.mb+' MB',true);
  if(m.master)link(m.master[1],m.master[0],(m.master[2]>999?(m.master[2]/1000).toFixed(1)+' GB':m.master[2]+' MB'));
  link('发布文案',m.caption);link('发布包',m.bundle);link('海报',m.cover);
  for(let [title,path]of m.extra)link(title,path);
  v.title=m.title+'　/　原创配乐 '+m.tune;
  indexPlaces();nodes('.tile').forEach(b=>b.setAttribute('aria-current',b.dataset.key===m.key));fit();sync(true)
 }
 if(fromGrid){
  try{history.replaceState(null,'','#'+m.key)}catch(_){}
  window.scrollTo({top:0,behavior:'instant'})
 }
 if(auto)start()
}
function showCategory(cat){
 category=cat;
 nodes('.choices button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.filter===cat));
 nodes('.tile').forEach(b=>b.hidden=cat!=='全部'&&cat!==b.dataset.form)
}
function build(){
 id('filmcnt').textContent=new Set(films.map(f=>f.series)).size+' 个片名　/　'+films.length+' 个剪辑版';
 for(const m of films){
  const t=button(el('.queue'),'',()=>choose(m.key,!v.paused,true));t.className='tile';t.dataset.key=m.key;t.dataset.form=m.width;
  t.setAttribute('aria-label',m.title+' '+m.kind+' '+m.duration);
  t.innerHTML='<span class="poster"><img alt="" src="'+m.cover+'" loading="lazy"><span class="length">'+m.duration+'</span><span class="watch">已选</span></span><span class="series"><b>'+html(m.title)+'</b><span class="fine">'+html(m.kind)+'</span></span>'
 }
 for(const form of ['全部','横屏','宽银幕','竖屏']){
  const count=films.filter(f=>form==='全部'||f.width===form).length;if(!count)continue;
  const b=button(el('.choices'),form+' '+count,()=>showCategory(form));b.dataset.filter=form;
 }
 showCategory('全部');
}
el('.lead').onclick=start;id('prev').onclick=()=>playmark(spot-1);id('next').onclick=()=>playmark(spot+1);
v.addEventListener('loadedmetadata',()=>{seek();sync(true)});
v.addEventListener('timeupdate',()=>sync());v.addEventListener('seeked',()=>sync(true));
v.addEventListener('error',()=>{id('error').hidden=false;el('.lead').hidden=true});
v.addEventListener('ended',()=>{v.controls=true});
query.addEventListener('input',filter);
query.addEventListener('keydown',e=>{
 if(e.key==='Enter'){const i=markKeys.findIndex(b=>!b.hidden);if(i>=0)playmark(i,true)}
 if(e.key==='Escape'){query.value='';filter();query.blur()}
});
for(const tag of ['wheel','touchstart','pointerdown'])list.addEventListener(tag,()=>manual=Date.now(),{passive:true});
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||e.target.matches('input,video,button,a'))return;
 if(e.key==='/'){e.preventDefault();query.focus()}
 if(e.key==='[')playmark(spot-1);
 if(e.key===']')playmark(spot+1);
 if(e.code==='Space'){e.preventDefault();v.paused?start():v.pause()}
});
function arrive(){let k=location.hash.slice(1);if(k==='playlist')return;choose(k==='home'?films[0].key:k)}
window.addEventListener('hashchange',arrive);
new ResizeObserver(fit).observe(el('.show'));build();choose(location.hash.slice(1)||films[0].key);
</script></body></html>"""
def main(o):
 series,items=films(o)
 assert series[0]['key']==('release'if o.release else 'open'if o.open else 'quad')
 assert len(series)==4+o.release+o.open+o.doors+o.seven+o.split
 for address in ['video/Campus/index.html','video/Campus/Evening.html','sections/rooms/index.html','Study017.md','London.html']:
  url(D/address)
 code=json.dumps(series,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
 b=(PAGE.replace('FILM_DATA',code)+'\n').encode()
 rec=dict(edition=vars(o).copy(),count=len(series),titles=len(set(k['series']for k in series)),
           entries=series,files=items,code=stat(Path(__file__)),sha256=hashlib.sha256(b).hexdigest())
 del rec['edition']['check'];del rec['edition']['quick']
 if o.check:
  assert OUT.read_bytes()==b and rec==read(SHEET)
 else:
  tmp=OUT.with_suffix('.draft');tmp.write_bytes(b);tmp.replace(OUT);SHEET.write_text(json.dumps(rec,ensure_ascii=False,indent=1)+'\n')
 print(rec['titles'],'titles,',rec['count'],'edits,',len(items),'films and masters.',OUT.name)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 for key in ['release','doors','open','seven','split','uhd','check','quick']:ap.add_argument('--'+key,action='store_true')
 o=ap.parse_args();assert not o.uhd or o.open
 main(o)
