import json,numpy as np,gzip
from topography import local,D
data=json.load(open(D/'camden.json'))
xy=local(*[np.asarray([float(o[s])for o in data]) for s in ('easting','northing')])
rows=[]
for x,y,o in zip(*xy,data):
 if abs(x)<=889 and abs(y)<=884 or o.get('tree_set_to_be_removed')=='Yes':continue
 h=float(o.get('height_in_metres',0) or 0)
 if h>1.51:rows.append([round(float(x),2),round(float(y),2),h,float(o.get('spread_in_metres',0)or 0)])
(D/'outer_trees.gz').write_bytes(gzip.compress(json.dumps(rows,separators=(',',':')).encode(),mtime=0))
print(len(rows))
