"""Check the animated scan contact for a sample period and a complete stop."""
from bikeproof import *
checks=[[]for _ in riders]
for f in list(range(1,51,2))+[202]:
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 for i,(col,arm,ob,rear,left,right,crank,head) in enumerate(riders):
  if f==202:
   for k in (0,):pass
  v=sp.readback(ob);x,y,z=v.T
  delta=[]
  for sign,p in [(-1,left),(1,right)]:
   a,b,c=p.location
   d=v[(abs(x-a)<.055)&(abs(y-b)<.053)&(z>c-.11)]
   if len(d)==0:delta.append(.1111)
   else:delta.append(float(np.min(d[:,2]))-c-.009)
   contact=np.array([sign*bi.GRIP[0],bi.GRIP[1],bi.GRIP[2]])
   q=v-contact
   where=q[np.argmin(np.linalg.norm(q,axis=1))]
   delta.extend(where.tolist())
  checks[i].append(delta)
for i,series in enumerate(checks):
 a=np.array(series)*1000
 for j in [0,4]:
  q=a[:-1,j:j+4]
  print(i,j,[tuple(t.round().astype(int).tolist())for t in (q.min(0),q.mean(0),q.max(0),a[-1,j:j+4])],flush=True)
