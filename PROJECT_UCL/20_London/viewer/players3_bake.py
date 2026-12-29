"""Extract the articulated London cast without opening the full campus.

Weights in gait.py are integer multiples of 1/127. All up to five are kept
per vertex. Preserve Volume is reproduced with unit dual quaternions on Metal.
The motion bank is small enough to keep every authored cycling frame, including
the signal waits. Blender only evaluates complete meshes for verification.
"""
import bpy
from mathutils import Euler,Matrix,Quaternion,Vector
from pathlib import Path
from math import ceil
import io
import struct
import time
import hashlib
import numpy as np

from players3 import SRC,LIBS,VERTEX,MODEL

def get(rows,name,length,dtype='<f4'):
    arr=np.empty((len(rows),length),dtype=dtype)
    rows.foreach_get(name,arr.ravel())
    return arr

def channels(o):
    a=o.animation_data
    if not a or not a.action:return {}
    return {(c.data_path,c.array_index):c for l in a.action.layers
            for s in l.strips for bag in s.channelbags for c in bag.fcurves}

def controls(curves,path,rest):
    return tuple((curves.get((path,j)),v) for j,v in enumerate(rest))

def evaluate(keys,t):
    return tuple(c.evaluate(t) if c else v for c,v in keys)

def hip(h):
    return sum(1 for _ in h.parent_recursive)

class Motion:
    def __init__(self,arm,parts):
        # Compose the channel deltas in bind space. Blender's matrices are
        # column-vector transforms, and child translations are in the rest axes.
        self.arm=arm
        self.data=[]
        self.joints={}
        cn=channels(arm)
        for b in sorted(arm.data.bones,key=hip):
            k=b.name
            if b.inherit_scale!='FULL' or not b.use_inherit_rotation or not b.use_local_location:
                raise ValueError('Unexpected bone basis '+k)
            rest=b.matrix_local.copy()
            p='pose.bones["'+k+'"].'
            self.data.append((self.joints.get(b.parent.name,-1) if b.parent else -1,
                              rest,rest.inverted(),controls(cn,p+'location',(0.,0.,0.)),
                              controls(cn,p+'rotation_quaternion',(1.,0.,0.,0.))))
            self.joints[k]=len(self.data)-1
        self.rigid=[]
        for ob in parts:
            if ob.parent==arm:continue
            if ob.parent or ob.rotation_mode!='XYZ' or max(abs(s-1.) for s in ob.scale)>.00001:
                raise ValueError('Unsupported mechanical attachment '+ob.name)
            cn=channels(ob)
            self.joints[ob.name]=len(self.joints)
            self.rigid.append((controls(cn,'location',ob.location[:]),controls(cn,'rotation_euler',ob.rotation_euler[:])))
        a,b=arm.animation_data.action.frame_range
        self.period=b-a
        if a!=1 or b<2 or len(self.joints)>20:raise ValueError((arm.name,a,b,len(self.joints)))

    def poses(self,t):
        out=[]
        for parent,rest,inv,loc,rot in self.data:
            q=Quaternion(evaluate(rot,t))
            q.normalize()
            base=q.to_matrix().to_4x4()
            base.translation=Vector(evaluate(loc,t))
            cur=rest@base@inv
            if parent>=0:cur=out[parent]@cur
            out.append(cur)
        for loc,rot in self.rigid:
            cur=Euler(evaluate(rot,t),'XYZ').to_matrix().to_4x4()
            cur.translation=Vector(evaluate(loc,t))
            out.append(cur)
        return out

    def sample(self,periods):
        # Scalar-last quaternions for metal::float4. Apply sign continuity now
        # so interpolation between any neighbouring pair takes the short arc.
        result=np.empty((periods+1,len(self.joints),8),'<f4')
        for i,t in enumerate(np.linspace(1,self.period+1,periods+1)):
            for j,m in enumerate(self.poses(float(t))):
                q=m.to_quaternion()
                d=Quaternion((0,*m.translation))@q
                result[i,j]=(q.x,q.y,q.z,q.w,.5*d.x,.5*d.y,.5*d.z,.5*d.w)
        sign=np.sum(result[:-1,:,:4]*result[1:,:,:4],axis=-1)
        if np.any(abs(sign)<.1):raise ValueError('Skipped half turn in motion bank')
        result[1:]*=np.cumprod(np.where(sign<0,-1.,1.),axis=0)[:,:,None]
        if not np.isfinite(result).all():raise ValueError('Nonfinite pose')
        return result

class Materials:
    def __init__(self):
        self.data=[]
        self.textures={}
        self.images=[]

    def index(self,m):
        p=m.node_tree.nodes['Principled BSDF'].inputs
        albedo=tuple(p['Base Color'].default_value[:3])
        extra=p['Emission Strength'].default_value
        if max(p['Emission Color'].default_value[:3])<1.e-5:extra=0.
        slot=0
        for n in m.node_tree.nodes:
            if n.type!='TEX_IMAGE':continue
            im=n.image
            code=im.name.split(' ')[-1].split('.')[0]
            if not im.packed_file or im.colorspace_settings.name!='sRGB':
                raise ValueError('Expected a packed scan texture '+im.name)
            if code not in self.textures:
                data=im.packed_file.data
                if not data.startswith(b'\xff\xd8'):raise ValueError('Expected embedded JPEG')
                self.textures[code]=dict(slice=len(self.images),sha256=hashlib.sha256(data).hexdigest(),
                                   width=im.size[0],height=im.size[1],bytes=len(data))
                self.images.append(data)
            slot=self.textures[code]['slice']+1
        key=(*albedo,p['Roughness'].default_value,p['Metallic'].default_value,
             p['Coat Weight'].default_value,extra,slot)
        if key not in self.data:self.data.append(key)
        return self.data.index(key)

    def write(self,out):
        out.write(np.asarray(self.data,'<f4').tobytes())
        for im in self.images:
            out.write(struct.pack('<I',len(im)))
            out.write(im)
            out.write(bytes((-out.tell())%16))

def weights(ob,me,motion):
    skin=np.zeros((len(me.vertices),5),'<u2')
    if ob.parent!=motion.arm:
        skin[:,0]=(motion.joints[ob.name]<<8)|127
        return skin
    joint=[motion.joints[g.name] for g in ob.vertex_groups]
    if len(joint)==1:
        skin[:,0]=(joint[0]<<8)|127
        return skin
    for v in me.vertices:
        n=0
        for g in v.groups:
            weight=round(g.weight*127.)
            if weight<=0:continue
            if n>=5:raise ValueError('More than five influences at '+ob.name)
            if abs(g.weight-weight/127.)>.0001:raise ValueError('Weight not on source lattice')
            skin[v.index,n]=(joint[g.group]<<8)|weight
            n+=1
        if n==0:raise ValueError('Unweighted vertex in '+ob.name)
    return skin

def read_part(ob,me,rig,materials):
    """Emit one vertex per UV/normal split, preserving smooth or flat shading."""
    me.calc_loop_triangles()
    p=get(me.vertices,'co',3)
    if not np.isfinite(p).all():raise ValueError('Mesh contains invalid coordinate')
    corners=get(me.loops,'vertex_index',1,'<i4').ravel()
    triangles=get(me.loop_triangles,'loops',3,'<i4')
    vec=get(me.corner_normals,'vector',3)
    skin=weights(ob,me,rig)
    mats=np.asarray([materials.index(m) for m in me.materials],'<u2')
    indices=get(me.polygons,'material_index',1,'<i4').ravel()
    counts=get(me.polygons,'loop_total',1,'<i4').ravel()
    v=np.zeros(len(corners),dtype=VERTEX)
    v['p']=p[corners]
    v['skin']=skin[corners]
    v['n'][:,:3]=np.rint(np.clip(vec,-1.,1.)*127.).astype('i1')
    v['mat']=np.repeat(mats[indices],counts)
    if ob.get('study'):
        uv=get(me.uv_layers.active.data,'uv',2)
        if uv.min()<-.0001 or uv.max()>1.0001:raise ValueError(('UV bounds',uv.min(),uv.max()))
        uv[:,1]=1.-uv[:,1]
        v['uv']=np.rint(np.clip(uv,0.,1.)*65535.).astype('<u2')
        # This is the undeformed Generated height used by people.tint.
        h=get(ob.data.vertices,'co',3)[:,2]
        ht=(h-min(h))/max(np.ptp(h),1.e-6)
        t=np.minimum((ht-.39)/(.525-.39),(.857-ht)/(.857-.765))
        t=np.clip(t,0.,1.)
        v['n'][:,3]=np.rint(127*t*t*(3.-2.*t))[corners].astype('i1')
    # Store one copy when two adjacent corner attributes are equal, but
    # preserve the discontinuity at every island boundary and hard edge.
    raw=v.view('V32')
    _,keep,remap=np.unique(raw,return_index=True,return_inverse=True)
    # Preserve first-use locality rather than lexicographic byte order.
    order=np.argsort(keep)
    inverse=np.empty_like(order)
    inverse[order]=np.arange(len(keep))
    remap=inverse[remap.ravel()[triangles]]
    return v[keep[order]],remap.astype('<u4'),p,skin

def rotate(q,v):
    return v+2.*np.cross(q[...,:3],np.cross(q[...,:3],v)+q[...,3:4]*v)

def deform(p,skin,dq):
    """Double-precision CPU mirror of the vertex program, for numerical checks."""
    r=np.zeros((len(p),8),float)
    for k in range(5):
        w=skin[:,k]&255
        ix=w>0
        if not ix.any():break
        value=dq[skin[ix,k]>>8]
        sign=np.sum(value[:,:4]*r[ix,:4],axis=-1)
        r[ix]+=value*np.where(sign<0.,-w[ix].astype(float),w[ix])[:,None]
    r/=np.linalg.norm(r[:,:4],axis=1,keepdims=True)
    q=r[:,:4];d=r[:,4:]
    return rotate(q,p)+2.*(q[:,3:]*d[:,:3]-d[:,3:]*q[:,:3]+np.cross(q[:,:3],d[:,:3]))

def interpolate(poses,x):
    j=min(int(x),len(poses)-2)
    t=x-j
    r=poses[j]*(1.-t)+poses[j+1]*t
    return r/np.linalg.norm(r[:,:4],axis=1,keepdims=True)


def shoe_centres(p,skin):
    low=np.where(p[:,2]<np.min(p[:,2])+.13)[0]
    if len(low)<4:raise ValueError('Insufficient foot samples')
    x=p[low,0]
    c=np.percentile(x,[15,85])
    for _ in range(4):
        left=x<np.mean(c)
        if left.all() or not left.any():break
        c=np.array([np.mean(x[left]),np.mean(x[~left])])
    return [low[left],low[~left]]

def contact(body,poses,mode):
    # A diffuse contact lobe follows the actual loaded part of each shoe.
    # Seated footprints do not receive a projected mark on the step below.
    out=np.zeros((len(poses),3,4),'<f4')
    if mode==2:return out
    if mode==3:
        for j,y in enumerate((-.428,.628)):out[:,j]=[0.,y,0.,.53]
    p,skin=body
    feet=shoe_centres(p,skin)
    if mode==3:feet=feet[:1]
    for j,idx in enumerate(feet):
        if not len(idx):continue
        s=skin[idx];v=p[idx]
        for a in range(0,len(poses),96):
            # Apply just the relevant foot influences, in blocks of up to 96 poses.
            frames=poses[a:a+96]
            r=np.zeros((len(frames),len(v),8),'<f4')
            for k in range(5):
                w=(s[:,k]&255).astype('f4')
                if not np.any(w):break
                t=frames[:,s[:,k]>>8]
                sign=np.sum(t[:,:,:4]*r[:,:,:4],axis=-1)
                r+=t*np.where(sign<0,-w[None,:],w[None,:])[:,:,None]
            r/=np.linalg.norm(r[:,:,:4],axis=2,keepdims=True)
            q=r[:,:,:4];d=r[:,:,4:]
            y=rotate(q,v)+2.*(q[:,:,3:]*d[:,:,:3]-d[:,:,3:]*q[:,:,:3]+np.cross(q[:,:,:3],d[:,:,:3]))
            z=y[:,:,2].min(axis=1)
            weight=np.maximum(0.,z[:,None]+.043-y[:,:,2])**2
            xy=(weight[:,:,None]*y[:,:,:2]).sum(1)/weight.sum(1,keepdims=True)
            lobe=np.column_stack([xy,z,np.ones(len(z))])
            out[a:a+len(frames),2 if mode==3 else j]=lobe
    return out

def lod(vertex,triangles,grid,protect_limbs):
    """Spatial collapse for distant silhouettes. Keep the original UV at each
    texel boundary while collapsing *positions and their skin weights* together.
    A joint guard keeps the two legs separate during a stride.
    """
    if grid<=0:return vertex,triangles
    pos=vertex['p']
    cell=np.rint(pos/grid).astype('<i4')
    if protect_limbs:
        s=vertex['skin']
        major=s[np.arange(len(s)),(s&255).argmax(axis=1)]>>8
        cell=np.column_stack([cell,major.astype('<i4')])
    key=cell.view('V'+str(cell.shape[1]*4)).ravel()
    _,m=np.unique(key,return_inverse=True)
    m=m.ravel()
    rank=np.sum((pos-cell[:,:3]*grid)**2,axis=1)
    order=np.lexsort((rank,m))
    begin=np.r_[True,np.diff(m[order])!=0]
    centre=order[begin][m]
    faces=centre[triangles]
    keep=(faces[:,0]!=faces[:,1])&(faces[:,0]!=faces[:,2])&(faces[:,1]!=faces[:,2])
    if not keep.any():return vertex[:0],triangles[:0]
    use,ix=np.unique(triangles[keep],return_inverse=True)
    data=vertex[use].copy()
    data['p']=vertex['p'][centre[use]]
    data['skin']=vertex['skin'][centre[use]]
    return data,ix.reshape(-1,3).astype('<u4')

def verify_pose(scene,model,span,poses,sources,mechanical):
    """Compare all vertices, including helmet, moving wheel and accessories."""
    if mechanical:
        frames=[1.,8.625,17.,41.175,80.375,181.,278.,619.25,975.,1367.,1441.]
    elif span<45:
        frames=[1.,4.25,8.625,11.,15.44,19.502,1.+span]
    else:
        frames=[1.,1.+span*.17,1.+span*.33,1.+span*.72,1.+span]
    stats=[]
    for t in frames:
        scene.frame_set(int(t),subframe=t-int(t))
        dk=bpy.context.evaluated_depsgraph_get()
        x=(len(poses)-1)*(t-1)/span
        dq=interpolate(poses,x)
        for o,p,skin in sources:
            eo=o.evaluated_get(dk)
            ref=get(eo.data.vertices,'co',3)
            if len(ref)!=len(p):continue
            if not o.parent:
                M=np.array(eo.matrix_world,float)
                ref=ref@M[:3,:3].T+M[:3,3]
            err=np.linalg.norm(deform(p,skin,dq)-ref,axis=1)
            stats.append(dict(name=o.name,frame=round(t,3),max_mm=round(float(1000.*err.max()),5),
                              rms_mm=round(float(np.sqrt(np.mean(err**2))*1000.),5),points=int(len(p))))
    worst=max(stats,key=lambda r:r['max_mm'])
    return dict(frames=len(frames),samples=sum(s['points'] for s in stats),worst=worst,
                rms_peak_mm=max(s['rms_mm'] for s in stats))

def compile_model(col,dg,materials):
    arm=next(o for o in col.objects if o.type=='ARMATURE')
    parts=sorted([o for o in col.objects if o.type=='MESH'],key=lambda o:o.name)
    moving=col.name.startswith('Pedal')
    reader=col.name.startswith('Reader ')
    seated=reader or col.name.startswith(('Seat ','Bench '))
    rig=Motion(arm,parts)
    if reader:
        rig.period=float(arm.get('period',rig.period))
        if rig.period<=0 or not rig.period.is_integer():raise ValueError('Invalid reading period '+arm.name)
    # Fractional viewer frames need finer sampling than the authored keys,
    # especially while changing the support foot. Preserve every pedalling
    # quarter frame, every twelfth of a walk frame, and slower idle gestures.
    mode=3 if moving else 2 if seated else 1 if rig.period<45 else 0
    intervals=ceil(rig.period*(4. if moving else 12. if mode==1 else 2. if reader else .5))
    poses=rig.sample(intervals)
    pieces=[];index=[[],[],[]];offset=0
    sources=[]
    body=None
    for o in parts:
        mesh=o.evaluated_get(dg).data
        v,t,p,skin=read_part(o,mesh,rig,materials)
        sources.append((o,p,skin))
        if o.get('study'):body=(p,skin)
        for k,cell in enumerate((0.,.044,.083)):
            w,f=lod(v,t,cell,bool(o.get('study')))
            if len(w)==0:continue
            pieces.append(w);index[k].append(f+offset);offset+=len(w)
    if body is None:raise ValueError('Scan not found in '+col.name)
    feet=contact(body,poses,mode)
    v=np.concatenate(pieces)
    indices=[np.concatenate(rows).astype('<u4').ravel() for rows in index]
    count=[len(idx) for idx in indices]
    # Local-space conservative culling bounds include the helmet, canopy
    # and cycle. They are independent of stance and the root heading.
    center=(.98 if mode<2 else (.285 if mode==2 else .992))
    radius=(1.41 if mode<2 else (1.158 if mode==2 else 1.736))
    header=MODEL.pack(col.name.encode('ascii'),len(v),*count,len(rig.joints),len(poses),mode,0,
                      rig.period,center,radius,0.)
    blob=b''.join([header,v.tobytes(),*(x.tobytes() for x in indices),poses.tobytes(),feet.tobytes()])
    blob+=bytes((-len(blob))%16)
    note=dict(model=col.name,code=arm['study'],period=int(rig.period),joints=len(rig.joints),
              vertices=len(v),triangles=[i//3 for i in count],samples=len(poses),
              parts=len(parts),bytes=len(blob))
    return blob,note,poses,sources

def restore(base,materials,geometry):
    """Recover the exact palette, JPEGs and aligned mesh records of a verified
    non-Reader archive before adding a new library, without running Blender
    on the three original rig files. No scanned texture gets recompressed.
    """
    static,lib=base
    nm=lib['materials']
    materials.data=list(map(tuple,np.frombuffer(static,'<f4',count=nm*8).reshape(-1,8)))
    k=nm*32
    materials.textures=dict(lib['textures'])
    for slot,info in enumerate(sorted(materials.textures.values(),key=lambda v:v['slice'])):
        size,=struct.unpack_from('<I',static,k)
        if size!=info['bytes'] or slot!=info['slice']:raise ValueError('Invalid cast texture table')
        k+=4
        materials.images.append(static[k:k+size])
        k=(k+size+15)&~15
    models=list(lib['models'])
    if sum(m['bytes'] for m in models)+k!=len(static):raise ValueError('Incorrect mesh table')
    geometry.write(memoryview(static)[k:])
    return models

def bake(verify=False,libraries=LIBS,base=None):
    import roster
    mats=Materials()
    models=[]
    geometry=io.BytesIO()
    if base:
        assert not verify and libraries==LIBS+('Pages',)
        models=restore(base,mats,geometry)
        libraries=('Pages',)
        print('Extending verified base bank with Pages',flush=True)
    for name in libraries:
        t=time.monotonic()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        with bpy.data.libraries.load(str(SRC/(name+'.blend')),link=False) as (a,b):
            prefix=('Reader ',) if name=='Pages' else ('Cast ','Seat ','Bench ','Pedal ')
            b.collections=[c for c in a.collections if c.startswith(prefix)]
            if not b.collections:raise ValueError('No cast in '+name+'.blend')
        arms=[];cases=[]
        for col in b.collections:
            scene.collection.children.link(col)
            arm=next(o for o in col.objects if o.type=='ARMATURE')
            arms.append(arm)
            arm.data.pose_position='REST'
        scene.frame_set(1)
        graph=bpy.context.evaluated_depsgraph_get()
        for col in sorted(b.collections,key=lambda c:c.name):
            blob,model,poses,sources=compile_model(col,graph,mats)
            geometry.write(blob);models.append(model)
            if verify:cases.append((model,poses,sources))
        if verify:
            for arm in arms:arm.data.pose_position='POSE'
            scene.frame_set(1)
            for model,poses,sources in cases:
                rec=verify_pose(scene,model['model'],model['period'],poses,sources,name=='Runners')
                model['check']=rec
                issue=rec['worst']
                print(model['model'],'max',issue['max_mm'],'mm at',issue['frame'],issue['name'],
                      'rms peak',rec['rms_peak_mm'],flush=True)
        print(name,len(b.collections),'templates in %.1f s'%(time.monotonic()-t),flush=True)
    out=io.BytesIO()
    mats.write(out)
    out.write(geometry.getbuffer())
    info=dict(models=models,textures=mats.textures,materials=len(mats.data),credit=roster.CREDIT)
    return out.getvalue(),info

