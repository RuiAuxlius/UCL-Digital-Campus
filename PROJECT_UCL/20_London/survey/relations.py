"""Recover compound OSM footprints, with their real holes and without orphaned rings."""
from pathlib import Path
from xml.etree import ElementTree as ET
import sys,json
from shapely.geometry import LineString,Polygon,mapping
from shapely.ops import polygonize,unary_union
import topography as topo
D=Path(__file__).absolute().parent;R=D.parents[1]
sys.path.insert(0,str(R/'02_GIS'))
from survey import xy,tags
def process():
 root=ET.parse(R/'19_Campus/geo/bloomsbury.osm')
 refs={int(n.get('id')):xy((float(n.get('lon')),float(n.get('lat'))))for n in root.iter('node')}
 lines={int(w.get('id')):[refs[int(p.get('ref'))]for p in w.findall('nd')]for w in root.iter('way')}
 out=[]
 for rel in root.iter('relation'):
  t=tags(rel)
  if not t.get('building') or t.get('type')!='multipolygon':continue
  outer=[];inner=[];missing=False;ids=[]
  for mem in rel.findall('member'):
   if mem.get('type')!='way':continue
   id=int(mem.get('ref'));ids.append(id)
   if id not in lines:missing=True;break
   (inner if mem.get('role')=='inner' else outer).append(LineString(lines[id]))
  if missing:continue
  p=unary_union(list(polygonize(outer))).difference(unary_union(list(polygonize(inner)))).buffer(0)
  if p.is_empty:continue
  rec=topo.sample_polygon(p)
  if rec:
   print(rel.get('id'),t.get('name','-')[:29],round(p.area),[int(x)for x in p.bounds],*[rec.get(k) for k in ('h25','h50','h95')])
   out.append(dict(id=int(rel.get('id')),members=ids,name=t.get('name',''),kind=t['building'],levels=t.get('building:levels'),geometry=mapping(p),height=rec))
 (D/'relations.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':process()
