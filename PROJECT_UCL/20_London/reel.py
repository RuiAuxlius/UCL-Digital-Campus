"""After the Shower • camera negative. 24 fps, 36 mm gate, 1920 x 816.
All camera, focus, aperture and field shifts are editable slotted actions.
Global shot handles ensure that motion blur never includes a previous cut.
"""
import math,sys,json
from math import sin,cos,pi,dist,sqrt
from pathlib import Path
import numpy as np
from fastcurves import curves
BASE=1800;F=24;BAR=72
def setup(i,title,beats,sky,r,g,ev=0.,spp=6,inside=False):
 return dict(id=i,camera=BASE+i,title=title,beats=beats,sky=sky,radius=r,guard=g,ev=ev,spp=spp,inside=inside)
EDL=[
 setup(1,'11 February',6,'rain',118,13,.15,8),
 setup(2,'Passing bells',4,'rain',125,14,1.16,6),
 setup(3,'The open gate',6,'rain',124,15,.04,5),
 setup(4,'Ten axes',6,'rain',123,14,-.03,6),
 setup(5,'A tree remembers',4,'rain',94,13,.572,6),
 setup(6,'A moment between lectures',4,'rain',93,14,.665,6),
 setup(7,'The return stair',4,'rain',86,14,.071,5),
 setup(8,'Acanthus',4,'rain',52,11,.087,6),
 setup(9,'Flag over the lantern',6,'rain',136,18,-.23,6),
 setup(10,'The oculus',4,'autumn',26,8,.0,9,True),
 setup(11,'The reading room',5,'autumn',52,9,.0,9,True),
 setup(12,'The bright stairs',3,'autumn',67,12,-.17,9,True),
 setup(13,'The Huntley',3,'autumn',32,10,.0,9,True),
 setup(14,'Gordon Street',3,'blue',64,13,.0,7),
 setup(15,'In the stalls',6,'blue',43,12,.117,10,True),
 setup(16,'Leaving Waterhouse',4,'blue',124,19,.24,7),
 setup(17,'Over Bloomsbury',8,'blue',515,37,.29,6)]
first=1
for shot in EDL:
 shot['first']=first;first+=shot['beats']*18;shot['last']=first-1
assert first==1441
def mix(a,b,t):return (1-t)*a+t*b
def interp(a,b,t):return np.asarray(a)*(1.-t)+np.asarray(b)*t
def ramp(a,b,u):
 u=min(1,max(0,(u-a)/(b-a)))
 return u*u*(3-2*u)
def lens(i,v):
 # A short lead in/out for cuts. All movement takes place in world space.
 u=.591*v+.409*(.5-.5*cos(pi*v));w=sin(pi*u)
 def L(a,b):return interp(a,b,u)
 sy=0;f=None;stop=5.6;roll=0.
 if i==1:
  # Ease away from the drop a little before the first chord change.
  # The first impact is held on screen for the first 18 frames.
  a=.04*v+.96*ramp(.217,1.053,v)
  p=interp((.424,-20.619,.118),(.011,-20.335,.618),a)+[.013*w,-.016*w,-.022*w]
  q=interp((.332,-21.132,.012),(-.011,-21.296,.011),a)
  f=dist(p,interp((.352,-21.121,.012),(.005,-21.244,.01),ramp(.213,.663,v)))
  stop=5.29+1.78*a;mm=mix(47.128,32.1,a)
 if i==2:
  # South Front Lodge. The dial faces across the passage toward the north.
  p=L((-1.611,-66.842,2.411),(-.52,-65.645,2.691));q=L((3.776,-61.612,4.814),(3.983,-61.749,4.966))
  mm=44.68;sy=.019;stop=3.32;f=dist(p,(4.282,-62.321,5.162))
 if i==3:
  p=L((-.368,-67.274,1.571),(-.426,-61.764,1.666));q=L((-.218,-28.323,3.67),(.045,-15.122,5.149))
  sy=.101+.016*u;mm=18.612;stop=9.5;f=5.+23*u
 if i==4:
  p=L((-.083,-53.692,1.061),(.064,-47.371,2.311));q=L((.011,.509,2.376),(0.,.503,4.114));mm=22.84
  sy=.103+u*.001;stop=8.147;f=39
 if i==5:
  # Start on the dedication beside the Catalpa and lift towards the order.
  p=L((26.323,-20.322,1.383),(25.98,-21.566,1.649));q=L((17.75,-16.471,1.103),(17.77,-15.986,2.068))
  sy=-.065+.11*ramp(.065,.944,v);mm=18.681;stop=5.16;f=3.026+11.7*ramp(.099,.826,v)
 if i==6:
  p=L((6.127,-26.648,1.032),(6.487,-25.721,1.275));q=L((9.587,-26.614,1.024),(9.669,-26.647,1.057));mm=37.63;stop=3.62
  f=mix(3.014,3.862,ramp(.093,.843,v))
 if i==7:
  p=L((-13.176,-18.044,1.412),(-9.062,-16.891,1.532));q=L((-6.038,-5.853,3.12),(-4.003,-3.91,4.927));mm=26.651;sy=.003;stop=5.619
 if i==8:
  p=L((5.643,-4.192,12.836),(4.396,-4.354,13.819));q=L((3.843,-.123,13.793),(3.706,-.034,14.213));mm=58.1;stop=5.25;f=dist(p,q)-.408
 if i==9:
  p=L((-17.24,-24.157,13.276),(-11.314,-23.055,18.081));q=L((-1.144,6.392,22.645),(-.973,9.732,24.354));mm=44.05;sy=.0254;stop=7.1;f=31.84
 if i==10:
  p=L((-1.668,12.364,7.86),(-.931,13.349,9.283));q=L((.147,15.734,15.81),(.051,15.667,17.948));mm=13.383
  roll=.28*(u-.5);stop=7.1
 if i==11:
  p=L((-.137,33.823,8.804),(.055,37.061,9.634));q=L((.015,51.171,10.537),(.021,51.67,11.186));mm=18.536;stop=5.35;f=10.268+5.83*u
 if i==12:
  p=L((36.596,63.191,4.637),(35.141,63.381,5.207));q=L((35.211,74.915,1.721),(35.332,74.725,2.914));mm=18.951
 if i==13:
  p=L((-99.5347,-45.367,5.038),(-99.144,-45.2551,5.098));q=L((-98.7168,-42.3375,4.983),(-98.6634,-42.3783,4.955));mm=14.12;stop=3.45
 if i==14:
  # Pass close to the kerb. The street lamp clears the last letter at both ends.
  p=L((17.723,98.113,1.847),(16.021,98.01,2.361));q=L((12.131,91.881,5.1),(12.015,91.811,4.531));mm=mix(17.377,17.645,u);sy=mix(.018,.064,u);stop=4.108;f=dist(p,(11.412,93.627,4.656))
 if i==15:
  # Read the new pit from the top, then track down into the light on stage.
  p=L((-1.831,66.146,9.622),(-2.004,68.486,5.452))+[.175*w,-.437*w,.12*w]
  q=L((-2.034,72.823,2.763),(-2.067,76.611,4.287))
  mm=mix(17.879,31.031,u);sy=.0184*(1.-u);stop=mix(7.1,4.41,u)
 if i==16:
  p=L((1.865,-65.949,1.682),(-.781,-66.276,2.319));q=L((-.614,-99.125,6.318),(-.316,-99.164,8.817));mm=13.544;sy=mix(.057,.035,u);stop=6.23
 if i==17:
  p=L((-13.461,-49.533,20.041),(-35.777,-86.126,58.446))+[.831*w,-2.904*w,-1.543*w]
  q=L((-.64,6.143,14.997),(-.971,8.428,11.22));mm=mix(31.04,33.976,u);stop=9.
 return p,q,mm,sy,f or dist(p,q),stop,roll
def channel(shot,centre=None):
 from mathutils import Vector
 i=shot['id'];start=shot['first'];end=shot['last']
 t=np.arange(start-1,end+2);out=[]
 for tt in t:
  v=(tt-start)/(end-start)
  p,q,mm,sy,f,stop,roll=lens(i,v)
  if i==1 and centre is not None:
   # The water stays local to the slate, even in a revised survey frame.
   offset=np.array((centre[0],centre[1]+21.40,0.))
   p=p+offset;q=q+offset
  r=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();r.rotate_axis('Z',roll)
  if out:r.make_compatible(prev)
  prev=r.copy();out.append((*p,*r,mm,sy,f,stop))
 return t,np.array(out)
def install(s,cam,report):
 import bpy
 col=bpy.data.collections.new('14 Film • After the Shower');s.collection.children.link(col)
 def put(i,title,t,q):
  m=cam(i,title,q[0,:3],(0,0,0),q[0,6],col);m['frames']=int(t[-1]-t[0]-1)
  d=m.data;d.clip_start=.014;d.clip_end=3600;d.dof.use_dof=True;d.dof.aperture_blades=11
  curves(m,t,dict(location=q[:,:3],rotation_euler=q[:,3:6]))
  curves(d,t,{'lens':q[:,6],'shift_y':q[:,7],'dof.focus_distance':q[:,8],'dof.aperture_fstop':q[:,9]})
  return m
 parts=[]
 for sh in EDL:
  t,q=channel(sh,s.get('Medallion • m'));parts.append(q[1:-1])
  c=put(sh['camera'],sh['title'],t,q);c['ev']=sh['ev']
  c['first']=sh['first'];c['last']=sh['last'];c['Sky']=sh['sky']
 m=put(1799,'After the Shower • full cut',np.arange(1,1441),np.vstack(parts));m['frames']=1440
 report['feature']=EDL
 for sh in EDL:
  s.timeline_markers.new('%02d  %s  •  %s'%(sh['id'],sh['title'],sh['sky']),frame=sh['first'])
 s['After the Shower']='CAM 1799 is the complete edit. CAM 1801–1817 have separate focus pulls, shutter handles and sky notes. Read 04 • Film.txt'
 b=bpy.data.texts.new('04 • Film.txt');b.write('AFTER THE SHOWER    /    24 fps  •  1920 x 816  •  80 bpm\n\nFor the finished cut with the original score see 20_London/video. To render the separate shots leave CAMERA on the individual number, set the preset and frame range below. A global shutter between cuts will mix two photographs. Use the individual negative for motion blur.\n\n')
 b.write('\n'.join('%4d   %4d–%4d     +%5.2f EV   %-10s  %s'%(sh['camera'],sh['first'],sh['last'],sh['ev'],sh['sky'],sh['title']) for sh in EDL))
 if 'name'in report and '00 • UCL Studio.py'in bpy.data.texts:
  text=bpy.data.texts['00 • UCL Studio.py']
  source=text.as_string()
  anchor='if DAY_SEQUENCE:animate_day(scene,CAMERA)'
  if anchor in source:
   source=source.replace(anchor,"scene.frame_start=1\nif scene.camera.get('first'):\n    scene.frame_end=scene.camera['last']\n    scene.frame_start=scene.camera['first']\n    scene.frame_set(scene.frame_start)\n    scene.view_settings.exposure+=scene.camera.get('ev',0.)\n    scene.render.resolution_x=1920\n    scene.render.resolution_y=816\n"+anchor)
   source=source.replace('    scene.render.resolution_x=1920\n    scene.render.resolution_y=816\n','')
   source=source.replace('TRAFFIC = True','TRAFFIC = True\nUSE_SHOT_LIGHT = True   # On 1801–1817 use the light from the film. False keeps SETTING.')
   source=source.replace('scene=bpy.context.scene\napply(scene,SETTING)',"scene=bpy.context.scene\nif USE_SHOT_LIGHT and 1801<=CAMERA<=1817:\n    SETTING=next(o for o in scene.objects if o.name.startswith('CAM %02d ·'%CAMERA))['Sky']\napply(scene,SETTING)")
   source+="\nif CAMERA==1799 or 1801<=CAMERA<=1817:\n    scene.render.resolution_y=round(width*17/40)\n"
   compile(source,'Studio.py','exec')
   text.clear();text.write(source)
   (Path(__file__).resolve().parent/'11_Lighting/London_Studio.py').write_text(source)
def refresh(s):
 import bpy
 existing=[o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('CAM ')and 1799<=int(o.name.split()[1])<=1817]
 if existing:bpy.data.batch_remove(ids=existing)
 def make(i,title,p,q,mm,col):
  d=bpy.data.cameras.new('F%02d · '%i+title);d.lens=mm;d.sensor_width=36.
  ob=bpy.data.objects.new('CAM %02d · '%i+title,d);col.objects.link(ob);return ob
 install(s,make,{})
if __name__=='__main__':
 for s in EDL:print(s['id'],s['title'],s['first'],s['last'],(s['first']-1)/F)

