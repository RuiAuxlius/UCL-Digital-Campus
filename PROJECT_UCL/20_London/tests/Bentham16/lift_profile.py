import sys
import numpy as np
from math import sin,cos,tan,atan2
def view(s):
    # Camera relative to face centre. Determine from the measured
    # head, floor intersection at the lip and the chosen 36 mm lens.
    x0,y0,x1,y1=421.,91.,811.,25.
    f=1000*s/36.
    vx=x0-(x1-x0)*(333-y0)/(y0-y1)
    a=np.arctan(f/(vx-500));c=cos(a);si=sin(a)
    x2,y2=464.,655.
    h=2.856
    v=(x2-x0)/(x1-x0);r=333-y0+v*(y0-y1)
    eye=h*(y2-333)/(y2-333+r)
    dp0=f*(h-eye)/(333.-y0);dp1=f*(h-eye)/(333.-y1)
    r0=(x0-500)*dp0/f;r1=(x1-500)*dp1/f
    w=(dp1-dp0)*si+c*(r1-r0)
    E=.27+c*dp0-si*r0
    B=-.5*w-si*dp0-c*r0
    print('s',s,'vanishing',round(vx,2),'W',round(w,3),'E,B,H,yaw',*(round(k,4) for k in(E,B,eye,a)))
    print('camera',(round(E-5.711,4),round(29.758+B,4),round(eye+1.228,4)),(-5.441,round(29.758+B+(E-.27)*tan(a),4),round(eye+1.228,4)))
    def unproject(x,y,d):
        alpha=(x-500)/f
        u=B+(E-d)*(si+alpha*c)/(c-alpha*si)
        dp=(E-d)*c+(u-B)*si
        z=eye+(333-y)*dp/f
        return round(u,4), round(z,4)
    for tag,(x,y,X,Y,d) in {
      'Casing':(421,91,811,25,.27),
      'Outer bead':(440,127,774,68,.303),
      'Inner bead':(463,153,754,115,.313),
      'Return':(463,235,754,206,.313),
      'Reveal':(527,239,711,228,.007),
      'Glass':(564,277,706,266,.065),
      'Plaque':(844,216,972,206,.25),
      'Plaque base':(844,404,972,404,.25),
      'Buttons':(947,420,975,485,.262),
      'Guard':(135,472,421,431,.201),
      'Guard 2':(135,472,421,431,.821)}.items():print(tag,unproject(x,y,d),unproject(X,Y,d))
for s in map(float,sys.argv[1:]):view(s)

