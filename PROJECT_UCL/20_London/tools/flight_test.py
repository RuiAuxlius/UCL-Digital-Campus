"""Check the authored lens rails against terrain and reconstructed attitude."""
from pathlib import Path
import numpy as np,json,sys
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parents[1]
sys.path[:0]=list(map(str,[D,D/'architecture',D/'survey']))
import airborne,topography as top
top.check()
zero=np.median(top.sample(np.arange(-4,5)[None,:],np.arange(-18,-10)[:,None]))
summaries=[]
for k in airborne.BEATS:
 t=airborne.path(k);frames,x,e,l,s,d,b=t
 info=airborne.stats(k,t)
 box=Rotation.from_euler('xyz',e)
 forward=box.apply([0,0,-1.])
 residual=np.linalg.norm(forward-(b-x)/d[:,None],axis=1)
 assert max(residual)<.00001
 heights=np.array([top.sample(x[:,0]+i,x[:,1]+j,top.DSM)-zero for i in range(-2,3) for j in range(-2,3)])
 altitude=x[:,2]-heights.max(0)
 step=np.diff(x,axis=0)
 turn=np.linalg.norm((box[1:]*box[:-1].inv()).as_rotvec(),axis=1)*180/np.pi
 info.update(max_attitude_deg_frame=round(float(turn.max()),4),nearest_dsm_m=round(float(altitude.min()),2),nearest_dsm_at=int(altitude.argmin()+1),
  median_dsm_m=round(float(np.median(altitude)),2),max_attitude_error=float(residual.max()),peak_step_m=round(float(np.linalg.norm(step,axis=1).max()),5))
 print(k,info['nearest_dsm_m'],info['nearest_dsm_at'],info['max_attitude_deg_frame'],info['peak_step_m'])
 assert np.isfinite(altitude).all() and altitude.min()>3 and turn.max()<.64,info
 summaries.append(info)
(D/'logs/flight_lines.json').write_text(json.dumps(summaries,indent=1,ensure_ascii=False)+'\n')

