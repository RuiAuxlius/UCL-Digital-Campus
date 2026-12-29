"""Test the cut on a few local Blender objects without loading the whole master."""
import bpy,sys
import quoin as site, gordon_cut as cut
from form import D
def run(source):
 p=D.parent/'10_Master_Scenes'/(source+'.blend')
 old=['London ground • aggregate','Main precinct • mortar','North side yards • sidewalk','Campus route • paving','Edge • granite','Roof survey · E0·N0','London · Openings · E0·N0']
 bpy.ops.wm.read_factory_settings(use_empty=True)
 with bpy.data.libraries.load(str(p),link=False)as (a,b):
  assert set(old).issubset(a.objects),set(old)-set(a.objects)
  b.objects=list(old)
 s=bpy.context.scene
 for ob in b.objects:s.collection.objects.link(ob)
 bpy.context.view_layer.update()
 for ob in b.objects:
  me=ob.data
  print(ob.name,me.name,me.users,len(me.polygons),len(me.uv_layers),[q.name for q in me.attributes],tuple(round(v,4)for v in ob.dimensions),flush=True)
  if 'source_osm'in me.attributes:assert not (cut.indices(me)[1]==557825734).any()
 r=cut.integrate(site)
 print('Reviewed',r['datum']['faces_by_z'])
if __name__=='__main__':run(sys.argv[1])
