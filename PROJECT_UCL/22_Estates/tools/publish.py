"""Write glTF 2.0 binary plates, browser packs and pose-independent CPU inspection input.

Run with the project environment. Only stdlib + numpy + shapely are needed to
regenerate all models from the archived small footprints. No viewer dependency.
"""
from array import array
from pathlib import Path
from math import radians,cos,sin
import hashlib,sys,struct,base64,json,gzip,resource,os
from collections import Counter
import numpy as np
from estate import DB,model,GEOS,frame
from catalogue import ROOT,M,G,write_json,hash_of
from fabric import pbr,PAINT
WEB=ROOT/'plates'
TMP=ROOT/'tests'/'cpu'
for d in (M,WEB,TMP):d.mkdir(exist_ok=True,parents=True)
def pad4(s,byte=b'\x00'):
    return s+byte*((-len(s))%4)
class GLB:
    def __init__(self,k):
        self.name=k
        self.data=bytearray()
        self.names={}
        self.count=0
        self.skipped=0
        self.j=dict(asset=dict(generator='UCL Estates / analytic exterior plates',version='2.0',copyright='Map © OpenStreetMap contributors. Database ODbL 1.0. Contains Environment Agency LiDAR and OS data, OGL v3.'),scene=0,scenes=[dict(name=DB['sites'][k]['en'],nodes=[])],nodes=[],meshes=[],materials=[],buffers=[],bufferViews=[],accessors=[],extras=dict(site=k,frame=frame(k),edition='UCL22.1'))
    def material(self,k):
        if k in self.names:return self.names[k]
        f,metal,rough=pbr(k);n=len(self.j['materials'])
        self.j['materials'].append(dict(name='E22 · '+k,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=f+[1],metallicFactor=metal,roughnessFactor=rough)))
        self.names[k]=n
        return n
    def buffer(self,A,coord):
        assert A.flags.c_contiguous
        r=A.tobytes();i=len(self.j['bufferViews']);target=34962 if coord else 34963
        self.j['bufferViews'].append(dict(buffer=0,byteOffset=len(self.data),byteLength=len(r),target=target))
        self.data.extend(pad4(r))
        a=dict(bufferView=i,componentType=5126 if coord else (5123 if A.dtype.itemsize==2 else 5125),count=len(A),type='VEC3' if coord else 'SCALAR')
        if coord:a.update(min=A.min(axis=0).tolist(),max=A.max(axis=0).tolist())
        self.j['accessors'].append(a)
        return i
    def node(self,entry):
        n=len(self.j['nodes']);self.j['nodes'].append(entry)
        return n
    def branch(self,entry):
        e=DB['entries'][entry]
        root=self.node(dict(name=' · '.join(['+'.join(e['ids']),e['en']]),children=[],extras=dict(entry=entry,records=e['ids'],grade=e['grade'])))
        self.j['scenes'][0]['nodes'].append(root)
        return root
    def add(self,root,m,b,origin,theta,stream):
        x,y,z=origin;C,S=cos(radians(theta)),sin(radians(theta))
        slug=b['entry']
        label=('r' if b['osm']<0 else 'w')+str(abs(b['osm']))
        node=self.node(dict(name=label+' · '+b['style'],translation=[x,z,-y],children=[],extras=dict(osm=b['osm'],rhythm=b['levels'],reference_m=b['height'])))
        self.j['nodes'][root]['children'].append(node)
        minimum=np.full(3,np.inf);maximum=-minimum
        # One indexed primitive per finish, preserving flat normals at sharp edges.
        for title,part in m.parts.items():
            if not part:continue
            prim=[]
            for k,tri in part.items():
                A=np.frombuffer(tri,dtype='<f4').reshape(-1,3)
                B=np.empty_like(A)
                B[:,0]=C*A[:,0]-S*A[:,1];B[:,1]=A[:,2];B[:,2]=-S*A[:,0]-C*A[:,1]
                assert np.isfinite(B).all()
                AB=B[1::3]-B[0::3];AC=B[2::3]-B[0::3]
                valid=np.linalg.norm(np.cross(AB,AC),axis=1)>1.e-8
                if not np.all(valid):
                    self.skipped+=np.count_nonzero(~valid)
                    B=B.reshape(-1,9)[valid].reshape(-1,3)
                if len(B)==0:continue
                xyz=B[:,(0,2,1)]*[1,-1,1]+origin
                minimum=np.minimum(minimum,xyz.min(axis=0))
                maximum=np.maximum(maximum,xyz.max(axis=0))
                self.count+=len(B)//3
                if stream:
                    stream.write(struct.pack('<II',len(B)//3,int(PAINT[k],16)))
                    stream.write(np.ascontiguousarray(xyz,dtype='<f4').tobytes())
                positions,ix=np.unique(B.view('V12').ravel(),return_inverse=True)
                positions=positions.view('<f4').reshape(-1,3)
                ix=ix.astype('<u2' if len(positions)<65535 else '<u4').ravel()
                prim.append(dict(attributes=dict(POSITION=self.buffer(positions,True)),indices=self.buffer(ix,False),material=self.material(k),mode=4))
            if not prim:continue
            j=len(self.j['meshes'])
            self.j['meshes'].append(dict(name=label+' '+title,primitives=prim))
            sub=self.node(dict(name=title+' · '+slug,mesh=j))
            self.j['nodes'][node]['children'].append(sub)
        return minimum,maximum
    def save(self,path):
        self.j['buffers'].append(dict(byteLength=len(self.data)))
        a=pad4(json.dumps(self.j,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode(),b' ')
        with path.open('wb') as out:
            out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(a)+len(self.data),len(a),b'JSON'))
            out.write(a);out.write(struct.pack('<I4s',len(self.data),b'BIN\x00'));out.write(self.data)

def export(s,cpu=True):
    gl=GLB(s);CARD={};previous=None;stream=None
    for m,b,o,a,p in model(s):
        slug=b['entry']
        if slug!=previous:
            if stream:stream.close()
            if cpu:stream=(TMP/(slug+'.tri')).open('wb')
            assert slug not in CARD
            nr=gl.branch(slug)
            d=CARD[slug]=dict(root=nr,triangles=0,low=[1.e9]*3,high=[-1.e9]*3,objects=[])
            previous=slug
        old=gl.count
        lo,hi=gl.add(nr,m,b,o,a,stream)
        d.update(low=np.minimum(d['low'],lo).round(4).tolist(),high=np.maximum(d['high'],hi).round(4).tolist(),triangles=d['triangles']+int(gl.count-old))
        d['objects'].append(dict(osm=b['osm'],area_m2=round(p.area,4),base_m=o[2],reference_m=b['height'],rhythm=b['levels']))
    if stream:stream.close()
    path=M/(s+'.glb');gl.save(path)
    gz=gzip.compress(path.read_bytes(),compresslevel=7,mtime=0)
    # File URLs do not support arbitrary fetch(). Each plate contains only data
    # for the chosen campus. The WebGL layer and download link use the same GLB.
    (WEB/(s+'.js')).write_text('window.estatePlate("'+s+'","'+base64.b64encode(gz).decode()+'");\n',encoding='ascii')
    peak=int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576)
    print(s,len(CARD),gl.count,'triangles',int(gl.skipped),'degenerate input removed',peak,'MiB',flush=True)
    return dict(file=path.name,bytes=path.stat().st_size,sha256=hash_of(path),triangles=int(gl.count),parts=len(gl.j['meshes']),materials=len(gl.j['materials']),cards=CARD)
if __name__=='__main__':
    target=G/'model_index.json'
    ids=[s for s in sys.argv[1:]if not s.startswith('-')]
    items=json.loads(target.read_text()) if ids and target.exists()else{}
    for s in ids or DB['sites']:items[s]=export(s,'--no-plates' not in sys.argv)
    write_json(target,items)

