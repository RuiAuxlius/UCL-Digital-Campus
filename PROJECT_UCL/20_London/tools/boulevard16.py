"""Transfer the 2026 street garden from the large campus into an optical study.
The Gordon House and Ingold elevations, kerbs, painted ground and figures
come from the earlier calibrated volume. Never reload or duplicate those.
"""
from pathlib import Path
import json,sys,bpy,math,numpy as np
from return16 import D,L,H,M,wait_for_view,digest,data,snapshot,box
from collections import Counter
from mathutils import Vector
NAME='Gordon Street   /   The street garden'
BOOK=H/'Parterre.json';OBJ=D/'tmp/sets/Parterre16.blend'
def build():
 wait_for_view()
 key='50 Gordon Street'
 sig=data(L/'UCL_016.json')['sha256'];assert digest(M)==sig
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 with bpy.data.libraries.load(str(M),link=False)as(a,b):
  assert key in a.collections
  b.collections=[key]
 root=b.collections[0];assert root
 s=bpy.context.scene
 s.collection.children.link(root)
 s.view_layers[0].update()
 coll=bpy.data.collections.new(NAME);coll['Source']=sig
 print('Gordon',len(root.all_objects),snapshot(),flush=True)
 groups={}
 for c in root.children_recursive:
  if not c.objects:continue
  print('Layer',c.name,len(c.objects),flush=True)
  if not any(v in c.name for v in ('Planted wedges','Orange tables','Fittings and flags')):continue
  group=bpy.data.collections.new('Outside   /   '+c.name);coll.children.link(group)
  labels=Counter()
  for o in c.objects:
   if o.hide_render or o.type not in ('MESH','EMPTY','CURVE','FONT'):continue
   labels[o.name.split(' • ')[0]]+=1
   group.objects.link(o)
   if o.parent and o.parent.name not in group.objects:group.objects.link(o.parent)
  groups[group.name]=dict(labels)
  print(group.name,labels,flush=True)
 assert len(groups)==3
 if '--list'in sys.argv:return
 assert all(p.source!='FILE'or p.packed_file for p in bpy.data.images)
 bpy.data.libraries.write(str(OBJ),{coll},path_remap='NONE',compress=True)
 rec=dict(source=sig,objects=len(coll.all_objects),layers=groups,bytes=OBJ.stat().st_size,sha=digest(OBJ),module=digest(Path(__file__)))
 BOOK.write_text(json.dumps(rec,ensure_ascii=False,indent=1)+'\n')
 print('Garden',rec['sha'],rec['objects'],rec['bytes'])
def add(scenes):
 doc=data(BOOK)
 assert digest(OBJ)==doc['sha']and digest(Path(__file__))==doc['module']
 assert doc['source']==data(L/'UCL_016.json')['sha256']
 with bpy.data.libraries.load(str(OBJ),link=False)as(a,b):b.collections=[NAME]
 c=b.collections[0]
 assert len(c.all_objects)==doc['objects']
 for s in scenes:
  s.collection.children.link(c);s['Gordon Street garden']=digest(BOOK);s['Street year']=2026
 for s in scenes:s.view_layers[0].update()
 print('Added',len(c.all_objects),flush=True)
 return c
if __name__=='__main__':build()
