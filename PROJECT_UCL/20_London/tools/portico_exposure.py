"""Survey the real HDR environments and check areas of the matched photographs.
Values are model controls. The iPhone's tone curve and exposure are not a light meter.
"""
from pathlib import Path
from math import *
import sys,json,numpy as np
from PIL import Image
from collections import OrderedDict
D=Path(__file__).resolve().parents[1]
def skydata(file):
 with file.open('rb')as f:
  while True:
   line=f.readline()
   if line.startswith(b'-Y'):break
   if not line:raise ValueError(file)
  _,h,_,w=line.split();h=int(h);w=int(w)
  A=bytearray()
  for j in range(h//2):
   lead=f.read(4);assert lead[:2]==b'\x02\x02' and lead[2]*256+lead[3]==w
   for c in range(4):
    while True:
     n=f.read(1)[0]
     if n>128:A+=f.read(1)*(n-128)
     elif n>0:A+=f.read(n)
     else:raise ValueError(line)
     if len(A)%w==0:break
 arr=np.frombuffer(A,dtype='u1').reshape(h//2,4,w).transpose(0,2,1)
 return np.ldexp(arr[:,:,:3].astype('f4'),arr[:,:,3].astype('i4')[:,:,None]-136)
def light(file):
 arr=skydata(file)
 H,W=arr.shape[:2]
 i,j=np.unravel_index(np.argmax(arr[:,:,1]),arr.shape[:2])
 elev=90-90*(i+.5)/H
 lng=360*(j+.5)/W
 rad=np.minimum(arr,8.)
 a=(1-(np.arange(H)+.5)/H)*pi/2
 wt=np.sin(a)*np.cos(a);wt/=sum(wt)
 hemi=rad.mean(1).T@wt*pi
 # Earth at 12:17:21 UTC on 27 April, from weather.solar.
 sun=-41.411
 def quad(el,az):return rad[int(H*(1-el/90)),int(W*((lng-(az-sun))/360))%W]
 cloud=[quad(y,x)for y in np.linspace(11,26,10) for x in np.linspace(65,118,41)]
 dim=[quad(y,x)for y in np.linspace(8,25,10) for x in np.linspace(235,302,30)]
 print(file.stem[:24],*[round(x,3)for x in (lng,elev)],'H',np.round(hemi,3),'Q',np.round(np.mean(cloud,0),3),'R',np.round(np.mean(dim,0),3),'std',round(np.std(np.array(cloud)[:,1]),3))
 return dict(lng=round(lng,3),elev=round(elev,3),hemi=np.round(hemi,3).tolist(),views=np.round(np.array([np.mean(cloud,0),np.std(cloud,0),np.mean(dim,0)]),3).astype(float).tolist())
def survey():
 tab={}
 for loc in (D.parent/'08_Textures',D/'textures'):
  for p in sorted(loc.glob('*_hdri.hdr')):tab[p.stem[:-5]]=light(p)
 (D/'survey/sky.json').write_text(json.dumps(tab,indent=1))
ROI=OrderedDict(
 sky=(452,37,596,169),cloud=(28,215,260,380),recess=(545,232,879,266),
 face=(605,275,938,346),cornice=(74,419,270,441),left=(50,474,233,533),
 glass=(158,555,181,614),shade=(290,492,321,601),
 flute=(678,395,692,561),banner=(652,473,662,512),tape=(581,485,594,516),
 beyond=(535,541,590,607),pier=(377,715,453,768),wall=(525,753,869,784),
 letters=(661,729,789,749),lap=(838,760,889,781),lamp=(424,612,449,667),
 white=(697,794,740,823),UCL=(577,803,595,835),court=(555,869,795,901),
 paving=(542,971,866,999),fawn=(914,929,1108,991))
def read(p):
 q=Image.open(p).convert('RGB')
 w,h=q.size
 result={}
 for k,xy in ROI.items():
  area=np.array(q.crop([round(x*(h/1012 if i%2 else w/1350))for i,x in enumerate(xy)])).reshape(-1,3)
  y=area@[.213,.715,.072]
  result[k]=list(map(int,(*area.mean(0),y.mean(),np.std(y),*np.percentile(y,[10,90]))))
 return result
def images(paths):
 rec=OrderedDict()
 for p in [D/'research/colonnade/commons.jpg']+[Path(p)for p in paths]:rec[p.stem]=read(p)
 print('   sRGB / std       '+'    '.join(p[:18]for p in rec))
 for k in ROI:
  print('%9s'%k,'   '.join('%3d,%3d,%3d (%2d)'%(*t[k][:3],t[k][4]) for t in rec.values()))
 (D/'logs'/('exposure_'+Path(paths[-1]).stem+'.json')).write_text(json.dumps(rec,indent=2))
if __name__=='__main__':
 if '--skies'in sys.argv:survey()
 else:images(sys.argv[1:]or ['proofs/StageB_293_April.png'])
