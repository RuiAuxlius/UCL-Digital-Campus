"""Sum visible triangles in an offscreen --pace run with packets:true.
Use scene metadata for material names. Identical swatches are grouped together.
This reads only headers, leaves archived geometry and all draw data untouched.
"""
from pathlib import Path
import struct,sys,json
from collections import defaultdict,Counter
D=Path(__file__).resolve().parents[1]
def analyse(log,site='bloomsbury'):
 root=D/'viewer/build'/site
 meta=json.loads((root/'scene.json').read_text())
 keys=defaultdict(list)
 for key,m in meta['materials'].items():
  keys[struct.pack('<4f',*m['rgb'],m['code'])].append(key)
 faces=defaultdict(Counter)
 mesh=defaultdict(Counter)
 catalog={}
 with (root/'scene.ucl').open('rb') as handle,Path(log).open() as file:
  assert handle.read(8)==b'UCL444V1'
  for ln in file:
   if ln.startswith('pace '):
    label=ln.split()[1]
    for lane in ('0','1','2'):mesh[label,lane].clear()
   if not ln.startswith('packet '):continue
   _,label,lane,address,n,count=ln.split()
   label,_,_=label.partition(':')
   pt=int(address)
   if pt not in catalog:
    handle.seek(pt)
    nv,ni,p,flags=struct.unpack('<4I',handle.read(16))
    c=handle.read(16)
    assert nv and ni and ni%3==0
    catalog[pt]=(nv,ni//3,p,flags,int(struct.unpack('<4f',c)[-1]),'/'.join(keys[c])or '?')
   info=catalog[pt]
   # Keep one (the last) frame per label and scope.
   mesh[label,lane][pt]=int(count)
 for which,items in mesh.items():
  for addr,tris in items.items():faces[which][catalog[addr][-1]]+=tris
 return faces,mesh,catalog
if __name__=='__main__':
 a,b,bank=analyse(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'bloomsbury')
 for k,items in a.items():
  if k[1]=='2':continue
  print(*k,round(sum(items.values())/1e6,2),'M',', '.join('%s %.0fk'%(t[:22],v/1000)for t,v in items.most_common(10)))
  if '--verbose' in sys.argv:
   for addr,tris in b[k].most_common(9):print(addr,tris,*bank[addr])
