"""Bound the residency of the Blender audit without rounding positions.

Append one contiguous three-component array at a time. Files use an
anonymous handle in tmp and disappear when closed, including on exit. Expose
ndarrays rather than memmap row subclasses to Blender's BVH conversion.
"""
import tempfile
import numpy as np
from pathlib import Path
class MeshSpool:
 def __init__(self,dtype,components=3):
  home=Path(__file__).resolve().parent/'tmp'
  home.mkdir(parents=True,exist_ok=True)
  self.cache=tempfile.TemporaryFile(dir=home,prefix='mesh-')
  self.kind=np.dtype(dtype);self.count=0;self.step=components
  self.shape=(-1,)if components==1 else(-1,components)
 def append(self,rows):
  assert rows.dtype==self.kind and (rows.ndim==1 if self.step==1 else rows.ndim==2 and rows.shape[1]==self.step)
  a=np.ascontiguousarray(rows)
  self.cache.write(memoryview(a).cast('B'));self.count+=len(a)
 def read(self):
  self.cache.flush()
  assert self.cache.tell()==self.count*self.kind.itemsize*self.step
  data=np.asarray(np.memmap(self.cache,mode='r',dtype=self.kind,offset=0)).reshape(self.shape)
  self.cache.close()
  return data
if __name__=='__main__':
 stages=[('i4',3),('f4',3),('i4',1)]
 for dt,n in stages:
  p=MeshSpool(dt,n)
  z=np.random.default_rng(15)
  a=[(z.random((j+1)*n)*1000).astype(dt).reshape(p.shape)for j in range(200)]
  for m in a:p.append(m)
  q=p.read()
  assert type(q)==np.ndarray and np.array_equal(q,np.concatenate(a))
 print('Three round trips passed without rounding')
