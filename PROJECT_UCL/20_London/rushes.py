"""Scout selected frame numbers from the feature film. Rebuild editable film
cameras in the disposable session to compare variations without remeshing.
"""
import sys,json,time
from pathlib import Path
start_clock=time.monotonic()
from plates20 import a,start,bpy,D
from framing import Visibility
import reel,numpy as np
s=start();reel.refresh(s);ev=s.view_settings.exposure
out=D/a.folder;out.mkdir(exist_ok=True,parents=True)
plan=[]
for x in a.ids.split(','):
 if '-'in x:
  i,h=x.split('-');frames=[int(q) for q in h.split('+')]
 else:i=x;frames=None
 sh=reel.EDL[int(i)-1]
 c=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith('CAM %d ·'%sh['camera']))
 if frames is None:frames=[sh['first'],sh['last']]
 for t in frames:plan.append((c,sh,t))
if a.radius:
 v=Visibility(s,(min(t[-1]for t in plan),max(t[-1]for t in plan)));msk=np.zeros(len(v.raw),'?')
 if a.scout:
  for j,o in enumerate(v.raw):
   if v.pad[j]<190:continue
   x=o
   while x.parent:x=x.parent
   if x.get('seated_id')is not None or o.name.startswith('Drop '):v.pad[j]=2.74
 for c,sh,t in plan:
  s.frame_set(t);ray=v.visit(c,a.radius,a.guard)
  if a.scout and sh['inside']:
   # The study stays a full room and exterior buffer on all sides.
   # Avoid outlying kinetic props and the metropolitan facade instances.
   r={10:25.,11:36.,12:41.,13:26.,15:30.}.get(sh['id'],a.radius)
   delta=np.maximum(abs(v.center-np.array(c.location))-v.extent,0.)
   ray&=(np.sum(delta**2,axis=1)<r*r)
  msk|=ray
 v.isolate(msk)
for c,sh,t in plan:
 p=out/f'{a.version}_neg{sh["id"]:02d}_{t:04d}{a.tag}.png'
 if a.resume and p.exists():continue
 s.camera=c;s.frame_set(t);s.view_settings.exposure=ev+sh['ev']+a.ev;s.render.filepath=str(p)
 bpy.ops.render.render(write_still=True)
 print(round(time.monotonic()-start_clock,2),p.name,flush=True)

