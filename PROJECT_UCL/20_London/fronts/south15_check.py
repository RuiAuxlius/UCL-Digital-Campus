"""Rebuild the small South Gate insert in memory, then run route audits.
Does not import bpy, open a master file or need graphics acceleration.
"""
from pathlib import Path
import json,sys,numpy as np
from scipy.spatial import cKDTree

D=Path(__file__).resolve().parent.parent
T=D/'tests/South15'
sys.path[:0]=[str(D),str(D/'fronts')]
import south15 as m
from archive import Writer
import study
from street15 import compile_routes
OFFSET=np.asarray([m.X,m.Y,0.])

def verify():
    m.build()
    w=Writer(m)
    result=w.data()
    metadata=w.record(Path('south15.glb'),result)
    assert not metadata['degenerates']
    # Confirm that every edge in every mesh has a reverse partner. This
    # check includes the letter cavities, mortises and perforated panels.
    unmatched=[]
    for k in m.g.DATA:
        vertices,faces=study.triangles(k)
        edges=faces[:,(0,1,1,2,2,0)].reshape(-1,2).astype('i8')
        df=np.sort(edges[:,0]+len(vertices)*edges[:,1])
        db=np.sort(edges[:,1]+len(vertices)*edges[:,0])
        err=int((df!=db).sum())
        if err:unmatched.append((k[1],k[2],err))
    assert not unmatched,unmatched[:4]
    # Model the complete gap between a shoe sole and head height. Each
    # obstacle is enlarged to the XY rectangle of its triangle, which
    # yields a conservative minimum without needing a Blender process.
    parts=[]
    for tri,c in study.packets(m.colors):
        low=tri.min(axis=1);high=tri.max(axis=1)
        take=(low[:,2]<1.985)&(high[:,2]>.099)&(high[:,0]>-4.7)&(low[:,0]<3.)
        if take.any():parts.append((low[take,:2],high[take,:2]))
    lo=np.vstack([r[0]for r in parts])
    hi=np.vstack([r[1]for r in parts])
    def corridor(q):
        q=q[(q[:,1]>=-3.25)&(q[:,1]<=38.05)]
        # Segments between successive keys, not just the key samples.
        q=q[:,:2]
        clearance=999.
        for i in range(0,len(q)-1,4):
            a=q[i:i+5].min(axis=0)
            b=q[i:i+5].max(axis=0)
            delta=np.maximum(np.maximum(a-hi,lo-b),0.)
            clearance=min(clearance,float(np.sqrt((delta**2).sum(1).min())))
        assert .55<clearance<.75,clearance
        return dict(tested_points=len(q),horizontal_lower_bound_m=round(clearance,4))
    info=json.loads((D/'logs/UCL_014.json').read_text())
    report={'new':metadata,'edge_exceptions':unmatched,'insert':{},'walks':{}}
    for title,k,walk,old in compile_routes(info,[m]):
        assert k in (2415,353)
        report['walks'][k]={**walk['record'],'first':walk['way'][0],'last':walk['way'][-1]}
        points=np.asarray(walk['positions'])
        if k==353:
            points=points[:371]
            assert abs(points[0,0]-m.X)<.001
        else:
            assert abs(points[-1,0]-m.X)<.001 and abs(points[0,0]-73.489)<.001
            keys=np.array(walk['keys'])
            reverse=np.column_stack([np.interp(np.arange(1,keys[-1]+1),keys,c)for c in points.T])
        report['insert'][k]=corridor(points-OFFSET)
    if (T/'camera21.npy').is_file():
        track=np.load(T/'camera21.npy')
        assert len(track)==3840 and abs(track[0,0]-m.X)<.003
        report['insert'][21]=corridor(track[:789]-OFFSET)
    # Spatial only. Compare all nearby positions, independent of phase.
    c=cKDTree(reverse[:,:2])
    motion={}
    with np.load(D/'logs/UCL_014_motion.npz')as q:
        for k in q.files:
            p=q[k]
            category=k[0]
            st=motion.setdefault(category,{'samples':0,'within_box':0,'nearest_m':None})
            st['samples']+=len(p)
            take=(p[:,0]>67)&(p[:,0]<82)&(p[:,1]>-75)&(p[:,1]<-6)&(p[:,2]<2.6)
            if take.any():
                st['within_box']+=int(take.sum())
                best=round(float(c.query(p[take,:2])[0].min()),4)
                if st['nearest_m']is None or best<st['nearest_m']:st.update(nearest_m=best,key=k)
    for typ,st in motion.items():
        if st['nearest_m'] is not None:
            assert st['nearest_m']>(2.5 if typ=='t'else .69),(typ,st)
    report['motion']=motion
    return report

if __name__=='__main__':
    T.mkdir(exist_ok=True)
    report=verify()
    (T/'proof.json').write_text(json.dumps(report,indent=1)+'\n')
    print(report['insert'],report['motion'])

