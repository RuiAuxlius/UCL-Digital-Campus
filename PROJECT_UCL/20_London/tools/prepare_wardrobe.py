"""Convert licensed OBJ/PNG texture bundles into small geometry caches.
Only coloured mesh and UV coordinates are kept. The source archives are
optional for a rebuild, since plain text records pin the accepted version.
"""
from pathlib import Path
import numpy as np,subprocess,zipfile,json,hashlib,tempfile,sys
D=Path(__file__).resolve().parents[1]
root=D/'data'/'performers'
def convert(src):
 record=json.loads(src.with_suffix('.json').read_text())
 assert hashlib.sha256(src.read_bytes()).hexdigest()==record['sha256']
 with zipfile.ZipFile(src)as z:
  name=next(n for n in z.namelist() if n.endswith('.obj'))
  data=z.read(name).splitlines()
  v=np.asarray([list(map(float,x.split()[1:4]))for x in data if x.startswith(b'v ')],'f4')
  uv=np.asarray([list(map(float,x.split()[1:3]))for x in data if x.startswith(b'vt ')],'f4')
  ids=np.asarray([[list(map(int,k.split(b'/')[:2]))for k in x.split()[1:]]for x in data if x.startswith(b'f ')],'i4')-1
  f=ids[:,:,0]
  t=uv[ids[:,:,1]]
  assert (0<=f).all()and f.max()<len(v)and v[:,2].max()<=2.22 and len(f)<18000
  np.savez_compressed(src.with_suffix('.npz'),v=v,f=f,t=t)
  with tempfile.TemporaryDirectory(dir=D/'tests') as temp:
   tex=Path(temp)/'colour.png'
   tex.write_bytes(z.read(next(n for n in z.namelist()if n.endswith('diffuse.png'))))
   out=src.with_suffix('.jpg')
   subprocess.run(['sips','-Z','2048','-s','format','jpeg','-s','formatOptions','95',str(tex),'--out',str(out)],capture_output=True,check=True)
  print(src.stem,len(f),out.stat().st_size,flush=True)
for src in sorted(root.glob('*.zip')):
 if not src.with_suffix('.jpg').is_file() or '--force'in sys.argv:convert(src)
