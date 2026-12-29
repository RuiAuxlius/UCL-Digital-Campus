"""Measure how the real-time renderer tracks independent Cycles workprints.
The only retained information is a small set of statistics. No input
photograph, render, or screen-space colour lookup enters the 3D renderer.
"""
from geometry17 import *
from PIL import Image
from scipy.ndimage import gaussian_filter,sobel,maximum_filter
from scipy.signal import fftconvolve
import argparse
sys.path.insert(0,str(D/'fronts'))
import details17
def rgb(f,dims=None):
 with Image.open(f)as im:
  im=im.convert('RGB')
  if dims:
   assert abs(im.width/im.height-dims[0]/dims[1])<.02,(im.size,dims)
   im=im.resize(dims,Image.Resampling.LANCZOS)
  return np.array(im,'f')/255.
def measurements(a,b):
 # Avoid edge effects in the transform estimate. A clipped derivative
 # accommodates the differences in reflected highlights and shadows.
 Y=lambda m:np.sum(m*np.array([.21,.72,.07],'f'),axis=-1)
 def edge(m):
  v=gaussian_filter(Y(m),.84)
  return np.minimum(.58,np.hypot(sobel(v,0),sobel(v,1)))
 x=edge(a);y=edge(b);X=x[4:-4,4:-4];Y0=y[4:-4,4:-4]
 xf=X-X.mean();yf=Y0-Y0.mean()
 proj=fftconvolve(xf,yf[::-1,::-1],mode='full')/max(1.e-12,float(np.linalg.norm(xf)*np.linalg.norm(yf)))
 h,w=X.shape;q,r=np.unravel_index(proj.argmax(),proj.shape)
 shift=[int(r-w+1),int(q-h+1)]
 A=gaussian_filter(a,(2.3,2.3,0))[::3,::3]
 B=gaussian_filter(b,(2.3,2.3,0))[::3,::3]
 bias=(B-A).mean((0,1));mae=np.abs(B-A).mean();rmse=np.mean((B-A)**2)**.5
 c=Y(A);d=Y(B)
 groups=np.array([c<.24,(c>=.24)&(c<.5),(c>=.5)&(c<.78),c>=.78])
 zone=[np.round((B[mask]-A[mask]).mean(0)*255,1).tolist()if mask.any()else[]for mask in groups]
 return dict(shift=shift,edges=round(float(proj[q,r]),5),mae=round(float(255*mae),3),rmse=round(float(255*rmse),3),
    bias=bias.round(5).tolist(),zones=zone,gain=round(float(d.std()/max(c.std(),.01)),4))
def run(name,mode):
 results={}
 for key,group in zip(NAMES,details17.ORDER):
  for i in group:
   ref=details17.selected(i,key,mode);p=T/name/(str(i)+'.png')
   if not ref or not p.exists():continue
   a=rgb(p);b=rgb(ref,a.shape[:2][::-1]);r=measurements(a,b)
   results[str(i)]={**r,'reference':sha(ref),'raster':sha(p)}
   print(i,r['shift'],r['edges'],r['mae'],np.round(np.array(r['bias'])*255,1),r['gain'])
 if results:
  print(len(results),'views, mean absolute error (smoothed RGB)',round(np.mean([s['mae']for s in results.values()]),3))
  put(T/(name+'-'+mode+'.json'),results)
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('name');ap.add_argument('--mode',choices=('draft','pilot','print'),default='draft')
 a=ap.parse_args();run(a.name,a.mode)
