"""Fetch just the architectural study images from the public project
pages, for review on this workstation. Kept outside the released library.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,subprocess,re,urllib.parse,html
F=Path(__file__).resolve().parents[1]/'research'/'terrace'
targets=[]
for p,url,ids in [('burwell','https://www.burwellarchitects.com/content-item/lower-refectory-wilkins-building-ucl',[4]+list(range(6,19))),
 ('levitt','https://www.levittbernstein.co.uk/project-stories/wilkins-terrace/',[4,5]+list(range(16,23)))]:
 page=F/(p+'.html')
 def download(u,d):
  if d.exists()and d.stat().st_size>800:return
  return subprocess.run(['curl','--retry','1','-LsSf','--max-time','31',u,'-o',str(d)]).returncode
 download(url,page)
 images=list(dict.fromkeys(re.findall('(?:src|data-src|data-lazy|srcset)="([^"]+)"',page.read_text())))
 for j in ids:
  if j>=len(images):continue
  u=urllib.parse.urljoin(url,html.unescape(images[j]))
  if not u.endswith(('.jpg','.jpeg','.png'))or not u.startswith(('https://cdn.prod.website-files.com/','https://www.levittbernstein.co.uk/site/assets/')):continue
  targets.append((u,p+str(j)+'.jpg'))
with ThreadPoolExecutor(max_workers=3)as pool:
 for x,y in zip(targets,pool.map(lambda t:download(t[0],F/t[1]),targets)):print(x[1],y)
(F/'refs.json').write_text(json.dumps(targets,indent=1))

