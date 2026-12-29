"""Small CPU tests for the postprocessor. Temporary synthetic data only."""
import numpy as np
import tempfile,json
from pathlib import Path
import wake_pack as w
def test():
 m=np.zeros((52,192,256),'u1')
 m[2,105,131]=255
 p=np.array([[2.91,1.75,2.44],[1.,1.,1.],[3.046,2.11,2.93],[-.999999,-.000001,3.3334]],'f')
 q=np.array([[3.11,2.14,2.45],[1.,1.,1.],[3.77,2.41,2.93],[-.999999,-.000001,3.3334]],'f')
 assert w.crossing(p,q,m).tolist()==[True,False,False,False]
 assert w.crossing(q,p,m).tolist()==[True,False,False,False]
 assert (np.floor(p)==np.floor(w.quant(p)/w.RATE-w.ZERO)).all()
 with tempfile.TemporaryDirectory()as d:
  d=Path(d)
  n=128;t=30
  r=np.zeros((t,n),w.DT)
  r['xyz'][:,:,0]=np.arange(n)*.01
  r['xyz'][:,:,1]=np.arange(t)[:,None]/-16.
  r['xyz'][:,:,2]=np.arange(n)[None,:]*.2+1.1
  r['age'][:]=np.arange(t)[:,None]
  r['velocity'][...,1]=-1.5
  r['age'][17:,34]-=17;r['xyz'][17:,34,0]+=19
  m.tofile(d/'solids.u8');r.tofile(d/'paths.f32u')
  rec=dict(tracers=n,frames=t,n=[256,192,52],origin=[-128,-104,0],spacing=1,alarms=0,dt=1/24,
   warmup=4,solver_ticks=4+5*(t-1),continuous=n*(t-1)-1,reseed={'edge':1})
  (d/'info.json').write_text(json.dumps(rec))
  w.audit(d,True)
  out,tile=w.decode(d/'tracks.js')
  x,s,first=w.unpack(tile)
  assert np.array_equal(r['age']==0,first)and np.max(np.abs(x-r['xyz']))<.002
  assert np.max(np.abs(s-1.5))<1e-6
  print('PASS')
if __name__=='__main__':test()
