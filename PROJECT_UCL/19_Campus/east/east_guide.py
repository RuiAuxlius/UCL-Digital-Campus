"""Write a portable, disconnected gallery and link the 3D track to the site plan."""
from pathlib import Path
import json,html
from PIL import Image
from shapely.geometry import box,Polygon,LineString
D=Path(__file__).resolve().parent
d=json.loads((D.parent/'logs/UCL_East_001.json').read_text())
extent=box(-181,-174,165,100)
paths={k:[] for k in ['ground','park','river','road','walk','structures','bridge','campus']}
def rings(p):
    if p.is_empty:return []
    if p.geom_type in ('Polygon','LineString'):return [p]
    return sum([rings(k) for k in getattr(p,'geoms',[])],[])
def svgpath(a):
    return 'M'+' '.join('%g,%g'%(round(x,1),round(-y,1)) for x,y,*_ in a)
for w in json.loads((D/'ways.json').read_text()):
    a=w['xy'];k=w['id'];high=w.get('highway')
    if len(a)<2:continue
    if w.get('natural')=='water' and len(a)>2:key='river'
    elif k in (964277508,964277509):key='campus'
    elif k in (646441277,757878340):key='bridge'
    elif w.get('building'):key='structures'
    elif w.get('landuse')=='grass' or w.get('natural') in ('scrub','wood') or w.get('leisure') in ('garden','park'):key='park'
    elif high in ('unclassified','tertiary','primary','secondary','residential','service'):key='road'
    elif high in ('footway','cycleway','pedestrian') and w.get('area')!='yes':key='walk'
    else:continue
    line=key in ('road','walk')
    if not line and (not w['closed'] or len(a)<3):continue
    p=LineString(a) if line else Polygon(a).buffer(0)
    if not p.intersects(extent):continue
    for q in rings(extent.intersection(p)):
        if q.geom_type=='LineString':paths[key].append(svgpath(q.coords))
        else:paths[key].append(svgpath(q.exterior.coords)+'Z')
data=dict(paths={k:''.join(v) for k,v in paths.items()},route=svgpath(list(d['routes'].values())[0]),photos=[])
(D/'thumbs').mkdir(exist_ok=True)
for k in [40,51,3,50,43,52,2,5,6,7,8,41,42,44,45,46,47,4,53,54,55,56,57,58,59]:
    f='Inside_%02d.jpg'%k
    with Image.open(D/'images'/f) as im:
        assert im.size==(3840,2160)
        im.thumbnail((846,476));im.save(D/'thumbs'/f,quality=92,subsampling=0)
    c=d['cameras'][str(k)]
    data['photos'].append(dict(id=k,url=f,name=c['name'],position=c['eye'],target=c['target'],group=1 if k in range(40,48) else 2 if k>=50 else 0))
(D/'East.html').write_text((D/'east_guide.html.in').read_text().replace('/*scene*/',json.dumps(data,ensure_ascii=False,separators=(',',':'))))
