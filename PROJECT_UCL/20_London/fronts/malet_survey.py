"""Resolve the Block U address independently of the old 011 collection labels.
Trace coordinates are in a crop of the 1931 site plan as redrawn in SoL 19,
fig.143. Corner selection, scan scale and plan age limit the result to a match
at building level. The footprint to model is the current OSM polygon.
"""
from pathlib import Path
import sys,math,hashlib,json
import numpy as np
from shapely.geometry import Polygon,Point
F=Path(__file__).resolve().parent;D=F.parent
sys.path.insert(0,str(D/'survey'))
import topography as dem
P=D.parent/'02_GIS/campus_context.json'
TRACE=np.array([[106.,201.],[108.,352.],[163.,352.],[163.,329.],[151.,329.],[151.,309.],[151.,201.]])
METRE=60/(671.-381.)
def investigate():
 blob=json.loads(P.read_text())
 fm={p['id']:p for p in blob['polygons']}
 footprints=[np.asarray(fm[i]['xy']) for i in range(591527747,591527750)]
 origin=footprints[0][0]
 along=footprints[-1][3]-origin;along/=np.linalg.norm(along)
 normal=np.array([-along[1],along[0]])
 mat=np.column_stack([along,normal])
 # One corner control on the south side. Give the line a bearing from
 # the modern street. Reproject a third independent corner for checking.
 def rel(pts):
    # Raster coordinates x east, y south. Turn such that the lane is vertical.
    delta=pts-[109.,444.]
    return np.column_stack([delta[:,1]+.012*delta[:,0],delta[:,0]-.012*delta[:,1]])*METRE
 def convert(pts):return np.array([47.798,0.])+rel(pts)
 prev=Polygon(convert(TRACE)).buffer(0)
 geodetic=dem.local(529706.,182102.)
 rows=[]
 for j,v in enumerate(footprints):
    view=(v-origin)@mat
    poly=Polygon(view);hit=prev.intersection(poly)
    sampled=dem.sample_polygon(Polygon(v))
    rows.append(dict(way=591527747+j,xy=v.tolist(),facade=view.round(4).tolist(),
      plan_m2=round(poly.area,3),intersection_m2=round(hit.area,3),
      overlap_iou=round(hit.area/prev.union(poly).area,4),
      inside_HE1379008=Polygon(v).contains(Point(*geodetic)),EA=sampled))
 assert rows[0]['overlap_iou']>.78 and max(v['overlap_iou']for v in rows[1:])<.109
 assert sum(v['inside_HE1379008']for v in rows)==1 and rows[2]['inside_HE1379008']
 data=dict(plan=dict(url='https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=231',figure=143,
       source_render=[1903,2565],crop=[626,781,784,565],width_px=718,trace_px=TRACE.tolist(),
       anchor=[109,444],metres_per_px=METRE,rotated_to_lane=convert(TRACE).round(4).tolist()),
       NGR=dict(source='https://historicengland.org.uk/listing/the-list/list-entry/1379008',ref='TQ 29706 82102',xy=geodetic),
       source=dict(osm=blob['metadata']['snapshot_sha256'],dtm=json.loads((D/'survey/dtm.source.json').read_text())['sha256'],
                   dsm=json.loads((D/'survey/dsm.source.json').read_text())['sha256']),witness=rows)
 return data
if __name__=='__main__':
 data=investigate();f=F/'Malet reference.json'
 raw=json.dumps(data,indent=1,ensure_ascii=False)+'\n'
 for r in data['witness']:print(r['way'],r['overlap_iou'],r['inside_HE1379008'],[r['EA'][k]for k in ('h10','h50','h95')])
 if '--check'in sys.argv:assert raw==f.read_text()
 else:f.write_text(raw)
