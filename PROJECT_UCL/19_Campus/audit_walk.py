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
routes={};frames=[];shots={}
for title,row in meta['tracks'].items():
    cam=next(o for o in s.objects if o.name.startswith('CAM %02d ·'%row['id']))
    ad=cam.animation_data
    curves={c.array_index:c for l in ad.action.layers for st in l.strips for bb in st.channelbags for c in bb.fcurves if c.data_path=='location'}
    vals=np.asarray([[curves[j].evaluate(f) for j in range(3)] for f in range(1,row['frames']+1)],dtype='f4')
    assert len(vals)>0 and np.isfinite(vals).all()
    routes[title]=vals;frames.extend(vals)
film=[]
if meta.get('edit'):
    cam=next(o for o in s.objects if o.name.startswith('CAM 120 ·'))
    curves={c.array_index:c for l in cam.animation_data.action.layers for st in l.strips for bb in st.channelbags for c in bb.fcurves if c.data_path=='location'}
    film=[tuple(curves[j].evaluate(f) for j in range(3)) for f in range(1,1441)]
    frames.extend(film)
for i,row in meta['cameras'].items():
    cam=next(o for o in s.objects if o.name.startswith('CAM %02d ·'%int(i)))
    shots[i]=tuple(cam.location);frames.append(tuple(cam.location))
samples=np.asarray(frames);log(len(samples),'samples')
unit=.6;lo=samples.min(0);hi=samples.max(0);origin=lo[:2]-2.5;dims=np.ceil((hi[:2]-origin+2.5)/unit).astype(int)
pixels=np.floor((samples[:,:2]-origin)/unit).astype(int);grid=np.zeros(dims+1,'i4');grid[pixels[:,0]+1,pixels[:,1]+1]=1;grid=grid.cumsum(axis=0).cumsum(axis=1)
def select(bbmin,bbmax):
    ii=np.clip(np.floor((bbmin[:,:2]-.68-origin)/unit).astype('i4'),0,dims)
    jj=np.clip(np.floor((bbmax[:,:2]+.68-origin)/unit).astype('i4')+1,0,dims)
    x0,y0=ii.T;x1,y1=jj.T
    return (bbmax[:,2]>=lo[2]-3.1)&(bbmin[:,2]<=hi[2]+.73)&((grid[x1,y1]+grid[x0,y0]-grid[x1,y0]-grid[x0,y1])>0)
groups={};nplace=0
for ii in dg.object_instances:
    ob=ii.object
    if ob.type not in ('MESH','CURVE','FONT','SURFACE') or not ii.show_self or ob.hide_render:continue
    if ii.is_instance and ii.parent and ii.parent.hide_render:continue
    nplace+=1;mat=ii.matrix_world
    box=np.array([tuple(mat@Vector(v)) for v in ob.bound_box])
    if not select(np.min(box,0).reshape(1,3),np.max(box,0).reshape(1,3))[0]:continue
    name='/'.join([c.name for c in ob.original.users_collection][:1]+[ob.name])
    if ii.is_instance and ii.parent:name+=' @ '+ii.parent.name
    groups.setdefault(ob.original.as_pointer(),(ob.original,[]))[1].append((name,np.asarray(mat,dtype='f4')))
vp=[];ip=[];fp=[];names=[];base=0
for raw,placements in groups.values():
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
        mask=select(t.min(1),t.max(1))
        if not mask.any():continue
        inds,inv=np.unique(f[mask].ravel(),return_inverse=True)
        vp.append(pts[inds]);ip.append(inv.reshape(-1,3)+base);base+=len(inds)
        fp.extend([len(names)]*int(mask.sum()));names.append(name)
    if ob.type!='MESH':ob.to_mesh_clear()
vv=np.concatenate(vp);ff=np.concatenate(ip)
tree=BVHTree.FromPolygons(vv.tolist(),ff.tolist(),all_triangles=True)
log('Triangle count in corridor',len(ff),'of',nplace,'placements,',len(names),'sources.')
def label(face):return names[fp[face]] if face is not None else 'none'
result={'source':src.name,'sha256':meta['sha256'],'packed':sum(bool(im.packed_file) for im in bpy.data.images),'unpacked':[m.name for m in bpy.data.images if m.source=='FILE' and not m.packed_file],'sample_count':sum(len(v) for v in routes.values()),'mesh_triangles_in_corridor':len(ff),'full_bevel':'--full' in sys.argv,'traces':{},'shots':{}}
if film:
    issues=[]
    for num,v in enumerate(film,1):
        p,n,i,d=tree.find_nearest(Vector(v),.14)
        if p is not None:issues.append([num,round(d,4),label(i)])
    result['cinema']=dict(frames=len(film),issues=issues)
    log('Edited film',len(issues),'flags',issues[:2])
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
