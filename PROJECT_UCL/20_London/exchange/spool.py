"""Bound resident geometry with a process-local temporary binary spool.
The geometry kernel can revisit previously built batches. Rehydrate a retired
record on mutable lookup. The exchange emitter uses read-only NumPy views.
"""
from array import array
from tempfile import TemporaryFile
import numpy as np

class Frozen:
    __slots__=('file','offset','kind','length')
    def __init__(self,file,data):
        self.file=file;self.offset=file.tell()
        self.kind=data.typecode;self.length=len(data)
        assert data.itemsize==4
        file.write(data)
    def __len__(self):return self.length
    def read(self):
        self.file.seek(self.offset)
        return self.file.read(self.length*4)
    def thaw(self):
        data=array(self.kind);data.frombytes(self.read());return data
    def __array__(self,dtype=None,copy=None):
        q=np.frombuffer(self.read(),dtype='f4' if self.kind=='f' else 'i4')
        if dtype is not None:q=q.astype(dtype,copy=False)
        return q.copy() if copy else q

class Bounded(dict):
    def __init__(self):
        super().__init__()
        self.file=TemporaryFile(mode='w+b')
    def __getitem__(self,key):
        v=super().__getitem__(key)
        if isinstance(v[0],Frozen):
            v=tuple(a.thaw() for a in v[:3])+(v[3],)
            self[key]=v
        return v
    def retire(self,final=False):
        self.file.seek(0,2)
        for key,v in self.items():
            if isinstance(v[0],Frozen) or len(v[0])<72:continue
            # Keep the legacy tablet, bronze datum and two north junctions
            # as mutable arrays until all the fine stonework has been cut.
            if not final and key[1].startswith(('01 Site','02 Wilkins','20 Wilkins','43 Physics')):continue
            self[key]=tuple(Frozen(self.file,a) for a in v[:3])+(v[3],)
        self.file.flush()

