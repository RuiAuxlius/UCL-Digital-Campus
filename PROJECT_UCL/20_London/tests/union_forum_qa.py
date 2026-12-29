"""Per-interior, one-thread geometry/camera proof. No Blender, no viewport.
Run from 20_London with ../../.venv/bin/python -B tests/union_forum_qa.py 13 --frames 0,27,53.
Compile the local CPU probe once with --compile. Requires a C compiler (macOS cc).
"""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,sys,ctypes as c,os,time,json,re,resource,gc
if sys.platform=='darwin' and (__name__=='__main__' or '--dry' in sys.argv):c.CDLL(None).pthread_set_qos_class_self_np(9,0)
os.environ['OPENBLAS_NUM_THREADS']=os.environ['VECLIB_MAXIMUM_THREADS']=os.environ['OMP_NUM_THREADS']='1'
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts'),str(D/'exchange')]
import numpy as np
import geo as g,campus_api as api,reel
from topology import topology
from PIL import Image
class Vec(c.Structure):_fields_=[(v,c.c_float)for v in 'xyz']
def optics(shot,W,H,offset):
    def unit(v):return v/np.linalg.norm(v)
    eye=np.array(shot['eye']);aim=unit(np.asarray(shot['target'])-eye)
    right=unit(np.cross(aim,[0,0,1.]));up=np.cross(right,aim)
    return [*(eye+offset),*right,*up,*aim,W*shot['lens']/36.,W*.5,H*.5+W*shot.get('shift',0.)]
def setup(n):
    colours={}
    for fn in ('04_Scripts/finishes.py','19_Campus/interiors.py'):
        colours.update(re.findall(r"(\w+)='([0-9a-fA-F]{6})'",(D.parent/fn).read_text()))
    if n==13:
        import unionlife as u
        api.begin([u])
        g.group('01 Site / Datum');g.box('Pavement',(-100,-65,-.114),(48.,16.,.26),'paving');api.finish()
        u.build('L')
        colours.update(u.PALETTE)
        return np.array([132.,91.,0.]),colours
    import learn,student_science as sc
    import peacegarden
    learn.prepare();peacegarden.prepare();sc.library=lambda:None;sc.build();learn.build('centre')
    g.group('Test / Datum');g.box('Gordon Street',(34.,96.9,-.114),(46.,17.5,.26),'paving')
    colours.update(learn.PALETTE)
    return np.array([0.,-30.,0.]),colours
def allwalks(offset,scene):
    # Positions for sightlines.camera() use arc length, sampled every third
    # frame and connected by linear world-space translation.
    for key,path in api.ROUTES.items():
        t=np.array(path);d=np.linalg.norm(np.diff(t,axis=0),axis=1)
        t=t[np.r_[True,d>.002]]
        s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(t,axis=0),axis=1))]
        N=max(2,int(s[-1]*24/1.23)+1);frames=np.r_[np.arange(0,N-1,3),N-1]
        v=np.array([np.interp(np.arange(N),frames,np.interp(np.linspace(0,s[-1],N)[frames],s,line))for line in t.T]).T
        V=v+offset
        valid=(V[:,0]>10.5)&(V[:,0]<57.5)&(V[:,1]>20.5)&(V[:,1]<67.5)
        if scene==12:
            # Other buildings and the Japanese Garden are not loaded.
            valid&=(v[:,1]>=55.6)&(v[:,1]<92.)
        if valid.any():yield key,V[valid]
def compare_reference(names,baseline):
    """Check unchanged public routes and audit all deliberate revisions.

    The three pub-internal paths and last three approach points changed
    when room IDs 111A/B/C were established from the registered plan.
    A newer master containing the new paths is also a valid baseline.
    """
    unchanged={};revised={}
    entry='Students’ Union • Gower Street to the Huntley'
    allowed={'The Huntley • booths to upstairs lounge','The Huntley • upstairs tables',
             'The Huntley • snug and main bar',entry}
    def same(a,b):
        return len(a)==len(b) and np.allclose(a,b,atol=1.e-6,rtol=0.)
    for name in names:
        old=baseline['routes'][name];new=api.ROUTES[name]
        if same(old,new):
            unchanged[name]=len(old)
        else:
            assert name in allowed,name
            k=12 if name==entry else 0
            assert len(old)>=k and len(new)>=k and same(old[:k],new[:k]),name
            revised[name]=dict(before=len(old),after=len(new),retainedPrefix=k)
    return dict(unchangedRoutes=len(unchanged),unchangedControlPoints=sum(unchanged.values()),
                deliberatePlanChanges=revised)

def geometry(offset,stats):
    templates=defaultdict(list);children=defaultdict(list)
    for (proto,group,m,smooth,b),row in g.DATA.items():
        v,t,_=topology(row,stats)
        templates[proto].append((str(group)+' / '+m+' / '+row[-1],m,v,np.ascontiguousarray(t,'i4')))
    for orig,group,proto,loc,rot,scale in g.REFS:
        children[orig].append((proto,np.array(g.matrix(rot)).reshape(3,3)*scale,loc))
    def expand(proto,T,b):
        assert proto in templates or proto in children,proto
        for name,key,v,t in templates[proto]:
            yield name,key,np.ascontiguousarray(v@T.T+b,'f4'),t
        for item,M,q in children[proto]:yield from expand(item,T@M,T@q+b)
    yield from expand(None,np.eye(3),offset)
def compiler():
    # Camera clipping produces x/y values ~400,000 px on long edges close
    # to the eye plane. Do not rasterise those triangles with f32 determinants.
    import subprocess
    a=(D/'tools/peacegarden_cpu.c').read_text()
    i=a.index('Vec u=sub(B,A),v=sub(C,A);');k=a.index('size_t i=',i)
    before=a[i:k]
    after=before.replace('Vec u=sub(B,A),v=sub(C,A);',
        'double ux=(double)B.x-A.x,uy=(double)B.y-A.y,uz=(double)B.z-A.z,'
        'vx=(double)C.x-A.x,vy=(double)C.y-A.y,vz=(double)C.z-A.z;')
    after=after.replace('float ','double ').replace('fabsf(','fabs(').replace('(x-A.x)','((double)x-A.x)').replace('(y-A.y)','((double)y-A.y)')
    after=after.replace('-.0001f','-1.e-11').replace('1.0001f','1.00000000001')
    for stem in ('u','v'):
        for axis in 'xyz':after=after.replace(stem+'.'+axis,stem+axis)
    subprocess.run(['cc','-x','c','-std=c11','-O1','-dynamiclib','-','-o',D/'tests/union_cpu.dylib'],input=(a[:i]+after+a[k:]).encode(),check=True)
def main(args):
    start=time.perf_counter()
    offset,colour=setup(args.scene)
    frames=[int(i)for i in args.frames.split(',')if i]
    fixed=[int(i)for i in args.views.split(',')if i]
    seq={}
    edl=reel.EDL[args.scene-1];length=edl["last"]-edl["first"]
    for i in range(length+1):
        p,q,lens,shift,focus,stop,roll=reel.lens(args.scene,i/length)
        assert roll==0.
        seq[i]=dict(eye=p,target=q,lens=lens,shift=shift)
    shots=([('f%02d'%i,seq[i])for i in frames]+[(str(i),api.CAMERAS[i])for i in fixed])
    assert len(shots)<=5 or (args.width<=480 and len(shots)<=30)
    W=args.width;H=round(W*(.75 if args.photo else 816/1920));N=len(shots)
    assert not (args.photo and frames), 'Film is checked at the actual 1920:816 gate'
    assert W<=1536 and N*W*H*7 < 24500000
    routes=dict(allwalks(offset,args.scene))
    cams={i:c for i,c in api.CAMERAS.items()if np.all(np.abs(np.array(c['eye'])[:2]+offset[:2]-[34.,44.])<23.5)}
    XYZ=np.ascontiguousarray(np.concatenate([*routes.values(),np.array([s['eye']for s in cams.values()])+offset,np.array([s['eye']for s in seq.values()])+offset]),'f4')
    first=np.full((48,48),-1,'i4');nxt=np.full(len(XYZ),-1,'i4')
    for i,(x,y,z)in enumerate(XYZ):
        ix,iy=int(x)-10,int(y)-20
        assert 0<=ix<48 and 0<=iy<48,(ix,iy)
        nxt[i]=first[iy,ix];first[iy,ix]=i
    values=np.full((len(XYZ),4),.57**2,'f4');values[:,0]=10
    ids=np.full(values.shape,-1,'i4')
    poses=np.ascontiguousarray([optics(s,W,H,offset)for name,s in shots],'f4')
    depth=np.zeros((N,H,W),'f4');pixels=np.empty((N,H,W,3),'u1')
    pixels[:]=[177,200,215]
    lib=c.CDLL(str(D/'tests/union_cpu.dylib'))
    I,A=c.c_int,c.c_void_p
    lib.draw.restype=lib.test.restype=None
    lib.draw.argtypes=[I,A,A,A,A,I,I,A,I,Vec]
    lib.test.argtypes=[I,A,A,I,A,A,A,A,A]
    labels=[];summary=Counter();tris=0
    scene_box=np.array(([-116,-70,-.22],[-85,-33,14.23]) if args.scene==13 else ([12,55,-7.3],[49,94,23]))+offset
    for name,mat,v,t in geometry(offset,summary):
        i=len(labels);labels.append(name);tris+=len(t)
        lib.test(len(t),v.ctypes.data,t.ctypes.data,i,XYZ.ctypes.data,first.ctypes.data,nxt.ctypes.data,values.ctypes.data,ids.ctypes.data)
        if not N:continue
        if mat in ('clearPane','georgianPane','stClearGlass','stLowGlass'):continue
        if np.any(v.min(0)>scene_box[1])or np.any(v.max(0)<scene_box[0]):continue
        z=colour.get(mat,'9D8668')
        rgba=Vec(*bytes.fromhex(z.strip('#')))if isinstance(z,str)else Vec(*(255*x**.45 for x in z[:3]))
        lib.draw(len(t),v.ctypes.data,t.ctypes.data,depth.ctypes.data,pixels.ctypes.data,W,H,poses.ctypes.data,N,rgba)
    labels.append('Beyond 570 mm')
    values[:,1:]=np.sqrt(values[:,1:]);index=0
    report=dict(method='Local geometry CPU-only check, 36 mm gate at 1920:816. Clear panes hidden from projection. Geometric clearance uses all meshes. No bevel modifiers, lights, titles, full park or actors.',geometry=summary,trianglesExpanded=tris,instances=len(g.REFS),batches=len(g.DATA))
    report['routes']={}
    if args.master:
        source=json.loads(Path(args.master).read_text())
        report['baseline']=Path(args.master).name
        report.update(compare_reference(routes,source))
        del source
        print('Unchanged controls',report['unchangedControlPoints'],'across',report['unchangedRoutes'],'tracks')

    for title,pts in routes.items():
        v=values[index:index+len(pts)]
        bad=np.c_[(v[:,0]<1.2)|(v[:,0]>2.05),v[:,1:]<[.143,.17,.145]]
        issues=[[int(k),('floor','eye','chest','knees')[j],round(float(v[k,j]),4),labels[ids[index+k,j]],(pts[k]-offset).round(3).tolist()]for k,j in np.argwhere(bad)[:7]]
        closest=[dict(frame=int(k),element=labels[ids[index+k,j+1]],xyz=(pts[k]-offset).round(3).tolist())
                 for j,k in enumerate(np.argmin(v[:,1:],axis=0))]
        report['routes'][title]=dict(frames=len(pts),lengthMetres=round(float(np.linalg.norm(np.diff(pts,axis=0),axis=1).sum()),4),
            clearance=v[:,1:].min(0).round(3).tolist(),nearest=closest,issues=int(bad.sum()),examples=issues)
        if issues:print(title,int(bad.sum()),issues[0])
        index+=len(pts)
    report['cameraClearance']={}
    for k in cams:
        v=float(values[index,1])
        report['cameraClearance'][k]=[round(v,4),labels[ids[index,1]]]
        if v<.26:print('tight camera',k,report['cameraClearance'][k])
        index+=1
    distances=values[index:,1]
    report['film']={'frames':len(distances),'minEyeDistance':float(distances.min()),'closestGeometry':labels[ids[index+np.argmin(distances),1]]}
    if args.scene==13:
        from union23_optics import inspect
        readings=inspect(seq,edl,frames,shots,depth,W,H,optics)
        report['film'].update(lensMm=readings['lensMm'],maxPanDegreesPerFrame=readings['maxPanDegreesPerFrame'],
                              minRevealClearanceM=readings['minRevealClearanceM'])
        if {0,27,53}.issubset(frames):
            (D/'tests/union23_optics.json').write_text(json.dumps(readings,ensure_ascii=False,indent=2))
    for i,(tag,_)in enumerate(shots):
        img=Image.fromarray(pixels[i])
        if W>1040:img=img.resize((W//2,H//2),Image.Resampling.LANCZOS)
        path='union_photo' if args.photo else 'union_study'
        img.save(D/f'tests/{path}_{args.scene}_{tag}.png')
    report['seconds']=round(time.perf_counter()-start,2)
    report['rssMiB']=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,2)
    print(report['film'],summary,'MiB',report['rssMiB'],'seconds',report['seconds'])
    if not args.photo:
        (D/f'tests/union_study_{args.scene}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    assert not any(t['issues'] for t in report['routes'].values())
    assert min(q[0] for q in report['cameraClearance'].values())>.26 and report['film']['minEyeDistance']>.26
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('scene',type=int,choices=[12,13])
    parser.add_argument('--width',type=int,default=1088)
    parser.add_argument('--photo',action='store_true',help='fixed stills only, 4:3 to compare SU photography')
    parser.add_argument('--frames',default='')
    parser.add_argument('--views',default='')
    parser.add_argument('--master',default='')
    parser.add_argument('--compile',action='store_true')
    args=parser.parse_args()
    if args.compile:compiler()
    main(args)

