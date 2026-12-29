"""Estimate 36 mm rectified camera poses from measured image landmarks.
All observations are hand picks at 1024 x 683. Residuals include model error.
No image is loaded as scene geometry, surface or plate.
"""
from pathlib import Path
import sys,json,math
from math import sin,cos,pi
import numpy as np
from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1]
W,H=1024,683
def project(c,x,y,z):
 x0,y0,z0,b,f,sy=c
 u=(x-x0)*cos(b)+(y-y0)*sin(b);v=(y-y0)*cos(b)-(x-x0)*sin(b)
 return np.array([W*.5+W*f/36*u/max(.12,v),H*.5+W*sy-W*f/36*(z-z0)/max(.12,v)])
cases={}
collect=False
def fit(name,guess,observations,limits,loss='soft_l1'):
 cases[name]=(guess,observations,limits)
 if collect:return None
 def pixel(v):return np.array([project(v,*p[:3])-p[3:5]for p in observations])
 def fun(v):return (pixel(v)*np.array([x[5]for x in observations])[:,None]).ravel()
 result=least_squares(fun,guess,bounds=limits,f_scale=6,loss=loss,max_nfev=3000)
 p=result.x
 eye=list(p[:3]);target=[eye[0]-10*sin(p[3]),eye[1]+10*cos(p[3]),eye[2]]
 diff=pixel(p)
 errors=np.linalg.norm(diff,axis=1)
 log={'file':name,'eye':eye,'target':target,'lens':p[4],'sy':p[5],'horizontal_fov':math.degrees(2*math.atan(18/p[4])),'view':[W,H],'median_residual_pixels':round(float(np.median(errors)),2),'rms_residual_pixels':round(float((errors@errors/len(errors))**.5),2),'landmarks':[]}
 for pick,(dx,dy)in zip(observations,diff):
  log['landmarks'].append({'name':pick[6],'point':pick[:3],'observation':pick[3:5],'weight':pick[5],'delta':[round(dx,2),round(dy,2)]})
 print(name,len(errors),'camera',p.round(4),'median',round(np.median(errors),2),'rms',round((errors@errors/len(errors))**.5,2))
 if '--more' in sys.argv:
  for x in log['landmarks']:print(x['name'],x['delta'])
 return log
def front():
 q=[]
 for i,x in enumerate([151.5,231,312,391,471.5,552,632.5,712,792,873]):
  q.append([(i-4.5)*2.54,0,5.445,x,600.6,.89,'Column base %d'%i])
  q.append([(i-4.5)*2.54,0,14.595,x,314.7,.915,'Abacus %d'%i])
 for i,x in enumerate([190.6,271.,351.,431.,511.3,591.,671.2,751.3,831.9]):
  q.append([(i-4)*2.54,.155,12.953,x,363.85,.819,'Hanging head %d'%i])
  q.append([(i-4)*2.54,.155,8.862,x,492.14,.837,'Hanging hem %d'%i])
 q+=[[0,-1.045,19.438,511.14,155.211,.97,'Pediment crest'],[-12.55,-1.118,16.688,110.,237.,.8,'Drip left'],
  [12.55,-1.118,16.688,914.,237.,.8,'Drip right'],[0,15.5,31.06,514,6.,.8,'Pine cone'],
  [0,15.5,27.36,514.,87.,.83,'Lantern ring'],[-6.425,-4.343,5.061,281.,609.,.56,'Statue 1'],[6.425,-4.343,5.061,738.,609.,.56,'Statue 2'],
  [-5.75,-8.12,4.64,285.6,618.,.63,'West rail'],[5.75,-8.12,4.64,736.,618.,.63,'East rail'],
  [6.54,-8.69,5.19,775.,590.,.57,'Opal sphere'],[-6.54,-8.69,5.19,236.,590.,.57,'Opal sphere']]
 return fit('002',[.05,-47.,2.5,0.,52.,.327],q,([-.61,-71.,.7,-.072,21.,-.02],[.61,-25.,12.,.072,99.,.46]))
def sign():
 q=[[-3.758,-10.62,1.294,198,378,1.2,'U left top'],[-3.758,-10.62,.602,198,522,1.,'U left shoulder'],[-3.205,-10.62,.064,287,622,1.,'U base'],
    [-2.66,-10.62,1.295,356,378,1.,'U right top'],[-1.56,-10.62,1.293,486,380,.83,'L left top'],[-.892,-10.62,1.293,558,380,1.,'Crest left top'],[.335,-10.62,1.293,652,382,1.,'Crest right top'],
    [.335,-10.62,.064,652,560,.8,'Crest right foot'],[1.756,-10.62,.064,741,538,.91,'First zero base'],[2.988,-10.62,.064,808,533,.9,'Second zero base'],
    [3.602,-10.62,.678,830,462,.92,'Right edge'],[.0,-9.183,2.563,245.,201.,.84,'Memorial'],
    [2.073,-9.183,2.686,391,214,.88,'Memorial right top'],[-2.073,-9.183,2.686,62,138,.94,'Memorial left top'],
    [-2.073,-9.183,2.052,62,250,.8,'Memorial joint left'],[2.073,-9.183,2.052,391,284,.8,'Memorial joint right'],
    [6.54,-8.69,5.18,633,16,.71,'Opal sphere'],[6.54,-10.084,.618,871,435,.9,'Scraper'],[12.74,-10.084,.618,978,418,.83,'Far scraper']]
 return fit('011',[-7.32,-14.8,1.497,-.91,37.,.034],q,([-16.,-21,.85,-1.56,15.,-.31],[-3.7,-11.14,2.54,-.1,108.,.41]))
def oblique():
 q=[]
 for i,x,y,z in [(0,497,181,279),(1,512,174,276),(2,527,165,272),(3,547,154,268),(4,567,141,264),(5,589,127,261),(6,616,114,255),(7,649,94,251),(8,684,74,247),(9,727,50,235)]:
  q.append([(i-4.5)*2.54,0,14.595,x,y,.9,'Abacus %d'%i]);q.append([(i-4.5)*2.54,0,5.445,x,z,.88,'Base %d'%i])
 q+=[[11.43,2.54,14.595,763.,58.,.74,'Return'],[12.55,-1.118,16.688,729.,7.,.95,'Drip'],
      [6.54,-10.084,.618,504.,348.,.88,'Scraper'],[6.54,-8.69,5.18,533.,255.,.89,'Opal sphere'],
      [12.74,-10.084,.618,548.,349.,.86,'Near cheek'],[6.425,-4.343,6.91,581.,234.,.84,'Statue'],
      [7.59,-10.07,3.63,508.,287.5,.81,'Corner 1'],[13.79,-10.07,3.63,591.,276.,.81,'Corner 2'],
      [-3.758,-10.62,1.295,389.,336.,.51,'U'],[3.602,-10.62,.65,446.,346.,.69,'Year']]
 return fit('007',[31.7,-20.,1.3,1.158,24.,.005],q,([18.,-31.8,.71,.355,12.,-.27],[41.,-11.04,3.04,1.65,71.,.26]))
if __name__=='__main__':
 fits=[front(),oblique(),sign()]
 (D/'survey'/'matches.json').write_text(json.dumps(fits,indent=1,ensure_ascii=False))
