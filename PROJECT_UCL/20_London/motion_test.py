"""Render several real animated frames in one Cycles session. See logs/timings.jsonl."""
import sys,time,json
from pathlib import Path
t0=time.monotonic()
def tick(*q):print('%.2f'%(time.monotonic()-t0),*q,flush=True)
from plates20 import a,start,bpy,D
from framing import Visibility
s=start();tick('loaded',s.cycles.device)
cam=next(o for o in s.objects if o.name.startswith('CAM %02d ·'%int(a.ids)))
s.camera=cam
s.view_settings.exposure+=float(cam.get('ev',0))+a.ev
if a.radius:
 v=Visibility(s,(a.frame,a.frame+4));tick('bounds')
 keep=v.visit(cam,a.radius,a.guard);v.isolate(keep);tick('isolated')
s.frame_start=a.frame;s.frame_end=a.frame+4;s.frame_step=1
s.render.filepath=str(D/'proofs'/f'{a.version}_{a.ids}_run{a.tag}_')
s.cycles.use_animated_seed=False;s.cycles.seed=1077
s.render.use_motion_blur=True;s.render.motion_blur_shutter=.384
tick('ready',len(bpy.data.objects),len(s.objects),len(bpy.data.materials))
t=time.monotonic()
def done(scene,*args):
 global t
 now=time.monotonic();r=dict(source=a.version,cam=int(a.ids),frame=scene.frame_current,width=a.width,spp=a.spp,duration=round(now-t,3),index=a.tag)
 with open(D/'logs/timings.jsonl','a') as f:f.write(json.dumps(r)+'\n')
 tick('finished',r);t=now
bpy.app.handlers.render_write.append(done)
bpy.ops.render.render(animation=True,write_still=False)
tick('done')
