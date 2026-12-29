"""Local two-plate desk for the Bloomsbury Theatre study.
The theatre's visual story remains a local research reference.
"""
from pathlib import Path
from PIL import Image
import sys,os,json,hashlib,argparse,math
D=Path(__file__).resolve().parents[1]
F=D/'fronts'
sys.path.insert(0,str(D/'tools'))
from seating16 import seating,survey,CX,CY,front,U,E,DOORS
from letterpress16 import sha,read,L,save
WORK=D.parent/'17_Exports/London/Workshop'
def snap(x):return round(float(x),5)
def relative(x):return os.path.relpath(x,F)
def records():
 seats=[]
 for section,row,start,points in seating():
  for j,(x,y,z,a) in enumerate(points):
   s={'Upper slips':'UG','Lower slips':'LG','Stalls':'S','Circle':'C'}[section]
   if s.endswith('G'):s+=('-L'if x<CX else '-R')
   spots=dict(id=f'{s}-{row}{start+j}',place=section,letter=row,n=start+j,x=snap(x-CX),y=snap(y-CY),z=snap(z),turn=snap(a))
   seats.append(spots)
 assert len({q['id']for q in seats})==len(seats)==497
 return seats
def deliver(opts):
 photo=read(L/'TheatreCamera.json')
 previous=read(L.parent/'Resections.json')['plates'][-1]
 chamber=read(L/'Horseshoe.json')
 assert chamber['sha256']==sha(WORK/'Horseshoe.blend')
 assert chamber['files']['photo']==sha(L/'TheatreCamera.json')and chamber['tests']['invalid']==[]
 assert npref(previous)==npref(photo)
 if opts.trial:
  image=D/'tests/Curvature/PlateC.png'
  earlier=None
  # Pre-approval prints are identified on screen.
 else:
  image=D/'proofs/Halls/Horseshoe/Horseshoe 2807.png'
  earlier=D/'proofs/Halls/Viewfinder/Viewfinder 2707.png'
  a=read(image.with_suffix('.json'))
  assert a['spec']['blend']==chamber['sha256'] and a['spec']['samples']>=24 and a['spec']['engine']=='CYCLES'
  assert sha(image)==a['sha256'] and Image.open(image).size[0]==3840 and Image.open(earlier).size[0]==3840
  assert read(earlier.with_suffix('.json'))['study']==read(L.parent/'Finder16.json')['sha256']
 thumb=F/photo['photos'][0]['ref']
 if thumb.exists():assert sha(thumb)==photo['photos'][0]['sha']
 tags=['门套','门套','黄铜推板','出口灯','门套','门套','黄铜推板','出口灯','门套','调音台','调音台','调音台中央','楼座出口灯','楼座转角']
 def lens(o):
  return dict(id=o['id'],camera=[snap(o['eye'][0]-CX),snap(o['eye'][1]-CY),snap(o['eye'][2])],
   lens=snap(o['lens']),fit=o['fit'],other=o['separate'],rays=[dict(title=tags[i],obs=v['observed'],
    uv=v['projected'],error=v['delta'],fit=v['in_fit'])for i,v in enumerate(o['markers'])])
 sheet=dict(source=relative(thumb),url=photo['url'],drawing=survey['sheet'],test=opts.trial,plaster=relative(image),
   old=relative(earlier)if earlier else None,previous=lens(previous),current=lens(photo),
   arc=survey['facade'],outline=[list(map(snap,front(t/108)))for t in range(-108,109)],
   z=[U,E],seats=records(),tests=chamber['tests']['footpoints'],house=relative(WORK/'Horseshoe.blend'),
   body=relative(L/'Horseshoe.json'),base=relative(WORK/'Viewfinder/Bloomsbury Theatre.blend'))
 script=F/'horseshoe-data.js';p='window.AUDITORIUM='+json.dumps(sheet,ensure_ascii=False,separators=(',',':'))+';\n'
 if opts.check:assert script.read_text()==p
 else:script.write_text(p)
 if not opts.trial:save(L/'Plate.json',dict(photo=sha(image),original=sha(earlier),data=sha(script),model=sha(L/'Horseshoe.json'),
    code={n:sha(F/n)for n in ('horseshoe16.py','horseshoe.js','horseshoe.css','Horseshoe.html')}),opts.check)
 print('Checked local material',image.name,len(sheet['seats']),sheet['tests'],sheet['current']['other']['rms'])
def npref(o):return [(p['observed'],p['in_fit'])for p in o['markers']]
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for flag in ('trial','check'):p.add_argument('--'+flag,action='store_true')
 deliver(p.parse_args())
