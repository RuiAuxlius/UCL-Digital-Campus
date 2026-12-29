"""Photometry of narrow setts. Make a diagnostic floor-plane response field,
not an orthophoto or a project texture. No source image is stored with the mesh.
"""
from axis_fit import *
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image,ImageDraw
def response(v):
 raw=np.asarray(Image.open(D/'research/axis/1x22_original.jpg').convert('L')).astype('f')
 uv=np.mgrid[0:29.01:.05,-21:21.01:.05].astype('f')
 y,x=uv
 pts=np.stack((x,-9.-y,x*0.),-1).reshape(-1,3)
 px=project(v,pts)
 grey=map_coordinates(raw,px[:,::-1].T,order=1).reshape(x.shape)
 signal=gaussian_filter(grey,6.2)-gaussian_filter(grey,1.16)
 # Suppress tree crowns, furniture, flare, strong shadows, and walls.
 signal[grey<166]=0
 return x,-y-9,grey,signal
def plot(v):
 x,y,G,C=response(v)
 out=Image.new('RGB',(C.shape[1]+40,C.shape[0]+34),'#112329')
 p=ImageDraw.Draw(out)
 for k in range(-20,21,2):
  a=(21+k)*20+18
  p.line((a,16,a,out.height-13),'#37474a')
  p.text((a-7,3),str(k),fill='#92a9b2')
 for k in range(10,39,2):
  a=(k-9)*20+16
  p.line((16,a,out.width-19,a),'#37474a')
  p.text((0,a-6),str(-k),fill='#92a9b2')
 for v in range(C.shape[0]):
  for u in range(C.shape[1]):
   c=float(C[v,u])
   if c>1.61:p.point((18+u,16+v),(min(255,int(109+c*19)),min(245,int(93+c*16)),min(221,int(240-c*5))if c<28 else 63))
 for k in (-14,-8,-6,0,6,8,14):
  x=438+k*20
  p.line((x,16,x,55),'#efa54a',2)
 for a,b in ((-.36,-25.817),(-.296,-24.57),(0,-21.4)):
  x=438+a*20;y=16-(b+9)*20
  p.ellipse((x-17,y-17,x+17,y+17),outline='#e47565')
 out.save(D/'tests/axis_field.png')
if __name__=='__main__':plot(json.loads((D/'survey/axis_ties.json').read_text())['UCL_roof']['params'])
