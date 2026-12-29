from euston_pictures import *
from rail_photos import photo
pairs=[('210','https://www.tatehindle.co.uk/projects/210-euston'),('tower','https://euston-tower.co.uk/community-updates/'),('collins','https://collins-construction.com/projects/210-euston-road/')]
with ThreadPoolExecutor(3) as e:list(e.map(get,pairs))
for k,url in pairs:
 fn=D/('euston_'+k+'.json')
 if fn.exists():
  for i,z in enumerate(json.loads(fn.read_text())[:17]):print(k,i,z.split('?')[0].split('/')[-1][:92])
