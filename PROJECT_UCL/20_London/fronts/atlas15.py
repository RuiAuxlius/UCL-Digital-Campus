"""Fold the south walks and the live camera poses into a file:// proof atlas.
The comparisons are rendered geometry in the two editions at identical lenses.
"""
from pathlib import Path
from shapely.geometry import box,Polygon,LineString
import sys,hashlib,math,json
P=Path(__file__).resolve().parent;D=P.parent
def load(file):return json.loads(file.read_text())
def digest(file):
 with file.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pl(coords):return ' '.join(('%g,%g'%(round(x,2),round(-y,2)))for x,y,*_ in coords)
def town(m):
 area=box(62,-78,249,13);streets=[]
 for w in load(D.parent/'19_Campus/geo/ways.json'):
  p=w.get('xy',[])
  if not (w.get('closed') and w.get('building')and len(p)>3)or w['id']==848060317:continue
  shape=Polygon(p)
  if not area.intersects(shape):continue
  form=area.intersection(shape.buffer(0))
  for e in getattr(form,'geoms',[form]):
   if e.geom_type=='Polygon' and e.area>2:
    streets.append(pl(e.simplify(.18).exterior.coords))
 parts={}
 for k,v in m['tracks'].items():
  if v['id'] not in (2500,2501,2502,2503,2504,2511,2438,337,338):continue
  a=LineString([p[:2] for p in m['routes'][k]]).simplify(.064)
  parts[v['id']]=pl(a.coords)
 return dict(buildings=streets,walks=parts)
def station(o):
 x,y,z=o['eye'];tx,ty,tz=o['target']
 return [round(n,2)for n in (x,-y,z,math.degrees(math.atan2(tx-x,ty-y)),o['lens'])]
def data():
 m=load(D/'logs/UCL_015.json')
 meta=town(m);meta['sha']=m['sha256']
 meta['distances']={v['id']:[round(v['length'],1),v['frames']]for v in m['tracks'].values()if v['id'] in meta['walks']}
 meta['stations']={k:station(v)for k,v in m['cameras'].items()if 2400<=int(k)<=2499 and 'target'in v}
 return meta
def save(check):
 f=P/'SouthMap.js';meta=data()
 s='const BLOOMSBURY = '+json.dumps(meta,separators=(',',':'),ensure_ascii=False)+';\n'
 if check:assert f.read_text()==s
 else:f.write_text(s)
 print(len(meta['buildings']),'outlines',len(meta['stations']),'camera poses',len(meta['walks']),'walks')
if __name__=='__main__':save('--check'in sys.argv)
