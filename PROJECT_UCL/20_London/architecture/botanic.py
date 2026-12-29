"""Individual pollarded planes, alternate leaf sprays and distant tree instances.
Three density levels. No billboard textures. Camden records are for municipal trees.
"""
from math import *
from random import Random
import json,geo
from geo import box,cyl,group,beam,mesh,instance,prototype,torus
from pathlib import Path
from campus_api import CAMERAS,camera
from shapely.geometry import Point,Polygon,shape
from shapely.strtree import STRtree
D=Path(__file__).resolve().parents[1];K='34 Trees / '
PALETTE=dict(planeWood='7C735D',planeTwigs='594938',planePatch='ABAA85',pith='8C795C',mulch='514538',duff='80623C',russet='865039',litter='B78641',brindle='624731',membrane='52574D')
G=[]
def add(a,b):return tuple(u+v for u,v in zip(a,b))
def mid(a,b,t):return tuple(u+(v-u)*t for u,v in zip(a,b))
def leaf(c,angle,h,span,side,m,detail=2):
 # Petiole to terminal tooth, camber transverse to the midrib.
 ca,sa=cos(angle),sin(angle)
 def p(u,v,w=0):
  return(c[0]+span*(u*ca-v*sa),c[1]+span*(u*sa+v*ca),c[2]+span*(u*h+v*side+w))
 if detail==2:
  v=[p(.0,0),p(.13,-.276,.085),p(.392,-.388,.132),p(.523,-.241,.066),p(.755,-.402,.056),p(.728,-.113,.033),p(1.04,0,-.06),p(.713,.133,.002),p(.786,.38,.035),p(.523,.239,.047),p(.378,.416,.099),p(.122,.259,.071),p(.467,0,.103)]
  mesh('Platanus leaf',v,[(12,j,(j+1)%12)for j in range(12)],m,True)
 elif detail==1:
  v=[p(0.,0),p(.243,-.311,.089),p(.652,-.343,.131),p(1,0,-.041),p(.69,.357,.091),p(.253,.292,.059)]
  mesh('Folded leaf',v,[(0,1,2,3),(3,4,5,0)],m,True)
 else:
  v=[p(0,0),p(.43,-.48,.21),p(1.,0,-.079),p(.44,.496,.13)]
  mesh('Leaflet',v,[(0,1,2,3)],m)
def branch(path,radii,n,r,m='planeWood'):
 # Shared elliptical rings at each bend avoid open elbow joints.
 vs=[];fs=[]
 for j,(c,w) in enumerate(zip(path,radii)):
  b=path[min(j+1,len(path)-1)];a=path[max(j-1,0)]
  x,y,z=(u-v for u,v in zip(b,a));ang=atan2(y,x);t=atan2(hypot(x,y),z)
  ca,sa=cos(ang),sin(ang);ct,st=cos(t),sin(t)
  for k in range(n):
   th=tau*k/n-(ang if abs(ct)>.76 else 0)
   radius=w*(1.+.047*cos(5*th)+r.uniform(-.047,.047))
   e=radius*cos(th);f=radius*sin(th)
   vs.append(add(c,(e*ca*ct-f*sa,e*sa*ct+f*ca,-e*st)))
   if j==0:continue
   i=j*n+k;d=j*n+(k+1)%n
   fs.append((i-n,d-n,d,i))
 fs.append(tuple(range(len(vs)-n,len(vs))))
 mesh('Pollard',vs,fs,m,True)
def trunk(r,R,H,quality=2):
 n=16 if quality==2 else 10 if quality else 7
 x=r.uniform(-.27,.27);y=r.uniform(-.21,.21)
 branch([(0,0,-.18),(0.,.017,.242),(-.037,.036,.862),(.0,.0,1.463),(x*.483,y*.44,H*.706),(x,y,H),(x+.16,y+.151,H+1.538)],[R*1.72,R*1.36,R*1.03,R,R*.934,R*1.179,R*.565],n,r)
 if quality:
  for j in range(8):
   t=tau*j/8
   branch([(0.,0.,1.074),(R*cos(t),R*sin(t),.184),(R*2.021*cos(t),R*2.021*sin(t),-.031)],[R*.427,R*.322,R*.119],6,r)
  for j in range(5 if quality==2 else 2):
   t=r.random()*tau
   pos=mid((0.,0.,1.463),(x,y,H),r.uniform(.257,.918))
   dest=add(pos,((R+.104)*cos(t),(R+.104)*sin(t),.134))
   beam('Pruning scar',pos,dest,R*.363,'planeWood',9,R*.27)
   beam('Ring',dest,add(dest,(.019*cos(t),.019*sin(t),.01)),R*.21,'pith',9)
 return (x,y,H)
def canopy(seed,lod,broad=False):
 r=Random(seed)
 H=4.485 if broad else 4.722;top=trunk(r,.37,H,lod)
 # Reference crown 12 m across and c. 17 m top. Central leaders grow higher.
 n=[7,10,13][lod]
 for j in range(n):
  a=2.39996*j+r.uniform(-.19,.19)
  target=r.uniform(2.39,4.443)*(1-.741*(j/(n-1))**3)
  t0=(j+.15)/n
  height=(8.273+5.40*t0)+r.uniform(-.93,.976)
  start=add(top,(0,0,r.uniform(-.674,.664)))
  first=add(start,(target*.454*cos(a-.23),target*.454*sin(a-.23),r.uniform(1.459,2.821)))
  stop=(target*cos(a),target*sin(a),height)
  if lod:branch([start,first,mid(first,stop,.53),stop],[.182,.142,.114,.081],8 if lod==2 else 6,r)
  else:beam('Limb',start,stop,.166,'planeWood',5,.069)
  for k in range([3,4,6][lod]):
   child=mid(first,stop,(k+1)/[3,4,6][lod])
   az=a+r.uniform(-1.817,1.73)
   reach=r.uniform(.982,1.941)
   azm=az+r.uniform(-.377,.377)
   tip=add(child,(reach*cos(azm),reach*sin(azm),r.uniform(.618,2.08)))
   if lod:branch([child,add(mid(child,tip,.357),(.086,-.161,.141)),tip],[.071,.048,.019],6,r)
   else:beam('Crown',child,tip,.074,'planeWood',4,.026)
   cidx=r.randint(1,4)
   for b in range([4,5,8][lod]):
    a2=az+tau*b/[4,5,8][lod]+r.uniform(-.477,.45)
    lateral=r.uniform(.59,1.317)
    base=mid(child,tip,r.uniform(.47,1.))
    end=add(base,(lateral*cos(a2),lateral*sin(a2),r.uniform(-.197,1.777)))
    if lod:beam('Laterals',base,end,.024,'planeTwigs',5,.007)
    for m in range([4,4,6][lod]):
     t=a2+r.uniform(-2.194,2.194)
     extension=r.uniform(.421,.951)
     sprout=mid(base,end,min(1.,.21+.202*m))
     peak=add(sprout,(extension*cos(t),extension*sin(t),r.uniform(-.393,.741)))
     if lod==2:beam('Twig',sprout,peak,.009,'planeTwigs',4,.002)
     count=[6,7,11][lod]
     for l in range(count):
      origin=mid(sprout,peak,(l+1)/count)
      shade=max(1,min(5,cidx+r.choice((-1,0,0,1,1,2))))
      span=r.uniform(*[(.346,.785),(.219,.457),(.142,.261)][lod])
      sign=(-1)**l;angle=t+sign*(1.268-r.random()*.754)
      if lod==0:angle+=r.uniform(-.65,.65)
      leaf(origin,angle,r.uniform(-.867,.724),span,r.uniform(-.71,.71),'leaf%d'%shade,2 if lod==2 and (l%8==1) else max(0,lod-1))
def pit(x,y,r,a=0):
 group(K+'Street fittings / Resin and tree gratings')
 z=.0126
 cyl('Tree opening',(x,y,z),r,.024,'mulch',36)
 torus('Footway trim',(x,y,z+.017),r,.014,'iron',36,5)
 for s in (.71,.84,.96):
  torus('Cast ring',(x,y,z+.023),r*s,.012,'membrane',42,4)
 for i in range(32):
  t=tau*i/32+a;beam('Ribs',(x+r*.65*cos(t),y+r*.65*sin(t),z+.022),(x+r*cos(t),y+r*sin(t),z+.022),.012,'membrane',5)
def info():
 T=json.loads((D/'survey/local_trees.json').read_text())
 W=json.loads((D.parent/'19_Campus/geo/ways.json').read_text())
 polys=[Polygon(w['xy']).buffer(0)for w in W if w.get('building')and w['closed'] and len(w['xy'])>2 and not w.get('tunnel') and w['building']not in ('canopy','roof','entrance')]
 polys.extend(shape(t['geometry']) for t in json.loads((D/'survey/relations.json').read_text()))
 return T,polys,STRtree(polys)
def sapling(seed):
 r=Random(seed);c=(.021,.038,1.939)
 branch([(0,0,-.105),(-.02,.0,.565),(.017,-.011,1.154),c,(.018,.071,2.901)],[.049,.035,.032,.025,.011],9,r)
 for j in range(25):
  a=j*2.3999;high=1.923+j*.0355
  t=r.uniform(.357,.728)*(1-j/54)
  q=(t*cos(a),t*sin(a),high+r.uniform(.068,.298))
  beam('Young shoot',(0.,.03,high),q,.011,'planeTwigs',5,.004)
  for k in range(7):
   v=mid((0.,.03,high),q,.345+k*.102)
   az=a+r.uniform(-1.761,1.88)
   end=add(v,(.123*cos(az),.123*sin(az),r.uniform(.071,.157)))
   beam('Shoot',v,end,.004,'planeTwigs',4,.001)
   for b in range(6):
    leaf(mid(v,end,.29+.142*b),az+1.191*(-1)**b,r.uniform(-.625,.68),r.uniform(.084,.145),r.uniform(-.46,.51),'leaf%d'%r.choice([2,3,3,4,5]),1)
 for s in (-1,1):
  cyl('Stake',(.14*s,0,.741),.025,1.514,'pith',8)
  beam('Flexible tie',(.14*s,0,1.43),(.017,-.011,1.43),.012,'membrane',6)
def build():
 import streets
 global G
 with prototype('Camden · young planting'):sapling(1057)
 for lod in (0,1,2):
  for i in range(3 if lod<2 else 2):
   with prototype('Plane · L%d.%d'%(lod,i)):canopy(526+lod*19+i*5,lod,i==0)
 # Do not double up the quad, college-owned plantings or the geolocated walk to Senate House.
 old=[(x,y)for p,g,n,(x,y,z),a,s in geo.REFS if n.startswith('Tilia')]
 T,P,index=info();r=Random(2005)
 for row in T:
  x,y=row['xy'];h=row['height'];w=row['spread'];st=row['street'].strip()
  if abs(x)>889 or abs(y)>884 or h<1.51 or row['removal']=='Yes':continue
  if -70<x<64 and -68<y<93 or 72<x<224 and 104<y<176:continue
  if any((x-a)**2+(y-b)**2<11.764 for a,b in old):continue
  hero=st=='GOWER STREET'and -145<x<380 or st=='TORRINGTON PLACE'and -114<y<5 and 220<x<265
  # Survey xy is to metre precision. Keep tree centres on the planted side of the kerb.
  if st=='GOWER STREET' and -154<x<607:
   t=y-streets.centre(x);y=streets.centre(x)+(1 if t>0 else -1)*max(6.237,abs(t))
  elif hero:
   cx=243.1+.028*(y+76)
   x=cx+copysign(max(5.95,abs(x-cx)),x-cx)
   if y>-43 and y<-38:y=-43.41
  if -147<x<613 and abs(y-streets.centre(x))<5.319:continue
  if -167<y<14 and abs(x-243.1-.028*(y+76.))<5.49:continue
  if 65<x<231 and -48<y<95:continue
  point=Point(x,y)
  if any(P[k].distance(point)<.392 for k in index.query(point.buffer(.43))):continue
  # Low crowns on campus-adjacent side-streets are checked against a pedestrian route later.
  if any((x-a)**2+(y-b)**2<1.0 for a,b in G[-10:]):continue
  lod=2 if hero else 1 if -251<x<438 and -205<y<270 or 237<x<674 and abs(y)<47 else 0
  width=max(1.93,min(w or h*.568,h*1.198))
  ht=min(31.,max(2.36,h))
  if hero:pit(x,y,max(.563,min(1.02,row['dbh']*.00948)),r.random())
  G.append((x,y))
  group(K+('Gower Street and Torrington Place' if hero else 'London borough of Camden / '+('Neighbourhood' if lod else 'Distant canopy')))
  sx=width/13.83;sz=ht/17.206
  # Measured DBH for close trees is represented by an individual rootstock underneath
  # the crown, whose scale follows recorded spread.
  idx=r.randrange(2 if lod==2 else 3);angle=r.random()*tau
  if hero:
   rd=max(.16,min(.564,row['dbh']*.005))
   if rd>sx*.37:
    key='Camden rootstock '+str(row['id'])
    with prototype(key):trunk(r,rd,4.721*sz,2)
    instance(key,(x,y,.018),angle)
  if (h<=4.51 and lod>0) or (st=='GOWER PLACE'and h<6):
   instance('Camden · young planting',(x,y,-.044),angle,(width/1.864,width/1.864,max(.95,h/3.188)))
  else:
   instance('Plane · L%d.%d'%(lod,idx),(x,y,.018 if hero else -.062),angle,(sx,sx*.947,sz))
  record=dict(row);record.update(placed=(round(x,3),round(y,3)),lod=lod,prototype=idx)
  USED.append(record)
 group('34 Trees / Autumn litter · kerbs')
 # A few three-dimensional windrows of leaves, concentrated by the gutters.
 for j in range(178):
  x=r.uniform(-126,374);side=r.choice((-1,1))
  if streets.intersection(x,side,1.):continue
  a=r.random()*tau
  for k in range(r.randint(2,11)):
   xx=x+r.gauss(0,.713);t=side*(5.001-min(.847,abs(r.gauss(0,.229))))
   p=streets.asphalt(xx,t,.011+r.random()*.0038)
   leaf(p,a+r.uniform(-1.7,1.76),.003,r.uniform(.061,.178),r.uniform(-.119,.119),r.choice(['litter','duff','brindle','russet','pith']),1)
 for j in range(210):
  x=r.uniform(-42,42);y=r.uniform(-58,-14)
  if r.random()<.71 and abs(x)<4.5:continue
  leaf((x,y,.008),r.random()*tau,.004,r.uniform(.045,.127),.056,r.choice(['litter','duff','russet','pith']),1)
 # Two measured Gower planes in this reverse view.
 camera(197,'Gower Street · Camber and planes',(231.52,-71.635,1.663),(88,-69.372,6.452),57)
 camera(198,'Torrington Place · tree canopy',(213.61,-76.956,1.76),(262.691,-68.457,9.216),35)
 camera(199,'The plane outside Dillons',(248.85,-85.25,2.054),(265.77,-62.74,5.623),27)
USED=[]
def after_geometry():
 adjust_routes()
 from streets import centre
 # Municipal inventory wins over less precise OSM duplicates on the pavements.
 tree=STRtree([Point(x,y)for x,y in G]);refs=[];r=Random(1881)
 for p,g,n,xyz,ang,scale in geo.REFS:
  x,y,z=xyz
  if n.startswith(('Gordon • plane','Malet plane')):
   point=Point(x,y)
   if G and point.distance(tree.geometries[tree.nearest(point)])<3.94:continue
   if -180<x<615 and abs(y-centre(x))<5.971 or 232<x<253 and -101<y<-12:continue
   lod=1 if -254<x<528 and -194<y<352 else 0
   n='Plane · L%d.%d'%(lod,r.randrange(3))
   sx,sy,sz=(scale,)*3 if isinstance(scale,(int,float)) else scale
   scale=(sx*.863,sy*.858,sz*.812)
  refs.append((p,g,n,xyz,ang,scale))
 geo.REFS[:]=refs
 focus_canopy()
 for key in list(geo.DATA):
  if str(key[0]).startswith(('Gordon • plane','Malet plane')):del geo.DATA[key]
def apply_materials():
 import bpy
 from masonry import Surface
 for k in ('planeWood','planeTwigs','pith','mulch','duff','russet','brindle','litter','bark'):
  m=bpy.data.materials.get(k)
  if not m:continue
  s=Surface(m)
  grain=s.vector(s.p,(3.071,2.674,1.881),-2067,821,'Cambium')
  mottled=s.noise(grain,1.17,2.238,-1471,720,'Peeling bark',.633)
  furrow=s.vector(s.p,(34.,39.,5.22),-2197,-281,'Fissures')
  grain=s.noise(furrow,1.341,3.396,-1466,-153,'Long grain',.65)
  normal=s.bump(grain,.648,.016,233,-364,'Grooves')
  pat=s.map(mottled,.482,.542,.0,.95,-910,590,'Papery flakes',True)
  c=s.mix(pat,s.c,(.37,.338,.223,1) if k=='planeWood' else tuple(t*.46 for t in s.c[:3])+(1,),-288,530,'Moult')
  d=s.mix(.424,c,grain,313,317,'Fines','MULTIPLY')
  s.set(Base_Color=d,Normal=normal,Roughness=.721)
 for k in range(1,6):
  m=bpy.data.materials.get('leaf%d'%k)
  if not m:continue
  b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  b.inputs['Subsurface Weight'].default_value=0
  b.inputs['Roughness'].default_value=.514
  b.inputs['Coat Weight'].default_value=.079
  # Thin leaf transmission for the sunlit canopy.
  nt=m.node_tree;mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.194;mix.location=(1334,223)
  t=nt.nodes.new('ShaderNodeBsdfTranslucent');t.location=(1002,-449)
  if b.inputs['Base Color'].links:nt.links.new(b.inputs['Base Color'].links[0].from_socket,t.inputs[0])
  nt.links.new(b.outputs[0],mix.inputs[1]);nt.links.new(t.outputs[0],mix.inputs[2]);out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');out.location=(1586,190);nt.links.new(mix.outputs[0],out.inputs[0])
def finalise(s,report):
 from collections import Counter
 report['camden_trees']=dict(Counter(q['lod']for q in USED))
 (D/'logs'/(report['name']+'_city_trees.json')).write_text(json.dumps(USED,ensure_ascii=False,separators=(',',':')))
def adjust_routes():
 from campus_api import ROUTES
 if 176 in CAMERAS:CAMERAS[176].update(eye=(252.52,-44.229,1.621),target=(256.721,-40.526,1.874),lens=19.8)
 name='Waterstones • Gower Street to Dillons coffee'
 if name in ROUTES:
  pts=ROUTES[name]
  if len(pts)>6 and abs(pts[2][0]-256.753)<.25:
   ROUTES[name]=list(pts[:2])+[(257.93,-69.025,1.655),(256.59,-68.528,1.655)]+list(pts[3:])

 for title in list(ROUTES):
  pts=list(ROUTES[title])
  if title.startswith('Endsleigh Gardens | From the Bartlett'):
   # Fan out on the pavement around three mature pollarded planes.
   if abs(pts[10][0]+83.79)<1.5 and len(pts)==26:
    pts[10]=(-82.684,115.63,1.689)
    pts[20]=(-15.21,166.604,1.68);pts[21]=(-1.94,166.173,1.68);pts[22]=(2.38,166.474,1.68)
    ROUTES[title]=pts
  if title.startswith('Gower Place • Kathleen Lonsdale') and len(pts)>6:
   pts[1]=(-97.912,16.949,1.653)
   pts[2]=(-95.036,32.05,1.663)
   pts[3]=(-93.042,50.455,1.666)
   pts[1:1]=[(-99.145,9.292,1.653)]
   ROUTES[title]=pts

def focus_canopy():
 """Reduce oversize foliage near the photographic and walking paths. Preserve
 random sequences and previously audited trunks while replacing distant LODs."""
 from campus_api import CAMERAS,ROUTES
 from shapely import LineString
 points=[Point(*q['eye'][:2])for q in CAMERAS.values()if q['eye'][2]<12]
 lines=[LineString([v[:2]for v in track])for track in ROUTES.values()if any(v[2]<12 for v in track)]
 if not points and not lines:return
 near=STRtree(points+lines)
 updated={}
 for k,(p,g,n,xyz,ang,scale)in enumerate(geo.REFS):
  if not n.startswith('Plane · L')or p:continue
  x,y,z=xyz;current=int(n[-3]);idx=int(n[-1]);point=Point(x,y)
  d=point.distance(near.geometries[near.nearest(point)])
  goal=max(current,2 if d<18.8 or 127<x<241 and -540<y<-411 else 1 if d<68 else 0)
  if goal==current:continue
  key='Plane · L%d.%d'%(goal,idx%(2 if goal==2 else 3))
  geo.REFS[k]=(p,g,key,xyz,ang,scale)
  updated[(round(x,3),round(y,3))]=(goal,key)
 for row in USED:
  u=updated.get(tuple(row['placed']))
  if u:row.update(lod=u[0],prototype=int(u[1][-1]))
 print('Context trees promoted near human viewpoints',len(updated),flush=True)
