"""Macro rain water on the February stone. Millimetres matter here.
Only geometry and a dielectric. No masks on the camera, no reflection plates.
Capillary-gravity wave packet is an illustrative response, independent of
the separate field laboratory. Frame numbers are available for sound editing.
"""
import sys,json,random,math
from math import sin,cos,pi,tau,sqrt,atan2
import numpy as np
import geo as g
from campus_api import camera,CAMERAS
import medallion
from medallion import X,Y,Z,R
PALETTE={'lenticule':'82979b','surfaceRain':'98b3b8'}
G='01 Site / Paving / After the shower'
pools=[(.352,.279,.151,.103, .276, .00216, 19, 86),
 (-.381,-.203,.144,.111, .224, .00232, 45, 113),
 (-.381,.314,.089,.061,-.395, .00142, 6, 108),
 (.110,-.486,.139,.064, .047, .00141, 32, 92)]
rng=random.Random(1162026)
def boundary(i,a):
 return 1.+.132*sin(3*a+.9*i)+.062*sin(7*a-2*i)+.074*cos(2*a+3*i)+.041*cos(14*a-1.4*i)+.022*sin(23*a+1.2*i)
def basin(i):
 x,y,u,v,b,h,f,d=pools[i]
 g.group(G+' / Pocket %02d'%i)
 n=136 if i<2 else 104;k=60 if i<2 else 42
 verts=[(X+x,Y+y,Z+h)];faces=[]
 for j in range(k+2):
  t=min(1,(j+1)/k)
  for l in range(n):
   a=tau*l/n;q=t*(1.+t**2*(boundary(i,a)-1.))
   px,py=u*q*cos(a),v*q*sin(a)
   if i==0:
    # A small dry vein running by the date in the centre of the slate.
    ax=px*cos(b)-py*sin(b);ay=px*sin(b)+py*cos(b)
    m=.59*math.exp(-((ay-.078)/.054)**2)
    ax*=1.-m if ax<0 else 1.
    px,py=ax*cos(b)+ay*sin(b),-ax*sin(b)+ay*cos(b)
   z=Z+h*(1-.29*t**14) if j<k-1 else Z+h*.64 if j<k else Z+.00015 if j==k else Z-.00016
   verts.append((X+x+px*cos(b)-py*sin(b),Y+y+px*sin(b)+py*cos(b),max(Z+.00006,z) if j<k+1 else z))
   m=1+j*n
   if j==0:faces.append((0,m+l,m+(l+1)%n))
   else:faces.append((m-n+l,m+l,m+(l+1)%n,m-n+(l+1)%n))
 faces.append(tuple(range((k+2)*n,(k+1)*n,-1)))
 g.mesh('Pocket %02d'%i,verts,faces,'surfaceRain',True)
def drip():
 # A mix of pinned water caps and larger irregular coalescing beads.
 g.group(G+' / Drops')
 for j in range(1776):
  a=rng.random()*tau;r=sqrt(rng.random())*.623
  x,y=r*cos(a),r*sin(a)
  if any(((x-dx)/rx)**2+((y-dy)/ry)**2<1.16 for dx,dy,rx,ry,*_ in pools):continue
  s=.00069+.0042*rng.random()**4
  if r<.49 and s>.0031:continue
  h=s*rng.uniform(.46,.84)
  g.sphere('Pinned bead',(X+x,Y+y,Z+.00008),(s,s*rng.uniform(.76,1.25),h),'lenticule',7 if s>.002 else 5,4)
 for i,(x,y,u,v,b,h,f,d) in enumerate(pools):
  g.group(G+' / Impact %02d'%i)
  g.sphere('Drop %02d'%i,(0,0,0.),(.00151,.00147,.00183),'lenticule',10,6)
def build():
 for i in range(len(pools)):basin(i)
 drip()
 CAMERAS[788].update(eye=(X+.21,Y+1.013,.654),target=(X-.006,Y+.017,Z),lens=30.681,focus=1.211,aperture=6.5)
 for k,name,p,q,mm,ap in [
  (993,'A few drops • the dedication',(.112,.926,.419),(-.011,.126,.0113),32.14,4.68),
  (994,'A few drops • the date',(.014,1.011,.621),(-.014,.177,.0103),35.5,6.47),
  (995,'First impact • study',(.411,.808,.117),(.303,.294,.0131),49.35,6.96),
  (996,'Return to Wilkins',(-.36,-1.116,.118),(.64,10.793,1.242),18.912,9.1)]:
  a=(X+p[0],Y+p[1],p[2]);b=(X+q[0],Y+q[1],q[2])
  camera(k,name,a,b,mm);CAMERAS[k].update(focus=math.dist(a,b),aperture=ap)
def animate(s,cam,report):
 import bpy
 from fastcurves import curves
 data=[]
 for i,(x,y,u,v,b,h,f,d) in enumerate(pools):
  ob=bpy.data.objects['Pocket %02d • surfaceRain'%i]
  n=len(ob.data.vertices)
  base=np.empty((n,3),'f4');ob.data.vertices.foreach_get('co',base.reshape(-1))
  # The packet is damped at shore, and reflects no energy back from the edge.
  t=np.arange(1,d+2,dtype='f4')
  r=np.hypot(base[:,0]-X-x,base[:,1]-Y-y)
  over=np.clip((base[:,2]-Z)/h,0,1)
  ob.shape_key_add(name='Glassy')
  keys={}
  for frame in range(18):
   sec=(frame+.55)/24.;length=.018+sec*.007
   k=tau/length
   c=sqrt((9.81/k+.0728/998.*k)*math.tanh(k*h))
   cr=.80*c*sec;dist=r-cr
   pulse=np.exp(-((dist+.006)/(.012+.036*sec))**2)
   a=.00139*math.exp(-sec*2.66)*min(1.,(18-frame)/4.)
   z=a*pulse*np.cos(k*dist)*(over**3)
   if frame==0:z-=.00139*np.exp(-(r/.0033)**2)
   elif frame==1:z+=.00418*np.exp(-(r/.0029)**2)
   pose=base.copy();pose[:,2]+=z
   key=ob.shape_key_add(name='Ripple • %02d'%frame,from_mix=False)
   key.data.foreach_set('co',pose.reshape(-1))
   keys[key.path_from_id('value')]=((t-f)%d==frame).astype('f4')
  for c in curves(ob.data.shape_keys,t,keys):
   c.modifiers.new('CYCLES')
  ob['Illustrative depth mm']=h*1000;ob['First arrival']=f
  fall=bpy.data.objects['Drop %02d • lenticule'%i]
  T=t-f;T=np.where(T>=d-7,T-d,T)/24.
  alt=np.where(T<0,-T*4.21+.5*9.81*T*T,np.where(T<.075,T*.263-4.905*T*T,-.022))
  dx=np.minimum(T,0.)*.127;dy=-.168*np.minimum(T,0.)
  # Place the spent drop below the pavement without crossing the shot.
  for c in curves(fall,t,dict(location=np.column_stack((X+x+dx,Y+y+dy,Z+h+alt)),scale=np.repeat(((T>-.31)&(T<.054)).astype('f4')[:,None],3,axis=1))):
   c.modifiers.new('CYCLES')
  data.append(dict(centre=[X+x,Y+y,Z+h],events=list(range(f,1441,d))))
 report['rain_events']=data
def apply_materials():
 import bpy
 from masonry import Surface
 for k in PALETTE:
  m=bpy.data.materials[k];s=Surface(m);N=s.N
  N.remove(s.bsdf)
  glass=s.n('BsdfGlass',412,186,'Water • 20 C')
  wet=s.knob('Surface water',.96,-918,354)
  n=s.noise(s.p,85,2.1,-873,-164,'Pressure')
  s.connect(glass.inputs['Normal'],s.bump(n,.069,.00047,-434,-119,'Skin'))
  s.connect(glass.inputs['Roughness'],.018 if k=='lenticule' else .026)
  s.connect(glass.inputs['IOR'],1.333)
  shadow=s.n('LightPath',-661,826,'Shadow ray').outputs['Is Shadow Ray']
  see=s.map(wet,.49,.77,0.,1.,-434,426,'Threshold')
  on=s.calc('SUBTRACT',see,shadow,271,639,'Thin dielectric',True)
  clear=s.n('BsdfTransparent',425,414,'No absorption')
  mix=s.n('MixShader',912,266,'Surface')
  s.connect(s.out.inputs['Surface'],s.inputs(mix,on,clear.outputs[0],glass.outputs[0]))

