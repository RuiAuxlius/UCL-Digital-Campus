"""Inspect only published pose labels for selecting everyday clothed adult characters."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import urllib.request,json,time
D=Path(__file__).resolve().parents[1]
src=D/'research'
doc=json.load(open(src/'hsrd.json'))
base='https://huggingface.co/datasets/digitalrealitylab/HSRD-100/resolve/'+doc['sha']+'/'
paths=[a['rfilename'] for a in doc['siblings'] if a['rfilename'].endswith('/pose_meta.json')]
def fetch(path):
 for _ in range(3):
  try:
   return path.split('/')[2],json.load(urllib.request.urlopen(base+path,timeout=31))
  except Exception as ex:time.sleep(.56);msg=str(ex)
 return path.split('/')[2],msg
with ThreadPoolExecutor(5) as pool:
 poses={}
 for k,v in pool.map(fetch,paths):
  if not poses:print(str(v)[:690],flush=True)
  poses[k]=v
  if len(poses)%10==0:
   (src/'poses.json').write_text(json.dumps(poses))
   print(len(poses),k,flush=True)
