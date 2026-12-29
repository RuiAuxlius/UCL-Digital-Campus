"""Read 1 m measured grid around Bloomsbury from Defra WCS. Saves only the stated bounds."""
from pathlib import Path
import requests,json,hashlib,sys
D=Path(__file__).resolve().parent
def fetch():
 edges=[528120,180800,531120,183800]
 f='https://environment.data.gov.uk/spatialdata/'
 jobs=[('OSTN15.tif','https://cdn.proj.org/uk_os_OSTN15_NTv2_OSGBtoETRS.tif'),('dsm.tif',f+'lidar-composite-digital-surface-model-last-return-dsm-1m/wcs?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=9ba4d5ac-d596-445a-9056-dae3ddec0178__Lidar_Composite_Elevation_LZ_DSM_1m'),('dtm.tif',f+'lidar-composite-digital-terrain-model-dtm-1m/wcs?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=13787b9a-26a4-4775-8523-806d13af58fc__Lidar_Composite_Elevation_DTM_1m')]
 for name,url in jobs:
  if name!='OSTN15.tif':url+='&format=image/tiff&subset=E(%d,%d)&subset=N(%d,%d)'%(edges[0],edges[2],edges[1],edges[3])
  p=D/name
  if p.exists():continue
  try:
   r=requests.get(url,timeout=140)
   print(name,r.status_code,len(r.content),r.headers.get('Content-Type'),flush=True)
   if not r.ok or r.content[:2] not in (b'II',b'MM'):print(r.content[:400],flush=True);continue
   p.write_bytes(r.content)
   p.with_suffix('.source.json').write_text(json.dumps(dict(url=r.url,bounds=edges if name!='OSTN15.tif' else None,sha256=hashlib.sha256(r.content).hexdigest()),indent=1))
  except Exception as e:print(e,flush=True)
if __name__=='__main__':fetch()
