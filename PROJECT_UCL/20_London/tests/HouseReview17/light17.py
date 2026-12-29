"""Read-only visual measurements at the scale of the reference photo.
Both sources are sRGB. No attempt to recover radiance or paint reflectance.
"""
from pathlib import Path
from PIL import Image
import numpy as np, json
T=Path(__file__).resolve().parent
D=T.parents[1]
PHOTO='tests/Theatre16-VS-07-104.jpg'
PROOF='proofs/Halls/Horseshoe/Horseshoe 2807.png'
def read(path):
 with Image.open(D/path) as src:
  small=src.resize((980,653),resample=Image.Resampling.LANCZOS)
 return np.asarray(small.convert('RGB'))
A=read(PHOTO);B=read(PROOF)
def clip(v,k=1):return np.asarray(v).round(k).tolist()
def rect(arr,box):
 x,y,u,v=box
 return arr[y:v,x:u].astype(float)
def tone(arr,box):
 patch=rect(arr,box)
 luma=patch@np.array([.2126,.7152,.0722])
 diff=np.abs(np.diff(luma,axis=1))
 return dict(window=box,median_RGB=clip(np.median(patch,axis=(0,1))),luma_10_50_90=clip(np.percentile(luma,[10,50,90])),
 median_horizontal_abs_step=round(float(np.median(diff)),2))
def point(arr,pos):
 x,y=pos;q=rect(arr,[x-10,y-10,x+11,y+11])
 L=q@np.array([.2126,.7152,.0722])
 r=np.linalg.norm(np.mgrid[-10:11,-10:11],axis=0)
 return dict(point=pos,bright_pixels_over_210=int((L>210).sum()),bright_pixels_over_170=int((L>170).sum()),
  median_3_7=round(float(np.median(L[(r>=3)&(r<=7)])),1),median_8_10=round(float(np.median(L[(r>=8)&(r<=10)])),1))
rooms=[
 ('Back wall over upper stalls',[71,207,153,224],[71,186,153,209]),
 ('Side wall pool above stalls',[688,231,722,268],[682,245,713,282]),
 ('Distal wall between doors',[748,235,766,294],[748,247,766,297]),
 ('Mid-level inset door panel',[788,284,839,314],[784,280,836,307]),
 ('Seat back in aisle block',[234,409,292,449],[155,416,207,453]),
 ('Second red seat',[556,472,582,504],[538,539,579,583]),
 ('Front black seat cheek',[382,528,404,551],[235,546,264,575]),
 ('Raked aisle carpet',[738,583,796,630],[773,583,833,630]),
 ('Curved plaster foreground',[260,103,307,123],[259,115,306,135]),
 ('Vertical walnut field',[825,148,874,165],[824,174,873,189])]
points=[
 ('Horizontal rail pin 1',[824,174],[836,170]),
 ('Horizontal rail pin 2',[855,175],[918,170]),
 ('Rightward rail lamp',[922,171],[947,170]),
 ('Soffit recessed 1',[182,69],[218,78]),
 ('Soffit recessed 2',[367,99],[410,117]),
 ('Soffit recessed 3',[481,154],[473,151])]
S={}
for name,a,b in rooms:
 m=tone(A,a);n=tone(B,b)
 S[name]=dict(photo=m,proof=n)
 print(name,m['median_RGB'],n['median_RGB'],m['median_horizontal_abs_step'],n['median_horizontal_abs_step'])
R={}
for name,a,b in points:
 m=point(A,a);n=point(B,b)
 R[name]=dict(photo=m,proof=n)
 print(name,[m[k]for k in list(m)[1:]],[n[k]for k in list(n)[1:]])
if __name__=='__main__':
 d=dict(photo=PHOTO,proof=PROOF,size=[980,653],units='Display-referred 8-bit sRGB code values after thumbnail resampling. No synthetic exposure correction.',
  warning='Comparison of corresponding materials at approximate screen positions, not a registered pixel pair or a radiometric measurement. JPEG, focus, glare, view and local light can affect the results.',
  samples=S,points=R)
 (T/'Light.json').write_text(json.dumps(d,indent=2)+'\n')

