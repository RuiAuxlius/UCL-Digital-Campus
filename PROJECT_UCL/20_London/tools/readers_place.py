"""Exercise the seating arrangement without Blender."""
from pathlib import Path
import sys,json
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import geo as g,campus_api as cap
import readers,study_break,gallery_law
readers.prepare()
gallery_law.study()
readers.build()
j=json.loads((D/'logs'/'Rain17.json').read_text())
j['seated']=[r for r in j['seated']if r.get('seat')!='Reader']+study_break.marks
print('References',len(g.REFS),'unique prop faces',sum(len(q[2])for q in g.DATA.values()))
for i,r in enumerate(j['seated']):
 if r.get('seat')!='Reader':continue
 r['node']='Rest %02d • Donaldson'%(i+1)
 print(r['code'],*(round(v,2) for v in r['anchor']))
for n in range(1790,1794):
 c=cap.CAMERAS[n]
 print(n,[round(i,2)for i in c['eye']])
j['cameras'].update(cap.CAMERAS)
(D/'tests'/'ReadingModel.json').write_text(json.dumps(j,ensure_ascii=False))

