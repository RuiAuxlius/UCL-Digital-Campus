"""Local photograph/model presentation. No source photograph in the film or blend."""
from pathlib import Path
import json,argparse
from PIL import Image
from three16 import L,D,R,P,src,sha,read,save
from rays16 import DATA,STUDY,BLEND,PUB
def assemble(proof,check,survey=False):
 ray=read(DATA); log=read(STUDY)
 assert sha(BLEND)==log['sha256']and sha(DATA)==log['rays']
 assert log['source']==ray['source']
 rows=[];images={}
 for d in ray['plates']:
  cam=d['id'];w,h=d['size']
  def frame(plain):
   file=('Base'if plain else 'Viewfinder')
   q=(D/'tests'if proof else P)/file/('Viewfinder '+str(cam)+'.png')
   doc=read(q.with_suffix('.json'))
   assert doc['local_update']!=plain and doc['camera']==cam
   assert doc['study']==log['source'if plain else 'sha256']
   assert doc['lenses']==sha(DATA) and doc['sha256']==sha(q)
   with Image.open(q)as im:assert im.size==(doc['width'],doc['height'])
   assert doc['engine']=='CYCLES'and abs(doc['width']/doc['height']-w/h)<.004
   if not proof:
    assert max(doc['width'],doc['height'])==(1920 if plain else 3840)and doc['samples']>=(12 if plain else 24)
   images[src(q)]=doc['sha256']
   return dict(path=src(q),long=max(doc['width'],doc['height']),spp=doc['samples'],ev=doc['exposure'])
  shot=frame(False) if not survey else None
  pair=frame(True)if not survey and cam in (2702,2703,2706)else None
  if pair:assert abs(pair['ev']-shot['ev'])<.001
  for f in d['photos']:assert sha(R/f['ref'])==f['sha']
  rows.append(dict(**d,video=shot,control=pair,site_label=['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre'][d['site']-1]))
 report=dict(model=log['sha256'],test=proof,survey=survey,count=log['total'],views=rows)
 save(PUB,'const FINDER='+json.dumps(report,ensure_ascii=False,separators=(',',':'))+';\n',check)
 if not proof and not survey:
  docs=[R/'Viewfinder.html',R/'finder16.css',R/'finder16.js',PUB,R/'Registration.css',R/'viewfinder16.py',R/'rays16.py',D/'tools/finder16.py',D/'tools/refit16.py',D/'tools/finishes16.py',D/'tools/return16.py',D/'tools/masonry16.py',D/'tools/cases16.py',D/'tools/court16.py',D/'tools/sight16.py',R/'Viewfinder.md']
  item=dict(lenses=log['rays'],model=log['sha256'],images=images,reader={src(k):sha(k)for k in docs},angles=len(rows),marks=log['total'])
  save(STUDY.parent/'FinderBook16.json',json.dumps(item,ensure_ascii=False,indent=1)+'\n',check)
 print(log['total'],'marks,',len(images),'plates.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--proof',action='store_true');p.add_argument('--check',action='store_true')
 p.add_argument('--survey',action='store_true')
 o=p.parse_args();assemble(o.proof,o.check,o.survey)
