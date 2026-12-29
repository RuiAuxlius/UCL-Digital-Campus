"""Credit index for photographs viewed locally to study station frontage. No photo projection."""
from pathlib import Path
from html.parser import HTMLParser
class Soup(HTMLParser):
 def __init__(self,html,mode):
  super().__init__();self.img=[];self.feed(html.decode("utf-8","replace"))
 def handle_starttag(self,t,a):
  z=dict(a)
  if t=='img'or t=='a'and z.get('href','').startswith('https://upload.wikimedia.org'):self.img.append(z)
 def select(self,_):return self.img
from urllib.parse import urljoin,unquote
from concurrent.futures import ThreadPoolExecutor
import json,requests
D=Path('research')
pages={'underground':'https://commons.wikimedia.org/wiki/File:Euston_Square_stn_south_entrance.JPG',
 'category':'https://commons.wikimedia.org/wiki/Category:Euston_Square_tube_station',
 'geograph':'https://www.geograph.org.uk/photo/4771327',
 'north':'https://commons.wikimedia.org/wiki/Category:North_Gower_Street,_London',
 'esh':'https://euston-square-hotel.com/gallery/'}
UA={'User-Agent':'ProjectUCL/0.3 (academic architecture reference, local preview, contact via Wikimedia community)'}
def get(z):
 key,url=z;fn=D/('euston_'+key+'.html')
 try:
  if not fn.exists():
   r=requests.get(url,headers=UA,timeout=16);r.raise_for_status();fn.write_bytes(r.content)
  html=Soup(fn.read_bytes(),'html.parser');rows=[]
  for tag in html.select('img, .fullImageLink a'):
   img=urljoin(url,tag.get('data-src')or tag.get('src')or tag.get('href')or '')
   if not any(q in img.lower()for q in ('.jpg','.jpeg','.webp','.png')):continue
   if img not in rows:rows.append(img)
  (D/('euston_'+key+'.json')).write_text(json.dumps(rows,indent=1))
  print(key,len(rows))
 except Exception as e:print(e)
if __name__=='__main__':
 with ThreadPoolExecutor(4) as pool:list(pool.map(get,pages.items()))
