"""The same three UCL districts at street, institutional and city resolutions.
Export the exposed top and porous tree crowns, freely editable from the Blender master.
Multiply sampled cells resolve roof slopes, tree crowns, portico stairs and entrances.
Use after building raster.cpp. Includes a numerical and visual provenance check.
"""
import sys,time,json,hashlib,ctypes as ct,math,re,os
from pathlib import Path
from collections import Counter,defaultdict
from PIL import Image
import numpy as np
import bpy
from mathutils import Vector
D=Path(__file__).resolve().parent
C=D.parent
import argparse
cmd=argparse.ArgumentParser(description=__doc__)
cmd.add_argument('name')
cmd.add_argument('--output',type=Path,default=D,help='Directory containing separate assets/ and checks/ directories')
cmd.add_argument('--no-walls',action='store_true')
opt=cmd.parse_args()
NAME=opt.name
OUT=opt.output.resolve()
if NAME.startswith('UCL_') and NAME[4:].isdigit() and int(NAME[4:])>11 and OUT==D:
 raise ValueError('Choose a numbered --output so earlier products retain their own climate tables')
for folder in ('assets','checks'):(OUT/folder).mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(C/'fronts'))
from coatings import surface as street_material,for_project
src=C/'tests'/(NAME+'.blend')
if not src.exists():src=C.parent/'10_Master_Scenes'/(NAME+'.blend')
lib=ct.CDLL(str(D/'checks/raster.dylib'))
i,f,p=ct.c_int,ct.c_float,ct.c_void_p
lib.shade.argtypes=[i,i,f,f,f,p,p,i,p,i,i]
lib.shade.restype=ct.c_int64
t=time.monotonic()
print('Source',src,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene
print('Read',len(s.objects),'objects',time.monotonic()-t,flush=True)
TAGS=['stone','tarmac','turf','brick','slate','concrete','glass','metal','wood','water']
RULES=[
 ('grass|lawn|greenblock|turf|gardenbed|meadow|moss|groundcover|planting',2),
 ('tarmac|asphalt|chipash|chiptrack|chipbus|ldroad|roadpatch|roadgrey|camdenblack|pothole|chipcycle',1),
 ('brick|stock|terrac|clay|redface|glfloor',3),
 ('slate|roof|ldcap|felt|feltroof|lead|pitch',4),
 ('concrete|cement|plaster|ceramic|terrazzo|stucco|balcony',5),
 ('glass|glazing|skylight|glow|pane|window',6),
 ('steel|iron|metal|bronze|tinplate|zinc|copper|dome|aluminium|brass',7),
 ('oak|teak|ashwood|wood|timber',8),('water|river|pond',9)]
def category(m,k):
 if (study:=street_material(m)) is not None:return study[1]
 key=m.lower()
 if key in ('crpearl','crdross','crflute','crcone','crstud','timelead','timegloss','timecopper','timegutter','timegilt','timeedge'):return 7
 if key in ('crlath','crebony'):return 8
 if key in ('ubetch','ubglaze','pitshield','timelens'):return 6
 if key in ('wcmint','wctab','wcmalachite','wcoxide','wcseam','wcroof','wcrooflight','wcrooflead','wccopper','verdigris','flashclip')or key.startswith(('crfield','crcurl','crflashing')):return 7
 if key in ('wcsheet','leadedwhite','prismdust'):return 6
 if key.startswith(('dado_','bed0','caen','attic_','carving_','wcportland','wcbed','wcshell','pedwall')):return 0
 for regex,num in RULES:
  if re.search(regex,key):return num
 if 'roof' in k.lower()or 'DSM' in k:return 4
 return 0
treept=re.compile('Tilia|Plane · L|Ginkgo|Catalpa|Tree · newly|Camden · young planting|Aesculus|Lime ·|Plane tree|Silver birch|Linden|Deciduous|London plane|Tilia ·|Elm ·|Crown ·|Tilia cordata',re.I)
def crowns():
 boxes={}
 for ob in s.objects:
  col=ob.instance_collection
  if not col or not treept.search(col.name) or ob.hide_render or ob.as_pointer() in retired:continue
  if col.name not in boxes:
   ps=[]
   for q in col.all_objects:
    if q.type!='MESH':continue
    ps.extend([tuple(q.matrix_local@Vector(h))for h in q.bound_box])
   if not ps:continue
   points=np.array(ps);lo=points.min(0);hi=points.max(0)
   boxes[col.name]=(hi-lo)
  size=boxes[col.name]*np.absolute(ob.scale);x,y,z=ob.matrix_world.translation
  if size[2]<1.6:continue
  yield (x,y,z,float(.245*(size[0]+size[1])),float(size[2]),col.name)
# Collection visibility is independent of Object.hide_render.
replaced={c.name:[o.as_pointer() for o in c.all_objects] for c in s.collection.children_recursive if c.get('Superseded by')}
retired={p for indices in replaced.values()for p in indices}
assert all(bpy.data.collections[k].hide_render for k in replaced)
TREES=list(crowns())
# Every entry uses nx * ny * nz flow cells with a 4×4 overlay for sun and heat.
class Region:
 def __init__(self,key,x,y,dx,z,detail=4,nx=256,ny=192):
  self.name=key;self.x=x;self.y=y;self.d=dx/detail;self.w=nx*detail;self.h=ny*detail
  self.nz=z;self.dx=dx;self.detail=detail
  self.grid=np.zeros((self.h,self.w),dtype='f4,f4,u4,u4')
  self.grid['f0']=-12345.;self.grid['f1']=12345.
  self.sc=0
  self.args=(self.w,self.h,x,y,self.d,self.grid.ctypes.data)
 def draw(self,*args):self.sc+=lib.shade(*self.args,*args)
 def save(self):
  a,b,m,obj=[self.grid[k]for k in self.grid.dtype.names]
  valid=a>-1000
  a[~valid]=0
  # Fields have a level aerodynamic datum. The outer fringe tapers very mildly in the full model.
  a[a<.075]=0
  jumps=(a>180.)
  if jumps.any():print('Above display range',jumps.sum())
  canopy=np.zeros_like(a)
  nt=0
  for x,y,z,r,h,k in TREES:
   u=(x-self.x)/self.d;v=(y-self.y)/self.d
   t=max(.46,min(19.,r*.93))/self.d
   i0=max(0,int(u-t));i1=min(self.w,math.ceil(u+t))
   j0=max(0,int(v-t));j1=min(self.h,math.ceil(v+t))
   if i1<=i0 or j1<=j0:continue
   nt+=1
   rr=((np.arange(i0,i1)[None,:]+.5-u)**2+(np.arange(j0,j1)[:,None]+.5-v)**2)/t**2
   crown=np.where(rr<1.,np.maximum(0.,z+h*(.59+.41*np.sqrt(np.maximum(0.,1.-rr)))),0.)
   canopy[j0:j1,i0:i1]=np.maximum(crown,canopy[j0:j1,i0:i1])
  m0=np.copy(m)
  # The tea tables, benches and bollards of a plaza do not behave like continuous buildings.
  x=self.x+self.d*(np.arange(self.w)[None,:]+.5);y=self.y+self.d*(np.arange(self.h)[:,None]+.5)
  # Cut-outs for the open column walk. Preserve the roof in a, transmissive obstacles in b.
  floor=np.zeros_like(a);soffit=np.zeros_like(a)
  def void(zone,deck,underside):
   mask=zone & (a>=underside-.3);floor[mask]=deck;soffit[mask]=underside
  # The rolled lead lip and return fillets project to y = -1.341.
  # Capture the entire eave in the void mask so it cannot become a
  # continuous 17 m high solid before the first rank of columns.
  port=((abs(x)<12.61)&(y>=-1.366)&(y<3.24))|((abs(x)<11.63)&(y>=3.24)&(y<=7.997))
  piers=((np.mod(x,2.54)-1.27)**2+y*y<.56**2) | ((np.abs(x)-11.43)**2+(y-2.54)**2<.62**2)
  void(port&~piers,5.445,14.595)
  frontage=(np.abs(x)<11.63)&(y>=-1.50)&(y<-.75)&(a>14.5)
  pier_open=(np.abs(x)<11.63)&(np.abs(y)<.51)&port&~piers&(a>14.5)
  assert (soffit[frontage]>14.5).all() and (soffit[pier_open]>14.5).all()
  assert (soffit[piers&port]==0).all()
  colonnade=dict(overhang=int(frontage.sum()),columns=int((piers&port).sum()),gaps=int(pier_open.sum()))
  print(self.name,'Portico',colonnade,flush=True)
  for u in (-15.26,14.642):
   void((abs(x-u)<1.65)&(y>23)&(y<(46.46 if u<0 else 54.54))&(a<5.22),0,4.703)
  # A few imported details overhang a pedestrian. A high free base may indicate an awning or sparse, open geometry.
  open_air=(b>2.71)&(b> a-.589)&(a<5.82)&(soffit<.1)
  soffit[open_air]=b[open_air]
  # A compact little-endian record. Distances are centimetres. No analogue temperatures stored.
  H=np.zeros((self.h,self.w,5),'<u2')
  H[:,:,0]=np.clip(a*100+.5,0,65534);H[:,:,1]=np.clip(canopy*100+.5,0,65534)
  H[:,:,2]=m0;H[:,:,3]=np.clip(floor*100+.5,0,65534);H[:,:,4]=np.clip(soffit*100+.5,0,65534)
  path=OUT/'assets'/(self.name+'.grid')
  with path.open('wb') as out:
   np.array([0x55434c33,self.w,self.h,self.nz,self.detail,5],'<i4').tofile(out)
   np.array([self.x,self.y,self.dx,self.d],'<f4').tofile(out)
   H.tofile(out)
  roof=np.clip(a/43.,0.,1.);trees=np.where(canopy>a+.3,np.minimum(.85,canopy*.079),0.)
  im=np.zeros((*a.shape,3),'f4')
  for k in range(3):im[:,:,k]=np.where(a<1.8,np.where(m==1,42,87),112)+132*roof+trees*[-22,104,22][k]
  Image.fromarray(np.clip(im[::-1],0,255).astype('u1')).save(OUT/'checks'/(self.name+'.png'))
  probes={}
  for name,u,v in (('dome',0,15.5),('Portico',0,3),('Quad',0,-29),('Gower',-2,-73),('Lodge',4.8,-62.5),('Cruciform',4,-126)):
   i=int((u-self.x)/self.d);j=int((v-self.y)/self.d)
   if i>=0 and i<self.w and j>=0 and j<self.h:
    probes[name]=[round(float(a[j,i]),3),TAGS[m[j,i]],OBJECT[int(obj[j,i])][:94]] 
  return dict(region=self.name,frontage=colonnade,fieldSize=[self.w,self.h],lattice=[self.w//self.detail,self.h//self.detail,self.nz],metres=self.dx,xyz=[self.x,self.y,0],samples=self.sc,intersections=int(valid.sum()),withVoid=int((soffit>0).sum()),trees=nt,roofCells=int((a>3.).sum()),maxHeight=round(float(a.max()),2),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),probes=probes,materials={TAGS[k]:int(np.sum(m==k))for k in range(len(TAGS))})
regions=[Region('quad',-128.,-104.,1.,52),Region('campus',-256.,-204.,3.,32),Region('london',-420.,-412.,6.,28)]
OBJECT=['Uncovered cell uses the level datum']
skip=set(retired)
for col in s.collection.children:
 if col.name.startswith(('10 Life','42 London life','43 Moving','44 Public','65 April','34 Trees','99 ','56 • Atmos','09 UCL200','08 Bicentenary')):
  skip.update(q.as_pointer()for q in col.all_objects)
# Do not rasterise a moving cloth silhouette as an opaque tower. Thin
# flagpoles, railings and building-mounted supports still come from geometry.
flag=bpy.data.collections.get('06 Lantern and flag')
cloth=[ob for ob in flag.objects if ob.name.startswith(('University flag','Selvedge','Flag embroidery'))] if flag else []
skip.update(q.as_pointer()for q in cloth)
print('Movable flag parts excluded',len(cloth),flush=True)
mc=0;tri=0
for o in s.objects:
 if o.type!='MESH' or not o.data or o.hide_render or o.as_pointer() in skip or o.get('openings'):continue
 if any(p in o.name for p in ('Brass droplet','City particle','Foliage','Rain ripple','Wind fleck','Cloud deck','Low mist')):continue
 m=o.data
 if not len(m.polygons):continue
 mat=for_project(o,m)
 if re.search('^(leaf|phloem|crownleaf|bark|cAnopy|sapwood|shoot|planting|rind|duffSouth|limeCulm|sapBark|pineBud|leafCulm)',mat,re.I):continue
 if o.parent and o.parent.get('walk_id') is not None:continue
 pts=np.empty((len(m.vertices),3),'f4');m.vertices.foreach_get('co',pts.ravel())
 if not o.matrix_world.is_identity:
  T=np.array(o.matrix_world,'f4');pts=np.ascontiguousarray(pts@T[:3,:3].T+T[:3,3])
 if not np.isfinite(pts).all() or pts[:,2].max()<-.16:continue
 n=len(m.loop_triangles)
 ix=np.empty((n,3),'i4')
 m.loop_triangles.foreach_get('vertices',ix.ravel())
 key=len(OBJECT);OBJECT.append(o.name)
 vals=category(mat,o.name)
 for d in regions:d.draw(pts.ctypes.data,n,ix.ctypes.data,vals,key)
 tri+=n;mc+=1
 if mc%5000==0:print(mc,tri,time.monotonic()-t,flush=True)
print('Summarising',flush=True)
with src.open('rb')as file:file_sha=hashlib.file_digest(file,'sha256').hexdigest()
report=dict(scene=NAME,sha256=file_sha,input_meshes=mc,triangles=tri,canopies=len(TREES),cloth_skipped=[q.name for q in cloth],sheets=[q.save()for q in regions])
print(report['sheets'][0]['probes'],report['sheets'][1]['probes']);print('Exported',tri,mc,len(TREES),time.monotonic()-t)
if retired:report['superseded']={name:len(obs) for name,obs in replaced.items()}
if not opt.no_walls:
 import envelope
 report['walls']=envelope.save(('quad','campus'),{n:j for j,n in enumerate(OBJECT)},TAGS,skip,s,category,folder=OUT/'assets',get_material=for_project)
(OUT/'assets/surface.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))

