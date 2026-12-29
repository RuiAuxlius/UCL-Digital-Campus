"""Ground intercepts. Coordinates are observations on a 1024 px reduction
of Neilcott 007, April 2026. Z is assumed, not independently measured."""
from math import *
import json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
q=json.loads((D/'survey/portico.json').read_text())['views']['007']
x0,y0,z0=q['eye'];a,b,c=q['target'];f=q['lens']*1024./36
r=q['roll'];p=atan2(c-z0,hypot(a-x0,b-y0));w=atan2(x0-a,b-y0)
def cross(x,y,z=0):
 X=(x-512.)/f;Y=(341.5+1024.*q['sy']-y)/f
 u=X*cos(r)-Y*sin(r);k=Y*cos(r)+X*sin(r)
 d=cos(p)-sin(p)*k
 scale=(z-z0)/(sin(p)+k*cos(p))
 return [round(v,3)for v in(x0+(cos(w)*u-sin(w)*d)*scale,y0+(sin(w)*u+cos(w)*d)*scale,z)]
def project(x,y,z=0):
 u=(x-x0)*cos(w)+(y-y0)*sin(w);d=(y-y0)*cos(w)-(x-x0)*sin(w)
 k=cos(p)*(z-z0)-sin(p)*d
 scale=f/(cos(p)*d+sin(p)*(z-z0))
 return [round(v,2)for v in(512+scale*(u*cos(r)+k*sin(r)),341.5+1024*q['sy']-scale*(k*cos(r)-u*sin(r)))]
obs=[
('Catalpa',265,548,.16),('Plate post',183,628,.166),('Plate',186,517,.591),('Plate header',198,490,.657),('Post',198,395,.58),('Ring left',8,570,.185),('Ring right',489,532,.185),('Ring front',250,625,.185),('Seat left',2,421,.632),('Seat behind',342,396,.632),('Seat opening',523,548,0),('Joint 1',625,544,0),('Joint 2',710,537,0),('Back',475,361,.55),('End',455,359,.424),('Rail',446,377,.155),
('Bench',685,416,0),('Arm',687,410,0),('Arm 2',529,368,.347),('Seat 1',713,393,0),('Seat 2',751,398,0),('Seat 3',800,405,0),('Seat 4',910,414,0),('Seat 5',947,417,0),('Seat 6',992,424,0),
('Pit',695,385,0),('Tree',1002,366,.481),('Tree',1002,410,.1)]
if __name__=='__main__':
 out=[]
 for n,x,y,z in obs:
  xyz=cross(x,y,z);print(n,[x,y],xyz)
  out.append(dict(landmark=n,pixel=[x,y],xyz=xyz))
 (D/'survey/parterre.json').write_text(json.dumps(dict(source="Neilcott 007, April 2026. C/D. Monocular with assumed heights.",axes="local xy, m",points=out),indent=1))
