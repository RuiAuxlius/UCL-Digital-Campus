"""Reduce a Greater London snapshot to a consistent building, road and greenspace survey.
The working extract contains public feature tags. IDs use negative signs for relations.
Coordinates preserve the established grid used by the Wilkins geometry.
"""
from pathlib import Path
import osmium as osm
import json,sys,hashlib,gzip,time,math,os
from shapely.geometry import LineString,Polygon,shape,mapping
from shapely.ops import polygonize,unary_union
D=Path(__file__).resolve().parent;P=D/'london.osm.pbf'
R=D.parents[1]
sys.path.insert(0,str(R/'02_GIS'))
from survey import xy
keys=set('building building:part building:material building:colour building:levels building:min_level roof:shape roof:material roof:colour roof:height name name:en height min_height historic operator addr:housenumber addr:street building:use amenity leisure shop landuse natural water waterway highway service lanes one-way oneway railway bridge tunnel access surface layer type'.split())
# A conservative geographic pad outside the exact 3 km square catches intersecting polygons.
class Extract(osm.SimpleHandler):
 def __init__(self):
  super().__init__();self.rows={};self.refs={};self.areas=[]
 def way(self,w):
  if len(w.nodes)<2:return
  try:
   p=w.nodes[0].location
   if not p.valid() or not(-.16032<p.lon<-.1054 and 51.5080<p.lat<51.5414):return
   a=[xy((n.lon,n.lat))for n in w.nodes if n.location.valid()]
  except (osm.InvalidLocationError,RuntimeError):return
  if len(a)<2:return
  self.refs[w.id]=a
  if not (w.tags.get('building')or w.tags.get('building:part')or w.tags.get('highway') or w.tags.get('leisure') or w.tags.get('natural') in ('wood','water')or w.tags.get('landuse') in ('grass','recreation_ground','cemetery','forest')or w.tags.get('railway') in ('rail','platform')):return
  closed=a[0]==a[-1]
  t={k:v for k,v in w.tags if k in keys}
  self.rows[w.id]=dict(id=w.id,xy=a[:-1]if closed else a,closed=closed,**t)
 def relation(self,rel):
  if rel.tags.get('type')!='multipolygon' or not any(rel.tags.get(s)for s in('building','leisure','natural','building:part')):return
  if not any(m.type=='w' and m.ref in self.refs for m in rel.members):return
  outer=[];inner=[];ids=[]
  for mem in rel.members:
   if mem.type!='w':continue
   if mem.ref not in self.refs:
    if mem.role!='inner':return
    continue
   ids.append(mem.ref)
   (inner if mem.role=='inner' else outer).append(LineString(self.refs[mem.ref]))
  try:
   p=unary_union(list(polygonize(outer))).difference(unary_union(list(polygonize(inner)))).buffer(0)
   if p.is_empty or p.area<5:return
   t={k:v for k,v in rel.tags if k in keys}
   self.areas.append(dict(id=-rel.id,geometry=mapping(p),members=ids,**t))
  except Exception:pass
def run():
 assert P.stat().st_size==131040749
 t=time.monotonic();e=Extract()
 e.apply_file(str(P),locations=True,idx='flex_mem')
 print('local ways',len(e.rows),'relations',len(e.areas),'time',time.monotonic()-t,flush=True)
 with gzip.open(D/'london.json.gz','wt',compresslevel=6)as f:json.dump(dict(ways=list(e.rows.values()),relations=e.areas),f,separators=(',',':'),ensure_ascii=False)
 url='https://download.geofabrik.de/europe/united-kingdom/england/greater-london/greater-london-261214.osm.pbf'
 m=dict(source=url,index='https://download.geofabrik.de/europe/united-kingdom/england/greater-london/index.html',sha256=hashlib.file_digest(P.open('rb'),'sha256').hexdigest(),license='© OpenStreetMap contributors · ODbL 1.0 via Geofabrik',output='london.json.gz',ways=len(e.rows),relations=len(e.areas))
 (D/'london.source.json').write_text(json.dumps(m,indent=1,ensure_ascii=False))
if __name__=='__main__':run()
