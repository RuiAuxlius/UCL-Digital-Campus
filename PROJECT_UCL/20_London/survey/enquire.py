import requests,sys,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
f='https://environment.data.gov.uk/spatialdata/'
def ask(v):
 k,url=v
 try:
  r=requests.get(url,timeout=55)
  print(k,r.status_code,len(r.content),r.text[:155],flush=True)
  if r.ok:(P/k).write_bytes(r.content)
 except Exception as e:print(str(e),flush=True)
q=[('dsm_info.xml',f+'lidar-composite-digital-surface-model-last-return-dsm-1m/wcs?request=DescribeCoverage&service=WCS&version=2.0.1&coverageId=9ba4d5ac-d596-445a-9056-dae3ddec0178__Lidar_Composite_Elevation_LZ_DSM_1m'),('dtm.xml',f+'lidar-composite-digital-terrain-model-dtm-1m/wcs?request=GetCapabilities&service=WCS&version=2.0.1')]
for k in ('DTM','Last_Return_DSM'):
 q.append((k+'.json',f+'survey-index-files/ogc/features/v1/collections/LIDAR_Composite_1m_'+k+'_2022_extents/items?bbox=-0.1436,51.514,-0.1112,51.537&f=application%2Fgeo%2Bjson'))
with ThreadPoolExecutor(3) as pool:list(pool.map(ask,q))
