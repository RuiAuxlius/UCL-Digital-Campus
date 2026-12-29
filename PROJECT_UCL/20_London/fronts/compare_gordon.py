"""Iso-lens proof of the new meshes and the previous viewer shell.
One worker; only the triangles needed by the near views are forwarded.
"""
from study import *
import quoin as site
def limits(f):
 l,r,t,b={2180:(-2,80,-6.63,1.4),2181:(11,50,-6.63,1.11),2182:(-1,7,-4.8,.68),2183:(-.2,3.2,-1.566,.544),
 2184:(42,50,-4.6,.92),2185:(28,34,-2.75,.619),2186:(46,65,-6.,1.2),2187:(34.12,43.01,-3.8,1.35),2188:(22,37,-6.8,.97),2189:(-1,52,2.,29.5),2190:(22,49,13.,30.),2191:(4.2,41.,13.,33.),2192:(-1.,80.,-6.9,14.99),2193:(-5.,98.,-7.,31.),2194:(57,98,-6.79,12.),2195:(65.5,78.85,-5.,2.4),2196:(69,98.,-6.22,2.1)}[f]
 return np.array([l,t,-3.5]),np.array([r,b,24.])
def view(f,eye,target,units,tag,span,aspect=1.7778,w=910,N=7):
 l,b=limits(f)
 # Reject points behind the eye in the diagnostic perspective renderer.
 v=np.array(target)-eye;v=v/np.linalg.norm(v)
 def crop():
  for q,c in units:
   if len(q)<100 and (np.any(q.min(axis=(0,1))>b)or np.any(q.max(axis=(0,1))<l)):continue
   test=((q.max(axis=1)>=l)&(q.min(axis=1)<=b)).all(axis=1)
   if f not in (2192,2193):test&=(q@v).min(axis=1)>np.dot(v,eye)+.15
   if test.any():yield q[test].astype('f4',copy=False),c[test]
 p=D/f'tests/Gordon{f}-{tag}.png'
 z=render(list(crop()),p,eye=eye,at=target,span=span,w=w,aspect=aspect,lights=N)
 for ext in ('.ppm','.tri'):(T/(p.stem+ext)).unlink(missing_ok=True)
 print(p.name,z,flush=True)
def proof(cam,width,lights,old,context=False):
 if old:
  a=np.memmap(T/'quoin.bin',[('face','f4',(3,3)),('color','f4',(4,)),('packet','u4')],'r')
  last=a[(a['packet']>=25631)&(a['packet']<=25836)]
  prev=[(last['face'],np.maximum(.017,last['color'][:,:3]))]
  del a
 site.build();units=packets(site.colors)
 if context:
  from clip import square
  units.append(square())
 print('Expanded',sum(len(x)for x,c in units),'triangles',flush=True)
 for f,caption,xyz,focus,lens in site.cameras()+site.extra():
  if f not in cam:continue
  span=math.dist(xyz,focus)*36./lens
  if f==2192:xyz=(39.454,-2146.,9.207);span=82.491
  aspect=3.095 if f==2192 else 1.7777778
  view(f,xyz,focus,units,'new',span,aspect,width,lights)
  if old:view(f,xyz,focus,prev,'011',span,aspect,width,lights)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('cams',type=int,nargs='+');p.add_argument('--width',type=int,default=990)
 p.add_argument('--lights',type=int,default=8);p.add_argument('--old',action='store_true');p.add_argument('--context',action='store_true');q=p.parse_args()
 proof(q.cams,q.width,q.lights,q.old,q.context)

