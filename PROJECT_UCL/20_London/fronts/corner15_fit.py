"""Cross-check a planar ironwork fit using the corner of each flanking building.
Camera 0 sees the wall returns clearly. Camera 1 sees only the east return.
The carriageway node and the midpoint between the actual iron posts need
not coincide. Coordinates are in the OSM node frame of lane15_parts.py.
"""
import math, numpy as np
from scipy.optimize import least_squares
# Control reads in the 705 px-wide whole frame of the engineering photograph.
# Lowest louvre, tiled southwest reveal and house corner beside the kerb.
CASSETTE=[(-4.243,-1.825,.026),(-4.243,-1.825,3.968),
          (4.994,-2.017,.053),(4.994,-2.017,3.576),(-3.71,-2.515,4.09)]
FULL=[(386,441),(382,308),(611,435),(607,330),(428,301)]
RIGHT=[(5.009,-.009,.073),(5.009,-.009,3.371),(4.99,-2.003,.112)]
OTHER=[(776,620),(786,268),(849,624)]
def anchored(f,opening=3.3):
 pri=f.recover(opening)
 u0=[*list(pri['elevation_m'].values())[:9],*pri['fits'][0]['camera'],*pri['fits'][1]['camera'],.74,-1.21,.094]
 fw,fh,ox,oy,cw,ch,width=f.GRIDS[0]
 exif=25*math.hypot(fw,fh)/math.hypot(36,24)
 uv=[(np.array(FULL)*fw/705-[ox,oy])*width/cw,np.asarray(OTHER)]
 dims=['clearance_to_centres','top','eaves','lantern_base','table','tie_low','tie_high','spike_foot','spike_tip']
 def tilt(u):
  x,y,r=u[-3:];a,b=math.cos(r),math.sin(r)
  return np.array(f.landmarks(u[:9],opening))@[[a,b,0],[-b,a,0],[0,0,1]]+[x,y,0]
 def lines(u):
  points=tilt(u)
  for j,k in enumerate((9,16)):
   c=u[k:k+7];a=f.project(j,c,points)
   b=f.project(j,c,[CASSETTE,RIGHT][j])
   yield a,a-f.MEASURE[j],b,b-uv[j]
 def loss(u):
  out=[]
  for j,(_,d,b,side)in enumerate(lines(u)):
   d[[0,5]]*=.49;d[10:12]*=.651
   out.extend(d.ravel())
   out.extend((side*([.65,.412] if j==0 else [.39,.293])).ravel())
   x,y,z,h,p,r,l=u[9+7*j:16+7*j]
   out.extend([(l-[exif,4280][j])/[16.,79.][j],(z-1.63)*58,r*219])
  out.extend([(u[0]-.92)*35,(u[3]-u[4]-.309)*24,u[23]*9.,u[24]*6.9,u[25]*91.])
  return out
 # The small east post must fit between the lamp and No.35. Leave the
 # pedestrian gate on the western edge and preserve the opening for traffic.
 sol=least_squares(loss,u0,bounds=([-np.inf]*23+[-.28,-1.99,-.058],[np.inf]*23+[.98,.27,.185]),
                   loss='soft_l1',f_scale=9.,ftol=2.e-7,max_nfev=180)
 assert sol.success,sol.message
 u=sol.x
 def rms(x):return float(np.mean((x*x).sum(axis=1))**.5)
 stats=[]
 for j,(a,d,c,s) in enumerate(lines(u)):
  cam=u[9+7*j:16+7*j];initial=f.project(j,np.array(pri['fits'][j]['camera']),[CASSETTE,RIGHT][j])
  stats.append(dict(photo=f.SOURCES[j],grid=list(f.GRIDS[j]),camera=cam.tolist(),
      lens_equiv_mm=cam[-1]*36/f.GRIDS[j][0],rms_px=round(rms(d),4),
      median_px=round(float(np.median(np.linalg.norm(d,axis=1))),4),reprojected=a.round(6).tolist(),
      corners=[CASSETTE,RIGHT][j],corner_picks=uv[j].round(4).tolist(),
      corner_reprojected=c.round(4).tolist(),corner_rms_px=round(rms(s),4),
      prior_corner_rms_px=round(rms(initial-uv[j]),4),prior_post_rms_px=pri['fits'][j]['rms_px']))
 dim=dict(zip(dims,u[:9].round(5).tolist()))
 dim['centres']=dim['clearance_to_centres']+opening
 return dict(opening_m=opening,elevation_m=dim,offset=u[-3:].tolist(),reference_points=tilt(u).tolist(),
  fits=stats,exif_reference=dict(diagonal_equivalent_mm=25,pinhole_pixels=exif),
  assumptions='Site corners are approximate. Offset is east, north and rotation from the mapping node, not a change to the OSM street. Reported residuals use the two working crop grids.')
if __name__=='__main__':
 import lantern_fit as f
 out=anchored(f)
 print(out['offset'],out['elevation_m'])
 for row in out['fits']:print(np.round(row['camera'],3),'rms / posts and corners',row['rms_px'],row['corner_rms_px'],'prior',row['prior_corner_rms_px'])
