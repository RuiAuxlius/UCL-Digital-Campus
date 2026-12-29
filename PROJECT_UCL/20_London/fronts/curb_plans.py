"""Street walk surveys. Only existing standing surfaces are candidates.
Recheck against the new master with audit_walk and the exported collision tree.
"""
from pathlib import Path
import numpy as np,math,sys,subprocess
D=Path(__file__).resolve().parents[1]
sides={
 'huntley':((48.573,-153.189),(70.438,-153.890),30.),
 'malet':((189.457,-2.455),(219.182,-2.729),51.),
 'gordon':((134.575,86.449),(63.484,87.70304524),82.)}
def world(name,xy):
 (x,y),(X,Y),_=sides[name]
 a=math.atan2(Y-y,X-x);c=math.cos(a);s=math.sin(a)
 return np.asarray(xy)@np.array([[c,s],[-s,c]])+np.array([x,y])
def raster(source,p,r=.34):
 shape=p.shape[:-1]
 q=np.zeros((int(np.prod(shape)),4),dtype='<f4')
 q[:,:p.shape[-1]]=p.reshape(len(q),-1)
 q[:,3]=r
 t=subprocess.run([D/'tests/curb_probe',source],input=q.tobytes(),capture_output=True,check=True)
 return np.frombuffer(t.stdout,dtype='<f4').reshape(*shape,2)
def chart(name,path):
 n=sides[name][2];xs=np.arange(-6,n+.1,.5);ys=np.arange(-2,-10.1,-.5)
 p=world(name,np.stack(np.meshgrid(xs,ys),axis=-1))
 q=raster(path,p)
 print(name,'(-6 ..',n,')',flush=True)
 for y,s in zip(ys,q):
  number=''.join('!' if z< -500 else 'x' if not free else ' ' if z>.13 else '.' if z>-.027 else '-'for z,free in s)
  print('%5.1f'%y,number)
if __name__=='__main__':
 src=Path(sys.argv[1])if len(sys.argv)>1 else D/'viewer/build/bloomsbury/walk3.ucl'
 for name in sides:chart(name,src)
