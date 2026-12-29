"""Shoe placement from the evaluated pre-production mesh.
Ground is sampled every 11 cm, filtered at a shoe-width footprint, then stored as
a periodic height curve in the mark file. No renderer-side geometry queries.
"""
import numpy as np,json,sys
from pathlib import Path
from scipy.ndimage import median_filter,gaussian_filter1d
from shapely.geometry import LineString
D=Path(__file__).resolve().parents[1];key=sys.argv[1];L=D/'logs'
meta=json.loads((L/(key+'.json')).read_text())
checks=json.loads((L/(key+'_feet.json')).read_text())
ground=np.load(L/(key+'_feet.npz'))
f=D/'data/cast/marks.json';plan=json.loads(f.read_text())
rows=meta['actors'];assert len(rows)==len(ground)
changes=[];ruled=[]
for i,(r,stats)in enumerate(zip(rows,checks['results'])):
 r.pop('node',None);r.pop('step_frames',None)
 p=ground[str(i)]
 g=p[:,4]
 bad=stats['obstructions']or np.any(g>p[:,3]+.17)or np.any(g<p[:,3]-.27)
 if bad and r['place']=='University College Hospital' and all('Yard rail' in event[2] for event in stats['obstructions']):
  # The corner of the new Elizabeth Garrett Anderson rail projects into this footway.
  for a in r['circuit']:
   if -72.7<a[0]<-67.6 and a[1]<-80.93:a[1]=round(a[1]+.178,4)
  changes.append(i);bad=False
 if bad and r['place']=='The pavements' and 'stand'in r and all(q[1]>.191 for q in stats['obstructions']):
  r['stand'][1]=round(r['stand'][1]+(.257 if r['stand'][0]<0 else .085),5);bad=False;changes.append(i)
 if bad:
  print('requires revised XY',i,r['place'],stats['min'],stats['max'],stats['obstructions'][:1]);ruled.append(i);continue
 if r.get('stand'):
  r['stand'][2]=round(float(g[0])+.0032,5)
  if abs(p[0,3]-g[0])>.0034:changes.append(i)
  continue
 if r['place']=='By the hotel' and g.max()>.095:
  for q in r['circuit']:
   if q[0]<-213.:q[1]=round(q[1]-max(0.,q[1]+66.327),4)
  changes.append(i);continue
 curve=median_filter(g,5,mode='wrap')
 curve=gaussian_filter1d(curve,.84,mode='wrap')+.0024
 if np.max(np.abs(curve-p[:,3]))<.0056:continue
 pts=np.column_stack((p[:,0]*.11*len(p),curve))
 v=np.asarray(LineString(pts).simplify(.0028,preserve_topology=False).coords)
 v[:,0]/=.11*len(p);r['surface']=v.round(6).tolist()
 changes.append(i)
if '--skip'in sys.argv:rows=[r for i,r in enumerate(rows)if i not in ruled]
elif ruled:raise ValueError('Inspect obstructions before using --skip')
plan['actors']=rows;plan['based_on']=key
plan['fit']={'adjusted':changes,'omitted':ruled,'sha256':meta['sha256'],'total':len(rows)}
print(len(changes),'changes',len(ruled),'removed',len(rows),'retained')
f.write_text(json.dumps(plan,ensure_ascii=False,indent=1))
