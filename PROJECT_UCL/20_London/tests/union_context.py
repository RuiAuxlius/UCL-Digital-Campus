"""Pure-Python 008 and OSM overlap check. No Blender configuration, image or city output."""
import json,sys,math
from pathlib import Path
from shapely.geometry import Point,Polygon,LineString
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import campus_api as api, geo, unionlife as u
api.begin([u])
import central
central.kathleen()
api.finish()
assert not any(k[1]=='10 Central Campus / Lewis Building'for k in geo.DATA)
u.gordon_views()
u.lewis_views()
city=D/'logs/Rain04_city_trees.json'
trees=[i['placed']for i in json.loads(city.read_text())if i.get('placed')] if city.exists() else []
data=json.loads(u.Data.read_text())
ids=u.EXCLUDE|{40205767}
parts=[(r['id'],Polygon(r['xy']).buffer(0)) for r in data if r.get('building') and r['closed'] and len(r['xy'])>=3 and r['id']not in ids and -155<r['xy'][0][0]<-27 and -160.<r['xy'][0][1]<161]
rep=dict(omitted=dict(api.STATS),excluded=sorted(u.EXCLUDE),distances={})
for title,points in api.ROUTES.items():
    p=LineString([a[:2]for a in points])
    def closest(xy):return min((round(p.distance(Point(x)),3)for x in xy),default=None)
    near=min((round(p.distance(g),3),i)for i,g in parts if not g.is_empty)
    rep['distances'][title]=dict(building=near,tree_xy=closest(trees))
print(rep['distances'])
(D/'tests/union_context.json').write_text(json.dumps(rep,ensure_ascii=False,indent=2)+'\n')
