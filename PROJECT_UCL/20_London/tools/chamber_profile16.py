"""Public audience-room dimensions, not a copy of the plan.
The two sheets share the setting-out of the forestage study. Work in the
published PDF coordinates, not screenshot pixels. No personal data.
"""
from pathlib import Path
import json,hashlib,math,argparse
import numpy as np
D=Path(__file__).resolve().parents[1]
PIT=json.loads((D/'research/pit_fit.json').read_text())
OUT=D/'fronts/theatre16_arc.json'
X=round(.5*(PIT['vertices_pdf_points']['x_left']+PIT['vertices_pdf_points']['x_right']),3)
Y=PIT['vertices_pdf_points']['y_back']
K=.1*25.4/72
import math,struct
import pypdfium2 as pf
import pypdfium2.raw as r,ctypes as ct
def allpaths(n):
 for o in p[n-1].get_objects(filter=[r.FPDF_PAGEOBJ_PATH]):
  a,b,c,d,x,y=o.get_matrix().get()
  k=r.FPDFPath_CountSegments(o)
  v=[]
  for i in range(k):
   h=r.FPDFPath_GetPathSegment(o,i)
   X,Y=ct.c_float(),ct.c_float()
   if not r.FPDFPathSegment_GetPoint(h,ct.byref(X),ct.byref(Y)):continue
   u,vv=X.value,Y.value
   v.append((round(b*u+d*vv+y,4),round(a*u+c*vv+x,4),r.FPDFPathSegment_GetType(h)))
  if not v:continue
  if not all(849<h<1514 and 318<i<931 for h,i,j in v):continue
  yield v
def group(n):
 pts=[v[i][:2]+v[i+1][:2]for v in allpaths(n) for i in range(len(v)-1)]
 return (np.array(pts).reshape(-1,2,2)-[X,Y])*K
def lineTable(n):
 g=group(n)
 mid=g.mean(1);d=g[:,1,:]-g[:,0,:];size=np.linalg.norm(d,axis=1)
 return g,mid,d,size
from collections import defaultdict
def chains(n):
 g,m,d,w=lineTable(n)
 edges=defaultdict(set)
 for a,b in g.round(5):
  a,b=tuple(a),tuple(b)
  if a==b:continue
  edges[a].add(b);edges[b].add(a)
 out=[]
 for start in list(edges):
  if len(edges[start])==2:continue
  for end in list(edges[start]):
   seq=[start,end];ref=start;cur=end
   while len(edges[cur])==2:
    nxt,=edges[cur]-{ref};seq.append(nxt);cur,ref=nxt,cur
   if seq[-1][0]>seq[0][0]:out.append(np.array(seq))
 return out
def fits(p):
 q,b=np.linalg.lstsq(np.c_[p[:,1]*2,p[:,1]*0+1],np.square(p).sum(1),rcond=None)[0]
 r=(b+q*q)**.5
 d=np.linalg.norm(p-[0,q],axis=1)-r
 return q-r,r,np.mean(d*d)**.5

def extract():
 paths=chains(5)
 central,=[v for v in paths if len(v)==13 and abs(v[0,0]+1.714)<.004 and abs(v[6,1]+11.905)<.004]
 right,=[v for v in paths if len(v)==28 and abs(v[0,0]-1.706)<.004 and abs(v[-1,0]-6.54)<.005]
 # Exclude the two returns into the thickness of the rail.
 q=np.vstack((central[6:],right[2:-1]))
 q[0,0]=0.
 assert np.all(np.diff(q[:,0])>0)
 err=float(np.linalg.norm(central[-1]-right[0]))
 assert err<.012
 length=np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
 return dict(half_m=q.round(5).tolist(),length=round(float(length)*2,5),joint_gap_mm=round(err*1e3,3),
  span=round(float(q[-1,0])*2,5),sag=round(float(q[-1,1]-q[0,1]),5),width_samples=len(q))
def rises(n,origins,radii,a,b):
 g,m,d,w=lineTable(n)
 x,y=m.T;u,v=d.T
 res=[]
 for seed,r0 in zip(origins,radii):
  y0=seed;r=r0
  for rad in [.088,.052,.026,.015,.012]:
   t=(y-y0-r)
   dist=abs(np.hypot(x,t)-r)
   axis=abs((x*u+v*t)/np.maximum(.0001,w*r))
   fit=(w>.116)&(w<.978)&(abs(x)>a)&(abs(x)<b)&(axis<.038)&(dist<rad)
   points=np.unique(np.concatenate(g[fit],axis=0).round(5),axis=0)
   assert len(points)>7,(n,seed,len(points))
   y0,r,e=fits(points)
  res.append(dict(station=round(float(y0),4),radius=round(float(r),4),count=len(points),rms_mm=round(float(e*1000),3),
    range=round(float(np.max(np.abs(points[:,0]))),4)))
 return res
def build():
 st=rises(3,[-6.67,-7.69,-8.7,-9.73,-10.74,-11.74,-12.76,-13.784,-14.809,-15.826,-16.844],[23.55+i*1.016 for i in range(11)],.72,7.93)
 gallery=rises(5,[-12.949,-13.787,-14.61,-15.45],[8.514,9.3,10.06,11.041],1.22,6.71)
 return dict(sheet=PIT['sheet'].split('#')[0],sha=PIT['source_sha'],pages=[3,5],
   date=PIT['date'],scale=PIT['scale'],units='m',reference='Same plan origin as pit_fit at the stage edge. Towards the proscenium is positive.',
   basis=[X,Y],facade=extract(),stalls=st,circle=gallery,
   levels_mm=dict(base=27474,stalls=[27684,28134,29014,29464],circle=[31884,34139]),
   level_source='Spot heights transcribed from the published audience plans. Elevation between annotations is interpolated.',
   caveat='Based on the licensing drawings. The theatre may have changed. Not an as-built survey.')
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('source',type=Path)
 parser.add_argument('--check',action='store_true')
 opt=parser.parse_args()
 assert hashlib.sha256(opt.source.read_bytes()).hexdigest()==PIT['source_sha']
 p=pf.PdfDocument(str(opt.source))
 assert all(p[i].get_rotation()==90 and p[i].get_size()==(2384.,1684.)for i in (2,4))
 row=build()
 for k in ('stalls','circle'):
  for v in row[k]:print(k,v)
 print(row['facade']['sag'],row['facade']['length'])
 raw=json.dumps(row,ensure_ascii=False,indent=1)+'\n'
 if opt.check:assert OUT.read_text()==raw
 else:OUT.write_text(raw)
