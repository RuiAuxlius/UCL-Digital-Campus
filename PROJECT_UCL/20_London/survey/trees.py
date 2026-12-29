"""Open data Camden, council-managed trees. No personal data and no private land inventory."""
from pathlib import Path
import requests,json,hashlib
D=Path(__file__).resolve().parent
url='https://opendata.camden.gov.uk/resource/csqp-kdss.json'
params={'$limit':'26000','$select':'identifier,scientific_name,common_name,height_in_metres,spread_in_metres,crown_in_metres,diameter_in_centimetres_at_breast_height,maturity,site_name,inspection_date,tree_set_to_be_removed,longitude,latitude,spatial_accuracy,last_uploaded,easting,northing','$where':'easting between 528120 and 531120 AND northing between 180800 and 183800','$order':'identifier'}
def run():
 r=requests.get(url,params=params,timeout=36)
 if not r.ok:print(r.status_code,r.text[:558]);r.raise_for_status()
 q=r.json()
 assert 200<len(q)<26000
 print(len(q),q[0],flush=True)
 (D/'camden.source.json').write_text(json.dumps(dict(request=r.url,source='https://opendata.camden.gov.uk/d/csqp-kdss',rights='Contains public sector information licensed under the Open Government Licence v3.0. © London Borough of Camden.',sha256=hashlib.sha256(r.content).hexdigest()),indent=2))
 (D/'camden.json').write_bytes(r.content)
def process():
 from topography import local
 import numpy as np
 q=json.load(open(D/'camden.json'))
 x,y=local(*[np.asarray([float(o[s])for o in q]) for s in ('easting','northing')])
 trees=[]
 for a,b,t in zip(x,y,q):
  if not (-980<a<980 and -980<b<980):continue
  def val(k):
   try:return float(t.get(k,0))
   except:return 0.
  trees.append(dict(id=t['identifier'],xy=[round(float(a),3),round(float(b),3)],type=t.get('common_name',''),kind=t.get('scientific_name',''),street=t.get('site_name',''),height=val('height_in_metres'),spread=val('spread_in_metres'),dbh=val('diameter_in_centimetres_at_breast_height'),maturity=t.get('maturity'),removal=t.get('tree_set_to_be_removed',''),at=t.get('inspection_date','')[:10],accuracy=t.get('spatial_accuracy')))
 (D/'local_trees.json').write_text(json.dumps(trees,separators=(',',':')))
 print('inner extent',len(trees))
 for t in sorted(trees,key=lambda c:c['xy']):
  a,b=t['xy']
  if -174<a<336 and -87<b<-62 or 225<a<257 and -62<b<-32:print(*(t[k]for k in ('xy','street','type','height','spread','dbh','at')))
if __name__=='__main__':
 if not (D/'camden.json').is_file():run()
 process()
