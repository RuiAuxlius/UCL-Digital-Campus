"""Refrain. A new vertical film negative and 16-bar camera edit.
The vertical sensor dimension is 36 mm, with a 20.25 mm horizontal aperture.
The lens is composed in the 3D scene, before visibility and shading.
"""
import sys,math,numpy as np
from blocking15 import D,J,BEAT,RATE
import blocking15 as horizontal
PART=16*BEAT;LENGTH=PART*4
W=D/'tmp/films/Refrain';STAGE=W/'cameras'
EXTRA={297,298,194,40,411,412,413,414}
# beats, geographic sound zone, 3D camera move, lighting, trim in EV, samples
PLAN=[
 [(4,116,(297,1.87,-.593,.692,-.65,1.16),0,.066,8),
  (4,353,(2400,.75,-.344,.173,3.21,-3.22),0,.178,4),
  (5,2500,(2500,31,103),0,.164,4),
  (3,2500,(2500,1816,1858),0,.139,4)],
 [(3,340,(340,122,161),0,.206,4),
  (4,340,(340,748,804),0,.181,4),
  (3,340,(340,884,927),0,.113,4),
  (3,340,(2439,.338,.297,.118,3.04,-4.865),0,.106,8),
  (3,340,(413,.37,.672,-.178,-3.396,1.61),0,.183,4)],
 [(3,337,(2441,.531,-.579,.324,-3.31,2.75),0,.051,4),
  (4,337,(2501,1255,1312),0,-.023,4),
  (3,337,(2453,.174,.374,.105,4.61,4.5),0,-.231,8),
  (2,337,(2454,.028,-.418,-.051,-3.161,1.557),0,-.07,8),
  (4,337,(2455,.81,-.226,-.074,-2.89,-7.56),0,-.023,4)],
 [(3,2503,(2482,.372,.381,.074,3.643,2.53),2,.223,4),
  (4,2500,(2470,1.08,.399,.252,2.011,-1.68),3,.469,4),
  (3,2500,(2462,.38,-.265,.199,-3.242,2.247),3,.559,8),
  (6,2500,(2460,-.866,-.374,.331,2.83,1.36),3,.689,8)]]
# mm at full vertical gate, extra pan, tilt and roll for the narrow field.
OPTICS=[
 (33.,.21,12.74,0),(28.7,-.21,-.65,0),(22.6,0,0,0),(26.3,0,9.31,0),
 (23.6,0,2.,0),(23.3,.7,0.,0),(24.1,1.,0,0),(18.81,-1.38,-2.,0),(20.78,-3.82,-1.48,0),
 (22.1,1.3,10.3,0),(21.83,4.,0,0),(39.7,.87,-2.27,0),(37.6,-.84,0,0),(22.94,0,3.,0),
 (30.82,1.15,-1.07,0),(26.07,0,3.5,0),(43.81,0.,0,0),(28.4,0.,1.83,0)]
assert len(OPTICS)==sum(map(len,PLAN))
ADJUST={5301:(.0,.0,0.),5318:(0.,1.51,-6.28)}
CLOCK={5310:59.25,5318:91.5}
def lens(clip,v):
 mm,h,t,r=OPTICS[clip-5301]
 if clip==5301:v[:,2]+=.531
 v[:,3:6]+=np.radians([h,t,r])
 v[:,6]=mm/10.125;v[:,7]=mm/18.
def build(src,folder=STAGE):
 return horizontal.build(src,folder,PLAN,sys.modules[__name__])
if __name__=='__main__':
 r,l=build(D/'viewer/build/UCL_015/bloomsbury')
 print(len(r),sum(a['end']for a in r),max(a['frame_step']for a in r),max(a['peak_degrees']for a in r))

