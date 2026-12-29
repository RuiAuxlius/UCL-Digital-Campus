"""Compile a tiny dictionary of index-only simplifications for distant leaves.

No textures, proxy colours, new leaves or reduced leaf counts. The split is at
the disjoint vertex ranges used by architecture/arbor.py. Only recurrent,
verified open discs are simplified. Small tears, holes and unfamiliar meshes
remain in their original form. Distances and areas are measured in object space.
"""
from pathlib import Path
from collections import defaultdict,Counter
import struct,json,numpy as np
V=Path(__file__).resolve().parent

def islands(indices):
 hi=np.maximum.accumulate(indices.max(1))[:-1]
 lo=np.minimum.accumulate(indices.min(1)[::-1])[::-1][1:]
 breaks=np.flatnonzero(hi+1==lo)
 vi=np.r_[0,lo[breaks]].tolist()
 t=np.r_[0,breaks+1,len(indices)].tolist()
 for j,(l,r) in enumerate(zip(t,t[1:])):
  part=indices[l:r]-vi[j]
  if 6<=r-l<=16 and part.max()<16:
   yield vi[j],part.astype(np.uint8).tobytes()

def loops(key):
 faces=np.frombuffer(key,'u1').reshape(-1,3).tolist()
 n=max(key)+1
 # Cancel internal oriented edges. Keep holes and non-manifold blades intact.
 boundary=set()
 for i,j,k in faces:
  for a,b in ((i,j),(j,k),(k,i)):
   if (b,a) in boundary:boundary.remove((b,a))
   elif (a,b) in boundary:return
   else:boundary.add((a,b))
 circuit=dict(boundary)
 if len(circuit)!=len(boundary) or not 0 in circuit:return
 ring=[0]
 while len(ring)<len(circuit):
  pt=circuit.get(ring[-1])
  if pt is None or pt in ring:return
  ring.append(pt)
 if circuit.get(ring[-1])!=0 or 2*n-2-len(ring)!=len(faces):return
 return ring

def surfaces(x,indices):
 a,b,c=np.moveaxis(x[:,np.asarray(indices)],2,0)
 return .5*np.cross(b-a,c-a)

def revise(key,xyz,budget):
 old=np.frombuffer(key,'u1').reshape(-1,3).tolist()
 ring=loops(key)
 if ring is None:return key
 geom=surfaces(xyz,old)
 projected=geom.sum(axis=1)
 signed=np.linalg.norm(projected,axis=-1)
 if signed.min()<.0001:return key
 norm=projected/signed[:,None]
 # Keep root and tip. Cap both signed and absolute area changes. Inward
 # and outward changes must not silently cancel across a serrated outline.
 tip=int(np.argmax(np.linalg.norm(xyz[0]-xyz[0,0],axis=-1)))
 reserved=(0,tip)
 change=np.zeros_like(signed)
 swept=np.zeros_like(signed)
 while len(ring)>4:
  decisions=[]
  for i,v in enumerate(ring):
   if v in reserved:continue
   a,c=ring[i-1],ring[(i+1)%len(ring)]
   part=surfaces(xyz,[[a,v,c]])[:,0]
   area=(part*norm).sum(axis=-1)/signed
   travel=np.abs(area)
   value=max(abs(change+area).max(),(swept+travel).max()*.64)
   if value<=budget:decisions.append((float(value),i,area,travel))
  if not decisions:break
  _,i,a,t=min(decisions,key=lambda p:p[:2])
  change+=a;swept+=t
  ring.pop(i)
 # Triangulate in the original winding, preferring well-shaped ears and the
 # shorter diagonals. All sampled folds must retain a positive orientation.
 x=xyz[0];on=norm[0]
 def side(a,b,v):return np.dot(on,np.cross(x[b]-x[a],x[v]-x[a]))
 new=[]
 while len(ring)>3:
  take=[]
  for i,v in enumerate(ring):
   a,c=ring[i-1],ring[(i+1)%len(ring)]
   part=surfaces(xyz,[[a,v,c]])[:,0]
   value=((part*norm).sum(axis=-1)/signed).min()
   if value<.00006:continue
   if any(min(side(a,v,u),side(v,c,u),side(c,a,u))>=-1.e-8 for u in ring if u not in (a,v,c)):continue
   cost=np.dot(x[c]-x[a],x[c]-x[a])/value**.4
   take.append((cost,i,[a,v,c]))
  if not take:return key
  _,i,face=min(take)
  new.append(face)
  ring.pop(i)
 new.append(ring)
 if len(new)>=len(old):return key
 area=surfaces(xyz,new)
 if ((area*norm[:,None]).sum(axis=-1)<=0).any():return key
 return np.asarray(new,'u1').tobytes()

def blades(root):
 meta=json.loads((root/'scene.json').read_text())
 colours={struct.pack('<4f',*item['rgb'],4)for name,item in meta['materials'].items()
          if name in ('leaf1','leaf2','leaf3','leaf4','leaf5')}
 with (root/'scene.ucl').open('rb')as f:
  assert f.read(8)==b'UCL444V1'
  count,_=struct.unpack('<II',f.read(8))
  for _ in range(count):
   nv,ni,n,flags=struct.unpack('<4I',f.read(16))
   swatch=f.read(16)
   end=(f.tell()+16*nv+64*n+4*ni+15)//16*16
   if swatch in colours and flags&512 and nv>=1800 and 1.9*nv<=ni<=3.22*nv:
    pts=np.fromfile(f,dtype='<f4',count=nv*4).reshape(nv,4)[:,:3]
    f.seek(64*n,1)
    entries=np.fromfile(f,dtype='<u4',count=ni).reshape(-1,3)
    assert entries.max()<nv
    yield n,pts,entries
   f.seek(end)

def plan(root):
 groups=defaultdict(list)
 multis=Counter()
 total,unique,packets=0,0,0
 for n,pts,ix in blades(root):
  packets+=1
  total+=n*len(ix);unique+=len(ix)
  for base,key in islands(ix):
   groups[key].append(pts[base:base+max(key)+1])
   multis[key]+=n
 print('packets',packets,'triangles',total,'unique',unique,len(groups),'leaf patterns')
 convert=[]
 sizes=np.array([total,total])
 numbers=np.array([unique,unique])
 agg=np.zeros((3,),dtype=float)
 mx=np.zeros((2,))
 count=0
 for key in sorted(groups,key=lambda p:(-multis[p],p)):
  if multis[key]<290 or len(groups[key])<40 or not loops(key):continue
  xyz=np.asarray(groups[key],dtype='f8')
  low=revise(key,xyz[:32],.048)
  far=revise(key,xyz[:32],.107)
  if len(far)>len(low):far=low
  if far==key:continue
  nets=[];ok=True
  for k in (key,low,far):
   vec=surfaces(xyz,np.frombuffer(k,'u1').reshape(-1,3))
   nets.append(np.linalg.norm(vec.sum(axis=1),axis=1))
   if k==key:continue
   signed=(vec*vec.sum(axis=1)[:,None]).sum(axis=-1)
   # A backwards-facing new triangle or a damaged outline voids the change.
   if (signed<=0).any():ok=False
  if not ok:continue
  err=np.abs(np.array(nets[1:])/nets[0]-1).max(axis=1)
  if err[0]>.052 or err[1]>.113:continue
  mx=np.maximum(mx,err)
  agg+=np.mean(nets,axis=1)*multis[key]
  count+=multis[key]
  delta=np.array([(len(key)-len(k))//3 for k in (low,far)])
  sizes-=delta*multis[key]
  numbers-=delta*len(groups[key])
  convert.append([key,low,far])
 def code(key):return '"'+''.join('0123456789ABCDEF'[x]for x in key)+'"'
 header=['// Index patterns built by viewer/leaf_tables.py from disjoint arbor blades.',
         '// Each string is a sequence of local triangle indices (base 16).',
         '#pragma once','namespace ucl_blades {','struct Template {const char *before,*mid,*far;};',
         'constexpr Template leaves[] = {']
 for row in convert:header.append('    {'+', '.join(code(k)for k in row)+'},')
 header+=['};','}']
 print('compiled',len(convert),'matching',count,'leaf placements','coverage ratios',agg[1:]/agg[0], 'max change',mx)
 print('all reduced',sizes,'per range, index +MiB',numbers.sum()*12/1048576)
 assert len(convert)>8 and min(agg[1:]/agg[0])>.88
 return '\n'.join(header)+'\n'

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--site',default='bloomsbury')
 p.add_argument('--save',action='store_true')
 a=p.parse_args()
 data=plan(V/'build'/a.site)
 out=V/'blade_table3.hpp'
 if a.save:out.write_text(data)
 else:assert out.read_text()==data

