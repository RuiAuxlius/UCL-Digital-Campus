"""Read-only budget report of a frozen camera set before opening Cycles."""
import bpy,json,os,sys,math
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parents[1]
p=next((D/'tmp/filmsets').glob(sys.argv[1]+'*.blend')) if '.blend' not in sys.argv[1] else D/sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=bpy.context.scene
users={}
for o in bpy.data.objects:
 if o.type!='MESH':continue
 if o.data in users:continue
 users[o.data]=list((o.users_collection[0].name if o.users_collection else '-',o.name, len(o.data.polygons),len(o.data.loops)-2*len(o.data.polygons),
    sum(len(k.data)for k in o.data.shape_keys.key_blocks)if o.data.shape_keys else 0,
    [(m.type,m.width if m.type=='BEVEL'else 0)for m in o.modifiers if m.show_render]))
counts=Counter()
areas=Counter()
for group,name,p,tris,k,mod in users.values():
 counts[group]+=tris
 if mod:areas[group]+=tris
print('Triangle counts',sum(counts.values()),'with modifiers BEFORE evaluation',sum(areas.values()))
for g,q in counts.most_common(22):print(q,'◬',areas[g],g)
print('Largest 16 meshes')
for params in sorted(users.values(),key=lambda x:-x[3])[:16]:print(params)
print('Large images')
P=[]
for im in bpy.data.images:
 if not im.packed_file:continue
 # Do not request image.size on packed files here. Decoding only to inspect
 # metadata would itself perturb the small-memory test.
 P.append((im.packed_file.size,im.name))
print(len(P),round(sum(x[0]for x in P)*1.e-6),'MB')
for q,name in sorted(P,reverse=True)[:15]:print(round(q*1.e-3),'kB',name)
print('Textures, device, motion',s.cycles.texture_limit_render,s.cycles.device,s.render.use_motion_blur)
print('Keyed triangles',sum(v[3] for v in users.values()if v[4]))
print('Animated',sum(bool(o.animation_data)for o in bpy.data.objects),'objects')
print('Bevelled triangle count',sum(v[3]for v in users.values()if any(m[0]=='BEVEL'for m in v[-1])))
print('Lights',Counter(o.data.type for o in s.objects if o.type=='LIGHT'))
print('Set',s.render.resolution_x,s.render.resolution_y)

