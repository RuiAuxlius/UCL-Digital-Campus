"""Validate the lecture-theatre recess against 008/010 and neighbouring study buildings.
Run from a clean Python process without importing Blender.
"""
from pathlib import Path
import sys,json
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import geo as g,campus_api as api,learn,ioe_arch as io,bloomsbury as town,bartlett,endsleigh
from learn_arch import PIT
api.begin([io,bartlett,endsleigh,learn])
g.group('01 Site / Datum')
g.box('London ground',(0,0,-.47),(680,610,.5),'aggregate')
api.finish()
g.group('Bloomsbury check')
town.box('Paved city',((238-145)*.5,193,-.287),(383,184,.311),'farGrey')
pits={n:box(x,y,X,Y)for n,(x,y,_,X,Y,_) in enumerate(q[1]for q in api.VOIDS if q[0]=='01 Site / Datum')}
need=box(*PIT)
report={'cuts':{},'walks':{}}
for k,(v,t,idx,name) in g.DATA.items():
    top=[]
    for lo,hi in zip(idx,[*idx[1:],len(t)]):
        vs=[v[n*3:n*3+3]for n in t[lo:hi]]
        if max(p[2]for p in vs)-min(p[2]for p in vs)>.0001:continue
        top.append(Polygon([tuple(p[:2])for p in vs]).buffer(0))
    shape=unary_union(top)
    left=shape.intersection(need).area
    check={i:round(q.intersection(shape).area,5)for i,q in pits.items()}
    assert left<.001,(name,left)
    assert all(a<.003 for a in check.values()),check
    report['cuts'][name]=check
g.DATA.clear()
io.build();learn.build()
src=json.load(open(D.parent/'19_Campus/geo/ways.json'))
buildings=[(q['id'],Polygon(q['xy']).buffer(0))for q in src if q['id'] not in io.EXCLUDE and q.get('building') and q['closed'] and len(q['xy'])>=3 and 20<q['xy'][0][0]<500 and 75<q['xy'][0][1]<303]
for title,track in api.ROUTES.items():
    route=LineString([pt[:2]for pt in track])
    report['walks'][title]={'nearby':sorted((round(poly.distance(route),3),k)for k,poly in buildings if not poly.is_empty)[:2]}
    if report['walks'][title]['nearby'][0][0]<.5:print(title,report['walks'][title])
print(report['cuts'],len(report['walks']),'routes')
(D/'tests/learn_context.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
