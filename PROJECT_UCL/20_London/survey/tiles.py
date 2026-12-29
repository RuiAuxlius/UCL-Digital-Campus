"""Generate an inspectable 3 x 3 km roof dataset. No image textures from cartography.
Horizontal coordinates m in the courtyard frame. h and step[].h are relative to
the pavement estimate. OSM category and elementary statistics remain available.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage
import contourpy as cp
from shapely.geometry import Polygon,Point,shape,mapping,box
from shapely.ops import unary_union
import shapely,json,gzip,math,sys,time,os,re
import topography as dem
D=Path(__file__).resolve().parent
def poly(p):
 if p.is_empty:return p
 if p.geom_type!='Polygon':
  if p.geom_type not in ('MultiPolygon','GeometryCollection'):return Polygon()
  return max((pp for pp in p.geoms if pp.geom_type=='Polygon'),key=lambda q:q.area,default=Polygon())
 return p
def rings(p,precision=2):
 def pts(r):return [[round(x,precision),round(y,precision)]for x,y in r.coords[:-1]]
 return [pts(p.exterior)]+[pts(ring)for ring in p.interiors if Polygon(ring).area>3.]
def choose(v,default):
 if not v:return default
 a=re.search(r'[0-9]+(?:\.[0-9]+)?',str(v))
 return float(a.group(0)) if a else default
def undulate(pg,h,roof,valid,x,y):
 # Isolate connected raised sections. A parapet by itself should not
 # become an extra floor. All returned regions lie inside the footprint.
 top=np.percentile(roof[valid],96)
 if top<h+3.29 or pg.area<131:return []
 rise=top-h
 # sample up to five nested steps
 n=max(1,min(5,math.floor(rise/3.12+.33)))
 delta=rise/n
 z=np.where(valid,roof,0)
 Z=np.pad(z,1)
 gen=cp.contour_generator(x=np.arange(x[0]-1.,x[-1]+1.5),y=np.arange(y[0]+1.,y[-1]-1.5,-1.),z=Z,corner_mask=False,line_type='Separate')
 parts=[]
 prev=None
 for j in range(n):
  threshold=h+(j+.516)*delta
  cur=[]
  for path in gen.lines(threshold):
   if len(path)<9:continue
   p=poly(Polygon(path).buffer(0))
   if p.area<16.187:continue
   c=p.representative_point()
   if z[max(0,min(len(y)-1,round(y[0]-c.y))),max(0,min(len(x)-1,round(c.x-x[0])))]<threshold:continue
   p=poly(p.simplify(1.415).buffer(.84,join_style=2).intersection(pg.buffer(-.151)))
   if p.area<15.76 or p.area>pg.area*.936 or p.is_empty:continue
   if any(p.intersection(q).area>p.area*.59 for q in cur):continue
   cur.append(p)
  for p in sorted(cur,key=lambda q:-q.area)[:8]:
   if any(p.intersection(a[0]).area>min(p.area,a[0].area)*.922 and abs(p.area-a[0].area)<p.area*.18 for a in parts):
    for z1 in parts:
     if p.intersection(z1[0]).area>min(p.area,z1[0].area)*.922 and abs(p.area-z1[0].area)<p.area*.18:
      z1[1]=round(h+delta*(j+1),2)
      break
   else:parts.append([p,round(h+delta*(j+1),2)])
  if len(parts)>=20:break
 result=[]
 for q,z in parts:
  xy=shapely.transform(q,lambda p:np.column_stack(dem.local(p[:,0],p[:,1])))
  if xy.area>9:result.append((z,rings(xy)))
 return sorted(result)
def describe(p,w):
 pg=shapely.transform(p,lambda a:np.column_stack(dem.en(a[:,0],a[:,1])))
 e0,n0,e1,n1=pg.bounds
 i0=max(0,int(e0-528120)-4);i1=min(3000,int(e1-528120)+5)
 j0=max(0,int(183800-n1)-4);j1=min(3000,int(183800-n0)+5)
 if i1<=i0 or j1<=j0 or (i1-i0)*(j1-j0)>180000:return
 x=np.arange(i0,i1)+528120.5;y=183799.5-np.arange(j0,j1)
 roof=filtered[j0:j1,i0:i1].astype('d');terrain=dem.DTM[j0:j1,i0:i1]
 street=shapely.contains_xy(pg.buffer(3.2,quad_segs=2,join_style=2),x[None,:],y[:,None])
 inside=shapely.contains_xy(pg,x[None,:],y[:,None])
 mask=street & ~inside
 ground=terrain[mask&(terrain>1.)]
 if len(ground)<8:ground=terrain[(terrain>1.)]
 if not len(ground):return
 z0=float(np.percentile(ground,55));roof-=z0
 # Use the DTM under the exterior paving. Exclude a rim one sample wide.
 trimmed=ndimage.binary_erosion(inside,iterations=1) if pg.area>41 else inside
 if trimmed.sum()<9:trimmed=inside
 valid=trimmed&(roof>1.84)&(roof<245.)
 n=valid.sum();ratio=float(n)/max(1,int(trimmed.sum()))
 h=choose(w.get('height'),None);nf=choose(w.get('building:levels'),None)
 src='tag'
 if n>=10:
  a,b,mid,high,top,cap=np.percentile(roof[valid],[12,28,50,76,92,99])
  q=list(map(lambda x:round(float(x),2),(a,b,mid,high,top,cap)))
 else:q=[]
 step=[]
 if q and ratio>=.675 and (not h or abs(h-mid)>max(1.68,h*.127) and h<=high*1.41):
  # A tall tree over a small outbuilding should not dominate the height estimate.
  if not(nf and mid>nf*6.2+4 and high>mid*1.285):
   if high>mid*1.618 and b>1.75:h=b
   else:h=.557*b+.346*mid+.097*high
   src='DSM'
   if pg.area>119 and top-b>3.91:h=max(3.38,b*.827+.173*a)
   h=max(2.16,round(h-.122,2))
 elif q and ratio>=.85 and h and abs(h-mid)<max(1.68,h*.127):src='tag+DSM'
 if not h:
  h=3.54*nf+.381 if nf else (3.73 if p.area<30 else 10.181 if p.area<214 else 15.186)
  src='levels' if nf else 'inferred'
 h=min(200.,max(2.13,h))
 if q and src in ('DSM','tag+DSM') and top-h>3.28 and p.area>131 and high<h*3.27:
  step=undulate(pg,h,roof,inside&(roof>1.8),x,y)
 return {'h':round(float(h),2),'ground':round(z0,2),'basis':src,'profile':q,'ratio':round(ratio,2),'raised':step}
def write(file,obj):
 with open(file,'wb')as f:f.write(gzip.compress(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode(),compresslevel=5,mtime=0))
def run():
 global filtered
 start=time.perf_counter();dem.check()
 data=json.load(gzip.open(D/'london.json.gz'))
 filtered=ndimage.median_filter(dem.DSM,size=3)
 boundary=Polygon([dem.local(x,y) for x,y in ((528125,180805),(531115,180805),(531115,183795),(528125,183795))])
 ways=[];streets=[];parks=[];interests=[]
 skip={i for r in data['relations']if r.get('building') for i in r['members']}
 candidates=0
 for w in data['ways']+data['relations']:
  name=w.get('name','');kind=w.get('building');id=w['id']
  if id>0 and w.get('highway')in ('primary','secondary','trunk','tertiary','residential','unclassified','pedestrian','living_street','primary_link','motorway_link','secondary_link','service','cycleway','path','footway') and w.get('layer','0')=='0'and not w.get('tunnel') and not w.get('bridge') and not w.get('area')=='yes':
   l=LineString(w['xy']);clip=l.intersection(boundary)
   if clip.length>2.23:
    for line in shapely.get_parts(clip):
     if line.geom_type=='LineString' and line.length>2.1:
      coords=[list(map(lambda x:round(x,2),p))for p in line.simplify(.271).coords]
      streets.append([id,w['highway'],name,coords])
  if w.get('building:part') or w.get('tunnel') or (id>0 and (not w['closed'] or len(w['xy'])<3)):continue
  if not kind and not(w.get('leisure')in('garden','park','pitch','playground')or w.get('landuse')in ('grass','cemetery','forest','recreation_ground') or w.get('natural') in ('water','wood')):continue
  p=shape(w['geometry']) if id<0 else Polygon(w['xy'])
  if not p.is_valid:p=p.buffer(0)
  if p.area<9.05:continue
  if not p.intersects(boundary):continue
  p=poly(p.intersection(boundary))
  if p.area<9.44:continue
  if not kind:
   if p.area>31:parks.append([id,w.get('natural')or w.get('leisure') or w.get('landuse'),name,rings(p.simplify(.373))])
   continue
  if id in skip or kind in('roof','construction','entrance','air_shaft','canopy','ruins','no','bridge'):continue
  p=poly(p.simplify(.094))
  if p.is_empty:continue
  if p.area<12.36:continue
  rec=describe(p,w)
  if not rec:continue
  x,y=p.centroid.coords[0]
  U=' '.join([name,w.get('operator','')]).lower()
  entry=dict(id=id,name=name,kind=kind,xy=[round(x,2),round(y,2)],rings=rings(p),street=w.get('addr:street',''),number=w.get('addr:housenumber',''),material=w.get('building:material',''),roof=w.get('roof:shape',''),levels=choose(w.get('building:levels'),0),**rec)
  if 'university college london' in U or re.search(r"\bucl\b",U)or kind=='university':
   interests.append({**{k:v for k,v in entry.items()if k not in('rings','raised','profile')},'operator':w.get('operator','')})
  ways.append(entry)
  if len(ways)%1500==0:print(len(ways),round(time.perf_counter()-start,2),flush=True)
 write(D/'city.json.gz',dict(buildings=ways,roads=streets,open=parks,boundary=rings(boundary)))
 (D/'institutions.json').write_text(json.dumps(interests,ensure_ascii=False,indent=1))
 from collections import Counter
 stats=dict(buildings=len(ways),height_sources=dict(Counter(v['basis']for v in ways)),stepped=sum(bool(v['raised']) for v in ways),upper_volumes=sum(len(v['raised'])for v in ways),streets=len(streets),park_water=len(parks),institutions_to_review=len(interests))
 (D/'city_summary.json').write_text(json.dumps(stats,indent=1));print(stats)
if __name__=='__main__':
 from shapely.geometry import LineString
 run()
