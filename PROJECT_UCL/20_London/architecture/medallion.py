"""Incised anniversary paving and the two irregular courses surrounding it.
Layout and positions are stored separately from the pictorial evidence.
"""
from math import *
from pathlib import Path
import json,random
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
import shapely as sh
from shapely.geometry import Polygon,Point
from shapely.geometry.polygon import orient
from shapely import affinity
import geo
from geo import mesh,cyl,box,prism,group
from campus_api import camera,CAMERAS
from masonry import Surface
D=Path(__file__).resolve().parents[1]
field=json.loads((D/'survey/stone.json').read_text())
record=json.loads((D/'survey/stone_relief.json').read_text())
X,Y,R=field['adopted']
Z=.0097
PALETTE=dict(quadSlate='545E68',quadSlateCut='2E3640',quadSlateEdge='778086',midBlue='626970',midGrey='6C7172',midBar='73797C',mortarDot='A79C83')
def omit(g,n,m,c,d):
 return g=='01 Site / Bronze datum and drainage'and abs(c[0]-X)<.619 and abs(c[1]-Y)<.627
class Detail(BasePen):
 def __init__(self,glyphs):
  super().__init__(glyphs);self.pts=[];self.loops=[]
 def _moveTo(self,p):self._closePath();self.pts=[p]
 def _lineTo(self,p):self.pts.append(p)
 def _qCurveToOne(self,p,q):
  v=self.pts[-1];n=5
  for j in range(1,n+1):
   f=j/n;self.pts.append(tuple((1-f)**2*u+2*(1-f)*f*w+f*f*t for u,w,t in zip(v,p,q)))
 def _curveToOne(self,p,q,t):
  v=self.pts[-1];n=7
  for j in range(1,n+1):
   f=j/n;self.pts.append(tuple((1-f)**3*a+3*(1-f)**2*f*b+3*(1-f)*f*f*c+f**3*d for a,b,c,d in zip(v,p,q,t)))
 def _closePath(self):
  if len(self.pts)>2:self.loops.append(self.pts)
  self.pts=[]
 def _endPath(self):self._closePath()
def letter(glyphs,key):
 pen=Detail(glyphs);glyphs[key].draw(pen);pen._closePath()
 poly=Polygon()
 for loop in pen.loops:
  x=Polygon(loop)
  poly=poly.symmetric_difference(x if x.is_valid else x.buffer(0))
 return poly,glyphs[key].width
def shapes(sizes):
 font=TTFont(str(D/'data/type/DM_Sans.ttf'))
 glyphs=font.getGlyphSet(location={'wght':287.,'opsz':28.})
 map=font.getBestCmap();data={};paths=[]
 for text,(cy,width),h in sizes:
  x=0;words=[]
  for c in text:
   if c not in data:data[c]=letter(glyphs,map[ord(c)])
   t,w=data[c];words.append(affinity.translate(t,x,0));x+=w+22.
  a=sh.unary_union(words)
  x0,y0,x1,y1=a.bounds
  a=affinity.translate(a,-(x0+x1)*.5,-(y0+y1)*.5)
  a=affinity.scale(a,width/(x1-x0),h/(y1-y0),origin=(0,0))
  paths.append(affinity.translate(a,0,cy))
 font.close()
 return sh.unary_union(paths)
def p(u,v,z):return X-u*R,Y-v*R,z
def fill(name,shape,z,mat):
 verts=[];faces=[];index={}
 for tr in sh.constrained_delaunay_triangles(shape).geoms:
  if tr.area<1.e-14:continue
  ff=[]
  for x,y in list(orient(tr).exterior.coords)[:3]:
   if (x,y)not in index:
    index[x,y]=len(verts);verts.append(p(x,y,z))
   ff.append(index[x,y])
  faces.append(ff)
 mesh(name,verts,faces,mat)
def sides(name,shape,za,zb,mat):
 verts=[];faces=[]
 for ps in (shape.geoms if hasattr(shape,'geoms')else [shape]):
  ps=orient(ps)
  for ring in (ps.exterior,*ps.interiors):
   pts=list(ring.coords)[:-1];k=len(verts);n=len(pts)
   verts.extend(p(u,v,z)for z in (za,zb)for u,v in pts)
   faces.extend((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i)for i in range(n))
 mesh(name,verts,faces,mat)
def inset():
 base=Point(0,0).buffer(.6473,quad_segs=80)
 outside=Point(0,0).buffer(.579,quad_segs=74)
 inside=Point(0,0).buffer(.5722,quad_segs=74)
 size=[.039,.049,.082,.05,.092,.072,.061]
 lines=['This stone','commemorates the','200th Anniversary','of the founding of','University College','London','11 February 2026']
 ink=shapes(zip(lines,record['lettering'],size))
 assert inside.contains(ink)
 cuts=ink.union(outside.difference(inside))
 fill('Honours • face',base.difference(cuts),Z,'quadSlate')
 # Darker chisel walls, light-catching rim and a fine open reveal. Letter
 # counters are separate solids within the stone surface.
 fill('Honours • incisions',cuts,Z-.0034,'quadSlateCut')
 sides('Honours • return',cuts,Z,Z-.0034,'quadSlateEdge')
 sides('Roundel • polished return',base,-.024,Z,'quadSlate')
def radial_setts():
 r=random.Random(11602)
 cyl('Mortar bed',(X,Y,.0018),R*1.007,.0073,'mortarDot',240)
 for layer,angles in enumerate(record['joints_rad']):
  for j,a in enumerate(angles):
   b=angles[j+1] if j+1<len(angles)else angles[0]+tau
   # The inner course comprises parallel-sided radial bars. Repeating
   # perfect wedges erases the characteristic pale triangular joints.
   r0,r1=(.6584,.8541) if not layer else (.8664,.997)
   gap0=(.0036 if not layer else .0081)/r0
   gap1=(.0179 if not layer else .0112)/r1
   if not layer and b-a>.17:gap1+=.014
   vs=[p(d*cos(t),d*sin(t),0)[:2]for d,t in [(r0,a+gap0),(r1,a+gap1),(r1,b-gap1),(r0,b-gap0)]]
   prism('Riven radial bar',vs,-.031,Z+r.uniform(-.0007,.0006),r.choice(['midBlue','midGrey','midBlue','midBar']),.0011)
def build():
 # Check that the site dispatcher removed the 008 proxy before cutting.
 for (p,g,m,s,b),(pos,idx,f,n)in geo.DATA.items():
  if g!='01 Site / Bronze datum and drainage':continue
  import numpy as np
  v=np.frombuffer(pos,dtype='f4').reshape(-1,3)
  assert not ((abs(v[:,0]-X)<.48)&(abs(v[:,1]-Y)<.45)).any(),(n,g,m)
 group('01 Site / Paving / 11 February 2026')
 radial_setts();inset()
 d,h,pitch,f,*_=field['ring_camera']
 eye=(X,Y+R*d,h*R+Z)
 camera(786,'Stone • close study',eye,(X,Y+R*(d-h/tan(pitch)),Z),36.*f/1280.)
 u,v,z,th,a,b,sy,*_=field['solved']
 camera(787,'Stone • sightlines to the south lodge',(u,v,z),(u-10*sin(th),v+10*cos(th),z+10*tan(a)),36.*b/920.)
 CAMERAS[787]['shift']=sy/920.
 camera(788,'Stone • rain clears',(-.743,-22.489,.486),(.131,-21.319,.018),37.4)
 camera(789,'Passing the stone at dusk',(-.28,-24.908,.839),(.196,-18.546,1.047),25.6)
def apply_materials():
 import bpy
 for k in PALETTE:
  m=bpy.data.materials.get(k)
  if not m:continue
  f=Surface(m)
  v=f.vector(f.p,(3.4,13.2,4.),-2187,376,'Natural cleavage')
  q=f.noise(v,3.1,5.4,-1732,466,'Slate')
  n=f.noise(f.p,232.,2.5,-1741,-6,'Quartz inclusions')
  h=f.noise(f.p,2.236,6.1,-1689,-394,'Shallow areas')
  t=f.knob('Surface water',.96,-1222,-514)
  a=f.calc('MULTIPLY',t,f.map(h,.38,.58,1.,.031,-1072,-181,'Puddle map',True),-581,116)
  tint=f.map(q,.32,.664,.619,1.14,-831,654,'Banding')
  c=f.mix(.627,f.c,tint,-483,821,'Plate','MULTIPLY')
  c=f.mix(a,c,(.553,.566,.62,1),-263,611,'Water','MULTIPLY')
  metal=k=='quadSlateEdge'
  rough=f.map(a,0.,1.,.417 if k=='quadSlate' else .61,.173 if k=='quadSlate'else .262,384,449,'Polish')
  f.set(Base_Color=f.snow(c),Roughness=rough,Normal=f.bump(n,.427,.00242,288,-96,'Flaking',f.bump(q,.271,.00286,-248,-178)),Metallic=.28 if metal else 0.)

