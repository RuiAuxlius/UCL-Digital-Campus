"""Unit test the modular forecourt, before Cycles."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'04_Scripts'),str(D.parent/'19_Campus'),str(D)]
import axis as ax,geo as g,medallion as med,campus_api as api
import shapely as sh
import numpy as np
from PIL import Image
from collections import Counter
import json
def test():
 api.begin([med,ax])
 import ground
 ground.mesh=g.mesh
 ground.paving()
 api.finish()
 assert all(med.__dict__[k]==ax.__dict__[k]for k in ('X','Y','R'))
 med.build()
 ax.build()
 print('Restored at boundary',len(ax.REMNANTS))
 assert len(ax.REMNANTS)>90
 print('Vertices',sum(len(v[0])//3 for k,v in g.DATA.items()if k[1].startswith(ax.P)))
 p=[sh.Polygon(a) for k,m,a,z in ax.AREAS]
 fails=~sh.is_valid(p);areas=sh.area(p)
 print('Invalid',int(fails.sum()),'Minimum area',min(areas))
 for i in np.flatnonzero(fails)[:4]:print('Shape',ax.AREAS[i])
 tr=sh.STRtree(p)
 i,j=tr.query(p,predicate='intersects')
 pairs=np.stack([i,j],axis=1);pairs=pairs[i<j]
 conflicts=[]
 for a,b in pairs:
  if not fails[a] and not fails[b] and p[a].intersection(p[b]).area>1.e-6:conflicts.append((a,b))
 print('Overlap',len(conflicts),conflicts[:10])
 disk=sh.Point(ax.X,ax.Y).buffer(ax.R*1.008,quad_segs=80)
 hits=tr.query(disk,predicate='intersects')
 print('Crossing the stone',len(hits))
 rows={k:dict(stones=c,m2=round(sum(u.area for a,u in zip(ax.AREAS,p)if a[0]==k),5))for k,c in Counter(a[0]for a in ax.AREAS).items()}
 print('Groups',rows)
 (D/'logs/axis_verify.json').write_text(json.dumps(dict(library='20_London/architecture/axis.py',bounds_m=[-ax.BOUND,ax.LO,ax.BOUND,ax.HI],groups=rows,
  count=len(p),centre=[ax.X,ax.Y],outer_radius=ax.R,invalid=int(fails.sum()),overlap=len(conflicts),crossing=len(hits)),indent=1))
 for file in [D.parent/'08_Textures/old_sandstone_02_Diffuse.jpg',D/'textures/concrete_floor_worn_02_Diffuse.jpg']:
  surf=np.array(Image.open(file).convert('RGB'))[::20,::20].astype('f')/255.
  print(file.stem,np.percentile((surf**2.2).mean(2),[1,10,50,90,99]).round(4))
 assert not (conflicts or len(hits) or fails.any())
if __name__=='__main__':test()
