"""Catalogue the signed-off edits across the campus series.
Read the movie sample tables without decoding a second proxy. The output
links to the existing local files. No stills, rehearsal reels, language
variants, clips, unapproved takes or alternate encodes are counted twice.
"""
from pathlib import Path
import os,hashlib,struct,json,urllib.parse,html,argparse,datetime
from fractions import Fraction
D=Path(__file__).resolve().parents[1];P=D.parent;V=D/'video';H=D/'logs/Halls16'
PAGE=P/'影片总目.html'
LOG=H/'FilmIndex17.json'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def href(p):
 assert p.is_file()
 return urllib.parse.quote(p.resolve().relative_to(P).as_posix(),safe="/-_.")
def file(s):
 f=(P/urllib.parse.unquote(s)).resolve(strict=True)
 assert f.is_relative_to(P) and f.is_file()
 return f
def u32(d,i=0):return int.from_bytes(d[i:i+4],'big')
def atoms(d):
 off=0
 while off<len(d):
  a=u32(d,off);kind=d[off+4:off+8];head=8
  if a==1:a=int.from_bytes(d[off+8:off+16],'big');head=16
  elif a==0:a=len(d)-off
  assert a>=head and off+a<=len(d)
  yield kind,d[off+head:off+a]
  off+=a
def tracks(p):
 with p.open('rb')as f:
  end=p.stat().st_size;buf=None;spans=[]
  while f.tell()<end:
   n,k=struct.unpack('>I4s',f.read(8));header=8
   if n==1:n=struct.unpack('>Q',f.read(8))[0];header=16
   if n==0:n=end-f.tell()+header
   assert header<=n<=end-f.tell()+header
   if k==b'moov':
    assert not buf and n<24_000_000
    buf=f.read(n-header)
   else:
    if k==b'mdat':spans.append((f.tell(),f.tell()+n-header))
    f.seek(n-header,1)
 assert buf and spans
 data={}
 for k,tr in atoms(buf):
  if k!=b'trak':continue
  track=dict(atoms(tr));media=dict(atoms(track[b'mdia']))
  typ=media[b'hdlr'][8:12].decode('ascii')
  if typ not in ('vide','soun'):continue
  md=media[b'mdhd'];ts=u32(md,20 if md[0]==1 else 12)
  table=dict(atoms(dict(atoms(media[b'minf']))[b'stbl']))
  codec=table[b'stsd'][12:16].decode('ascii')
  hz=table[b'stts']
  times=list(struct.iter_unpack('>II',hz[8:]))
  assert len(times)==u32(hz,4)
  ticks=sum(n*t for n,t in times);samples=sum(n for n,_ in times)
  assert samples==u32(table[b'stsz'],8)
  chunk=table.get(b'stco',table.get(b'co64'))
  pos=[v for v, in struct.iter_unpack('>I'if b'stco'in table else '>Q',chunk[8:])]
  assert pos and len(pos)==u32(chunk,4) and all(any(a<=v<b for a,b in spans)for v in pos)
  if typ=='vide':
   assert 'frames' not in data and codec in ('avc1','hvc1')
   assert all(24*t==ts for n,t in times)
   w,h=struct.unpack('>II',track[b'tkhd'][-8:])
   data.update(frames=samples,dimensions=[w>>16,h>>16],codec=codec)
  else:
   data.setdefault('audio',[]).append(dict(codec=codec,seconds=round(ticks/ts,5)))
 assert all(abs(a['seconds']-data['frames']/24)<.125 for a in data['audio'])
 return data
def verify(row):
 assert row['decoded_frames']>0 and abs(row['decoded_audio_samples']-row['desired_samples'])<=2048
 return row['decoded_frames']
def entries(fast=False):
 items=[];seals={}
 def media(f,pin,n,shape=None):
  link=href(f)
  assert len(pin)==64
  if link in seals:assert pin==seals[link]['sha256']
  else:
   q=tracks(f);assert q['frames']==n and (not shape or q['dimensions']==shape),(f.name,q,n,shape)
   if not fast:assert sha(f)==pin,f
   seals[link]=dict(**q,bytes=f.stat().st_size,sha256=pin)
  return link
 current=read(H/'Showcase17.json')
 assert sha(P/'放映单.html')==current['sha256']
 for r in current['entries']:
  ids=[r['mp4']]+([r['master'][0]]if r['master']else[])
  arr=[media(file(link),current['files'][link]['sha256'],r['frames'],r['shape']if i==0 else None)for i,link in enumerate(ids)]
  items.append(dict(id=r['key'],series=r['series'],zh=r['title'],en=r['en'],note=r['summary'],
    cover=href(file(r['cover'])),group='本辑',tune=r['tune'],sources=arr,guide=href(P/'放映单.html')+'#'+r['key'],
    places=' '.join(' '.join(map(str,row[1:]))for row in r['marks']),info=r['kind'],alt=r['master'][1]if r['master']else None))
 assert len(items)==current['count']
 extra=[
  ('passage','两扇门之间','Between Two Gates','从南门走入达尔文楼，经过材料图书馆，在马利特巷收尾。','Lanterns','UCL Wide.jpg','UCL 96s.mp4'),
  ('refrain','两扇门之间 · 竖剪','Refrain','南门、达尔文楼、制造研究所和马利特巷的竖幅剪辑。','Refrain','UCL Tall.jpg','UCL 48s.mp4'),
  ('arrival','走进三栋楼','Walking In','每栋楼 20 秒。走过教育学院的大堂、拉姆齐宿舍的楼梯和数学楼的走廊。','Landings','','')]
 phone=read(D/'logs/Social15.json')
 for key,zh,en,note,tune,poster,social in extra:
  d=read(D/('logs/film_'+key+'.json'));n=verify(d['decode'])
  assert n==d['frames'] and n*2000==d['decode']['desired_samples']
  alts=[media(D/d['file'],d['movie_sha256'],n,d['resolution'])]
  if social:
   x=next(a for a in phone['files']if a['bind']['name']==social)
   assert x['bind']['source']==d['movie_sha256'] and verify(x['qa'])==n
   alts.insert(0,media(V/'Share'/social,x['sha256'],n))
  cover=V/'Share'/poster if poster else D/'proofs/WalkingIn/Compare/014-2308.jpg'
  guide=V/'Share/index.html'if poster else D/'fronts/WalkingIn.html'
  terms=' '.join(r['name']for r in d['chapters'])+(' IOE Ramsay Maths' if key=='arrival' else ' 南区')
  items.append(dict(id=key,zh=zh,series=zh.split(' · ')[0],en=en,note=note,cover=href(cover),group='前作',
      sources=alts,tune=tune,guide=href(guide),places=terms,info='室内' if key=='arrival' else '南区',alt='4K 母版' if key!='refrain' else '4K 无字版'))


 catalog=json.JSONDecoder().raw_decode((D/'London.html').read_text().split('const PROGRAM = ')[1])[0]
 for r in catalog['movies']:
  code=r['id']
  if code=='shower':continue  # The exhibition shows one Wilkins sequence, not the finished 60 s negative.
  if code=='call':
   d=read(D/'logs/finish_Before the Call.json');n=d['video_frames']
   assert n*2000==d['audio_samples'] and d['sha256']==r['hash']
  else:
   d=read(D/('logs/film_'+code+'.json'));n=verify(d['qc'])
   assert d['movie_sha256']==r['hash'] and d['file']==r['file'] and d['frames']==n
  topic='东校区'if code in ['east','thornton']else '剧场'if code=='call'else '主校区'
  where={'call':'Bloomsbury Theatre 乐池 剧院','east':'Marshgate UCL East','thornton':'UCL East Thornton',
    'walk':'Main Library Donaldson Wilkins 图书馆','bedford':'IOE Gordon Square 教育学院','turn':'Main Quad 十字楼','orbit':'Main Quad Wilkins','fields':'Main Quad 风场 日照 温度','day':'日照 阴影'}.get(code,'')
  items.append(dict(id=code,series=r['cn'],zh=r['cn'],en=r['name'],note=r['zh'].split(' 默认')[0],cover=href(D/r['art']),
    group='前作',tune=r['music'] or '环境声',sources=[media(D/r['file'],r['hash'],n,r['size'])],guide=href(D/'London.html'),places=where,info=topic,alt=None))
 assert len(items)-current['count']==12 and len(set(m['id']for m in items))==len(items)
 assert len(set(seals[s['sources'][0]]['sha256']for s in items))==len(items)
 return items,seals
def duration(n):
 t=round(n/24)
 return f'{t//60:02d}:{t%60:02d}'
def label(items,seals):
 a=len(set(r['series']for r in items));c=sum(q['group']=='本辑'for q in items)
 seconds=sum(seals[q['sources'][0]]['frames']for q in items)/24
 return dict(edits=len(items),titles=a,current=c,archive=len(items)-c,duration=duration(seconds*24),frames=round(seconds*24))


def layout(rows,seals):
 esc=html.escape
 summary=label(rows,seals);out=[]
 for j,m in enumerate(rows,1):
  source=m['sources'][0];r=seals[source]
  w,h=r['dimensions'];t=duration(r['frames']);orientation='竖屏'if w<h else '宽银幕'if w/h>2 else '横屏'
  f='now' if m['group']=='本辑'else 'old'
  jump=m['guide']if f=='now'else source
  links=[]
  def add(path,caption):
   links.append(f'<a href="{esc(path)}">{esc(caption)}</a>')
  if f=='now':add(m['guide'],'按地点看')
  add(source,'MP4　'+str(round(r['bytes']/1e6))+' MB')
  if len(m['sources'])>1:add(m['sources'][1],m['alt'])
  if f=='old' and m['id']in('arrival','passage','refrain'):add(m['guide'],'相关资料')
  line=' '.join((m['zh'],m['en'],m['note'],m['places'],m['tune'],m['info'],orientation))
  out.append(f"""<article id="{m['id']}" data-kind="{f}" data-index="{esc(line)}" data-seconds="{r['frames']/24:g}" data-type="{orientation}" data-n="{r['frames']}">
    <div class="num">{j:02d}</div>
    <a class="thumb" aria-label="播放{esc(m['zh'])}" href="{esc(source)}"><img loading="lazy" src="{m['cover']}" alt=""><span><svg viewBox="0 0 16 16"><path fill="currentColor" d="M4 2 14 8 4 14Z"/></svg></span></a>
    <div class="work"><div class="line"><a class="name" href="{esc(jump)}">{esc(m['zh'])}</a><i lang="en">{esc(m['en'])}</i></div>
    <p>{esc(m['note'])}</p><div class="sources">{''.join(links)}</div></div>
    <div class="type"><b>{m['group']}　/　{esc(m['info'])}</b><span>{w} × {h}　{orientation}</span><small>{esc(m['tune'])}</small></div>
    <time title="{r['frames']} 帧 · 24 fps">{t}</time></article>""")
 template=Path(__file__).with_name('archive17.html').read_text()
 names={'SHELF':'\n'.join(out),'RUN':summary['duration'],'WORKS':summary['titles'],'EDITS':summary['edits'],
        'CURRENT':summary['current'],'OLDER':summary['archive'],'LEAD':href(V/'Campus/frames/House.jpg'),
        'FIRST':esc(rows[0]['zh']),'START':esc(rows[0]['guide'])}
 for k,v in names.items():
  key='{{'+k+'}}'
  assert key in template,key
  template=template.replace(key,str(v))
 assert '{{'not in template
 return template.encode('utf-8')
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--check',action='store_true');ap.add_argument('--quick',action='store_true')
 opt=ap.parse_args()
 rows,seals=entries(opt.quick)
 page=layout(rows,seals)
 data=dict(code=sha(Path(__file__)),template=sha(Path(__file__).with_name('archive17.html')),
   programme=sha(H/'Showcase17.json'),items=rows,files=seals,summary=label(rows,seals),sha256=hashlib.sha256(page).hexdigest())
 if opt.check:
  assert page==PAGE.read_bytes() and data==read(LOG)
 else:
  for path,content in [(PAGE,page),(LOG,(json.dumps(data,indent=1,ensure_ascii=False)+'\n').encode())]:
   work=path.with_suffix('.pending');work.write_bytes(content);work.replace(path)
 print(data['summary'],len(seals),'MP4s', 'local tables' if opt.quick else 'tables + file hashes')
if __name__=='__main__':main()
