"""Gate the installation on the actual exported views and the source routes."""
from staging import D,B,digest,load
from pathlib import Path
import sys, json, subprocess as sp, argparse
L=D/'logs';T=D/'tests';R='UCL_016';G=B/R/'bloomsbury'
def log(s):return load(L/(s+'.json'))
def proof(root):
 m=log(R);s=m['sha256'];w=log(R+'_walk');a=log(R+'_motion')
 staged=T/(R+'.blend')
 if not staged.exists():staged=D.parent/'10_Master_Scenes'/staged.name
 assert w['sha256']==a['sha256']==s==load(G/'inside.json')['sha256']==digest(staged)
 assert not any((w['events'],w['unpacked'],w['feet']['flags'],a['flags'],m['library_count']))
 lenses={int(k)for tag,q in m['street_studies'].items() if tag.endswith('16')for k in q['installed_cameras']}
 assert len(lenses)>=55 and all(2600<=k<2700 for k in lenses)
 sheets=[]
 for k,t in w['street_checks'].items():
  assert not t['blocked_near_clip'],(k,t['blocked_near_clip'])
  if t['study_hits']:continue
  # The score is an existing Blender prop on its own music stand. The
  # instrument close-up must actually see paper or instrument, not a wall.
  distance,name,_=t['central_ray']
  if int(k)==2627:
   # The inherited 9th-tread landing. Check both its specific object
   # and elevation instead of counting only triangles installed in 016.
   import math
   lens=m['cameras'][k]
   p,q=lens['eye'],lens['target']
   z=p[2]+distance*(q[2]-p[2])/math.dist(p,q)
   assert 'Running bond and hand-finished margins/Handset limestone' in name and abs(z-1.565)<.011,(k,name,z)
  else:assert int(k)==2687 and 'Pit • piano reduction' in name and distance>.5,(k,t['central_ray'])
  sheets.append(dict(camera=int(k),subject=t['central_ray'][1],distance=t['central_ray'][0]))
 assert lenses<={int(q)for q in w['street_checks']}
 assert sum(z['frames']for z in m['tracks'].values())==w['sample_count']
 q=load(G/'walk3_probe.json')
 assert q['samples']==w['sample_count']*2 and not (q['issues'] or q['exceptions'])
 lights=load(G/'interiors.json')
 assert lights['scene_sha256']==s and lights['sha256']==digest(G/'interiors.ucl')
 assert lights['grid']==[224,160,2046] and len(lights['reflection_charts'])==103
 assert len(lights['regions'])==14 and sum('bounce'in v for v in lights['rooms'].values())==5
 troupe=load(G/'players3.json')
 assert troupe['scene_sha256']==s and len(m['seated'])==a['seated']>=35 and len(m['houses']['study']['actors'])>=7
 reference=log('UCL_015')
 assert m['tracks']==reference['tracks']
 pairs={};stats={}
 for key in ('016-w0-960','015-w0-960','016-w2-1280'):
  rec=load(root/(key+'-verified.json'));meta=rec['settings']
  scene='UCL_'+key[:3]
  spec='' if scene=='UCL_015'else'016'
  host=B/scene/'bloomsbury'
  assert meta['lens']==s and meta['master']==load(host/'inside.json')['sha256']
  assert meta['native']==digest(B/('London'+spec)) and meta['shader']==digest(B/('london'+spec+'.metal'))
  assert meta['lux']==digest(host/'interiors.ucl') and meta['cast']==digest(host/'players3.ucl')
  views=rec['images'];ids=set(map(int,views))
  assert set(meta['ids'])==ids
  if 'w0'in key:assert lenses<=ids
  else:assert {2080,2084,2678,2679}<=ids
  for i,t in views.items():
   assert digest(root/t['path'])==t['picture']
   assert t['light'][-1]-t['light'][0]>9
  stats[key]=len(ids);pairs[key]=views
 x,y=pairs['016-w0-960'],pairs['015-w0-960']
 assert x.keys()==y.keys()
 for k in x:assert x[k]['matrix']==y[k]['matrix']
 codes=[k for k in x if x[k]['picture']==y[k]['picture']]
 print('Unchanged images',codes,flush=True)
 assert not any(str(k)in codes for k in (2604,2642,2678,2679))
 print(s,len(lenses),'new views',stats,w['sample_count'],'walk samples',q['samples'],'navigation probes',flush=True)
 check=dict(sha256=s,new_views=sorted(lenses),walk_frames=w['sample_count'],nav_probes=q['samples'],
     angles=stats,compared=len(x),active_studies=len(m['street_studies']),renders=str(root.relative_to(D)),
     retained_subjects=sheets,score_closeups=[r for r in sheets if r["camera"]==2687],actor_pool=troupe['counts'],motion=a['camera_samples'],regions=len(lights['regions']),lights=lights['sha256'])
 (L/'HallsProof16.json').write_text(json.dumps(check,ensure_ascii=False,indent=1)+'\n')
 return s
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('folder',type=Path);ap.add_argument('--release',action='store_true')
 opt=ap.parse_args();sha=proof(opt.folder.resolve())
 if opt.release:
  dest=D.parent/'10_Master_Scenes/UCL_016.blend'
  if not dest.exists():sp.run(['cp','-cn',T/dest.name,dest],check=True)
  assert digest(dest)==sha
  print('Verified',dest,flush=True)
