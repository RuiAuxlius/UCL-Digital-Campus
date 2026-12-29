"""In-memory test of the furniture/architecture graph without loading the master."""
from workshop import *
from coatings import surface
def run(mod):
 if not hasattr(mod,'MATERIALS'):raise ValueError(mod)
 o,meta=make_layer(mod)
 cams,labels=angles(mod,True)
 assert all(surface(m) and bpy.data.materials.get(m)for m in meta['finishes'])
 assert len(meta['installed_cameras'] if 'installed_cameras'in meta else labels)==len(cams)
 print(mod.name,meta['polygons'],'polygons',len(meta['finishes']),'finishes',len(labels),'views',meta['lights'],'lights',len(meta['degenerates']),'degenerate',flush=True)
if __name__=='__main__':
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for arg in sys.argv[1:]:
  mod=importlib.import_module(arg.split(':')[0])
  if ':' in arg:mod.build=getattr(mod,arg.split(':')[1])
  run(mod)
