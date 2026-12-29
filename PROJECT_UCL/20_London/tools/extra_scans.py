"""Download additional CC0 materials. Supports offline checksum verification."""
import json,hashlib,requests,concurrent.futures as F,sys,time
from pathlib import Path
D=Path(__file__).resolve().parents[1];T=D/'textures'
defaults='asphalt_03 worn_asphalt brushed_concrete_03 concrete_floor_worn_02 brown_brick_02 belfast_sunset_puresky farm_field_puresky wasteland_clouds_puresky overcast_soil_puresky'.split()
def get(u):
 for trial in range(3):
  try:
   r=requests.get(u,headers={'User-Agent':'Project UCL / non-commercial urban modelling study / 2026.12'},timeout=55)
   r.raise_for_status()
   return r
  except Exception:
   if trial==2:raise
   time.sleep(1+trial)
def fetch(name):
 try:
  info=(T/(name+'.json'))
  if info.exists() and all((T/q['file']).is_file() and hashlib.sha256((T/q['file']).read_bytes()).hexdigest()==q['sha256'] for q in json.loads(info.read_text())):print('LOCAL',name);return
  assert '--offline' not in sys.argv
  sky=name.endswith('puresky')
  old=json.loads((D.parent/'08_Textures'/('skies.json' if sky else 'textures.json')).read_text())[name]
  index=get('https://api.polyhaven.com/files/'+name).json()
  rows=[]
  for k in (['hdri'] if sky else ['Diffuse','Rough','Displacement']):
   if k not in index:continue
   pick=index[k]['2k'] if k not in ('Rough',) else index[k]['1k']
   fmt='hdr' if sky else ('jpg' if 'jpg'in pick else 'png')
   src=pick[fmt];dest=T/(name+'_'+k+'.'+fmt)
   if not dest.exists() or hashlib.md5(dest.read_bytes()).hexdigest()!=src.get('md5'):
    dat=get(src['url']).content
    assert 'md5' not in src or src['md5']==hashlib.md5(dat).hexdigest()
    dest.write_bytes(dat)
   rows.append(dict(file=dest.name,url=src['url'],source='https://polyhaven.com/a/'+name,rights='CC0-1.0',authors=old.get('authors'),mm=old.get('dimensions'),sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
  info.write_text(json.dumps(rows,indent=2));print('READY',name,len(rows),flush=True)
 except Exception as ex:print('ERROR',name,str(ex),flush=True)
if __name__=='__main__':
 with F.ThreadPoolExecutor(3)as pool:list(pool.map(fetch,[u for u in sys.argv[1:] if not u.startswith('-')]or defaults))
