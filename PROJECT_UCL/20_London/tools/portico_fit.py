"""Multi-view relative fit with a fixed column module and bounded lens priors.
This is an image consistency check and relative scale exercise, not site survey data.
"""
from pathlib import Path
import photometry as ph,json,sys,math
from math import sin,cos,pi
from scipy.optimize import least_squares
import numpy as np
D=Path(__file__).resolve().parents[1]
ph.collect=True;ph.front();ph.oblique();ph.sign()
# Fourth view. Pixel coordinates in a 1,350 x 1,012 reduction of 4032 x 3024.
q=[]
for j,(x,y,b,yy) in enumerate([(374,349,358,629),(451,348,440,629),(530,347,523,629),(606,346,605,625),(685,345,686,623),(763,345,769,623),(844,344,853,624),(925,343,940,623),(1010,340,1026,623),(1094,338,1113,623)]):
 q.extend([[(j-4.5)*2.54,0,14.595,x,y,.677,'Abacus %d'%j],[(j-4.5)*2.54,0,5.445,b,yy,.653,'Base %d'%j]])
q+=[[0,-1.026,19.44,724.,191.,.81,'Apex'],[0,15.5,31.08,726.,88.,.61,'Cone'],
 [-6.54,-8.69,5.19,438.,612.,.71,'Globe'],[6.54,-8.69,5.19,1018.,610.,.71,'Globe'],
 [-3.758,-10.62,1.294,550.,790.,1.,'U top'],[-3.2,-10.62,.064,578.,850.,1.,'U foot'],
 [.335,-10.62,.064,748.,851.,.84,'Crest'],[3.602,-10.62,.68,906.,821.,1.,'Last zero'],
 [-2.073,-9.183,2.686,654.,729.,.81,'Memorial'],[2.073,-9.183,2.686,796.,729.,.81,'Memorial'],
 [-5.75,-8.12,4.64,457.,640.,.66,'Rail'],[5.75,-8.12,4.64,997.,640.,.66,'Rail']]
ph.cases['April']=([1,-33.,1.62,.051,29.,.0],q,([-7,-52,1.12,-.55,18,-.145],[7,-19,2.6,.55,42,.245]))
# The wide end of a zoom can have visible distortion. Allow for moderate cropping.
def project(v,x,y,z,name):
 x0,y0,z0,yaw,lens,sy,pitch,roll=v
 W,H=(1350,1012) if name=='April'else(1024,683)
 u=(x-x0)*cos(yaw)+(y-y0)*sin(yaw);d=(y-y0)*cos(yaw)-(x-x0)*sin(yaw)
 q=cos(pitch)*(z-z0)-sin(pitch)*d
 dep=cos(pitch)*d+sin(pitch)*(z-z0)
 f=W*lens/36/max(.2,dep)
 return (W*.5+f*(u*cos(roll)+q*sin(roll)),H*.5+W*sy-f*(q*cos(roll)-u*sin(roll)))
def adjust(p,coords):
 x,y,z=coords
 width,height,dy,mw,lamp,lampy,returnx,booty,cap=p
 if abs(y+10.62)<.002:x*=width;z*=height;y=dy
 if abs(y+9.183)<.002:x*=mw
 if abs(y+8.69)<.002 and abs(x)>5:x=math.copysign(lamp,x);y=lampy
 if abs(y+10.084)<.002:x+=math.copysign(returnx,x);y=booty
 if z>19.23 and z<19.6:z+=cap
 return x,y,z
pars=[1,1,-10.62,1,6.54,-8.69,.0,-10.084,0]
lower=[.782,.77,-13.34,.715,5.91,-9.77,-.74,-11.37,-.31]
upper=[1.15,1.198,-10.484,1.134,7.26,-8.05,.807,-9.56,.08]
prior_sigma=[.101,.09,.921,.145,.27,.52,.45,.451,.115]
focal={'002':(52.,16.),'007':(16.145,1.22),'011':(45.2018,3.85),'April':(28.235,2.46)}
for name,(v,obs,(a,b))in ph.cases.items():
 x=.023 if name!='April' else .22
 pars+=v+[.0 if name!='April' else .16,0]
 lower+=a+[-x,-.032];upper+=b+[x,.032]
def fun(c,log=False):
 p=c[:9];out=[];i=9
 evidence={}
 for name,(init,obs,(a,b))in ph.cases.items():
  v=c[i:i+8];i+=8
  eye=list(v[:3]);target=[eye[0]-10*sin(v[3]),eye[1]+10*cos(v[3]),eye[2]+10*math.tan(v[6])]
  pts=[]
  for x,y,z,r,t,w,label in obs:
   pt=adjust(p,(x,y,z))
   X,Y=project(v,*pt,name)
   # First scraper on the lateral view is partially occluded by the sign.
   if name=='011' and 'Scraper'==label:w=.387
   out+=[(X-r)*w,(Y-t)*w]
   if log:pts.append(dict(name=label,point=pt,obs=[r,t],weight=w,diff=[round(X-r,2),round(Y-t,2)]))
  f,sig=focal[name];out.append(6*(v[4]-f)/sig)
  out.extend([v[7]*460,v[6]*(481 if name!='April' else 13)])
  if name=='April':out.extend([v[5]*1220,(v[2]-1.63)*31])
  if name=='007':out.append((v[2]-1.22)*15.)
  if log:
   d=np.linalg.norm(np.array([a['diff'] for a in pts]),axis=1)
   evidence[name]=dict(eye=eye,target=target,lens=v[4],sy=v[5],roll=v[7],dims=[1350,1012] if name=='April' else [1024,683],median_px=round(np.median(d),2),rms_px=round(np.mean(d*d)**.5,2),landmarks=pts)
 for j,s in enumerate(prior_sigma):out.append(5*(p[j]-pars[j])/s)
 out+=[(p[0]-p[1])*277.]
 return evidence if log else out
fit=least_squares(fun,pars,bounds=(lower,upper),loss='soft_l1',f_scale=5.55,max_nfev=300)
data=fun(fit.x,True)
if '--estimate'in sys.argv:
 print('fit',fit.x[:9].round(5))
else:
 from portico_dimensions import SET
 def restricted(c):return fun([*SET,*c])
 b=least_squares(restricted,fit.x[9:],bounds=(lower[9:],upper[9:]),loss='soft_l1',f_scale=5.55,max_nfev=270)
 data=fun(np.r_[SET,b.x],True)
 out={'units':'m','gate_mm':36.,'basis':'2.54 m centre spacing, C','solved':fit.x[:9].tolist(),'adopted':SET,'views':data}
 (D/'survey'/'portico.json').write_text(json.dumps(out,indent=1,ensure_ascii=False))
for name,q in data.items():
 print(name,np.round(q['eye'],3),round(q['lens'],2),round(q['sy'],4),round(q['roll'],4),q['median_px'],q['rms_px'])
 if '--more'in sys.argv:print([(a['name'],[float(round(v,1))for v in a['diff']])for a in q['landmarks']if np.linalg.norm(a['diff'])>10])
