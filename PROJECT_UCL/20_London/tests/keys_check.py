"""Independent source mesh and projection checks, no Blender or graphics API."""
from pathlib import Path
from collections import Counter,defaultdict
import sys,os,math,json,resource,hashlib,ctypes as c,argparse
for var in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[var]='1'
if sys.platform=='darwin':c.CDLL(None).pthread_set_qos_class_self_np(9,0)
class NoHost:
    def find_spec(self,fullname,*rest):
        if fullname.split('.')[0]in ('bpy','scipy','Metal','bmesh'):raise RuntimeError(fullname)
sys.meta_path.insert(0,NoHost())
T=Path(__file__).resolve().parent
sys.path[:0]=[str(T.parent/'architecture'),str(T.parents[1]/'04_Scripts'),str(T.parent/'exchange')]
import numpy as np
import geo,pit_keys as pit
from topology import topology
class Vec(c.Structure):_fields_=[(v,c.c_float)for v in 'xyz']
def unit(v):return v/np.linalg.norm(v)
def look(w,h,p,q,l):
    f=unit(np.asarray(q)-p);r=unit(np.cross(f,[0,0,1.]));u=np.cross(r,f)
    return [*p,*r,*u,*f,l*w/36,w*.5,h*.5]
def scenes(part):
    if part=='Keys':return [
        ((-1.08,-1.61,1.431),(0,.011,.404),34.5),
        ((.012,-.06,2.091),(0,0,.32),26),
        ((.667,-.53,1.255),(.351,.033,.754),44),
        ((-.875,-.457,.941),(-.497,-.027,.611),44),
        ((-.431,-.322,1.195),(-.182,.118,.755),48),
        ((.931,1.511,.991),(0.,.003,.453),32)]
    if part=='Drums':return [
        ((1.379,2.246,1.314),(0,0,.544),32.6),
        ((0,-.014,3.11),(0,0,.326),30),
        ((-.762,-2.096,1.624),(.038,.074,.505),30.3),
        ((.502,-.611,1.484),(.04,.08,.577),39),
        ((.9,-.56,.993),(.459,.067,.524),41),
        ((-.048,-.45,1.469),(-.094,.174,.341),24)]
    return [
        ((.461,-1.923,1.138),(-.01,.011,.58),35),
        ((-1.347,1.381,1.12),(-.05,0,.51),35),
        ((-.206,-.986,.533),(-.227,-.02,.348),41),
        ((.724,-.802,.53),(.213,0,.227),41),
        ((-.31,-.412,1.048),(-.23,.081,.989),62),
        ((.686,.819,.451),(.249,.115,.211),41)]
def placement(part):
    # Isolated tests matching the pit-play placement snapshot. World x here
    # is relative to the theatre datum X. There is no set dressing in this QA.
    low=1.142
    p,frames={
      'Keys':((1.457,73.721,math.pi-.167),[
          ((1.279,74.633,2.645),(1.463,73.497,2.021),23.46),
          ((1.044,74.362,2.463),(1.553,73.71,1.871),38.27),
          ((1.279,74.633,2.645),(1.463,73.497,1.915),22.45)]),
      'Drums':((-4.452,73.774,math.pi+.142),[
          ((-3.201,72.133,2.754),(-4.497,73.863,1.932),24.63),
          ((-4.058,74.478,2.816),(-4.555,73.731,1.818),25.0),
          ((-4.056,73.111,2.488),(-4.512,73.856,1.881),26.4),
          ((-3.201,72.133,2.754),(-4.497,73.863,1.77),24.63)]),
      'Guitar':((4.989,73.926,-.094),[
          ((4.672,72.535,1.83),(4.964,73.91,1.666),21.2),
          ((4.425,73.011,1.763),(4.946,73.841,1.463),31.5)])}[part]
    x,y,r=p
    def inv(a,b,z):
        return ((a-x)*math.cos(r)+(b-y)*math.sin(r),(b-y)*math.cos(r)-(a-x)*math.sin(r),z-low)
    return [(inv(*a),inv(*b),lens)for a,b,lens in frames]

def _broadphase(parts):
    """Screen for detached pieces. The expanded boxes are conservative, not
    proof of contact. A component without any path to the deck is suspect."""
    tol=.00063
    index=sorted(range(len(parts)),key=lambda i:parts[i][1][0])
    parent=list(range(len(parts)))
    def find(k):
        while parent[k]!=k:
            parent[k]=parent[parent[k]];k=parent[k]
        return k
    for n,i in enumerate(index):
        _,(x,y,z),(X,Y,Z)=parts[i]
        for j in index[n+1:]:
            _,(r,s,t),(R,S,T)=parts[j]
            if r>X+tol:break
            if s>Y+tol or y>S+tol or z>T+tol or t>Z+tol:continue
            parent[find(j)]=find(i)
    groups=defaultdict(list)
    for i,q in enumerate(parts):groups[find(i)].append(q)
    result=[]
    for group in groups.values():
        feet=[name for name,lo,hi in group if abs(lo[2])<1.e-6]
        assert feet,('isolated geometry',group[:4])
        result.append(dict(calls=len(group),contacts=dict(Counter(feet))))
    return sorted(result,key=lambda item:-item['calls'])

def _instrument_check():
    orig=geo.mesh;parts=defaultdict(list);take=defaultdict(list)
    def watch(name,coords,faces,*args):
        xyz=list(zip(*coords))
        parts[geo.PROTO].append((name,tuple(map(min,xyz)),tuple(map(max,xyz))))
        if name in ('Ivory manual','Sharps and flats','Crowned fret','String',
                    'Ported resonant head','Throne cushion','Soundboard','Clef wall','Stage tail'):
            take[name].append((np.asarray(coords),faces))
        return orig(name,coords,faces,*args)
    before=geo.GROUP,geo.PROTO
    geo.mesh=watch
    try:
        pit.kits()
        counts={k:len(row[2])for k,row in geo.DATA.items()}
        pit.kits()
        assert counts=={k:len(row[2])for k,row in geo.DATA.items()}
        assert before==(geo.GROUP,geo.PROTO)
    finally:geo.mesh=orig
    needed={'Keys':{'Ivory manual':52,'Sharps and flats':36,'Brass pedal':3,'Channel':6,'Fader':6,
                    'Stereo meter':1,'Wheel slot':2,'Encoder':32,'LCD meter':48,'Stage tail':4},
            'Drums':{'Rolled shell':4,'Spun cymbal':4,'Square head':56,'Tensioned head':7,
                    'Ported resonant head':1,'Footboard':2,'Hickory pair':2,'Throne cushion':1,'Microphone':2},
            'Guitar':{'Crowned fret':22,'String':6,'Clef wall':2,'Pickup ring':2,'Pole screw':12,
                    'Saddle':6,'Tuning key':6,'Bell dial':4,'Paper cone':1,'Magnet':1}}
    report={}
    for key,features in needed.items():
        p=parts['Pit • '+key]
        census=Counter(x[0]for x in p)
        for k,n in features.items():assert census[k]==n,(key,k,n,census[k])
        supports=_broadphase(p)
        n=sum(sum(d['contacts'].values())for d in supports)
        assert n==dict(Keys=7,Drums=24,Guitar=7)[key],(key,n)
        report[key]=dict(features=features,primitives=len(p),deck_contacts=n,box_groups=supports)
    # Check the order and spacing against actual vertex positions including A0 / C8.
    keys=[]
    for kind,sharp in [('Ivory manual',False),('Sharps and flats',True)]:
        for v,_ in take[kind]:keys.append(((v[:,0].min()+v[:,0].max())/2,sharp))
    keys.sort()
    assert [k for x,k in keys]==[n%12 in (1,3,6,8,10)for n in range(21,109)]
    pitch=np.diff([x for x,k in keys if not k])
    assert np.ptp(pitch)<1.e-8
    report['Keys'].update(pitch_mm=round(1000*pitch.mean(),4),top_z=take['Ivory manual'][0][0][:,2].max())
    # Compare the exported ring centres to all four pit_play cable starts.
    sockets=np.asarray([coords[:8].mean(axis=0)for coords,_ in take['Stage tail']])
    rotation=np.asarray(geo.matrix(math.pi-.167)).reshape(3,3)
    socket_ends=sockets@rotation.T+[1.457,73.721,1.142]
    route_starts=np.asarray([[1.9516+.02564*j,73.593-.004322*j,1.148]for j in range(4)])
    gap=np.linalg.norm(socket_ends-route_starts,axis=1).max()
    assert gap<.00001
    report['Keys']['max_connector_gap_mm']=round(gap*1000,5)
    # Positive Y faces the audience. The stool is included in the drum model.
    assert take['Ported resonant head'][0][0][:,1].min()>.39
    assert take['Throne cushion'][0][0][:,1].max()<-.34
    # Infer the bridge, nut and fret positions directly from the emitted
    # sweeps. Include the slight string-to-fret clearance in the error budget.
    strings=np.array([v.reshape(4,6,3).mean(axis=1)for v,_ in take['String']])
    _,bridge,nut,tuners=strings.mean(axis=0)
    direction=unit(nut-bridge)
    scale=np.linalg.norm(nut-bridge)
    fret=np.asarray([(v.mean(0)-bridge)@direction for v,_ in take['Crowned fret']])
    errors=fret-.62865*2**(-np.arange(1,23)/12)
    assert abs(scale-.62865)<.00005 and np.abs(errors).max()<.0001
    assert (tuners-nut)@direction>.07
    report['Guitar'].update(central_string_mean_mm=round(1000*scale,4),
                max_fret_projection_error_mm=round(1000*np.abs(errors).max(),5))
    # Probe each f-hole at both eyes. There must be no covering soundboard face.
    v,tri=take['Soundboard'][0]
    u=unit(np.array([1.,math.tan(.018),0.]))
    n=unit(np.cross(v[tri[0][1]]-v[tri[0][0]],v[tri[0][2]]-v[tri[0][0]]))
    assert n[1]<-.98
    xy=((v-[-.239,-.068,.106])@np.stack((u,np.cross(n,u))).T)[tri]
    delta=np.roll(xy,-1,axis=1)-xy
    for sign in (-1,1):
        for a,b in ((.115,.14),(.087,.282)):
            rel=[sign*a,b]-xy
            d=delta[:,:,0]*rel[:,:,1]-delta[:,:,1]*rel[:,:,0]
            assert not np.any(np.all(d>=-1.e-13,axis=1))
    report['Guitar']['open_eye_probes']=4
    return report
def run(opts):
    if opts.images:
        from PIL import Image
        lib=c.CDLL(str(next(p for p in (T/'keys_cpu.dylib',T/'peacegarden_cpu.dylib')if p.exists())))
        I,A=c.c_int,c.c_void_p
        lib.draw.restype=None
        lib.draw.argtypes=[I,A,A,A,A,I,I,A,I,Vec]
    limits={'Keys':[1.48,.65,1.07],'Drums':[1.72,1.54,1.78],'Guitar':[1.,.5,1.29]}
    if opts.draft:
        for part in opts.parts:
            with geo.prototype('Pit • '+part):getattr(pit,'_'+part.lower())()
    else:
        anatomy=_instrument_check()
        assert set(k[0]for k in geo.DATA)=={'Pit • '+key for key in limits}
    result={}if opts.draft else {'checks':anatomy};width=opts.width;assert 240<=width<=1024
    for part in opts.parts:
        proto='Pit • '+part;stats=Counter()
        if opts.images:
            h=int(width*(9./16 if opts.framing else .69));views=placement(part)if opts.framing else scenes(part)
            poses=np.array([look(width,h,*q)for q in views],dtype='f4')
            n=len(poses);Z=np.zeros((n,h,width),'f4')
            pic=np.empty((n,h,width,3),'u1');pic[:]=[97,104,114]
        a=np.array([10.,10.,10.]);b=-a
        mats=set();digest=hashlib.sha256()
        for (origin,group,mat,s,bv),row in geo.DATA.items():
            if origin!=proto:continue
            assert group==proto and mat in pit.PALETTE and bv==0,(group,mat,bv)
            mats.add(mat);digest.update(mat.encode())
            for blob in row[:3]:digest.update(blob.tobytes())
            v,faces,_=topology(row,stats)
            faces=np.ascontiguousarray(faces,'i4');v=np.ascontiguousarray(v,'f4')
            assert np.isfinite(v).all() and 0<=faces.min()<=faces.max()<len(v)
            stats['triangles']+=len(faces)
            a=np.minimum(a,v.min(0));b=np.maximum(b,v.max(0))
            if opts.images:
                rgb=Vec(*bytes.fromhex(pit.PALETTE[mat]))
                lib.draw(len(faces),v.ctypes.data,faces.ctypes.data,Z.ctypes.data,pic.ctypes.data,width,h,poses.ctypes.data,n,rgb)
        report=dict(stats);report.update(xyz_min=a.round(5).tolist(),xyz_max=b.round(5).tolist(),
            size=(b-a).round(5).tolist(),materials=len(mats),digest=digest.hexdigest())
        print(part,report,flush=True)
        result[proto]=report
        if opts.images:
            for i,v in enumerate(pic):Image.fromarray(v).save(T/f'keys_{opts.tag}_{part.lower()}{i}.png')
            del pic,Z
        if not opts.draft:
            limit=np.asarray(limits[part])
            assert (abs(a[:2])*2<=limit[:2]+1.e-6).all() and (abs(b[:2])*2<=limit[:2]+1.e-6).all()
            assert abs(a[2])<1.e-5 and b[2]<=limit[2]
            for issue in ('fallbackCaps','degenerateTrianglesRemoved','shortLoops'):assert not stats[issue],issue
    total=sum(len(row[2]) for row in geo.DATA.values())
    result.update(source_faces=total,peak_rss_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/(2**20 if sys.platform=='darwin'else 1024),2))
    print(total,'source faces',result['peak_rss_mib'],'MiB')
    if not opts.draft:
        assert total<=80000 and not geo.TEXT and not geo.REFS
        assert set(pit.PALETTE)=={k[2]for k in geo.DATA}
        assert geo.PROTO is None
    result.update(triangles=sum(v['triangles']for k,v in result.items()if k.startswith('Pit •')))
    (T/f'keys_{opts.tag}.json').write_text(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--parts',nargs='+',choices=['Keys','Drums','Guitar'],default=['Keys','Drums','Guitar'])
    p.add_argument('--width',type=int,default=720)
    p.add_argument('--draft',action='store_true')
    p.add_argument('--images',action='store_true')
    p.add_argument('--framing',action='store_true')
    p.add_argument('--tag',default='report')
    run(p.parse_args())
