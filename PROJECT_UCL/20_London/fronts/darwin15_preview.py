"""Local CPU proof of camera compositions, without loading the Blender scene.

Reuses the existing project rasterizer. Temporary triangles and the z buffer
live in tests/Darwin15. This is a shape read, not the final lighting pass.
"""
import math,sys,tempfile,struct,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
import darwin15 as m
import study
D=m.D;T=D/'tests/Darwin15'
O=np.array([m.X0,m.Y0,0],dtype='f4')
def packets():
 m.build()
 data=study.packets(m.colors)
 # Replace transparency only in this simple opaque rasterizer.
 glass=[np.array(list(bytes.fromhex(m.colors[k])),dtype='f4')/255. for k in m.MATERIALS if m.MATERIALS[k]=='glass']
 tr=np.array([c**2.2 for c in glass])
 data=[(p,c)for p,c in data if np.abs(c[0]-tr).sum(axis=1).min()>1.e-6]
 m.g.DATA.clear();m.g.REFS.clear()
 # Include original geometry of the central stair and two retained returns.
 sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus')]
 import eng_darwin as old
 old.stair()
 m.g.DATA={k:v for k,v in m.g.DATA.items()if k[2]!='screenBlue'}
 pal=dict(plasterWhite='eeeadc',teal='2a8077',terrazzo='d5c7af',opalGlow='fff4cf',carpetWarm='716457',
          brass='b39466',oakDark='624936',engLake='367d80',oakLight='bd9869',wallIvory='ece6d9',
          lead='434546',brushedMetal='b1afad',oakMid='94643d',steel='959da4')
 data.extend((p-O,c)for p,c in study.packets(pal))
 return np.concatenate([p for p,c in data]).astype('f4'),np.concatenate([c for p,c in data]).astype('f4')
def trim(v,c,eye,lens):
 # Clip crossing faces at 40 mm instead of losing an entire floor face when
 # a camera moves through a doorway.
 x=eye/np.linalg.norm(eye)
 plane=np.linalg.norm(eye)-.04
 d=(plane-np.dot(v,x))
 inside=np.all(d>0,axis=1)
 mixed=np.flatnonzero((d.max(axis=1)>0)&(~inside))
 q=[];color=[]
 for i in mixed:
  p=[]
  for a in range(3):
   b=(a+1)%3
   if d[i,a]>0:p.append(v[i,a])
   if (d[i,a]>0)!=(d[i,b]>0):
    p.append(v[i,a]+(v[i,b]-v[i,a])*(d[i,a]/(d[i,a]-d[i,b])))
  for b in range(2,len(p)):
   q.append([p[0],p[b-1],p[b]]);color.append(c[i])
 if not q:return v[inside],c[inside]
 return np.concatenate([v[inside],np.array(q,dtype='f4')]),np.concatenate([c[inside],np.array(color,dtype='f4')])
def preview(data,k,eye,at,mm,width=704,aspect=16/9,lights=3):
 v,c=data
 vec=np.array(eye)-np.array(at)
 dist=np.linalg.norm(vec)
 span=dist*36/mm
 v,c=trim(v-np.array(at,dtype='f4'),c,vec,mm)
 # Compact the visual gamut in the proof so the unlit depth buffer still
 # shows curved surfaces, regardless of room/window lighting.
 c=np.maximum(c,.013)**.76
 yaw=math.atan2(vec[0],-vec[1]);el=math.asin(vec[2]/dist)
 with tempfile.TemporaryDirectory(dir=T) as t:
  src=Path(t)/'mesh.tri';out=Path(t)/'test.ppm'
  with src.open('wb')as f:
   n=len(v)
   f.write(struct.pack('<ii',3*n,n))
   v.tofile(f);np.arange(3*n,dtype='i4').tofile(f);c.astype('f4').tofile(f)
  cmd=[D/'tmp/Fronts/stone',src,out,yaw,el,dist,width,aspect,span,0,lights]
  r=subprocess.run(list(map(str,cmd)),check=True,capture_output=True)
  with Image.open(out)as im:im.save(T/f'{k}.png')
  print(k,r.stdout.decode().strip()[:120])
def run(frames):
 T.mkdir(exist_ok=True)
 views={**m.REFRAME,**{k:(p,q,l)for k,_,p,q,l in m.cameras()}}
 data=packets()
 for k in frames or views.keys():
  preview(data,k,*views[k],aspect=4/3 if k==2422 else 16/9)
if __name__=='__main__':run([int(i)for i in sys.argv[1:]])

