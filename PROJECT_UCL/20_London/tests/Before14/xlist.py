from pathlib import Path
import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath=str(Path.cwd().parent/'17_Exports/London/Workshop/Walking In.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
c=bpy.data.collections['six steps and platform lift']
print('Root',tuple(c.objects[0].parent.location),tuple(c.objects[0].parent.rotation_euler))
for o in c.objects:
 if o.type!='MESH':continue
 xs=np.array([(o.matrix_world@v.co)[:]for v in o.data.vertices])
 x=xs[:,0]
 u=np.unique(x.round(3))
 print(o.name.split(' • ')[0],len(x),np.array(xs[:,1:].min(axis=0)).round(2),np.array(xs[:,1:].max(axis=0)).round(2),' | ', ' '.join(str(i)for i in u)if len(u)<13 else ' '.join('%.3f~%.3f'%(g.min(),g.max())for g in np.split(u,np.flatnonzero(np.diff(u)>.111)+1)))

