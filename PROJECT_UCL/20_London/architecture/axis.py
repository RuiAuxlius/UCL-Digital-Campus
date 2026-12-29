"""2026 stone fan at the foot of the west stair.
Control points in survey/axis_ties.json and survey/radials.json.
Patched longitudinal courses continue under the canopy between the two lodges.
See research/Axis.md for reconstructed and inferred portions.
"""
import sys,json,random
from pathlib import Path
from math import *
import numpy as np
import geo as g, campus_api as api
import shapely as sh
from shapely.geometry import Polygon,Point,box,LineString
from shapely.geometry.polygon import orient
D=Path(__file__).resolve().parents[1]
CONTROL=json.loads((D/'survey/axis_ties.json').read_text())
TRACE=json.loads((D/'survey/radials.json').read_text())
X,Y,R=map(lambda a:round(float(a),3),CONTROL['xyr'])
P='01 Site / Stone fan / '
FLANK=TRACE['flank']['circle']
LONG=TRACE['arcs'];BOUND=17.784;LO=-56.16;HI=-10.24
REMNANTS=[];AREAS=[];MARKS=[]
# A one-piece close-down on the outer crossing avoids sub-centimetre slivers.
def prepare():
 import medallion
 medallion.X,medallion.Y,medallion.R=X,Y,R
 if 'showers' in sys.modules:
  m=sys.modules['showers'];m.X,m.Y,m.R=X,Y,R
 REMNANTS.clear()
def omit(g,n,m,c,d):
 if not g.startswith('01 Site / '):return False
 x,y=c[:2]
 if n=='Sawn flag'and g.startswith('01 Site / Reclaimed Yorkstone')and LO<y<HI:
  l=x-.5*d[0];r=x+.5*d[0]
  if r< -BOUND or l>BOUND:return False
  if l< -BOUND-.02:REMNANTS.append((l,-BOUND-.003,y-.5*d[1],y+.5*d[1],m))
  if r> BOUND+.02:REMNANTS.append((BOUND+.003,r,y-.5*d[1],y+.5*d[1],m))
  return True
 if g=='01 Site / Bronze datum and drainage' and abs(x)<17.73 and LO<y<HI:
  # Original cover and guessed brass trims. The legacy group also contains
  # Gower Street, outside this working range.
  if n in ('Drain','Grate','Inset trim'):return True
  if abs(x)<.615 and abs(y+21.4)<.63:return True
 return False
ALB=['847C68','92856D','998D76','8E856D','867E6B','A29478','796E5E','93866A','9E9077','756D5E']
BLUE=['686965','6F7371','68706D','767A73','6B6B63','5B615F']
YORK=['york%02d'%i for i in range(len(ALB))]
SETS=['sett%02d'%i for i in range(len(BLUE))]
PALETTE={**dict(zip(YORK,ALB)),**dict(zip(SETS,BLUE)), 'axisBed':'695F53','axisGrout':'B1A691',
 'channelIron':'574E45','channelWear':'887C66','channelDark':'292429','runnel':'4E4C48',
 'axisIron':'655748','axisNickel':'918578','axisLime':'CEC3A8'}
def camera(n,label,a,b,mm,roll=0.0,s=0.):
 api.camera(n,'The west court · '+label,a,b,mm)
 api.CAMERAS[n].update(roll=roll,shift=s)
def views():
 for j,label,key,shift in [(1880,'From above the north lawn','UCL_roof',0.),
   (1881,'The court in April','April',-.000099),(1882,'Reopening day','UCL_Feb',0.)]:
  q=CONTROL[key]['camera'];camera(j,label,q['eye'],q['target'],q['lens'],q['roll'],shift)
  api.CAMERAS[j].update(source=key,fit_pixels=[[1620,1080],[1350,1012],[1280,830]][j-1880])
 rev=CONTROL['UCL_March']['raw']
 x,y,z,a,b,f,shift=rev[:7]
 camera(1883,'A sightline to Gower Street',(x,y,z),(x-10*sin(a),y+10*cos(a),z+10*tan(b)),36*f/920.,0.,shift/920.)
 api.CAMERAS[1883].update(fit_pixels=[920,645],source='UCL_March')
 for j,title,p,q,mm in [
  (1884,'The fan of setts',(8.69,-31.694,20.736),(0,-20.861,0),34.5),
  (1885,'Historic and new',(1.301,-24.004,.559),(.264,-25.079,.003),45),
  (1886,'From the landing',(-1.657,-6.649,4.515),(-.481,-24.732,.114),33.4),
  (1887,'Lateral drain',(2.734,-14.774,.681),(1.756,-13.013,.004),39),
  (1888,'Raking light',(1.763,-26.86,.18),(1.486,-25.541,.014),46),
  (1889,'Next to the stone',(1.628,-25.86,1.449),(.041,-21.543,4.11),18.6)]:
  camera(j,title,p,q,mm)
  if j in (1885,1887,1888):api.CAMERAS[j].update(focus=dist(p,q),aperture=7.3)
 if 788 in api.CAMERAS:
  api.CAMERAS[788].update(eye=(X-.743,Y-1.089,.486),target=(X+.131,Y+.081,.018))
 if 787 in api.CAMERAS:
  api.CAMERAS[787].update({k:v for k,v in api.CAMERAS[1883].items()if k!='name'})
def simplify(p,minsep=.002):
 # Remove numerical splinters from the spherical returns.
 w=p.simplify(.00057,preserve_topology=True)
 if w.geom_type!='Polygon'or w.area<.0015 or w.length<.152:return
 w=orient(w,1.)
 a=np.asarray(w.exterior.coords[:-1])
 keep=np.sum(np.diff(a,axis=0,prepend=a[-1:])**2,1)>minsep**2
 a=a[keep]
 if len(a)<3:return
 return a
def stone(vertices,z,m,tag='Flag',inset=.0024,rise=.0035,record=True,tilt=None):
 # A real three-course section. Faces, shoulder and sides share vertices.
 if len(vertices)<3:return
 a=np.asarray(vertices,dtype=float)
 e=a-np.roll(a,1,0)
 w=np.sqrt(np.sum(e*e,1))
 if w.min()<.00014:return
 n=np.column_stack((-e[:,1],e[:,0]))/w[:,None]
 b=n+np.roll(n,-1,0);b=b/np.maximum(2.e-1,(n*b).sum(1,keepdims=True))
 pts=a+b*min(inset,.085*w.min())
 if tilt is None:tops=np.full(len(a),z)
 else:tops=z+np.dot(pts-a.mean(0),tilt)
 N=len(a);v=[]
 for xy,height in ((a,np.full(N,-.033)),(a,tops-rise),(pts,tops)):
  v.extend((u,b,t)for (u,b),t in zip(xy,height))
 fs=[]
 for k in [0,N]:
  for j in range(N):
   t=k+(j+1)%N;fs.append((j+k,t,t+N,j+k+N))
 fs.extend([tuple(range(N-1,-1,-1)),tuple(range(2*N,3*N))])
 g.mesh(tag,v,fs,m)
 if record:AREAS.append((tag,m,a,z))
def rect(x,X,y,Y):return [(x,y),(X,y),(X,Y),(x,Y)]
def each(p):
 if p.is_empty:return
 if p.geom_type=='Polygon':
  if not len(p.interiors):yield p
  else:yield from sh.constrained_delaunay_triangles(p).geoms
 elif p.geom_type in('MultiPolygon','GeometryCollection'):
  for q in p.geoms:yield from each(q)
def lay(shape,z,m,name,inset=.0023,tilt=None):
 for p in each(shape):
  v=simplify(p)
  if v is not None:stone(v,z,m,name,inset,tilt=tilt)
def arc(x,y,r,a,b):
 t=np.linspace(a,b,int(abs(b-a)*r/.054)+2)
 return np.column_stack((x+r*np.cos(t),y+r*np.sin(t)))
def station(j):
 # Apply the small depth correction between ground-only and joint solutions.
 a,b,r=LONG[j]['circle']
 top=b+r
 top-=.035*(top+11.1)
 return X,top-r,r
def wing():
 a,b,r=FLANK
 return X,b,.967*r
def paths():
 # At each arc the direction at a tangent point is continuous with its
 # descending leg. The six outer bands die into a lateral course.
 x,y,r=station(0)
 a=.112
 pts=arc(x,y,r,pi-a,a)
 def tail(q,k):return q+np.array((k*tan(a)*(q[1]-LO),LO-q[1]))
 yield 'Round head',np.vstack((tail(pts[0],-1),pts,tail(pts[-1],1))),.299,.124
 # Return cut under the perimeter bands, with an open centre.
 x0,y0,r0=wing()
 for s in(-1,1):
  t=.294 if s>0 else pi-.294
  end=1.274 if s>0 else pi-1.274
  pts=arc(x0,y0,r0,-t,-end)
  yield 'Sweep',pts,.291,.135
 for j in range(1,8):
  x,y,r=station(j)
  if j==1:
   a=.312
   pts=arc(x,y,r,pi-a,a)
   h=pts[0,1]+33.014
   pts=np.vstack((pts[0]+[-h*tan(a),-h],pts,pts[-1]+[h*tan(a),-h]))
  else:
   yq=(r0*r0-r*r+y*y-y0*y0)/(2*(y-y0))
   a=asin(min(1,max(-1,(yq-y)/r)))
   if j>=6:a=acos(min(.99,(15.06 if j==6 else 13.82)/r))
   pts=arc(x,y,r,pi-a,a)
  yield 'Arc %02d'%j,pts,.292 if j<7 else .305,.134 if j<7 else .145
def rows():
 limit=box(-BOUND,LO,BOUND,HI)
 stonehole=Point(X,Y).buffer(R*1.016,quad_segs=48)
 seams=[]
 # The narrow iron and limestone service plates lie between the sixth
 # and seventh courses. Surface grooves belong to the surrounding cast.
 for x,y in [(-.412,-15.374),(-4.922,-17.885),(5.917,-17.842),
  (-7.129,-21.893),(8.35,-21.378),(-.531,-29.846),(12.05,-20.772)]:
  seams.append((x,y))
 holes=[stonehole]+[box(x-.268,y-.267,x+.268,y+.267)for x,y in seams]
 for x,y in [(-4.3,-42.5),(4.9,-51.25),(-10.5,-13.2),(13,-26)]:
  holes.append(Point(x,y).buffer(.446,quad_segs=20))
 occupied=sh.union_all(holes)
 rng=random.Random(72087)
 for j,(label,line,width,pace)in enumerate(paths()):
  g.group(P+'Banded setts / '+label)
  l=LineString(line)
  usable=l.buffer(width/2+.002,cap_style=2)
  assert l.is_simple and usable.is_valid
  a=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
  count=round(a[-1]/pace)
  bounds=np.linspace(0,a[-1],count+1)
  inner=width*.5-.0023
  dd=.0029
  # For short setts use the actual two tangent edges. One kerf at either end.
  b=np.column_stack([bounds[:-1]+dd,bounds[1:]-dd]).ravel()
  jx=np.column_stack([np.interp(b,a,h)for h in line.T])
  u=np.maximum(b-.052,0.);v=np.minimum(b+.052,a[-1])
  e=np.column_stack([np.interp(v,a,h)-np.interp(u,a,h)for h in line.T])
  n=np.column_stack([-e[:,1],e[:,0]])*inner/np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1.e-9)
  cut=occupied.buffer(.003)
  sh.prepare(cut)
  for k in range(0,len(b),2):
   z=rng.uniform(.00043,.0028);m=rng.choices(SETS,(2,3,4,5,2,1))[0]
   p=np.array([jx[k]-n[k],jx[k+1]-n[k+1],jx[k+1]+n[k+1],jx[k]+n[k]])
   block=Polygon(p)
   if cut.intersects(block)or not limit.covers(block):lay((block-cut)&limit,z,m,'Blue sett',.0018)
   else:stone(p,z,m,'Blue sett',.0018)
  occupied=sh.union(occupied,usable)
  MARKS.append((label,line,width))
 return occupied,seams
def flags(mask):
 rng=random.Random(120693)
 g.group(P+'Re-laid York stone')
 sh.prepare(mask)
 # Cut the same bed joints away from the arcing grey setts and from the
 # medallion. Each flag has slightly different tilt and colour.
 for x0,x1,y0,y1,mat in REMNANTS:
  stone(rect(x0,x1,y0,y1),rng.uniform(-.0008,.00084),mat,'Edge flag',record=False)
 y=LO
 while y<HI-.017:
  h=rng.choices((.399,.427,.453,.491,.551,.606),(1,2,5,5,3,2))[0]
  if HI-y-h<.304:h=HI-y
  x=-BOUND
  odd=rng.random()>.52
  light=rng.randrange(-1,2)
  while x<BOUND-.014:
   w=rng.choice((.49,.57,.648,.713,.791,.872,.938,1.02,1.113,1.261))
   if odd and x== -BOUND:w=.563
   if BOUND-x-w<.32:w=BOUND-x
   j=rng.uniform(.0028,.0052)
   a=np.array(rect(x+j,x+w-j,y+j,y+h-j),dtype=float)
   # Imperfectly sawn corners, no jagged subdivision on exposed faces.
   a+=np.array([[rng.uniform(-.0014,.0014),rng.uniform(-.0015,.0015)]for k in a])
   z=rng.uniform(-.00036,.0026)
   incline=(rng.uniform(-.0016,.0016),rng.uniform(-.0019,.0019))
   m=rng.choices(YORK,(3,5,4,6,4,2,1,5,1,1))[0]
   if rng.random()<.067 and light:m=YORK[6 if light<0 else 8]
   p=Polygon(a)
   if mask.intersects(p):lay(p-mask,z,m,'Cut flag',.0028,incline)
   else:stone(a,z,m,'Sawn stone',.0028,tilt=incline)
   x+=w
  y+=h
 # Mortar and infill under the narrow margins, lower than the lowest chamfer.
 g.box('Bedding',(0,(LO+HI)*.5,-.0198),(BOUND*2,HI-LO,.0274),'axisBed')
 for rank,(label,line,w)in enumerate(MARKS):
  if label=='Round head':
   # Prevent an exposed grout backing beyond the cut-off at the south end.
   m=LineString(line).intersection(box(-BOUND,LO+.025,BOUND,HI))
  else:m=LineString(line)
  u,v=np.asarray(m.coords).T
  dr=np.column_stack((np.gradient(u),np.gradient(v)))
  n=np.column_stack((-dr[:,1],dr[:,0]))*(w*.5+.002)/np.linalg.norm(dr,axis=1,keepdims=True)
  q=np.column_stack((u,v))
  v=[(x,y,-.0042-rank*.00011)for xy,nn in zip(q,n)for j2 in(-1,1)for x,y in [xy+j2*nn]]
  g.mesh('Lime pointing',v,[(a,a+2,a+3,a+1)for a in range(0,len(v)-2,2)],'axisGrout')
def fittings(patches):
 g.group(P+'Covers and frames')
 for j,(x,y)in enumerate(patches):
  g.box('Recess',(x,y,-.009),(.534,.534,.013),'channelDark')
  stone(rect(x-.223,x+.223,y-.223,y+.223),.0028,'york03'if j%2 else 'york04','Inset stone')
  for s in (-1,1):
   for k,d in enumerate((.233,.255)):
    g.box('Iron surround',(x,y+s*d,-.003),(.469,.014,.013),'channelIron'if k else 'channelWear',bevel=.0014)
    g.box('Iron surround',(x+s*d,y,-.003),(.014,2*d+.014,.013),'channelIron'if k else 'channelWear',bevel=.0014)
   for a in(-1,1):
    g.cyl('Lock',(x+a*.246,y+s*.224,.003),.015,.005,'axisIron',12)
    g.box('Lock socket',(x+a*.246,y+s*.224,.0059),(.004,.018,.0012),'channelDark',.34)
   g.box('Lifting slot',(x+s*.238,y,.003),(.015,.064,.003),'channelDark')
  for k in range(4):
   g.box('Wear',(x-.202+.091*k,y+.235,.0042),(.061,.011,.001),'axisNickel')
def build():
 AREAS.clear();MARKS.clear()
 spans,iron=rows()
 flags(spans)
 fittings(iron);views()
 from collections import Counter
 print('Main Quad • 2026 fan',Counter(v[0]for v in AREAS),'plate',X,Y,R,'remnants',len(REMNANTS),flush=True)
def animate(s,cam,report):
 s['Medallion • m']=(X,Y,R)
 report['axis_setting']=dict(centre=[X,Y],outer_radius=R,stones=len(AREAS),courses=len(MARKS),
     order='survey/axis_ties.json • 4 correlated views • grade C')
def apply_materials():
 import bpy
 from masonry import Surface
 for k in PALETTE:
  m=bpy.data.materials.get(k)
  if not m:continue
  if k.startswith(('york','sett')):
   # Each quarry batch retains its own bedding direction, absorption
   # and exposure. All batches refer to the same surface water field.
   f=Surface(m);f.ground(k)
   col=f.bsdf.inputs['Base Color'].links[0].from_socket
   norm=f.bsdf.inputs['Normal'].links[0].from_socket
   grey=k.startswith('sett')
   j=int(k[-2:])
   repeat=1/(1.42+.123*(j%5))
   uv=f.vector(f.p,(repeat,repeat*.974,repeat),-1559,2731,'Flagging • bedding')
   uv=f.vector(uv,(j*.439,j*.227,.2),-1311,2668,'Cut on bed','ADD')
   grain=f.tex(('concrete_floor_worn_02'if grey else'old_sandstone_02')+'_Diffuse',uv,-1007,2796,False,False)
   vary=f.map(grain,.088 if grey else .071,.207 if grey else .234,.444,1.441,-478,2657,'Aggregate')
   tint=f.mix(.69,col,vary,289,2491,'Mineral range','MULTIPLY')
   raw=f.vector(f.p,(.39,1.7,.145),-1294,2215,'Depositional bands')
   b=f.noise(raw,3.49+.11*j,6,-1023,2215,'Cross bedding',.659)
   b=f.map(b,.28,.68,.622,1.196,-719,2284,'Laminar iron staining')
   tint=f.mix(.639,tint,b,717,2284,'Bedding colour','MULTIPLY')
   # A diffuse beige dust accumulates in dry margins. The muted tint is
   # still modulated by the common wetness, including winter standing water.
   cg=f.noise(uv,69.17,3.69,-548,3282,'Oolitic pores',.6)
   rough=f.bump(cg,.334,.0028,886,3265,'Surface pits',norm)
   f.set(Base_Color=tint,Normal=rough)
  else:
   f=Surface(m);rust=k not in ('axisBed','axisGrout','axisLime')
   n=f.noise(f.p,56,4.31,-1685,1881,'Rust bloom'if rust else 'Free lime')
   shade=f.map(n,.27,.733,.373,1.115,-1189,1769)
   b=f.mix(.73,f.c,shade,-858,1888,'Discolouration','MULTIPLY')
   f.set(Base_Color=b,Roughness=.423 if rust else .926,Metallic=.72 if rust else .0,Normal=f.bump(n,.148,.0007,-821,211,'Texture'))

