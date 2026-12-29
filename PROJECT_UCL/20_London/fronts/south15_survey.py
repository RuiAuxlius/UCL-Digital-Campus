"""Scale transfer and independent three-dimensional reprojection for South Gate.
No plan, photograph, raster or web resource needed to build the geometry.
The observations are hand picks, not a rectified orthophotograph.
"""
from pathlib import Path
from math import sin,cos,pi
import numpy as np
import json,sys
from scipy.optimize import least_squares
D=Path(__file__).resolve().parent.parent
T=D/'tests/South15'
# Gower Street: 1924 plan, Fig.117. The crop parameters and scale-bar
# endpoints are in south15.md. Control = centre of Anatomy vestibule.
PLAN={'scale12m':[141.,519.],'jambs':[136.8,181.5],'entrance':881.,'anchor':97.87,
      'front':583.,'rear':97.,'footway':664.}
def transfer():
    a,b=PLAN['scale12m'];l,r=PLAN['jambs'];ppu=(b-a)/12.
    return dict(px_per_m=ppu,clear=(r-l)/ppu,front_to_rear=(PLAN['front']-PLAN['rear'])/ppu,
                width_to_pavement=(PLAN['footway']-PLAN['front'])/ppu,
                centre_x=PLAN['anchor']-(PLAN['entrance']-(l+r)*.5)/ppu)
# Elevation perspective check. Six bays either side of the main door.
def bays():
    obs=np.r_[np.array([754.,862.,987.,1126.,1262.,1411.]),
              np.array([473.,534.,603.,678.,759.,858.,986.])*6630/1610-322]
    j=np.arange(len(obs),dtype=float)
    def at(p,k):
        a,b,c=p
        return (a*k+b)/(1.-c*k)
    p=least_squares(lambda p: at(p,j)-obs,(100.,753.,.01),loss='soft_l1',f_scale=9.).x
    return dict(observed=obs.round(3).tolist(),modelled=at(p,j).round(2).tolist(),gate=float(at(p,-1)),
                pick=650.,old_gate=float(at(p,0)),main=float(at(p,6)))
# Independent camera fit for the dated gate. Hand observations on the 2020
# photograph at 864 by 1152 px. x right, y into the campus, z up (metres).
def observations():
    p=[];uv=[];tags=[]
    def mark(tag,x,y,z,i,j):
        p.append((x,y,z));uv.append((i,j));tags.append(tag)
    def pair(tag,x,y,z,l,r):
        mark(tag,-x,y,z,*l);mark(tag,x,y,z,*r)
    pair('foot',.977,-.127,.036,(241,993),(660,997))
    pair('dado',.977,-.127,.33,(247,937),(658,943))
    pair('jamb',.964,-.112,3.934,(275,252),(621,239))
    pair('architrave',.716,-.068,3.688,(311,288),(586,278))
    pair('tablet',.864,-.078,4.094,(294,216),(603,203))
    pair('crown',1.179,-.212,4.467,(244,159),(648,139))
    pair('oak',.699,.408,.055,(318,964),(588,970))
    pair('oak',.699,.409,2.117,(324,577),(578,570))
    pair('cap',.653,.435,2.277,(331,547),(572,542))
    pair('transom',.72,.204,2.896,(318,441),(580,438))
    pair('light',.586,.183,3.044,(345,411),(557,406))
    pair('light',.586,.183,3.510,(343,326),(554,320))
    for i,(u,v)in enumerate(((369,368),(421,367),(474,366),(527,364))):
        mark('rosette',-.586+(i+.5)*.293,.154,3.277,u,v)
    for i,((a,b),(c,d)) in enumerate((((385,879),(521,879)),((385,756),(518,755)),((387,644),(516,640)))):
        pair('stile',.36,.404,.487+i*.619,(a,b),(c,d))
    mark('hatch',.256,-.81,.052,508,1051)
    mark('hatch',-.447,-1.589,.052,272,1135)
    return np.array(p),np.array(uv),np.array(tags)

def project(t,p):
    x,y,z,w,a,r,f=t
    forward=np.array([sin(w)*cos(a),cos(w)*cos(a),sin(a)])
    right=np.array([cos(w),-sin(w),0.])
    up=np.cross(right,forward)
    delta=p-[x,y,z];Z=delta@forward
    return np.column_stack([432.+f*(delta@(right*cos(r)+up*sin(r)))/Z,
                            576.-f*(delta@(up*cos(r)-right*sin(r)))/Z])
def fit():
    p,uv,tag=observations()
    keep=~np.isin(tag,['hatch','cap','rosette','stile'])
    # 25 mm full-frame equivalent in the source EXIF, 4:3 image.
    # Diagonal field preserved. Use it to remove the depth / focal-length
    # ambiguity of a nearly planar facade solve.
    f=25.*np.hypot(864,1152)/np.hypot(24.,36.)
    def resid(t):return (project(np.r_[t,f],p[keep])-uv[keep]).ravel()
    r=least_squares(resid,[0.,-3.82,1.58,0.,.10,-.017],
        bounds=([-1.,-8.,.9,-.7,-.14,-.09],[1.,-2.,2.4,.7,.58,.09]),loss='soft_l1',f_scale=5.)
    v=project(np.r_[r.x,f],p);e=v-uv
    errors={name:np.mean(e[tag==name],axis=0).round(2).tolist() for name in sorted(set(tag))}
    return dict(model=np.r_[r.x,f].tolist(),residuals=errors,n_fit=int(keep.sum()),
                intrinsics='single pinhole, centred principal point, no distortion, f in 864px portrait width via source EXIF',
                fit_rms=float(np.sqrt(np.mean(np.sum(e[keep]**2,axis=1)))),
                holdout_rms=float(np.sqrt(np.mean(np.sum(e[~keep]**2,axis=1)))),
                points=[(str(t),a.tolist(),b.tolist(),c.round(2).tolist())for t,a,b,c in zip(tag,p,uv,v)])
def height():
    sys.path.insert(0,str(D/'survey'))
    import topography as t
    box={'gate_link':(73.813,75.588,-63.722,-58.263),'open_walk':(73.75,75.707,-46.14,-30.696),'west_plant':(70.94,72.83,-45.317,-31.163),
         'low_wing':(78.474,93.873,-46.932,-29.994),'main_range':(79.649,91.921,-62.667,-51.442)}
    out={}
    for n,(x0,x1,y0,y1) in box.items():
        xs,ys=np.meshgrid(np.arange(x0,x1,.292),np.arange(y0,y1,.292))
        e,f=t.en(xs,ys);pairs=np.unique(np.floor(np.column_stack((e.ravel(),f.ravel()))),axis=0).astype(int)
        u=pairs[:,0]-528120;v=183800-1-pairs[:,1]
        h=t.DSM[v,u]-t.DTM[v,u]
        out[n]={'bounds':[x0,x1,y0,y1],'cells':len(h),'p10_p50_p90':np.percentile(h,[10,50,90]).round(3).tolist()}
    return out
if __name__=='__main__':
    r=dict(plan=transfer(),bays=bays(),fit=fit(),height=height())
    T.mkdir(exist_ok=True)
    (T/'survey.json').write_text(json.dumps(r,indent=1)+'\n')
    del r['fit']['points'];print(json.dumps(r,indent=1))

