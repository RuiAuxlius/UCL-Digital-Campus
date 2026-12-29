"""Six 16:9 pick-ups for Between Lectures, from the earlier camera paths.
Return to 3D, before the scope crop, graphics, cut and fades. Every bit of
overscan is rendered at 3840 x 2160. Never crop or enlarge the old movie.
Use a full 4:4:4 intermediate and the same per-site grade as the adjoining
camera. The only speed here is the original 24 samples per second.
"""
import os, sys, json, time, shutil, argparse, hashlib, subprocess as sp
from pathlib import Path
import numpy as np
os.environ['UCL_HALLS16']='1'
import overtones16 as R, dispatch15 as dispatch, overture16 as O
from pressure import reserve_check,wait_for_view
from overtones16 import D,FF
from dispatch15 import sha,read
H=D/'logs/Halls16'
L=H/'OpenHouse';L.mkdir(exist_ok=True)
T=D/'tmp/films/OpenHouse';T.mkdir(exist_ok=True,parents=True)
K=T/'Camera';K.mkdir(exist_ok=True)
SOURCE=R.LOG/'Cameras.json'
CUT={8017:(10,63),8011:(19,72),8013:(1,54),8015:(1,72),8026:(1,54),8027:(1,36)}
SIZES={k:z-a+1 for k,(a,z)in CUT.items()}
assert sum(SIZES.values())==324
FF0=[FF,'-v','error','-nostdin','-xerror','-y']
COLOUR=['-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709']
def path(j):return K/(str(j)+'.mp4')
def save(f,d,c=False):
 if c:assert d==read(f),f
 else:
  p=f.with_suffix('.writing')
  p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
  p.replace(f)
def spec():
 sel=read(R.LOG/'Renderer.json')
 edit=read(SOURCE);refs=read(R.LOG/'Safety.json')
 assert sel['edit']==refs['edit']==sha(SOURCE)and not edit['warnings']
 assert edit['sources']['West']['sha256']==read(H/'film_lectures.json')['sources']['West']['sha256']
 assert len(set(r['shot']for r in refs['checked']))==18
 rows={m['shot']:m for m in edit['items']};result={}
 for j,(a,z)in CUT.items():
  r=rows[j];sec=r['section'];engine=sel['renderer'][str(j)]
  assert not r['east'] and r['taps']==8 and 1<=a<z<=r['end']
  lens=R.W/'negatives/West'/r['file']
  assert sha(lens)==r['sha256']
  jobs=R.A.job(r,a,z)
  assert jobs['first']==a and jobs['last']==z and jobs['id']==j
  # The second reel's 306..449 grade is the common pit stock.
  look=O.appearance(R,1)if sec==1 else [q.split(':enable=')[0] for q in O.appearance(R,2)[6:8]]
  if sec==2:assert 306<=(r['first']-1)%576+a-1<=(r['first']-1)%576+z-1<=449
  vf='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv444p,setsar=1,'+','.join(look)
  result[str(j)]=dict(lens=r,hash=sha(SOURCE),stock=sha(Path(__file__)),ng=sha(Path(R.A.__file__)),
     verify=sha(R.LOG/'Renderer.json'),scene=edit['sources']['West']['sha256'],commands=jobs,
     engine=engine,renderer=dispatch.stamp(R.A.binary(engine)),metal=sha(R.B/R.A.binary('london.metal')),
     safety=sha(R.LOG/'Safety.json'),job=sha(Path(dispatch.__file__)),grade=vf,geometry=[3840,2160],rate=24)
 return result
def review(movie,j):
 m=sp.run([FF,'-nostdin','-hide_banner','-nostats','-threads','2','-xerror','-i',movie,'-an',
    '-filter_threads','1','-vf','scale=288:162:flags=area','-fps_mode','passthrough','-pix_fmt','gray',
    '-f','rawvideo','-'],capture_output=True,check=True)
 v=next(x for x in m.stderr.decode(errors='replace').splitlines()if 'Video: h264'in x)
 assert all(z in v for z in ['3840x2160','yuv444p','24 fps','bt709']),v
 fr=np.frombuffer(m.stdout,dtype='u1').reshape(-1,162,288)
 assert len(fr)==SIZES[j]
 d=np.abs(np.diff(fr.astype('f'),axis=0)).mean((1,2))
 std=fr.std((1,2))
 assert d.min()>0 and d.max()<22 and std.min()>9,(j,d.min(),d.max(),std.min())
 return dict(hash=sha(movie),wire=hashlib.sha256(m.stdout).hexdigest(),frames=len(fr),
      min=round(float(d.min()),6),max=round(float(d.max()),6),contrast=round(float(std.min()),4),bytes=movie.stat().st_size)
def build(j,info,check):
 clip=path(j);schema=clip.with_suffix('.json')
 if clip.exists() and schema.exists():
  t=read(schema)
  if info==t['info'] and t['print']['hash']==sha(clip):
   assert not check or review(clip,j)==t['print']
   print('Verified',j,t['print']['frames'],flush=True)
   return t
 if check:raise RuntimeError(('Run --record before --check',j))
 assert shutil.disk_usage(K).free>4.0e9
 wait_for_view();reserve_check()
 d=K/str(j);d.mkdir(exist_ok=True);batch=d/'input.json';save(batch,[info['commands']])
 proxy=clip.with_suffix('.drawing.mp4')
 cmd=[*FF0,'-f','rawvideo','-pix_fmt','rgba','-s','3840x2160','-r','24','-i','pipe:0',
      '-filter_threads','2','-vf',info['grade'],'-c:v','libx264','-crf','10','-preset','fast','-threads','2',
      '-pix_fmt','yuv444p','-g','36','-bf','2','-refs','2','-x264-params','rc-lookahead=8:sync-lookahead=2',
      *COLOUR,'-an',proxy]
 def native(f,width,name):
  scene=R.W/'negatives/West'
  return [R.B/R.A.binary(name),'--job',scene,R.B/R.A.binary('london.metal'),str(width),f]
 start=time.monotonic()
 dispatch.encode(cmd,native,3840,batch,[info['engine']])
 result=review(proxy,j)
 rec=dict(info=info,print=result,seconds=round(time.monotonic()-start,3))
 proxy.replace(clip);save(schema,rec)
 print(j,'done',rec['seconds'],'s',result,flush=True)
 return rec
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--record',action='store_true')
 parser.add_argument('--check',action='store_true')
 opt=parser.parse_args();sel=spec()
 save(L/'Pickups.json',sel,opt.check)
 print('Open House 3840 x 2160',[(j,sel[str(j)]['engine'],s) for j,s in SIZES.items()])
 if opt.record:
  passes={j:build(int(j),r,opt.check)for j,r in sel.items()}
  save(L/'Overscan.json',passes,opt.check)
  print('6 shots verified',sum(a['print']['frames']for a in passes.values()))
