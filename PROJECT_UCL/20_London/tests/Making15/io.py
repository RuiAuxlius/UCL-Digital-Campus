from pathlib import Path
import json,re,subprocess,concurrent.futures
R=Path('research/making15')
a={}
for src in [R/'s0.html',R/'s1.html']:
 for url in re.findall(r'https://cdn.instituteofmaking.org.uk/uploads/[^\s"]+?\.webp[^\s"]*',src.read_text()):
  f=url.split('?')[0].split('/')[-1]
  if f.startswith(('ML','Bloom','0903')) and f not in a:a[f]=url
(R/'room_refs.json').write_text(json.dumps(a,indent=1))
def one(row):
 k,url=row;p=R/k
 if p.exists() and p.stat().st_size>512: return
 ret=subprocess.run(['curl','-fsSL','--connect-timeout','7','--max-time','30',url,'-o',str(p)])
 print(k,ret.returncode,p.stat().st_size if p.exists() else 'missing',flush=True)
with concurrent.futures.ThreadPoolExecutor(3)as ex: list(ex.map(one,a.items()))
