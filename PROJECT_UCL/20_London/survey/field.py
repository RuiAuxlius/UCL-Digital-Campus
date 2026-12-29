"""Smooth the Environment Agency composite terrain into the legacy pedestrian datum.
This is an artistic transition. It is not a measured ramp across the campus."""
import topography as dem
from scipy.ndimage import gaussian_filter,median_filter
import numpy as np
D=dem.D
dem.check()
x=np.arange(-2192,2192.1,8.)
X,Y=np.meshgrid(x,x)
z=dem.sample(X,Y).astype('f8')
z[(z<1.)|(z>89.)]=27.2
smooth=gaussian_filter(median_filter(z,3),1.48)-27.2
d=np.maximum.reduce([-X-385,X-735,-Y-555,Y-487])
w=np.clip(d/292.,0.,1.)
h=(smooth*w*w*(3.-2.*w)).astype('<f4')
np.savez_compressed(D/'field.npz',step=8,first=x[0],surface=h)
print(h.shape,float(h.min()),float(h.max()))
