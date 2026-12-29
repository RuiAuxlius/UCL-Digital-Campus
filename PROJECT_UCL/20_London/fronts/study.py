"""Compare the local 3D edit with the corresponding existing rendered meshes.
Every comparison is a fresh z-buffer render of the same set of triangles.
"""
from pathlib import Path
from collections import defaultdict,Counter
import os,sys,math,subprocess,json,struct,numpy as np
from PIL import Image
F=Path(__file__).resolve().parent;D=F.parent;T=D/'tmp/Fronts'
sys.path[:0]=[str(F),str(D.parent/'04_Scripts')]
import geo as g
def context(tag='74',from_y=-10.4):
 m=np.fromfile(T/(tag+'.bin'),dtype=[('face','f4',(3,3)),('color','f4',(4,)),('packet','u4')])
 m=m[(m['face'][:,:,1].min(axis=1)>=from_y)&(m['face'][:,:,2].min(axis=1)>-8)]
 return m['face'],np.clip(m['color'][:,:3],.019,.92),m['packet']
def triangles(k):
 p,idx,orig,n=g.DATA[k]
 run=np.frombuffer(orig,'i4');ids=np.frombuffer(idx,'i4')
 amt=np.diff(np.r_[run,len(ids)]);v=np.frombuffer(p,'f4').reshape(-1,3)
 tri=[]
 for span in np.unique(amt):
  q=run[amt==span]
  for j in range(1,span-1):tri.append(np.stack([ids[q],ids[q+j],ids[q+j+1]],axis=-1))
 return v,np.concatenate(tri)
def packets(colors):
 units=defaultdict(list)
 for k in g.DATA:
  proto,group,m,s,b=k
  v,t=triangles(k)
  col=np.array(list(bytes.fromhex(colors[m])),dtype='f4')/255
  col=np.broadcast_to(col**2.2,(len(t),3))
  units[proto].append((v[t],col))
 refs=defaultdict(list)
 for P,G,name,loc,r,scale in g.REFS:refs[P].append((name,loc,r,scale))
 def draw(src,A,b):
  for v,col in units[src]:yield v@A.T+b,col
  for name,loc,r,scale in refs[src]:
   S=np.array(g.matrix(r)).reshape(3,3)*scale;yield from draw(name,A@S,A@loc+b)
 return list(draw(None,np.identity(3,dtype='f4'),np.zeros(3,dtype='f4')))
def render(packets,out,eye=(10.94,-50,10),at=(10.94,0,10),span=29,w=960,aspect=1.,lights=9):
 allv=np.concatenate([p[0]for p in packets]).astype('f4')
 colors=np.concatenate([p[1]for p in packets]).astype('f4')
 offset=np.array(eye)-np.array(at);z=math.asin(offset[2]/np.linalg.norm(offset));a=math.atan2(offset[0],-offset[1])
 allv-=at
 out=Path(out);path=T/(out.stem+'.tri')
 with path.open('wb')as f:
  n=len(allv);f.write(struct.pack('<ii',3*n,n));allv.tofile(f);np.arange(3*n,dtype='i4').tofile(f);colors.tofile(f)
 ppm=T/(out.stem+'.ppm')
 cmd=[T/'stone',path,ppm,a,z,np.linalg.norm(offset),w,aspect,span,0,lights]
 subprocess.run(list(map(str,cmd)),check=True)
 with Image.open(ppm)as im:im.save(out)
 return n
def audit(n):
 tri,col,pk=context(n)
 x,y,z=tri.mean(axis=1).T
 t=(x>.32)&(x<21.53)&(y<.56)&(y>-3.75)&(z>.03)
 print(n,'triangles',len(x),'front',t.sum())
 for key,no in Counter(pk[t]).most_common(14):
  cut=tri[(pk==key)&t].reshape(-1,3)
  print(int(key),no,(cut.min(axis=0).round(2)).tolist(),(cut.max(axis=0).round(2)).tolist(),col[pk==key][0].round(2))
 print('Elevations',sorted(Counter(z[t].round(2)).most_common(11)))
 return render([(tri,col)],T/(n+'-existing.png'),w=910,aspect=1.1,span=29,lights=7)
if __name__=='__main__':audit(sys.argv[1])

