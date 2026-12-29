"""Preflight the new insert without Blender, GPU or large external meshes.

Compare generated seat origins with the 015 model and the archived April
views/performers with all new triangles. These are clearances to the *added*
geometry, before bevel modifiers. Keep the complete Blender audit separate.

    ../../.venv/bin/python -B fronts/theatre16_check.py
"""
import os
os.environ.setdefault('VECLIB_MAXIMUM_THREADS','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from pathlib import Path
import sys,csv,json
from collections import defaultdict,Counter
import numpy as np
from scipy.spatial import cKDTree
import theatre16 as m
import theatre16_chairs as chairs
from archive import Writer,triangles
D=m.D
g=m.g
OUT=D/'tests/Theatre16-check.json'
GAP=.371

def seat_origins():
    assert len(set(m.HIDE_OBJECTS))==len(m.HIDE_OBJECTS)
    supplied=[p for _,_,_,row in chairs.rows() for p in row]
    assert len(supplied)==497
    # Legacy mirrored support plates have a common centroid exactly
    # 35 mm behind the chair datum before its yaw is applied.
    origin=np.array([q[:3]for q in supplied])
    yaw=np.array([q[3]for q in supplied])
    delta=np.c_[-.035*np.sin(yaw),.035*np.cos(yaw),yaw*0]
    legacy=D/'tests/Before15/source.tsv'
    if not legacy.exists():return dict(source='Deferred to Blender on installation')
    pts=[];known=set();groups=set()
    with legacy.open(encoding='utf8')as fh:
        for line in fh:
            if 'WE folding ' not in line and not line.startswith(('14','15','1286\t','210\t')):continue
            row=line.rstrip().split('\t')
            if len(row)<11:continue
            known.add(row[2]);groups.add(row[1])
            if row[1]not in m.SEATS or not row[2].startswith('Floor bolt plate • weCharcoal')or not row[3].startswith('Eng · WE folding '):continue
            xyz=np.array(row[5:11],float).reshape(2,3)
            pt=xyz.mean(0);pt[2]=xyz[0,2]
            pts.append(pt)
    assert len(pts)==len(supplied)
    err,idx=cKDTree(origin+delta).query(pts)
    assert err.max()<.0001 and len(set(idx.tolist()))==497
    required=set(m.HIDE_OBJECTS)
    for rule in m.CUTS:
        required.update(rule.get('objects',[]))
        assert set(rule.get('collections',[]))<=groups
    assert required<=known,required-known
    deviation=m.audit_old_seats(np.array(pts)-delta[idx])
    return dict(source=legacy.name,places=len(pts),max_delta_m=deviation,edits_verified=len(required))

def samples():
    pts=[];refs=[];radii=[];span=[]
    def add(label,xyz,r,mask=None):
        xyz=np.atleast_2d(np.asarray(xyz,float))
        if mask is not None:xyz=xyz[mask]
        if not len(xyz):return
        pos=len(radii)
        pts.append(xyz);refs.extend([label]*len(xyz));radii.extend([r]*len(xyz))
        span.append((label,pos,pos+len(xyz)))
    def roi(q):
        return np.all((q[:,:3]>(-13.7,55.6,-1.))&(q[:,:3]<(18.4,96.1,16.9)),1)
    path=D/'logs/UCL_015_eyes.npz'
    if path.exists():
        with np.load(path)as ds:
            for k in ds.files:
                p=np.atleast_2d(ds[k])[:,:3]
                code='CAM '+k
                ok=roi(p)
                if not ok.any():continue
                add(code+' eye',p,.143,ok)
                if len(p)>1 and k not in ('120','1799'):
                    add(code+' chest',p-(0,0,.59),.17,ok)
                    add(code+' knee',p-(0,0,1.09),.145,ok)
    path=D/'logs/UCL_015_motion.npz'
    if path.exists():
        with np.load(path)as ds:
            for k in ds.files:
                if not k.startswith('p'):continue
                p=np.atleast_2d(ds[k])[:,:3];ok=roi(p)
                if not ok.any():continue
                for h in(.54,1.071,1.615):add(k+' '+str(h),p+(0,0,h),.206,ok)
    for i,n,eye,target,mm in m.cameras():add('New '+str(i),eye,.182)
    for i in (6115,6116,6117,6121,6122,6123,6124,6125):
        f=D/f'tmp/films/Lectures/negatives/West/cam{i}.ucl'
        if f.exists():add('Film '+str(i),np.fromfile(f,'<f4').reshape(-1,36)[:,32:35],.127)
    return np.concatenate(pts),np.asarray(radii),span

def packets():
    proto=defaultdict(list)
    for key in g.DATA:
        assert key[2] in m.colors and key[2]in m.MATERIALS
        p,f=triangles(key)
        label=f"{key[1]} / {key[2]}"
        if key[0]:proto[key[0]].append((key[2],p[f]))
        else:yield label,p[f]
    for src,block,key,loc,rot,scale in g.REFS:
        assert src is None and key in proto
        a=np.array(g.matrix(rot)).reshape(3,3)*scale
        for mat,tri in proto[key]:
            yield f"{block} / {key} / {mat}",tri@a.T+loc

def pointdist(pts,tris):
    """Min squared distance. The closest point is inside or on an edge."""
    def dot(a,b):return np.einsum('ij,ij->i',a,b)
    a,b,c=tris.swapaxes(0,1)
    normal=np.cross(b-a,c-a)
    sq=dot(pts-a,normal)**2/np.maximum(dot(normal,normal),1.e-27)
    interior=np.ones(len(pts),bool)
    boundary=np.full(len(pts),np.inf)
    for u,v in ((a,b),(b,c),(c,a)):
        e=v-u;d=pts-u
        interior&=dot(np.cross(e,d),normal)>=0
        rel=d-e*np.clip(dot(d,e)/np.maximum(dot(e,e),1.e-27),0.,1.)[:,None]
        np.minimum(boundary,dot(rel,rel),out=boundary)
    return np.where(interior,sq,boundary)

def clearance():
    pts,limit,spans=samples()
    tree=cKDTree(pts)
    best=np.full(len(pts),GAP*GAP)
    group=np.full(len(pts),-1,int)
    labels=[];tests=0;faces=0
    for n,(label,tri) in enumerate(packets()):
        labels.append(label)
        assert np.isfinite(tri).all()
        faces+=len(tri)
        lo=tri.min(1);hi=tri.max(1)
        mid=(lo+hi)*.5
        radius=(hi-mid).max(1)+GAP
        # Shrink large clusters before querying individual triangles.
        a=lo.min(0);b=hi.max(0);ctr=(a+b)*.5;r=float(max(b-ctr)+GAP)
        if tree.query(ctr,p=np.inf)[0]>r:continue
        keep=np.flatnonzero(tree.query(mid,p=np.inf)[0]<=radius)
        for start in range(0,len(keep),96):
            ids=keep[start:start+96]
            choose=tree.query_ball_point(mid[ids],radius[ids],p=np.inf,return_sorted=False)
            k=np.repeat(ids,[len(v)for v in choose])
            if not len(k):continue
            ip=np.concatenate(choose).astype('i4')
            dist=np.maximum(0.,np.maximum(pts[ip]-hi[k],lo[k]-pts[ip]))
            ok=(dist*dist).sum(1)<best[ip]
            if not ok.any():continue
            k=k[ok];ip=ip[ok]
            sq=pointdist(pts[ip],tri[k].astype(float))
            less=sq<best[ip]
            np.minimum.at(best,ip[less],sq[less])
            group[ip[less]]=n
            tests+=len(k)
    result={}
    for label,a,b in spans:
        i=int(np.argmin(best[a:b]))+a
        if group[i]<0:continue
        result[label]=dict(gap=round(float(best[i]**.5),6),limit=float(limit[i]),
                           point=pts[i].round(4).tolist(),object=labels[group[i]])
    ordered=dict(sorted(result.items(),key=lambda pair:pair[1]['gap']))
    return dict(samples=len(pts),faces=faces,tests=tests,radius_m=GAP,
                nearest=ordered,conflicts=[k for k,v in ordered.items()if v['gap']<v['limit']])

def action_clearance():
    """The static dressing cannot touch the animated 88-note action.
    Check every new triangle against a padded action volume in keyboard axes.
    Confirm the distance between the projected pages and that volume along
    the original pianist take. A positive gap leaves all keys visible.
    """
    f=m.F(-2.476,76.424,-1.302)
    basis=np.array([[f.c,f.s,0],[f.s,-f.c,0],[0,0,1]]).T
    low=np.array([-.626,.164,.687]); high=np.array([.626,.372,.771])
    total=0; gap=1e4; pages=[]
    for k in g.DATA:
        if not k[1].startswith(m.P+'20 '):continue
        verts,tris=triangles(k)
        local=(verts-[f.x,f.y,m.H+.002])@basis
        pages.append(verts[local[:,2]>1.])
        t=local[tris]
        d=np.maximum(0.,np.maximum(t.min(1)-high,low-t.max(1)))
        gap=min(gap,float(np.linalg.norm(d,axis=1).min()))
        total+=len(t)
    assert total>1000 and gap>.001, (total,gap)
    result=dict(triangles=total,min_action_box_clearance_m=round(gap,6))
    corners=np.array([f.p(u,t,m.H+.002+h)for u in(-.626,.626)for t in (.164,.372)for h in (.687,.771)])
    folio=np.concatenate(pages)
    path=D/'tmp/films/Lectures/negatives/West/cam6124.ucl'
    if path.exists():
        matrices=np.fromfile(path,'<f4').reshape(-1,36)[:,:16].reshape(-1,4,4)
        best=1e4
        for matrix in matrices:
            def projected_y(points):
                clip=np.c_[points,np.ones(len(points))]@matrix
                assert (clip[:,3]>.026).all()
                return clip[:,1]/clip[:,3]
            best=min(best,float(projected_y(folio).min()-projected_y(corners).max())*.5)
        assert best>0,best
        result.update(pianist_take_frames=len(matrices),minimum_image_height_gap=round(best,6))
    return result

def run():
    seats=seat_origins()
    print('Seat origins',seats,flush=True)
    m.build()
    assert not g.TEXT and 2678 in {n for n,*_ in m.cameras()} and 2679 in {n for n,*_ in m.cameras()}
    assert len(m.cameras())==len({n for n,*_ in m.cameras()})
    assert all(2670<=n<2700 for n,*_ in m.cameras())
    assert len(m.lights())==len({tag for tag,*_ in m.lights()})
    uses=Counter(k[2]for k in g.REFS)
    assert uses['BT16 aisle arm']==30 and uses['BT16 open']==13
    assert sum(uses.values())-uses['BT16 aisle arm']==497
    count=sum(len(item[2])for item in g.DATA.values())
    w=Writer(m);data=w.data();record=w.record(Path(m.name+'.glb'),data)
    assert not record['degenerates'],record['degenerates']
    del data,w
    print('Geometry',count,'polygons',record['triangles'],'triangles',record['meshes'],'meshes',flush=True)
    audit=clearance()
    assert audit['faces']==record['triangles']
    out=dict(geometry=record,polygons=count,cameras=len(m.cameras()),lights=len(m.lights()),
             uses=uses,seat_origins=seats,clearance=audit,piano=action_clearance())
    OUT.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print('Distances',audit['samples'],'samples',audit['tests'],'tests',len(audit['conflicts']),'issues')
    for key,v in list(audit['nearest'].items())[:20]:
        print(key,v['gap'],v['object'].replace(m.P,''),v['point'])
    assert not audit['conflicts'],audit['conflicts']
if __name__=='__main__':run()

