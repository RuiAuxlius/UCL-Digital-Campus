"""Pack an individual facade into an independently editable glTF 2.0 asset.
The parent node carries the London world transform. All children are metric
and local. No Blender, theatre app, shared materials or remote paths required.
Preserve repeated geometry, sharp corners and actual cast-letter topology.
"""
from study import *
import argparse,hashlib,importlib
from functools import lru_cache
from pathlib import Path
W=D.parent/'17_Exports/London/Workshop';W.mkdir(parents=True,exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(k):return json.dumps(k,ensure_ascii=False,separators=(',',':')).encode('utf-8')
def srgb(color):
 return [round(t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4,7)for t in (v/255 for v in bytes.fromhex(color))]
def properties(m,c):
 col=srgb(c)
 if m.startswith('gl')and not m.startswith('glaz'):rough,metal=.173,.16
 elif m in ('graphite','iron','bronze','gilt','lead','aluminium','greenOxide','fillet'):rough,metal=.46 if m!='gilt' else .271,.69
 elif m in ('mahogany','mahogany2','cedar','paint','ceramic','oakblood','oakgrain','oaklight','oakdeep','bootblack','doorcoat','ebony','purpleBlack'):rough,metal=.36,.054
 else:rough,metal=.724 if m not in ('glazed','slate')else .51,0.
 emiss=[round(i*.74,5)for i in col]if m=='lamp'else None
 return col,rough,metal,emiss
def finish_data(mod,m):
 from coatings import named,family
 if not hasattr(mod,'MATERIALS'):
  return (mod.base+' • '+m,*properties(m,mod.colors[m]),.463 if m in ('glClear','glDusk','glOchre')else 1.)
 kind=family(mod,m);col=srgb(mod.colors[m])
 r,t={'asphalt':(.62,0),'thermoplastic':(.61,.025),'castiron':(.358,.425),'concrete':(.82,0),'stone':(.75,0),'paving':(.64,0),'metal':(.401,.56),
      'glass':(.063,0),'window':(.196,.285),'brick':(.801,0),'brickUnit':(.78,0),
      'wood':(.421,0),'fabric':(.893,0),'paint':(.567,0),'light':(.314,0),'sign':(.51,0),
      'steel':(.287,.802),'terrazzo':(.343,0),'linoleum':(.421,0),'rubber':(.542,0),
      'leaf':(.61,0)}[kind]
 if m=='io14Polish':r,t=.09,.93
 if m.startswith('jb16Floor'):r,t=.315,0.
 return named(mod,m),col,r,t,(col if kind=='light'else None),(.236 if kind=='glass'else 1.)
class Writer:
 def __init__(self,mod):
  self.src=mod
  self.payload=bytearray()
  self.doc={'asset':{'version':'2.0','generator':'Project UCL | Architectural sections','copyright':'Project UCL • Contains information from OpenStreetMap contributors, ODbL (https://www.openstreetmap.org/copyright)'},
    'scene':0,'scenes':[{'name':mod.name,'nodes':[0]}],'meshes':[],'materials':[],'buffers':[{'byteLength':0}],'bufferViews':[],'accessors':[],'nodes':[]}
  self.surfaces={};self.nodes={};self.units=defaultdict(list);self.insts=defaultdict(list);self.full=0;self.flat=0;self.notes=[];self.pt=0
 def push(self,k,value):
  i=len(self.doc[k]);self.doc[k].append(value);return i
 def vec(self,ary,k='VEC3'):
  scalar=k=='SCALAR';flat=ary.tobytes()
  v=self.push('bufferViews',{'buffer':0,'byteOffset':len(self.payload),'byteLength':len(flat),'target':34963 if scalar else 34962})
  self.payload.extend(flat);self.payload.extend(b'\0'*(-len(flat)%4))
  acc={'bufferView':v,'componentType':(5123 if ary.itemsize==2 else 5125)if scalar else 5126,'count':len(ary),'type':k}
  if not scalar:acc.update(min=ary.min(axis=0).tolist(),max=ary.max(axis=0).tolist())
  return self.push('accessors',acc)
 def surface(self,m):
  if m not in self.surfaces:
   title,col,r,t,e,alpha=finish_data(self.src,m);base={'name':title,'pbrMetallicRoughness':{'baseColorFactor':col+[1],'roughnessFactor':r,'metallicFactor':t}}
   if alpha<1.:
    base['alphaMode']='BLEND';base['doubleSided']=True;base['pbrMetallicRoughness']['baseColorFactor'][-1]=alpha
   if e:base['emissiveFactor']=e
   self.surfaces[m]=self.push('materials',base)
  return self.surfaces[m]
 def mesh(self,k):
  proto,group,m,s,b=k;name=g.DATA[k][3]
  pts,tris=triangles(k);q=pts[tris]
  u=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);ok=(u*u).sum(axis=1)>1e-17
  if not ok.all():self.notes.append((name,m,'zero area',int((~ok).sum())));tris=tris[ok]
  assert np.isfinite(pts).all()and len(tris)
  xyz=np.ascontiguousarray(pts[:,[0,2,1]],dtype='<f4');xyz[:,2]*=-1
  if len(xyz)<65535:itype='<u2'
  else:itype='<u4'
  self.flat+=len(tris);self.pt+=len(pts)
  # Omitted normals are face normals by the glTF specification.
  p={'attributes':{'POSITION':self.vec(xyz)},'indices':self.vec(tris.astype(itype).ravel(),'SCALAR'),'material':self.surface(m)}
  if s:
   normals=np.zeros_like(pts)
   for f in range(3):np.add.at(normals,tris[:,f],u[ok])
   n=normals[:,[0,2,1]];n[:,2]*=-1
   n=n/np.maximum(np.linalg.norm(n,axis=-1)[:,None],1.e-10)
   n[np.linalg.norm(n,axis=-1)<.1]=[0,1,0]
   p['attributes']['NORMAL']=self.vec(n.astype('<f4'))
  i=self.push('meshes',{'name':name+' • '+m,'primitives':[p],'extras':{'group':group,'finish':m,'bevel_m_in_blend':b}})
  self.units[proto].append((group,i,len(tris),name+' • '+m))
 def one(self,parent,name,**rest):
  n=self.push('nodes',dict(name=name,**rest))
  if parent is not None:self.doc['nodes'][parent].setdefault('children',[]).append(n)
  return n
 def group(self,s):
  if not s:return 0
  if s not in self.nodes:
   parent,_,branch=s.rpartition(' / ');self.nodes[s]=self.one(self.group(parent),branch)
  return self.nodes[s]
 def populate(self,parent,proto):
  for key,i,n,name in self.units[proto]:
   self.one(parent if proto else self.group(key),name,mesh=i)
   self.full+=n
  for group,name,loc,r,scale in self.insts[proto]:
   if not isinstance(scale,(tuple,list)):scale=[scale]*3
   assert isinstance(r,(float,int))
   sub=self.one(parent if proto else self.group(group),name,translation=[loc[0],loc[2],-loc[1]],rotation=[0,math.sin(r*.5),0,math.cos(r*.5)],scale=[scale[0],scale[2],scale[1]])
   self.populate(sub,name)
 def data(self):
  for k in g.DATA:self.mesh(k)
  for P,G,name,loc,r,scale in g.REFS:self.insts[P].append((G,name,loc,r,scale))
  assert not g.TEXT,'Convert lettering to actual curves before export'
  a=self.src.ang;x,y=self.src.foot[0]
  self.one(None,self.src.name,translation=[x,0,-y],rotation=[0,math.sin(.5*a),0,math.cos(.5*a)],extras={'foot':self.src.foot,'metres':True,'localZisUpInBlender':True,'set':'London','reference':'UCL_015' if self.src.__name__.endswith('16')else 'UCL_014' if self.src.__name__.endswith('15')else 'UCL_013' if hasattr(self.src,'MATERIALS')else'UCL_011'})
  self.populate(0,None);self.doc['buffers'][0]['byteLength']=len(self.payload)
  h=encode(self.doc);h+=b' '*(-len(h)%4)
  return struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(self.payload),len(h),b'JSON')+h+struct.pack('<I4s',len(self.payload),b'BIN\0')+self.payload
 def record(self,p,b):
  return dict(file=p.name,sha256=sha(b),bytes=len(b),foot=self.src.foot,yaw=self.src.ang,materials=len(self.surfaces),triangles=self.full,unique_triangles=self.flat,unique_vertices=self.pt,instances=len(g.REFS),meshes=len(self.doc['meshes']),nodes=len(self.doc['nodes']),degenerates=self.notes)
def strata(batches,unit,precision):
 low=[];high=[];index=[]
 for v in batches:
  keys=np.floor(v.mean(axis=1)*unit).astype('i4')@precision
  sel=np.argsort(keys,kind='stable');ids=np.flatnonzero(np.diff(keys[sel],prepend=-999999))
  index.append(keys[sel[ids]])
  low.append(np.minimum.reduceat(v.min(axis=1)[sel],ids,axis=0))
  high.append(np.maximum.reduceat(v.max(axis=1)[sel],ids,axis=0))
 keys=np.concatenate(index)
 sel=np.argsort(keys,kind='stable');ids=np.flatnonzero(np.diff(keys[sel],prepend=-999999))
 return np.minimum.reduceat(np.concatenate(low)[sel],ids,axis=0),np.maximum.reduceat(np.concatenate(high)[sel],ids,axis=0)
def batches(new):
 block=[]
 count=0
 for v,c in new:
  block.append(v.astype('f4',copy=False));count+=len(v)
  if count>50000:
   yield np.concatenate(block);block=[];count=0
 if block:yield np.concatenate(block)
def pointcheck(mod,meta,ref='UCL_011'):
 # Slab broad phase. When the full box is too coarse, bound local groups
 # of triangles instead. A positive minimum is a certified lower bound.
 new=packets(mod.colors);lo=np.min([v.min(axis=(0,1))for v,c in new],axis=0);hi=np.max([v.max(axis=(0,1))for v,c in new],axis=0)
 assert sum(len(v)for v,c in new)==meta['triangles'],meta['degenerates']
 meta['lower']=lo.tolist();meta['upper']=hi.tolist()
 checks={}
 if getattr(mod,'EXCAVATE',None):
  ref='UCL_012'
  l2,h2=strata(batches(new),[3,2,2],[1048576,1024,1])
 else:l2,h2=strata(batches(new),[3,1,2],[5000,500,1])
 del new
 assert (np.min(l2,axis=0)<=lo+1e-5).all()
 meta['closed_bounds']=len(l2)
 c,s=math.cos(mod.ang),math.sin(mod.ang)
 for kind in ('eyes','motion'):
  npz=D/'logs'/(ref+'_'+kind+'.npz')
  if not npz.is_file():continue
  src=np.load(npz);n=0;nearby=[]
  for k in src.files:
   q=src[k];n+=len(q)
   x=(q[:,:2]-mod.foot[0])@np.array([[c,-s],[s,c]])
   # Pedestrian centre or eye. Conservative capsule and vehicle envelope.
   r=3.68 if kind=='motion' and k.startswith('t')else .405
   v=np.column_stack((x,q[:,2]));d=np.maximum(np.maximum(lo-v,v-hi),0)
   d[:,2]=np.maximum(d[:,2]-2.01,0)
   dist=np.linalg.norm(d,axis=1);t=dist<r+1.31
   if t.any():
    u=np.flatnonzero(t);best=[]
    for start in range(0,len(u),4):
     pts=v[u[start:start+4],None,:]
     cut=np.maximum(0,np.maximum(l2-pts,pts-h2))
     cut[:,:,2]=np.maximum(cut[:,:,2]-2.01,0)
     best.extend(np.sqrt((cut*cut).sum(axis=2).min(axis=1)).tolist())
    dist[u]=best;j=int(np.argmin(dist));gap=float(dist[j]-r)
    nearby.append(dict(track=k,frames=int(t.sum()),radius=r,frame=j+1,closest=v[j].round(5).tolist(),clearance=round(gap,5)))
  nearby.sort(key=lambda p:p['clearance'])
  checks[kind]=dict(tracks=len(src.files),samples=n,nearby=nearby)
 meta['envelopes']=checks
 return meta
def export(mod,check=False):
 mod.build();a=Writer(mod);p=W/(mod.name+'.glb');b=a.data()
 meta=pointcheck(mod,a.record(p,b))
 print(json.dumps(meta,ensure_ascii=False)[:1856],flush=True);assert not meta['degenerates']
 assert all(r['clearance']>0 for j in meta['envelopes'].values()for r in j['nearby']),meta
 report=F/(mod.name+'.json');raw=json.dumps(meta,ensure_ascii=False,indent=1)+'\n'
 if check:
  assert p.read_bytes()==b
  assert json.loads(report.read_text())==json.loads(raw)
 else:
  p.write_bytes(b);report.write_text(raw)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mod');p.add_argument('--check',action='store_true')
 a=p.parse_args();export(importlib.import_module(a.mod),a.check)
