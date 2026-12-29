from pathlib import Path
import json,math,sys,numpy as np,bpy
D=Path.cwd();T=D/'tests/South15'
sys.path[:0]=[str(D),str(D/'fronts')]
bpy.ops.wm.open_mainfile(filepath=str(T/'gower.blend'),use_scripts=False,load_ui=False)
from retain14 import retain
import south15 as m
sc=bpy.context.scene
edits=retain(m)
print('CUT',edits)
edits['edits']=m.adjust(sc)
(T/'readback.json').write_text(json.dumps(edits,indent=2))
print('CROP',len(edits['edits']['clipped']),len(edits['edits']['moved']),len(edits['edits']['hidden']))
print(edits['edits']['film'])
o=next(o for o in sc.objects if o.name.startswith('CAM 21 · '))
curves={(curve.data_path,curve.array_index):curve for l in o.animation_data.action.layers for s in l.strips
        for b in s.channelbags for curve in b.fcurves}
eye=np.array([[curves['location',j].evaluate(f) for j in range(3)]for f in range(1,3841)])
np.save(T/'camera21.npy',eye)
print('FILM',eye[::100][:9].round(3))


from mathutils.bvhtree import BVHTree
# Preserve actual remaining surfaces from the six local collections for
# cross-section replay. Meshes and instanced furniture alike.
deps=bpy.context.evaluated_depsgraph_get()
names=[];T0=[];T1=[];T2=[]
for rec in deps.object_instances:
    ob=rec.object;orig=ob.original
    if ob.type!='MESH' or ob.hide_render:continue
    if rec.is_instance and rec.parent.original.hide_render:continue
    mesh=ob.data
    if len(mesh.vertices)<3 or not len(mesh.polygons):continue
    v=np.empty(3*len(mesh.vertices),'f4');mesh.vertices.foreach_get('co',v)
    A=np.array(rec.matrix_world)
    v=v.reshape(-1,3)@A[:3,:3].T+A[:3,3]-[m.X,m.Y,0.]
    tri=np.empty(3*len(mesh.loop_triangles),'i4')
    mesh.loop_triangles.foreach_get('vertices',tri)
    vv=v[tri.reshape(-1,3)]
    mask=(vv[:,:,0].max(1)>-16)&(vv[:,:,0].min(1)<48)&(vv[:,:,2].max(1)>-.21)
    if not mask.any():continue
    nm=ob.name
    if ob.data.materials:
        mat=ob.data.materials[0];col=np.asarray(mat.diffuse_color)[:3]
    else:col=np.asarray([.44,.39,.33])
    n=int(mask.sum())
    T0.append(vv[mask].astype('f4'))
    T1.append(np.tile(col.astype('f4'),(n,1)));T2.extend([len(names)]*n);names.append(nm)
np.savez(T/'old.npz',tri=np.concatenate(T0),colors=np.concatenate(T1),oid=T2,names=names)
print('TRIANGLES',len(T2))

