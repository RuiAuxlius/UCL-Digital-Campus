import numpy as np
from scipy.optimize import least_squares
import math
from math import sin,cos,pi,sqrt
def points(way,h,rise):
 p=[];t=[];labels=[]
 def add(x,y,z,u,v,txt):
  p.append([x,y,z]);t.append([u,v]);labels.append(txt)
 ml=np.array([39.136,42.882,46.632,50.326,54.107])
 centers=39.43+31.83/8*np.arange(.5,4.5)
 if way==-1:
  ml=(38.465+54.694)-ml[::-1]
  centers=(38.465+54.694)-centers[::-1]
 width=np.diff(ml)-1.146
 mid=(ml[1:]+ml[:-1])*.5
 for i,xc,yc,u1,v1,u2,v2 in [(2,84,13.5,48.5,48,120.5,50.2),(3,182,26,153.8,53,206.5,54)]:
  t0=mid[i];r=width[i]/2
  add(-6.521,t0,h+rise,xc,yc,'arch crown')
  add(-6.521,t0-r,h,u1,v1,'arch l')
  add(-6.521,t0+r,h,u2,v2,'arch r')
 for j,s,x,y,up in [(1,1,78,65,35),(2,-1,102,66,0),(3,0,182.5,61,39.5)]:
  w=centers[j]
  if up:add(-11.79,w,4.098,49 if j==1 else 182,up,'crown out')
  add(-11.79,w+s*1.335,2.748,x,y,'pane')
  if j!=3:
   add(-11.79,w+s*1.335,1.99,x+(2 if j==1 else .8),82,'bar')
   add(-11.79,w+s*.815,2.748,66 if j==1 else 111.9,66,'pivot')
 add(-6.521,54.694,4.744,229,25,'meeting')
 return np.array(p),np.array(t),labels
def proj(q,p):
 x,y,z,a,b,c,f,cx,cy=q[:9]
 F=np.array((cos(a)*cos(b),sin(a)*cos(b),sin(b)))
 R=np.array((sin(a),-cos(a),0))
 U=np.cross(R,F)
 v=(p-np.array([x,y,z]))@np.stack((R*cos(c)+U*sin(c),U*cos(c)-R*sin(c),-F),1)
 return v[:,:2]*[-f,f]/v[:,2,None]+q[7:9]
def estimate(way):
 q0=np.array([3.2,43.,1.6,2.31,-.18,0.,310.,249.,166.,2.87,1.33])
 scale=np.array([4.05,3.,.22,.39,.103,.05,92.,6.,6.,.21,.15])
 weights=np.array([[4,2.5],[1.5,4],[2,4],[4,2],[2,4],[4,4],[3.5,2.5],[1.5,2],[1.6,1.8],[1.7,2],[1.6,1.8],[1.7,1.8],[1.8,2],[2,2],[3,4],[4,3.5]])
 def res(q,prt=False):
  p,t,l=points(way,*q[9:11])
  x=proj(q,p)
  if prt:
   for j in range(len(p)):print(l[j],t[j],np.round(x[j],1),round(np.linalg.norm(x[j]-t[j]),1))
  return np.r_[((x-t)/weights).flatten(),(q-q0)/scale*1.3]
 result=least_squares(res,q0,max_nfev=400)
 print('side',way,result.cost,result.x)
 res(result.x,True)
 q=result.x
 lamps=np.asarray([[c,r,4.43]for c in (-9.08,-5.02,-1.72,1.72,5.02)for r in [40.95,44.72,48.44,52.16]])
 u=proj(q,lamps)
 print('Hanging lamps',np.round(u[(u[:,0]>0)&(u[:,0]<500)&(np.abs(u[:,1])<56)]))
if __name__=='__main__':
 for w in (1,-1):estimate(w)

