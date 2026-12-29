"""Visual comparison with the public p. 8 shot from row E.
Pure geometry, photographic estimates only. Never open or write a blend.
"""
from pathlib import Path
from math import sin,cos,pi
import sys,json,math
import numpy as np
from scipy.optimize import least_squares
T=Path(__file__).resolve().parent;D=T.parents[1]
sys.path.insert(0,str(D/'tools'))
import seating16 as s
P=s.at
def old(pt):
 x,y,z=pt;return (x-s.CX,y-s.CY,z)
def matrix(a,b,c):
 f=np.array([cos(a)*cos(b),sin(a)*cos(b),sin(b)])
 r=np.array([sin(a),-cos(a),0.])
 u=np.cross(r,f)
 return np.stack((r*cos(c)+u*sin(c),u*cos(c)-r*sin(c),-f),1)
def project(v,p):
 z=(np.asarray(p)-v[:3])@matrix(*v[3:6])
 return z[:,:2]*[-v[6],v[6]]/np.minimum(z[:,2:3],-.03)+v[7:9]
def points():
 G=[]
 def add(label,xyz,u,v,w=1.):G.append([label,xyz,(u,v),w])
 def door(k,xa,ya,xb,yb,xx,yy):
  y,x,z,w=s.DOORS[k];h=s.face(k,-1)
  add('head %d-a'%k,old(h.p(-w/2-.09,.143,z+2.35)),xa,ya)
  add('head %d-b'%k,old(h.p(w/2+.09,.143,z+2.35)),xb,yb)
  add('pull %d'%k,old(h.p(0,.11,z+1.14)),xx,yy)
 door(0,433,400,496,395,465,445)
 f=s.F(s.CX-5.531,75.29,.129)
 for sign,X,b,t in [(-1,678,456,708),(1,782,468,803)]:
  add('stage foot '+str(sign),old(f.p(sign*.943,.20,3.187)),X,b)
  add('stage head '+str(sign),old(f.p(sign*.943,.20,10.422)),t,135 if sign<0 else 150,.44)
 for j,(y,xx,yy) in enumerate([(-7.229,468,375),(-5.022,554,373),(-2.568,649,376),(-.997,736,392)]):
  add('slip '+str(j),(-s.side(y),y,s.U-.228),xx,yy,.53)
 for label,row,num,x,y in [('A shield','A',1,274,464),('B shield','B',1,184,427),('C shield','C',1,76,386)]:
  c=next(seq[-1] for section,letter,start,seq in s.seating() if section=='Circle'and start==1 and letter==row)
  eye=s.F(c[0],c[1],c[3]);add(label,old(eye.p(-.268,0,c[2]+.423)),x,y,1.)
 for sign,x,y in [(-1,11,108),(1,69,105)]:
  f=s.face(3,-1);v=s.DOORS[3]
  add('rear door '+str(sign),old(f.p(sign*(v[3]*.5+.09),.15,v[2]+2.35)),x,y,.29)
 return G
def explore(p):
 G=points()
 for (label,xyz,uv,w),q in zip(G,project(p,[g[1] for g in G])):
  print(label,np.round(xyz,2),np.round(uv,1),q.round().astype(int),round(np.linalg.norm(q-uv)))
 print('TOPS',s.TOPS)
 for zone,letter,start,pts in s.seating():
  if zone=='Circle'and start==1:
   print(letter,'left',np.round(old(pts[0][:3]),2),'end',np.round(old(pts[-1][:3]),2))
def refine():
 G=points();xyz=np.array([g[1]for g in G]);uv=np.array([g[2]for g in G]);weight=np.array([g[3]for g in G])
 ini=np.array([7.73,-13.672,10.517,2.35,-.325,0.,706.,534.,412.])
 sigma=[1.1,1.15,.5,.512,.273,.048,183.,66.,75.]
 def model(u):return ini+sigma*u
 def cost(u):
  pred=project(model(u),xyz)
  return np.r_[((pred-uv)*weight[:,None]/10.).ravel(),u]
 out=least_squares(cost,np.zeros_like(ini),loss='soft_l1',f_scale=1.8,ftol=1.e-10,bounds=(-2.8,2.8))
 p=model(out.x)
 print('CAM',p,'f',p[6]*36/1080)
 return p
if __name__=='__main__':explore(refine())
