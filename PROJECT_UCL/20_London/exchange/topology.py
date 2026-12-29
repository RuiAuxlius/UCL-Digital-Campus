"""Triangulate the UCL geo arrays without importing Blender or allocating one object per face."""
import numpy as np
import shapely as sh
from collections import Counter

def _subdivide(V,loop):
    """Project on the principal plane; preserve vertex identity and the original winding."""
    P=V[loop].astype('f8')
    P-=P[0]
    normal=np.cross(P,np.roll(P,-1,axis=0)).sum(axis=0)
    a=int(np.argmax(abs(normal)))
    if abs(normal[a])<1.e-15:return None
    pts=P[:,[(a+1)%3,(a+2)%3]]
    poly=sh.Polygon(pts)
    if not poly.is_valid:
        poly=poly.buffer(0)
    if poly.is_empty:return None
    lookup={tuple(p):i for p,i in zip(pts,loop)}
    out=[]
    for f in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
        coords=list(f.exterior.coords)[:3]
        if any(c not in lookup for c in coords):return None
        a1,b,c=[lookup[x] for x in coords]
        out.append((a1,b,c) if f.exterior.is_ccw==(normal[a]>0) else (a1,c,b))
    return out or None

def _face_normals(V,T):
    p=V[T[:,0]]
    return np.cross(V[T[:,1]]-p,V[T[:,2]]-p)

def topology(record,stats):
    pos,ids,starts,name=record
    V=np.asarray(pos,dtype='<f4').reshape(-1,3)
    ids=np.asarray(ids,dtype='<i4')
    starts=np.asarray(starts,dtype='<i4')
    ends=np.empty_like(starts);ends[:-1]=starts[1:];ends[-1]=len(ids)
    assert np.isfinite(V).all(),name
    assert ids.min()>=0 and ids.max()<len(V),name
    counts=ends-starts
    stats['sourceFaces']+=len(counts);stats['sourceVertices']+=len(V)
    stats['shortLoops']+=int(np.sum(counts<3))
    F=[]
    # Triangles need no work. For quads select diagonal 1–3 where 0–2 lies outside.
    J=ids[starts[counts==3,None]+np.arange(3)]
    if len(J):F.append(J)
    Q=ids[starts[counts==4,None]+np.arange(4)]
    if len(Q):
        A=Q[:,[0,1,2]];B=Q[:,[0,2,3]]
        bad=np.einsum('ij,ij->i',_face_normals(V,A),_face_normals(V,B))<=0
        if bad.any():
            R=Q[bad]
            A[bad]=R[:,[1,2,3]];B[bad]=R[:,[1,3,0]]
            stats['alternateDiagonals']+=int(bad.sum())
        F.extend([A,B])
    # Vectorised fans are exact for convex end caps. Detect reversed wedges on deep recesses.
    mask=counts>4
    if mask.any():
        J=starts[mask];n=counts[mask]-2
        start=np.cumsum(n,dtype='i4')-n
        i=np.repeat(J,n);j=i+np.arange(len(i),dtype='i4')-np.repeat(start,n)+1
        T=np.column_stack([ids[i],ids[j],ids[j+1]])
        N=_face_normals(V,T)
        A=np.add.reduceat(N,start,axis=0)
        dots=np.einsum('ij,ij->i',np.repeat(A,n,axis=0),N)
        bad=np.minimum.reduceat(dots,start)<0
        if bad.any():
            extra=[]
            for k in np.flatnonzero(bad):
                replacement=_subdivide(V,ids[J[k]:J[k]+n[k]+2])
                if replacement:
                    extra.extend(replacement);stats['concaveCaps']+=1
                else:
                    bad[k]=False;stats['fallbackCaps']+=1
            T=T[~np.repeat(bad,n)]
            if len(extra):F.append(np.asarray(extra,dtype='<i4'))
        F.append(T)
    if not F:return
    T=np.concatenate(F)
    N=_face_normals(V,T)
    valid=np.einsum('ij,ij->i',N,N)>1.e-32
    if not valid.all():
        stats['degenerateTrianglesRemoved']+=int((~valid).sum())
        T=T[valid];N=N[valid]
    if len(T):
        used=np.zeros(len(V),dtype='?');used[T]=True
        if not used.all():
            T=(np.cumsum(used,dtype='i4')-1)[T];V=V[used]
        return V,T,N

def shading(V,T,N,smooth,scale):
    smoothN=None
    if smooth:
        smoothN=np.zeros_like(V)
        for i in range(3):
            np.add.at(smoothN,T[:,i],N)
        lens=np.linalg.norm(smoothN,axis=1)
        bad=lens<1.e-16
        if bad.any():
            smoothN[bad]=[0.,0.,1.];lens[bad]=1.
        smoothN/=lens[:,None]
    if not scale:return V,T,smoothN,None
    # Duplicate only edges crossing a projection seam. Unit repeat lengths in metres.
    axis=np.argmax(abs(N),axis=1)
    ids,idx=np.unique(T+axis.astype('i4')[:,None]*len(V),return_inverse=True)
    src=ids%len(V);a=ids//len(V)
    V=V[src]
    if smoothN is not None:smoothN=smoothN[src]
    u=np.where(a==0,V[:,1],V[:,0])/float(scale[0])
    v=np.where(a==2,-V[:,1],-V[:,2])/float(scale[1])
    uv=np.column_stack([u,v]).astype('<f4')
    return V,idx.reshape(T.shape),smoothN,uv

def material_type(key):
    k=key.lower()
    if k.startswith(('flute_','dado_','carving_','attic_')):k=k.split('_',1)[1]
    if k in ('fineblock','greenblock','boltstone','rampedge','tessel','terraceflag','limestone','tabletstone'):
        return 'concrete_floor_worn_02',(3.24,3.24)
    if k in ('grass','farpark','meadow','ldgrass','ldturf','egrass','lawn','gardenlawn','sqgrass'):
        return 'sparse_grass',(2.76,2.76)
    if k in ('phloem','phloembean','planebark','barkplane'):
        return 'bark_platanus',(1.6,2.46)
    if k in ('concrete','concretefine','ldconcrete','mgconcrete','ldconcretedark','paleconcrete','greyconcrete'):
        return 'brushed_concrete_03',(2.87,2.87)
    if k.startswith(('gatestock','ldstock','farstock')):return 'brown_brick_02',(2.247,2.154)
    if k in ('asphalt','sidewalk','ldasphalt','eastroad','roadbase','ldpath','ldground','farroad') or k.startswith('paving'):
        return 'asphalt_02',(3.2,3.2)
    if 'brick' in k or k.startswith(('ldstock','stock')) or k in ('farstock','mgred','mgbrindle'):
        if k in ('brickjoint','brickheader','brickface','brickslip'):return None,None
        return 'mixed_brick_wall',(2.17,2.12)
    if k in ('stone','trim','pale','soot','step','granite','mortar','ashlar','limestonemould','chalkfill','ldbath','ldbuff','lddove') or k.startswith(('caen','limestone','portland','mgstone')):
        return 'old_sandstone_02',(2.32,2.32)
    if ('plaster' in k or 'concrete' in k or k in ('wallivory','ldplaster')):
        return 'rough_plaster_03',(2.71,2.71)
    if k in ('bark','phloem','phloembean','phloemtip'):
        return 'tree_bark_03',(1.3,2.08)
    return None,None

