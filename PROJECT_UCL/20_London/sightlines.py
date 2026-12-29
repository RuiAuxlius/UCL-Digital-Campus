"""Student-height camera direction along a path.
Unwrap yaw before smoothing. An average Cartesian direction alone can
vanish at a change of direction or an exceptionally tight landing.
"""
import math,numpy as np
from scipy.ndimage import gaussian_filter1d
def camera(raw,rate=24,speed=1.23):
 a=np.asarray(raw,dtype='d')
 d=np.linalg.norm(np.diff(a,axis=0),axis=1)
 a=a[np.r_[True,d>.002]]
 D=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 length=D[-1]
 assert length>.002
 end=max(2,int(length*rate/speed)+1)
 u=np.linspace(0.,length,end)
 def at(q):return np.array([np.interp(q,D,v)for v in a.T]).T
 path=at(u)
 # Five frames of lead in a steady walk, with a longer angular footprint.
 tangent=at(u+.478)-at(u-.036)
 mag=np.linalg.norm(tangent[:,:2],axis=1)
 moving=mag>.002
 yaw=np.arctan2(-tangent[:,0],tangent[:,1])
 yaw=np.interp(u,u[moving],np.unwrap(yaw[moving])) if moving.any()else np.zeros(len(u))
 pitch=np.clip(np.arctan2(.587*tangent[:,2],mag),-.331,.286)
 # A 180° turn needs more time than a crossing from one aisle to another.
 y=gaussian_filter1d(yaw,sigma=rate*.476,mode='nearest')
 sigma=.476
 while abs(np.diff(y)).max()>math.radians(2.426)*24/rate and sigma<1.54:
  sigma+=.094;y=gaussian_filter1d(yaw,sigma=rate*sigma,mode='nearest')
 z=gaussian_filter1d(pitch,sigma=rate*.365,mode='nearest')
 rotation=np.column_stack((np.pi*.5+z,np.zeros_like(y),y))
 frames=np.r_[np.arange(0,end-1,3),end-1].astype('i4')
 angular=np.diff(rotation[frames],axis=0)*180./math.pi/np.diff(frames)[:,None]
 result=dict(angle_step=float(np.linalg.norm(angular,axis=1).max()),smoothing=sigma)
 return frames+1,path[frames],rotation[frames],length,result
if __name__=='__main__':
 from pathlib import Path
 import sys,json
 key=sys.argv[1]
 paths=json.load(open(Path(__file__).parent/'logs'/(key+'.json')))['routes']
 stats=[]
 for k,v in paths.items():
  n,p,q,l,a=camera(v)
  stats.append([round(a['angle_step'],4),k,len(n),l])
 print(len(stats),'paths',round(sum(x[-1]for x in stats),2),'m. Peak rotation change per frame:')
 for t in sorted(stats,reverse=True)[:5]:print(t)

