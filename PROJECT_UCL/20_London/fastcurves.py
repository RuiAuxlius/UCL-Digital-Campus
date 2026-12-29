"""Dense animation keys. Populate each Blender 5 slotted action in one bulk write.
Inserts no drivers and leaves every sample editable in the Graph Editor.
"""
import numpy as np
def curves(ob,times,channels,label=None):
 import bpy
 t=np.ascontiguousarray(times,'f4').reshape(-1)
 assert len(t)>1 and (np.diff(t)>0).all()
 data=ob.animation_data_create();assert not data.action,ob.name
 action=bpy.data.actions.new(label or ob.name+' • motion')
 slot=action.slots.new(id_type=ob.id_type,name=ob.name)
 data.action=action;data.action_slot=slot
 st=action.layers.new('Motion').strips.new(type='KEYFRAME')
 bag=st.channelbag(slot,ensure=True)
 # LINEAR is an RNA enum. The numeric value is read once from Blender in this build.
 linear=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
 mode=np.full(len(t),linear,'i4')
 xy=np.empty((len(t),2),'f4');xy[:,0]=t
 curves=[]
 for path,values in channels.items():
  if isinstance(path,tuple):prop,ids=path[0],[path[1]]
  else:
   prop=path;y=np.asarray(values)
   ids=list(range(y.shape[1])) if y.ndim==2 else [0]
  y=np.asarray(values,dtype='f4').reshape(len(t),len(ids))
  assert np.all(np.isfinite(y)),path
  for axis,idx in enumerate(ids):
   c=bag.fcurves.new(prop,index=int(idx))
   a=c.keyframe_points
   a.add(len(t))
   xy[:,1]=y[:,axis]
   a.foreach_set('co',xy.ravel())
   try:a.foreach_set('interpolation',mode)
   except (TypeError,RuntimeError,ValueError):
    for k in a:k.interpolation='LINEAR'
   c.update()
   curves.append(c)
 return curves
def test():
 import bpy,time
 s=bpy.context.scene;o=bpy.data.objects.new('UCL test',bpy.data.cameras.new('Metric test'));s.collection.objects.link(o)
 t=np.arange(1,7778,3);ang=.3454*t
 c=curves(o,t,{'location':np.column_stack([t,2*t,np.cos(t)]),('rotation_euler',2):ang})
 r=curves(o.data,t,{'lens':23+.004*t,'dof.focus_distance':2+.002*t})
 for i in [1,2,7,432,778,2693,7774]:
  s.frame_set(i);assert abs(o.location.x-i)<.01 and abs(o.rotation_euler.z-.3454*i)<.001 and abs(o.data.lens-(23+.004*i))<.0001 and abs(o.data.dof.focus_distance-(2+.002*i))<.0001
 print('Editable curves',len(c+r),len(t),c[0].keyframe_points[0].interpolation)
if __name__=='__main__':test()

