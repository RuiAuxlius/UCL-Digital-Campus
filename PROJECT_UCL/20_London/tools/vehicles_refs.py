from pathlib import Path
import re,html,requests,sys
from urllib.parse import urljoin
for name,base in [('cab','https://www.levc.com/new-models/tx-taxi-overview/'),('bus','https://heatherwick.com/project/new-routemaster/')]:
 p=Path('research/'+name+'-images.txt')
 if not p.exists():
  raw=requests.get(base,timeout=20)
  print(name,raw.status_code)
  s=html.unescape(raw.text)
  u=list(dict.fromkeys(urljoin(base,t)for t in re.findall(r'(?:src|data-src|data-lazy-src|poster|content)=["\']([^"\'<>\s]+?(?:png|jpg|jpeg|webp)(?:\?[^"\'<>\s]*)?)["\']',s,re.I)))
  p.write_text('\n'.join(u))
 else:u=p.read_text().splitlines()
 if not sys.argv[1:]:
  for i,v in enumerate(u[:22]):print(i,v[:117])
 else:
  for i in sys.argv[1:]:
   if i.startswith(name):
    v=u[int(i[len(name):])]
    f=requests.get(v,timeout=17)
    if f.status_code==200 and f.headers.get('Content-Type','').startswith('image/'):
     out=Path('research/'+i+'.'+f.headers['Content-Type'].split('/')[-1].split(';')[0])
     out.write_bytes(f.content)
     print(i,'OK',f.headers['Content-Type'])
