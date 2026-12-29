"""Convert an independent OSM extract to the existing UCL cartesian grid, retaining public feature tags only."""
from pathlib import Path
import sys,json,hashlib,xml.etree.ElementTree as ET
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parents[1]/'02_GIS'))
def tags(n):return {e.get("k"):e.get("v") for e in n.findall("tag")}
def xy(pt):return (round((pt[0]+.011)*69383,3),round((pt[1]-51.5384)*111260,3))
src=D/'park.osm'
tree=ET.parse(src); nodes={int(n.get('id')):xy((float(n.get('lon')),float(n.get('lat')))) for n in tree.iter('node')}
keys=set('name name:en official_name operator amenity addr:street addr:housenumber building building:use building:levels building:min_level building:part height min_height building:material building:colour roof:shape roof:material building:architecture architect start_date historic tourism shop leisure natural highway foot surface railway water landuse barrier bridge tunnel layer area service garden:type bicycle entrance wheelchair covered indoor level sport access ref library'.split())
def get(n):return {k:v for k,v in tags(n).items() if k in keys}
ways=[];poi=[]
for w in tree.iter('way'):
 t=get(w); a=[nodes[int(n.get('ref'))] for n in w.findall('nd')]
 if not t or not a:continue
 closed=a[0]==a[-1]
 ways.append(dict(id=int(w.get('id')),xy=a[:-1] if closed else a,closed=closed,**t))
for n in tree.iter('node'):
 t=get(n)
 if t:poi.append(dict(id=int(n.get('id')),xy=nodes[int(n.get('id'))],**t))
for name,rows in [('ways',ways),('points',poi)]:
 (D/(name+'.json')).write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')))
print(len(ways),len(poi),hashlib.sha256(src.read_bytes()).hexdigest())
for w in ways:
 if any(z in str(w.get('name','')).lower() for z in ['pool street','marshgate','ucl east','university college']):
  xs,ys=zip(*w['xy']);print(w['id'],w.get('name'), w.get('building','-'), tuple(round(a,1) for a in (min(xs),min(ys),max(xs),max(ys))))
