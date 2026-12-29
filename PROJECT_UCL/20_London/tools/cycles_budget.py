"""Optional working-set reduction for the M2 offline renders.

For Blender 5.2 the Metal path queue reads this variable before its first
allocation. It is a fraction of the driver's advertised working set, *not*
a total RAM limit. Reserve in addition to already synchronized scene memory.
See intern/cycles/device/metal/queue.mm and
intern/cycles/integrator/path_trace_work_gpu.cpp on blender-v5.2-release.

The environment is local to the render worker. With no explicit opt-in the
normal Cycles choices are untouched. Does not skip any rays or resize output.
"""
import os,math,re,sys
MiB=1<<20
def settings():
 advertised=int(os.getenv('UCL_WORKING_SET_BYTES','0'))
 target=int(os.getenv('UCL_QUEUE_MIB','0'))
 gpu=os.getenv('UCL_GPU_DENOISE','0')=='1'
 if target:
  if not (0<advertised and 200<=target<=2048):
   raise ValueError('Set UCL_WORKING_SET_BYTES from tools/metal_memory.mm and choose UCL_QUEUE_MIB between 200 and 2048.')
 return advertised,target,gpu
def percent(memory_mib,target,advertised):
 # Retain at least another 7% of the synchronised scene size if the stats
 # callback precedes the last object update. Never enlarge the normal queue.
 return max(1,min(90,math.ceil(((1.07*memory_mib+target)*MiB*100)/advertised)))
def configure(s):
 advertised,target,gpu=settings()
 if not (gpu or target)or sys.platform!='darwin'or s.cycles.device!='GPU':return {}
 import bpy
 if not bpy.app.version[:2]==(5,2):return {}
 if gpu and hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=True
 record=dict(denoise='GPU'if getattr(s.cycles,'denoising_use_gpu',False)else'CPU')
 if not target:return record
 record.update(request_mib=target,recommended_bytes=advertised)
 attr='CYCLES_METAL_WORKING_SET_PERCENT'
 measured=re.compile(r'Mem:\s*([0-9]+(?:\.[0-9]+)?)\s*([KMGT])',re.I)
 def observe(*args):
  msg=next((a for a in args if isinstance(a,str)and 'Mem:'in a),'')
  if not msg:return
  if not ('Writing constant memory'in msg or 'Sample 0/'in msg or 'Updating Device'in msg or 'Loading denoising kernels'in msg):return
  found=measured.search(msg)
  if not found:return
  size=float(found[1])*1024**('KMGT'.index(found[2].upper())-1)
  if 'Sample 0/' in msg:
   if 'first_sample_mib'not in record:
    record.update(first_sample_mib=size,working_set_percent=int(os.getenv(attr,'90')))
    print('Metal memory at sample 0',record,flush=True)
   return
  if 'first_sample_mib'in record:return
  share=percent(size,target,advertised)
  record.update(scene_mib=size,working_set_percent=share)
  os.environ[attr]=str(share)
 bpy.app.handlers.render_stats.append(observe)
 return record
if __name__=='__main__':
 for v in (29,180,420,1150,2026):
  print(v,percent(v,340,5726633984))
 assert percent(29,340,5726633984)==7
 assert percent(4096,340,5726633984)<=90

