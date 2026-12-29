"""Perspective fit to a UCL Estates aerial view, measured image 1620 x 1080.
Coordinates use the assumed west colonnade module and do not have survey accuracy.
Radii measured separately on the rectified plan. See research/Axis.md.
"""
from math import *
from pathlib import Path
import numpy as np,json,sys
from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1]
data=[]
def tie(k,xyz,uv,sigma=3):
 data.append(dict(label=k,xyz=xyz,uv=uv,sd=sigma))
def at(u,v):return (u/1.5+452,v/1.5+252)
for j,(x,y)in enumerate([(209,517),(252,485),(292,454),(333,424),(373,394),(411,365),(448,339),(482,311),(516,288),(549,263)]):
 tie('Plinth %d'%j,[(j-4.5)*2.54,0,5.53],at(x,y))
tie('North return',(-11.43,2.54,5.53),at(154,505),6)
for k,x,y in [(0,588,435),(1,842,266)]:tie('Cornice '+str(k),((k*2-1)*12.55,-1.12,16.625),(x,y),3.5)
tie('Flag',(0,.04,26.73),(710,151),5)
tie('Peak',(0,-1.126,19.462),(725,291),5)
tie('Pineapple',(0,15.50,31.66),(494,0),9)
tie('Lantern base',(0,15.5,28.241),(499,65),6)
tie('Low step N',(-14.17,-11.14,.15),(718,789),7)
tie('Low step S',(14.17,-11.14,.15),(995,543),7)
for side,(u,v,a,b,c,d) in enumerate([(761,624,714,601,636,545),(890,514,837,506,785,455)]):
 s=side*2-1
 tie('Lamp',(s*6.734,-8.588,5.185),(u,v),4)
 tie('Bronze',(s*6.425,-4.343,5.02),(a,b),7)
 tie('Lamp II',(s*8.18,1.15,7.),(c,d),12)
# The two near corners have no match yet. They are withheld for the
# open light-well study, alongside the outer coping and six side windows.
for s,p in [(-1,(591,617)),(1,(819,440))]:tie('Corner',(s*12.,-.756,5.445),p,7)
tie('U lower',(-3.524,-12.276,.257),(853,689),3.1)
tie('U top',(-3.524,-12.276,1.184),(853,676),3.1)
tie('200 top',(3.012,-12.276,1.16),(912,622),3.6)
tie('Memorial',(0,-9.1826,2.37),(846,618),11.)
def cam(v):
 x,y,z,a,pitch,f,r=v
 w=np.array([cos(a),sin(a),0])
 t=np.array([-sin(a)*sin(pitch),cos(a)*sin(pitch),-cos(pitch)])
 zdir=np.array([-sin(a)*cos(pitch),cos(a)*cos(pitch),sin(pitch)])
 return np.array([cos(r)*w-sin(r)*t,sin(r)*w+cos(r)*t,zdir]),np.asarray((x,y,z))
def project(v,xyz):
 M,o=cam(v);u=(np.asarray(xyz)-o)@M.T
 return [810.,540.]+v[5]*u[...,:2]/u[...,2:3]
def inverse(v,uv,height=0):
 M,o=cam(v);d=(np.asarray(uv)-[810,540])/v[5];t=d@M[:2]+M[2]
 return (o+t*((height-o[2])/t[...,2:3]))[...,:2]
def fit():
 points=np.asarray([q['xyz']for q in data])
 pixels=np.asarray([q['uv']for q in data])
 w=np.asarray([q['sd']for q in data])[:,None]
 def loss(v):return np.r_[((project(v,points)-pixels)/w).ravel(),v[6]/.013]
 opt=least_squares(loss,[-62,-58,64,-.746,-.59,1451,0.],bounds=([-280,-260,29,-1.31,-1.278,620,-.098],[-21,-26,240,-.213,-.15,6770,.098]),loss='soft_l1',f_scale=1.5)
 v=opt.x
 delta=project(v,points)-pixels
 return v,delta
def info(v,width=1620):
 M,o=cam(v)
 return dict(eye=o.tolist(),target=(o+10*M[2]).tolist(),lens=v[5]*36/width,roll=v[6])
if __name__=='__main__':
 v,delta=fit();d=np.linalg.norm(delta,axis=1)
 for q,off,rad in zip(data,delta,d):
  q['error_px']=list(np.round(off,3))
  if rad>4 or '--all'in sys.argv:print('%-16s'%q['label'],q['error_px'],round(rad,1))
 print(np.round(v,4),np.median(d),np.mean(d**2)**.5)
 for p,z in [((1098,756),.01),((1203,590),3.04),((1087,732),0.),((1110,531),0),((1043,601),0),((980,442),0),((1041,554),0)]:
  print(p,inverse(v,p,z).round(3))
 print('Medallion',project(v,[0,-21.4,0]))
 obj=dict(photo='UCL Estates • Quad bird view. Original 1620 x 1080, 1x22_original.jpg',url='https://www.ucl.ac.uk/estates/sites/estates/files/2026-07/2.png',
  metric_prior='10 columns at 2.54 m. Origin on the west colonnade. Unsurveyed.',points=data,camera=info(v),v=list(v),n=len(d),median_px=round(np.median(d),3),rms_px=round(np.mean(d**2)**.5,3))
 if '--save' in sys.argv:(D/'survey'/'axis.json').write_text(json.dumps(obj,indent=1,ensure_ascii=False))
