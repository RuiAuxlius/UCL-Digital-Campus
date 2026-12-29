"""Standalone structural and numeric verification of the London exchange files.
No Blender, writer, scene modules, or external network resources needed.
"""
import argparse, hashlib, json, mmap, struct, io
from collections import Counter
from pathlib import Path
from PIL import Image
import numpy as np

OUT=Path(__file__).resolve().parents[2]/'17_Exports'/'London'

def scan(doc,buf,offset):
    assert doc['asset']['version']=='2.0'
    assert not doc.get('extensionsRequired')
    assert doc['buffers']==[{'byteLength':len(buf)-offset}]
    extras=doc['asset']['extras'];assert extras['metresPerUnit']==1
    axes=np.eye(4)
    views=doc['bufferViews']
    prev=0
    for v in views:
        a,b=v['byteOffset'],v['byteLength']
        assert v['buffer']==0 and a%4==0 and 0<=a-prev<=3 and b>0 and a+b<=len(buf)-offset
        prev=a+b
    assert prev<=len(buf)-offset<=prev+3
    refs=Counter()
    for img in doc.get('images',()):
        assert 'uri' not in img and img['mimeType']=='image/jpeg'
        v=views[img['bufferView']];p=offset+v['byteOffset']
        with Image.open(io.BytesIO(buf[p:p+v['byteLength']])) as im:
            im.load();assert im.mode=='RGB' and min(im.size)>0
    for tex in doc.get('textures',()):
        assert tex['source']<len(doc['images'])
    for material in doc['materials']:
        p=material['pbrMetallicRoughness']
        assert all(0<=v<=1 for v in [*p['baseColorFactor'],p['roughnessFactor'],p['metallicFactor'],*material.get('emissiveFactor',[])])
        for t in ('baseColorTexture','metallicRoughnessTexture'):
            if t in p:assert 0<=p[t]['index']<len(doc['textures'])
    def read(i,key):
        refs[i]+=1
        a=doc['accessors'][i];v=views[a['bufferView']]
        n=a['count'];cols={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        assert n>0 and v['byteLength']==n*cols*np.dtype(dtype).itemsize
        arr=np.frombuffer(buf,dtype=dtype,count=n*cols,offset=offset+v['byteOffset']).reshape(n,cols)
        if key=='COLOR_0':
            assert dtype=='u1' and cols==4 and v['target']==34962 and a['normalized']
            return arr
        if key=='INDEX':
            assert v['target']==34963 and cols==1 and dtype[1]=='u' and n%3==0
            assert arr.max()<np.iinfo(dtype).max
            return arr.reshape(-1,3)
        assert dtype=='<f4' and v['target']==34962 and np.isfinite(arr).all()
        if key=='POSITION':
            assert cols==3 and np.all(np.asarray(a['min'])==arr.min(0)) and np.all(np.asarray(a['max'])==arr.max(0))
        elif key=='NORMAL':
            assert cols==3 and np.max(abs(np.einsum('ij,ij->i',arr,arr)-1))<.0001
        else:assert key=='TEXCOORD_0' and cols==2
        return arr
    n_tri=n_vert=primitives=0
    bounds=[];tri=[]
    for mesh in doc['meshes']:
        low=np.full(3,np.inf);high=-low
        n=0
        assert mesh['primitives']
        for primitive in mesh['primitives']:
            assert primitive.get('mode',4)==4 and 0<=primitive['material']<len(doc['materials'])
            attrs={k:read(i,k) for k,i in primitive['attributes'].items()}
            v=attrs['POSITION'];assert all(len(a)==len(v) for a in attrs.values())
            if 'baseColorTexture' in doc['materials'][primitive['material']]['pbrMetallicRoughness']:
                assert 'TEXCOORD_0' in attrs
            faces=read(primitive['indices'],'INDEX')
            assert faces.max()<len(v)
            # Cross products are evaluated in bounded blocks, including very large civic terrain batches.
            for start in range(0,len(faces),40000):
                i,j,k=faces[start:start+40000].T
                a=v[i].astype('f8');b=v[j]-a;c=v[k]-a
                u=np.cross(b,c)
                assert (np.einsum('ij,ij->i',u,u)>0).all(),mesh['name']
            low=np.minimum(low,v.min(0));high=np.maximum(high,v.max(0))
            n+=len(faces);n_vert+=len(v);primitives+=1
        bounds.append(((low+high)/2,(high-low)/2))
        tri.append(n);n_tri+=n
    assert len(refs)==len(doc['accessors']) and n_tri==extras['counters']['triangles'] and n_vert==extras['counters']['vertices']
    nodes=doc['nodes'];used=set();meshes=Counter()
    info=Counter();low=np.full(3,np.inf);high=-low
    def visit(i,parent,depth):
        nonlocal low,high
        assert i not in used and 0<=i<len(nodes)
        used.add(i)
        node=nodes[i];M=parent
        if 'matrix' in node:
            local=np.asarray(node['matrix'],dtype='f8').reshape(4,4).T
            assert np.isfinite(local).all() and np.all(local[3]==[0,0,0,1])
            check=local[:3,:3];C=check/np.linalg.norm(check,axis=0)
            assert abs(C.T@C-np.eye(3)).max()<.0001,(i,node['name'])
            M=parent@local
        if depth==0:
            assert np.allclose(M,np.array(extras['localToGlobalGlTF']).reshape(4,4).T,atol=1e-9)
        if 'mesh' in node:
            k=node['mesh'];assert 0<=k<len(bounds)
            meshes[k]+=1
            centre,radius=bounds[k]
            c=M[:3,:3]@centre+M[:3,3];r=abs(M[:3,:3])@radius
            low=np.minimum(low,c-r);high=np.maximum(high,c+r)
            info['placedTriangles']+=tri[k]
        info['depth']=max(info['depth'],depth)
        for child in node.get('children',[]):visit(child,M,depth+1)
    for root in doc['scenes'][doc['scene']]['nodes']:visit(root,axes,0)
    assert len(used)==len(nodes) and len(meshes)==len(bounds)
    assert np.isfinite(low).all() and np.isfinite(high).all()
    if 'showcase' in extras:
        import showcase
        code=extras['part'].split('_',1)[0]
        info['showcase']=showcase.verify(doc,code,extras['showcase'])
    return dict(site=extras['site'],part=extras['part'],title=extras['title'],bytes=len(buf),
                sha256=hashlib.sha256(buf).hexdigest(),collections=extras['collections'],
                boundsGlTF=[low.round(4).tolist(),high.round(4).tolist()],
                meshes=len(meshes),nodes=len(used),sharedMeshes=sum(1 for k in meshes if meshes[k]>1),
                materials=len(doc['materials']),images=len(doc.get('images',[])),primitives=primitives,
                fallbackColours=extras['fallbackColours'],**info,**extras['counters'])

def verify(path):
    with open(path,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as buf:
        magic,version,n,j,m=struct.unpack_from('<4sIIII',buf)
        assert magic==b'glTF' and version==2 and n==len(buf) and j%4==0 and m==0x4e4f534a
        doc=json.loads(buf[20:20+j])
        b,c=struct.unpack_from('<II',buf,20+j)
        assert b%4==0 and c==0x004e4942 and j+b+28==len(buf)
        try:result=scan(doc,buf,j+28)
        except Exception as e:
            # Release all memory views before closing the mmap on validation failure.
            raise RuntimeError(str(path)+' · '+type(e).__name__+' '+str(e)) from None
        return result

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('paths',nargs='*',type=Path)
    a=ap.parse_args()
    if not a.paths:
        data=json.loads((OUT/'index.json').read_text())
        targets={OUT/q['file']:q for q in data['parts']}
        assert set(OUT.glob('*.glb'))==set(targets)
    else:targets={p:None for p in a.paths}
    for path,record in targets.items():
        report=verify(path)
        if record:assert report=={k:v for k,v in record.items() if k!='file'},path
        print('OK',path.name,report['triangles'],'stored triangles,',report['placedTriangles'],'placed',flush=True)
    print('Verified',len(targets),'GLB files.')
if __name__=='__main__':main()

