"""Cruciform • the facing walls of shot 16. CPU projection + swept clearance.
Uses tools/peacegarden_cpu.c via the same thin ctypes interface as union_forum_qa.
No application or .blend files. Standalone on macOS project environment.
"""
import os,sys,json,re,argparse,resource,math,gc
from pathlib import Path
class NoHost:
    def find_spec(self,fullname,*args):
        if fullname.split('.')[0] in ('bpy','Metal','bmesh'):raise RuntimeError(fullname)
sys.meta_path.insert(0,NoHost())
D=Path(__file__).resolve().parents[1]
T=D/'tests';R=D.parent
sys.path[:0]=[str(T),str(D/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
from union_forum_qa import optics,geometry,Vec,Counter,Image,np,c,reel
import campus_api as api,geo,cruciform_detail as cru,cruciform_hub as hub
def rss():return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(2**20 if sys.platform=='darwin'else 1024),1)
def load(delta,foyer=False):
    import cruciform as old,cruciform_lodge as lodge
    orig_roof=old.roof;orig_courts=lodge.courts;orig_portico=lodge.portico
    api.begin([hub,cru])
    if not delta:
        old.roof=orig_roof;lodge.courts=orig_courts;lodge.portico=orig_portico
        def baseline(group,name,m,center,bounds):
            return name not in ('Dormer cheeks','Terracotta courses','UCH | attic') and cru.omit(group,name,m,center,bounds)
        api.OMIT[api.OMIT.index(cru.omit)]=baseline
    for k,orig in (('mesh',api._orig),('instance',api._inst),('label',api._text)):
        if getattr(old,k,None)is orig:setattr(old,k,getattr(geo,k))
    old.library()
    g={q['id']:q['xy']for q in json.loads((R/'02_GIS/campus_context.json').read_text())['polygons']}
    old.ward_block(g,True)
    api.finish()
    import cruciform_lodge as lodge,cruciform_wards as wards
    lodge.build()
    if foyer:
        import cruciform_tiles,cruciform_seminar
        hub.study_chair();cruciform_tiles.build();cruciform_seminar.build()
    wards.build()
    geo.group('Reference ground')
    geo.box('Pavement',(0.,-83.,-.118),(104.,6.,.24),'paving')
    geo.box('Gower Street',(0.,-74.5,-.195),(104.,11.,.233),'asphalt')
    geo.box('Pavement',(0.,-66.,-.12),(104.,6.,.242),'paving')
    before=(len(geo.DATA),len(geo.REFS),len(geo.TEXT),len(api.AREAS),sum(len(v[2])for v in geo.DATA.values()))
    if delta:
        import cruciform_waterhouse as water
        water.build()
    after=(len(geo.DATA),len(geo.REFS),len(geo.TEXT),len(api.AREAS),sum(len(v[2])for v in geo.DATA.values()))
    if delta:
        import cruciform_waterhouse_mats as mats
        assert set(mats.PALETTE)<={k[2] for k in geo.DATA}
        assert sum(1 for k in geo.REFS if k[2]=='Waterhouse | Capped flue')==2
        assert not any(k[2]=='UCH | attic' and -4<k[3][0]<0 and -110<k[3][1]<-109.1 for k in geo.REFS)
        assert api.STATS['mesh_out']>=8
        assert not any(k[1].startswith('85 Waterhouse / 16') and k[2] not in palette() for k in geo.DATA)
        assert before[3]==after[3]
        assert {k[2]for k in geo.REFS}<={k[0]for k in geo.DATA}|{k[0]for k in geo.TEXT}|{k[0]for k in geo.REFS}
    return dict(zip(('all_batches','all_instances','all_titles','all_lights','all_source_faces'),after))
def cameras():
    out={}
    for i in range(72):
        p,q,l,shift,_,_,roll=reel.lens(16,i/71.)
        assert roll==0.
        out[i]=dict(eye=p,target=q,lens=l,shift=shift)
    return out
def palette():
    colors={}
    for file in (R/'04_Scripts/finishes.py',R/'19_Campus/interiors.py'):
        colors.update(re.findall(r"(\w+)='([0-9a-fA-F]{6})'",file.read_text()))
        colors.update(re.findall(r"'(\w+)':'([0-9a-fA-F]{6})'",file.read_text()))
    colors.update(cru.PALETTE)
    colors.update(clearPane='8193A6',opalWarm='FFDB9B',opalFlax='FBD6B0',glowEast='E5BE88')
    return colors
def library():
    lib=c.CDLL(str(T/'peacegarden_cpu.dylib'))
    I,A=c.c_int,c.c_void_p
    lib.draw.restype=lib.test.restype=None
    lib.draw.argtypes=[I,A,A,A,A,I,I,A,I,Vec]
    lib.test.argtypes=[I,A,A,I,A,A,A,A,A]
    return lib
def setup_routes(seq,survey):
    doc=json.loads((T/'cru_wide.json').read_text())
    out={};shots=dict(doc['cameras'])
    if survey:
        # Include the complete Cruciform → Grant route, local waypoints of
        # any other crossing paths and the wider archive of fixed views.
        extra=json.loads((D/survey).read_text())
        for k,path in extra['routes'].items():
            xmin,ymin,_=np.min(path,0);xmax,ymax,_=np.max(path,0)
            if xmin>40 or xmax<-40 or ymin>-76 or ymax<-155:continue
            if k not in extra['tracks']:continue
            doc['routes'][k]=path
            doc['tracks'][k]=extra['tracks'][k]
        shots.update({str(k):v for k,v in extra['cameras'].items()
            if -40<v['eye'][0]<40 and -155<v['eye'][1]<-58})
    for key,path in doc['routes'].items():
        t=np.array(path);d=np.linalg.norm(np.diff(t,axis=0),axis=1)
        t=t[np.r_[True,d>.002]]
        s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(t,axis=0),axis=1))]
        N=doc['tracks'][key]['frames'];frames=np.r_[np.arange(0,N-1,3),N-1]
        arr=np.array([np.interp(np.arange(N),frames,np.interp(np.linspace(0,s[-1],N)[frames],s,line))for line in t.T]).T
        if not key.startswith(('Cruciform','Gower Street • Cruciform','Grant current')):
            arr=arr[(abs(arr[:,0])<40)&(arr[:,1]>-155)&(arr[:,1]<-76)]
        if len(arr):out[key]=arr
    out['Film • 16']=np.array([x['eye']for x in seq.values()])
    shots.update({str(k):v for k,v in api.CAMERAS.items()})
    out['Fixed positions']=np.array([v['eye']for v in shots.values()])
    XYZ=np.ascontiguousarray(np.concatenate(list(out.values())),'f4')
    boxes=[]
    cell=np.floor(XYZ[:,:2]/46).astype(int)
    for lattice in np.unique(cell,axis=0):
        loc=np.where(np.all(cell==lattice,axis=1))[0]
        offset=np.array([11.,21.,0.],'f4')
        offset[:2]-=46*lattice
        first=np.full((48,48),-1,'i4');nxt=np.full(len(XYZ),-1,'i4')
        pts=np.ascontiguousarray(XYZ+offset,'f4')
        for i in loc:
            ix,iy=int(pts[i,0])-10,int(pts[i,1])-20
            assert 0<=ix<48 and 0<=iy<48
            nxt[i]=first[iy,ix];first[iy,ix]=i
        boxes.append((pts,first,nxt,offset))
    values=np.full((len(XYZ),4),.57**2,'f4');values[:,0]=10
    ids=np.full(values.shape,-1,'i4')
    return boxes,values,ids,out,list(shots)
LABELS=['existing or background','ward slope and dormers','stair and belfry','two flues',
        'gable details and drains','secondary ward glass and hardware','lodge roof and panes','apron or porch']
def feature(name,mat,new):
    if mat in ('clearPaneWHDormer','clearPaneWHLodge'):return 6
    if not new:return 0
    for i,keys in enumerate([('Ward eaves','Ward dormer'),('Stair lantern','Bell tower'),
            ('Capped flue',),('gable','Rainwater','Court returns','Ward returns'),
            ('Sash furniture',),('Lodge roof',)],1):
        if any(k in name for k in keys):return i
    return 7
def main(a):
    lib=library()
    stats=load(not a.before,a.foyer)
    colors=palette()
    seq=cameras();cams=list(map(int,a.cameras.split(','))) if a.cameras else []
    W=a.width;H=round(W*816/1920);N=len(cams)
    if not a.before:
        for k,cam in zip((0,36,71),(2070,2071,2072)):
            A=optics(seq[k],W,H,np.zeros(3))
            B=optics(api.CAMERAS[cam],W,H,np.zeros(3))
            assert np.allclose(A,B),(A,B)
            assert abs(api.CAMERAS[cam]['focus']-reel.lens(16,k/71.)[4])<.001
    assert W<=1920 and W*H*N<=1920*816*3
    poses=np.array([optics(seq[v] if v<72 else api.CAMERAS[v],W,H,np.zeros(3))for v in cams],'f4')
    depth=np.zeros((N,H,W),'f4');pixels=np.empty((N,H,W,3),'u1');pixels[:]=[122,152,196]
    if a.measure:pixels.fill(0)
    boxes,values,ids,routes,fixed=setup_routes(seq,a.survey)
    labels=[];summary=Counter();tris=0;delta=0
    for name,mat,v,t in geometry(np.zeros(3),summary):
        i=len(labels);labels.append(name);tris+=len(t)
        new=any(k in name for k in ('Waterhouse | ','Waterhouse • 16','85 Waterhouse / 16'))
        if new:
            delta+=len(t)
            for pts,first,nxt,offset in boxes:
                verts=v+offset
                lib.test(len(t),verts.ctypes.data,t.ctypes.data,i,pts.ctypes.data,first.ctypes.data,nxt.ctypes.data,values.ctypes.data,ids.ctypes.data)
        clear=mat.startswith('clearPane') if a.foyer else mat=='clearPaneWHWard'
        if N and (a.measure or not clear):
            if a.measure:
                group_id=feature(name,mat,new)
                rgba=Vec(*(202. if group_id&(1<<i) else 0. for i in range(3)))
            else:
                color=colors.get(mat,'8B7767')
                if a.only and not new:color='404044'
                rgba=Vec(*bytes.fromhex(color.strip('#')))if isinstance(color,str)else Vec(*(255*x**.45 for x in color[:3]))
            lib.draw(len(t),v.ctypes.data,t.ctypes.data,depth.ctypes.data,pixels.ctypes.data,W,H,poses.ctypes.data,N,rgba)
    del depth
    labels.append('outside 570 mm');idx=0;test={}
    values[:,1:]=np.sqrt(values[:,1:])
    for k,arr in routes.items():
        xyz=values[idx:idx+len(arr),1:];issues=np.argwhere(xyz<.298)
        test[k]=dict(samples=len(arr),alerts=len(issues),min_m_capped_057=np.round(xyz.astype(float).min(0),4).tolist())
        if len(issues):test[k]['example']=[[round(float(xyz[r,j]),3),labels[ids[idx+r,j+1]],arr[r].tolist()]for r,j in issues[:4]]
        idx+=len(arr)
    stats.update(method='CPU depth projection of exterior triangles, flat pigments and opaque glazing. No colour grading, traffic, sky lighting, text, roofs outside this building or optical blur. Clearance measures additions only.',triangles=tris,new_triangles=delta,checks=test,camera_ids=fixed,geometry=summary)
    stats.update(width=W,height=H,survey=a.survey,poses=sum(t['samples'] for t in test.values()))
    if a.foyer:
        stats['method']='CPU projection of facade, lodge and teaching rooms with clear glazing hidden, flat pigments. No lighting, sky, lettering, traffic or adjoining streets. Clearance tests cover new geometry only.'
    if a.measure:
        stats['method']='CPU depth pass, one opaque label per projected triangle, including thin panes. Measures visibility of surfaces, not emitted light. Existing lettering, traffic and other buildings outside this test.'
        stats['pixels']={}
    for j,k in enumerate(cams):
        if a.measure:
            mask=np.zeros((H,W),'u1')
            for m in range(3):mask+=(pixels[j,:,:,m]>0).astype('u1')<<m
            stats['pixels'][str(k)]={label:int(np.count_nonzero(mask==index))for index,label in enumerate(LABELS)}
            if k<72 and not a.before:
                assert all(n>100 for n in stats['pixels'][str(k)].values())
        else:
            im=Image.fromarray(pixels[j])
            im.save(T/f'cru16_{a.phase}_{k}.png')
    stats.update(max_RSS_MiB=rss())
    print({k:v for k,v in stats.items() if k not in ('camera_ids','checks')})
    print('Checks',len(test),sum(t['alerts'] for t in test.values()))
    (T/f'cru16_{a.phase}.json').write_text(json.dumps(stats,indent=1,ensure_ascii=False))
    assert not any(t['alerts']for t in test.values())
    assert not any(k in sys.modules for k in ('bpy','Metal'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--phase',default='test')
    p.add_argument('--cameras',default='0,36,71')
    p.add_argument('--before',action='store_true')
    p.add_argument('--foyer',action='store_true',help='build the entrance and foyer rooms, skip transparent panes')
    p.add_argument('--only',action='store_true')
    p.add_argument('--measure',action='store_true',help='write surface visibility counts, no images')
    p.add_argument('--survey',help='add e.g. logs/Rain19.json, including global crossing segments')
    main(p.parse_args())

