"""Local preview with the same triangles used to build the scene, plus checks."""
import sys,json,subprocess,struct
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'architecture'),str(P.parent/'04_Scripts')]
import portico,geo,acanthus
def soup(revised=True):
 if revised:acanthus.prepare()
 portico.order();vtx=[];tri=[];offset=0;tot=0;metrics=[]
 for key,(v,i,stop,name)in geo.DATA.items():
  if key[0]!=acanthus.NAME:continue
  x=np.frombuffer(v,'<f').reshape(-1,3)
  starts=np.frombuffer(stop,'<i')
  counts=np.diff(np.r_[starts,len(i)])
  ids=np.frombuffer(i,'<i')
  parts=[]
  for k in range(1,counts.max()-1):
   hot=starts[counts>k+1]
   parts.append(np.stack([ids[hot],ids[hot+k],ids[hot+k+1]],axis=1))
  T=np.concatenate(parts,axis=0)
  a,b,c=x[T[:,0]],x[T[:,1]],x[T[:,2]]
  d=np.linalg.norm(np.cross(b-a,c-a),axis=1)
  vol=(np.cross(b-a,c-a)*a).sum()/6
  e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]).astype('i8')
  dif=np.sort(e[:,0]*len(x)+e[:,1])!=np.sort(e[:,1]*len(x)+e[:,0])
  cnt=int(np.count_nonzero(dif))
  metrics.append(dict(batch=name,faces=len(starts),triangles=len(T),volume=float(vol),bad_edges=cnt,bad_faces=int((d<1.e-11).sum())))
  vtx.append(x)
  tri.append(T+offset)
  offset+=len(x);tot+=len(stop)
 m=np.concatenate(tri,axis=0);v=np.concatenate(vtx,axis=0)
 name='order' if revised else 'orderBase'
 # Diagnostic use only. Export the cap and the top part of the flutes.
 cut=m[(v[m,2].max(axis=1)>7.68)]
 with open(P/'tests'/(name+'.dat'),'wb') as f:
  f.write(struct.pack('<ii',len(v),len(cut)))
  v.astype('<f4').tofile(f)
  cut.astype('<i4').tofile(f)
 print('Order',name,len(v),'vertices',tot,'faces',len(m),'triangles',len(cut),'in preview')
 print('Check',sum(a['bad_edges'] for a in metrics),'directed edges',sum(a['bad_faces']for a in metrics),'degenerate faces')
 (P/'logs'/(name+'_diagnostics.json')).write_text(json.dumps(metrics,indent=2))
 return name
def check(name,out,yaw,pitch,d,width,ratio,span,z,samples):
 p=P/'tests'
 f=p/(out+'.ppm')
 subprocess.run([str(p/'stone_detail'),str(p/(name+'.dat')),str(f),*map(str,(yaw,pitch,d,width,ratio,span,z,samples))],check=True)
 Image.open(f).save(p/(out+'.png'))
if __name__=='__main__':
 name=soup('--old' not in sys.argv)
 s=int(sys.argv[2]) if len(sys.argv)>2 else 20
 check(name,sys.argv[1],0.,-.295,6.3,960,1.106,1.759,8.598,s)
 if '--detail' in sys.argv:
  check(name,sys.argv[1]+'R',.574,-.154,4.96,813,1.34,1.941,8.644,s)
  check(name,sys.argv[1]+'E',.137,-.029,4.395,995,2.35294,2.555,8.772,s)

