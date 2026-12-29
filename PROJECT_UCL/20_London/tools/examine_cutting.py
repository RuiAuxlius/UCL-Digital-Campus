import sys,numpy as np
sys.path.insert(0,'survey')
import topography as dem
q=np.array([[-197.8,-212.5],[-150.8,-203.7],[-110.5,-193.3],[-49.4,-175.5],[-28,-171.5]])
a=np.array([[-199.4,-204.4],[-152.5,-195.6],[-119.4,-187.7],[-84.7,-177.6],[-29.7,-160.1]])
for y in np.arange(-220,-15,6):
 center=(np.interp(y,*q.T)+np.interp(y,*a.T))*.5
 x=center+np.arange(-17,18,2)
 s=dem.sample(x,np.full_like(x,y),dem.DSM)
 print(f'{y:4d} {center:5.1f} '+''.join('%3d'%v if v<35 else '  #' for v in s))
