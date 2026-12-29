import json
from collections import Counter
O=json.load(open('../19_Campus/geo/ways.json'));W={row['id']:row for row in O};p=json.load(open('../19_Campus/geo/points.json'))
for w in p:
 x,y=w['xy']
 if not(-242<x<-116 and -211<y<113):continue
 if w.get('highway')in ('traffic_signals','bus_stop') or w.get('railway')in('subway_entrance','station') or w.get('amenity')in('post_box', 'bench','bicycle_parking','waste_basket'):
  print(w['xy'],w.get('name','-'),w.get('highway',w.get('railway',w.get('amenity',''))),w.get('ref',''))
print('services')
for w in O:
 if w.get('name')=='Euston Road'and w.get('highway')and w.get('highway')not in ('trunk','trunk_link')and any(-240<x<-133 and -193<y<62 for x,y in w['xy']):print(w['id'],w['highway'],w['xy'][:2])
