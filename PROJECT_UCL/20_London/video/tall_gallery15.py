"""Two full-height covers composed over single 3D control renders.
Preview mode reads unaudited 360 × 640 proofs and never publishes them.
"""
from pathlib import Path
import json,sys,subprocess as sp
from PIL import Image
import intermezzo15 as film
from intermezzo15 import D,T,L,W,S,J,FF,Frame
OUT=L/'TallCovers15.json'
FILES={7011:'Between Lectures Tall.jpg',7085:'Between Lectures Dusk.jpg'}
def cover(shot):
 a=Frame(1080,1920)
 a.at(0.,1.,0,0)
 if shot==7011:
  a.block(-165,1018,1420,1050,film.BLACK,70,218)
  a.rule(81,1176,73,film.BRASS)
  a.print('UCL    /    LONDON',193,1174,32,film.BRASS,'caption',6.,4,fx=r'\shad1.12\blur.28')
  a.print(r'Between {\i1}Lectures',69,1305,124,film.PRINT,align=4,fx=r'\shad1.43\blur.27')
  a.print('课 间',84,1440,56,film.PRINT,'zh',12,4,fx=r'\shad1.28\blur.16')
  a.print('01′36″     /     INTERMEZZO',352,1442,27,film.BRASS,'caption',5.3,4,fx=r'\shad1.07\blur.31')
 else:
  a.print('UCL     /     LONDON',540,290,32,'893514','caption',6.5)
  a.print(r'Between {\i1}Lectures',540,407,122,'102826',fx=r'\blur.17')
  a.print('课 间',540,523,51,'102826','zh',13)
 return a
def make(edit,proof=False,check=False):
 folder=W/('proof'if proof else 'artwork');folder.mkdir(parents=True,exist_ok=True)
 root=folder if proof else T
 old=J.load(OUT)if check else {}
 control={} if proof else J.load(L/'TallCompare1920.json')
 if not proof:assert control['edit']==J.sha(S.RECORD)
 rec=dict(edit=J.sha(S.RECORD),covers={})
 for k,name in FILES.items():
  r=next(x for x in edit['items']if x['shot']==k)
  at=1+round(.5*(r['end']-1))
  plate=W/'rush640'/f'{k}-{at:03d}.png' if proof else W/'control'/f'portrait{k}.png'
  sha=J.sha(plate)
  if not proof:
   assert sha==control['keep'][plate.name]==control['shots'][str(k)][0]['control']
   with Image.open(plate)as im:assert im.size==(1080,1920)
  title=folder/f'poster{k}.ass'
  text='\n'.join(cover(k).lines)+'\n'
  dst=root/name;width=540 if proof else 1080;height=width*16//9
  if not check:
   title.write_text(text,encoding='utf8')
   graph=film.COLOUR.replace('scale=',f'scale={width}:{height}:')+','+','.join(film.grade(r['verse'],r['origin']))
   graph+=f',ass={title.name},scale=out_range=full:out_color_matrix=bt601,format=yuvj444p'
   sp.run([FF,'-v','error','-nostdin','-y','-threads','1','-i',plate,'-filter_threads','1','-vf',graph,'-q:v','1',
       '-threads','1','-frames:v','1',dst],cwd=folder,check=True)
  with Image.open(dst)as img:
   assert img.format=='JPEG' and img.size==(width,height);img.verify()
  rec['covers'][name]=dict(shot=k,frame=r['first']+at-1,sha256=J.sha(dst),source=sha,pixels=[width,height])
  print(name,width,height,k,flush=True)
 if not proof and not check:J.save(OUT,rec)
 if check:assert rec==old
if __name__=='__main__':make(S.ready(),'--proof'in sys.argv,'--check'in sys.argv)
