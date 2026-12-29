"""Move mark 071 out of a façade return to the opposite side of the Gower footway."""
from pathlib import Path
import sys,json,math,hashlib,numpy as np
D=Path(__file__).resolve().parents[1];R=D.parent
sys.path[:0]=[str(D/'architecture'),str(D),str(R/'19_Campus'),str(R/'04_Scripts')]
import streets
r=D/'data/cast/marks.json';data=json.loads(r.read_text())
old=data['actors'][71]['stand']
assert abs(old[0]+87.9026)<.001 and data['actors'][71]['role']=='161009'
key='Rain19';p=np.load(D/'logs'/f'{key}_flow_street.npz')
X,Y,_,_,z,t=p['m'];ij=np.stack(np.where(p['occ']),axis=-1)
new=[-87.9026,-79.265,.007,-2.28013]
x,y=new[:2]
clear=float(np.linalg.norm(ij/t+[Y,X]-[y,x],axis=-1).min())
f=np.load(D/'logs'/f'{key}_motion.npz')
motion=min(float(np.linalg.norm(f[k][:,:2]-[x,y],axis=-1).min())for k in f.files if k!='p71')
kerb=streets.centre(x)-5.30-y
print('Obstacle cell, nearest trajectory XY, kerb',clear,motion,kerb)
assert min(clear,motion)>.748 and kerb>.288
if '--apply'in sys.argv and old!=new:
 assert old==[-87.9026,-81.9469,.00634,-2.28013]
 data['adjustments']=data.get('adjustments',[])+[dict(study=key,id=71,previous=old,revision=new,closest_trajectory=motion,footway_edge=kerb,reason='New louvre screen, EGA')]
 data['actors'][71]['stand']=new
 temp=r.with_suffix('.stage');temp.write_text(json.dumps(data,ensure_ascii=False,indent=1));temp.replace(r)

