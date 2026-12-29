"""Check relation ownership, the live Malet Street dispatcher and local XY context."""
import json,sys
from pathlib import Path
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import campus_api as api, geo, museum as m, museum_roof as roof
rel=next(r for r in json.loads((D/'survey/relations.json').read_text())if r['id']==177044)
assert set(rel['members']+[-177044])<=m.EXCLUDE
api.begin([m])
import malet_vista as vista
vista.build(False)
api.finish()
assert not any('British Museum' in str(k[0])for k in geo.DATA)
m.build('wings')
city=D/'logs/Rain04_city_trees.json'
trees=[i['placed']for i in json.loads(city.read_text())if i.get('placed')] if city.exists() else []
old=[i['xy']for i in json.loads(vista.FILE.read_text())['trees']]
parts=[(i,Polygon(r['xy']).buffer(0)) for i,r in m.W.items() if r.get('building') and r['closed'] and len(r['xy'])>=3 and i not in m.EXCLUDE]
rep=dict(omitted=dict(api.STATS),excluded=sorted(m.EXCLUDE),roof=roof.check(*roof.network()),distances={})
for title,points in api.ROUTES.items():
    p=LineString([a[:2]for a in points])
    def closest(xy):return min((round(p.distance(Point(x)),3)for x in xy),default=None)
    near=min((round(p.distance(g),3),i)for i,g in parts if not g.is_empty)
    rep['distances'][title]=dict(building=near,trees=closest(trees),legacy_trees=closest(old))
print(rep['distances'])
(D/'tests/museum_context.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2)+'\n')
