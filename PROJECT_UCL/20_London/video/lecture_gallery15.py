"""Still photographs of the twelve individual movements.
Each image is independently exposed from the film's actual 3D camera and
scene clock at a 4K sensor. The photographs are never input to a motion track.
"""
import subprocess as sp,sys,os,argparse,json
from pathlib import Path
from PIL import Image
import lectures15 as feature,lecture_type15 as typ,lecture_scout15 as scout
from lecture_cameras15 import J,P,D,L,W,T,B,key,stage,job,ready,east,RECORD
from letterpress15 import Frame
from pressure import wait_for_view
FF=P.FF
STILLS=[6014,6021,6034,6043,6057,6061,6076,6081,6093,6102,6115,6121]
ALT=[6011,6022,6024,6037,6066,6085,6101,6103,6123,6126,6127]
if feature.A.VENUES:ALT.extend([6048,6051,6091,6094,6116,6124,6125])
FRACTION={6021:.772,6022:.45,6034:.57,6057:.74,6066:.42,6076:.21,6093:.31,6102:.69,6115:.67,6126:.25}
GOLD='FFDEA7';PAPER='FAF5E9';GREEN='112C2A';BLACK='101D22';INK='132D2A';RUST='A04321'
DRAW=D/('proofs/film/Lectures16' if feature.A.VENUES else 'proofs/film/Lectures')
def t(row):return 1+round(FRACTION.get(row['shot'],.5)*(row['end']-1))
def shoot(edit,folder,proof):
 rows=[r for r in edit['items'] if r['shot']in STILLS+ALT]
 assert len(rows)==len(set(STILLS+ALT))
 if proof:
  src={r['shot']:W/'scout'/f"LondonCamera-{r['shot']}-{1+round(.5*(r['end']-1)):03d}.png" for r in rows}
  assert all(f.exists()for f in src.values())
  return rows,src
 folder.mkdir(exist_ok=True,parents=True)
 cache=folder/'captures.json'
 old=J.load(cache) if cache.exists()else{}
 paths={r['shot']:folder/f"Plate_{r['shot']}.png"for r in rows};new={}
 for i in (1,10):
  jobs=[];pending=[]
  for r in rows:
   if east(key(r))!=east(i):continue
   k=r['shot'];p=paths[k]
   request=job(r,t(r),t(r),8);request['path']=str(p)
   mark=feature.stamp(dict(shot=r,clock=t(r),exposure=8,src=edit['sources']))
   before=old.get(str(k),{})
   if p.exists() and before.get('setup')==mark and before['sha256']==J.sha(p):
    new[str(k)]=before;continue
   new[str(k)]=dict(setup=mark,frame=t(r))
   jobs.append(request);pending.append(k)
  if not jobs:continue
  wait_for_view();queue=folder/f'capture{i}.json';J.save(queue,jobs)
  sp.run(scout.cmd('London',i,3840,queue),check=True)
  for k in pending:
   p=paths[k]
   with Image.open(p)as im:
    assert im.size==(3840,2160)
    im.verify()
   new[str(k)]['sha256']=J.sha(p)
  J.save(cache,{**old,**new})
 return rows,paths
def page(frame,path):
 path.write_text('\n'.join(frame.lines)+'\n',encoding='utf8')
def export(directory,inputs,vf,out,q=1):
 out.parent.mkdir(parents=True,exist_ok=True)
 cmd=[FF,'-nostdin','-v','error','-y']
 for p in inputs:cmd.extend(['-threads','1','-i',p])
 cmd.extend(['-filter_complex_threads','1','-filter_complex',vf+',scale=out_range=full:out_color_matrix=bt601,format=yuvj444p[pic]',
    '-map','[pic]','-an','-frames:v','1','-threads','1','-q:v',str(q),out])
 sp.run(cmd,cwd=directory,check=True)
def light(r):
 return typ.filters(key(r),False,still=r['shot']).split(',fade=')[0]
def photo(r,size):
 return f'scale={size}:{size*9//16}:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,'+light(r)
def wide():
 f=Frame(1920,1080)
 f.block(-200,378,1450,924,BLACK,65,208)
 f.rule(105,650,94,GOLD)
 f.print('UCL     /     LONDON',226,650,37,GOLD,'caption',6,4)
 f.print(typ.DISPLAY,99,774,164,PAPER,'display',0,4,fx=r'\shad1.4\blur.44')
 f.print('课 间',113,930,73,PAPER,'zh',11,4)
 f.print('BLOOMSBURY  +  STRATFORD',369,933,25,GOLD,'caption',5.5,4)
 return f
def feed():
 # A printed festival poster. A large, centred view of the Quadrangle,
 # with three isolated details from other chapters.
 f=Frame(1500,2000)
 f.block(0,0,1500,467,GREEN)
 f.block(0,1331,1500,124,GREEN)
 f.block(0,1802,1500,198,GREEN)
 f.rule(92,100,99,GOLD)
 f.print('UCL   /   LONDON',224,100,36,GOLD,'caption',6,4)
 f.print('课 间',1406,99,56,PAPER,'zh',9,6)
 f.print(typ.DISPLAY,733,305,208,PAPER,'display',-2)
 f.print('BLOOMSBURY',76,1392,32,PAPER,'caption',6,4)
 f.print('01   —   12',750,1392,32,GOLD,'caption',5,5)
 f.print('STRATFORD',1423,1392,32,PAPER,'caption',6,6)
 for x in (496,997):f.block(x,1454,7,351,GREEN)
 f.print(r'Original score   {\i1}Concertino',74,1893,56,PAPER,'display',0,4)
 f.print('3D FILM    /    04′48″',1424,1894,30,GOLD,'caption',6,6)
 return f
def print_grid(edit):
 f=Frame(2400,2580)
 f.print('PROJECT UCL     /     3D CAMPUS FILM',90,95,32,RUST,'caption',6,4)
 f.print('LONDON      04′48″',2315,94,32,RUST,'caption',6,6)
 f.print(typ.DISPLAY,78,230,171,INK,'display',-1.4,4)
 f.print('课间',2317,234,81,INK,'zh',14,6)
 f.rule(91,359,2214,INK)
 for idx,k in enumerate(STILLS):
  y=419+(idx//3)*508+438;x=90+(idx%3)*754;mark=idx*24
  f.print(str(idx+1).zfill(2),x,y,37,RUST,'caption',1.4,4)
  en,zh=edit['chapters'][idx]['name']
  f.print(en,x+69,y,51,INK,'display',0,4)
  f.print(f'{mark//60:02d}:{mark%60:02d}',x+707,y,33,RUST,'caption',2.2,6)
 f.rule(91,2460,2214,INK)
 f.print('BLOOMSBURY   +   STRATFORD',89,2518,29,INK,'caption',4.3,4)
 f.print('ORIGINAL SCORE    /    CONCERTINO',2310,2518,29,INK,'caption',4.3,6)
 return f
def build(proof):
 edit=ready();folder=W/('artproof'if proof else'art');folder.mkdir(parents=True,exist_ok=True)
 rows,neg=shoot(edit,folder/'raw',proof)
 photo_dir=folder/'stills' if proof else DRAW
 site=folder/'Campus' if proof else T
 out={};by={r['shot']:r for r in rows}
 def add(p):
  if not proof:
   with Image.open(p)as image:
    size=list(image.size);image.verify()
   out[str(p.relative_to(D))]=dict(sha256=J.sha(p),pixels=size)
 order={}
 for r in rows:
  k=r['shot'];z=key(r)
  assert k in neg
  if k in STILLS:
   small=site/f'frames/{z:02d}.jpg'
   export(folder,[neg[k]],'[0:v]'+photo(r,640 if proof else 896),small,2);add(small)
  if not proof:
   p=photo_dir/f'Camera {k}.jpg';export(folder,[neg[k]],'[0:v]'+photo(r,3840),p,1);add(p)
   order[str(k)]=dict(frame=r['first']+t(r)-1,chapter=z,path=str(p.relative_to(D)),sha256=out[str(p.relative_to(D))]['sha256'])
  if k==6021:
   p=site/'frames/House.jpg';export(folder,[neg[k]],'[0:v]'+photo(r,960 if proof else 2304),p,2);add(p)
 print('Photographs',len(rows),flush=True)
 page(wide(),folder/'wide.ass');page(feed(),folder/'feed.ass');page(print_grid(edit),folder/'contact.ass')
 p=site/'Between Lectures.jpg'
 export(folder,[neg[6011]],'[0:v]'+photo(by[6011],1280 if proof else 3840)+',ass=wide.ass',p);add(p)
 inputs=[6022,6034,6102,6121]
 chain=['color=0x'+GREEN+':s=1500x2000:d=0.1,format=yuv420p[c0]']
 # Scale before cropping to retain a complete view of each chapter.
 for j,k in enumerate(inputs):
  width=1536 if j==0 else 624
  h=868 if j==0 else 356;w=1500 if j==0 else 500
  x=0 if j==0 else (j-1)*500;y=466 if j==0 else 1450
  chain.append('[%d:v]'%j+photo(by[k],width)+f',scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1[a{j}]')
  chain.append(f'[c{j}][a{j}]overlay={x}:{y}:shortest=1[c{j+1}]')
 p=site/'Between Lectures Feed.jpg'
 export(folder,[neg[k]for k in inputs],';'.join(chain)+';[c4]ass=feed.ass',p);add(p)
 chain=['color=0x'+PAPER+':s=2400x2580:d=0.1,format=yuv420p[c0]']
 for j,k in enumerate(STILLS):
  a=90+j%3*754;b=419+j//3*508
  chain.append('[%d:v]'%j+photo(by[k],720)+',crop=708:398,setsar=1[a%d]'%j)
  chain.append(f'[c{j}][a{j}]overlay={a}:{b}:shortest=1[c{j+1}]')
 p=site/'Twelve Chapters.jpg'
 export(folder,[neg[k]for k in STILLS],';'.join(chain)+';[c12]ass=contact.ass',p);add(p)
 if not proof:
  J.save(L/'LectureGallery15.json',dict(edit=J.sha(RECORD),photographs=order,files=out))
 print('Checked covers',site,flush=True)
def verify():
 r=J.load(L/'LectureGallery15.json')
 assert r['edit']==J.sha(RECORD) and len(r['photographs'])==len(STILLS+ALT)
 for name,spec in r['files'].items():
  p=D/name
  assert J.sha(p)==spec['sha256']
  with Image.open(p)as im:
   assert list(im.size)==spec['pixels'] and im.format=='JPEG'
   if 'Camera'in name:assert im.size==(3840,2160)
   im.verify()
 print('Checked',len(r['files']),'on disk')
if __name__=='__main__':
 if '--check'in sys.argv:verify()
 else:build('--proof'in sys.argv)

