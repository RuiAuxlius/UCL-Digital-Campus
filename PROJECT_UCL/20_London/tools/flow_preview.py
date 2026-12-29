"""Visualise projected navigation clearance. White routes are the eye trajectories."""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt
D=Path(__file__).resolve().parents[1]
def overview(key,zone,crop=None,scale=9,step=10):
 name=D/'logs'/(key+'_flow_'+zone+'.npz')
 data=np.load(name)
 x,y,X,Y,Z,z=data['m'];occ=data['occ'];ix,iy=x,y
 if crop:
  x,y,X,Y=crop;occ=occ[round((y-iy)*z):round((Y-iy)*z),round((x-ix)*z):round((X-ix)*z)]
 h,w=occ.shape
 img=Image.fromarray(np.array([[[229,228,217],[85,88,81]]],dtype='uint8')[0][occ[::-1].astype(int)])
 ink=ImageDraw.Draw(img)
 def pt(u,v):return (round((u-x)*z),round((Y-v)*z))
 if zone=='quad':
  for q in json.load(open(D.parent/'02_GIS'/'main_quad.json'))['lawns']:
   ink.polygon([pt(*p)for p in q['xy']],fill=(122,161,111))
 aa=np.load(D/'logs'/(key+'_eyes.npz'))
 for k in aa:
  a=aa[k];ok=(a[:,0]>=x)&(a[:,0]<=X)&(a[:,1]>=y)&(a[:,1]<=Y)&(a[:,2]>Z+.15)&(a[:,2]<Z+2.51)
  if not ok.any():continue
  for seg in np.split(np.flatnonzero(ok),np.flatnonzero(np.diff(np.flatnonzero(ok))>1)+1):
   if len(seg)>1:
    ink.line([pt(*a[i,:2])for i in seg],fill=(28,104,190)if int(k)in(11,21,28,120)else (37,153,205),width=2)
   else:
    u,v=pt(*a[seg[0],:2]);ink.ellipse((u-5,v-5,u+5,v+5),fill=(198,79,39))
 img=img.resize((round((X-x)*scale),round((Y-y)*scale)));z=scale;w,h=img.size;ink=ImageDraw.Draw(img)
 font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',13)
 for u in range(int(x)+1,int(X)):
  if u%step:continue
  j,k=pt(u,y)
  for v in range(0,h,8):ink.line((j,v,j,v+1),fill=(136,124,111))
  for v in (3,h-19):ink.text((j+2,v),str(u),font=font,fill=(135,41,28),stroke_width=1,stroke_fill='white')
 for v in range(int(y)+1,int(Y)):
  if v%step:continue
  j,k=pt(x,v)
  for u in range(0,w,8):ink.line((u,k,u+1,k),fill=(136,124,111))
  for u in (3,w-34):ink.text((u,k),str(v),font=font,fill=(135,41,28),stroke_width=1,stroke_fill='white')
 img.save(D/'tests'/('floor_'+zone+'_'+str(int(x))+'.png'))
if __name__=='__main__':
 key=sys.argv[1]
 for s in [('quad',None,10,5),('steps',None,30,2),('core',(-129,-58,35,135),6,10),('core',(34,-58,200,113),6,10),('street',(-155,-85,18,-58),7,10),('street',(18,-85,162,-58),8,10),('street',(162,-85,291,-58),9,10),('euston',(-221,-125,-108,5),8,10),('south',(576,-4,654,93),8,5)]:
  overview(key,*s)
