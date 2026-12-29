"""Read public EA 1 m composite elevations, EPSG:27700.
Commands: python tools/lidar.py fetch [site] downloads named crops in series.
Cached central rasters from the preceding volume are opened read-only.
"""
from pathlib import Path
from functools import lru_cache
import json,sys,hashlib,math,time
import numpy as np
from PIL import Image
import pyproj
ROOT=Path(__file__).resolve().parents[1]
S=ROOT/'sources'
D=ROOT.parent/'20_London'/'survey'
T=S/'lidar'
proj=pyproj.Transformer.from_pipeline(f'+proj=pipeline +step +proj=unitconvert +xy_in=deg +xy_out=rad +step +inv +proj=hgridshift +grids="{D/"OSTN15.tif"}" +step +proj=tmerc +lat_0=49 +lon_0=-2 +k=0.9996012717 +x_0=400000 +y_0=-100000 +ellps=airy')
def crops():
    for line in (S/'crops.txt').read_text().splitlines():
        if not line or line.startswith('#'):continue
        name,*b=line.split()
        yield name,tuple(map(int,b))

def fetch(selection):
    import requests
    T.mkdir(exist_ok=True)
    budget=59_000_000-sum(p.stat().st_size for p in T.glob('*.tif'))
    for name,(e,n,E,N) in crops():
        if selection and name not in selection:continue
        for kind in ('dsm','dtm'):
            p=T/(name+'_'+kind+'.tif')
            if p.exists():continue
            if budget<2_100_000:raise SystemExit("Fetch limit reached")
            base=json.loads((D/(kind+'.source.json')).read_text())['url'].split('&subset=')[0]
            u=base+'&subset=E(%d,%d)&subset=N(%d,%d)'%(e,E,n,N)
            with requests.get(u,timeout=45,stream=True) as r:
                r.raise_for_status()
                data=r.raw.read(2_100_000)
            if data[:2] not in (b'II',b'MM') or len(data)>=2_100_000:raise ValueError(data[:400])
            p.write_bytes(data)
            budget-=len(data)
            info=dict(url=u,bounds=(e,n,E,N),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
            with Image.open(p) as im:
                print(p.name,im.size,len(data),im.tag_v2.get(34264,())[:8],flush=True)
                assert im.size==(E-e,N-n)
            p.with_suffix('.json').write_text(json.dumps(info,indent=2))
            time.sleep(2.1)

if __name__=='__main__':
    if sys.argv[1]=='fetch':fetch(sys.argv[2:])



def index():
    for name,box in [('centre',(528120,180800,531120,183800)),*crops()]:
        entries=[]
        for kind in ('dsm','dtm'):
            f=D/(kind+'.tif') if name=='centre' else T/(name+'_'+kind+'.tif')
            g=f.with_suffix('.source.json' if name=='centre' else '.json')
            if not g.exists():continue
            src=json.loads(g.read_text())
            assert tuple(src['bounds'])==box
            with f.open('rb') as h:
                if hashlib.file_digest(h,'sha256').hexdigest()!=src['sha256']:raise ValueError(f)
            entries.append((f,src))
        if len(entries)==2:yield name,box,entries

@lru_cache(maxsize=3)
def tile(file,i):
    # TIFFs with a positive 512x512-block stride, uncompressed 32-bit samples.
    # Read a single 1 MiB block instead of decoding the complete central grid.
    with Image.open(file) as im:
        t=im.tag_v2
        assert t[259]==1 and t[339]==(3,) and t[325][i]==t[322]*t[323]*4
        offset=t[324][i]
        shape=(t[323],t[322])
    with file.open('rb') as f:
        endian='<f4' if f.read(2)==b'II' else '>f4'
        f.seek(offset)
        return np.frombuffer(f.read(math.prod(shape)*4),dtype=endian).reshape(shape)
def crop(file,x,y,w,h):
    with Image.open(file) as im:
        tw,th=im.tag_v2[322],im.tag_v2[323]
        assert 0<=x<x+w<=im.width and 0<=y<y+h<=im.height
        n=(im.width+tw-1)//tw
    a=np.empty((h,w),np.float32)
    for j in range(y//th,(y+h-1)//th+1):
        for i in range(x//tw,(x+w-1)//tw+1):
            b=tile(file,j*n+i)
            u0,u1=max(x,i*tw),min(x+w,i*tw+tw)
            v0,v1=max(y,j*th),min(y+h,j*th+th)
            a[v0-y:v1-y,u0-x:u1-x]=b[v0-j*th:v1-j*th,u0-i*tw:u1-i*tw]
    return a
def samples(poly):
    """1 m samples at cell centres in the National Grid and ground DM.
    Returns *relative* relief, never an absolute vertical datum for the mesh.
    """
    from shapely.ops import transform
    import shapely as shp
    p=transform(proj.transform,poly)
    a,b,c,d=p.bounds
    for name,((e,n,E,N),both) in sources().items():
        if e+1<=a<=c<=E-1 and n+1<=b<=d<=N-1:break
    else:return None
    e0,n1=math.floor(a)-1,math.ceil(d)+1
    w,h=math.ceil(c)+1-e0,n1-math.floor(b)+1
    assert w*h<=300000
    dsm,dtm=[crop(f,e0-e,N-n1,w,h) for f,s in both]
    eroded=p.buffer(-1.12)
    if eroded.area<max(24,.3*p.area):eroded=p.buffer(-.38)
    xx,yy=np.meshgrid(e0+.5+np.arange(w),n1-.5-np.arange(h))
    mask=shp.contains_xy(eroded,xx,yy)
    valid=mask&np.isfinite(dsm)&np.isfinite(dtm)&(dsm>=-4)&(dtm>=-4)&(dtm<160)&(dsm-dtm>1.6)&(dsm-dtm<300)
    a=dsm[valid];b=dtm[valid]
    stats=dict(tile=name,cells=len(a),inside=int(mask.sum()),coverage=round(len(a)/max(int(mask.sum()),1),3))
    if len(a)>5:
        stats['groundODN']=float(round(float(np.median(b)),2))
        qs=[5,10,25,50,65,75,85,90,95,99,100]
        for q,val in zip(qs,np.percentile(a-b,qs)):
            stats['h'+str(q)]=float(round(float(val),2))
    return stats,(xx[valid],yy[valid],a-b)
@lru_cache(maxsize=1)
def sources():return {k:(e,b) for k,e,b in index()}

