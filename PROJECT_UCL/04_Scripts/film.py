"""A minute in the court • 24 fps hard-cut virtual negative, all motions in world space."""
import bpy
from mathutils import Vector,Euler
from math import *
import bpy,travel,cameras
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SECTIONS=[(0,'Waterline'),(6,'Gower Street'),(12,'Coffee at the observatory'),(16.5,'Steps'),(20,'Look up'),(26.5,'Acanthus'),(31,'The return'),(35,'Lead and glass'),(39.5,'The Slade'),(43,'Quadrangle'),(48,'An afternoon in twelve seconds'),(60,'End')]
def pose(frame):
    t=(frame-1)/24;idx=max(j for j,(a,_) in enumerate(SECTIONS[:-1]) if t>=a)
    u=(t-SECTIONS[idx][0])/(SECTIONS[idx+1][0]-SECTIONS[idx][0]);u=u*.72+.28*travel.ease(u)
    def dolly(a,b,target,target2,f,sy):
        p=Vector(a).lerp(Vector(b),u);q=Vector(target).lerp(Vector(target2),u)
        return p,(q-p).to_track_quat('-Z','Y').to_euler(),f,sy
    if idx==0:return dolly((-2.8,-41.2,.225),(-.61,-36.49,.76),(0,0,4.0),(0,.3,4.83),22,.057)
    if idx==1:return travel.pose(75+frame-145)
    if idx==2:return dolly((-15.72,-33.9,1.64),(-13.19,-31.1,1.88),(-10.1,-17.11,3.92),(-8.4,-16,3.77),23,.061)
    if idx==3:return travel.pose(820+frame-397)
    if idx==4:return dolly((4.96,-5.15,5.68),(2.16,-3.96,5.83),(.5,.9,9.68),(.66,.1,14.9),21,0)
    if idx==5:return dolly((5.63,-4.69,13.196),(4.13,-4.09,13.78),(3.81,0,13.95),(3.81,0,14.10),58,.014)
    if idx==6:return dolly((.28,3.85,7.4),(-.19,1.89,7.34),(0,-33,9.7),(0,-34,4.42),21,0)
    if idx==7:return dolly((-28,-26,26),(-20,-26,29.8),(0,15.5,24),(0,15.5,23.85),50,.02)
    if idx==8:return dolly((-25.84,-23.04,1.8),(-28.5,-22.56,2.24),(-49,-20.77,5.98),(-49,-20.77,6.41),24,.055)
    if idx==9:return travel.pose(2160+frame-1033)
    return travel.pose(2401+frame-1153)
def install(s):
    name='CAM 28 · After Rain';data=bpy.data.cameras.new('After Rain • 60 s')
    ob=bpy.data.objects.new(name,data);cameras.get(11).users_collection[0].objects.link(ob)
    data.clip_start=.045;data.clip_end=1200;data.sensor_width=36;data.display_size=.55
    for j,(nm,pos,tgt,lens,sh) in enumerate([
      ('Memorial',(-6.38,-14.11,1.51),(-.64,-10.4,1.435),28,.041),
      ('The loggia',(-9.27,2.55,7.09),(2.02,.69,8.2),23,.062),
      ('Malet Street',(238.38,-7.46,1.68),(307.8,-3.62,5.1),33,.085),
      ('Bloomsbury survey',(55,-9,396),(55,-9,0),35,0)],29):
        cd=bpy.data.cameras.new(nm);oc=bpy.data.objects.new('CAM %02d · '%j+nm,cd);ob.users_collection[0].objects.link(oc)
        oc.location=pos;oc.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        cd.lens=lens;cd.clip_start=.045;cd.clip_end=1200;cd.shift_y=sh;cd.display_size=.6
        if j==32:cd.type='ORTHO';cd.ortho_scale=414
    last=None;cuts=[int(t*24)+1 for t,_ in SECTIONS]
    for frame in range(1,1441):
        pos,rot,lens,sy=pose(frame)
        e=Euler(rot,'XYZ')
        if last is not None and frame not in cuts:e.make_compatible(last)
        last=e.copy();ob.location=pos;ob.rotation_euler=e;data.lens=lens;data.shift_y=sy
        for x in ['location','rotation_euler']:ob.keyframe_insert(data_path=x,frame=frame)
        for x in ['lens','shift_y']:data.keyframe_insert(data_path=x,frame=frame)
    ob['EDL']=' / '.join(f'{t:04.1f}s {n}' for t,n in SECTIONS)
    s.frame_set(1)
    (ROOT/'12_Cameras/Film_EDL.tsv').write_text('first_frame\tlast_frame\tseconds\tshot\n'+''.join(f'{cuts[j]}\t{cuts[j+1]-1}\t{t}\t{n}\n' for j,(t,n) in enumerate(SECTIONS[:-1])))
    return ob
if __name__=='__main__':
    import sys
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'10_Master_Scenes'/(sys.argv[1]+'.blend')))
    s=bpy.context.scene;ob=install(s)
    bpy.data.libraries.write(str(ROOT/'12_Cameras/After_Rain.blend'),{ob},fake_user=True,compress=True)
    s.camera=ob;s.frame_end=1440
    s.render.resolution_percentage=100
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'16_QA/Film_Assembly.blend'),compress=True)
