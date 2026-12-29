"""Photo estimates for the negative-X return, in the unchanged C8 coordinates.
Run with the project venv, offline, after plan17.py. No scene writer.
The camera matrix convention matches fronts/rays16.py. No EXIF assumptions.
"""
from axis import T,D,s,old,points,matrix,project
import json,hashlib
import numpy as np
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for data in iter(lambda:f.read(1024*1024),b''):h.update(data)
 return h.hexdigest()
def clip(a,k=5):return np.asarray(a).round(k).tolist()
def rms(a):return round(float(np.mean(np.square(a))**.5),3)
from scipy.optimize import least_squares
def E():
 q=next(q for t,l,c,q in s.seating() if t=='Circle'and c>1 and l=='E')
 a,b,z,r=q[-1];eye=s.F(a,b,r);return old(eye.p(-.273,0,z+.422))
ledges=json.loads((T/'Slips.json').read_text())['negative_x']['platforms']
line=np.array([t['fascia']['xy'][i]+[s.U+.844]for j,t in enumerate(ledges,1)for i in (0,-1)])
mid=np.array([[471,320],[553,311],[555,329],[648,324],[649,341],[736,342]],float)
rail=np.array([[460,301],[428,307],[378,320],[343,337],[321,355],[310,372],[308,391],[316,411], [458,502],[518,524],[612,553],[702,576],[790,593],[897,608],[974,617],[1068,622]],float)
def arc(t,o,h):
 x,y=s.front(t);a,b=s.front(max(-1.,t-.002));c,d=s.front(min(1.,t+.002))
 z=np.hypot(c-a,d-b)
 return [x-o*(d-b)/z,y+o*(c-a)/z,s.U+h]
def arcpts(o=0,h=.835):return np.array([arc(t,o,h) for t in np.linspace(-1,1,127)])
pts3d=arcpts()
def errors(p):
 q=project(p,pts3d);a=q[:-1,None,:]-rail[None,:,:];b=np.diff(q,axis=0)[:,None,:]
 u=np.clip(-(a*b).sum(2)/(b*b).sum(2),0.,1.)
 return np.min(((a+b*u[:,:,None])**2).sum(2),axis=0)**.5
def controls():
 # F(-.248).turn(-pi/2) followed by the .025 m shield offset in C8.
 G=[t for t in points() if t[0].startswith(('head 0','pull 0'))]
 for letter,u,v in [('A',274,464),('B',184,427),('C',76,386)]:
  a,b,z,r=next(q[-1] for t,l,c,q in s.seating() if t=='Circle' and c==1 and l==letter)
  G.append((letter+' shield',old(s.F(a,b,r).p(-.273,0,z+.422)),[u,v],1.))
 return G
def solve(useE=0,useR=1,useS=1):
 G=controls()
 G.append(('E1',E(),[296,642],useE))
 xyz=np.array([g[1]for g in G]);uv=np.array([g[2]for g in G]);weight=np.array([g[3]for g in G])
 ini=np.array([7.97,-13.46,10.47,2.52,-.325,0.,761.,540.,407.])
 sigma=[.86,.96,.34,.29,.26,.018,117.,33.,58.]
 def model(u):return ini+sigma*u
 def cost(u):
  p=model(u)
  pred=project(p,xyz)
  z=project(p,line)-mid
  return np.r_[((pred-uv)*weight[:,None]/5.).ravel(),z[:,0]*useS/6.,errors(p)*useR/5. if useR else 0.,u]
 out=least_squares(cost,np.zeros_like(ini),loss='soft_l1',f_scale=2.,ftol=1.e-9,bounds=(-3,3),max_nfev=200)
 p=model(out.x)
 assert out.success
 return p
def z_at_v(p,x,y,v):
 a=matrix(*p[3:6]);d=np.array([x-p[0],y-p[1],0]) @ a
 b=(v-p[8])/p[6]
 return p[2]+(b*d[2]-d[1])/(a[2,1]-b*a[2,2])
sobs=[[[320,332,362,375],[311,323,350,364]],[[329,340,365,378],[324,336,362,375]],[[341,353,378,390],[342,354,379,391]]]

source_root='https://www.bloomsburytheatre.com/sites/default/files/'
story=source_root+'2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf'
seat=source_root+'2026-05/Our%20Seats.pdf'
# These hashes are from the original local measurements. Coordinates below
# are sufficient to repeat the fit when a source kit omits photographs.
digests={
 'tests/we_story.pdf':'de14db91d8d84f4e214d87ebf624d42b8e36b52b59e5c871f40dda25fda11e4e',
 'tests/Theatre16-VS-08-115.jpg':'94c412a25e6ae21cf28a27e01bf4b7243bfc767025431722c1107e626bbf7d99',
 'tests/Theatre16-VS-07-104.jpg':'746aca2da23b790f94f1b59077a75f7edee0d4ac2eae6e6b11a6a1ed33a46790',
 'tests/HouseReview17/Our-Seats.pdf':'f0967f93ad9099d9b14f8d3f3832520da190bb845a752d8b23fd1956fe3a5713',
 'tests/Before15/circle16.pdf':'cc3055c2195c7a6a5442f391a2aaf62ef2a4592a0e49e0a4f56c9345ec35aef2'}
def source(file,url):
 path=D/file
 if path.exists() and sha(path)!=digests[file]:
  raise ValueError('Reference has changed. Check the original control marks for '+file)
 return dict(path=file,sha256=digests[file],url=url)
sources=[source('tests/we_story.pdf',story),
 source('tests/Theatre16-VS-08-115.jpg',story+'#page=8'),
 source('tests/Theatre16-VS-07-104.jpg',story+'#page=7'),
 source('tests/HouseReview17/Our-Seats.pdf',seat),
 source('tests/Before15/circle16.pdf',json.loads((T/'Slips.json').read_text())['source'])]
origin=np.array([s.CX,s.CY,0.])
obs=np.array(sobs).reshape(6,4)
labels=['brass rail','gold cap','pin light level','lower walnut edge']
h0=np.array([.844,.6635,.172,-.228])
def recover(p):
 return np.array([[z_at_v(p,x,y,v)for v in row]for (x,y,_),row in zip(line,obs)])
def vertical(p):
 # The four observed features have *independent* unknown offsets from the floor.
 # The block-to-block decline in level is the common slope across all of them.
 # First group absolute height is anchored only by C8's rail-to-floor estimate.
 z=recover(p)
 blocks=z.reshape(3,2,4).mean(1)
 delta=blocks[:-1]-blocks[1:]
 group_pitch=float(np.mean(delta))
 chosen=np.arange(1,4)*.42
 floors=s.U-chosen
 zfloor=np.repeat(floors,2)
 recovered=blocks-floors[:,None]
 curves=[]
 modified=[];flat=[]
 for j,((x,y,_),v)in enumerate(zip(line,obs)):
  before=project(p,[[x,y,s.U+h]for h in h0])[:,1]
  after=project(p,[[x,y,zfloor[j]+h]for h in h0])[:,1]
  modified.extend(after-v);flat.extend(before-v)
  curves.append(dict(group=j//2+1,edge='start' if not j%2 else 'end',
     xy=clip([x,y]),u=mid[j,0],v=clip(v),z_from_v_m=clip(z[j]),v_C8_flat_at_new_xy=clip(before,2),
     v_with_steps=clip(after,2),residual_after_px=clip(after-v,2)))
 perstep=[]
 for j in range(3):
  perstep.append(dict(group=j+1,nominal_z_m=round(floors[j],3),tread_z_after_each_step_m=clip(s.U-(j*3+np.arange(1,4))*.14,3),
   level_drop_m=round(chosen[j],3),mean_recovered_feature_z_m=clip(blocks[j],4)))
 return dict(observed_features_in_order=labels,base_z_m=s.U,
  method='Six photographed fascia endpoints on the negative-X return. Heights come from v at plan XY and a calibrated pinhole view. The camera fit uses only horizontal u of these points. The sampled lamp line is extrapolated from three or four dots per block. These vertical marks may vary by about 2-4 px. They are photographic estimates.',
  limitations='A single perspective does not resolve absolute deck height and rail height independently. Assume existing C8 0.844 m rail. The drawing shows three flights with three riser lines each. Constant steps and the first drop are modelling choices. Applies to the opposite side by inference. Feature offsets use one face XY for all four features, ignoring small construction offsets.',
  profile_estimates=curves,group_mean_drops_by_feature_m=clip(delta,4),
  mean_drop_between_platforms_m=round(group_pitch,4),mean_riser_if_three_equal_m=round(group_pitch/3,4),
  drops_from_existing_rail_height_m=clip(s.U+h0[0]-blocks[:,0],4),
  recommended_platforms=perstep,adopted_riser_m=.14,
  previous_local_feature_heights_m=clip(h0),inferred_relative_to_adopted_floors_m=clip(recovered,4),
  median_relative_to_adopted_floors_m=clip(np.median(recovered,axis=0),4),
  rms_px_24_v_flat=rms(flat),rms_px_24_v_dropped=rms(modified),rms_px_6_rail_dropped=rms(modified[::4]))
def calibration(p,weight):
 control=[]
 G=controls()+[('E shield, first foreground arm',E(),[296,642],weight)]
 for name,xyz,uv,w in G:
  m=project(p,[xyz])[0]
  control.append(dict(name=name,xyz_local_m=clip(xyz),xy_photo_px=uv,projected_px=clip(m,2),
   error_px=round(float(np.linalg.norm(m-uv)),3),weight=w))
 rms_primary=rms([g['error_px']for g in control[:-1]])
 a=matrix(*p[3:6])
 q=p.copy();q[:3]+=origin
 return dict(size=[1080,810],eye=clip(q[:3],8),basis=clip(a,10),focal_px=round(q[6],5),principal=clip(q[7:9],4),
  sensor_width_mm=36.,lens=round(q[6]*36/1080,6),shift=clip([.5-q[7]/1080,(q[8]-405)/1080],8),
  q_local=clip(p,10),q_world=clip(q,10),target_at_12m_world=clip(q[:3]-a[:,2]*12),
  controls=control,door_and_ABC_rmse_px=rms_primary,
  edge_u_observed=clip(mid[:,0]),edge_u_fit_undropped=clip(project(p,line)[:,0],3),
  edge_u_rmse_px=rms((project(p,line)-mid)[:,0]),rail_photo_px=clip(rail),
  unsigned_rail_trace_residuals_px=clip(errors(p),3),rail_curve_rmse_px=rms(errors(p)),
  revised_slip_top_v_differences_px=clip(project(p,line-np.repeat([.42,.84,1.26],2)[:,None]*[0,0,1])[:,1]-mid[:,1],2))
def guard(p):
 mark=np.array([[334,390],[416,447]])
 def fit(x):
  w,y,h=x
  return (project(p,[[X,s.yfront(X)+y,s.U+h] for X in [-w,w]])-mark).ravel()
 fit0=least_squares(fit,[1.13,.205,1.035])
 proposal=[1.15,.211,1.02]
 return dict(observed_ends_px=mark.tolist(),parameters=['half_width','offset_positive_y','height_above_U'],
  least_squares_m=clip(fit0.x,3),least_squares_residuals_px=clip(fit0.fun,2),
  proposed_m=proposal,proposed_residuals_px=clip(fit(proposal),2),
  note='Centre of the horseshoe only. The short raised brass guard projects beyond the adjacent railing and returns via bent end tubes. The 2018 plan has detail breaks near x=±1.11 m. A 2-point fit constrains only an approximate symmetrical return.')
def write():
 global pts3d
 p=solve();movie=solve(.72)
 p0=calibration(p,0.);p1=calibration(movie,.72)
 checks=[]
 for o in [-.10,-.20]:
  pts3d=arcpts(o)
  v=solve();r=vertical(v)
  checks.append(dict(assumed_main_rail_inset_m=-o,q_local=clip(v,6),rail_px=rms(errors(v)),
    estimated_drop_m=r['mean_drop_between_platforms_m'],estimate_first_floor_drop_m=r['drops_from_existing_rail_height_m'][0]))
 pts3d=arcpts()
 summary=dict(title='Bloomsbury Theatre • Circle E, aisle looking across to the opposite slips',sources=sources,origin_m=clip(origin),
   convention='q = [x,y,z,azimuth,pitch,roll,f_px,cx,cy] per fronts/rays16.py. Basis columns are right, up, back. Pixel origin top left. Horizontal fit. For Blender use eye (world), basis, lens and shift. 3840 x 2880 preserves the framing.',
   method='Robust least squares with soft priors in circle17.py. Six XY controls from the nearest stalls door and three opposite row letters, 16 shortest distances to the visible outside brass rail, six horizontal coordinates of the slip ends. No vertical slip measurement in the solve. Model dimensions are estimated too. Reprojection residuals quantify photographic agreement only.',
   usage='Use architecture for measuring the return. It leaves the foreground E plate displaced. Use composition for the existing 13-seat half-block if the E seat is in shot. This gives more weight to the foreground at some cost to the opposite ABC markers. Do not change seat counts from one photo.',
   architecture=p0,composition=p1,central_guard=guard(p),sensitivity_to_main_rail_inset=checks)
 (T/'CircleCamera.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
 vv=vertical(p)
 (T/'Drops.json').write_text(json.dumps(vv,indent=2,ensure_ascii=False)+'\n')
 print(p0['eye'],p0['lens'],p0['shift'],p0['door_and_ABC_rmse_px'],p0['rail_curve_rmse_px'])
 print(p1['eye'],p1['lens'],p1['shift'],p1['door_and_ABC_rmse_px'],p1['rail_curve_rmse_px'])
 print(vv['mean_drop_between_platforms_m'],vv['rms_px_24_v_flat'],vv['rms_px_24_v_dropped'],vv['rms_px_6_rail_dropped'])
 print(vv['median_relative_to_adopted_floors_m'])
 print(summary['central_guard'])
if __name__=='__main__':write()

