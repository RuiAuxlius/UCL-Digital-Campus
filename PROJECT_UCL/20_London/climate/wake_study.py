"""Make a per-trajectory table from the exact public frame packet.
All distances in this table use display vertices in campus XYZ. A row
ends on a restart or a quantisation-induced break, not at each frame.
The published instantaneous velocity is a sample, not a derivative of XYZ.
"""
from pathlib import Path
import csv,io,json,sys,argparse
import numpy as np
from wake_geometry import W,sha
from wake_pack import unpack,decode
def review(write):
 q,block=decode()
 assert q==json.loads((W/'audit.json').read_text())
 p,v,start=unpack(block)
 F,N=v.shape
 assert F==721 and N==1536 and start[0].all()
 previous=np.zeros_like(p);previous[1:]=p[:-1]
 dp=p-previous;dp[start]=0
 ds=np.linalg.norm(dp,axis=-1)
 assert (ds<1.).all() and np.all(np.isfinite(ds))
 assert start.sum()==N+sum(q['solver']['reseed'].values())+q['checks']['render_splits']
 # Check the tabular export from the solver, in raw, prequantisation units.
 rows=list(csv.DictReader((W/'probes.csv').read_text().splitlines()))
 assert len(rows)==4*F
 tabs=[]
 text=io.StringIO()
 writer=csv.writer(text,lineterminator='\n')
 writer.writerow('slot,source_group,start_frame,end_frame,start_t_s,end_t_s,elapsed_s,start_x_m,start_y_m,start_z_m,end_x_m,end_y_m,end_z_m,min_z_m,max_z_m,travel_m,chord_m,mean_ms,peak_ms,peak_frame'.split(','))
 paths=[];counts=np.zeros((4,F),'i')
 for j in range(N):
  C=j//384
  a=np.flatnonzero(start[:,j])
  for t,z in zip(a,np.r_[a[1:],F]):
   x=p[t:z,j].astype(float)
   speed=v[t:z,j]
   full=float(ds[t:z,j].sum(dtype='d'))
   chord=np.linalg.norm(x[-1]-x[0])
   assert full+1.e-4>=chord
   peak=int(t+np.argmax(speed))
   counts[C,t]+=1
   args=(t/24,(z-1)/24,(z-t-1)/24,*x[0],*x[-1],x[:,2].min(),x[:,2].max(),full,chord,speed.mean(),speed.max())
   writer.writerow([j+1,C,t+1,z,*('%.6f'%s for s in args),peak+1])
   paths.append((C,j,t,z,full,chord,x[-1,2]-x[0,2],x[:,2].max()-x[:,2].min()))
 delta=0.
 for row in rows:
  t=int(row['frame'])-1;k=int(row['source'])
  s=v[t,k*384:(k+1)*384]
  assert not int(row['alarms'])
  assert int(row['tick'])==8192+t*5
  assert abs(float(row['t_s'])-t/24)<1.e-4
  delta=max(delta,abs(float(row['mean_ms'])-float(s.mean())),abs(float(row['peak_ms'])-float(s.max())))
  assert counts[k,t]>=int(row['new_seeds'])
 assert delta<.00061
 a=np.array(paths,dtype=float)
 assert int(sum(a[:,3]-a[:,2]))==F*N
 assert abs(a[:,4].sum()-ds.sum(dtype='d'))<1.e-4
 for i in range(4):
  A=a[a[:,0]==i];k=slice(384*i,384*(i+1))
  assert len(A)==counts[i].sum()
  top=A[np.argmax(A[:,7])]
  tabs.append(dict(group=i,segments=len(A),sample_count=F*384,peak_id=int(top[1])+1,first=int(top[2])+1,last=int(top[3]),vertical_m=float(top[7]),longest_m=float(A[:,4].max()),mean_ms=q['cohorts'][i]['mean_ms'],speed90_ms=q['cohorts'][i]['percentile_90_ms']))
 table=text.getvalue()
 out=W/'paths.csv'
 if write:out.write_text(table)
 assert out.read_text()==table
 report=dict(trajectory_csv=sha(out),source=q['sha256'],decoded_samples=F*N,segments=len(a),max_probe_speed_error_ms=delta,summary=tabs)
 dest=W/'paths.json'
 if write: dest.write_text(json.dumps(report,indent=1)+'\n')
 else: assert json.loads(dest.read_text())==report
 print('Verified',report['decoded_samples'],'points across',len(a),'continuous paths',delta)
 for r in tabs: print(r['group'],round(r['mean_ms'],3),r['peak_id'],r['first'],r['last'],round(r['vertical_m'],2))
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--write',action='store_true')
 review(p.parse_args().write)
