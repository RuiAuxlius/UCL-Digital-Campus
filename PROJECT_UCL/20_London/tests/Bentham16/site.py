from pathlib import Path
import numpy as np,json,sys,struct
from collections import defaultdict
D=Path('viewer/build/UCL_015/bloomsbury')
mat=defaultdict(list)
for name,m in json.loads((D/'scene.json').read_text())['materials'].items():mat[struct.pack('<4f',*m['rgb'],m['code'])].append(name)
f=(D/'scene.ucl').open('rb');N=struct.unpack('<8s2I',f.read(16))[1]
def p(v):return ' '.join(str(round(float(x),4))for x in v)
for i in range(N):
 v,t,n,flag=struct.unpack('<4I',f.read(16));rgb=f.read(16);tag=mat[rgb][0]if mat[rgb]else'?'
 if n==1 and v<22000 and i<16000 and (len(sys.argv)==1 or tag in sys.argv):
  x=np.frombuffer(f.read(16*v),'<f4').reshape((-1,4))[:,:3]
  h=np.frombuffer(f.read(64),'<f4').reshape((4,4));f.seek((4*t+15)//16*16,1)
  if np.max(abs(h[3,:3]))>1e-4:continue
  mask=(abs(x[:,0])<12.9)&(abs(x[:,0])>10.93)&(x[:,1]>38.1)&(x[:,1]<55.36)&(x[:,2]>.577)&(x[:,2]<5.78)
  if mask.any() or tag=='brick' and x[:,1].max()>=55 and x[:,1].min()<42 and (np.abs(np.abs(x[:,0])-11.76)<.3).any():
   z=x[mask] if mask.any()else x
   print(i,tag,v,'=>',int(mask.sum()),'  ',p(z.min(0)),' - ',p(z.max(0)))
   if tag=='brick' and i<5400:
    for j in range(0,min(v,96),8):print(' '*6,p(x[j:j+8].min(0)),p(x[j:j+8].max(0)))
 else:f.seek(16*v+64*n+(4*t+15)//16*16,1)
 if i>=16000:break
