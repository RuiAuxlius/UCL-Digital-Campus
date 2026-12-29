import bpy,sys,os
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('tests/'+sys.argv[1]+'.blend'),load_ui=False)
for o in bpy.context.scene.objects:
 x,y,z=o.location
 if o.instance_type=='COLLECTION' and ('plane' in o.name.lower() or 'tilia' in o.name.lower()) and -195<x<345 and -112<y<-30:
  print(o.name,'%.2f %.2f %.2f'%(x,y,o.scale.z))
for k in bpy.data.collections:
 if 'plane' in k.name.lower() or 'tilia' in k.name.lower():print('LIB',k.name,sum(len(o.data.polygons) for o in k.objects if o.type=='MESH'))
