"""Gather boundaries and instrument desks from the orchestra layout.
Run from 20_London with python -B acoustics/extract.py
"""
from pathlib import Path
import base64,hashlib,json,zlib,os,sys,re
for v in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[v]='1'
import numpy as np
W=Path(__file__).resolve().parent;D=W.parent
tmp=D/'tmp/hall';tmp.mkdir(exist_ok=True,parents=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def file_hash(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
def packets():
 p=(D/'sections/parts/B13.js').read_text()
 b=json.loads(p[p.index('=')+1:p.rindex(';')]);del p
 src=D.parent/'17_Exports/London'/b['file']
 assert file_hash(src)==b['source']==read(D/'sections/parts/index.json')[-1]['source']
 raw=zlib.decompress(base64.b64decode(b.pop('z')))
 assert digest(raw)==b['sha256']
 off=0
 for name,n,m,k,glass,bb,_ in b['packets']:
  v=np.frombuffer(raw,'<i2',4*n,off).reshape(-1,4);off+=8*n
  t=np.frombuffer(raw,'<u2'if n<65536 else'<u4',m,off).reshape(-1,3)
  off=(off+t.nbytes+3)&~3
  a=np.frombuffer(raw,'<f4',12*k,off).reshape(-1,3,4);off+=48*k
  tag=v[:,3].view('<u2')
  c=np.column_stack([(tag>>11)/31,((tag>>5)&63)/63,(tag&31)/31]).astype('f')
  xyz=np.ones((n,4),'f');xyz[:,:3]=v[:,:3]
  for mat in a:
   yield name,glass,xyz@mat.T,t,c
 assert off==len(raw)
def main():
 instruments={};seats=[];kept={};types=np.zeros(7,'d');count=0
 # Small features contribute to scattering rather than explicit reflectors.
 low=np.array([-14,55,.4],'f');high=np.array([10,90,16],'f')
 with (tmp/'room.bin').open('wb')as f:
  for name,glass,q,t,c in packets():
   mi=q.min(0);ma=q.max(0)
   if np.any(mi>high)or np.any(ma<low):continue
   center=(mi+ma)*.5
   if name.startswith('Pit • ') or 'Concert grand / 01' in name:
    instruments.setdefault(name.split(' • ')[-1],[]).append(center.astype('d').round(4).tolist())
   if 'WE folding'in name:seats.append(center.astype('d').round(4).tolist())
   # The hall shell and the bays adjacent to the volume are both present.
   v=q[t];e=v[:,1]-v[:,0];g=v[:,2]-v[:,0]
   area=np.linalg.norm(np.cross(e,g),axis=1)*.5
   use=(area>.00053)&(v.max(1)>low).all(1)&(v.min(1)<high).all(1)
   if not np.any(use):continue
   v=v[use];T=t[use];a=area[use]
   # Indices: plaster, glass, wood, upholstery, wool, metal, floor textile.
   kinds=np.zeros(len(T),'<i4')
   rgb=c[T[:,0]];dark=rgb.max(1)<.224
   warm=(rgb[:,0]>1.2*rgb[:,2])&(rgb[:,0]>.28)
   kinds[warm]=2
   if 'WE folding'in name or 'concert chair'in name or 'Banquette'in name:kinds[:]=3
   if 'Black wool'in name or 'tabs'in name:kinds[:]=4
   if 'raked floor'in name or 'split rows'in name:kinds[dark]=6
   if 'Orchestra pit'in name or 'Stage /'in name:kinds[warm]=2
   if 'Pit •'in name or 'Lift 'in name:kinds[(~dark)&(~warm)]=5
   if glass:kinds[:]=1
   types+=np.bincount(kinds,weights=a,minlength=len(types))
   buf=np.empty((len(v),10),'<f4');buf[:,:9]=v.reshape(-1,9);buf[:,9]=kinds
   f.write(buf.tobytes());count+=len(v)
   kept[name]=kept.get(name,0)+len(v)
 assert len(seats)==497
 meta={'source':read(D/'logs/UCL_011.json')['sha256'],'glb':read(D/'sections/parts/index.json')[-1]['source'],
       'sha256':file_hash(tmp/'room.bin'),'triangles':count,'area_included_m2_with_hidden_faces':types.round(4).tolist(),
       'seats':seats,'instruments':instruments,'boundaries':kept}
 write(tmp/'room.json',meta)
 print(count,types.round(1),'seat bounds',np.min(seats,0),np.max(seats,0))
 print({k[-17:]:p for k,p in instruments.items() if len(p)<6})
if __name__=='__main__':main()
