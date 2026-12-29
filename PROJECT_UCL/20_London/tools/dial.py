"""The gate clock. Depth samples of the actual little steel profiles."""
from pathlib import Path
import json,sys,struct,subprocess
import numpy as np
from math import *
from PIL import Image
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'architecture'),str(P),str(P.parent/'19_Campus'),str(P.parent/'04_Scripts')]
import geo as g,horology as dial,gateway as gate,reel
dial.prepare()
gate.roof(gate.X+gate.P['centres']/2,gate.Y+gate.P['skew'])
x,y,z=gate.X+gate.P['centres']/2-gate.P['louvre']/2-.047,gate.Y+gate.P['skew'],(gate.P['cap']+gate.P['ridge'])*.5-.049
M={**gate.PALETTE,**dial.PALETTE,'lead':'4a4748'}
def mesh():
 C=[];V=[];F=[];k=0
 for (_,_,m,o,b),(v,f,i,n)in g.DATA.items():
  P=np.frombuffer(v,'<f').reshape(-1,3);I=np.frombuffer(f,'<i')
  L=np.frombuffer(i,'<i');cnt=np.diff(np.r_[L,len(I)])
  A=[]
  for j in range(1,cnt.max()-1):
   indices=L[cnt>j+1];A.append(k+np.stack([I[indices],I[indices+j],I[indices+j+1]],1))
  a=np.concatenate(A)
  rgb=(np.frombuffer(bytes.fromhex(M[m]),dtype='u1')/255.)**2.2
  V.append(P);F.append(a);C.append(np.broadcast_to(rgb,(len(a),3)));k+=len(P)
 return np.concatenate(V),np.concatenate(F),np.concatenate(C)
pts,faces,col=mesh()
root=P/'tests'
meta=[]
def draw(name,p,q,w,ar,l,n):
 folder=root/(name+'.dat')
 v=pts-q
 with open(folder,'wb')as out:
  out.write(struct.pack('<ii',len(v),len(faces)))
  v.astype('f').tofile(out)
  faces.astype('i').tofile(out)
  col.astype('f').tofile(out)
 path=root/(name+'.ppm')
 d=np.linalg.norm(p-q);u=(p-q)/d;el=asin(u[2]);az=atan2(u[0],-u[1])
 rx=np.array([cos(az),sin(az),0]);ry=np.cross(u,rx)
 v=np.array([x,y,z])-q
 screen=np.array([.5,.5])+np.array([np.dot(v,rx),-ar*np.dot(v,ry)])*l/36/(d-np.dot(v,u))
 scale=l*w/36/(d-np.dot(v,u))*.755
 print(name,w,round(w/ar),len(pts),len(faces),screen,round(scale))
 meta.append(dict(name=name,clock_xy=screen.tolist(),diameter=round(scale,3)))
 subprocess.run([str(root/'measure'),str(folder),str(path),*map(str,(az,el,d,w,ar,36*d/l,0,n)),*(['warn'] if '--warn'in sys.argv else [])],check=True)
 img=Image.open(path)
 img.save(root/(name+('Check' if '--warn'in sys.argv else '')+'.png'))
draw('SouthFace',np.array([x-4.276,y+.014,z-.04]),np.array([x,y,z]),741,1.,133.,24)
for j,t in enumerate([0,.5,1.]):
 p,q,mm,shift,*_=reel.lens(2,t)
 d=np.linalg.norm(q-p)
 rx=np.cross(q-p,[0.,0.,1.]);rx/=np.linalg.norm(rx);up=np.cross(rx,q-p)/d
 draw('LodgeClock'+str(j),p,q+up*(shift*36*d/mm),730,2.35294,mm,8)
(P/'logs'/'dial.json').write_text(json.dumps(meta,indent=1))

