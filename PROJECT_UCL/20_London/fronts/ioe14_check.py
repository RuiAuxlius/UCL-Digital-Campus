"""CPU-only geometry check. Run from the project Python, never loads Blender."""
from pathlib import Path
import json
import math
from collections import Counter
import numpy as np
import ioe14 as m
OFFSET=np.array((m.X0,m.Y0,0.),float)
def load():
    save=m.g.mesh
    parts=[]
    def capture(n,vs,fs,mat,*a,**k):
        if vs:
            xs,ys,zs=zip(*vs)
            parts.append((min(xs)+m.X0,min(ys)+m.Y0,min(zs),max(xs)+m.X0,max(ys)+m.Y0,max(zs),n,mat))
        save(n,vs,fs,mat,*a,**k)
    m.g.mesh=capture
    try:m.build()
    finally:m.g.mesh=save
    return parts
def verify():
    import study,sys
    from shapely import box,union_all
    sys.path.insert(0,str(m.D))
    from sightlines import camera
    parts=load()
    work=m.D/'logs'/'UCL_013.json'
    labels=json.loads(work.read_text())['routes']
    degens=Counter();faces=vertices=triangles=0
    for k in m.g.DATA:
        v,t=study.triangles(k)
        ar=v[t]
        area=np.linalg.norm(np.cross(ar[:,1]-ar[:,0],ar[:,2]-ar[:,0]),axis=1)
        if np.any(area<1e-9):degens[k[1],k[2]]+=int(np.sum(area<1e-9))
        assert np.isfinite(v).all() and k[2] in m.MATERIALS
        faces+=len(m.g.DATA[k][2]);vertices+=len(v);triangles+=len(t)
    result=dict(SPLIT=m.SPLIT,local_datum=OFFSET.tolist(),vertices=vertices,faces=faces,triangles=triangles,
        degenerate_faces=sum(degens.values()),batches=len(m.g.DATA),views=[],walks={})
    mask=box(377.02,215.04,390.72,227.05 if m.SPLIT else 222.62)
    solids={'Lightwell foundation','Sunken terrazzo hall','Side return','Lift pit base',
        'Lower reception stair','Stair spine','Reception backing','Bedford terrazzo'}
    rects=[box(q[0],q[1],q[3],q[4])for q in parts if q[6]in solids and box(q[0],q[1],q[3],q[4]).intersection(mask).area>.0001]
    gap=mask-union_all(rects)
    result['floor_seal']=dict(opening=mask.bounds,area_m2=round(mask.area,6),parts=len(rects),missing_m2=gap.area)
    assert gap.area<1e-7 and not degens,(gap,degens)
    print('Ground aperture',mask.area,'missing',gap.area)
    print('Faces / triangles / vertices',faces,triangles,vertices,'batches',len(m.g.DATA),'degenerate',degens)
    road_masks={"Bedford terrazzo","Stone bed","Sunken terrazzo hall","Lower reception stair","Upper concourse","Floor bed","Pressed grout","Riser base","Two rows of laid clay","Inset abrasive strip","Brass nosing","Landing soffit","Recess entrance mat","Sawn flags","Curved shoe","Recessed floor disc","Recess mat","Ribbed matting","Quarry tile"}
    floors=np.array([q[:6]for q in parts if q[6]in road_masks])
    boxes=np.array([q[:6] for q in parts]);lo=boxes[:,:3];hi=boxes[:,3:]
    # Uniform horizontal sampling of the centreline, plus a conservative proxy
    # for a person from shin to crown. Sloped stair waists use full pitches,
    # and are vertically verified by tread heights instead of bounding boxes.
    names={'Raking soffit'}
    for n,q,e,a,b in m.cameras():
        print('Camera',n, end=' ')
        p=OFFSET+e
        mask=np.all((lo<=(p+.1))&(hi>=(p-.1)),axis=1)
        result['views'].append(dict(id=n,title=q,world_eye=p.tolist(),world_target=(OFFSET+a).tolist(),lens_mm=b,obstacles=int(mask.sum())))
        assert not np.any(mask),n
        print('clear' if not np.any(mask) else [parts[i][6:] for i in np.flatnonzero(mask)][:4])
    for k,s in [(104,'reception, Level 4'),(1193,'Bedford Way to the upper'),(1182,'Bedford Way to the café'),(1184,'market to Level 4 and')]:
        name=next(z for z in labels if s in z)
        raw=np.array(labels[name]);line=m.reroute_eyes(k,raw-OFFSET,True)+OFFSET
        assert np.allclose(raw[[0,-1]],line[[0,-1]],atol=1e-8)
        frames,coords,angles,length,stats=camera(line)
        assert np.isfinite(angles).all()
        d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
        track=np.column_stack([np.interp(np.linspace(0,d[-1],math.ceil(d[-1]/.052)),d,col)for col in line.T])
        track=track[(track[:,0]>351.67)&(track[:,1]>208.5)]
        hits={};floor_gaps=[];held=[]
        keep=(lo[:,0]<np.max(track[:,0])+.5)&(hi[:,0]>np.min(track[:,0])-.5)&(lo[:,1]<np.max(track[:,1])+.5)&(hi[:,1]>np.min(track[:,1])-.5)
        dd=np.flatnonzero(keep)
        for p,q,r in track:
            if 351.672<=p<390.61 and 209.037<q<242.948:
                valid=(floors[:,0]<p+.001)&(floors[:,3]>p-.001)&(floors[:,1]<q+.001)&(floors[:,4]>q-.001)&(floors[:,5]<r-.7)
                f=floors[valid]
                if len(f):held.append(r-f[:,5].max())
                if len(f)==0 or not 1.47<held[-1]<1.77:
                    floor_gaps.append(([round(float(v),3)for v in (p,q,r)],float(f[:,5].max())if len(f)else None))
            filt=(lo[dd,0]<p+.22)&(hi[dd,0]>p-.22)&(lo[dd,1]<q+.22)&(hi[dd,1]>q-.22)&(lo[dd,2]<r+.184)&(hi[dd,2]>r-1.322)
            for i in dd[filt]:
                a=parts[i]
                if a[6] in names:continue
                hits.setdefault(a[6:],(np.round([p,q,r],3).tolist(),np.round(a[:6],3).tolist()))
        result['walks'][k]=dict(title=name,source_points=len(raw),control_points=len(line),frames=int(frames[-1]),
            angle_deg_per_frame=round(stats['angle_step'],4),length_m=round(length,3),
            endpoint_error_m=float(np.max(np.abs(raw[[0,-1]]-line[[0,-1]]))),
            route_samples=len(track),body_hits=len(hits),floor_samples=len(held),floor_gaps=len(floor_gaps),
            eye_to_floor_range_m=[round(min(held),4),round(max(held),4)])
        assert not floor_gaps and not hits,(k,floor_gaps,hits)
        print('floor support',len(held),'eye clearance',round(min(held),3),round(max(held),3),'gaps',len(floor_gaps),floor_gaps[:4])
        print(k,'metres',round(d[-1],2),'samples',len(track),'obstructions',len(hits),list(hits.items())[:16])
    result['metres']=dict(street=m.L3,lower_hall=m.section(m.SPLIT)[0],library=m.L4,
        feature_stair_rise=round(m.section(m.SPLIT)[1],8),short_stair_rise=round(m.DROP/6.,8)if m.SPLIT else 0.)
    return result
if __name__=='__main__':
    import sys
    report=verify()
    if '--json' in sys.argv:
        Path(__file__).with_name('ioe14_audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')

