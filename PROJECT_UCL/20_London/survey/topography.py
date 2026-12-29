"""Align our metre grid with the EA DTM and last-return DSM using the NTv2 grid.
Pixel centres matter. Do not treat raster heights of roofs as exact floor counts.
"""
from pathlib import Path
import json,math,sys,hashlib
import numpy as np
from PIL import Image
import pyproj,shapely
from shapely.geometry import Polygon
D=Path(__file__).resolve().parent
R=D.parents[1]
basis=json.loads((R/'02_GIS/transform.json').read_text())
old=json.loads((R/'02_GIS/national_grid.json').read_text())
proj=pyproj.Transformer.from_pipeline(f'+proj=pipeline +step +proj=unitconvert +xy_in=deg +xy_out=rad +step +inv +proj=hgridshift +grids="{D/"OSTN15.tif"}" +step +proj=tmerc +lat_0=49 +lon_0=-2 +k=0.9996012717 +x_0=400000 +y_0=-100000 +ellps=airy')
x0,y0=basis['wgs84_lon_lat'];ex,ey=basis['metres_per_degree'];a=math.radians(basis['y_bearing_from_true_north_deg']);C,S=math.cos(a),math.sin(a)
def world(x,y):
 return x0+(C*x+S*y)/ex, y0+(-S*x+C*y)/ey
def en(x,y):return proj.transform(*world(x,y))
def local(e,n):
 lon,lat=proj.transform(e,n,direction='INVERSE')
 dx,dy=(lon-x0)*ex,(lat-y0)*ey
 return C*dx-S*dy,S*dx+C*dy
def check():
 for k in ('dsm','dtm','OSTN15'):
  with (D/(k+'.tif')).open('rb')as f:
   assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads((D/(k+'.source.json')).read_text())['sha256']
def raster(key):
 with Image.open(D/(key+'.tif')) as im:
  assert im.size==(3000,3000) and im.tag_v2[34735][-1]==27700
  assert im.tag_v2[34264][:8]==(1.,0.,0.,528120.,0.,-1.,0.,183800.)
  return np.asarray(im)
DSM=raster('dsm');DTM=raster('dtm')
def sample(x,y,a=DTM):
 e,n=en(x,y);u=np.clip(np.int32(np.floor(e-528120)),0,2999);v=np.clip(np.int32(np.floor(183800-n)),0,2999)
 return a[v,u]
def sample_polygon(p,offset=1.05):
 # Inward buffer to reject clearance, gutters and edge mixing. Retain central cells of narrow houses.
 pg=shapely.transform(p,lambda a:np.column_stack(en(a[:,0],a[:,1]))).buffer(0)
 if pg.is_empty:return
 ins=pg.buffer(-offset)
 if ins.area<12:ins=pg.buffer(-min(offset,.38))
 if ins.area<7:ins=pg
 e0,n0,e1,n1=ins.bounds
 l=max(int(e0-528120),0);u=min(int(e1-528120)+1,3000)
 t=max(int(183800-n1),0);b=min(int(183800-n0)+1,3000)
 if l>=u or t>=b or (u-l)*(b-t)>260000:return
 mask=shapely.contains_xy(ins,528120.5+np.arange(l,u)[None,:],183799.5-np.arange(t,b)[:,None])
 roof=DSM[t:b,l:u][mask];ground=DTM[t:b,l:u][mask]
 valid=np.isfinite(roof)&np.isfinite(ground)&(roof>2.)&(ground>2.)&(roof-ground>1.5)
 count=int(valid.sum())
 if count<5:return
 roof=roof[valid].astype('d');ground=ground[valid].astype('d')
 relief=roof-ground
 num=lambda x:float(round(float(x),2))
 H=np.percentile(relief,[10,25,50,70,85,95,99,100]);g=num(np.median(ground))
 basis=dict(cells=count,valid_fraction=round(count/mask.sum().item(),2),ground=g,roof_above_ODN_p50=num(np.median(roof)),**{f'h{q}':num(h)for q,h in zip([10,25,50,70,85,95,99,100],H)})
 basis['usable']=bool(count>=12 and basis['valid_fraction']>.71 and H[2]>2.5 and H[2]<170)
 return basis
def analyse():
 check()
 rows=json.loads((R/'19_Campus/geo/ways.json').read_text())
 data={}
 for w in rows:
  if not (w.get('building')or w.get('building:part')) or not w.get('closed') or len(w['xy'])<3:continue
  p=Polygon(w['xy']).buffer(0)
  if p.area<8:continue
  v=sample_polygon(p)
  if v:
   data[w['id']]=dict(name=w.get('name')or w.get('addr:street',''),xy=[round(i,2) for i in p.centroid.coords[0]],**v)
 e,n=en(0.,0.);X,Y=np.meshgrid(np.arange(-900.,920.,65),np.arange(-850.,850.,63))
 X1,Y1=local(*en(X,Y));res=float(np.max(np.hypot(X1-X,Y1-Y)))
 assert res<.01,res
 road={}
 for name in ['Gower Street','Torrington Place','Gordon Street','University Street','Euston Road','Malet Street','Gower Place']:
  q=[]
  for w in rows:
   if w.get('name')!=name or not w.get('highway') or w.get('highway')in('cycleway','footway','crossing','path','pedestrian'):continue
   for i,j in zip(w['xy'],w['xy'][1:]):
    length=math.dist(i,j);u=max(1,round(length/5))
    for f in range(u):
     x,y=[a+(b-a)*f/u for a,b in zip(i,j)]
     q.append([round(x,3),round(y,3),round(float(sample(x,y)),3),round(float(sample(x,y,DSM)),3)])
  if q:road[name]=sorted(q,key=lambda a:a[1 if name in ('Torrington Place','University Street','Euston Road','Gower Place')else 0])
 (D/'levels.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
 (D/'profiles.json').write_text(json.dumps(road,indent=1))
 terrain=DTM[1500:1510,1425:1435]
 metadata=dict(frame='British National Grid EPSG:27700 / metres ODN',transform='OSTN15 via inverse OSGB36 to ETRS89 grid',origin=[e,n],legacy=old['origin_east_north_m'],valid_roundtrip=res,count=len(data),usable=sum(q['usable']for q in data.values()),buildings_with_parts=True,units='Height hNN is percentile NN of co-located DSM−DTM. NN 100 is sample maximum. Co-ordinate residual is numerical and excludes actual map error.')
 (D/'report.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=1));print(metadata)
 for k in [680050665,847530485,877709713,877709715,50059489,50059493,50059492,50059498,4960709,4960711,863409196,847530492,40269405,483804431,40253190,90261098,48161698,131667333,4960726,5090292,310882263]:
  if k in data:
   row=data[k];print(k,*[row[l]for l in ('name','xy','ground','h10','h50','h85','h95','h100')])
 print('Gower profile',road['Gower Street'][::13])
if __name__=='__main__':analyse()
