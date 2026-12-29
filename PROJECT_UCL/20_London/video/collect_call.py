"""Import distinct verified frames from an interrupted or tiled theatre take.
Only the selected frame range is eligible. Never replace an existing frame.
"""
from pathlib import Path
import argparse,json,hashlib,os
from PIL import Image
R=Path(__file__).resolve().parents[1]/'tmp/cut'
def verified(path,info,shape):
 with path.open('rb')as f:
  assert hashlib.file_digest(f,'sha256').hexdigest()==info['sha256'],path
 with Image.open(path)as p:
  assert p.format=='PNG'and p.size==shape
  p.verify()
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('source');ap.add_argument('destination')
 ap.add_argument('first',type=int);ap.add_argument('last',type=int)
 ap.add_argument('--tile',type=int,default=0)
 a=ap.parse_args()
 d=R/a.destination;c=R/a.source
 assert d!=c and 1<=a.first<=a.last<=1008
 index=d/'negative.json'
 start=index.read_bytes()
 records=json.loads(start);more=json.loads((c/'negative.json').read_bytes())
 assert records['setup']==more['setup']
 shape=tuple(records['setup'][key]for key in ('width','height'))
 for n in range(a.first,a.last+1):
  name=f'{n:04d}.png';key=str(n)
  v=more['records'][key]
  assert v['frame']==n
  verified(c/name,v,shape)
  if (d/name).exists():verified(d/name,v,shape)
  else:
   assert not records['records'].get(key)
   with (d/name).open('xb')as f:f.write((c/name).read_bytes())
   verified(d/name,v,shape)
  v['film_take']=a.source;v['tile_px']=a.tile
  if key in records['records']:assert records['records'][key]==v
  else:records['records'][key]=v
 assert index.read_bytes()==start
 draft=index.with_suffix('.merge')
 with draft.open('x')as out:out.write(json.dumps(records,ensure_ascii=False,indent=1))
 os.replace(draft,index)
 print('Verified through',a.last,'total',len(records['records']))
if __name__=='__main__':main()
