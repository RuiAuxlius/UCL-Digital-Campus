"""The theatrical prop in C8. The print is drawn at 16 pixels per mm with
a separate varnish and letterpress mask. It is packed into a perforated card.
Entirely original artwork, no scannable codes, a fictional concert.
"""
from functools import lru_cache
from pathlib import Path
import json,hashlib,math,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1]
L=D/'logs/Halls16/C8'
T=D/'tmp/films/C8'
A=D/'video/Campus/C8'
F=D/'data/type/DM_Sans.ttf'
SZ=(158,66)
B=16
def sha(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(file,data,check=False):
 s=json.dumps(data,indent=1,ensure_ascii=False)+'\n'
 if check:assert file.read_text()==s,file
 else:file.write_text(s)
def read(file):return json.loads(file.read_text())
def dirs():
 for path in (L,T,A):path.mkdir(exist_ok=True,parents=True)
def mm(q):return round(q*B)
def varnish(check=False):
 dirs()
 width,height=[mm(v)for v in SZ];dye='#172D34';ruby='#A33037';warm='#E19D4A';paper='#F6E9CD';red='#BF413B'
 def dark(c):return c!=paper
 outputs=[]
 for relief in (False,True):
  page=Image.new('L'if relief else'RGB',(width,height),128 if relief else paper)
  pen=ImageDraw.Draw(page)
  @lru_cache(None)
  def face(h,w):
   f=ImageFont.truetype(str(F),mm(h));f.set_variation_by_axes([32,int(w)])
   return f
  def ink(c,z=82):return (z if dark(c)else 128)if relief else c
  def box(r,c,z=117):pen.rectangle(tuple(map(mm,r)),ink(c,z))
  def rule(x,y,u,v,d=.13,c=dye,z=87):
   pen.line(tuple(map(mm,(x,y,u,v))),fill=ink(c,z),width=max(1,mm(d)))
  def text(x,y,value,size=2.1,wt=640,c=dye,spacing=0,z=66,align='left'):
   f=face(size,wt);w=sum(f.getlength(ch)for ch in value)+spacing*B*(len(value)-1)
   x=x*B-w*{'left':0.,'right':1.,'centre':.5}[align]
   assert x>0 and x+w<width,(value,x/B,w/B)
   for ch in value:
    pen.text((x,mm(y)),ch,fill=ink(c,z),font=f,anchor='ls')
    x+=f.getlength(ch)+spacing*B
  def circ(x,y,r,c,z=107,stroke=0):
   co=tuple(map(mm,(x-r,y-r,x+r,y+r)))
   if stroke:pen.ellipse(co,outline=ink(c,z),width=mm(stroke))
   else:pen.ellipse(co,fill=ink(c,z))
  # These nested curves are a tracing of the rhythm of the stalls, not
  # a logo. They also appear as the reverse strike on the stub.
  box((0,0,40.6,66),dye)
  for j in range(31):
   pts=[]
   for i in range(102):
    t=i/101;u=40.45*t
    y=4.+j*1.95+7*math.sin(.5*math.pi*t)-(1.-t)*j*.54
    pts.append((mm(u),mm(y)))
   pen.line(pts,fill=ink([ruby,red,warm,paper][(j//7)%4],145),width=mm(.38 if j%7 else .66))
  # Daylit portal over the first curve. A brass disc on either side.
  box((0,37,40.6,66),dye)
  for j in range(17):
   x=20.3;r=1.59+j*1.31
   pen.arc(tuple(map(mm,(x-r,48.54-r,x+r,48.54+r))),180,360,fill=ink(paper if j%5 else warm,169),width=mm(.197 if j%5 else .32))
   if r<20.3:
    for a in (x-r,x+r):rule(a,48.54,a,50.86,.185,paper)
  box((0,50.88,40.6,66),dye)
  text(20.3,56.82,'BLOOMSBURY',2.47,630,paper,.55,164,'centre')
  text(20.3,61.25,'L O N D O N',1.8,600,warm,.3,153,'centre')
  # Typeset schedule and a detachable right-hand counterfoil.
  box((126,0,158,66),ruby)
  text(45.4,8.1,'BLOOMSBURY THEATRE',3.68,755,dye,.184)
  text(120.96,8.1,'UCL',3.62,805,ruby,.071,align='right')
  rule(45.4,11.38,120.86,11.38,.29)
  text(45.4,17.48,'A   C H A M B E R   P I E C E',2.16,670,ruby,.19)
  text(44.98,32.06,'Overtones',13.92,535,dye,-.286)
  text(45.52,37.21,'Piano, clarinet & strings',3.31,488,dye,.058)
  rule(45.4,41.73,120.86,41.73,.164)
  for x,t,u in ((45.4,'DOORS','19.00'),(72.3,'MUSIC','19.30'),(99.2,'STALLS','C  08')):
   text(x,46.37,t,2.13,630,ruby,.244)
   text(x,54.41,u,6.58,574,dye,.01)
  for k in (68.1,95.01):rule(k,44.5,k,54.86,.088)
  rule(45.4,57.7,120.86,57.7,.23)
  text(45.4,62.15,'15 GORDON STREET     WC1H 0AH',2.04,636,dye,.066)
  text(120.83,62.12,'FILM PROP    /    NOT VALID FOR ENTRY',1.744,695,dye,.044,align='right')
  text(142.1,8.35,'STALLS',2.44,611,paper,.73,152,'centre')
  rule(130.32,11.38,153.66,11.38,.255,paper)
  text(142.02,28.42,'C',17.62,700,paper,0,132,'centre')
  circ(142,33.6,1.054,warm,196)
  text(142.02,50.46,'08',16.36,618,paper,-.412,152,'centre')
  rule(130.32,54.66,153.66,54.66,.21,paper)
  text(142.02,60.42,'ADMIT ONE',2.07,638,paper,.52,152,'centre')
  dest=T/('Emboss.png' if relief else 'Overtones.png')
  tmp=dest.with_suffix('.pending.png')
  page.save(tmp,compress_level=4)
  if check:
   assert sha(tmp)==sha(dest);tmp.unlink()
  else:tmp.replace(dest)
  outputs.append(dest)
 record=dict(pixels=[width,height],mm=SZ,pixels_per_mm=B,font=sha(F),sheets={i.name:sha(i)for i in outputs})
 save(L/'Letterpress.json',record,check)
 print('C8 / 2 plates',record['pixels'])
if __name__=='__main__':varnish('--check'in sys.argv)

