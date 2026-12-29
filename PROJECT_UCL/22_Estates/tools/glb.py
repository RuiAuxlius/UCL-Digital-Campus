"""Minimal reader for just the uncompressed, indexed GLBs emitted by publish.py.
Shared between the independent Blender importer and the offline numerical checks.
"""
import json,struct
from pathlib import Path
class Plate:
    def __init__(self,p):
        self.path=Path(p);self.content=data=self.path.read_bytes()
        magic,version,size,n,typ=struct.unpack_from('<4sIII4s',data)
        if (magic,version,size,typ)!=(b'glTF',2,len(data),b'JSON') or n%4:raise ValueError(p)
        self.g=json.loads(data[20:20+n])
        length,tag=struct.unpack_from('<I4s',data,20+n)
        self.offset=28+n
        if tag!=b'BIN\x00' or length!=len(data)-self.offset or self.g['buffers'][0]['byteLength']!=length:raise ValueError('BIN size')
        assert self.g['asset']['version']=='2.0'
    def array(self,i):
        a=self.g['accessors'][i]
        typ={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        n={'VEC3':3,'SCALAR':1}[a['type']]
        v=self.g['bufferViews'][a['bufferView']]
        assert v['buffer']==0 and v['byteOffset']%4==0 and 'byteStride' not in v
        assert v['byteLength']==a['count']*n*int(typ[2])
        q=self.offset+v['byteOffset']
        assert q+v['byteLength']<=len(self.content)
        import numpy as np
        x=np.frombuffer(self.content,dtype=typ,count=n*a['count'],offset=q)
        if n==1:return x
        else:return x.reshape(-1,n)
    def surfaces(self,mesh):
        for pr in mesh['primitives']:
            assert pr.get('mode',4)==4
            a=pr['attributes']['POSITION']
            yield self.array(a),self.array(pr['indices']),self.g['materials'][pr['material']],self.g['accessors'][a]
    def parts(self):
        for root in self.g['scenes'][0]['nodes']:
            entry=self.g['nodes'][root]
            for i in entry['children']:
                body=self.g['nodes'][i]
                for j in body['children']:
                    part=self.g['nodes'][j]
                    yield entry,body,part,self.g['meshes'][part['mesh']]

