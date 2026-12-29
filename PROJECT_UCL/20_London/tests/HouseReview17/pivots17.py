from circle17 import *
P=np.array(json.loads((T/'CircleCamera.json').read_text())['architecture']['q_local'])
plan=json.loads((T/'Slips.json').read_text())
def distance(a,F):
 xy=np.asarray(F);r=xy[1:]-xy[:-1]
 t=np.clip(((a-xy[:-1])*r).sum(1)/(r*r).sum(1),0,1)
 return np.linalg.norm(xy[:-1]+t[:,None]*r-a,axis=1).min()
def test(A,sg=-1,verbose=False):
 Q=plan['negative_x' if sg<0 else 'positive_x']
 ret=[]
 for j,(a,b) in enumerate(A):
  idx=j//2;f=Q['platforms'][idx]
  lower,upper=f['stairs'],Q['platforms'][idx+1]['stairs']
  q=np.array([a*sg,b]);angle=[1.3,1.41,1.56,1.67][j]
  F=s.F(*q,np.pi+sg*angle)
  d=[np.dot(q-lower['outside_to_inside_xy'][-1][0],lower['descent_direction_xy']),np.dot(upper['outside_to_inside_xy'][0][0]-q,upper['descent_direction_xy']),
  distance(q,f['floor_return']['xy']),distance(q,Q['wall']['xy'])]
  pillar=s.U-.42*(idx+1)
  c=F.p(0,-.192,pillar+.91)
  uv=project(P,[c])[0]
  out=dict(xyz_local_m=clip([*q,pillar]),angle_rad=round(float(F.a),4),centre_clearance=clip(d,3),image_top=clip(uv,1),seat_top_m=clip(c,3))
  if verbose:print(j,clip(d,2),clip(uv,1))
  ret.append(out)
 return ret
A=[[7.635,-6.319],[7.611,-5.643],[7.45,-3.781],[7.116,-2.974]]

def oldseat(sign):
 out=[]
 for tag,letter,c,S in s.seating():
  if tag!='Lower slips':continue
  a=sorted([old(q[:3]) for q in S if sign*(q[0]-s.CX)>0],key=lambda q:q[1])
  out.extend([[abs(q[0]),q[1]]for q in a])
 return out
def run():
 refs=np.array([[476,313],[505,309],[581,319],[617,318]])
 sides={}
 for name,sign in [('negative_x',-1),('positive_x',1)]:
  before=test(oldseat(sign),sign);proposed=test(A,sign)
  def metrics(seats):
   xyz=np.array([x['xyz_local_m'] for x in seats])
   res=np.array([x['centre_clearance']for x in seats])
   # Bounds on the pivot centres only. Check the actual chairs in 3D.
   return dict(min_centre_spacing_m=round(float(np.linalg.norm(np.diff(xyz,axis=0),axis=1).min()),3),
    nearest_riser_m=float(res[:,:2].min()),nearest_front_m=float(res[:,2].min()),nearest_wall_m=float(res[:,3].min()))
  sides[name]=dict(seats=proposed,old_clearance=metrics(before),proposed_clearance=metrics(proposed))
  if sign==-1:
   xy=np.array([x['image_top'] for x in proposed])
   sides[name].update(photo_back_top_xy_px=clip(refs),photo_residuals_px=clip(xy-refs,1))
  else:
   for seat in proposed:del seat['image_top']
  print(name,metrics(before),metrics(proposed))
 doc=dict(source=sources[1],seat_guide=sources[3],plan=sources[-1],
  role='Four optional swivel pivots per side. Approximate photo-based locations, relative to the C8 origin. The lower pair is closer to the stage. The terminal platform is left clear as on the photograph.',
  basis='Fit to the top centres of four red backs on page 8. Existing y coordinates on the second group would leave one pivot near a stair edge. No stair width or clearance certification is implied.',
  clearance_order=['distance to last riser of this group','distance to next first riser','distance to floor return','distance to wall'],
  hardware='Round foot, single pedestal and outer cheek panels, see Our Seats page 2. Rotation is a visual estimate.',
  **sides)
 (T/'Pivots.json').write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
 print(doc['negative_x']['photo_residuals_px'])
if __name__=='__main__':run()
