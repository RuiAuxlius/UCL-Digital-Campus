"""Fetch credited photographic studies for local design review only. No pixels used on geometry."""
import urllib.request as u
import concurrent.futures as f
from pathlib import Path
urls=[s.split()[0] for s in open('logs/inspect.txt') if 'UCHospital' in s or '/cache/wel-' in s][:11]
def fetch(pair):
 i,src=pair
 try:
  dat=u.urlopen(u.Request(src,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read()
  Path('research/ref%02d.jpg'%i).write_bytes(dat)
  print(i,len(dat),src)
 except Exception as e:print(e)
with f.ThreadPoolExecutor(max_workers=3)as ex:list(ex.map(fetch,enumerate(urls)))
