"""Identify photographs of the finished setts, 2026. For local reference only."""
import sys,json,re,requests,hashlib
from pathlib import Path
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin,urlsplit
D=Path(__file__).resolve().parents[1]/'research/axis'
D.mkdir(exist_ok=True)
pages=[
 "https://www.ucl.ac.uk/news/2026/may/ucl-completes-main-quad-and-wilkins-building-transformation-part-bicentennial-physical-legacy",
 "https://www.ucl.ac.uk/estates/our-work/capital-projects/main-quad-and-wilkins-building-upgrade",
 "https://www.ucl.ac.uk/news/2026/feb/getting-ready-enjoy-ucl-illuminated-main-quad-reopens",
 "https://magazine.ucl.ac.uk/summer-2026/foundations-for-the-future-portico-magazine-ucl/index.html",
 "https://cheesegratermagazine.org/article/2026-02-09-pictured-refurbished-main-quad-and-wilkins-building",
 "https://www.burwellarchitects.com/content-item/ucl200",
 "https://www.bdp.com/uk/news/ucls-historic-main-quad-and-wilkins-building-gets-major-multidisciplinary-update"
]
class Pics(HTMLParser):
 def __init__(self):super().__init__();self.pics={}
 def handle_starttag(self,tag,a):
  if tag!='img':return
  a=dict(a);link=a.get('src')or a.get('data-src')or''
  if not link or link.startswith('data:')or re.search(r'logo|twitter|avatar|\.svg|icon',link,re.I):return
  self.pics[link]=a.get('alt','')
def load(u,p):
 if not p.is_file():
  x=requests.get(u,headers={'User-Agent':'UCL Campus visualisation research'},timeout=24)
  x.raise_for_status()
  assert len(x.content)<40*1024**2
  p.write_bytes(x.content)
 return p.read_bytes()
def fetch(i):
 u=pages[i]
 try:
  p=Pics();p.feed(load(u,D/('source%d.html'%i)).decode('utf-8','ignore'))
  return {f'{i}x{j:02d}':dict(page=u,url=urljoin(u,link),alt=alt)for j,(link,alt)in enumerate(p.pics.items())}
 except Exception as e:print(i,str(e)[:124]);return {}
def download(i):
 from PIL import Image
 p=D/(i+'.jpg')
 try:
  u=links[i.split('_')[0]]['url']
  if i.endswith('_original'):
   u=re.sub(r'/styles/[^/]+/public/','/',u).split('?')[0].rsplit('.',1)[0]
  assert urlsplit(u).scheme=='https'
  d=load(u,p);img=Image.open(p);img.verify()
  print(i,img.size,img.format,hashlib.sha256(d).hexdigest()[:8])
 except Exception as e:print(i,str(e)[:128])
if __name__=='__main__':
 index=D/'contents.json'
 with ThreadPoolExecutor(3)as ex:
  if len(sys.argv)<2:
   links={}
   for arr in ex.map(fetch,range(len(pages))):links.update(arr)
   for i,q in links.items():print(i,q['alt'][:55],q['url'].split('/')[-1][:47])
   index.write_text(json.dumps(links,ensure_ascii=False,indent=1))
  else:
   links=json.loads(index.read_text())
   list(ex.map(download,sys.argv[1:]))
