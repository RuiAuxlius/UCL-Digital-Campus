"""Blocking for Walking In. Edit the moves, then rebuild the sampled cameras.
Tracks are sampled along their original 3D paths. Dollies start from surveyed
camera *poses*, move through the 3D model and retain a physical lens in mm.
"""
from pathlib import Path
import numpy as np, math, sys, json
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'viewer'))
import journeys as J
# walk (route,first,last) or dolly (source view, forward, right, lift, clockwise, pitch)
# plus duration in beats and the original walking route for the sound location.
PLAN=[
 [(5,104,(104,209,282)),(5,104,(104,300,374)),(4,104,(2308,-.42,.39,.12,4.,-2.)),
  (5,104,(2302,1.07,-.10,.22,4.,-4.)),(5,104,(104,1408,1492))],
 [(5,370,(370,14,91)),(5,370,(2325,.54,.34,-.025,-7.,0.)),(5,373,(373,382,457)),
  (4,373,(2326,.41,.11,.22,3.,-3.)),(5,373,(2327,.64,.35,.035,-9.,1.))],
 [(5,1023,(1023,85,163)),(4,1023,(2347,-.24,-.40,.025,8.,-2.)),(5,1023,(1023,360,443)),
  (5,1023,(2363,.24,.32,.085,-9.,2.)),(5,1029,(2367,.84,.11,-.035,-3.,.65))]]
def move(poses,views,rule,n):
 x=np.linspace(0.,1.,n)
 # Cosine speed change with a little speed left at a direct cut.
 x=x-.22*np.sin(2*np.pi*x)/(2*np.pi)
 if len(rule)==3:
  k,a,b=rule;src=poses[k]
  assert 1<=a<b<=len(src)
  tick=a-1+x*(b-a);lo=np.floor(tick).astype(int)
  v=J.blend(src[lo],src[np.minimum(len(src)-1,lo+1)],tick-lo)
  v[:,3:6]=np.unwrap(v[:,3:6],axis=0)
  # Stabilise the tilt and footsteps without changing a corner of the floor path.
  w=np.hanning(19); w/=w.sum()
  for i in [2,3,4,5]:
   v[:,i]=np.convolve(np.pad(v[:,i],9,mode='edge'),w,mode='valid')
  return v
 k,d,r,z,a,b=rule
 v=np.tile(views[k],(n,1));h=v[0,3]
 dx=d*math.sin(h)+r*math.cos(h);dy=d*math.cos(h)-r*math.sin(h)
 v[:,:5]+=(x-.43)[:,None]*[dx,dy,z,math.radians(a),math.radians(b)]
 return v
def build(src,folder,looks):
 assert src.resolve()!=folder.resolve()
 folder.mkdir(parents=True,exist_ok=True)
 # Only immutable world data is shared with the viewer. No edits reach the master.
 for f in src.iterdir():
  if f.name.startswith('route')or f.name=='inside.json' or not f.is_file():continue
  dest=folder/f.name
  if dest.is_symlink() and dest.resolve()==f.resolve():continue
  if dest.is_symlink():dest.unlink()
  if dest.exists():raise RuntimeError(dest)
  dest.symlink_to(f)
 meta=J.load(src/'inside.json')
 byid={a['id']:a for a in meta['walks']}
 used={key for leg in PLAN for n,key,rule in leg}
 poses={k:J.triad(np.fromfile(src/byid[k]['file'],'<f4').reshape(-1,36)) for k in used}
 views={s['id']:J.triad(p[None])[0]for s,p in zip(meta['shots'],np.fromfile(src/'bookmarks.ucl','<f4').reshape(-1,36))if 2300<=s['id']<=2370}
 report=[];parts=[];meta['walks']=[];cursor=0
 for group,(sky,ev) in zip(PLAN,looks):
  assert sum(g[0]for g in group)==24
  leg=[]
  for beats,key,rule in group:
   clip=5101+len(report);n=beats*20
   v=move(poses,views,rule,n)
   raw=J.camera(v);check=J.triad(raw);assert np.isfinite(raw).all()
   ds=J.norm(np.diff(check[:,:3],axis=0));da=np.degrees(J.norm(J.wrap(np.diff(check[:,3:6],axis=0))))
   assert ds.max()<.057 and da.max()<1.84,(rule,ds.max(),da.max())
   out=folder/('cam%d.ucl'%clip);raw.tofile(out)
   name=byid[key]['name'];length=round(float(sum(ds)),4)
   meta['walks'].append(dict(id=clip,frames=n,name=name,file=out.name,length=length,jumps=0))
   report.append(dict(id=key,name=name,shot=clip,start=1,end=n,first=cursor+1,rule=rule,length=length,frame_step=round(float(ds.max()),5),
      peak_degrees=round(float(da.max()),4),file=out.name,sha256=J.sha(out)))
   leg.append(dict(id=clip,first=1,last=n,seconds=cursor/24.,weather=sky,ev=ev,baked=True))
   cursor+=n
  parts.append(leg)
 assert cursor==1440
 J.save(folder/'inside.json',meta)
 J.save(folder/'edit.json',report)
 return report,parts
