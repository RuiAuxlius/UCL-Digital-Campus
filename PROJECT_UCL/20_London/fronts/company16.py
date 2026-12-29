"""Additional study poses on the stepped oak benches and lower booths.

The front edge, not the geometric centre of a seat, is the datum for these
armatures. Each subject reuses an existing packed skin, its rest pose and an
editable action. No new texture dependencies. One world-space list also feeds
the native render, cinema, clearance and crowd tools.
"""
from math import pi
# Original armature, x, y, h, heading, clothing multiplier. Front edge
# projections on the coloured upholstery align the occupied tables.
POSITIONS=[
 ( 8,32.153,72.8523,1.05907,-.049,(.638,.873,1.083)),
 (10,33.394,71.5652,1.5649, .057,(1.034,.931,.714)),
 ( 9,32.127,68.9991,2.07073,-.041,(.592,.753,.903)),
 (12,33.356,66.4246,3.0824, .037,(1.072,.702,.704)),
 (11,40.231,74.0031,.5395,   .029,(.673,.886,1.12)),
 (18,39.812,77.9040,.555,   -.031,(.749,.813,1.104)),
 (19,40.506,83.5695,.555,pi+.028,(.786,1.038,.694))]
def placements(m):
 out=[]
 for idx,x,y,z,yaw,shade in POSITIONS:
  who=m['seated'][idx-1];assert who['seat']in ('Bench','Reader')
  out.append(dict(code=who['code'],seat=who['seat'],anchor=[x,y,z],yaw=yaw,shade=list(shade),
              place='Student Centre',source=idx,original=who['node']))
 return out
def register(scene,m):
 import bpy
 col=bpy.data.collections.new('42 London life / Study break / Student Centre')
 top=bpy.data.collections.get('42 London life / Study break')
 assert top is not None
 top.children.link(col)
 base=len(m['seated']);added=[]
 for q in placements(m):
  i=len(m['seated'])
  original=bpy.data.objects[q['original']]
  assert original.type=='ARMATURE' and original['seated_id']==q['source']-1
  v=next(o for o in original.children if o.type=='MESH'and o.get('seated_id')==q['source']-1)
  arm=original.copy();ob=v.copy();col.objects.link(arm);col.objects.link(ob)
  arm.name='Rest %02d • '%(i+1)+q['place'];arm.location=q['anchor'];arm.rotation_euler.z=q['yaw']
  ob.parent=arm;ob.color=(*q['shade'],1.)
  for mod in ob.modifiers:
   if mod.type=='ARMATURE':mod.object=arm
  arm['seated_id']=ob['seated_id']=i
  arm['Venue Study 16']=q['original'];q['node']=arm.name
  source=original.animation_data
  take=source.action or next(part.action for track in source.nla_tracks for part in track.strips if part.action)
  arm.animation_data_clear();a=arm.animation_data_create()
  if i%3:
   track=a.nla_tracks.new()
   strip=track.strips.new('Studying',-13*i,take);strip.repeat=480.
  else:a.action=take
  m['seated'].append(q);added.append(q['node'])
 assert len(m['seated'])==base+len(POSITIONS)
 print('Occupied seats',len(added),added,flush=True)
 return dict(collection=col.name,actors=added)
if __name__=='__main__':
 from pathlib import Path
 import numpy as np,json
 D=Path(__file__).resolve().parents[1];B=D/'viewer/build/UCL_015/bloomsbury'
 meta=json.loads((D/'logs/UCL_015.json').read_text())
 fixtures=json.loads((B/'inside.json').read_text())
 pos=placements(meta)
 tracks=[r for r in fixtures['walks'] if 'Student Centre' in r['name'] or r['id']in (1159,99,100,98)]
 for row in pos:
  key=row['code'];x,y,h=row['anchor'];a=row['yaw']
  c=np.array([x-.09*np.sin(a),y+.09*np.cos(a),h])
  best=(1e4,0,0)
  for route in tracks:
   eye=np.fromfile(B/route['file'],'<f4').reshape(-1,36)[:,32:35]
   good=(eye[:,2]>h-.643)&(eye[:,2]<h+2.99)
   d=np.linalg.norm(eye[:,:2]-c[:2],axis=1);d[~good]=1e4
   best=min(best,(round(float(d.min()),3),route['id'],int(d.argmin())+1))
  print(key,best)

