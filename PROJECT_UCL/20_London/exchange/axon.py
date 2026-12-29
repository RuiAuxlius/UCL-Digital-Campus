"""Geometry-only proof views. Read the stored GLB with a compact CPU z-buffer.
Run outside Blender with the project venv. C compiler required for this optional check.
"""
from pathlib import Path
from collections import defaultdict
import os,sys,ctypes as c,subprocess,tempfile,io,hashlib,json,struct,mmap,argparse,math
os.environ['VECLIB_MAXIMUM_THREADS']=os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from PIL import Image
from validate import OUT,verify

HERE=Path(__file__).resolve().parent
def renderer():
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'axon.so'
        subprocess.run(['cc','-O3','-std=c11','-fPIC','-dynamiclib' if sys.platform=='darwin' else '-shared',str(HERE/'axon.c'),'-o',str(target)],check=True)
        lib=c.CDLL(str(target))
    I,P=c.c_int,c.c_void_p
    lib.draw.argtypes=[I,I,P,P,I,P,I,P,P,I,P,P,I,I,P,P]
    lib.draw.restype=I
    lib.resolve.argtypes=[I,I,P,P,P,P,P]
    lib.resolve.restype=None
    return lib

class Diagram:
    def __init__(self,lib,w=1040,h=780):
        self.lib=lib;self.w=w;self.h=h
        self.z=np.full((2,h,w),-1.e12,dtype='f4')
        self.image=np.zeros((2,h,w,4),dtype='f4')
        self.tris=0
    def read(self,path,view=(.65,.62,1),zoom=None,frame=None):
        # Only accept the exact constrained GLB layout checked by the project verifier.
        valid=verify(path)
        with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as buf:
            j=struct.unpack_from('<I',buf,12)[0]
            doc=json.loads(buf[20:20+j]);offset=j+28
            self.arrays(doc,buf,offset,view,zoom,frame,valid['boundsGlTF'])
        return valid
    def arrays(self,doc,buf,offset,view,zoom,frame,bounds):
        def vector(v):
            return np.asarray(v,dtype='f8')/np.linalg.norm(v)
        front=vector(view);right=vector(np.cross([0.,1.,0.],front));down=np.cross(right,front)
        axes=np.stack([right,down,front])
        low,high=np.asarray(bounds)
        centre=np.asarray(frame) if frame is not None else (low+high)/2.
        width,height,_=np.abs(axes)@(high-low)
        k=self.w/zoom if zoom else .93*min(self.w/max(width,.001),self.h/max(height,.001))
        proj=np.eye(4);proj[:3,:3]=axes*k
        proj[:3,3]=[self.w*.5,self.h*.5,0.]-axes@centre*k
        self.projection=proj.copy()
        uses=defaultdict(list)
        def traverse(i,parent):
            obj=doc['nodes'][i];M=parent
            if 'matrix' in obj:M=parent@np.asarray(obj['matrix']).reshape(4,4).T
            if 'mesh' in obj:uses[obj['mesh']].append(M[:3])
            for j in obj.get('children',()):traverse(j,M)
        for i in doc['scenes'][0]['nodes']:traverse(i,proj)
        def array(a):
            ac=doc['accessors'][a];v=doc['bufferViews'][ac['bufferView']]
            kind={5121:'u1',5126:'<f4',5125:'<u4',5123:'<u2'}[ac['componentType']]
            cols={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[ac['type']]
            return np.frombuffer(buf,kind,count=ac['count']*cols,offset=offset+v['byteOffset']).reshape(-1,cols)
        pix={}
        for i,tex in enumerate(doc.get('textures',())):
            im=doc['images'][tex['source']];vw=doc['bufferViews'][im['bufferView']]
            p=offset+vw['byteOffset']
            if 'Rough' in tex['name']:continue
            with Image.open(io.BytesIO(buf[p:p+vw['byteLength']])) as im:
                pix[i]=np.ascontiguousarray(im.convert('RGB'))
        def ptr(a):return a.ctypes.data if a is not None else None
        for i,mats in uses.items():
            mat=np.ascontiguousarray(mats,dtype='f4')
            for pr in doc['meshes'][i]['primitives']:
                attrs=pr['attributes'];pbr=doc['materials'][pr['material']]['pbrMetallicRoughness']
                v=array(attrs['POSITION'])
                tri=np.ascontiguousarray(array(pr['indices']).reshape(-1,3),dtype='u4')
                rgba=np.array(pbr['baseColorFactor'],'f4');rgba[:3]=rgba[:3]**(1./2.2)
                colours=array(attrs['COLOR_0']) if 'COLOR_0' in attrs else None
                lay=int(doc['materials'][pr['material']].get('alphaMode')=='BLEND')
                tw=th=0;uv=im=None
                if 'baseColorTexture' in pbr:
                    im=pix[pbr['baseColorTexture']['index']]
                    th,tw=im.shape[:2];uv=array(attrs['TEXCOORD_0'])
                self.tris+=len(tri)*len(mat)
                status=self.lib.draw(self.w,self.h,ptr(self.z[lay]),ptr(self.image[lay]),len(mat),ptr(mat),
                    len(v),ptr(v),ptr(uv),len(tri),ptr(tri),ptr(rgba),tw,th,ptr(im),ptr(colours))
                if status:raise MemoryError('Cannot transform batch')
    def picture(self,reduce=2):
        rgb=np.empty((self.h,self.w,3),'u1')
        self.lib.resolve(self.w,self.h,self.z[0].ctypes.data,self.image[0].ctypes.data,
                         self.z[1].ctypes.data,self.image[1].ctypes.data,rgb.ctypes.data)
        a=Image.fromarray(rgb)
        if reduce>1:a=a.resize((self.w//reduce,self.h//reduce),Image.Resampling.LANCZOS)
        return a

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('paths',nargs='+',type=Path)
    p.add_argument('--output',type=Path,default=HERE)
    p.add_argument('--frame',type=float,nargs=3)
    p.add_argument('--view',type=float,nargs=3,default=(.65,.62,1.))
    p.add_argument('--extent',type=float)
    p.add_argument('--width',type=int,default=880)
    a=p.parse_args()
    a.output.mkdir(exist_ok=True,parents=True);lib=renderer()
    for path in a.paths:
        d=Diagram(lib,a.width*2,int(a.width*1.45))
        facts=d.read(path,a.view,a.extent,a.frame)
        assert facts['placedTriangles']==d.tris
        im=d.picture()
        target=a.output/(path.stem+'.png')
        im.save(target,optimize=True)
        print(target,d.tris,flush=True)
if __name__=='__main__':main()

