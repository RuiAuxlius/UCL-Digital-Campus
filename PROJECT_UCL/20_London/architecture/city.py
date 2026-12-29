"""Outer London. Four levels of geometry over the same registered terrain and footprint survey.
Each district has its own editable multi-material batch and GN library of modelled frames.
Coordinates can be matched by the source_osm attribute on meshes and on window lines.
"""
from pathlib import Path
import time,sys,json,gzip,random
from math import floor,ceil,cos,sin,atan2,hypot,dist,pi,sqrt
from collections import Counter,defaultdict
import bpy,geo,numpy as np,shapely as sh
from shapely import Polygon,STRtree,LineString,Point
from shapely.geometry.polygon import orient
from campus_api import camera,CAMERAS
from blocks import Batch,Openings,folder
import london_bays as bays
D=Path(__file__).resolve().parents[1];S=D/'survey'
Q=json.load(gzip.open(S/'city.json.gz'));index={b['id']:b for b in Q['buildings']}
Z=np.load(S/'field.npz')['surface'].tolist()
PALETTE=dict(bays.PALETTE,ldBath='BCB2A3',ldDove='9AA1A0',ldConcrete='AAA497',ldStock0='807362',ldStock1='8E7C63',ldStock2='7E6854',ldStock3='726059',ldWhite='D6CCC1',ldRust='9A5F49',ldBrick='7A4C40',ldRed='8B5040',ldStock4='968976',ldPlaster='C8BBA5',ldWorm='A7A09A',ldBuff='A09379',ldLead='616263',ldCap='696762',ldPlant='95938D',ldZinc='777E80',ldAsphalt='5C5957',ldRiver='4C5759',ldPath='A99C8A',ldTrail='9E927B',ldGrass='687348',ldTurf='71814A',ldTree='515B3C',ldGround='938E86',ldPaleGreen='858869',ldEdge='B6AB9B',ldBlack='373A38',ldRoof0='575659',ldRoof1='595959',ldRoof2='626264',ldRoof3='676462',ldRoof4='787772')
# Aligned with divisions of the 8 metre surface. All existing civic / campus ground
# slabs, including hard-carved entrances to the lower levels, remain on their datum.
XA,YA,XB,YB=-384.,-552.,728.,480.
used={};coveredRoads=set();coveredParks=set()
has_town=False
def in_pad(x,y,m=0):return XA+m<=x<=XB-m and YA+m<=y<=YB-m
def alt(x,y):
 if in_pad(x,y):return 0.
 u=(x+2192)*.125;v=(y+2192)*.125;i=max(0,min(547,int(u)));j=max(0,min(547,int(v)))
 a=Z[j];b=Z[j+1];t=u-i;k=v-j
 return a[i]+(a[i+1]-a[i])*t+(b[i]-a[i])*k+(b[i+1]+a[i]-a[i+1]-b[i])*t*k
def sections(q):
 h=q['h'];x,y=q['xy'];tag=q['levels'];res=q['kind'] in ('terrace','house','apartments','dormitory','residential') or ('Square'in q['street']and h<22)
 n=max(1,round(tag if tag and 2.43<h/tag<5.84 else h/(3.52 if res else 3.75)))
 return min(53,n)
def prepare():
 global has_town
 if 'bloomsbury'not in sys.modules:return
 import bloomsbury as b
 has_town=True
 fg=b.foreground
 def district(w,p,detail):
  uid=w['id'];q=index.get(uid)
  if q is None:return fg(w,p,detail)
  used[uid]=(detail,b.ucl(w))
  return [sections(q),q['h'],q['basis']+' · interpreted local street datum']
 b.foreground=district
 put=b.box
 def trim(n,c,d,m,*a,**kw):
  x,y,z=c;w,l,h=d
  if n=='Outer datum':
   x0,y0,x1,y1=max(XA,x-w*.5),max(YA,y-l*.5),min(XB,x+w*.5),min(YB,y+l*.5)
   if x1<=x0 or y1<=y0:return
   return put(n,((x0+x1)*.5,(y0+y1)*.5,z),(x1-x0,y1-y0,h),m,*a,**kw)
  return put(n,c,d,m,*a,**kw)
 b.box=trim
 street=b.road
 def road(w):
  if all(in_pad(x,y,4.)for x,y in w['xy']):
   coveredRoads.add(w['id']);return street(w)
  return 0
 b.road=road
 prior=b.prism
 def park(n,xy,z0,z1,m,*a,**kw):
  if m=='farPark' and not all(in_pad(x,y,1.)for x,y in xy):return
  return prior(n,xy,z0,z1,m,*a,**kw)
 b.prism=park
def build():
 for i,n,eye,t,v,shft in [
 (265,'Camden · university quarter',(601,-591,414),(45,91,10),39,0),
 (266,'Over Fitzrovia · beyond the BT Tower',(65,-892,218),(60,70,25),52,0),
 (267,'St Pancras · the Barlow span',(-510,1387,149),(-271,560,19),44,0),
 (268,'The rooftops of Bloomsbury',(340,444,82),(86,-33,20),69,.025),
 (269,'Westminster and the southern approach',(1740,-357,485),(351,48,9),34,0),
 (270,'Skyline · from the southern edge of the survey',(1542,235,148),(82,-156,26),92,0),
 (271,'3 × 3 km · national grid',(42,48,3240),(42,48,0),28,0),
 (272,'Euston Road · the west approach',(-222,-628,47),(-177,-98,17),69,.025),
 (273,'Above the chimney pots',(613,-84,45),(247,-76,14),83,.025)]:
  camera(i,n,eye,t,v);CAMERAS[i]['shift']=shft
def after_geometry():
 if 'botanic' not in sys.modules:return
 # Anchor the outer stems to the field. Even far branches are linked, not images.
 for j,(p,g,n,loc,r,k) in enumerate(geo.REFS):
  if not p and (n.startswith('Plane · L')or n.startswith('Camden · young')):
   x,y,z=loc;geo.REFS[j]=(p,g,n,(x,y,z+alt(x,y)),r,k)
 rng=random.Random(532);geo.group('54 City / Additional municipal trees')
 for x,y,ht,width in json.load(gzip.open(S/'outer_trees.gz')):
  w=max(1.76,min(width or ht*.554,ht*1.18))/13.83
  geo.instance('Plane · L0.%d'%rng.randrange(3),(x,y,alt(x,y)-.14),rng.random()*pi*2,(w,w*.919,min(33,ht)/17.206))
def polygon(rings,tol):
 p=Polygon(rings[0],rings[1:])
 if not p.is_valid:p=p.buffer(0.)
 if p.geom_type!='Polygon':p=max((q for q in sh.get_parts(p)if q.geom_type=='Polygon'),key=lambda q:q.area,default=Polygon())
 if tol:p=p.simplify(tol)
 return orient(p,sign=1)
def loops(p):return [list(r.coords)[:-1]for r in (p.exterior,*p.interiors)]
def solid(batch,p,z,h,mat,roof,base=False,profile=None):
 # One wall per contour segment. Triangulate caps only at courtyards.
 if p.is_empty or h-z<.027:return
 rows=loops(p)
 for pts in rows:
  n=len(pts);bottom=[(x,y,z)for x,y in pts];top=[(x,y,h if profile is None else profile(x,y))for x,y in pts]
  fs=[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
  mm=[mat]*n
  if len(rows)==1:
   if base:fs.append(tuple(reversed(range(n))));mm.append(mat)
   fs.append(tuple(range(n,2*n)));mm.append(roof)
  batch.add(bottom+top,fs,mm)
 if len(rows)>1:
  for tri in sh.constrained_delaunay_triangles(p).geoms:
   pts=list(tri.exterior.coords)[:-1]
   if not tri.exterior.is_ccw:pts.reverse()
   batch.add([(x,y,h)for x,y in pts],[(0,1,2)],roof)
   if base:batch.add([(x,y,z)for x,y in pts],[(2,1,0)],mat)
def tile(x,y):
 i,j=floor((x+68)/336),floor((y+128)/336)
 return ('W'if i<0 else'E')+str(abs(i))+('·S' if j<0 else '·N')+str(abs(j))
def street_anchor(b):
 x,y=b['xy'];dx=max(abs(x-94)-279.,abs(y-41)-195.)
 if -492<x<811 and abs(y+75)<85:dx=min(dx,abs(y+75)+max(0.,-x-253,x-598)-39)
 if -219<x<423 and -67<y<329:dx=min(dx,max(abs(y-142)-132,abs(x-82)-232))
 return 0 if dx<0 else 1 if dx<208 else 2 if dx<609 else 3
def identity(b,p,n,gen):
 # Small terraced houses, civic / Edwardian, office, curtain wall.
 k=b['kind'];m=b['material'];street=b['street'];name=b['name']
 square=any(s in street for s in ('Square','Place','Crescent','Woburn Walk','Gower Street','Cartwright Gardens','Goodge Street','North Gower','Bedford Row'))
 domestic=k in ('terrace','residential','house','semidetached_house','apartments','pub','retail','hotel','dormitory')
 domestic=(domestic or p.area<255 and n<7 or square and p.area<441)and p.area<670 and n<=7
 if m in ('glass','panels','metal')or (k=='office'and n>8 and gen.random()<.48):style=3
 elif m=='concrete' or (n>7 and not domestic) or (k in ('office','commercial')and p.area>383 and m!='brick'):style=2
 elif domestic or (square and p.area<439):style=0
 else:style=1
 if m in ('plaster','stone','sandstone') or style==0 and 'Fitzroy Square'in street:mat=gen.choice(['ldBath','ldPlaster','ldWhite','ldBath'])
 elif m=='brick' or style==0:mat=gen.choice(['ldStock0','ldStock4','ldStock1','ldStock2','ldStock1','ldStock3','ldBrick']if not square else ['ldStock0','ldStock1','ldStock1','ldStock4','ldStock3'])
 elif style>=2:mat=gen.choice(['ldDove','ldConcrete','ldWorm','ldPlaster','ldBath','ldWorm','ldZinc'])
 else:mat=gen.choice(['ldStock1','ldStock0','ldBrick','ldBath','ldRust','ldBrick','ldRed','ldBuff','ldBath','ldStock3'])
 return style,mat
def slopes(B,p,b,mat,roof,h,q,gen,level,style):
 # Where the roof profile and footprint support it, model inward slopes and
 # party-wall stacks. Preserve surveyed multi-level returns instead elsewhere.
 points=list(p.exterior.coords)[:-1]
 if len(points)<3:return
 forms=b['roof']
 hip=forms in ('mansard','hipped','gabled','gambrel','quadruple_saltbox','pyramidal','double_saltbox','saltbox')or (style==0 and forms!='flat' and p.area>42 and gen.random()>.18)
 if not b['raised'] and hip and not p.interiors:
  edge0,edge1=max(zip(points,points[1:]+points[:1]),key=lambda pair:dist(*pair))
  theta=atan2(edge1[1]-edge0[1],edge1[0]-edge0[0])
  depths=[cos(theta)*v-sin(theta)*u for u,v in points]
  span=max(depths)-min(depths)
  if span<2.1:return
  c=p.representative_point();d=min(c.distance(p.exterior),span*.5)
  inset=max(1.04,min(3.43,d*.774))
  top=p.buffer(-inset,join_style='mitre')
  if not top.is_empty and top.geom_type=='Polygon'and p.area>10.:
   # The roof pitch springs behind the street parapet.
   step=min(2.34,inset*.731)
   if q:step=min(step,max(.46,q[-2]-b['h']+.22))
   s=p.difference(top)
   outline=set(points)
   if not s.is_empty and s.geom_type=='Polygon':
    for f in sh.constrained_delaunay_triangles(s).geoms:
     pts=list(f.exterior.coords)[:-1]
     if not f.exterior.is_ccw:pts.reverse()
     B.add([(x,y,h+(.018 if (x,y)in outline else step))for x,y in pts],[(0,1,2)],roof)
    B.add([(x,y,h+step)for x,y in list(top.exterior.coords)[:-1]],[tuple(range(len(top.exterior.coords)-1))[::1 if top.exterior.is_ccw else -1]],roof)
 if style==0 and h>6.18 and p.area>27 and not b['raised']:
  es=sorted(((dist(a,c),a,c)for a,c in zip(points,points[1:]+points[:1])),reverse=True)
  for wid,a,c in es[:(2 if p.area>73 else 1)]:
   if wid<4.08:continue
   ang=atan2(c[1]-a[1],c[0]-a[0]);ss=sin(ang);cc=cos(ang);u=.574*wid
   x=a[0]+u*cc-.414*ss;y=a[1]+u*ss+.414*cc
   if not p.contains(Point(x,y)):continue
   ht=gen.uniform(1.42,2.25)
   B.box(x,y,h+.47*ht,1.45,.61,ht*1.11,mat,ang)
   if level<3:B.box(x,y,h+ht+.014,1.579,.747,.151,'ldHead',ang)
   if level<2:
    for t in (-.431,0,.431):B.pot(x+t*cc,y+t*ss,h+ht+.042,.141,gen.uniform(.345,.712),'ldTerracotta',8)
 elif style>=1 and level<3 and (not hip or b['raised']) and p.area>81.:
  if b['raised']:return
  c=p.representative_point();d=min(8.,c.distance(p.boundary)*1.29)
  if d<1.91:return
  a,c2=max(zip(points,points[1:]+points[:1]),key=lambda a:dist(*a))
  a0=atan2(c2[1]-a[1],c2[0]-a[0])
  ht=gen.uniform(.75,1.7)
  B.box(c.x,c.y,h+ht*.42,d,.64*d,ht,'ldPlant',a0)
  B.box(c.x,c.y,h+ht*.936,d+.155,.64*d+.15,.116,'ldLead',a0)
  if level<2:
   for i in (-1,1):
    x=c.x+i*d*.243*cos(a0);y=c.y+i*d*.243*sin(a0)
    B.pot(x,y,h+ht*.94,d*.186,.143,'ldSill',14)
    B.pot(x,y,h+ht*.94+.144,d*.156,.028,'ldLouvre',14)
    for l in (-.5,0.,.5):B.box(x,y+l*d*.123,h+ht*.94+.175,d*.274,.042,.033,'ldZinc',a0)
def facade(B,ap,t,edges,n,style,level,height,zc,entry,uid,q,gen,primary=True):
 pitch=(2.682,3.026,3.21,2.563)[style]
 for j,(x,y,a,L,blocked) in enumerate(edges):
  if blocked or L<2.13 or height<2.74:continue
  isfront=j==entry and level<=1 and primary
  length=max(1,round(L/pitch))
  angle=sin(a);c=cos(a);w=L/length
  # Repeating complete bays prevents partial windows across changes in direction.
  def p(u,t,h):return x+u*c+t*angle,y+u*angle-t*c,h
  cols=ceil(length/6)
  for col in range(cols):
   i=round(length*col/cols);b=round(length*(col+1)/cols)
   us=((i+b)-length)*.5*w
   rows=ceil(n/9)
   for row in range(rows):
    k0=round(row*n/rows);k1=round((row+1)*n/rows)
    door=isfront and i<=length//2<b and row==0 and L>4.08
    ap.place(t,(style,level,b-i,k1-k0,int(door)),p(us,0.,zc+k0*height/n),(w/3.15,1.,height/n/3.77),a,uid)
  if level>=2 or not primary:continue
  def box(u,offset,z,W,D,H,m):B.box(*p(u,offset,z+zc),W,D,H,m,a)
  h=height
  box(0,.048,h-.086,L+.112,.303,.215,'ldHead'if style<=1 else 'ldZinc')
  box(0,.009,h+.018,L+.124,.374,.082,'ldSill')
  if n>=2 and style<=2:
   box(0,.039,h/n-.094,L+.057,.281,.194,'ldFrame' if style==0 else 'ldSill')
   if style==0 or (style==1 and gen.random()>.66):box(0,.019,.195,L,.139,.39,'ldBath')
  if level==0 or isfront:
   if n>=3 and style==0:
    box(0,.036,h-.345,L+.071,.211,.116,'ldHead')
    box(0,.027,h-.25,L+.086,.221,.066,'ldFrame')
    if isfront and gen.random()>.363:
     rise=h/n;ht=rise+.455
     box(0,.42,ht,L-.491,.938,.135,'ldHead')
     for z in (.141,.243,.985):box(0,.825,ht+z,L-.51,.052,.052,'ldGraphite')
     m=ceil((L-.63)/.165)
     for k in range(m+1):box((k/m-.5)*(L-.58),.823,ht+.51,.023,.027,1.012,'ldGraphite')
     for d in (-1,1):box(d*(L*.5-.286),.443,ht+.985,.044,.839,.044,'ldGraphite')
   if style in (0,1) and L>5.31:
    u=-L*.5+.247
    box(u,.168,h*.484,.077,.092,h*.965,'ldGraphite')
    for k in range(n):box(u,.12,(k+.503)*h/n,.144,.194,.093,'ldRoof1')
   elif style==2 and n>2:
    for k in range(n-2):box(0,.065,(k+2)*h/n,L+.021,.212,.139,'ldSill')
   if q.get('campus') and isfront:box(1.237 if length%2 else -.056,.225,1.69,.497,.081,.779,'ucl')
def edges(p,h,tree,heights,primary=True):
 result=[]
 for ring in loops(p):
  for (a,b),(c,d)in zip(ring,ring[1:]+ring[:1]):
   L=hypot(c-a,d-b)
   if L<2.13:continue
   x,y=(a+c)*.5,(b+d)*.5;ang=atan2(d-b,c-a)
   result.append((x,y,ang,L,False))
 if tree is not None and result:
  arr=np.asarray(result);k=np.arange(len(result))
  # Cull party walls. This only removes openings where the neighbour fully
  # occludes the middle band. Wall meshes still enclose the original outline.
  pts=sh.points(arr[:,0]+.419*np.sin(arr[:,2]),arr[:,1]-.419*np.cos(arr[:,2]))
  jj,ii=tree.query(pts,predicate='within')
  blocked={int(j)for j,i in zip(jj,ii)if heights[i]>=h-1.43}
  for j in blocked:result[j]=(*result[j][:4],True)
 return result
def preferred(edges,roads):
 use=[(x,y,i,l)for i,(x,y,a,l,blocked)in enumerate(edges)if not blocked and l>4.08]
 if not use:return -1
 pts=sh.points([a for a,b,j,l in use],[b for a,b,j,l in use]);indices=roads.nearest(pts)
 dd=sh.distance(pts,roads.geometries[indices])
 return min((float(d)-.06*min(15,l),j)for d,(a,b,j,l)in zip(dd,use))[1]
def select_records():
 old,bypass=set(),set()
 if has_town:
  import bloomsbury as b
  old={k['id']for k in b.loaded()[0]if k.get('building')}
  bypass=set(b.EXTRA)|{-1398551,-11948662}
  if 'fitz' in sys.modules:bypass|={-20292805,-20292806}
  old-=used.keys()
 records=[]
 for q in index.values():
  i=q['id'];x,y=q['xy']
  if i in bypass or (i in old and abs(x)<=925 and abs(y)<=930):continue
  if has_town and i>0 and i not in used and (-160<x<238 and -150<y<103):continue
  level=street_anchor(q)
  p=polygon(q['rings'],[.11,.31,.693,1.09][level])
  if p.is_empty or p.area<6.4:continue
  if i in used and used[i][0]:level=0 if abs(x)<498 and abs(y)<379 else min(1,level)
  q['campus']=i in used and used[i][1]
  records.append((q,level,p))
 return records
def blocks(s,C,rep):
 a=time.monotonic();configs=select_records();stats=Counter()
 heights=np.asarray([q['h']for q,k,p in configs])
 tree=STRtree([p for q,k,p in configs]);roads=STRtree([LineString(xy) for uid,tag,name,xy in Q['roads']if tag not in ('footway','path','service','cycleway')])
 tiles=defaultdict(list)
 for q,k,p in configs:tiles[tile(*q['xy'])].append((q,k,p))
 colls={k:folder('London  '+k,C)for k in sorted(tiles)}
 ap=Openings('Openings')
 def note(*args):print('%.2fs'%(time.monotonic()-a),'London',*args,flush=True)
 note(len(configs),'outlines',len(colls),'cells')
 cache=[]
 for tk,rows in sorted(tiles.items()):
  B=Batch()
  for q,level,p in rows:
   x,y=q['xy'];uid=q['id'];B.uid=uid;gen=random.Random(uid)
   n=sections(q);height=q['h'];ground=alt(x,y);h=ground+height
   style,mat=identity(q,p,n,gen);roof='ldRoof%d'%gen.randrange(5)
   low=min(ground-.47,min(alt(px,py)for px,py in list(p.exterior.coords)[:-1])-.281)
   solid(B,p,low,h,mat,roof,True)
   es=edges(p,height,tree,heights);entry=preferred(es,roads)if level<2 else -1
   facade(B,ap,tk,es,n,style,level,height,ground,entry,uid,q,gen)
   slopes(B,p,q,mat,roof,h,q['profile'],gen,level,style)
   stats['block']+=1;stats['band_'+str(level)]+=1;stats['type_'+str(style)]+=1;stats[q['basis']]+=1
   for z,rings in q['raised']:
    v=polygon(rings,.521 if level<=1 else 1.09)
    if v.area<6.13 or z-height<1.288:continue
    # A broad occupied penthouse and a compact rooftop plant room are
    # interpreted differently, while retaining both DSM boundaries.
    plant=v.area<55 and z-height<4.79 or z-height<2.684
    solid(B,v,h-.138,z+ground,'ldZinc' if plant else mat,roof,True)
    if not plant:
     ne=max(1,round((z-height)/3.82))
     facade(B,ap,tk,edges(v,z,None,None),ne,style,max(1,level),z-height,h,-1,uid,q,gen,False)
    stats['roof_steps']+=1
   cache.append((uid,tk,level,style,mat,n,q['basis'],round(ground,3),round(h,3)))
  B.write('Roof survey · '+tk,colls[tk]);stats['shell_faces']+=len(B.starts)
 note('modelled',stats['block'],'shells')
 stats['modules'],stats['edge_instances']=ap.build(bays.unit,colls)
 counted=Counter(r[7]for rows in ap.rows.values()for r in rows)
 stats['openings']=sum((k[2]*k[3]-k[4])*counted[i]for k,i in ap.catalog.items())
 stats['doors']=sum(k[4]*counted[i]for k,i in ap.catalog.items())
 stats['detail_source_faces']=sum(len(o.data.polygons)for o in bpy.data.objects if 'aperture_rig'in o)
 rep['district']=dict(stats)
 (D/'logs'/(rep['name']+'_district.json.gz')).write_bytes(gzip.compress(json.dumps(dict(field_names=['id','tile','band','style','material','storeys','basis','origin_z','eaves_z'],rows=cache),separators=(',',':')).encode(),mtime=0))
 note('shutters and sashes',dict(stats))
 return colls
def land(s,C,rep):
 stats=Counter()
 boundary=Polygon(Q['boundary'][0]).buffer(.81,join_style='mitre')
 # Ground slabs use shared vertices within each 256 m piece to reduce memory.
 for xi in range(-2176,2176,256):
  for yi in range(-2176,2176,256):
   cell=sh.box(xi,yi,xi+256,yi+256)
   if not boundary.intersects(cell):continue
   fringe=not boundary.covers(cell)
   if in_pad(xi,yi) and in_pad(xi+256,yi+256)and has_town:continue
   B=Batch();vs=[];fs=[]
   for j in range(33):
    for i in range(33):
     x=xi+8*i;y=yi+8*j
     vs.append((x,y,alt(x,y)-.1335))
     if i*j==0 or has_town and in_pad(x-4,y-4):continue
     if fringe:
      face=sh.box(x-8,y-8,x,y)
      if not boundary.intersects(face):continue
      if not boundary.covers(face):
       cut=boundary.intersection(face)
       if cut.geom_type=='Polygon'and cut.area>1.e-6:
        edge=list(orient(cut,sign=1).exterior.coords)[:-1]
        B.add([(u,v,alt(u,v)-.1335)for u,v in edge],[tuple(range(len(edge)))],'ldGround')
       continue
     n=i+j*33
     fs.append((n-34,n-33,n,n-1))
   B.add(vs,fs,'ldGround');B.write('Ground  %d.%d'%(xi,yi),C);stats['terrain_cells']+=len(fs)
 # Surface roads at this scale follow polyline elevations. A central
 # exclusion leaves the accessible pavement and fitted kerbs in place.
 widths={'primary':9.43,'primary_link':6.33,'secondary':8.4,'secondary_link':7.41,'trunk':10.1,'tertiary':7.1,'residential':6.24,'unclassified':6.21,'service':3.25,'pedestrian':4.248,'living_street':4.45,'footway':1.52,'path':1.29,'cycleway':1.858}
 groups=defaultdict(Batch)
 for uid,tag,name,pts in Q['roads']:
  if uid in coveredRoads or tag not in widths:continue
  w=widths[tag];minor=tag in ('pedestrian','footway','path','cycleway')
  m='ldPath' if minor else 'ldAsphalt'
  stats['street_sections']+=1
  for (x0,y0),(x1,y1)in zip(pts,pts[1:]):
   L=hypot(x1-x0,y1-y0)
   if L<.04:continue
   c=(x1-x0)/L;r=(y1-y0)/L
   if has_town and -284<x0<635 and -232<y0<251 and -286<x1<640 and -236<y1<254:continue
   B=groups[tile(x0,y0)];B.uid=uid
   level=(-.034 if minor else -.066)+.001*(uid%13)
   def ribbon(u,l,d,h,m):
    N=max(1,ceil(L/6.21))
    for i in range(N+1):
     val=L*i/N+(-.188 if i==0 else .188 if i==N else 0)
     x=x0+c*val;y=y0+r*val
     a=x-r*(u-d*.5),y+c*(u-d*.5);b=x-r*(u+d*.5),y+c*(u+d*.5)
     a=(*a,alt(*a)+h);b=(*b,alt(*b)+h)
     if i:B.quad(a0,a,b,b0,m)
     a0,b0=a,b
   ribbon(0,L,w,level,m)
   if w>5.1:
    for sign in (1,-1):
     ribbon(sign*(w*.5+.932),L,1.988,-.032+.001*(uid%5),'ldEdge')
    if w>=7.07:ribbon(0,L,.098,level+.014,'ldFrame')
    if L>7.4 and -570<x0<784 and -563<y0<655:
     for sign in (-1,1):ribbon(sign*(w*.5-.278),L,.099,level+.018,'ldLight')
 for k,B in groups.items():
  B.write('Carriageways  '+k,C);stats['road_faces']+=len(B.starts)
 groups.clear()
 from shapely import constrained_delaunay_triangles
 for uid,tag,n,rings in Q['open']:
  p=polygon(rings,.285)
  if not p.area or has_town and all(in_pad(x,y,1.)for x,y in rings[0]) and uid>0:continue
  x,y=p.centroid.coords[0]
  if has_town and -232<x<415 and -133<y<426:continue
  B=groups[tile(x,y)];B.uid=uid
  m='ldRiver'if tag=='water'else 'ldTree' if tag in ('forest','wood') else 'ldGrass' if uid%3 else 'ldTurf'
  # Delaunay, with interior samples, respects gentle falls under public squares.
  if p.area>260.:
   x0,y0,x1,y1=p.bounds
   step=8. if p.area<30000 else 14.
   X,Y=np.meshgrid(np.arange(x0+3.,x1,step),np.arange(y0+3.,y1,step))
   mask=sh.contains_xy(p,X,Y)
   added=sh.multipoints(np.column_stack((X[mask],Y[mask])))
   xp=sh.get_parts(sh.delaunay_triangles(sh.GeometryCollection([p.segmentize(6.41),added])))
   xp=xp[sh.contains(p,sh.centroid(xp))]
  else:xp=sh.get_parts(constrained_delaunay_triangles(p))
  for tri in xp:
   pts=list(tri.exterior.coords)[:-1]
   if not tri.exterior.is_ccw:pts.reverse()
   B.add([(u,v,alt(u,v)-.088+.00043*(uid%9))for u,v in pts],[(0,1,2)],m)
  stats['greens']+=1
 for k,B in groups.items():
  B.write('Gardens  '+k,C);stats['park_faces']+=len(B.starts)
 rep['terrain']=dict(stats);print('London terrain',stats,flush=True)
def glaze():
 import finishes
 for k in PALETTE:
  mat=bpy.data.materials.get(k)
  if not mat:continue
  N=mat.node_tree.nodes;L=mat.node_tree.links
  bs=N.get('Principled BSDF')
  if not bs:continue
  def put(key,v):
   if key in bs.inputs:bs.inputs[key].default_value=v
  if k.startswith('ldPanes')or k in ('ldSky','ldLightRoom','ldWarm','ldRiver'):
   put('Metallic',.479);put('Coat Weight',.58);put('Roughness',.143 if k!='ldRiver' else .248);put('Coat Roughness',.115)
   if k in ('ldWarm','ldLightRoom'):
    put('Emission Color',(1.,.593,.238,1.))
    kn=N.new('ShaderNodeValue');kn.name=kn.label='City lights';kn.location=(245,-514);kn.outputs[0].default_value=.092 if k=='ldLightRoom'else .029;L.new(kn.outputs[0],bs.inputs['Emission Strength'])
  elif k.startswith(('ldStock','ldRed','ldBrick','ldRust','ldPlaster','ldBath','ldWorm','ldWhite','ldDove','ldConcrete','ldRoof','ldAsphalt','ldGround','ldTurf','ldGrass')):
   brick=k.startswith(('ldStock','ldBrick','ldRust','ldRed'))
   def node(name,x,y,lab):
    n=N.new('ShaderNode'+name);n.location=(x,y);n.name=n.label=lab;return n
   a=node('NewGeometry',-1100,347,'Metres');q=node('TexNoise',-552,93,'Weathering');L.new(a.outputs['Position'],q.inputs[0])
   q.inputs['Scale'].default_value=.182;q.inputs['Detail'].default_value=5.
   c=finishes.rgb(PALETTE[k])
   mix=node('MixRGB',392,162,'Exposure');mix.blend_type='MIX'
   mix.inputs[1].default_value=tuple(v*.458 for v in c[:3])+(1.,);mix.inputs[2].default_value=tuple(v*1.426 for v in c[:3])+(1.,)
   L.new(q.outputs[0],mix.inputs[0]);L.new(mix.outputs[0],bs.inputs['Base Color'])
   put('Roughness',.681 if k!='ldAsphalt' else .323)
   if brick:
    t=node('SeparateXYZ',-851,-347,'Registration');L.new(a.outputs[0],t.inputs[0]);comb=node('CombineXYZ',-302,-248,'Courses')
    sm=node('Math',-578,-337,'Chainage');sm.operation='ADD'
    L.new(t.outputs[0],sm.inputs[0]);L.new(t.outputs[1],sm.inputs[1]);L.new(sm.outputs[0],comb.inputs[0]);L.new(t.outputs[2],comb.inputs[1])
    b=node('TexBrick',-88,-236,'London stock');L.new(comb.outputs[0],b.inputs[0])
    for key,val in [('Scale',1.),('Mortar Size',.0052),('Mortar Smooth',.013),('Brick Width',.221),('Row Height',.076),('Color1',(.916,.905,.857,1)),('Color2',(.516,.482,.469,1)),('Mortar',(.909,.845,.768,1))]:b.inputs[key].default_value=val
    tone=node('MixRGB',636,232,'Kiln variation');tone.blend_type='MULTIPLY';tone.inputs[0].default_value=.638;L.new(mix.outputs[0],tone.inputs[1]);L.new(b.outputs[0],tone.inputs[2]);L.new(tone.outputs[0],bs.inputs['Base Color'])
    bump=node('Bump',528,-319,'Pointing');bump.inputs['Strength'].default_value=.247;bump.inputs['Distance'].default_value=.012;L.new(b.outputs[0],bump.inputs['Height']);L.new(bump.outputs[0],bs.inputs['Normal'])
def finalise(s,report):
 camera_object=next(o for o in bpy.data.objects if o.name.startswith('CAM 271 ·'))
 (a,b)=Q['boundary'][0][:2]
 camera_object.rotation_euler=(0.,0.,atan2(b[1]-a[1],b[0]-a[0]))
 camera_object.data.type='ORTHO';camera_object.data.ortho_scale=5500.
 camera_object.data.clip_end=7200.
 report['cameras'][271].update(projection='ORTHO',ortho_scale=5500,grid_north=True)
 C=folder('54 • London | DSM roofs and elevations',s.collection)
 blocks(s,C,report);land(s,folder('55 • London | DTM, streets and squares',s.collection),report)
 glaze()
 report['height_field']='8 m filtered EA terrain outside campus, eased to engineered central datum'
 report['lod']='Registration per signed OSM element. Facades outside the study buildings are inferred by roof, site, street and type.'
 s['Openings']='54 • London | surveyed shell and modeled window and door volumes. Repeats and frontages are inferred.'
