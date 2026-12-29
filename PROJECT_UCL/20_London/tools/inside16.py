"""Three Halls. Editable, self-contained extracts for Cycles or manual editing.
Uses the same transform and optics as UCL_016, with local lighting, studio
aprons, and the public rooms of each building. No live scripts or network.
"""
import sys,json
from pathlib import Path
import inside14 as I
from inside14 import D,L,digest,bpy
S='UCL_016'
P=D.parent/('10_Master_Scenes/'+S+'.blend')
if not P.exists():P=D/'tests'/P.name
OUT=D.parent/'17_Exports/London/Workshop/Three Halls.blend'
m=json.loads((L/(S+'.json')).read_text())
TRACKS={v['id']:(k,v)for k,v in m['tracks'].items()}
def cameras(site,walk,extra):
 main=m['street_studies']['fronts.'+site]['installed_cameras']
 assert set(walk)<=TRACKS.keys()
 return sorted(set(walk)|set(map(int,main))|{i for i in extra if str(i) in m['cameras']})
sites=[
 ('01   Student Centre   /   Gordon Street',2604,100,['23 Student Centre',m['houses']['study']['collection']],['student16'],
    cameras('student16',[98,99,100,*range(1159,1167)],[*range(900,920),2003,2005,2007,2014])),
 ('02   Jeremy Bentham Room   /   Wilkins',2642,95,['02 Wilkins','03 Wilkins','20 Wilkins','62 Wilkins','81 Wilkins Terrace'],['bentham16'],
    cameras('bentham16',[95,119,1055,1056],[45,713,714,821,822,823])),
 ('03   Bloomsbury Theatre   /   Pit and stage',2679,1215,['130 Bloomsbury Theatre'],['theatre16'],
    cameras('theatre16',[114,115,1210,1211,1212,1213,1215],[*range(1300,1355),2051,*range(2080,2096)]))]
code="""# Three Halls  ·  100 Student Centre  /  95 Jeremy Bentham Room  /  1215 Orchestra pit
# Stationary cameras 2604 • 2642 • 2679. See 01 for every camera.
"""+I.code.split('\n',1)[1]+"""
s.view_settings.exposure=float(ob['Print EV'])
s.render.resolution_x=3840
s.render.resolution_y=2160
"""
def guide():
 return ['THREE HALLS     /     UNIVERSITY COLLEGE LONDON     /     016','',
   'Select a scene on the top bar. Press Numpad 0 for the camera.',
   'In Scripting choose 02   /   Set camera.py. Change SHOT, then Run Script.',
   'Set SHOT to 0 for a short walk through the active venue. Play at 24 fps.',
   'Street approaches, weather, cast and the neighbouring facilities are in UCL_016.',
   'Each study keeps the metric campus coordinates and the saved camera motion.',
   'Estimate of publicly documented spaces. Interiors outside the photographs are interpretive.',
   '选择场景后切换到相机视图。可在 02 脚本修改 SHOT，0 会切换到本场馆的步行动画。',
   '资料来源、已核实部分和近似部分见 20_London/fronts/UCL_016.md。','',
   'Map data © OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright','']
def ev(k,num):
 # Neutral starting offsets for AgX. A proof series sets the print correction.
 if k in (2600,2601,2602,2607,2632,2633,2634,2635,2636,2644,2645,2670,2671,2672,2695,2699,918,900,1351,1350):return .12
 if 2080<=k<=2095 or k in (1215,2680):return .88
 return [.23,.42,.65][num-1]
def prepare(scene,num,views):
 scene['Source']=P.name;scene['Source SHA256']=m['sha256']
 scene['Guide']='20_London/fronts/UCL_016.md'
 scene['Print']='16-bit PNG, AgX, neutral overcast, real units'
 scene.render.image_settings.color_depth='16'
 scene.cycles.max_bounces=8;scene.cycles.diffuse_bounces=5
 scene.cycles.transparent_max_bounces=18
 for k,o in views.items():o['Print EV']=ev(k,num)
 scene.view_settings.exposure=ev(sites[num-1][1],num)
 if num==3:
  # Keep the original hidden chairs in the campus for inspection only.
  for obj in list(scene.objects):
   if obj.instance_collection and obj.hide_render and 'WE folding 'in obj.instance_collection.name:
    for col in list(obj.users_collection):col.objects.unlink(obj)
  assert len([o for o in scene.objects if o.instance_collection and o.instance_collection.name.startswith(('Asset · BT16 chair ','Asset · BT16 open'))])==497
 if num==1:
  actors=m['houses']['study']['actors']
  for label in actors:
   body=scene.objects.get(label)
   assert body is not None and body.type=='ARMATURE' and body.animation_data,label
   linked=[v for v in body.children if v.name in scene.objects and v.type=='MESH' and not v.hide_render and any(k.type=='ARMATURE'and k.object==body for k in v.modifiers)]
   assert len(linked)==1,(label,linked)
  print('Actors and attached skins',len(actors),flush=True)
 if num==2:
  assert 2640 in views and 2646 in views
def main():
 assert digest(P)==m['sha256']
 I.P,I.m,I.OUT,I.TRACKS,I.sites,I.code=P,m,OUT,TRACKS,sites,code
 if '--check'not in sys.argv:I.gather(edition=sys.modules[__name__])
 if '--list'not in sys.argv:
  I.check('Inside16.json')
  s=bpy.data.scenes[sites[0][0]]
  for n in m['houses']['study']['actors']:
   arm=s.objects[n]
   assert arm.animation_data and any(t.type=='MESH' and not t.hide_render and t.name in s.objects and t.get('seated_id')==arm['seated_id'] for t in arm.children)
  print('Checked seated readers',len(m['houses']['study']['actors']))
if __name__=='__main__':main()
