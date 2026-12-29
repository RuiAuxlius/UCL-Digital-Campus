"""Seven / negative recorder
Three direct-from-render encodes per strip. A 3,840-wide lens feeds every
Metal shot. The new Cycles exposures enter at 2,048 by 858 in 16 bit RGB.
The first two prints never exceed the source width. The separate wide
edit keeps the native 3840 x 1608 frames and fits its eight 2K sequences
with Lanczos in 16-bit precision before colour conversion.
A manifest records each strip. Use --film to assemble committed strips.
"""
from seven_light17 import *
from seven_audio17 import MIX,SAMPLE,TOTAL
import dispatch15 as dispatch
from opening16 import coded
from finish15 import chunks
import re,os,shutil,time,itertools
LEDGER=L/'Picture.json'
DIR=T/'Print'
PATTERN=(12,15,14)
WIDE=MASTER.with_name('Half Past Seven Wide.mp4')
GATES=(*SIZES,(3840,1608))
def record(j,i,root=DIR):return root/f'S{j:02d}-{i}.mp4'
def look(seq):
 binding(seq,True)
 assert read(L/'Sound.json')['pcm']==sha(MIX)
 assert read(L/'Sound.json')['source']['edit']==sha(L/'Camera.json')
 return dict(program=sha(Path(__file__)),grade=sha(L/'Grade.json'),source=sha(SPLIT),type=sha(T/'Seven.ass'),
        job=sha(Path(dispatch.__file__)),mix=sha(MIX))
def byrun(seq):
 out=[list(t)for j,t in itertools.groupby(seq,key=lambda r:r['take'])]
 assert len(out)==17 and all(len(set(r['site'] for r in rows))==1 for rows in out)
 assert sum(sum(r['n'] for r in rows)for rows in out)==LENGTH
 return out
def cameras(rows):
 patches=[];objects=[]
 for r in rows:
  j=r['shot'];source=stage(r['site'])/f'cam{j}.ucl'
  assert sha(source)==r['lens']
  job=r['job'].copy()
  assert job['taps']==8 and job['first']==r['start']and job['last']==r['stop']
  assert r['stop']-r['start']+1==r['n']
  assert r['engine']in ('London016','LondonCamera016')
  patches.append(job)
  objects.append(r['engine'][:-3])
 return patches,objects
def cycles(rows):
 items=[]
 for r in rows:
  j=r['shot'];assert 1<=j<=8 and r['n']==72
  cfg=read(negative(j,1).with_suffix('.json'))['state']
  assert cfg['mode']=='print' and cfg['spp']>=12
  for n in range(1,73):
   p=negative(j,n);d=read(p.with_suffix('.json'))
   assert d['state']['frame']==n and d['state']['spp']==cfg['spp']and d['sha256']==sha(p)
   with p.open('rb')as f:
    raw=f.read(26)
   assert raw[24:]==bytes((16,2)) and [int.from_bytes(raw[x:x+4],'big')for x in (16,20)]==[W,H]
   items.append((p,d['sha256']))
 assert len(set(y for _,y in items))==len(items)
 return items
def graph(rows,width):
 start=rows[0]['begin'];end=rows[-1]['end']
 head=''if rows[0]['site']=='Cycles' else crop(rows,width)+','
 top=f'[0:v]{head}format=gbrp16le,settb=1/24,setpts=N,split=3[u][v][wide]'
 lines=[top]
 for i,(w,h)in enumerate(GATES):
  transfer=colour(rows,w,h)
  link=lettering(i,rows)if i==1 else ""
  lines.append(f'[{("u","v","wide")[i]}]'+transfer+link+f'[out{i}]')
 return ';'.join(lines)
def options(i,rows,file):
 pos=rows[0]['begin']
 keys=','.join(f"{(r['begin']-pos)/24:.7f}"for r in rows)
 return ['-map','[out%d]'%i,'-map_metadata','-1','-an','-sn','-dn','-c:v','libx264',
     '-preset',('veryfast'if i==2 else'fast'),'-crf',str(PATTERN[i]),'-profile:v','high','-level:v',('5.1'if i==2 else'4.1'),
     '-pix_fmt','yuv420p','-g','72','-threads','2','-color_range','tv','-colorspace','bt709',
     '-color_primaries','bt709','-color_trc','bt709','-force_key_frames',keys,'-video_track_timescale','24000',
     '-x264-params','open-gop=0:rc-lookahead=15:ref=3:bframes=2:b-adapt=1:keyint=72:min-keyint=1',
     '-movflags','+faststart','-fps_mode','passthrough',file]
def writer(rows,outs,width):
 if rows[0]['site']=='Cycles':
  args=['-f','image2pipe','-c:v','png','-threads','2','-framerate','24','-i','pipe:0']
 else:
  args=['-f','rawvideo','-pix_fmt','rgba','-s',f'{width}x{width*9//16}','-r','24','-i','pipe:0']
 return [*BEG,*args,'-filter_complex_threads','2','-filter_complex',graph(rows,width),
     *options(0,rows,outs[0]),*options(1,rows,outs[1]),*options(2,rows,outs[2])]
def runner(r,w,job,engine):
 return [A.B/A.binary(engine),'--job',stage(r['site']),A.B/A.binary('london.metal'),str(w),job]
def print_roll(rows,outs,items,folder,width):
 folder.mkdir(exist_ok=True,parents=True)
 cmd=writer(rows,outs,width)
 feed=rows[0]['site']=='Cycles'
 if not feed:
  patches,engines=cameras(rows)
  batch=folder/'jobs.json';dump(batch,patches)
  # Execute complete cameras in the approved native renderer order.
  # The .cube and .ass files are relative to the recorder directory.
  for name in list(PROFILES)+['Seven']:
   ref=T/(name+('.ass'if name=='Seven'else'.cube'))
   join(ref,folder/ref.name,False)
  def native(file,width,name='London'):return runner(rows[0],width,file,name)
  dispatch.encode(cmd,native,width,batch,engines)
 else:
  with sp.Popen(cmd,cwd=T,stdin=sp.PIPE)as take:
   try:
    for k,(p,h)in enumerate(items):
     if k%72==0:wait_for_view();reserve_check()
     with p.open('rb')as f:shutil.copyfileobj(f,take.stdin,1024*512)
   finally:take.stdin.close()
   if take.wait():raise RuntimeError('Negative stream was not accepted')
 return graph(rows,width)

def inspect(p,i,rows,final=False):
 n=sum(r['n']for r in rows);w,h=GATES[i]
 assert n==rows[-1]['end']-rows[0]['begin']+1
 # Decode exactly once, retaining a full timing record in addition to the
 # small luma buffer. A frozen frame, jump or hold is checked *within* a
 # camera, never smoothed away by averaging across a transition.
 r=sp.run([FF,'-hide_banner','-nostats','-nostdin','-xerror','-threads','2','-i',p,'-map','0:v:0','-an','-map_chapters','-1',
  '-filter_threads','1','-vf','scale=168:70:flags=area,format=gray,showinfo',
  '-fps_mode','passthrough','-f','rawvideo','pipe:1'],capture_output=True,check=True)
 text=r.stderr.decode(errors='replace')
 stream=next(z for z in text.splitlines()if 'Video: h264'in z)
 assert f'{w}x{h}'in stream and 'bt709'in stream and '24 fps'in stream and 'yuv420p'in stream,stream
 stamps=[(int(a),int(b),int(c)) for a,b,c in re.findall(r'\] n:\s*(\d+) pts:\s*(-?\d+) .*?iskey:(\d+)',text)]
 assert len(stamps)==n,(len(stamps),n,text[-890:])
 assert all(stamps[j][:2]==(j,1000*j)for j in range(n)),[(j,v)for j,v in enumerate(stamps)if v[:2]!=(j,1000*j)][:3]
 assert all(stamps[x['begin']-rows[0]['begin']][2]==1 for x in rows)
 assert 'moov'in chunks(p)
 pix=np.frombuffer(r.stdout,'u1').reshape(n,70,168)
 details=[]
 for x in rows:
  k=x['begin']-rows[0]['begin']
  a=pix[k:k+x['n']].astype('f');mean=a.mean((1,2))
  diff=np.abs(np.diff(a,axis=0)).mean((1,2));jump=np.abs(np.diff(mean))
  q=np.convolve(diff,[1.]*min(6,len(diff)),'valid')
  d=dict(shot=x['shot'],frames=len(a),mean=round(float(mean.mean()),3),delta=round(float(diff.max()),4),
       jump=round(float(jump.max()),4),difference=round(float(diff.min()),4),window=round(float(q.min()),5),
       weakest=int(np.argmin(q)+1),peak=int(np.argmax(jump)+1))
  if d['jump']>6.5 or d['delta']>16. or d['window']<.41:print('Review',d,flush=True)
  assert len(a)==x['n']and mean.min()>8 and mean.max()<241 and q.min()>.001 and d['jump']<23.5 and d['delta']<39.,d
  details.append(d)
 report=dict(bytes=p.stat().st_size,sha256=sha(p),frames=n,idr=sum(x[2]for x in stamps),
     dimensions=[w,h],luma=hashlib.sha256(r.stdout).hexdigest(),timecodes=identity(stamps),checks=details)
 if final:
  assert n==LENGTH and text.count('Chapter #0:')==len(MOTIONS),text[:1007]
  assert '48000 Hz, stereo' in text and 'Audio: aac'in text
  meta=sp.check_output([*BEG,'-i',p,'-f','ffmetadata','-']).decode().replace('\\=','=')
  from c8film16 import chapters_of
  chapters_of(meta,[m.replace('|','   /   ')for m in MOTIONS],24)
  assert NOTE in meta and all(m.replace('|','   /   ')in meta for m in MOTIONS),meta[:440]
  v=read(L/'Sound.json');assert v['pcm']==sha(MIX)
  def audio(f):
   a=sp.check_output([*BEG,'-i',f,'-vn','-map','0:a:0','-ac','2','-ar','48000','-f','s16le','-'])
   return np.frombuffer(a,'<i2').reshape(-1,2)
  s=audio(MIX);x=audio(p)
  assert len(s)==TOTAL<=len(x)<TOTAL+1024
  assert np.abs(x.astype('i4')).max()<32767
  corr=[]
  for k in range(6):
   a=s[k*PART*2000:(k+1)*PART*2000].astype('d').ravel();b=x[k*PART*2000:(k+1)*PART*2000].astype('d').ravel()
   corr.append(round(float(np.dot(a,b)/math.sqrt((a@a)*(b@b))),7))
  assert min(corr)>.986,corr
  level=A.P.c.levels(p)
  assert -19<level['lufs']<-14.7 and level['peak']<-1.095,level
  report.update(level=level,chapters=6,correlation=corr,samples=len(x),coded=coded(p))
 return report
def block(rows,mark,check,skip=False):
 j=rows[0]['take'];files=[record(j,b)for b in range(3)];folder=DIR/str(j)
 ledger=DIR/('S%02d.json'%j)
 onfilm=rows[0]['site']=='Cycles'
 inputs=cycles(rows)if onfilm else []
 k=2048 if onfilm else 3840
 if not onfilm:cameras(rows)
 params=dict(code=mark,data=identity(rows),source_width=k,graph=graph(rows,k),spp=8 if not onfilm else None,
    exposures=[m for _,m in inputs],grade=PATTERN[:],shots=[r['shot']for r in rows])
 params=json.loads(json.dumps(params))
 if ledger.is_file() and all(p.is_file()for p in files):
  u=read(ledger)
  if u['source']==params and all(sha(p)==v['sha256']for p,v in zip(files,u['print'],strict=True)):
   if check and not skip:
    for i,p in enumerate(files):assert inspect(p,i,rows)==u['print'][i],(p,i)
   print('Read strip',j,params['shots'],time.strftime('%H:%M:%S'),flush=True)
   return u
 if check:raise RuntimeError(f'Uncommitted strip {j}')
 wait_for_view();reserve_check();start=time.monotonic()
 print('Strip',j,[r['shot'] for r in rows],time.strftime('%H:%M:%S'),flush=True)
 paths=[p.with_suffix('.next.mp4')for p in files]
 print_roll(rows,paths,inputs,folder,k)
 report=[inspect(p,i,rows)for i,p in enumerate(paths)]
 for p,f in zip(paths,files,strict=True):p.replace(f)
 u=dict(source=params,print=report,seconds=round(time.monotonic()-start,2))
 dump(ledger,u);print('Printed strip',j,u['seconds'],'seconds',[x['bytes']for x in report],flush=True)
 return u
def movie(i,target,seq,rolls,check):
 listfile=DIR/('List%i.txt'%i)
 text=''.join("file '"+record(j,i).name+"'\n" for j in range(1,len(rolls)+1))
 if listfile.exists() and check:assert text==listfile.read_text()
 else:listfile.write_text(text)
 new=target if check else target.with_name(target.stem+'.next.mp4')
 if not check:
  sp.run([*BEG,'-f','concat','-safe','1','-i',listfile,'-i',MIX,'-f','ffmetadata','-i',T/'Seven.txt',
       '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy',
       '-c:a','aac','-ar','48000','-b:a','288k','-ac','2','-movflags','+faststart',
       '-metadata:s:a:0','title='+SUITE,'-video_track_timescale','24000',new],check=True)
 report=inspect(new,i,seq,True)
 assert report['coded']==coded(listfile,True)
 flat=[row for part in rolls for row in part['print'][i]['checks']]
 assert flat==report['checks']
 if not check:new.replace(target)
 report['file']=target.relative_to(D).as_posix()
 print('Film',target.name,'bytes',report['bytes'],report['level'],report['correlation'],flush=True)
 return report

def calibration(seq):
 # Short laboratory encodes, isolated from the reel directory. Exercise
 # both pipe formats, a lens change, title timing and the native C8 depth.
 kit=TEST/'Encoder';kit.mkdir(exist_ok=True)
 trials=[]
 for j in (6021,3,6127):
  r=next(q for q in seq if q['shot']==j)
  ref=dict(r)
  if j==3:
   basis=[(negative(j,k),None)for k in range(27,39)]
   raw=None;ref['start']=27;ref['n']=12;ref['stop']=38;ref['end']=ref['begin']+11
   pack=[ref];width=W
  else:
   width=3840
   ref.update(n=8,stop=r['start']+7,end=r['begin']+7)
   pack=[ref]
   if j==6021:
    # Real consecutive frames of the previous master only test the pipe
    # and a deliberate cut in grade. No test file can enter the new edit.
    pack+=[dict(ref,begin=r['begin']+8,n=8,end=r['begin']+15,shot=6014,vertical=.39)]
   start=(ref['begin']-1)/24
   raw=[*BEG,'-threads','1','-ss',str(start),'-i',A.V/'Between Lectures 4K.mp4',
       '-vf',f'scale={width}:-2:in_color_matrix=bt709:in_range=limited:out_range=full,format=rgba',
       '-filter_threads','1','-threads','1','-an','-f','rawvideo','-frames:v',str(8*len(pack)),'pipe:1']
  targets=[kit/f'Test-{j}-{i}.mp4'for i in range(3)]
  cmd=writer(pack,targets,width)
  if raw is not None:
   with sp.Popen(raw,stdout=sp.PIPE)as src:
    sp.run(cmd,cwd=T,stdin=src.stdout,check=True)
    assert not src.wait()
  else:print_roll(pack,targets,basis,kit,width)
  reports=[inspect(p,i,pack)for i,p in enumerate(targets)]
  trials.append(dict(shot=j,print=reports))
  print('Observed',j,reports[0]['frames'],flush=True)
 dump(TEST/'Encoding.json',dict(script=sha(Path(__file__)),records=trials))
def main():
 flags=argparse.ArgumentParser()
 for opt in ['film','check','calibrate','metal','cycles','quick']:flags.add_argument('--'+opt,action='store_true')
 flags.add_argument('--take',type=int,nargs='+')
 o=flags.parse_args()
 seq=read_gate(not o.calibrate)
 mark=look(seq)
 if o.calibrate:calibration(seq);return
 if any((o.film,o.cycles)):
  # Independently check all 576 native sources when conforming this cut.
  import interiors17
  paths,signature=interiors17.source()
  assert paths==[negative(j,n)for j in range(1,9)for n in range(1,73)]
  assert signature['frames']==PART
 DIR.mkdir(exist_ok=True);SHOW.mkdir(exist_ok=True,parents=True)
 programs=byrun(seq);rolls=[]
 for rows in programs:
  c=rows[0]['site']=='Cycles'
  if o.metal and c or o.cycles and not c:continue
  if o.take and rows[0]['take']not in o.take:continue
  rolls.append(block(rows,mark,o.check,o.quick))
 if not o.film:return
 assert len(rolls)==len(programs)
 results=[movie(i,p,seq,rolls,o.check)for i,p in enumerate((MASTER,POST))]
 gate=movie(2,WIDE,seq,rolls,o.check)
 native=sum(r['n']for r in seq if r['site']!='Cycles')
 assert native==2880 and LENGTH-native==576
 wide=dict(print=gate,native_frames=native,interior_frames=LENGTH-native,native_size=GATES[2],
     interior_input=SIZES[0],interpolation='Lanczos from original 16-bit RGB before LUT')
 data=dict(wide=wide,code=mark,shots=len(seq),frames=LENGTH,rate=RATE,sizes=SIZES,rolls=rolls,print=results,
     takes=signature,advisory='Different renderers produce different levels of detail. Reconstructed, not filmed on site.')
 dump(LEDGER,data,o.check)
if __name__=='__main__':main()
