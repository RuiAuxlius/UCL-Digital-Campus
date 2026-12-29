"""Replay the district footway and check the G6 notch in plan, before and after triangulation."""
import os,sys,json
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parents[1]
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[key]='1'
sys.path[:0]=[str(D/'architecture'),str(D),str(D/'exchange'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import numpy as np,shapely as sh
import geo, campus_api as api, district, ioe_arch, learn_arch, topology, sightlines
scene=Path(sys.argv[1]) if len(sys.argv)>1 else D/'logs/Rain19.json'
master=json.loads(scene.read_text())
audit=json.loads(scene.with_name(scene.stem+'_walk.json').read_text())
name='Archaeology | G6 rear landing to lectern'
pit=sh.box(*learn_arch.PIT)
data=[]
def capture(obj,verts,faces,mat,*a,**kw):
    if geo.PROTO or obj not in ('Flagged walk','Street'):return
    data.append((obj,np.array(verts),list(faces),mat))
api.active=True;api.OMIT.append(ioe_arch.omit)
api._orig=capture;geo.mesh=api._mesh
rng=district.R.getstate()
district.square();before=data
district.R.setstate(rng)
data=[];learn_arch.prepare();district.square();after=data
assert len(before)==len(after)==15
changed=0
for old,new in zip(before,after):
    label,v,f,m=old;label2,w,h,n=new
    assert (label,m)==(label2,n)
    if np.array_equal(v,w):
        assert f==h
        continue
    assert label=='Flagged walk' and m=='sidewalk'
    a=sh.Polygon(v[:len(v)//2,:2]);b=sh.Polygon(w[:len(w)//2,:2])
    assert a.intersection(pit).area>0 and b.is_valid
    assert b.symmetric_difference(a.difference(pit)).area<1e-9
    assert abs(a.area-b.area-14.58144)<1e-8
    assert set(w[:,2])==set(v[:,2])
    assert not b.intersection(pit).area
    changed+=1
    raw=(w.astype('f4').ravel(),sum((list(q)for q in h),[]),np.cumsum([0]+[len(e)for e in h[:-1]]),label)
    stats=Counter();V,T,N=topology.topology(raw,stats)
    tops=sh.union_all([sh.Polygon(V[q,:2])for q,t in zip(T,N) if t[2]>0])
    assert tops.symmetric_difference(b).area<.00055
    assert stats['concaveCaps']==2
    key,xyz,*_=sightlines.camera(master['routes'][name])
    samples=np.arange(1,key[-1]+1)
    assert len(samples)==master['tracks'][name]['frames']
    line=sh.LineString(np.stack([np.interp(samples,key,v)for v in xyz[:,:2].T],axis=1))
    flags=audit['traces'][name]['flags']
    for flag in flags:
        assert flag['ob'].endswith('Flagged walk • sidewalk')
        p=sh.Point(*flag['xyz'][:2])
        assert a.covers(p) and tops.distance(p)>.76
    assert line.distance(tops)>.76
    print('Polygons',len(before), 'removed',round(a.area-b.area,6),'m², depth',round(w[:,2].ptp() if hasattr(w[:,2],'ptp') else np.ptp(w[:,2]),3),'m')
    print('Frames',len(samples),'prior flags',len(flags),'minimum plan clearance to this footway',round(line.distance(tops),5),'m')
    print('GLB triangulated caps',stats['concaveCaps'],'extra faces',len(h)-len(f),'extra vertices',len(w)-len(v))
assert changed==api.STATS['carved']==1
