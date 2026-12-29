"""Optional source preparation. Compact Stratford OSM backdrop from the
public Greater London extract already described in survey/london.source.json.
No relation assembly, interior information, or private attributes.
"""
import osmium as osm, gzip, json,hashlib,math
from pathlib import Path
from shapely.geometry import Polygon,LineString,box
D=Path(__file__).resolve().parent
BASE=D.parent/'survey'
SRC=BASE/'london.osm.pbf'
known=json.loads((BASE/'london.source.json').read_text())
assert hashlib.file_digest(SRC.open('rb'),'sha256').hexdigest()==known['sha256']
def xy(x,y):return [round((x+.011)*69383,2),round((y-51.5384)*111260,2)]
def number(key,default):
    try:return float(str(key).split()[0])
    except (TypeError,ValueError,IndexError):return default
near=box(-565,-495,536,562)
local=box(-310,-340,317,306)
class Stratford(osm.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.points={};self.data={}
    def node(self,n):
        if abs(n.location.lon+.011)<.0303 and abs(n.location.lat-51.5384)<.0189:
            self.points[n.id]=xy(n.location.lon,n.location.lat)
    def way(self,w):
        if len(w.nodes)<2 or w.nodes[0].ref not in self.points:return
        t={k:v for k,v in w.tags}
        if t.get('tunnel')=='yes':return
        category=None
        if t.get('building')not in(None,'roof','canopy','no','construction'):category='house'
        elif t.get('highway')in('motorway','primary','secondary','trunk','trunk_link','tertiary','primary_link'):category='street'
        elif t.get('railway')=='rail':category='rail'
        elif t.get('natural')in('wood','scrub') or t.get('landuse')in('grass','meadow','forest','park','orchard') or t.get('leisure')in('garden','park','recreation_ground','pitch'):category='green'
        if not category:return
        try:pts=[self.points[n.ref]for n in w.nodes]
        except KeyError:return
        h=0
        if category in ('house','green'):
            if len(pts)<4 or pts[0]!=pts[-1]:return
            p=Polygon(pts)
            if p.area<(82 if category=='house'else 184)or not p.is_valid:return
            if category=='house':
                if p.intersects(near):return
                if p.distance(local)>1020 and p.area<330:return
                floor=2 if p.area<200 else 5 if t.get('building')in('apartments','office')else 3
                lv=number(t.get('building:levels'),floor)
                h=round(min(167,max(2.6,number(t.get('height'),lv*3.25))),2)
            elif p.intersects(local):return
            pts=list(p.simplify(1.39).exterior.coords)[:-1]
        else:
            p=LineString(pts)
            if p.distance(local)>740 or local.contains(p):return
            pts=list(p.simplify(1.5).coords)
            h=round(number(t.get('lanes'),2)*3.21,2)
        self.data[w.id]=(category,h,pts)
if __name__=='__main__':
    q=Stratford();q.apply_file(str(SRC));print('Stratford',len(q.points),len(q.data),flush=True)
    with gzip.open(D/'assets/stratford.json.gz','wt')as f:json.dump(dict(credits=known,ways=q.data),f,separators=(',',':'))
