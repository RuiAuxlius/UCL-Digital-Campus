"""Hand-picked landmarks at the upper refectory.

The source photos were used while shaping the room, so the residuals
measure registration to the same views, not survey accuracy. The original
photographs need not be present to reproduce the numeric report.
"""
import json,math
from pathlib import Path
import numpy as np
import bentham16 as room
import bentham16_windows as w
import bentham16_landing as v

ROOT=Path(__file__).resolve().parent.parent
T=ROOT/'tests/Bentham16'

def ground_plan():
    # Survey of London fig. 59 on p.90. Printed scale bar, lower plan.
    # At 1231 x 1659 the calibrated tick marks are x=838 and 922.
    pp=(922.-838.)/12.
    def line(title,px,m):
        return dict(item=title,observed_span_pixels=round(px,3),
                    plan_m=round(px/pp,3),model_m=round(m,3),delta_m=round(m-px/pp,3))
    return dict(source_pixels=[1231,1659],pixels_per_metre=pp,
        distances=[
            line('Interior width',753.5-591.5,2.*room.WALL),
            line('Room length',980.0-871.5,room.END-room.ENTRY),
            line('Main pier axes',722.5-622.,2.*room.PIER),
            line('Back pair of supports',697.-647.,2*3.34),
            line('Transverse beam interval',(982.-876.)/4.,(room.MAIN[-1]-room.MAIN[0])/4.),
            line('Outside wall lights, longitudinal pitch',(957.-904.)/2.,room.PITCH)])
def sight(nr):
    return next(r for r in room.cameras()if r[0]==nr)

def perspective(nr,shape,points):
    """A centred pinhole with horizontal 36 mm gate, matching workshop.frame."""
    _,title,eye,target,mm=sight(nr)
    a,b=shape
    f=np.asarray(target)-np.asarray(eye)
    f=f/np.linalg.norm(f)
    r=np.cross(f,[0.,0.,1.])
    r=r/np.linalg.norm(r)
    u=np.cross(r,f)
    d=np.asarray([p[1]for p in points])-eye
    distance=d@f
    assert np.min(distance)>0.
    focal=a*mm/36.
    proj=np.array([a*.5+focal*(d@r)/distance,b*.5-focal*(d@u)/distance]).T
    observed=np.asarray([p[2]for p in points])
    errors=np.linalg.norm(proj-observed,axis=1)
    return dict(camera=nr,name=title,eye=eye,target=target,lens_mm=mm,width=a,height=b,
        samples=len(points),rms_px=round(float(np.sqrt(np.mean(errors**2))),3),
        largest_error_px=round(float(np.max(errors)),3),
        controls=[dict(item=title,metres=[round(t,6)for t in xyz],reference=uv,model=p.round(2).tolist())
            for (title,xyz,uv),p in zip(points,proj)])

def terrace():
    # Two central arches only. Extend the opening centres down to the
    # common lower rail even where the temporary banners cover the bars.
    rows=[]
    def setpoint(title,i,u,d,z,pt):
        rows.append((title,(-room.WALL-d,room.WINS[i]-u,room.Z+z),pt))
    for i,x,y,left,right,top,bottom,rail in [
        (1,237.,190.5,169.,306.,(237.,120.),(234.,305.),[196.,276.,228.,265.]),
        (0,431.,190.5,361.,501.,(430.,119.),(432.,307.),[389.,472.,228.,267.])]:
        setpoint('Crown of opening',i,0.,w.FACE,w.SP+w.R,top)
        setpoint('Impost',i,0.,.476,w.SP-.008,(x,y))
        setpoint('Sill rail',i,0.,.448,w.SILL+.029,bottom)
        setpoint('Inner ring',i,0.,.469,w.SP+w.FAN,(x,151.5))
        for s,edge,ru in ((-1,left,rail[0]),(1,right,rail[1])):
            setpoint('Outer jamb',i,(w.R-.036)*s,.47,w.SP,(edge,y))
            setpoint('Upper muntin',i,s*.814,.451,w.SILL+(w.SP-w.SILL)*.67,(ru,rail[2]))
            setpoint('Lower muntin',i,s*.814,.451,w.SILL+(w.SP-w.SILL)*.343,(ru,rail[3]))
    return perspective(2645,(640,480),rows)
def display():
    # Centreline is the centre of the vitrine. Successive profiles are at
    # different actual depths. No adjustments to handedness or lens shift.
    rows=[]
    def pair(title,depth,width,height,p,q):
        for s,pt in ((1,p),(-1,q)):
            rows.append((title,(depth,v.NORTH+s*.5*width,room.Z+height),pt))
    pair('Outer architrave',v.ARCH-.092,1.899+2*.158,2.571+.158,(245,100),(735,100))
    pair('Inner opening',v.ARCH-.084,1.899,2.571,(279,133),(700,133))
    pair('Display reveal',v.WALLBACK-.002-.227-.084,1.818,2.412,(373,234),(616,234))
    pair('Top glass bead',v.CABINET-.002,v.CASEWIDTH,v.CASEHEIGHT,(413,266),(576,266))
    pair('Plinth',v.CABINET-.0095,v.CASEWIDTH,0.,(413,561),(576,561))
    pair('Mural top',v.CABINET+.178-.007,.811,1.202+.023+.7245,(441,297),(548,297))
    pair('Mural base',v.CABINET+.178-.007,.811,1.202+.023-.7245,(441,485),(548,485))
    rows.append(('Near case',(3.291+.5*v.CASEWIDTH,v.NORTH-.992,room.Z+v.CASEHEIGHT+.138),(796,134)))
    return perspective(2646,(1000,666),rows)

def lift():
    # Upper lift door survey. The handrail control is well forward
    # of the wall plane. The sign and the call button sit behind the
    # raised edge. Reference lens distortion has not been corrected.
    rows=[]
    def mark(title,u,d,z,pt):
        rows.append((title,(-5.716+.005+d,v.NORTH+.228+u,room.Z+z),pt))
    def pair(title,u,d,z,p,q):
        for side,pt in ((-1,p),(1,q)):mark(title,side*u,d,z,pt)
    pair('Outer surround',.919,.27,2.856,(421,91),(811,25))
    pair('Raised bead',.786,.316,2.672,(440,127),(774,68))
    pair('Inner lintel',.6885,.313,2.506,(463,153),(754,115))
    pair('Casing joint',.6885,.313,2.112,(463,235),(754,206))
    for sign,p,q,button in ((-1,(844,216),(844,404),(947,420)),(1,(972,206),(972,404),(975,485))):
        u=1.254+sign*.2155
        mark('Directory top',u,.252,2.0825,p)
        mark('Directory foot',u,.252,1.3335,q)
        mark('Push plate',1.434+sign*.0445,.2585,1.16-sign*.121,button)
    mark('Stair guard corner',-.604,1.846,1.073,(231,516))
    mark('Reveal at floor',-.6885,.313,0.,(464,655))
    return perspective(2643,(1000,666),rows)

def check():
    r={'plan':ground_plan(),'terrace':terrace(),'case':display(),'lift':lift()}
    for k in ('terrace','case','lift'):
        assert r[k]['rms_px']<7.,(k,r[k]['rms_px'])
    return r

if __name__=='__main__':
    T.mkdir(exist_ok=True,parents=True)
    r=check()
    (T/'survey.json').write_text(json.dumps(r,ensure_ascii=False,indent=1)+'\n')
    for k in ('terrace','case','lift'):del r[k]['controls']
    print(json.dumps(r,ensure_ascii=False,indent=1))

