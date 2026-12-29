"""Cut the adjacent block on three planes and mount on a local plinth.
No top cap, shadow texture or substitute geometry on the studied facade.
"""
from study import *
def part(tag,limits=((-4.05,-6.325,-.42),(26.273,9.645,25.08)),remap=(),select=None,plinth=True):
 dt=[('face','f4',(3,3)),('color','f4',(4,)),('packet','u4')]
 a=np.memmap(T/(tag+'.bin'),dt,'r')
 if select is not None:a=a[select(a['packet'])]
 if remap:
  old=np.isin(a['packet'],remap)
  v=a['face'][old].reshape(-1,3)
  # Packet indices only valid in the 011 travel model. Reject stale meshes.
  assert np.allclose(v.min(axis=0),[0.,-.91,-.20],atol=.143) and np.allclose(v.max(axis=0),[48.71,11.36,17.50],atol=.144),(v.min(axis=0),v.max(axis=0))
  assert sorted(np.unique(a['packet'][old]).tolist())==list(remap)
  a=a[~old]
 lo=np.array(limits[0]);hi=np.array(limits[1])
 ext=a['face'].min(axis=1);far=a['face'].max(axis=1)
 meet=((ext<hi)&(far>lo)).all(axis=1)
 inside=((ext>=lo)&(far<=hi)).all(axis=1)&meet
 keep=a[inside];v=keep['face'];c=keep['color'][:,:3]
 clip=a[meet&~inside]
 pieces=[];colors=[]
 for row in clip:
  p=list(row['face'].astype('f8'))
  for k in range(3):
   if not p:break
   for sign,level in ((1,lo[k]),(-1,hi[k])):
    u=[]
    for x,y in zip(p,p[1:]+p[:1]):
     i=sign*(x[k]-level)>=0;j=sign*(y[k]-level)>=0
     if i:u.append(x)
     if i!=j:
      t=(level-x[k])/(y[k]-x[k]);u.append(x+t*(y-x))
    p=u
  for i in range(2,len(p)):
   pieces.append([p[0],p[i-1],p[i]]);colors.append(row['color'][:3])
 # Muted grey cut edge, separated from street paving. Includes a thin
 # underlay at z=-.024 m where detailed paving is shorter than the crop.
 def block(xl,xr,yl,yr,zl,zr,col):
  vs=[((xl,xr)[j],(yl,yr)[k],h)for h in(zl,zr)for j,k in ((0,0),(1,0),(1,1),(0,1))]
  for i,j,k,l in g.CUBE:
   pieces.extend([(vs[i],vs[j],vs[k]),(vs[i],vs[k],vs[l])]);colors.extend([col,col])
 if plinth:block(lo[0],hi[0],lo[1],hi[1],-.43,-.119,[.145,.173,.171])
 if plinth:block(lo[0],hi[0],lo[1],hi[1],-.122,-.024,[.236,.231,.219])
 if pieces:v=np.concatenate((v,pieces));c=np.concatenate((c,colors))
 v=v.astype('f4');c=np.clip(c,.016,.89).astype('f4')
 a=np.round(v*512);k=(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])**2).sum(axis=1)>.01
 return v[k],c[k]
def square():
 # Quoin's pavement is between y = -6.115 and the facade. The surrounding
 # block gets no above-ground podium and no imported strip over the areas.
 parts=[]
 def window(lo,hi,fn):
  v,c=part('quoin',(lo,hi),select=fn,plinth=False)
  assert len(v)>1
  parts.append((v,c))
 road=lambda p:np.isin(p,(0,1,2790,2791,2792,2793,21050,21051,21052,21053,21054))
 window((-9.,-15.79,-.76),(97.91,-6.114,.469),road)
 window((-9.,-6.115,-.76),(.018,21.,.252),road)
 window((78.49,-6.115,-.768),(97.91,21.36,.314),road)
 window((-9.875,-5.91,-.411),(.023,21.937,28.43),lambda p:(p>=26443)&(p<=26534))
 window((78.513,-2.791,-.242),(97.91,18.071,31.91),lambda p:(p>=6047)&(p<=6424))
 window((-.12,20.949,-.76),(78.49,31.742,.313),road)
 return tuple(np.concatenate(q)for q in zip(*parts))
