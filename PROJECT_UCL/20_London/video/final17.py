"""Conform the 4:48 release strictly from pre-existing picture and sound.
No Blender scene or incomplete exposure is modified or used as a still.
Only closed GOPs around the changes are encoded. Preserve the original
frame hashes elsewhere, and compare the compressed sound sample by sample.
"""
from pathlib import Path
import os,sys,json,struct,math,itertools,hashlib,subprocess as sp,shutil,argparse,tempfile,zipfile,datetime
import campus17 as c,archive17 as A
from campus17 import D,V,C,H,T,FF0,COLOUR,sha,read,save
import projection17 as AV
OUT=C/'Release';LOG=H/'Release';W=T/'Release'
for path in (OUT,LOG,W):path.mkdir(exist_ok=True,parents=True)
original={1920:C/'UCL Between Lectures.mp4',3840:c.ORIGINAL}
dest={1920:OUT/'课间 · 门里.mp4',3840:V/'Between Lectures - Release UHD.mp4'}
regions={1920:[(2304,2394),(4698,4950),(6426,6498)],3840:[(2304,2400),(4656,4992),(6384,6528)]}
def plan():
 take=read(c.PLAN);assert take['code']==sha(Path(c.__file__))
 original_shots={r['shot']:r for r in read(c.SCRIPT)['items']}
 shots=take['shots'];i=0
 for r in shots:
  j=r['shot']
  if j==4:r.update(n=36,source=8)
  if j in (6052,6053):r['n']=original_shots[j]['end']
  if j==7:
   old=original_shots[6121]
   r.update(shot=6121,n=90,format=[3840,2160],source=old['first']-1,stock='Print',rig=old['rule'][0],description=old['source'])
  if j==8026:r.update(source=9,n=36)
  r['start']=i;i+=r['n'];r['stop']=i
  assert (r['part']-1)*576<=r['start']<i<=r['part']*576
 for v in take['labels']:
  if v['shot']==7:v['shot']=6121
  v['start']=next(q['start']for q in shots if q['shot']==v['shot'])
 for num,v in enumerate(take['labels']):
  if num+1<len(take['labels']):v['stop']=min(v['start']+max(121,next(q['n']for q in shots if q['shot']==v['shot'])),take['labels'][num+1]['start'])
  assert v['stop']>v['start']
 take['inputs']={s:sum(q['n']for q in shots if q['stock']==s)for s in ['Print','Metal','Cycles']}
 assert take['inputs']==dict(Print=6498,Metal=306,Cycles=108) and i==6912 and len(shots)==87
 assert all(q['start']==q['source']for q in shots if q['stock']=='Print')
 take['provenance']='Only existing complete frames. Bentham F009–F044, staircase F001–F072 and the original orchestra pit. No interpolated frames.'
 return take
def parts(edit,a,b):
 for q in edit['shots']:
  start=max(q['start'],a);end=min(q['stop'],b)
  if start<end:yield dict(q,start=start,stop=end,n=end-start,source=q['source']+start-q['start'])
def patches(w):
 edit=plan()
 save(LOG/'Plan.json',edit)
 for i,(a,b)in enumerate(regions[w]):
  rows=list(parts(edit,a,b));path=W/f'I{w}-{i}.mp4'
  journal=path.with_suffix('.json')
  origin=dict(width=w,first=a,end=b,shots=rows,method='native.2'if w==1920 else'native.1')
  if path.is_file() and journal.is_file() and read(journal)['input']==origin and read(journal)['sha256']==sha(path):continue
  print('Existing footage',w,a,b,[r['shot']for r in rows],flush=True)
  tmp=W/f'Part{w}.mp4'
  writer=['-c:v','libx264','-threads','3','-profile:v','high','-level:v','4.1','-crf','17','-preset','fast',
     '-maxrate','16500k','-bufsize','33000k','-vf','setsar=1,format=yuv420p','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0'] if w==1920 else ['-c:v','h264_videotoolbox','-b:v','95000k','-profile:v','high','-realtime','false',
     '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-movflags','+write_colr']
  cmd=[*FF0,'-f','rawvideo','-s',f'{w}x{w*9//16}','-pix_fmt','yuv420p','-r','24','-i','pipe:0',
        '-an',*writer,*COLOUR,'-g','48','-video_track_timescale','12288',tmp]
  n=a;table=W/f'I{w}-{i}.u8'
  with sp.Popen(cmd,stdin=sp.PIPE)as sink,table.open('wb')as timeline:
   try:
    for r in rows:
     assert n==r['start']
     for frame in c.signal(w,r):
      timeline.write(c.probe(frame,w).tobytes());sink.stdin.write(frame);n+=1
   finally:sink.stdin.close()
   if sink.wait():raise RuntimeError('patch')
  assert n==b and table.stat().st_size==128*72*(b-a)
  tmp.replace(path)
  save(journal,dict(input=origin,sha256=sha(path),probe=sha(table)))
  print(path.name,path.stat().st_size,flush=True)


import bisect
def atom(k,x):return struct.pack('>I4s',len(x)+8,k)+x
def table(col):return struct.pack('>'+str(len(col))+'I',*col)
def columns(buf):return list(struct.unpack('>'+str(len(buf)//4)+'I',buf))
def ntbl(xs):return b'\0'*4+table([len(xs)]+xs)
def inspect(path):
 f=path.open('rb');top=[]
 while f.tell()<path.stat().st_size:
  p=f.tell();size,k=struct.unpack('>I4s',f.read(8))
  assert size>=8
  top.append((p,size,k))
  if k==b'moov':moov=f.read(size-8)
  else:f.seek(size-8,1)
 f.close()
 def vid(t):
  return dict(A.atoms(dict(A.atoms(t))[b'mdia']))[b'hdlr'][8:12]==b'vide'
 track=next(v for k,v in A.atoms(moov)if k==b'trak'and vid(v))
 m=dict(A.atoms(track))[b'mdia'];d=dict(A.atoms(m));assert A.u32(d[b'mdhd'],12)==12288
 tab=dict(A.atoms(dict(A.atoms(d[b'minf']))[b'stbl']))
 cs=columns(tab[b'stco'][8:]);sizes=columns(tab[b'stsz'][12:]);length=len(sizes)
 assert length==A.u32(tab[b'stsz'],8)and tab[b'stts'][8:]==table([length,512])
 seq=list(struct.iter_unpack('>III',tab[b'stsc'][8:]))+[(len(cs)+1,0,0)]
 pos=[]
 for (j,n,ident),(next_,_,_)in zip(seq,seq[1:]):
  assert ident==1
  for start in cs[j-1:next_-1]:
   for i in range(n):
    pos.append(start);start+=sizes[len(pos)-1]
 assert len(pos)==length and pos==sorted(pos)
 keys=[k-1 for k in columns(tab[b'stss'][8:])]
 order=[]
 if b'ctts'in tab:
  for n,w in struct.iter_unpack('>II',tab[b'ctts'][8:]):order.extend([w]*n)
  assert len(order)==length
 head=tab[b'stsd'];off=head.index(b'avcC')
 conf=head[off+4:off-4+A.u32(head,off-4)]
 return dict(path=path,moov=moov,track=track,top=top,table=tab,pos=pos,sizes=sizes,keys=keys,order=order,config=conf)
def batches(w):
 x=inspect(original[w]);assert len(x['pos'])==6912
 chunks=[]
 for i,(a,b)in enumerate(regions[w]):
  y=inspect(W/f'I{w}-{i}.mp4')
  assert a in x['keys'] and b in x['keys']and len(y['pos'])==b-a and y['keys'][0]==0
  assert y['config']==x['config'],(y['config'].hex(),x['config'].hex())
  assert bool(x['order'])==bool(y['order'])
  for k in [x,y]:
   if not k['order']:continue
   start=a if k is x else 0
   times=[n+v//512 for n,v in enumerate(k['order'][start:start+b-a])]
   assert min(times)==2 and max(times)==len(times)+1 and len(set(times))==b-a
  chunks.append((a,b,y))
 return x,chunks
def details(w):
 for p in [original[w],*(W/f'I{w}-{i}.mp4'for i in range(3))]:
  if not p.exists():continue
  a=inspect(p)
  print(p.name,a['top'][:5],len(a['pos']),list(a['table']),a['config'].hex(),a['order'][:4])


def test(w):
 if w!=1920:return
 orig=inspect(original[1920])['config']
 for crf in ['17.5','14','17','18']:
  f=W/'Colour.mp4'
  sp.run([*FF0,'-f','lavfi','-i','color=c=gray:s=1920x1080:r=24:d=0.5','-vf','setsar=1,format=yuv420p',
   '-c:v','libx264','-threads','3','-profile:v','high','-level:v','4.1','-crf',crf,'-preset','fast',
   '-maxrate','16500k','-bufsize','33000k',*COLOUR,'-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-g','48','-video_track_timescale','12288',f],check=True)
  hdr=inspect(f)['config']
  print(crf,orig==hdr,hdr.hex())
 print('original',orig.hex())


def combine(x,chunks):
 # Replace whole closed groups, leaving the original interleaving,
 # chapter stream, channel layout and edit list intact.
 sizes=x['sizes'][:];order=x['order'][:];keys=set(x['keys'])
 packets={}
 for a,b,p in chunks:
  with p['path'].open('rb')as f:
   for i,(pos,n)in enumerate(zip(p['pos'],p['sizes'])):
    f.seek(pos);data=f.read(n);assert len(data)==n
    packets[a+i]=data
  keys.difference_update(range(a,b));keys.update(a+k for k in p['keys'])
  sizes[a:b]=p['sizes']
  if order:order[a:b]=p['order']
 v={b'stss':ntbl(sorted(i+1 for i in keys)),b'stsz':table([0,0,len(sizes)]+sizes)}
 if order:
  runs=[(len(list(g)),value) for value,g in itertools.groupby(order)]
  v[b'ctts']=table([0,len(runs)]+[n for row in runs for n in row])
 assert [q[2]for q in x['top']]==[b'ftyp',b'moov',b'free',b'mdat']
 shift=sum(len(value)-len(x['table'][k])for k,value in v.items())
 original=x['pos']
 rise=[0]+list(itertools.accumulate(b-a for a,b in zip(x['sizes'],sizes)))
 def offset(w):return w+shift+rise[bisect.bisect_left(original,w)]
 def make(data,video=False):
  result=[]
  for k,z in A.atoms(data):
   if k in (b'trak',b'mdia',b'minf',b'stbl'):
    z=make(z,z==x['track'] if k==b'trak' else video)
   elif k==b'stco':
    z=z[:8]+table([offset(o)for o in columns(z[8:])])
   elif k==b'co64':raise ValueError('unexpected 64 bit offsets')
   elif video and k in v:z=v[k]
   result.append(atom(k,z))
  return b''.join(result)
 header=atom(b'moov',make(x['moov']));assert len(header)==x['top'][1][1]+shift
 return header,packets,rise[-1]
def samples(m):
 with m['path'].open('rb')as f:
  for a,n in zip(m['pos'],m['sizes']):
   f.seek(a);b=f.read(n)
   assert len(b)==n
   yield hashlib.sha256(b).digest()
def audit(x,y,packets):
 z=inspect(y);assert z['config']==x['config']and len(z['pos'])==6912
 if z['order']:assert sorted(j+v//512-2 for j,v in enumerate(z['order']))==list(range(6912))
 seen=set();same=0
 for n,(base,t)in enumerate(zip(samples(x),samples(z),strict=True)):
  if n in packets:assert hashlib.sha256(packets[n]).digest()==t
  else:assert base==t;same+=1
  seen.add(t)
 assert len(seen)==6912
 def audio(movie):
  text=sp.check_output([*FF0,'-i',movie,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'])
  return text.decode().strip()
 sound=audio(y);assert sound==audio(x['path'])
 meta=A.tracks(y);assert meta['frames']==6912
 return dict(**meta,audio_digest=sound,unchanged=same,unique=len(seen),sha256=sha(y))
def film(w):
 src,rolls=batches(w)
 header,packets,rise=combine(src,rolls)
 target=dest[w];temp=target.with_suffix('.assembling.mp4')
 assert shutil.disk_usage(W).free>src['path'].stat().st_size+2_000_000_000
 print('Join',w,len(packets),len(header),rise,flush=True)
 with src['path'].open('rb')as f,temp.open('wb')as s:
  def copy(n):
   assert n>=0
   while n:
    data=f.read(min(n,2**20));assert data;s.write(data);n-=len(data)
  copy(src['top'][0][1]);s.write(header)
  f.seek(src['top'][2][0]);copy(src['top'][2][1])
  n,k=struct.unpack('>I4s',f.read(8));assert k==b'mdat'
  s.write(struct.pack('>I4s',n+rise,k))
  for j in sorted(packets):
   copy(src['pos'][j]-f.tell());f.seek(src['sizes'][j],1);s.write(packets[j])
  shutil.copyfileobj(f,s,2**20)
 result=audit(src,temp,packets)
 assert result['dimensions']==[w,w*9//16]
 edit=read(LOG/'Plan.json');assert edit==plan()
 more=c.transmission(temp,w,edit);assert more['sha256']==result['sha256']
 result.update(file=target.relative_to(D).as_posix(),table=sha(LOG/'Plan.json'),input=sha(original[w]),
  chapters=more['chapters'],ranges=regions[w],bytes=temp.stat().st_size)
 temp.replace(target)
 save(LOG/f'Conform{w}.json',result)
 print(w,result['frames'],result['unique'],result['unchanged'],len(result['chapters']),result['bytes'],flush=True)
def play(w):
 key='release'+str(w)
 report=read(LOG/f'Conform{w}.json');assert report['sha256']==sha(dest[w])
 AV.shows[key]=(dest[w],6912,w,w*9//16,8)
 AV.validate(key,False)

def deliver(w):
 patches(w)
 film(w)


def materials():
 import open_house17 as pub
 import csv,io
 edit=plan()
 files={}
 source=C/'Open Edit'
 route=(source/'沿途地点.md').read_text().replace('01:41.25','01:39.75')
 assert all('| '+pub.time(v['start'])+' |' in route for v in edit['labels'])
 rows=list(csv.reader(io.StringIO(pub.cues(edit))))
 for row,shot in zip(rows[1:],edit['shots'],strict=True):
  if shot['stock']=='Metal':row[-1]=str(shot['source']+c.I.CUT[shot['shot']][0])
 assert len(rows)==88 and sum(int(y[4])for y in rows[1:])==6912
 sheet=io.StringIO();csv.writer(sheet).writerows(rows)
 guide=pub.GUIDE.split('这次重剪')[0]+"""本次发布
共 12 章、87 个镜头、6,912 帧。边沁厅先从露台看向拱窗，再到听众身后。餐厅从 01:39.75 开始。03:18 走进学生中心大阶梯，04:24 俯看乐池，接着是谱架、大提琴和键盘。
保留前版 6,498 帧，换入六段已有的 4K 镜头 306 帧和两段 2048 × 1152 的 Cycles 原帧 108 帧。4K 母版中这 4.5 秒按原画幅放大。随包的 1080p 版没有低于输出尺寸的素材。地名已入画，SRT 可按需选用。
建筑根据公开图纸、实景照片和地理资料重建，部分房间尺寸、陈设、人物和活动为推定。片中的地点顺序仅供观看。
发布时请保留文案所附的素材署名。

"""+c.CREDIT+'\n'
 files={'镜头表.csv':'\ufeff'+sheet.getvalue(),'沿途地点.md':route,'放映与署名.txt':guide}
 for code,name in [('en','English'),('zh','中文'),('both','双语')]:
  s=pub.subtitle(edit,code);assert s.count('-->')==55;files[name+'.srt']=s
 for name in ('发布文案.txt','Concertino.m4a','主庭院 · 横版.jpg','门里 · 封面.jpg'):
  files[name]=(source/name).read_bytes()
 return {k:v.encode() if isinstance(v,str)else v for k,v in files.items()}
def package(confirm):
 items=materials();receipt=LOG/'Pack.json'
 clip=dest[1920];members={clip.name:read(LOG/'Conform1920.json')['sha256']}
 assert sha(clip)==members[clip.name]
 for name,data in items.items():
  f=OUT/name
  if not confirm:f.write_bytes(data)
  assert f.read_bytes()==data
  members[name]=sha(f)
 assert len(members)==11
 path=OUT/'课间 · 发布包.zip'
 if not confirm:
  work=path.with_suffix('.partial')
  with zipfile.ZipFile(work,'w',compression=zipfile.ZIP_STORED)as z:
   for key in members:z.write(OUT/key,key)
  work.replace(path)
 with zipfile.ZipFile(path)as z:
  assert z.namelist()==list(members)
  for key,h in members.items():
   with z.open(key)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h
 save(receipt,dict(files=members,bytes=path.stat().st_size,sha256=sha(path)),confirm)
 print('Verified',len(members),'release files',path.stat().st_size,flush=True)
def kit(w):
 if w==1920:package(False)
def check(w):
 result=read(LOG/f'Conform{w}.json')
 assert result['table']==sha(LOG/'Plan.json') and read(LOG/'Plan.json')==plan()
 assert result['input']==sha(original[w])and sha(dest[w])==result['sha256']
 x,parts=batches(w)
 a=audit(x,dest[w],combine(x,parts)[1])
 assert all(result[k]==v for k,v in a.items())
 AV.shows['release'+str(w)]=(dest[w],6912,w,w*9//16,8)
 AV.validate('release'+str(w),True)
 if w==1920:package(True)
 print('Verified',w,result['unique'],result['audio_digest'])


if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('task',choices=('patches','details','test','film','play','kit','check','deliver','qa'));ap.add_argument('width',nargs='*',type=int)
 q=ap.parse_args()
 for width in q.width or [1920,3840]:
  assert width in dest
  globals()[q.task](width)
