"""Fuse the EA raster profile with three measured photographic silhouettes.
We retain the centre of the saloon. The sub-two-metre survey translation is
used for the residual analysis only. No external raster textures are needed.
"""
import sys,json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from math import *
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'survey'));import topography as top
S=D/'survey';top.check()
E,N=top.en(0,15.5);ix,iy=int(E-528120),int(183800-N)
e,j=np.meshgrid(np.arange(ix-9,ix+10),np.arange(iy-9,iy+10))
x,y=top.local(e+528120.5,183799.5-j)
# Ground drops from street into the sunken courts. The interpolated DTM under
# the dome is NOT the zero datum. Fix origin to exposed flags near the stair.
zero=float(np.median([top.sample(p,q) for q in range(-18,-10) for p in range(-4,5)]))
H=top.DSM[j,e]-zero
fine=H>22.7
x0=x[fine].mean();y0=y[fine].mean()
print('Aperture',round(x0,3),round(y0,3))
for k in range(1,15):
 r=np.hypot(x-x0,y-y0);q=H[(r>=k*.5-.5)&(r<k*.5)]
 if len(q):print(k/2,np.percentile(q,[10,50,90]).round(2))
# Photograph 002 and April were fit with the wider portico. Use the true rectified camera axes.
views=json.load(open(S/'portico.json'))['views']
gate=json.load(open(S/'gates.json'))['estimate']
evidence=[]
for k in ('002','April'):
 q=views[k];fx=q['dims'][0]*q['lens']/36
 a,b,h=q['eye'];u,v,z=q['target'];vf=np.array([u-a,v-b,z-h]);vf/=np.linalg.norm(vf)
 for j in q['landmarks']:
  if j['name'] not in ('Pine cone','Cone','Lantern ring'):continue
  d=np.dot(vf,np.subtract(j['point'],q['eye']))
  pix=fx/d
  height=j['point'][2]+j['diff'][1]/pix
  evidence.append((k,j['name'],round(height,3),round(pix,3)))
f0=gate['pixelF']/(15.5-gate['eyeY'])
evidence.append(('Survey19','Historic finial',round(gate['eyeZ']+(gate['horizon']-47)/f0,3),round(f0,3)))
print(evidence)
def residual(p):
 offX,offY,r,z0,topZ,cap=p
 radius=np.hypot(x-offX,y-offY)
 roof=z0+(topZ-z0)*np.sqrt(np.maximum(0.,1.-(radius/r)**2))
 roof=np.where(radius>r,np.interp(radius,[r,r+.6,r+1.31,r+1.71],[z0,20.69,19.58,18.83]),roof)
 roof=np.where(radius<1.13,cap-.714,roof)
 keep=(np.hypot(x-x0,y-y0)<6.5)&(H>18)
 out=[(a-b)/1.027 for a,b in zip(roof[keep],H[keep])]
 out+=[(cap-float(H.max())-.296)/.357,(cap-topZ-3.791)/.272,(r-5.19)/.166,(z0-21.39)/.286,(offX-x0)/.411,(offY-y0)/.411]
 for k,label,z,f in evidence:
  out+=[(z-(topZ if 'ring'in label else cap))/.527]
 return out
sol=least_squares(residual,[x0,y0,5.25,21.4,28.5,32.17],loss='soft_l1',f_scale=.793)
x0,y0,r,z0,topZ,cap=sol.x
print('Solution',sol.x.round(3))
res={'grade':'C','source':'Environment Agency 1 metre composite DSM and DTM, nearest OSTN15, 2022. 2026 UCL images 002, April, Survey of London p19. Control points in gates.json and portico.json.','illustration':'Survey of London chapter 1 fig.56 (reconstruction drawing 1949).','survey_centre_only':[x0,y0],'model_centre':[0.,15.5],'adopted':dict(radius=r,base=z0,neck=topZ,tip=cap),'datum_m_ODN':zero,'DSM_peak':round(float(H.max()),3),'visible_summit_observations':evidence,'delta_px':{n+' '+what:[round(((27.36 if 'ring'in what else 31.084)-h)*s,2),round(((topZ if 'ring'in what else cap)-h)*s,2)]for n,what,h,s in evidence}}
print(res['delta_px'])
(S/'crown.json').write_text(json.dumps(res,indent=1))

