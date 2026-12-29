"""Optional grid check: .venv/bin/python PROJECT_UCL/02_GIS/national_grid.py
Uses local PROJ data, with network retrieval disabled.
"""
from survey import local, geographic, read_snapshot, ORIGIN, ROOT, output
from pyproj import Transformer, network, Geod
import math
network.set_network_enabled(False)
convert=Transformer.from_crs('EPSG:4326','EPSG:27700',always_xy=True)
gx,gy=convert.transform(*ORIGIN)
op=convert.get_last_used_operation()
bng={'source':'WGS 84 (lon/lat) to British National Grid','EPSG':27700,'origin_east_north_m':[gx,gy],
     'operation':op.description,'operation_accuracy_m':op.accuracy,
     'note':'Coordinates estimated from map positions. No surveyed control point, site elevation, or guaranteed centimetre accuracy.'}
for axis,pt in (('X',(1,0)),('Y',(0,1))):
 x,y=convert.transform(*geographic(*pt))
 bng['basis_'+axis+'_east_north']=[x-gx,y-gy]
root,nodes=read_snapshot()
geo=Geod(ellps='WGS84')
err=[]
for lon,lat in nodes.values():
 x,y=local(lon,lat)
 if max(abs(x),abs(y))>120:continue
 bearing,_,dist=geo.inv(*ORIGIN,lon,lat)
 a=math.radians(bearing-55.7)
 err.append(math.hypot(x-dist*math.sin(a),y-dist*math.cos(a)))
bng['numerical_test']={'region':'|x|, |y| <= 120 m','nodes':len(err),'max_residual_m':max(err),'rms_residual_m':(sum(x*x for x in err)/len(err))**.5,
                       'meaning':'Linearized grid compared to WGS84 geodesic distance and azimuth. This tests the transformation, not the accuracy of the input map.'}
output('national_grid.json',bng)
print(bng)
