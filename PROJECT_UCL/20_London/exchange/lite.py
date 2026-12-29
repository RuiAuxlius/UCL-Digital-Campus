"""Mobile scale studies from the full, registered GLBs. Run after build.py.
Static architectural geometry only, without remote infill windows or props.
Routes and light-direction markers are separate optional overlays.
"""
from pathlib import Path
import os,sys,mmap,json,struct,argparse,hashlib,math,time,io,re
from collections import defaultdict,Counter
for k in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from build import OUT,D,R,trace,save_json
from exchange_glb import Part,registration,geo,metadata,EAST,A,json_bytes
from validate import verify

FOLDER=OUT/'Field'
IDENTITY=np.eye(4,dtype='f8')
RANGES={'East':(-360.,-360.,350.,310.),'Bloomsbury':(-450.,-652.,1010.,825.)}
EXCLUDED=('B25','L03','L04','L05','L06')
TREE=('Tilia •','Plane ·','Ginkgo ·','Catalpa ·','Camden · young','Tree ·','OPS | multi-stem','Stratford | tree','PG • cherry','PG • tree')
SEATS=('seat','bottle','book','lampshade','sketch','paper','cup','chair','journal','pitcher','tablet','clock','window box','canopy leaves','shelf contents','pencils','garden shrub')
SITE=('B01','B02','B04','B05','B06','B07','B08','B09','B10','B11','B12','B13','B14','B16','B20','B22','E02','E03')
# Spheres and leaves multiply quickly in imported scenes. Retain trunk locations
# and replace the full crown by a very low-sided ellipsoid of the measured span.
def crown(low,high):
    s=[(0.,.315,0.),(0.,.962,0.)];f=[]
    for y,r in ((.0,.028),(.338,.02),(.365,.643),(.622,1.),(.871,.682)):
        for j in range(6):
            a=j*math.pi/3.;s.append((math.cos(a)*r,y,math.sin(a)*r))
    for j in range(6):
        k=2+j;l=2+(j+1)%6
        for h in (0,2,3):
            m=k+h*6;n=l+h*6
            f.extend([(m,m+6,n),(n,m+6,n+6)])
        f.extend([(k+24,1,l+24),(k+12,l+12,0)])
    v=np.asarray(s);v[:,0]*=(high[0]-low[0])*.49;v[:,2]*=(high[2]-low[2])*.49
    v[:,1]=v[:,1]*(high[1]-low[1])+low[1]
    return v.astype('f4'),np.asarray(f,'i4')

def shaft():
    # The original 24-channel column has very narrow strips. Keep its actual
    # engineering profile and all twelve surveyed placements even at low detail.
    profile=[(.642,.142),(.622,.217),(.659,.26),(.568,.354),(.554,.416),(.61,.493),(.505,.585)]
    for t in (0.,.337,.69,1.):
        profile.append((.497-.087*t+.0185*math.sin(math.pi*t),.577+t*7.437))
    profile.extend([(.454,8.061),(.431,8.105),(.471,8.335),(.598,8.655),(.669,8.834),(.56,8.934),(.687,8.97),(.687,9.139)])
    n=48
    v=[];f=[]
    for i,(r,y) in enumerate(profile):
        for j in range(n):
            a=math.tau*j/n
            radius=r*(.936 if i in (8,9) and j%2==0 else 1.)
            v.append((radius*math.cos(a),y,-radius*math.sin(a)))
            if i:
                a0=(i-1)*n+j;a1=(i-1)*n+(j+1)%n
                f.extend([(a0,a1,a0+n),(a0+n,a1,a1+n)])
    return np.asarray(v,'f4'),np.asarray(f,'i4')

def compact(V,T):
    if not len(T):return None
    used=np.zeros(len(V),bool);used[T]=True
    if used.all():return V,T
    return V[used],(np.cumsum(used,dtype='i4')-1)[T]

def clean(V,T):
    i,j,k=T.T
    good=(i!=j)&(j!=k)&(i!=k)
    T=T[good]
    if not len(T):return None
    p=V[T[:,0]]
    cross=np.cross(V[T[:,1]]-p,V[T[:,2]]-p)
    return compact(V,T[np.einsum('ij,ij->i',cross,cross)>1.e-20])

def reduce_surface(V,T,key,critical):
    # Re-join UV seams to their original corners before selecting components.
    # Every survivor uses actual source coordinates. No bounding boxes replace buildings.
    boundaries=key.startswith('L')
    detail=key in SITE
    if boundaries or key=='E01':
        return clean(V,T)
    # Do not drop a patch simply because its tessellation contains small triangles.
    if len(V)<8:
        return clean(V,T) if np.linalg.norm(np.ptp(V,axis=0))>.45 else None
    if len(T)>=18:
        _,take,ii=np.unique(V.view('V12').ravel(),return_index=True,return_inverse=True)
        V=V[take];T=ii.ravel()[T].astype('i4')
    a,b,c=T.T
    e=np.concatenate((a,b,c));d=np.concatenate((b,c,a))
    graph=sp.csr_matrix((np.ones(len(e),'u1'),(e,d)),shape=(len(V),len(V)))
    n,labels=connected_components(graph,directed=False,return_labels=True)
    p=V[a];area=.5*np.linalg.norm(np.cross(V[b]-p,V[c]-p),axis=1)
    total=np.bincount(labels[a],area,minlength=n)
    max_area=np.zeros(n,'f4')
    np.maximum.at(max_area,labels[a],area)
    limit=.073 if critical else (.186 if detail else .286)
    keep=((total>=5.7*limit)&(max_area>limit*.12))|(max_area>=limit)
    # Thin plates retain both broad faces. The clipped, usually sub-50 mm rims
    # cut index count without shifting either architectural reference plane.
    allowed=keep[labels[a]]
    if len(T)>=12:
        narrow=(max_area[labels[a]]>limit)&(area<np.minimum(max_area[labels[a]]*.177,.031 if critical else .083))
        allowed&=~narrow
    allowed|=(total[labels[a]]>1.7)&(max_area[labels[a]]<=limit)
    if not allowed.any():return None
    T=T[allowed]
    if not len(T):return None
    V,T=compact(V,T)
    # Cluster only tightly tessellated shells. Preserve real corners by selecting
    # a source sample, and leave the low-density walls and tread edges alone.
    if len(T)>280 and np.mean(area)<.045:
        step=.129 if critical else .219 if detail else .276
        bins=np.floor(V/step+.5).astype('<i4')
        _,ix,ii=np.unique(bins.view('V12').ravel(),return_index=True,return_inverse=True)
        V=V[ix];T=ii.ravel()[T].astype('i4')
    return clean(V,T)

class Writer(Part):
    def __init__(self,site,title,code):
        super().__init__(None,'Bloomsbury',code,title)
        self.site=site;self.alphas={};self.refs=[]
        self.info['site']=site;self.info['axes']='glTF X,Y,Z = original local Blender X,Z,-Y. One metre per unit.'
        self.info['localToGlobalGlTF']=IDENTITY.ravel().tolist()
        if site=='East':
            self.info.update(wgs84OriginLonLat=EAST,localOriginLonLat=EAST,trueNorthGlTF=[0.,0.,-1.],
                             eastLocalToBloomsbury=registration('East').T.ravel().tolist())
    def start(self,name):
        self.refs.append(name)
        self.label=name;self.prims=[];self.layers=[[],[]];self.count=[0,0]
    def put(self,v,t,color):
        a=int(color[3]<.55)
        if len(v)>63000:
            for j in range(0,len(t),19000):
                sub=compact(v,t[j:j+19000])
                if sub:self.put(*sub,color)
            return
        if self.count[a]+len(v)>65535:self.flush(a)
        n=len(v)
        # 8-bit RGBA in linear colour space. Preserve dark hue distinctions.
        cols=np.empty((n,4),'u1');cols[:]=np.rint(np.clip(color,0,1)*255)
        self.layers[a].append((v,(t+self.count[a]).astype('<u2'),cols))
        self.count[a]+=n
    def flush(self,a):
        if not self.layers[a]:return
        v,t,cols=[np.concatenate(q) for q in zip(*self.layers[a])]
        attrs={'POSITION':self.accessor(v.astype('<f4'),True)}
        i=self.blob(memoryview(cols).cast('B'),34962)
        attrs['COLOR_0']=self.add('accessors',dict(bufferView=i,count=len(cols),type='VEC4',componentType=5121,normalized=True))
        if a not in self.alphas:
            m=dict(name='Clear screen' if a else 'Survey swatches',doubleSided=True,
                pbrMetallicRoughness=dict(baseColorFactor=[1.,1.,1.,1.],metallicFactor=0.,roughnessFactor=.23 if a else .726))
            if a:m.update(alphaMode='BLEND')
            self.alphas[a]=self.add('materials',m)
        self.prims.append(dict(attributes=attrs,indices=self.accessor(t.ravel()),material=self.alphas[a]))
        self.stats.update(vertices=len(v),triangles=len(t))
        self.layers[a].clear();self.count[a]=0
    def end(self,parent=0,extra=None):
        self.flush(0);self.flush(1)
        if not self.prims:
            self.refs.pop();return
        m=self.add('meshes',dict(name=self.label,primitives=self.prims))
        n=self.node(self.label,parent,mesh=m)
        if extra:self.doc['nodes'][n]['extras']=extra
    def finish(self,out):
        out.mkdir(exist_ok=True,parents=True)
        path=out/(self.key+'.glb');temp=path.with_suffix('.partial')
        self.doc['buffers']=[dict(byteLength=self.buffer.tell())]
        self.info.update(collections=self.refs,counters=dict(self.stats),fallbackColours=[])
        self.write(temp)
        report=verify(temp);temp.replace(path)
        trace('Verified',self.key,report['triangles'],'triangles, %.1f MB'%(report['bytes']/1e6))
        return dict(file=path.name,**report)

def in_frame(V,site):
    x,y,u,v=RANGES[site]
    return (V[...,0]>=x)&(V[...,0]<=u)&(V[...,2]>=-v)&(V[...,2]<=-y)

def parse(buf,site,key,name,writer):
    j=struct.unpack_from('<I',buf,12)[0]
    doc=json.loads(buf[20:20+j]);offset=28+j
    matrices=defaultdict(list)
    def walk(i,parent,depth):
        item=doc['nodes'][i];mat=parent
        # Keep the independent local campus grid for sub-centimetre import stability.
        if depth and 'matrix' in item:mat=parent@np.asarray(item['matrix']).reshape(4,4).T
        if 'mesh' in item:matrices[item['mesh']].append(mat)
        for child in item.get('children',()):walk(child,mat,depth+1)
    for i in doc['scenes'][0]['nodes']:walk(i,IDENTITY,0)
    def get(i):
        a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
        kind={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
        cols=1 if a['type']=='SCALAR' else 3
        return np.frombuffer(buf,kind,count=a['count']*cols,offset=offset+b['byteOffset']).reshape(-1,3)
    writer.start(name)
    audit=Counter()
    def add(v,t,col,mats):
        for mat in mats:
            if mat is IDENTITY:w=v
            else:w=(v@mat[:3,:3].T+mat[:3,3]).astype('<f4')
            # Clip the broad urban context only. Keep whole individual triangles at the seam.
            if key.startswith('L') or key in ('B23','B24','E01'):
                mask=in_frame(w,site)
                if not mask.all():
                    clipped=compact(w,t[mask[t].any(axis=1)])
                    if clipped:writer.put(*clipped,col)
                    continue
            tri=t[:,[0,2,1]] if mat is not IDENTITY and np.linalg.det(mat[:3,:3])<0 else t
            valid=clean(w,tri) if mat is not IDENTITY else (w,tri)
            if valid:writer.put(*valid,col)
    for im,uses in matrices.items():
        m=doc['meshes'][im];nm=m['name'];low=nm.lower()
        inst=any(u is not IDENTITY for u in uses)
        if key=='B01' and nm.startswith('W01 · Corinthian order'):
            add(*shaft(),[.559,.512,.432,1.],uses)
        if inst and nm.startswith(TREE):
            pos=[doc['accessors'][p['attributes']['POSITION']] for p in m['primitives']]
            minimum=np.min([p['min'] for p in pos],axis=0);maximum=np.max([p['max'] for p in pos],axis=0)
            tree=crown(minimum,maximum)
            shade=((sum(ord(c) for c in nm)%5)-2)*.013
            add(tree[0],tree[1].reshape(6,8,3)[:,2:].reshape(-1,3),[.127+shade,.182+shade,.072+shade*.671,1.],uses)
            add(tree[0],tree[1].reshape(6,8,3)[:,:2].reshape(-1,3),[.114,.085,.064,1.],uses);continue
        if inst and (any(q in low for q in SEATS) or 'cycle ' in low or 'bench' in low):continue
        if inst and len(uses)>90 and not any(q in low for q in ('window','frame','wall','column','sash','stair','tread','desk')):continue
        critical=any(w in low for w in ('stair','steps','flight','threshold','floor','walk','ramp','deck','gate','bridge','cloister','door','pavement','passage','corridor','paving','corinthian'))
        for pr in m['primitives']:
            if pr.get('extras',{}).get('type')=='inscription':continue
            mat=doc['materials'][pr['material']]
            material=mat['name'].lower()
            if any(x in material for x in ('pollen','petal','leaf','grassblade','blade','twig','groundcover','pgseed','pgbloom','pgflower')):continue
            if material in ('mgbar','drip','litter','pebblegrey','pebblesepia','dust','mulch'):continue
            if key=='E01':
                if ('distant neighbourhood' in low and material in ('glass','darkglass','glow')) or material in ('ukelp','eorbit'):continue
                if 'waterways' in low and material=='eiron':continue
            if key=='E02' and ('trēow' in low or 'tension' in low):continue
            if key=='E03' and 'rounded glazing' in low and material in ('psburgundy','pscrimson','pswhite'):continue
            col=list(mat['pbrMetallicRoughness']['baseColorFactor'])
            if col[3]>=.55:col[3]=1.
            v=get(pr['attributes']['POSITION']);t=get(pr['indices']).astype('i4')
            if mat['name']=='uBlueMarble':
                col=[.045,.193,.55,1.]
            if inst and not critical and np.max(np.ptp(v,axis=0))<.66:continue
            protect=key=='B01' and (material.startswith('crfield') or 'bicentenary freestanding' in low or material in ('crskirt','crcone') or 'portland lantern' in low or 'scamillus' in str(pr.get('extras',{})).lower())
            if key=='B01' and nm.startswith('W01 · Corinthian order') and not protect:continue
            out=clean(v,t) if protect else reduce_surface(v,t,key,critical)
            if out:
                audit[nm+' / '+material]+=len(out[1])*len(uses)
                add(*out,col,uses)
    if os.environ.get('LITE_STATS'):print(audit.most_common(12))
    writer.end(extra=dict(source=key,description='Scale model, fine fittings omitted.'))
    trace(key,writer.stats['triangles'],'triangles total')

def model(site,assets,out):
    writer=Writer(site,site+' · scale study',site+'_Study')
    source={}
    for path in assets:
        key=path.name.split('_')[0]
        if key in EXCLUDED:continue
        with open(path,'rb')as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)as buf:
            source[key]=hashlib.sha256(buf).hexdigest()
            parse(buf,site,key,path.stem,writer)
    writer.info.update(sourceSHA256=source,contextLimitXY=RANGES[site],
             quality='Simplified static scale proxy. Disconnected detail and small surfaces removed. Flattened repeats. Approximate canopies. Not a measurement or routing model.')
    return writer.finish(out)


PAINT={'Cold':[.012,.456,.69,1.],'Warm':[.925,.196,.085,1.],'Study':[.495,.12,.79,1.],
       'Garden':[.083,.542,.178,1.],'Reference':[.051,.056,.066,1.],'Light':[1.,.613,.059,1.]}

def tube(a,b,r0,r1,n=5):
    axis=b-a
    if np.linalg.norm(axis)<.0005:return
    axis=axis/np.linalg.norm(axis)
    side=np.cross(axis,[0.,0.,1.] if abs(axis[2])<.96 else [1.,0.,0.])
    side/=np.linalg.norm(side)
    lift=np.cross(axis,side)
    t=np.arange(n)*math.tau/n
    ring=np.cos(t)[:,None]*side+np.sin(t)[:,None]*lift
    v=np.concatenate([a+r0*ring,b+r1*ring])
    f=geo.ends(n);tris=[(face[0],face[i],face[i+1]) for face in f for i in range(1,len(face)-1)]
    return (v@A.T).astype('<f4'),np.array(tris,'i4')

def guides(site,report,out):
    w=Writer(site,site+' · survey overlays',site+'_Guides')
    data=json.loads(report.read_text())
    paths=w.node('01 · Camera paths · control points in order',0)
    sources=w.node('02 · Area light aiming guides',0)
    tick=w.node('03 · North and 5 m reference',0)
    def line(u,v,width,col,end=None):
        tri=tube(np.array(u,'f8'),np.array(v,'f8'),width,end if end else width)
        if tri is not None:w.put(*tri,PAINT[col])
    def arrow(p,q,s,col):
        b=q-p
        if np.linalg.norm(b)<.002:return
        base=q-b*(s*.364/np.linalg.norm(b))
        line(p,base,.023*s,col)
        line(base,q,.102*s,col,.006*s)
    for key,pts in data['routes'].items():
        extra=data.get('tracks',{}).get(key,{})
        number=str(extra.get('id','—'))
        w.start('Route '+number+' · '+key)
        low=key.lower()
        colour='Study' if any(q in low for q in ('library','law','study','grid','donaldson','academic','lecture')) else 'Garden' if any(q in low for q in ('garden','square','terrace','bridge','park')) else 'Cold'
        total=0.;next_mark=1.5
        for a,b in zip(pts,pts[1:]):
            middle=np.asarray(a[:3]);end=np.asarray(b[:3]);d=np.linalg.norm(end-middle)
            if d<.001:continue
            line(middle,end,.036,colour)
            while total+d>next_mark:
                mid=middle+(next_mark-total)*(end-middle)/d
                line(mid-.242*(end-middle)/d,mid,.081,colour,.004)
                next_mark+=5.
            total+=d
        start=np.asarray(pts[0][:3]);end=np.asarray(pts[-1][:3])
        line(start-[0,0,.13],start+[0,0,.13],.069,'Warm')
        line(end-[0,0,.10],end+[0,0,.10],.071,'Garden')
        w.end(paths,dict(controlPoints=len(pts),polylineMetres=round(total,4),placement='Camera eye, unsmoothed',**extra))
    by_room=defaultdict(list)
    for name,xyz,watts,sx,sy,target,colour,key in data['lighting']:
        by_room[key.split(' / ')[0]].append((name,xyz,watts,sx,sy,target,colour))
    for group,rows in sorted(by_room.items()):
        w.start('Area · '+group)
        for name,xyz,watts,sx,sy,target,colour in rows:
            p=np.array(xyz,'f8');u=np.array(target)-p;d=np.linalg.norm(u)
            if d<.001:continue
            arrow(p,p+u*(min(1.04,d*.84)/d),min(.738,d*.516),'Light')
        w.end(sources,dict(fittingCount=len(rows),mode='Symbols, not light sources'))
    w.start('N · 5 m · one-metre divisions')
    p=np.array((0.,0.,0.)) if site=='East' else np.array((0.,0.,.04))
    # The bar is a visual scale reference at the origin, independent of any surveyed feature.
    north=np.array([0.,1.,0.]) if site=='East' else np.array([-.82609829450,.56352604894,0.])
    arrow(p,p+3.*north,1.4,'Warm')
    for i in range(5):
        line(p+[i,0.,0.],p+[i+1,0.,0.],.042,'Cold' if i%2 else 'Reference')
        line(p+[i,-.098,0.],p+[i,.098,0.],.022,'Reference')
    line(p+[5.,-.098,0.],p+[5.,.098,0.],.022,'Reference')
    w.end(tick,dict(lengthM=5.,north=tuple(north),coordinates='Local Blender XY in metres'))
    w.info.update(source=data['name'],ledgerSHA256=hashlib.sha256(report.read_bytes()).hexdigest(),
        routeGroups=len(data['routes']),lightMarkers=len(data['lighting']),
        quality='Separate schematic overlay. Unsmoothed control polylines at eye height. Light markers indicate aim only.')
    return w.finish(out)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('site',choices=['east','west'])
    p.add_argument('--master',type=Path,help='Western studio.py ledger, required for west')
    p.add_argument('--source',type=Path,default=OUT)
    p.add_argument('--out',type=Path,default=FOLDER)
    a=p.parse_args()
    site='East' if a.site=='east' else 'Bloomsbury'
    report=D/'east/logs/UCL_East_002.json' if a.site=='east' else a.master
    if not report or not report.is_file():p.error('Pass --master followed by a valid report.')
    q=json.loads((a.source/'index.json').read_text())
    paths=[]
    for entry in q['parts']:
        if entry['site']!=site:continue
        path=a.source/entry['file']
        with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==entry['sha256']
        paths.append(path)
    if len(paths)!=(3 if site=='East' else 31):raise ValueError('Complete registered source set required.')
    records=[model(site,paths,a.out),guides(site,report,a.out)]
    manifest=a.out/'index.json'
    existing=json.loads(manifest.read_text())['parts'] if manifest.is_file() else []
    records=sorted([e for e in existing if e['site']!=site]+records,key=lambda r:r['part'])
    save_json(manifest,dict(metresPerUnit=1,independentOrigins=True,
        registration='Apply localEastToGlobalGlTF to each East root to register to the Bloomsbury master.',
        localEastToGlobalGlTF=registration('East').T.ravel().tolist(),parts=records))
if __name__=='__main__':main()

