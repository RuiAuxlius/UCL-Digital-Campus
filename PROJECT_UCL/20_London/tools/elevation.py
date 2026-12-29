import sys,os
sys.path.insert(0,'survey')
import topography as t
import numpy as np
x1,y1,x2,y2,step=map(float,sys.argv[1:])
x,y=np.meshgrid(np.arange(x1,x2,step),np.arange(y2,y1,-step))
h=t.sample(x,y,t.DSM)-27.2
print('  '+' '.join('%3d'%e for e in x[0]))
for yy,row in zip(y[:,0],h):
 print('%4d'%yy,''.join(' %3.0f'%z if z>3 else '    ' for z in row))
