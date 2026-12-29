from pathlib import Path
import sys,json
import shapely.geometry as s
D=Path(__file__).absolute().parents[1]
W={w['id']:w for w in json.load(open(D/'../19_Campus/geo/ways.json'))}; L=json.load(open(D/'survey/levels.json'))
def show(w,full=False):
 if len(w['xy'])<3:return
 p=s.Polygon(w['xy']);a=L.get(str(w['id']),{})
 print(w['id'],w.get('name','-'),w.get('building','+')[:6],w.get('building:levels','-'),[round(c,1) for c in p.bounds],*(a.get(k,0) for k in ('h25','h70','h95')))
 if full:print(w['xy'])
if __name__=='__main__':
 if sys.argv[1]=='id':
  for i in sys.argv[2:]:show(W[int(i)],True)
 elif sys.argv[1]=='name':
  for w in W.values():
   if any(t.lower() in w.get('name','').lower() for t in sys.argv[2:])and w['closed']:show(w)
 else:
  R=s.box(*[float(v) for v in sys.argv[1:5]]);A=10 if len(sys.argv)<6 else float(sys.argv[5])
  for w in W.values():
   if not w.get('building')and not w.get('building:part') or len(w['xy'])<3:continue
   p=s.Polygon(w['xy']); 
   if p.intersects(R) and p.area>A:show(w)
