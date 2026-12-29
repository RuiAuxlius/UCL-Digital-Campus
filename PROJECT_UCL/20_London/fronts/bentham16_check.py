"""Local geometric checks. Run separately from the Blender integration.

A part means a single modelling operation, such as a turned pin or an arch
segment. Testing their separate extents leaves openings intact even after
material batching. The old cameras are read, never changed. No bpy, render
or graphics driver is needed here.
"""
import math,json
from pathlib import Path
import numpy as np
from collections import defaultdict
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'tests/Bentham16'
LOGS=ROOT/'logs'
import bentham16 as b
from coatings import surface,named

class Geometry:
    def __init__(self):
        self.units=defaultdict(list)
        self.parts=[]
        self.box=[]
        g=b.g
        old=g.mesh
        def record(name,v,f,m,smooth=False,bevel=0):
            a=np.asarray(v)
            assert np.isfinite(a).all()and surface(named(b,m)),(name,m)
            tri=np.array([(t[0],t[k-1],t[k])for t in f for k in range(2,len(t))],dtype='i4')
            self.units[g.PROTO].append((name,m,a,tri))
            old(name,v,f,m,smooth,bevel)
        try:
            g.mesh=record
            b.build()
        finally:g.mesh=old
        def put(name,m,a,t):
            self.parts.append((name,m,a,t))
            self.box.append([a.min(0),a.max(0)])
        for k in self.units[None]:put(*k)
        for par,grp,id,pos,r,scale in g.REFS:
            assert not par
            mat=np.array(g.matrix(r)).reshape(3,3)*scale
            for n,m,p,t in self.units[id]:
                put(n,m,p@mat.T+pos,t)
        self.bounds=np.array(self.box)
        self.lo,self.hi=self.bounds.transpose(1,0,2)
        print('Primitives',len(self.box),'meshes',len(g.DATA),'vertices',sum(len(x[0])//3 for x in g.DATA.values()),
              'unique polygons',sum(len(x[2])for x in g.DATA.values()),'instances',len(g.REFS))
    def nearest(self,pts,bottom=0,head=0,horizontal=False):
        # Conservative distance to the AABB of every individual part.
        # No over-estimate from joining across a gap or an open door.
        pts=np.asarray(pts)
        a0=np.minimum(pts,np.roll(pts,-1,axis=0))
        a1=np.maximum(pts,np.roll(pts,-1,axis=0))
        a0[-1]=a1[-1]=pts[-1]
        search=2.6 if len(pts)==1 else .844
        ans=(search,-1,None)
        for start in range(0,len(pts),32):
            p=a0[start:start+32]
            q=a1[start:start+32]
            l=p.min(0)-[search,search,bottom+search]
            h=q.max(0)+[search,search,head+search]
            idx=np.flatnonzero((self.hi[:,0]>l[0])&(self.lo[:,0]<h[0])&
                (self.hi[:,1]>l[1])&(self.lo[:,1]<h[1])&(self.hi[:,2]>l[2])&(self.lo[:,2]<h[2]))
            if not len(idx):continue
            a=self.lo[idx][None,:,:]-q[:,None,:]
            c=p[:,None,:]-self.hi[idx][None,:,:]
            a[:,:,2]-=head;c[:,:,2]-=bottom
            sep=np.maximum(np.maximum(c,a),0.)
            d2=np.einsum('ijk,ijk->ij',sep,sep)
            if horizontal:d2=np.where(sep[:,:,2]>.0,np.inf,d2)
            i,j=np.unravel_index(d2.argmin(),d2.shape)
            ans=min(ans,(math.sqrt(d2[i,j]),start+i,idx[j]))
        return ans
    def ray(self,o,at,limit=50,glass=False,ignored=()):
        o=np.asarray(o);v=np.array(at)-o;v=v/np.linalg.norm(v)
        inv=1./np.where(abs(v)<1.e-12,1.e-12,v)
        slo=(self.lo-o)*inv;shi=(self.hi-o)*inv
        low=np.minimum(slo,shi).max(1);high=np.maximum(slo,shi).min(1)
        items=np.flatnonzero((low<limit)&(high>=np.maximum(0.,low)))
        hit=limit;desc=mat=''
        for j in items[np.argsort(low[items])]:
            if low[j]>hit:break
            name,m,vs,faces=self.parts[j]
            if name in ignored or not glass and b.MATERIALS[m]=='glass':continue
            q=vs[faces];a=q[:,0];u=q[:,1]-a;w=q[:,2]-a
            h=np.cross(v,w)
            det=np.einsum('ij,ij->i',u,h)
            s=o-a;t=np.cross(s,u)
            with np.errstate(invalid='ignore',divide='ignore'):
                k=np.einsum('ij,ij->i',s,h)/det
                l=(t@v)/det
                d=np.einsum('ij,ij->i',w,t)/det
                pick=(abs(det)>1.e-13)&(k>=-1.e-9)&(l>=-1.e-9)&(k+l<=1+1.e-9)&(d>1.e-5)&(d<hit)
            if pick.any():
                hit=float(d[pick].min());desc=name;mat=m
        return hit,desc,mat

def paired(vs,tris):
    edges=tris[:,(0,1,1,2,2,0)].reshape(-1,2).astype('i8')
    a=np.sort(edges[:,0]+len(vs)*edges[:,1])
    b_=np.sort(edges[:,1]+len(vs)*edges[:,0])
    return bool(np.array_equal(a,b_))

def solids(g):
    exempt={'Screen printed type','Ink','Arrow','Stencil'}
    flat=defaultdict(int)
    shells=0
    closed=0
    for kit,items in g.units.items():
        for n,m,v,t in items:
            if n in exempt:
                flat[n]+=1
                continue
            if n in ('Pressed shell','Shell edge'):continue
            assert paired(v,t),(kit,n,m)
            signed6=np.einsum('ij,ij->',v[t[:,0]]-v[0],np.cross(v[t[:,1]]-v[0],v[t[:,2]]-v[0]))
            assert signed6>0,(kit,n,m,signed6)
            closed+=1
        if kit and kit.startswith('JB16 | Chair'):
            # Material changes at the edge of the bent shell. Weld only
            # coincident coordinates to check its continuous perimeter.
            va=[];ta=[];n0=0
            for n,m,v,t in items:
                if n in ('Pressed shell','Shell edge'):
                    va.append(v);ta.append(t+n0);n0+=len(v)
            xyz,index=np.unique(np.vstack(va),axis=0,return_inverse=True)
            faces=index.reshape(-1)[np.vstack(ta)]
            assert paired(xyz,faces),kit
            shells+=1
    return dict(closed_primitives=closed,welded_chair_shells=shells,thin_surfaces=dict(flat))

def around(p):
    return ((abs(p[:,0])<13.82)&(p[:,1]>=23.12)&(p[:,1]<=55.77)
            &(p[:,2]>.426)&(p[:,2]<6.377))

def nearest(g,p):
    d,i,j=g.nearest(p)
    return dict(gap_m=round(d,5),sample=int(i),part=g.parts[j][0] if j is not None else 'outside radius')

def paths(g):
    old=json.loads((LOGS/'UCL_015.json').read_text())['cameras']
    cams={k:(p,t,l)for k,_,p,t,l in b.cameras()}
    assert not {int(k)for k in old}&set(cams)
    routes={}
    with np.load(LOGS/'UCL_015_eyes.npz')as f:
        for k in f.files:
            pts=f[k]
            take=around(pts)
            if not take.any():continue
            if len(pts)==1:
                c=old[k];cams[int(k)]=(c['eye'],c['target'],c['lens'])
                continue
            # Do not connect disjoint takes, e.g. a montage cut.
            ids=np.where(take)[0]
            runs=np.split(ids,np.where(np.diff(ids)>1)[0]+1)
            for j,span in enumerate(runs):
                p=pts[span].astype('d')
                assert len(p)<2 or np.linalg.norm(np.diff(p,axis=0),axis=1).max()<.21,(k,j)
                eye=nearest(g,p)
                d,i,part=g.nearest(p,1.2,.10)
                w,u,s=g.nearest(p,1.346,.172,True)
                assert min(eye['gap_m'],d,w)>.228,(k,eye,d,w)
                out=dict(samples=len(p),eye=eye,body_m=round(d,5),
                    nearest=g.parts[part][0]if part is not None else None,
                    horizontal_m=round(w,5),side=g.parts[s][0]if s is not None else None)
                # Probe the insert's own floors. Inherited steps up to the
                # Octagon and the old terrace beyond x=-13.23 are omitted.
                walk=p[(p[:,1]>=24.665)&(p[:,0]>=-13.218)]
                errors=[]
                for q in walk[::3]:
                    v=q-[0.,0.,1.136]
                    z,name,m=g.ray(v,v-[0.,0.,1.],1.)
                    assert name,(k,q)
                    errors.append(abs(z+1.136-1.62))
                if errors:
                    out.update(floor_probes=len(errors),worst_vertical_delta_m=round(max(errors),5))
                    assert max(errors)<.217,(k,max(errors))
                routes[k if len(runs)==1 else k+'/'+str(j)]=out
    results={}
    for k,(pos,t,lens)in sorted(cams.items()):
        v=nearest(g,np.array([pos]))
        d,m,c=g.ray(pos,t)
        assert v['gap_m']>.23 and d>.26,(k,v,d)
        results[str(k)]=dict(clearance=v,axis_item=m or None,
            axis_range_m=round(d,4)if m else None,skip_glass=True)
    return routes,results

def original_motion():
    total=0;near={}
    with np.load(LOGS/'UCL_015_motion.npz')as f:
        for k in f.files:
            p=f[k];total+=len(p)
            keep=around(p)
            if keep.any():near[k]=int(keep.sum())
    assert not near,near
    return dict(positions=total,samples_inside=near)

def illumination(g):
    a=b.lights()
    assert len(a)==len({p[0]for p in a})
    for title,pos,w,h,e,t in a:
        assert min(w,h,e)>0 and len(t)==3,title
    rows=[]
    for s in (-1,1):
        for i,y in enumerate(b.WINS):
            clear=0
            for dy,z in ((.117,3.12),(-.416,2.883),(.326,4.211),(.002,4.412),(-.115,4.952)):
                d,n,m=g.ray((s*8.1,y+dy,z),(12.5*s,y+dy,z),limit=4.35)
                if not n:clear+=1
            assert clear==(0 if s==1 and i==3 else 5),(s,i,clear)
            rows.append(dict(x=round(s*11.794,4),y=round(y,6),samples=5,through=clear))
    return dict(emitters=len(a),watts=round(sum(x[4]for x in a),2),openings=rows)

def photography(g):
    """Check the photo axes against actual generated solids.
    No inherited mesh or glazing is included in these depth queries.
    Landmarks can lie at an edge, so this checks for unintended foreground
    occlusion, not for a depth match on the far side of every corner.
    """
    import bentham16_survey as survey
    data=survey.check()
    report={}
    for view in ('terrace','case','lift'):
        q=data[view]
        offsets=[]
        for control in q['controls']:
            target=np.asarray(control['metres'])
            depth,n,m=g.ray(q['eye'],target)
            diff=depth-np.linalg.norm(target-q['eye'])
            assert diff>-.04,(view,control['item'],diff,n)
            offsets.append(float(diff))
        report[str(q['camera'])]=dict(controls=len(offsets),rms_px=q['rms_px'],
            before_by_over_40mm=sum(x<-.04 for x in offsets),within_40mm=sum(abs(x)<=.04 for x in offsets))
    from bentham16_platform import TOP
    for camera in (2648,2649,2656):
        _,_,eye,t,l=survey.sight(camera)
        if camera==2648:
            f=b.Frame(-10.44,b.WINS[1],a=b.pi/2).at(-.47,-.01,1.098,a=.11)
            d=-.11-.102*b.sin(.205)+.0066*b.cos(.205)
            z=.017+.102*b.cos(.205)+.0066*b.sin(.205)
            pts=[f.p(u,d,z) for u in (-.123,0.,.123)]
        elif camera==2649:
            f=b.Frame(4.344,52.055,TOP,a=b.pi)
            pts=[f.p(u,-.087,1.303) for u in (-.209,.14,-.068)]
        else:
            f=b.Frame(9.232,50.931).at(.322,.241)
            pts=[f.p(u,.043,1.67) for u in(-.202,.202)]
        actual=[]
        for p in pts:
            d,n,m=g.ray(eye,p)
            delta=float(d-np.linalg.norm(np.asarray(eye)-p))
            assert abs(delta)<.005,(camera,n,delta)
            actual.append(dict(part=n,finish=m,depth_error_m=round(delta,5)))
        report[str(camera)]=dict(targets=actual)
    return report

def furniture(g):
    """The first review showed projecting steel brackets.
    Sample four points directly over those fixings on every instance.
    """
    ticks=[]
    for parent,collection,kit,p,r,s in b.g.REFS:
        if not kit.startswith('JB16 | Chair'):continue
        q=b.Frame(*p,a=r)
        for i in b.sides():
            for j in b.sides():
                a=q.p(i*.176,j*.139,.45)
                h,n,m=g.ray(a,np.asarray(a)-[0,0,.1],.08)
                assert n=='Pressed shell' and .001<h<.033,(p,r,n,m,h)
                ticks.append(.45-h)
    assert len(ticks)==440
    pots=[p for _,_,kit,p,r,s in b.g.REFS if kit in ('JB16 | Window plant','JB16 | Rubber plant')]
    assert len(pots)==7
    surfaces=[]
    for p in pots:
        x,y,z=p
        h,n,m=g.ray((x,y,z+.05),(x,y,z-.1),.068,ignored=('Underside','Saucer','Ceramic pot','Saucer lip','Rim'))
        assert abs(h-.05)<.002,(p,n,h)
        surfaces.append(n)
    return dict(bracket_probes=len(ticks),seat_height_above_bracket=[round(min(ticks),5),round(max(ticks),5)],
                planter_bases=surfaces)

def readback(info):
    """Compare the installed area and old route keys when 016 is available."""
    paths=[LOGS/x for x in ('UCL_016.json','UCL_016_eyes.npz','UCL_016_motion.npz')]
    if not all(x.is_file()for x in paths):return None
    master=json.loads(paths[0].read_text())
    region=master['street_studies'].get('fronts.bentham16')
    if not region or region['sha256']!=info['glb']['sha256']:
        return dict(geometry='different revision')
    original=json.loads((LOGS/'UCL_015.json').read_text())
    for library in ('cameras','tracks'):
        changes=[k for k,v in original[library].items()if master[library].get(k)!=v]
        assert not changes,(library,changes)
    edits=region['fabric_edits']['site_adjustment']
    assert (edits['prisms'],edits['rainwater'])==(8,20)
    for k in ('unique_triangles','unique_vertices','instances','meshes','bytes'):
        assert region[k]==info['glb'][k],k
    assert region['polygons']==info['source_polygons'] and region['lights']==len(b.lights())
    plinths=sum(x['removed']for x in region['fabric_edits']['islands'] if x['object'].startswith('Cornice • granite'))
    assert plinths==16,plinths
    assert {q['collection']for q in region['superseded']}==set(b.REPLACE)
    with np.load(LOGS/'UCL_015_eyes.npz')as old,np.load(paths[1])as new:
        tracked=sorted(set(info['walks'])|{k for k in info['cameras']if int(k)<2640})
        assert all(np.array_equal(old[k],new[k])for k in tracked)
        added=[str(n) for n,_,p,t,l in b.cameras()]
        assert sorted(region['installed_cameras'])==sorted(added)
        for n,title,p,t,l in b.cameras():
            actual=master['cameras'][str(n)]
            assert actual['name']==title and abs(actual['lens']-l)<1e-4
            assert np.max(np.abs(np.asarray(actual['target'])-t))<1e-4
            assert np.max(np.abs(new[str(n)][0]-p))<.0001,(n,p)
    count=0
    with np.load(paths[2])as motion:
        for k in motion.files:
            p=motion[k];count+=len(p)
            assert not around(p).any(),k
    return dict(geometry='matching glTF digest',original_eyes=tracked,
        original_camera_records=len(original['cameras']),original_track_records=len(original['tracks']),
        new_eyes=added,stationary_edit=edits,motion_sample_count=count,
        plinths_removed=plinths,added_objects=len(region['added_objects']),lights=region['lights'])

def verify():
    from archive import Writer
    g=Geometry()
    ar=Writer(b)
    meta=ar.record(Path(b.name+'.glb'),ar.data())
    assert not meta['degenerates']
    assert len([x for x in b.g.REFS if x[2].startswith('JB16 | Chair')])==110
    assert len([x for x in b.g.REFS if x[2].endswith('Opaline dish')])==23
    info=dict(glb=meta,source_polygons=sum(len(v[2])for v in b.g.DATA.values()),
        inventory=len(g.parts),checks=solids(g),predecessor='UCL_015')
    info['walks'],info['cameras']=paths(g)
    info['lighting']=illumination(g)
    info['motion']=original_motion()
    info['photography']=photography(g)
    info['furniture']=furniture(g)
    info['installed']=readback(info)
    return info

if __name__=='__main__':
    out=verify()
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'proof.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
    print('Walks',out['walks'])
    print('Mesh integrity',out['checks'])
    print('Checked',len(out['cameras']),'cameras and',out['motion']['positions'],'moving-object samples.')

