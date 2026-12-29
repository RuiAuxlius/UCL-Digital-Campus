"""Shared South Gate poses in Blender. Same pivot and easing in gate15.hpp."""
import math
def leaves(scene,required=True):
 pairs={}
 for name,sign in [('North',1),('South',-1)]:
  key='SG15 '+name+' hinge'
  leaf=scene.objects.get(key)
  if not required and not leaf:continue
  assert leaf is not None and leaf.instance_collection,key
  assert abs(leaf.location[0]+sign*.708)<.002 and abs(leaf.location[1]-.445)<.002
  pairs[sign]=leaf
 return pairs
def opening(seconds):return min(1.,max(0.,(seconds-6.014)*.56818))
def angle(sign,t):
 a=min(1.,max(0.,(t if sign>0 else t-.054)/.946))
 return sign*math.pi/2.*a**3*(10.+a*(6.*a-15.))
def set_phase(s,t):
 assert 0.<=t<=1.
 for sign,ob in leaves(s).items():ob.rotation_euler[2]=angle(sign,t)
def keyframes(s,clock=0.):
 start=max(2,143-int(clock*24))
 for sign,ob in leaves(s).items():
  ob.rotation_mode='XYZ'
  for f in [1,*range(start,start+51)]:
   ob.rotation_euler[2]=angle(sign,opening(clock+(f-1)/24.))
   assert ob.keyframe_insert(data_path='rotation_euler',index=2,frame=f,group='Turn on hinge')
  action=ob.animation_data.action
  for curve in action.layers[0].strips[0].channelbags[0].fcurves:
   for k in curve.keyframe_points:k.interpolation='LINEAR'
 s.frame_set(1)
def check(s,clock=0.):
 peak=[]
 for sign,ob in leaves(s).items():
  a=ob.animation_data.action
  curve,=list(a.layers[0].strips[0].channelbags[0].fcurves)
  assert curve.data_path=='rotation_euler'and curve.array_index==2
  for f in range(1,206):
   peak.append(abs(curve.evaluate(f)-angle(sign,opening(clock+(f-1)/24.))))
 assert max(peak)<.00001
 return max(peak)
# Torrington Place. The local rotations differ by the skew of two actual
# hinge origins. Store the open pose only once, before creating cut animation.
def iron(s):
 out={}
 for ob in s.objects:
  c=ob.instance_collection
  if not c or 'Torrington   •   one iron leaf'not in c.name:continue
  p=ob.matrix_world.translation
  side=-1 if p.y<-7. else 1
  assert abs(p.x-(236.829793 if side<0 else 236.322991))<.003 and side not in out
  if 'Iron rest'not in ob:
   ob['Iron rest']=float(ob.rotation_euler[2])
   ob['Iron direction']=side
  out[side]=ob
 assert set(out)=={-1,1},out
 return out
def iron_phase(seconds):return max(0.,min(1.,1.-(seconds-92.32)/2.16))
def swing(sign,t):
 a=min(1.,max(0.,(t if sign<0 else t-.054)/.946))
 return sign*(math.pi/2.+.025)*(1.-a**3*(10.+a*(6.*a-15.)))
def set_iron_phase(s,t):
 assert 0.<=t<=1.
 for sign,ob in iron(s).items():
  ob.rotation_euler[2]=ob['Iron rest']+swing(sign,t)
def iron_keys(s,offset=0):
 for sign,ob in iron(s).items():
  for f in [1,*range(2213-offset,2273-offset)]:
   ob.rotation_euler[2]=ob['Iron rest']+swing(sign,iron_phase((f+offset-1)/24.))
   assert ob.keyframe_insert(data_path='rotation_euler',index=2,frame=f,group='Ironwork')
  action=ob.animation_data.action
  for curve in action.layers[0].strips[0].channelbags[0].fcurves:
   for k in curve.keyframe_points:k.interpolation='LINEAR'
 s.frame_set(1)
def iron_check(s,offset=0):
 peak=[]
 for sign,ob in iron(s).items():
  a=ob.animation_data.action
  curve,=list(a.layers[0].strips[0].channelbags[0].fcurves)
  assert curve.data_path=='rotation_euler' and curve.array_index==2
  for f in [1,92,*range(2204-offset,2305-offset)]:
   peak.append(abs(curve.evaluate(f)-ob['Iron rest']-swing(sign,iron_phase((f+offset-1)/24.))))
 assert max(peak)<.00001,max(peak)
 return max(peak)
