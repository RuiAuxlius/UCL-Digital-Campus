"""Camera registry. 36mm gates, principal point shift for corrected verticals."""
from math import *
import bpy
from mathutils import Vector
CAMS=[
 ('Gower Street',(-.4,-80.8,1.7),(0,0,2.7),25,.112),
 ('The Portico',(0,-47,1.66),(0,3,3.2),29,.131),
 ('Crossing the Square',(-4.3,-32,1.69),(1.9,2,5),23,.143),
 ('Under the Abacus',(3.55,-3.9,5.55),(1.15,.6,13.08),20,0),
 ('West from the Steps',(0,-1.8,6.68),(-.45,-60,6.6),23,.02),
 ('Acanthus',(5.39,-4.45,13.49),(3.8,0,14.03),60,.01),
 ('Rain on Yorkstone',(-1.72,-35.25,.206),(0,-.1,3.5),18,.049),
 ('Ginkgo Walk',(-27.35,-18.95,1.62),(.4,-.3,6.4),21,.081),
 ('Blue Hour',(5.3,-39.7,1.66),(-1.6,1,5.5),24,.113),
 ('Bloomsbury',(-71,-118,100),(0,-18,1),39,0),
 ('Personal Campus Walk',(-6,-68,1.67),(0,-62,1.7),24,.04),
 ('Night at UCL',(1,-48,1.78),(0,0,5.6),29,.109),
 ('Quadrangle Survey',(0,-23,160),(0,-23,0),32,0),
 ('North Observatory',(-15.3,-32.5,1.56),(-11.25,-18.14,3.53),22,.048),
 ('Cloister Return',(30,-12.82,1.67),(10.71,.4,6.13),24,.086),
 ('Slade School',(-23,-23,1.65),(-49,-20.77,6.44),26,.053),
 ('Lantern Study',(-26,-24,28),(0,15.5,24.15),57,.02),
 ('The South Range',(29.26,-25.94,1.69),(51.1,-21.8,5.43),21,.051),
 ('Wilkins Terrace',(-27,43.2,2.52),(-10.8,26,6.1),22,.044),
 ('Campus from Gordon Square',(89,92,91),(5,12,3),32,0),
 ('South Gate to Malet Place',(78.18,-68,1.68),(78,-36,3),23,.048),
 ('The ten axes',(0,-36.3,3.5),(0,0,11.56),37,.061),
 ('Bicentennial lime',(31.36,-19.35,1.26),(2.66,-3.51,4.5),23,.058),
 ('The Observatory café',(6.8,-22.47,1.22),(16.52,-21.96,1.86),44,.036),
 ('The Engineering gate',(238.17,-7.76,1.65),(219.7,-11.7,5),22,.079),
 ('Malet Place',(171.06,-6.05,1.63),(183.47,-11.3,4.9),21,.068),
 ('Torrington Place',(248.48,-18.24,1.74),(232.3,-12.2,6.2),23,.092)]
def make():
    col=bpy.data.collections.new('12 Cameras • Architectural plates');bpy.context.scene.collection.children.link(col)
    for i,(name,pos,t,lens,shift) in enumerate(CAMS,1):
        data=bpy.data.cameras.new(name);ob=bpy.data.objects.new('CAM %02d · '%i+name,data);col.objects.link(ob)
        data.lens=lens;data.sensor_width=36;data.clip_start=.045;data.clip_end=1000;data.shift_y=shift;data.display_size=.65
        ob.location=pos;ob.rotation_euler=(Vector(t)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        if i==13:data.type='ORTHO';data.ortho_scale=174
    bpy.context.scene.camera=get(2)
def get(i):return next(o for o in bpy.data.objects if o.name.startswith('CAM %02d ·'%i))
