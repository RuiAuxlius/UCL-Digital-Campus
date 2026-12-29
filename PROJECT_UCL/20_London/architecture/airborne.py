"""Three continuous cameras over Bloomsbury. XYZ in campus metres.
All paths, lens pulls and orientation keys are editable. There are no drivers.
"""
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from fastcurves import curves
from math import *
FPS=24
# seconds, xyz, point of interest, lens in mm, vertical lens shift.
BEATS={
 1980:('The orbit • roofs of Bloomsbury',[
 (0,-72.,-77.,49., 1.,-1.,12.4,37.,.016),
 (7,-38.,-61.,37., .1,2.,13.6,37.,.015),
 (13,-8.2,-46.1,32.4, 0,4.2,14.9,34.6,.01),
 (18,19.3,-39.4,34.5, .25,7.83,15.81,32.7,.007),
 (24,55.,-27.018,44.7, 1.9,12.913,14.826,31.4,.003),
 (30,85.933,3.06,59.13, 7.135,20.39,13.96,30.87,.0),
 (37,98.33,58.42,79.51, 10.645,30.932,11.83,30.,-.008),
 (43,80.17,109.815,108.414, 14.664,38.383,10.148,29.32,-.014),
 (50,22.62,164.118,147.46, 17.84,38.325,9.278,27.3,-.014),
 (56,-57.5,192.722,184.52, 21.81,35.62,8.617,25.98,-.011),
 (60,-120.71,194.388,203.971, 27.313,35.12,8.11,25.6,-.009)]),
 1981:('The changing light • a London day',[
 (0,-37.8,-65.3,39.7, -.69,-3.453,11.36,37.,-.013),
 (13,-22.1,-61.2,33.817, -.21,-4.863,10.12,34.702,-.015),
 (24,.467,-58.8,31.51, .16,-5.497,9.76,33.811,-.017),
 (36,24.8,-57.8,33.5, .36,-5.17,10.45,35.17,-.014),
 (48,45.3,-56.31,39.2, .617,-4.37,11.64,37.1,-.011)]),
 1982:('From Bedford Way • through the college',[
 (0,405.0,253.1,138.86, 291.,111.31,9.6,35.85,.003),
 (10,371.1,182.21,103.4, 273.6,76.3,9.6,35.36,.005),
 (20,301.2,114.91,81.62, 197.9,33.3,10.611,33.88,.004),
 (30,226.31,65.211,67.66, 146.77,2.431,12.918,34.,.001),
 (38,167.4,46.661,62.43, 95.213,8.73,12.401,35.47,.001),
 (46,110.788,52.581,58.226, 44.303,20.71,14.181,35.78,.003),
 (54,49.73,70.018,55.336, .005,21.641,16.013,33.67,.008),
 (62,-10.15,101.981,63.224, -24.78,36.433,12.617,31.78,.0),
 (72,-98.37,111.455,78.422, -49.793,48.813,10.338,31.943,-.005),
 (80,-164.024,75.104,95.882, -55.1,18.691,9.528,32.73,-.007),
 (90,-211.345,-8.221,119.463, -43.115,-34.116,7.611,36.763,-.008)])
}
DAY=(250,4.08,19.97)
def path(number):
 name,knots=BEATS[number]
 t=np.array(knots,'d')
 n=round(t[-1,0]*FPS);frames=np.arange(1,n+1);q=np.linspace(0.,1.,n)
 # Ease out to an almost stationary final frame without overshooting a knot.
 u=q-.335*np.sin(2*pi*q)/(2*pi)
 a=CubicSpline(t[:,0],t[:,1:],bc_type='natural')(t[-1,0]*u)
 xyz=a[:,:3];target=a[:,3:6];d=target-xyz
 distance=np.linalg.norm(d,axis=1);nrm=d/distance[:,None]
 yaw=np.unwrap(np.arctan2(-nrm[:,0],nrm[:,1]))
 pitch=np.arctan2(np.linalg.norm(nrm[:,:2],axis=1),-nrm[:,2])
 euler=np.column_stack([pitch,np.zeros_like(pitch),yaw])
 return frames,xyz,euler,a[:,6],a[:,7],distance,target
def stats(number,take):
 frames,xyz,euler,lens,sy,d,target=take
 speed=np.linalg.norm(np.diff(xyz,axis=0),axis=1)*FPS
 aim=(target-xyz)/d[:,None]
 turn=2*np.arcsin(np.linalg.norm(np.diff(aim,axis=0),axis=1)*.5)*180/pi
 delta=np.linalg.norm(np.diff(xyz,axis=0,n=2),axis=1)*FPS**2
 assert np.isfinite(xyz).all()and np.min(xyz[:,2])>29. and turn.max()<.5 and d.min()>30
 return dict(id=number,name=BEATS[number][0],frames=len(frames),length=round(speed.sum()/FPS,3),peak_turn_deg_per_frame=round(turn.max(),5),
  peak_speed_m_s=round(speed.max(),4),peak_accel_m_s2=round(delta.max(),3),altitude_m=[round(xyz[:,2].min(),3),round(xyz[:,2].max(),3)],
  focal_length_mm=[round(lens.min(),3),round(lens.max(),3)])
def build():pass
def animate(s,cam,report):
 import bpy
 col=bpy.data.collections.new('16 Aerial • Bloomsbury')
 s.collection.children.link(col)
 report['flights']=[]
 for k in BEATS:
  take=path(k)
  frames,xyz,euler,mm,sy,d,target=take
  info=stats(k,take);report['flights'].append(info)
  ob=cam(k,info['name'],xyz[0],target[0],mm[0],col)
  ob['frames']=len(frames);ob['Aerial length']=float(info['length'])
  ob.data.clip_start=.124;ob.data.clip_end=4700
  curves(ob,frames,dict(location=xyz,rotation_euler=euler))
  curves(ob.data,frames,{'lens':mm,'shift_y':sy,'dof.focus_distance':d})
  if k==1981:ob['Daylight • ordinal and UTC']=DAY
 b=bpy.data.texts.new('05 • Aerial.txt')
 b.write('BLOOMSBURY    /    THREE AERIAL STUDIES     •     24 fps\n\n')
 for rec in report['flights']:b.write('%d     %04d frames      %s\n'%(rec['id'],rec['frames'],rec['name']))
 b.write('\nThese are virtual, editable paths, in metres. They do not represent drone operations.\n'
  'Use CAMERA, SETTING and QUALITY in 00 • UCL Studio.py.\n'
  'Camera 1981 changes the light over 48 seconds if DAY_SEQUENCE is True.\n'
  'To keep your favourite hour, use a preset with DAY_SEQUENCE False in a fresh copy.\n')
if __name__=='__main__':
 for k in BEATS:print(stats(k,path(k)))

# BEGIN EMBEDDED SKY
def air_day(scene):
    """Single-day animation, 7 September. Times are UTC. Only lighting is keyed."""
    import math
    sun=bpy.data.objects['Solar key']
    nodes=scene.world.node_tree.nodes
    day,a,b=scene.camera['Daylight • ordinal and UTC']
    start,end=scene.frame_start,scene.frame_end
    if start!=1 or end!=1152:raise ValueError('Activate aerial CAM 1981 before keying the sky')
    # Use a fixed dry-season leaf state. A common sky avoids image switches.
    apply(scene,'summer')
    london_light(scene,'summer')
    nodes['Radiance'].image=bpy.data.images['kloofendal_overcast_puresky_hdri.hdr']
    rooms=[]
    for m in bpy.data.materials:
        if not m.node_tree:continue
        for label,power in [('Evening room',1.12),('Evening lamp',4.74),('Practical intensity',2.61),('Gordon Street • dusk',m.get('Gordon Street',1.))]:
            n=m.node_tree.nodes.get(label)
            if n and n.type=='VALUE':rooms.append((n.outputs[0],power))
    lamps=[l for l in bpy.data.lights if l.name.startswith(('Quad | lantern','Gordon |')) and l.get('interior_watts') is not None]
    def k(obj,prop,f):obj.keyframe_insert(data_path=prop,frame=f,group='London in September')
    def fade(v,lo,hi):
        w=max(0.,min(1.,(v-lo)/(hi-lo)))
        return w*w*(3.-2.*w)
    last=None
    for frame in [*range(start,end,8),end]:
        hr=a+(b-a)*(frame-start)/(end-start)
        v=solar(day,hr)
        degrees=math.degrees(math.asin(max(-1.,min(1.,v.z))))
        twilight=fade(degrees,-7.,10.)
        daylight=fade(degrees,-.3,12.)
        cool=fade(degrees,1.,28.)
        lamp=1.-fade(degrees,-3.5,7.1)
        r=(-v).to_track_quat('-Z','Y').to_euler()
        if last is not None:r.make_compatible(last)
        last=r.copy()
        sun.rotation_euler=r
        sun.data.energy=(1.165+5.26*math.sqrt(max(.0,v.z)))*daylight if v.z>0 else 0.
        sun.data.angle=.0194
        sun.data.color=(1.,.587+.382*cool,.305+.566*cool)
        k(sun,'rotation_euler',frame)
        for prop in ['energy','angle','color']:k(sun.data,prop,frame)
        for o in lamps:
            o.energy=o['interior_watts']*(.013+.987*lamp)
            k(o,'energy',frame)
        for n,p in rooms:
            n.default_value=p*(.013+.987*lamp)
            k(n,'default_value',frame)
        scene.view_settings.exposure=.033+.717*(1.-twilight)
        k(scene.view_settings,'exposure',frame)
        for node,index,val in (
            ('Background',1,.063+.908*twilight),
            ('Skylight',2,(.238+.461*twilight,.353+.489*twilight,.682+.459*twilight,1.))):
            o=nodes[node].inputs[index]
            o.default_value=val
            k(o,'default_value',frame)
    scene['Weather']='7 September • 04.08–19.97 UTC'
    scene.frame_set(1)
# END EMBEDDED SKY
