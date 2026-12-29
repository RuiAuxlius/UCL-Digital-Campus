"""Audit the 015 transforms the camera runtime uses for the gate leaves."""
from pathlib import Path
import numpy as np,struct,sys,json,collections
D=Path(__file__).resolve().parents[1]
def read(src,metal=False):
 out=collections.defaultdict(list)
 with src.open('rb')as f:
  magic,n,_=struct.unpack('<8s2I',f.read(16));assert magic==b'UCL444V1'
  for i in range(n):
   v,t,b,flags,r,g,bl,m=struct.unpack('<4I4f',f.read(32))
   f.seek(16*v,1);start=f.tell()
   tr=np.frombuffer(f.read(64*b),'<f4').reshape((-1,4,4))
   f.seek((4*t+15)//16*16,1)
   if b==1 and abs(float(tr[0,3,1])-(-7 if metal else -64.92))>(2. if metal else .025):continue
   if metal:
    ok=np.zeros(len(tr),bool)
    for x,y in [(236.829793,-8.713560),(236.322991,-5.257976)]:
     ok|=(abs(tr[:,3,0]-x)<.003)&(abs(tr[:,3,1]-y)<.003)
   else:ok=(abs(tr[:,3,0]-74.97)<1.3)&(abs(tr[:,3,1]+64.92)<.025)
   for j in np.flatnonzero(ok&(abs(tr[:,3,2])<.002)):
    q=tr[j]
    k=tuple(np.round(np.r_[q[3,:3],q[0,:2]],4).tolist())
    out[k].append([i,start+64*j,b,t//3,int(m)])
 return out
def test():
 data=read(D/'viewer/build/UCL_015/bloomsbury/scene.ucl')
 assert len(data)==2
 report=[]
 for k,v in sorted(data.items()):
  x,y,z,r,s=k
  assert abs(abs(x-74.97)-.708)<.001 and abs(y+64.92)<.001 and abs(z)<.001
  assert abs(r)<.001 and abs(s+(1 if x>74.97 else -1))<.001
  assert len(v)==(24 if s>0 else 26)and {q[2]for q in v}=={1}
  obj=dict(x=x,y=y,sign=s,parts=len(v),triangles=sum(q[3]for q in v),first=v[0][0],last=v[-1][0])
  print(obj);report.append(obj)
 assert report[0]['last']<report[1]['first']
 metal=read(D/'viewer/build/UCL_015/bloomsbury/scene.ucl',True)
 assert len(metal)==2,metal.keys()
 iron=[]
 for k,v in sorted(metal.items()):
  x,y,z,c,s=k
  direction=1 if y>-7 else -1
  a=3.30496924236-direction*.025
  assert abs(c-np.cos(a))<.001 and abs(s-np.sin(a))<.001 and {q[2] for q in v}<={1,2}
  iron.append(dict(x=x,y=y,direction=direction,parts=len(v),triangles=sum(q[3]for q in v),first=v[0][0],last=v[-1][0]))
 print('Iron',iron)
 assert iron[0]['parts']==iron[1]['parts']>0
 report=dict(iron=iron,master=json.loads((D/'viewer/build/UCL_015/bloomsbury/inside.json').read_text())['sha256'],leaves=report)
 (D/'logs/Hinges15.json').write_text(json.dumps(report,indent=1)+'\n')
 return data
if __name__=='__main__':test()
