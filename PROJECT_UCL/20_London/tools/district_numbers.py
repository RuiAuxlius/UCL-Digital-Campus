import json,gzip,math
from shapely import Polygon
q=json.load(gzip.open('survey/city.json.gz'))
m={i['id']for i in json.load(open('logs/Rain06_context.json'))['records']}
w={i['id']for i in json.load(open('../19_Campus/geo/ways.json')) if i.get('building')}
for k in q['buildings']:
 x,y=k['xy']
 if k['id'] in w and k['id'] not in m:continue
 if k['id']<0 and abs(x)<780 and abs(y)<650:
  print(k['id'],k['name'] or k['street'],round(x),round(y),round(k['h']),round(Polygon(k['rings'][0],k['rings'][1:]).area))
