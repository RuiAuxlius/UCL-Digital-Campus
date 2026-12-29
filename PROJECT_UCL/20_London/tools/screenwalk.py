"""Distance between the projected feature camera and stage marks, other
animated cameras are ignored. Use the fully baked root keys from the loaded
source or an independently generated cast register. Secondary to motioncheck.
"""
from pathlib import Path
import numpy as np,json,sys
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D));import reel
key=sys.argv[1] if len(sys.argv)>1 else 'Rain17'
motion=np.load(D/'logs'/(key+'_motion.npz'));full=json.load(open(D/'logs'/(key+'.json')))
frames={q:motion[q] for q in motion}
for sh in reel.EDL:
 n=sh['last']-sh['first'];z=[reel.lens(sh['id'],t/n)for t in range(n+1)]
 eyes=np.array([v[0]for v in z]);aim=np.array([v[1]for v in z]);vel=np.diff(eyes,axis=0)*24.;speed=np.linalg.norm(vel,axis=1)
 target=aim-eyes;target/=np.linalg.norm(target,axis=1)[:,None]
 nearest=[];near=[]
 for k,M in frames.items():
  pts=M[sh['first']-1:sh['last'],:3] if len(M)>1 else M[:,:3]
  if len(pts)>1 and len(pts)<len(eyes):continue
  v=pts-eyes+[0,0,1.03]
  planar=np.abs(v[:,2]);dd=np.linalg.norm(v[:,:2],axis=1)
  d=np.linalg.norm(v,axis=1)
  j=d.argmin()
  nearest.append((round(float(d[j]),2),k,j+sh['first']))
  if planar[j]<1.07 and dd[j]<(.65 if k[0]=='p'else 1.91 if k[0]=='b' else 3.41):near.append((k,int(j)+sh['first'],dd[j].round(2)))
 print('%02d  %.2f-%.2fm/s'%(sh['id'],speed.min(),speed.max()),str(sorted(nearest)[0]),near)

