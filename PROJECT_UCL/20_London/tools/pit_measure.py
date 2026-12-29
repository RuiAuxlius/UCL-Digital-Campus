"""Mechanical, camera and layout checks against the reopened Blender model.
Use from pit_studio --check, or run on the distributed Orchestra.blend.
These tests describe the animation, not the machinery of the real venue.
"""
import itertools,sys,json,math,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pit_studio import D,E,pit,stamp
import pit_release as pub
import reel
def profile(scene,f):
    bpy.context.window.scene=scene
    scene.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    g=[];faces=[];names=[]
    for v in scene.objects:
        if v.type!='MESH' or v.hide_render:continue
        if not (v.get('Platform 2') or any(c.name.startswith(('05 Lift 2','04 Lift 1'))for c in v.users_collection)):continue
        obj=v.evaluated_get(dg);x=obj.data
        base=len(g);T=obj.matrix_world
        g.extend(T@pt.co for pt in x.vertices)
        faces.extend([i+base for i in poly.vertices]for poly in x.polygons)
        names.extend([v.name]*len(x.polygons))
    assert len(faces)>160
    model=BVHTree.FromPolygons(g,faces)
    def hit(x,y):
        pt,n,i,d=model.ray_cast(Vector((pit.X+x,y,2.853)),Vector((0,0,-1)))
        assert pt,(f,x,y)
        return pt.z
    second=[];first=[]
    for x in np.linspace(-6.18,6.18,39):
        x=float(x);a=pit.arc1(x);b=pit.arc2(x);c=pit.cheek(x)
        second.extend(hit(x,b+(a-b)*j/12.)for j in range(1,12))
        # The fixed lower deck remains at the orchestra level.
        first.extend(hit(x,a+(c-a)*j/5.)for j in range(1,5))
    expect=pit.LOW+(pub.lift_height(f) if scene.name.startswith('03')else pit.A-pit.LOW if scene.name.startswith('02')else 0.)
    assert max(abs(z-expect)for z in second)<.002,(min(second),max(second),expect)
    assert max(abs(z-pit.LOW)for z in first)<.002
    return dict(frame=f,second=float(np.median(second)),first=float(np.median(first)),n=len(first)+len(second))
def flight(scene,c,frames):
    bpy.context.window.scene=scene
    eye=[];q=[]
    import motiondata
    t=motiondata.curves(c)
    for f in frames:
        loc=[t['location',j].evaluate(f)for j in range(3)]
        rot=[t['rotation_euler',j].evaluate(f)for j in range(3)]
        eye.append(loc)
        from mathutils import Euler
        q.append(tuple(Euler(rot).to_quaternion()))
    dx=np.abs((np.array(q[1:])*np.array(q[:-1])).sum(axis=1))
    angular=np.rad2deg(np.arccos(dx.clip(-1.,1.)))*2
    speed=np.linalg.norm(np.diff(eye,axis=0),axis=1)*24.
    assert max(angular)<1.,max(angular)
    return dict(frames=len(eye),speed_peak_m_s=float(max(speed)),max_angle_per_frame_deg=float(max(angular)))
def survey(s,c,d):
    names=Counter(o.instance_collection.name.split('Pit • ')[-1]for o in s.objects if o.instance_collection and 'Pit • 'in o.instance_collection.name)
    assert names['concert chair']==17,names
    assert names['Drums']==names['Keys']==names['piano bench']==1,names
    assert len([o for o in s.objects if o.get('seat') in range(2080,2096)])==15
    rd=dict(standalone_sha256=d.get('sha256'),assets=names,layout=pub.seats(s),
            full=[profile(s,1175)],stage_camera=flight(s,c[1815],range(1117,1225)))
    if len(bpy.data.scenes)==3:
        rooms=sorted(bpy.data.scenes,key=lambda v:v.name)
        full,house,lift=rooms
        rd.update(audience=[profile(house,1175)],lift=[profile(lift,f)for f in (1,49,82,112,144,176,208,226,240,288)],
                  transition=flight(lift,lift.camera,range(1,289)))
        a,b,r=rooms
        assert not any(v.instance_collection and 'Pit • 'in v.instance_collection.name for m in (b,r)for v in m.objects)
    bpy.context.window.scene=s;s.frame_set(1)
    file=D/'logs'/('Orchestra_motion.json' if len(bpy.data.scenes)==3 else 'PitStudy.json')
    file.write_text(json.dumps(rd,indent=2,ensure_ascii=False));stamp(('Measured',file.name,rd['assets']))
if __name__=='__main__':
    d=json.loads((D/'logs'/'Orchestra.json').read_text())
    p=E/'Orchestra.blend'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==d['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    survey(s,{o['seat']:o for o in s.objects if 'seat'in o},d)

