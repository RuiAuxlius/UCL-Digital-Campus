"""Render an immutable .blend with Cycles. Only in-process render overrides are used."""
from pathlib import Path
import sys,time,json,argparse
D=Path(__file__).resolve().parent;R=D.parent
p=argparse.ArgumentParser();p.add_argument('model');p.add_argument('cameras');p.add_argument('--width',type=int,default=800);p.add_argument('--spp',type=int,default=5);p.add_argument('--folder',default='tests');p.add_argument('--ev',type=float,default=0.0);p.add_argument('--plain',action='store_true');p.add_argument('--full',action='store_true');p.add_argument('--suffix',default='');p.add_argument('--step',type=int,default=1)
a=p.parse_args()
import bpy
from mathutils import Vector
src=R/'10_Master_Scenes'/(a.model+'.blend')
if not src.exists():src=D/'tests'/(a.model+'.blend')
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=a.spp;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.06 if a.spp>=8 else .13
s.cycles.max_bounces=6 if a.full else 3;s.cycles.diffuse_bounces=4 if a.full else 2;s.cycles.glossy_bounces=2;s.cycles.transparent_max_bounces=12
s.cycles.sample_clamp_indirect=5.;s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*9/16);s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.render.image_settings.compression=32
if not a.full:
    for ob in bpy.data.objects:
        for m in ob.modifiers:
            if m.type=='BEVEL' and m.width<.03:m.show_render=False
out=D/a.folder;out.mkdir(exist_ok=True,parents=True);e=s.view_settings.exposure
ids=[int(k) for k in a.cameras.split(',')]
for i in ids:
    s.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('CAM %02d ·'%i));s.frame_set(a.step)
    s.view_settings.exposure=e+a.ev+float(s.camera.get('ev',0))
    path=out/('%s_%02d%s.png'%(a.model,i,a.suffix));s.render.filepath=str(path)
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    q=dict(file=str(path.relative_to(D)),source=src.name,camera=i,w=a.width,h=s.render.resolution_y,exposure=s.view_settings.exposure,steps=a.spp,bevels=a.full,seconds=round(time.monotonic()-t,2),engine='Blender Cycles CPU (OIDN)')
    print(q,flush=True)
    with (D/'logs/renders.jsonl').open('a') as f:f.write(json.dumps(q,ensure_ascii=False)+'\n')
