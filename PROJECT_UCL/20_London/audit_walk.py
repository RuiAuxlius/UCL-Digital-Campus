"""Read the saved Blender animation channels. Test camera, chest and leg against the evaluated scene mesh, using a projected corridor broadphase and Blender BVH."""
from pathlib import Path
import sys,time,math,json,hashlib
import numpy as np
from collections import defaultdict
D=Path(__file__).resolve().parent;R=D.parent
version=sys.argv[1];meta=json.loads((D/'logs'/(version+'.json')).read_text());src=R/'10_Master_Scenes'/(version+'.blend')
if not src.exists():src=D/'tests'/(version+'.blend')
with src.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==meta['sha256']
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
t0=time.monotonic()
def log(*args):print(round(time.monotonic()-t0,2),*args,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
if '--full' not in sys.argv:
    for ob in bpy.data.objects:
        for m in ob.modifiers:
            if m.type=='BEVEL' and m.width<.03:m.show_viewport=False
s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
import motiondata
tracks=motiondata.export(s,meta);log('Clocks',tracks)
plan=meta.get('actors',[])
if '--marks' in sys.argv:plan=json.loads((D/'data/cast/marks.json').read_text())['actors']
probes=motiondata.probes(plan)
routes={};frames=[];shots={}
import re
index={int(m[1]):ob for ob in s.objects if ob.type=='CAMERA'and(m:=re.match(r'^CAM (\d+) ·',ob.name))}
assert len(index)==len([o for o in s.objects if o.type=='CAMERA'and o.name.startswith('CAM ')])
for ts,p in probes:frames.extend(p)
vehicle_cols={o.as_pointer()for c in bpy.data.collections if c.name.startswith(('43 Moving traffic','44 Public'))for o in c.all_objects}

for title,row in meta['tracks'].items():
    cam=index[int(row['id'])]
    ad=cam.animation_data
    curves={c.array_index:c for l in ad.action.layers for st in l.strips for bb in st.channelbags for c in bb.fcurves if c.data_path=='location'}
    vals=np.asarray([[curves[j].evaluate(f) for j in range(3)] for f in range(1,row['frames']+1)],dtype='f4')
    assert len(vals)>0 and np.isfinite(vals).all()
    routes[title]=vals;frames.extend(vals)
aerial={}
for desc in meta.get('flights',[]):
    key=desc['id'];ob=index[key];ch=motiondata.curves(ob)
    points=np.array([[ch['location',j].evaluate(f)for j in range(3)]for f in range(1,desc['frames']+1)])
    assert np.isfinite(points).all() and np.linalg.norm(np.diff(points,axis=0),axis=1).max()<.8
    aerial[key]=points;frames.extend(points)
film=[]
if meta.get('edit'):
    cam=index[120]
    curves={c.array_index:c for l in cam.animation_data.action.layers for st in l.strips for bb in st.channelbags for c in bb.fcurves if c.data_path=='location'}
    film=[tuple(curves[j].evaluate(f) for j in range(3)) for f in range(1,1441)]
    frames.extend(film)
negative=[]
if meta.get('feature'):
    m=index[1799]
    cs=motiondata.curves(m)
    for row in meta['feature']:
        ob=index[row['camera']]
        focus=motiondata.curves(ob.data);ch=motiondata.curves(ob)
        for f in range(row['first'],row['last']+1):
            a=np.array([ch['location',i].evaluate(f)for i in range(3)])
            b=np.array([cs['location',i].evaluate(f)for i in range(3)])
            assert np.allclose(a,b,atol=.0005)
            assert focus['dof.focus_distance',0].evaluate(f)>.1
            negative.append((row['id'],f,tuple(a)));frames.append(a)
for i in sorted(set(meta["cameras"]) | {str(n)for n in list(range(1,11))+list(range(12,21))+list(range(22,28))+list(range(29,33))} if meta.get("tracks") else set(meta["cameras"]),key=int):
    cam=index[int(i)]
    shots[i]=tuple(cam.location);frames.append(tuple(cam.location))
street_ctx=None
if meta.get("street_studies"):
    from fronts import verify_in_place
    street_ctx=verify_in_place.prepare(meta,index,frames)
samples=np.asarray(frames);log(len(samples),'samples')
# Min/max heights coarse grid supplements the fine XY corridor. Near each
# query include the whole downward ray, the head and body of the tallest
# performer, plus a guard above and below. The 3x3 envelope covers every
# triangle with extent <= 1.3 m and its .68 m query margin. Large faces
# (ground and wall runs) bypass this extra filter. Bound sets remain conservative.
from scipy.ndimage import minimum_filter,maximum_filter
lo=samples.min(0);hi=samples.max(0)
cell=1.625;zorigin=lo[:2]-4.
zshape=tuple(np.ceil((hi[:2]-zorigin+5)/cell).astype('i4'))
zs=np.floor((samples[:,:2]-zorigin)/cell).astype('i4').T
zw=np.full(zshape,np.inf,dtype='f4');ze=np.full(zshape,-np.inf,dtype='f4')
np.minimum.at(zw,tuple(zs),samples[:,2]);np.maximum.at(ze,tuple(zs),samples[:,2])
zw=minimum_filter(zw,3)-3.16;ze=maximum_filter(ze,3)+2.05
def columns(A,B,included):
    # In conservative, column-agnostic mode just keep all the XY candidates.
    if '--flat' in sys.argv:return included
    ii=np.nonzero(included & (B[:,0]-A[:,0]<1.3)&(B[:,1]-A[:,1]<1.3))[0]
    if len(ii):
        j=np.floor(((A[ii,:2]+B[ii,:2])*.5-zorigin)/cell).astype('i4')
        ix,iy=np.clip(j,0,np.array(zshape)-1).T
        included[ii]=(B[ii,2]>=zw[ix,iy])&(A[ii,2]<=ze[ix,iy])
    return included
unit=.6;origin=lo[:2]-2.5;dims=np.ceil((hi[:2]-origin+2.5)/unit).astype(int)
pixels=np.floor((samples[:,:2]-origin)/unit).astype(int);grid=np.zeros(dims+1,'i4');grid[pixels[:,0]+1,pixels[:,1]+1]=1;grid=grid.cumsum(axis=0,dtype="i4").cumsum(axis=1,dtype="i4")
def select(bbmin,bbmax):
    ii=np.clip(np.floor((bbmin[:,:2]-.68-origin)/unit).astype('i4'),0,dims)
    jj=np.clip(np.floor((bbmax[:,:2]+.68-origin)/unit).astype('i4')+1,0,dims)
    x0,y0=ii.T;x1,y1=jj.T
    return (bbmax[:,2]>=lo[2]-3.1)&(bbmin[:,2]<=hi[2]+2.05)&((grid[x1,y1]+grid[x0,y0]-grid[x1,y0]-grid[x0,y1])>0)
groups={};nplace=0
owner={}
for col in bpy.data.collections:
 for part in col.objects:owner.setdefault(part.as_pointer(),col.name)
for ii in dg.object_instances:
    ob=ii.object
    if ob.type not in ('MESH','CURVE','FONT','SURFACE') or not ii.show_self or ob.hide_render:continue
    if ii.is_instance and ii.parent and ii.parent.hide_render:continue
    if ob.original.get('walk_id')is not None or ob.original.as_pointer() in vehicle_cols:continue
    if ii.is_instance and ii.parent and ii.parent.original.as_pointer()in vehicle_cols:continue
    nplace+=1;mat=ii.matrix_world
    box=np.array([tuple(mat@Vector(v)) for v in ob.bound_box])
    if not select(np.min(box,0).reshape(1,3),np.max(box,0).reshape(1,3))[0]:continue
    name=owner.get(ob.original.as_pointer(),'')+'/'+ob.name
    if ii.is_instance and ii.parent:name+=' @ '+ii.parent.name
    groups.setdefault(ob.original.as_pointer(),(ob.original,[]))[1].append((name,np.asarray(mat,dtype='f4')))
log('Narrow phase ·',len(groups),'meshes')
spooled='--spool' in sys.argv
if spooled:
    from mesh_spool16 import MeshSpool
    vp=MeshSpool('f4');ip=MeshSpool('i4');fp=MeshSpool('i4',1)
else:vp=[];ip=[];fp=[]
names=[];base=0
for ordinal,(raw,placements) in enumerate(groups.values()):
    if ordinal%3000==0:log('Mesh',ordinal,'/',len(groups),'vertices',base)
    ob=raw.evaluated_get(dg)
    me=ob.data if ob.type=='MESH' else ob.to_mesh()
    if me is None:continue
    me.calc_loop_triangles()
    if not len(me.loop_triangles):continue
    v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    f=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
    for name,M in placements:
        pts=v@M[:3,:3].T+M[:3,3]
        t=pts[f]
        low,high=t.min(1),t.max(1)
        mask=columns(low,high,select(low,high))
        if not mask.any():continue
        inds,inv=np.unique(f[mask].ravel(),return_inverse=True)
        vp.append(pts[inds]);ip.append(inv.reshape(-1,3).astype("i4")+base);base+=len(inds)
        fp.append(np.full(int(mask.sum()),len(names),dtype="i4"));names.append(name)
    if ob.type!='MESH':ob.to_mesh_clear()
if spooled:vv,ff,fp=vp.read(),ip.read(),fp.read()
else:vv=np.concatenate(vp);ff=np.concatenate(ip);fp=np.concatenate(fp)
import gc
del vp,ip,groups,t,grid,ze,zw,low,high;gc.collect()
images={'packed':sum(bool(im.packed_file) for im in bpy.data.images),'unpacked':[m.name for m in bpy.data.images if m.source=='FILE' and not m.packed_file]}
if '--release-mesh' in sys.argv:
    # All triangles and sampled paths have been copied into independent arrays.
    # Free the original scene before BVHTree allocates its working storage on
    # 8 GB Macs. Never write these audit-only changes back to a .blend.
    log('Release source before index')
    index.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    gc.collect()
log("Constructing BVH",len(ff),"triangles")
# Numeric row iterators avoid boxing three doubles into a new Python list per row.
tree=BVHTree.FromPolygons(vv,ff,all_triangles=True)
polygons_count=len(ff)
log('Triangle count in corridor',polygons_count,'of',nplace,'placements,',len(names),'sources.')
del vv,ff;gc.collect()
def label(face):return names[int(fp[face])] if face is not None else 'none'
result={'source':src.name,'sha256':meta['sha256'],**images,'sample_count':sum(len(v) for v in routes.values()),'mesh_triangles_in_corridor':polygons_count,'full_bevel':'--full' in sys.argv,'traces':{},'shots':{}}
if street_ctx:
    result['street_checks']=verify_in_place.trace(street_ctx,tree,label)
    log('Street lenses',[(k,h['study_hits'],h['blocked_near_clip'])for k,h in result['street_checks'].items()])
if probes:
    result['feet']=motiondata.floors(tree,plan,probes,label,D/'logs'/(version+'_feet'))
    log('Footprint tests',result['feet'])
if '--onlyfeet'in sys.argv:sys.exit(0)
if film:
    issues=[]
    for num,v in enumerate(film,1):
        p,n,i,d=tree.find_nearest(Vector(v),.14)
        if p is not None:issues.append([num,round(d,4),label(i)])
    result['cinema']=dict(frames=len(film),issues=issues)
    log('Edited film',len(issues),'flags',issues[:2])
if aerial:
    result['flights']={}
    for key,points in aerial.items():
        issues=[];prev=None
        for i,p in enumerate(points):
            v=Vector(p);pt,n,j,d=tree.find_nearest(v,.43)
            if pt is not None:issues.append([i+1,round(d,3),label(j)])
            if prev is not None and (v-prev).length>.0001:
                q,n,j,d=tree.ray_cast(prev,(v-prev).normalized(),(v-prev).length)
                if q is not None:issues.append([i+1,'crossing',label(j)])
            prev=v
        result['flights'][key]=dict(frames=len(points),issues=issues)
        log('Aerial',key,len(points),'frames',len(issues),'issues')
if negative:
    issues=[];last=None;mins={}
    for num,f,p in negative:
        v=Vector(p);pt,n,i,d=tree.find_nearest(v,.5)
        mins[num]=min(mins.get(num,.5),float(d) if pt is not None else .5)
        if pt is not None and d<(.039 if num==1 else .115):issues.append([f,round(d,4),label(i)])
        if last==num and (v-old).length>.0001:
            q,n,i,r=tree.ray_cast(old,(v-old).normalized(),(v-old).length)
            if q is not None:issues.append([f,'crossing',label(i)])
        last=num;old=v
    result['feature']=dict(frames=len(negative),issues=issues,min_clearance=mins)
    log('After the Shower',len(negative),len(issues),'issues',issues[:3])
for k,v in shots.items():
    pt,n,i,sep=tree.find_nearest(v)
    result['shots'][k]=[round(sep,3),label(i)]
for title,track in routes.items():
    alerts=defaultdict(list);floor=[];nearest=10.;low=10.
    for f,eye in enumerate(track,1):
        v=Vector(eye)
        pt,n,i,d=tree.ray_cast(v,(0,0,-1),3.02)
        if pt is None:alerts[('missing surface','none')].append(f)
        elif d<1.2 or d>2.05:alerts[('ground %.1f'%round(d,1),label(i))].append(f)
        else:floor.append(round(float(d),3))
        if f>1:
            delta=v-Vector(track[f-2]);l=delta.length
            if l>.0005:
                pt,n,i,dd=tree.ray_cast(v-delta,delta.normalized(),l)
                if pt is not None:alerts[('eye crosses',label(i))].append(f)
        for dz,tag,radius in [(0.,'eye',.143),(-.59,'body',.17),(-1.09,'knees',.145)]:
            pt,n,i,sep=tree.find_nearest(v+Vector((0,0,dz)),.5)
            if pt is None:continue
            if not dz:nearest=min(nearest,sep)
            low=min(low,sep)
            if sep<radius:alerts[(tag,label(i))].append(f)
    issues=[]
    for (key,name),hits in alerts.items():
        a=u=hits[0]
        def record(a,u):
            issues.append(dict(type=key,ob=name,first=a,last=u,xyz=[round(float(i),3) for i in track[(a+u)//2-1]]))
        for j in hits[1:]:
            if j>u+1:record(a,u);a=j
            u=j
        record(a,u)
    r=dict(frames=len(track),max_step=round(float(np.linalg.norm(np.diff(track,axis=0),axis=1).max()),3),eye_clear_m=round(min(.50,nearest),4),body_clear_m=round(min(.50,low),4),floor_range=[min(floor),max(floor)] if floor else None,flags=issues)
    result['traces'][title]=r;log(title,len(track),'issues',len(issues))
    for alert in issues[:5]:print('  ',alert,flush=True)
result['events']=sum(len(t['flags']) for t in result['traces'].values())
(D/'logs'/(version+'_walk.json')).write_text(json.dumps(result,indent=2,ensure_ascii=False))
print('events',result['events'],'unpacked',result['unpacked'],flush=True)
