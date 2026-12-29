"""Extract only the two slips and their nine riser lines per side. No rendering.
Input from the C8 study. Run with numpy and pypdfium2. All photos stay local.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
import pypdfium2 as pf
T=Path(__file__).resolve().parent
D=T.parents[1]
sys.path.insert(0,str(D/'tools'))
import chamber_profile16 as ref
sheet=D/'tests/Before15/circle16.pdf'
expected='cc3055c2195c7a6a5442f391a2aaf62ef2a4592a0e49e0a4f56c9345ec35aef2'
assert hashlib.sha256(sheet.read_bytes()).hexdigest()==expected
ref.p=pf.PdfDocument(sheet)
g,_,_,_=ref.lineTable(5)
assert np.allclose([ref.X,ref.Y],[1202.04,912.24]) and g.shape==(8612,2,2)
from collections import defaultdict
def chains(g):
 h=defaultdict(list);e=defaultdict(list)
 for t in g.round(5):
  a,b=sorted(t.tolist(),key=lambda z:z[1])
  dx,dy=np.subtract(b,a);w=np.hypot(dx,dy);x,y=np.mean(t,axis=0)
  if not(-9.1<x<-4.5 and -8.65<y<-.6 and .055<w<.53 and 0<dy and abs(dx)<1.56*dy):continue
  a,b=tuple(a),tuple(b)
  if b not in h[a]:h[a].append(b);e[b].append(a)
 def extend(a,path):
  path=path+[a]
  if not h[a]:
   yield path
  else:
   for b in h[a]:
    yield from extend(b,path)
 starts=[a for a in h if not e[a]]
 for st in starts:
  for p in extend(st,[]):
   if len(p)>3:yield np.array(p)

# Approximate endpoints to disambiguate closely spaced linework. Find the
# actual vector, irrespective of its original direction, and report its index.
left=[
[[-8.3016,-7.6708,-6.9977,-7.3533],[-8.3651,-7.3999,-7.057,-7.0781],[-8.4201,-7.1247,-7.1035,-6.803]],
[[-8.5471,-4.7667,-7.3364,-4.9361],[-8.5005,-4.4916,-7.2856,-4.6609],[-8.4455,-4.2206,-7.2221,-4.39]],
[[-7.3448,-2.1886,-6.6887,-2.5612],[-7.2009,-1.9516,-6.5278,-2.3283],[-7.0443,-1.7103,-6.3585,-2.0955]]]
right=[
[[8.31,-7.6496,6.9935,-7.3491],[8.3693,-7.3787,7.0485,-7.0739],[8.5217,-7.1247,7.0908,-6.7945]],
[[8.5513,-4.7794,7.3194,-4.9488],[8.5048,-4.5043,7.2686,-4.6736],[8.4497,-4.2291,7.2094,-4.3984]],
[[7.3321,-2.1844,6.7014,-2.5527],[7.1882,-1.9431,6.549,-2.3199],[7.0316,-1.7103,6.3881,-2.0913]]]
def find(a):
 target=np.array(a).reshape(2,2)
 score=np.array([np.linalg.norm(g[:,::i]-target,axis=(1,2)) for i in (1,-1)])
 j,k=np.unravel_index(score.argmin(),score.shape)
 assert score[j,k]<.0002,(a,score[j,k])
 return g[k,::1 if not j else -1],int(k)
def edges(q):
 q=np.array(q)
 return [find([a,b])[1] for a,b in zip(q,q[1:])]
def tolist(a):return np.array(a).round(5).tolist()
def digit(q):
 return {'xy':tolist(q),'page5_segments':edges(q)}
def runs(seq):
 lines,indices=zip(*(find(q) for q in seq))
 a=np.array(lines)
 r=a[1,1]-a[1,0]
 n=np.array([-r[1],r[0]])/np.linalg.norm(r)
 if n[1]<0:n*=-1
 pitch=np.diff(a.mean(axis=1)@n)
 assert np.all((pitch>.27)&(pitch<.29)),pitch
 return {'outside_to_inside_xy':tolist(a),'page5_segments':indices,'descent_direction_xy':tolist(n),'downstage_direction_xy':tolist(n),
 'tread_pitch_m':tolist(pitch),'span_m':tolist(np.linalg.norm(a[:,1]-a[:,0],axis=1))}
def trace(sign):
 # The index applies only to this specific hash and the filter above.
 g1=g*[-sign,1.]
 q=[curve*[-sign,1.] for curve in chains(g1)]
 if sign<0:
  sides=[50,53,51];backs=[6,16,18];wall=46;starts=left
 else:
  sides=[49,46,48];backs=[7,4,2];wall=43;starts=right
 out={'wall':digit(q[wall]),'platforms':[]}
 for j,k in enumerate(sides):
  a=q[k];b=q[backs[j]];datum=digit(b)
  # A dimension break on the positive-X return interrupts this curve.
  # Keep the break visible in the data. A single short chord bridges it.
  if j==1 and sign>0:
   parts=[[7.3491,-5.1096,7.3237,-4.9572],[7.3237,-4.9572,7.2644,-4.6567],[7.2644,-4.6567,7.2305,-4.5127],[7.2009,-4.3942,7.1924,-4.3603]]
   short=[find(i)[0]for i in parts]
   b=np.vstack([short[0],short[1][1],short[2][1],short[3][0],b])
   datum={'xy':tolist(b),'page5_segments':[find(i)[1] for i in parts[:3]]+[None,find(parts[-1])[1]]+edges(q[backs[j]]),
    'bridged_pair_0based':[3,4],'bridge_m':round(float(np.linalg.norm(b[4]-b[3])),4)}
  assert np.all(np.diff(a[:,1])>0)and np.all(np.diff(b[:,1])>0)
  out['platforms'].append({'group':j+1,'fascia':digit(a),'floor_return':datum,'stairs':runs(starts[j]),
  'arc_length_m':round(float(np.linalg.norm(np.diff(a,axis=0),axis=1).sum()),5),
  'inferred_chairs':2 if j!=2 else 0})
 return out
spec={'source':'https://registers.camden.gov.uk/RegisterFiles/Licensing/CC/PREMISES%20LICENCE/BLOOMSBURY%20THEATRE/Current%20Plans.pdf#page=5',
 'pdf':str(sheet.relative_to(D)),'sha256':expected,'date':2018,'scale':'1:100 A1',
 'units':'m','basis_rotated_pdf_points':[ref.X,ref.Y],'m_per_pdf_point':ref.K,
 'world_origin_m':[-2.018,75.457,0],'axis':'Positive y towards stage. Add origin to each point. Negative X is the side seen opposite the camera on Visual Story page 8.',
 'extraction':'PDF paths through tools/chamber_profile16.py lineTable(5), indices are zero-based. Each chord follows original vertices. Null denotes a local bridge. Sheet scale and linework limit accuracy despite five decimal places.',
 'interpretation':'Three successive fascia curves, their inner floor returns and a curved wall line. Geometry roles inferred from plan context and page 8. Stair lines are ordered from circle to stage, endpoints from outside toward centre. Read descent_direction_xy as the unit vector toward the next lower platform (+Y). The older key downstage_direction_xy is a compatibility alias for the same vector. Riser heights do not appear on these lines.',
 'datum':{'circle_mm':31884,'circle_z_m':6.748,'back_mm':34139,'back_z_m':9.003,'subtract_m':25.136},
 'negative_x':trace(-1),'positive_x':trace(1)}
if __name__=='__main__':
 (T/'Slips.json').write_text(json.dumps(spec,indent=2)+'\n')
 for side in ['negative_x','positive_x']:
  print(side,[(c['arc_length_m'],c['stairs']['tread_pitch_m'])for c in spec[side]['platforms']])

