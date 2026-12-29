"""Doors open / alternate picture edit of A Seat in Bloomsbury.

Keep the macro negatives, street and box-office from the first cut, and
replace each wide interior with independently rendered, full-gate action.
This driver only recombines native frames. It never re-encodes the C8 print.
The music and timecode remain in exact sync with the one-bar cuts.
"""
from pathlib import Path
import argparse,sys,contextlib,hashlib,subprocess as sp,json
import numpy as np
import c8film16 as reel
import c8contact16 as match
from c8film16 import D,PART,FPS,N,SIZES,sha,save,read,Frame,BEG,grade
import live17 as take
import track17 as camera

STUDIO=D/'tmp/films/Interiors'
BOOK=D/'proofs/Halls/Interiors'
SHOW=D/'video/Campus/Interiors'
CLEAN=D/'video/Doors Open.mp4'
COVER=SHOW/'一张票 · 门里.mp4'
EDIT=camera.LOG/'DoorsOpen.json'
LEVELS=camera.LOG/'Comparison.json'
CHAPTERS={**reel.SET,2:'Student Centre',7:'Orchestra pit'}
NAME='一张票 · 门里    /    A Seat in Bloomsbury — Doors Open'
ACK=reel.NOTE+' Alternate picture edit, Doors Open. New interior tracks at the Student Centre, the Jeremy Bentham Room and the orchestra pit.'
def folders():
 for p in (STUDIO,BOOK,SHOW,camera.LOG):p.mkdir(parents=True,exist_ok=True)
def control():
 folders()
 a=Frame(*SIZES[1])
 a.at(.066,2.81,294,477)
 a.print('PROJECT  UCL     /     C 08',153,99,25,'663125','caption',3.6,4)
 a.print(r'{\i1}Doors',146,198,115,'14252F','display',-.4,4)
 a.print('Open',145,294,120,'14252F','display',-.3,4)
 a.rule(157,400,42,'663125')
 a.print('一张票  ·  门里',222,400,34,'14252F','zh',4.4,4)
 a.at(22.08,23.97,485,428)
 a.print(r'Music    /    {\i1}Counterfoil',1813,646,47,'FFF2DC','display',.1,6,fx=r'\shad1.22\blur.33')
 a.print('A BLENDER FILM    /    UCL',1811,707,24,'FFF2DC','caption',3.1,6,fx=r'\shad.85\blur.24')
 sub=STUDIO/'StallsC8.ass'
 sub.write_text('\n'.join(a.lines)+'\n',encoding='utf-8')
 f=STUDIO/'DoorsOpen.txt'
 m=[';FFMETADATA1','title='+NAME,'album=Project UCL   ·   Three Interiors',
    'composer=PROJECT UCL / Counterfoil','artist=PROJECT UCL','comment='+ACK]
 for j,title in CHAPTERS.items():
  m.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={(j-1)*PART}',f'END={j*PART}','title='+title])
 f.write_text('\n'.join(m)+'\n',encoding='utf-8')
 return f,sub
@contextlib.contextmanager
def route():
 # Both original programs use their own working directory for ASS, logs
 # and comparison data. Keep the manifests and masters strictly separate.
 attrs=dict(T=STUDIO,MOBILE=COVER,OUT=CLEAN,SET=CHAPTERS,NOTE=ACK)
 original={(m,k):getattr(m,k)for m in (reel,match)for k in attrs}
 for m,k in original:setattr(m,k,attrs[k])
 try:yield
 finally:
  for (m,k),v in original.items():setattr(m,k,v)

def verify_roll(j,orig):
 assert j in camera.SITES and PART==camera.SPAN and tuple(camera.GATE)==tuple(SIZES[0])
 manifest=read(camera.LOG/f'print-{j}.json');cfg=manifest['common']
 assert cfg==take.manifest(j,SIZES[0][0],cfg['spp'],cfg['bounce'],True,'print')
 summary=read(camera.report(j))
 assert len(summary['gates'])==PART and summary['pixel_error']<.02
 model=camera.lens(j);locations=[];pictures=[];seconds=0.;levels=[];stamps=[];eyes=[]
 for n in range(1,PART+1):
  pic,m=take.paths(j,n)
  assert take.status(j,n,cfg) and not pic.samefile(orig[(j-1)*PART+n-1])
  data=read(m)
  with pic.open('rb')as f:
   raw=f.read(26)
  assert raw[24:]==bytes((16,2))and tuple(int.from_bytes(raw[a:a+4],'big')for a in (16,20))==tuple(camera.GATE)
  assert data['bytes']==pic.stat().st_size and data['state']['spp']>=12
  ref=camera.geometry(j,n,model)
  assert np.linalg.norm(np.array(data['eye'])-ref['eye'])<.000021
  assert data['seconds']>.1 and data['dark']<.25 and data['light']<.045
  locations.append(pic);pictures.append(data['sha256']);levels.append(data['mean']);stamps.append(sha(m))
  eyes.append(data['eye']);seconds+=data['seconds']
 assert manifest['images']==pictures and manifest['levels']==levels and len(set(pictures))==PART
 step=float(np.max(np.abs(np.diff(levels))));path=np.linalg.norm(np.diff(eyes,axis=0),axis=1)
 assert step<9 and 18<min(levels)<=max(levels)<235 and .001<min(path)and max(path)<.12
 assert abs(summary['arc_m']-path.sum())<.00018
 return locations,dict(shot=j,base=camera.SITES[j][1],study=sha(camera.study(j)),source=sha(camera.report(j)),
    definition=cfg,frames=PART,route=summary['arc_m'],seconds=round(seconds,3),
    images=hashlib.sha256(bytes.fromhex(''.join(pictures))).hexdigest(),exposures=sha(camera.LOG/f'print-{j}.json'),
    logs=hashlib.sha256(bytes.fromhex(''.join(stamps))).hexdigest(),
    change=round(step,4),mean=round(float(np.mean(levels)),4),ev=camera.stop(j))

def source():
 old,negative=reel.plates()
 assert all(e['shot']==i for i,e in enumerate(negative['takes'],1))
 files=old[:];shots=negative['takes'][:]
 for j in camera.SITES:
  frames,info=verify_roll(j,old)
  shots[j-1]=info;files[(j-1)*PART:j*PART]=frames
  print('Conformed',j,info['route'],info['change'],info['seconds'],flush=True)
 assert len(files)==N and len({read(f.with_suffix('.json'))['sha256']for f in files})==N
 assert sum(a!=b for a,b in zip(files,old))==PART*3
 return files,dict(script=sha(Path(__file__)),original=negative['source'],takes=shots,
    seconds=round(sum(e['seconds']for e in shots),3),frames=N,music=negative['music'],
    version=NAME,components={m.__name__:sha(Path(m.__file__))for m in (reel,camera,take)})
def export(check):
 f,r=source();chapters,sub=control()
 results=[]
 with route():
  for i,p in enumerate((CLEAN,COVER)):
   tmp=p if check else reel.emit(f,SIZES[i],p,chapters,i>0)
   row=reel.verify(tmp,SIZES[i])
   assert row['frames']==N and row['chapters']==list(CHAPTERS.values())
   if not check:tmp.replace(p)
   print('Released',p.name,row['bytes'],row['audio'],row['correlation'],flush=True)
   results.append(row)
 save(EDIT,dict(r,movies=results,metadata=sha(chapters),titles=sha(sub)),check)
def proof():
 control()
 for k,n,t in [(1,1,.94),(1,72,2.37),(8,1,22.84),(8,72,23.3)]:
  f=reel.ORIG/f'{k:02d}'/f'F{n:03d}.png'
  if not f.is_file():f=reel.ORIG/f'{k:02d}/F036.png'
  assert f.is_file()
  out=STUDIO/f'Letter{k}-{n}.png'
  sp.run([*BEG,'-threads','1','-i',f,'-vf',grade(SIZES[1],True,t,True),'-filter_threads','1',
        '-frames:v','1','-threads','1','-update','1',out],cwd=STUDIO,check=True)
  print(out.name,sha(f)[:12])
def compare(check):
 files,raw=source();r=read(EDIT)
 assert all(r[k]==v for k,v in raw.items())
 f,sub=control()
 assert r['titles']==sha(sub)and r['metadata']==sha(f)
 tables=[]
 with route():
  for i,p in enumerate((CLEAN,COVER)):
   tab=match.stats(files,i)
   assert sha(p)==tab['film']==r['movies'][i]['sha256']
   tabs=extract(i,p,files,tab,check)
   tables.append(dict(tab,details=tabs))
 save(LEVELS,dict(export=sha(EDIT),comparison=sha(Path(match.__file__)),data=tables),check)

def extract(i,p,files,tab,check):
 """One native-size inspection field per replacement at its weakest time."""
 import io
 from PIL import Image,ImageDraw,ImageFont
 w,h=SIZES[i];margin=28
 block=Image.new('RGB',(1424,1330),'#160f14');pen=ImageDraw.Draw(block)
 typeface=ImageFont.truetype(str(D/'data/type/DM_Sans.ttf'),20)
 pale='#f8ebdc';peach='#fac48c'
 pen.text((margin,20),'DOORS OPEN     /     1 : 1      ·      '+str(w)+' × '+str(h),font=typeface,fill=pale)
 pen.text((720,20),'H.264     /     SAME FRAME',font=typeface,fill=peach)
 records=[]
 for index,j in enumerate(camera.SITES):
  q=tab['shots'][j-1];m=(j-1)*PART+q['weak']-1
  out=['-filter_threads','1','-frames:v','1','-threads','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
  rgb='scale=in_color_matrix=bt709:in_range=limited:out_range=full,format=rgb24'
  a=sp.check_output([*BEG,'-threads','1','-i',files[m],'-vf',grade((w,h))+','+rgb,*out])
  b=sp.check_output([*BEG,'-threads','2','-ss',str(3*(j-1)),'-i',p,'-vf',f"select=eq(n\\,{q['weak']-1}),"+rgb,*out])
  assert len(a)==len(b)==w*h*3
  images=[Image.frombytes('RGB',(w,h),v)for v in (a,b)]
  x,y=({2:(.495,.57),4:(.623,.672),7:(.489,.718)})[j]
  x=int(w*x)-334;y=max(0,min(h-338,int(h*y)-166));box=(x,y,x+668,y+338)
  cropped=[a.crop(box)for a in images]
  err=float(np.abs(np.array(cropped[0],dtype='f')-np.array(cropped[1],dtype='f')).mean())
  assert err<7.75,(i,j,err)
  top=78+index*414
  pen.text((margin,top),f'{j:02d}    {CHAPTERS[j]}       /       F{m+1:03d}',font=typeface,fill=pale)
  pen.text((720,top),f"{q['low']:.5f}   SSIM       ·       {q['minimum_db']:.1f}  dB   min Y PSNR",font=typeface,fill=peach)
  for left,copy in zip([margin,720],cropped):block.paste(copy,(left,top+40))
  records.append(dict(roll=j,frame=m+1,error=round(err,4),crop=list(box)))
 out=BOOK/f'Interiors {w}.png'
 buf=io.BytesIO();block.save(buf,'PNG')
 if check:assert out.read_bytes()==buf.getvalue()
 else:out.write_bytes(buf.getvalue())
 return dict(file=out.name,sha256=sha(out),crops=records)
if __name__=='__main__':
 opt=argparse.ArgumentParser(description=__doc__)
 for flag in ['proof','check','compare','plates']:opt.add_argument('--'+flag,action='store_true')
 o=opt.parse_args()
 if o.proof:proof()
 elif o.plates:source()
 elif o.compare:compare(o.check)
 else:export(o.check)
