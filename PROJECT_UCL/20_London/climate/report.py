"""Make an analytical contact plate from the Metal read-back. No colour field is painted by hand."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np,struct,sys,json
from scipy.ndimage import gaussian_filter
from pathlib import Path
D=Path(__file__).resolve().parent
def rgb(c):return list(bytes.fromhex(c))
def ramp(q,palette):
 a=np.asarray(list(map(rgb,palette)),float)
 p=np.clip(q,0,1)*(len(a)-1.00001);i=p.astype(int);h=(p-i)[...,None]
 return a[i]*(1.-h)+a[i+1]*h
def render(key):
 data=(D/'checks'/(key+'_plate.bin')).read_bytes()
 magic,w,h,nz,r,num,x0,y0,dx,ds=struct.unpack_from('<6i4f',data)
 assert magic==0x55434c33
 a=np.frombuffer(data,dtype='<f4',offset=40)
 v=a[:w*h*4].reshape(h,w,4)
 b=a[w*h*4:w*h*12].reshape(h,w,8)
 c=np.fromfile(D/'assets'/(key+'.grid'),dtype='<u2',offset=40).reshape(h,w,5)
 height=c[:,:,0]*.01;u=gaussian_filter(v[:,:,:3],(1.2,1.2,0));speed=np.linalg.norm(u,axis=2)
 speed[v[:,:,3]==0]=0
 palettes=[['112337','184664','156378','248793','57c3b4','b4ddd5','f5f0ce'],['162637','424754','aa6854','dc834f','f2ad56','ffda83','fff1cf'],['10253b','235875','508d9a','b5bca7','ecd382','e59751','bf4d34']]
 lo,hi=([0.,0.,15.],[2.,850.,36.])
 # A fixed centred crop per sheet. Crop direction +y up on the page.
 crop={'campus':(-166,-164,230,232),'quad':(-92,-93,80,79),'london':(-205,-328,805,682)}[key]
 x,y,X,Y=crop;iy=max(0,round((y-y0)/ds));jy=min(h,round((Y-y0)/ds));ix=max(0,round((x-x0)/ds));jx=min(w,round((X-x0)/ds))
 rY,rX=np.gradient(gaussian_filter(height,.9))
 relief=np.clip((.624*rX+.74*rY+.58)/(1.+rX**2+rY**2)**.5,-1.,1.)
 edge=np.maximum(0.,.57-relief)
 B=(17,25,32);L=(236,235,221);G=(153,171,178)
 width=584;gap=20;left=57
 sheet=Image.new('RGB',(3*width+2*gap+2*left,width+359),B);ink=ImageDraw.Draw(sheet)
 def text(x,y,t,n=19,fill=L,serif=False,mono=False,anchor='lt'):
  base='/System/Library/Fonts/'
  font=ImageFont.truetype(base+('Supplemental/Baskerville.ttc' if serif else 'Menlo.ttc' if mono else 'HelveticaNeue.ttc'),n)
  ink.text((x,y),t,fill,font,anchor=anchor)
 text(left,37,'U C L    /    B L O O M S B U R Y                                         51° 31′ N      0° 08′ W',15,G,mono=True)
 text(left,77,{'quad':'The Main Quadrangle','campus':'Across the campus','london':'Bloomsbury & Fitzrovia'}[key],64,L,True)
 text(sheet.width-left,44,'AFTER RAIN     /     MODEL STUDIES     +     01',16,L,mono=True,anchor='rt')
 text(sheet.width-left,107,'14 JUN 2026    13:30 UTC       FROM 237°    4.5 m/s AT 10 m       AIR 17.5°C',17,G,mono=True,anchor='rt')
 for j,vals in enumerate((speed,b[:,:,2],b[:,:,4])):
  xx=left+j*(width+gap)
  q=(vals-lo[j])/(hi[j]-lo[j])
  grad=ramp(q,palettes[j])
  if j==0:
   solid=v[:,:,3]==0
   base=np.array([144.,155.,163.])[None,None,:]+(height[:,:,None]/1.2)
   grad=np.where(solid[:,:,None],base,grad)
  grad*=np.clip(.866+.24*relief,.55,1.09)[:,:,None]
  grad=np.clip(grad,0,255).astype('u1')
  im=Image.fromarray(grad[iy:jy,ix:jx][::-1]).resize((width,width),Image.Resampling.BICUBIC)
  if j==0:
   # Integrate short streamlets with a midpoint lookup. The points are conditional on the field.
   V=u[iy:jy,ix:jx].copy();V[v[iy:jy,ix:jx,3]==0]=0
   m,n=V.shape[:2];count=1950;rng=np.random.default_rng(3988)
   uv=rng.uniform([0.,0.],[n-1,m-1],(count,2))
   def sample(p):
    vv=V[np.clip(p[:,1].astype(int),0,m-1),np.clip(p[:,0].astype(int),0,n-1),:2]
    vv*=np.minimum(1.,3./np.maximum(np.linalg.norm(vv,axis=1),1.e-6))[:,None]
    return vv
   def screen(q):return q*[width/n,-width/m]+[0,width]
   d=ImageDraw.Draw(im,'RGBA')
   for k in range(9):
    dep=uv.copy();uv+=sample(uv+sample(uv)*.7085*n/width)*(1.417*n/width)
    good=np.where(np.linalg.norm(dep-uv,axis=1)>.06*n/width)[0]
    for line in np.c_[screen(dep[good]),screen(uv[good])].tolist():d.line(line,(232,246,246,46+k*17),width=1)
  sheet.paste(im,(xx,169))
  yy=width+192
  text(xx,yy,['01    Wind speed','02    Solar irradiance','03    Surface temperature'][j],27,L)
  text(xx+width,yy+4,['m/s','W/m²','°C'][j],20,G,mono=True,anchor='rt')
  v0=ramp(np.linspace(0.,1.,width),palettes[j]).astype('u1')
  sheet.paste(Image.fromarray(np.tile(v0[None,:,:],(8,1,1))),(xx,yy+45))
  for k in range(3):text(xx+k*(width-1)//2,yy+63,('%g'%(lo[j]+(hi[j]-lo[j])*k*.5)),16,G,mono=True,anchor=('lt','mt','rt')[k])
 yy=width+295;ink.line((left,yy,sheet.width-left,yy),fill=(60,75,85))
 text(left,yy+22,'METAL    /    D3Q19    ·    '+str(int(dx))+' m CELLS    /    RAY-TRACED SUN    /    8-LAYER CONDUCTION    +8 MIN',15,L,mono=True)
 text(sheet.width-left,yy+22,'%d m SPAN   /   MODELLED SCENARIO    ·    © OSM CONTRIBUTORS   EA 2022'%(X-x),14,G,mono=True,anchor='rt')
 sheet.save(D/'checks'/(key+'_experiment.png'))
 print(key,'Wind at z=%.1f m'%((int(1.65/dx)+.5)*dx),np.percentile(speed,[25,50,95,100]),np.percentile(b[:,:,4],[1,25,50,95,99]))
if __name__=='__main__':
 for name in sys.argv[1:]:render(name)

