from pathlib import Path
import sys,time,bpy
D=Path(__file__).resolve().parents[1]
opts=bpy.context.preferences.addons['cycles'].preferences
opts.compute_device_type='METAL'
opts.refresh_devices()
for d in opts.devices:d.use=d.type=='METAL';print('Device',d.name,d.use,flush=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.device='GPU'
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.cycles.samples=4
s.render.filepath=str(D/'tests/test_gpu.png')
s.cycles.use_denoising=True
t=time.perf_counter()
bpy.ops.render.render(write_still=True)
print('GPU ready',time.perf_counter()-t,flush=True)
