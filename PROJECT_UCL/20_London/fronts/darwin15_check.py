"""Independent route / shape checks. Uses no Blender or GPU.
Run from 20_London with ../../.venv/bin/python -B fronts/darwin15_check.py
"""
from pathlib import Path
import numpy as np
import sys,math,json
import shapely
import darwin15 as m
from darwin15_walk import RAMP_EDGE,RAMP_BACK
from street15 import compile_routes
from study import packets
from archive import Writer
D=m.D;T=D/'tests/Darwin15'
O=np.array([m.X0,m.Y0,0.])

def geometry():
 m.build()
 writer=Writer(m)
 blob=writer.data()
 meta=writer.record(T/'Darwin.glb',blob)
 assert not meta['degenerates'] and not m.g.TEXT
 data=packets(m.colors)
 v=np.concatenate([q for q,c in data]).astype('f4')
 assert len(v)==meta['triangles']
 assert np.isfinite(v).all()
 meta={k:v for k,v in meta.items()if k not in ('file','sha256','bytes','foot')}
 meta['faces']=sum(len(q[2])for q in m.g.DATA.values())
 meta['bytes_glb']=len(blob)
 print('Shape',meta,flush=True)
 return v,meta

def retained():
 # Source only the stair and lecture-theatre geometry, without a host scene.
 m.g.DATA.clear();m.g.REFS.clear()
 sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus')]
 import eng_darwin as old
 old.stair()
 old.hall()
 old.curved_rows()
 m.g.DATA={k:v for k,v in m.g.DATA.items()if k[2]!='screenBlue'}
 pal={k[2]:'aaaaaa'for k in m.g.DATA}
 return np.concatenate([p for p,c in packets(pal)]).astype('f4')-O.astype('f4')

def intersection(p,h,v):
 # Triangle vs box separating axis test. X,Y,Z are handled in broad phase.
 # Test all three edge / box-normal cross products and the face axis.
 v=v-p[:,None,:]
 e=np.roll(v,-1,axis=1)-v
 keep=np.ones(len(v),bool)
 def slab(a):
  b=np.sum(v*a[:,None,:],axis=2)
  r=np.abs(a)@h
  return (b.min(axis=1)<=r+1e-7)&(b.max(axis=1)>=-r-1.e-7)
 keep&=slab(np.cross(e[:,0],e[:,1]))
 for i in range(3):
  for axis in np.eye(3):
   keep&=slab(np.cross(e[:,i],axis))
 return keep

class Scene:
 def __init__(self,v):
  self.v=v
  self.lo=v.min(axis=1);self.hi=v.max(axis=1)
  self.a=self.lo.min(axis=0);self.b=self.hi.max(axis=0)
  self.tree=shapely.STRtree(shapely.box(self.lo[:,0],self.lo[:,1],self.hi[:,0],self.hi[:,1]))
 def near(self,p,r=.45):
  return np.all((p<=self.b+r)&(p>=self.a-r),axis=1)
 def broad(self,p,h):
  q=self.tree.query(shapely.box(p[:,0]-h[0],p[:,1]-h[1],p[:,0]+h[0],p[:,1]+h[1]))
  i,t=q
  keep=(p[i,2]+h[2]>=self.lo[t,2])&(p[i,2]-h[2]<=self.hi[t,2])
  return i[keep],t[keep]
 def check(self,p,w,z0,z1):
  half=np.array([w,w,(z1-z0)/2])
  body=p+np.array([0,0,(z1+z0)/2])
  ii=np.flatnonzero(self.near(body,float(max(half))))
  bad=[]
  for a in range(0,len(ii),96):
   ids=ii[a:a+96]
   i,t=self.broad(body[ids],half)
   if not len(i):continue
   z=intersection(body[ids[i]],half,self.v[t])
   if not z.any():continue
   for n in np.unique(i[z]):
    idx=int(ids[n]);k=t[z&(i==n)][0]
    bad.append(dict(i=idx,p=(p[idx]+O).round(4).tolist(),obstacle=(self.v[k]+O).round(4).tolist()))
  return bad
 def proximity(self,p,r=.704):
  # Independent radial check in horizontal projection. For clear routes the
  # closest feature is always on a clipped edge or on one of the end cuts.
  # Match the vertical cylinder of the neighbouring Engineering study.
  a,b=-1.212,.236
  best=(float(r),-1)
  def distance(u,v):
   u=u[:,:2];d=v[:,:2]-u
   t=np.clip(-(u*d).sum(axis=1)/np.maximum((d*d).sum(axis=1),1.e-22),0,1)
   return np.linalg.norm(u+t[:,None]*d,axis=1)
  for s in range(0,len(p),142):
   q=p[s:s+142]
   i,t=self.broad(q+[0,0,(a+b)/2],[r,r,(b-a)/2])
   if not len(i):continue
   tri=self.v[t]-q[i,None,:]
   cut={a:[],b:[]}
   d=np.full(len(i),np.inf)
   for j in range(3):
    u=tri[:,j];v=tri[:,(j+1)%3];w=v-u;h=w[:,2]
    dz=np.where(np.abs(h)>1.e-10,h,1.e-11)
    l=(a-u[:,2])/dz;z=(b-u[:,2])/dz
    x=np.minimum(l,z);y=np.maximum(l,z)
    keep=(x<=1)&(y>=0)
    u1=u+w*np.clip(x,0,1)[:,None];u2=u+w*np.clip(y,0,1)[:,None]
    d[keep]=np.minimum(d[keep],distance(u1[keep],u2[keep]))
    for edge,h in ((a,l),(b,z)):
     cut[edge].append(((h>=0)&(h<=1),u+w*h[:,None]))
   for entries in cut.values():
    for j in range(3):
     (i0,u),(i1,v)=entries[j],entries[(j+1)%3]
     keep=i0&i1
     d[keep]=np.minimum(d[keep],distance(u[keep],v[keep]))
   j=np.argmin(d)
   if d[j]<best[0]:best=(float(d[j]),int(s+i[j]))
  return best
 def ground(self,p):
  # For each ray find the nearest supporting level. Count sub-centimetre
  # mortar lines and mat strips as part of the neighbouring paving.
  valid=[]
  for a in range(0,len(p),88):
   pts=p[a:a+88]
   ray=pts-[.0,.0,1.64]
   i,t=self.broad(ray,[.003,.003,.38])
   v=self.v[t]
   u=v[:,1]-v[:,0];w=v[:,2]-v[:,0]
   def cross(a,b):return a[:,0]*b[:,1]-a[:,1]*b[:,0]
   den=cross(u,w)
   good=np.abs(den)>1.e-9
   d=np.where(good,den,1)
   o=ray[i]-v[:,0];s=cross(o,w)/d;b=cross(u,o)/d
   h=v[:,0,2]+u[:,2]*s+w[:,2]*b
   good&=(s>=-.0001)&(b>=-.0001)&(b+s<=1.0001)&(h<pts[i,2]-1.215)
   level=np.full(len(pts),-np.inf)
   np.maximum.at(level,i[good],h[good])
   valid.extend(pts[:,2]-level)
  return np.array(valid)

def check(verify=True):
 T.mkdir(exist_ok=True)
 src=D/'logs/UCL_014.json'
 info=json.loads(src.read_text())
 prior={t:np.array(info['routes'][t])for t,r in info['tracks'].items()if r['id']in m.REROUTE}
 v,out=geometry()
 scene=Scene(v)
 stair=Scene(retained())
 errors=[]
 new={}
 for t,k,w,was in compile_routes(info,[m]):
  p=np.array(w['way'])
  if was is not None:
   original=prior[t]
   assert np.array_equal(original[[0,-1]],p[[0,-1]])
   assert np.allclose(original[10:],p[-len(original[10:]):],atol=1.e-8)
  assert np.all(np.isfinite(w['angles']))
  keys=w['keys']
  new[k]=np.column_stack([np.interp(np.arange(1,keys[-1]+1),keys,x)for x in w['positions'].T])-O
 out['guidance']=dict(width_glass_leaf_clear=1.8,rises=6,rise=m.H,tread=m.T,platform_depth=m.PAD,handrails=3,ramp_width=RAMP_EDGE-RAMP_BACK,estimated_stair_offset=m.DOOR-m.STAIR)
 out['views']=[]
 for k,(v,q,mm)in {**m.REFRAME,**{k:(v,q,mm)for k,_,v,q,mm in m.cameras()}}.items():
  bad=scene.check(np.array([v]),.099,-.09,.094)
  if bad:errors.append((k,'static',bad[:1]))
  out['views'].append(dict(id=k,eye=(np.array(v)+O).round(4).tolist(),target=(np.array(q)+O).round(4).tolist(),lens=float(mm),clashes=len(bad)))
 out['routes']={}
 for k,pt in new.items():
  bad=scene.check(pt,.228,-1.313,.17)+stair.check(pt,.228,-1.313,.17)
  active=pt[:,1]<(m.Y0*-1-11.883)
  hi=np.minimum(scene.ground(pt[active]),stair.ground(pt[active]))
  off=np.flatnonzero(~((hi>1.431)&(hi<1.797)))
  r=next(t for t in info['tracks'].values()if t['id']==k)
  row=dict(frames=len(pt),length=r['length'],peak_turn=r['angle_step'],samples_ground=len(hi),min_eye=float(hi.min()),max_eye=float(hi.max()),missing_floor=len(off),clashes=len(bad))
  gap,n=min(scene.proximity(pt),stair.proximity(pt))
  assert gap>.257
  row['separation_min']=round(gap,4)
  row['separation_point']=(pt[n]+O).round(4).tolist()
  print(k,row,flush=True)
  if bad:errors.append((k,'route',bad[:2]))
  if len(off):
   errors.append((k,'floor',[(list((pt[active][i]+O).round(4)),hi[i])for i in off[:4]]))
  out['routes'][k]=row
 for context in ('eyes','motion'):
  a=np.load(D/f'logs/UCL_014_{context}.npz')
  q=out[context]=dict(sets=0,samples=0,checked=0,intersections=0)
  for k in a.files:
   v=a[k]
   q['sets']+=1;q['samples']+=len(v)
   if context=='eyes' and int(k)in {*m.REFRAME,*new.keys()}:continue
   pt=v[:,:3]-O
   if context=='eyes':
    ids=scene.near(pt,1.331)
    dim=(.104,-.103,.111) if len(pt)==1 else (.208,-1.279,.142)
   else:
    ids=scene.near(pt,2.628)
    dim=(1.097,.116,2.227) if k.startswith('t')else(.206,.151,1.826)
   if not ids.any():continue
   q['checked']+=int(ids.sum())
   bad=scene.check(pt[ids],*dim)
   q['intersections']+=len(bad)
   if bad:errors.append((k,context,bad[:1]))
  print(context,q,flush=True)
 out['notes']='Source scene 014. Candidate mesh only against old routes. 340/2438 also include retained stair, lobby, lecture theatre shell and seats. All repeated parts expanded. Per-frame interpolation of campus movement and independent box vs triangle SAT. Posed eye includes 0.228 m horizontal margins on new routes. Not an accessibility certification.'
 out['errors']=errors
 if errors:
  print('Conflicts:',len(errors))
  for e in errors[:10]:print(e)
 if verify:assert not errors,errors[:2]
 if not errors:(T/'check.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':check('--inspect' not in sys.argv)

