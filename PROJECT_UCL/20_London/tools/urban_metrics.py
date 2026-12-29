import json,gzip,math,shapely
from collections import Counter
from shapely.geometry import Polygon,box
q=json.load(gzip.open('survey/city.json.gz'));stats=Counter();buckets={}
for b in q['buildings']:
 p=Polygon(*[b['rings'][0],b['rings'][1:]]);x,y=b['xy'];z=b['h'];d=max(abs(x-99)-289,abs(y-25)-180);k=0 if d<=0 else 1 if d<245 else 2 if d<660 else 3
 p=p.simplify([.19,.33,.74,1.24][k])
 pts=list(p.exterior.coords)
 E=[math.dist(a,c)for a,c in zip(pts,pts[1:])];W=[max(1,round(i/3.21))for i in E if i>2.11]
 c=buckets.setdefault(k,Counter());c.update(units=1,e=len(E),fac=len(W),windows=sum(W)*max(1,round(z/3.87)),blocks=len(b['raised']),area=round(p.area))
print(buckets)
