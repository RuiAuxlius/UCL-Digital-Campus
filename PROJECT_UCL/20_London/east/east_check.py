"""Validate eye trajectories from Blender's actual saved f-curves, in metres.
Copying only corridor triangles into a temporary BVH bounds working memory.
"""
import math,json
from collections import defaultdict
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def audit(s,meta,camera,log,dest,bevel):
    routes={};samples=[];views={};angles={}
    for name,row in meta['tracks'].items():
        cam=camera(row['id'])
        curves={c.array_index:c for l in cam.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves if c.data_path=='location'}
        pts=np.asarray([[curves[i].evaluate(f)for i in range(3)]for f in range(1,row['frames']+1)],dtype='f4')
        assert np.isfinite(pts).all()
        routes[name]=pts;samples.extend(pts)
        rotations={c.array_index:c for l in cam.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves if c.data_path=='rotation_euler'}
        rotation=np.array([[rotations[i].evaluate(f)for i in (0,2)]for f in range(1,row['frames']+1)])
        assert np.isfinite(rotation).all()
        # XYZ in this project has zero roll. The dot product of rays avoids
        # counting a pan under the zenith as a full horizontal rotation.
        pitch=rotation[:,0]-np.pi/2.;yaw=rotation[:,1]
        rays=np.column_stack((-np.sin(yaw)*np.cos(pitch),np.cos(yaw)*np.cos(pitch),np.sin(pitch)))
        turn=np.degrees(np.arccos(np.clip((rays[1:]*rays[:-1]).sum(axis=1),-1.,1.)))
        angles[name]=dict(largest_turn_deg=round(float(np.max(turn)),4),at_frame=int(turn.argmax())+2)
    for i in meta['cameras']:
        views[str(i)]=tuple(camera(int(i)).location)
        samples.append(views[str(i)])
    samples=np.asarray(samples)
    # Summed area table over the path footprint, indexed at 50 cm resolution.
    origin=samples.min(0)[:2]-3.;dims=np.ceil((samples.max(0)[:2]-origin+3.)*2).astype(int)
    low=samples.min(0)[2]-3.21;high=samples.max(0)[2]+.83
    hit=np.floor((samples[:,:2]-origin)*2).astype(int)+1
    grid=np.zeros(dims+1,'i4');grid[hit[:,0],hit[:,1]]=1
    grid=grid.cumsum(0).cumsum(1)
    def overlap(p,q):
        x,y=np.clip(((p[:,:2]-.711-origin)*2).astype(int),0,dims).T
        X,Y=np.clip(((q[:,:2]+.711-origin)*2).astype(int)+1,0,dims).T
        return (q[:,2]>low)&(p[:,2]<high)&(grid[X,Y]+grid[x,y]>grid[X,y]+grid[x,Y])
    s.frame_set(1);deps=bpy.context.evaluated_depsgraph_get()
    refs={}
    for it in deps.object_instances:
        ob=it.object
        if ob.type not in ('MESH','CURVE','FONT','SURFACE')or not it.show_self or ob.hide_render:continue
        if it.is_instance and it.parent and it.parent.hide_render:continue
        M=it.matrix_world;bb=np.array([tuple(M@Vector(v))for v in ob.bound_box])
        if not overlap(bb.min(0,keepdims=True),bb.max(0,keepdims=True))[0]:continue
        key=ob.original.as_pointer()
        title='/'.join([o.name for o in ob.original.users_collection][:1]+[ob.name])
        if it.is_instance and it.parent:title+=' @ '+it.parent.name
        refs.setdefault(key,(ob.original,[]))[1].append((title,np.asarray(M,dtype='f4')))
    # Separate BVHs cap the temporary Python coordinate-list expansion.
    # Triangle indices remain global. Queries return the nearest valid hit
    # across every chunk rather than assuming internal seams are watertight.
    class Batches:
        def __init__(self):self.parts=[]
        def add(self,offset,xyz,tri):
            self.parts.append((int(offset),BVHTree.FromPolygons(xyz.tolist(),tri.tolist(),all_triangles=True)))
        def query(self,method,p,flags,distance):
            best=(None,None,None,None)
            for offset,bvh in self.parts:
                point,n,j,d=getattr(bvh,method)(p,*flags,distance)
                if j is not None and (best[3] is None or d<distance):
                    best=(point,n,j+offset,d)
                    distance=d
            return best
        def find_nearest(self,p,distance=1.0e6):
            return self.query('find_nearest',p,(),distance)
        def ray_cast(self,p,d,r):
            return self.query('ray_cast',p,(d,),r)
    tree=Batches();vp=[];ip=[];who=[];labels=[];base=0;facebase=0
    def flush():
        nonlocal facebase,base
        if not vp:return
        tree.add(facebase,np.concatenate(vp),np.concatenate(ip))
        facebase=len(who);vp.clear();ip.clear();base=0
    for raw,placements in refs.values():
        ob=raw.evaluated_get(deps)
        me=ob.data if ob.type=='MESH'else ob.to_mesh()
        if not me:continue
        me.calc_loop_triangles()
        if not len(me.loop_triangles):
            if ob.type!='MESH':ob.to_mesh_clear()
            continue
        verts=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',verts);verts=verts.reshape(-1,3)
        faces=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',faces);faces=faces.reshape(-1,3)
        for name,M in placements:
            xyz=verts@M[:3,:3].T+M[:3,3]
            tri=xyz[faces]
            mask=overlap(tri.min(1),tri.max(1))
            if not mask.any():continue
            idx,inv=np.unique(faces[mask].ravel(),return_inverse=True)
            vp.append(xyz[idx]);ip.append(inv.reshape(-1,3)+base);base+=len(idx)
            who.extend([len(labels)]*int(mask.sum()));labels.append(name)
            if len(who)-facebase>=183000:flush()
        if ob.type!='MESH':ob.to_mesh_clear()
    flush()
    report={'source':meta['name'],'batches':len(tree.parts),'sha256':meta.get('sha256'),'full_bevel':bevel,'traces':{},'shots':{},
            'sample_count':sum(len(v)for v in routes.values()),'mesh_triangles_in_corridor':len(who),
            'unpacked':[m.name for m in bpy.data.images if m.source=='FILE'and not m.packed_file]}
    log(len(who),'corridor triangles',report['sample_count'],'animation frames')
    def label(i):return labels[who[i]] if i is not None else 'none'
    for i,v in views.items():
        p,n,j,d=tree.find_nearest(v)
        report['shots'][i]=[round(d,4),label(j)]
        if d<.229:log('EYE',i,report['shots'][i])
    for name,pts in routes.items():
        alerts=defaultdict(list);floor=[];closest=[1.,1.,1.];prev=None
        for f,xyz in enumerate(pts,1):
            v=Vector(xyz)
            p,n,j,d=tree.ray_cast(v,(0,0,-1),3.02)
            if p is None:alerts['missing ground','none'].append(f)
            elif d<1.328 or d>1.944:alerts['height '+str(round(d,1)),label(j)].append(f)
            else:floor.append(round(d,3))
            if prev is not None:
                delta=v-prev
                if delta.length>.00002:
                    p,n,j,d=tree.ray_cast(prev,delta.normalized(),delta.length)
                    if p is not None:alerts['eye crosses',label(j)].append(f)
            prev=v
            for k,(dz,r,tag) in enumerate(((0.,.147,'eye'),(.59,.179,'body'),(1.09,.151,'knees'))):
                p,n,j,d=tree.find_nearest(v-Vector((0,0,dz)),.64)
                if p is not None:
                    closest[k]=min(closest[k],d)
                    if d<r:alerts[tag,label(j)].append(f)
        flags=[]
        for (tag,target),ids in alerts.items():
            l=u=ids[0]
            def record():
                flags.append(dict(type=tag,ob=target,first=l,last=u,xyz=[round(float(i),3)for i in pts[(l+u)//2-1]]))
            for t in ids[1:]:
                if t>u+1:record();l=t
                u=t
            record()
        report['traces'][name]=dict(frames=len(pts),max_step=round(float(np.linalg.norm(np.diff(pts,axis=0),axis=1).max()),4),
          view_change=angles[name],eye_clear_m=round(min(closest[0],.64),4),body_clear_m=round(min(*closest,.64),4),
          floor_range=[min(floor),max(floor)]if floor else None,flags=flags)
        log('WALK',meta['tracks'][name]['id'],name,'events',len(flags))
        if flags:log('FLAG',flags[:2])
    report['events']=sum(len(x['flags'])for x in report['traces'].values())
    dest.write_text(json.dumps(report,ensure_ascii=False,indent=2))
    log('AUDIT',dest,report['events'],'flags')
