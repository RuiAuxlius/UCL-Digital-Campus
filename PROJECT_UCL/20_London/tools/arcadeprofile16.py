"""Estimate the inner arcade from a historic event photograph.

Source grid: 498 x 332 UCL Laws (2015). Treat the stone datum, depth of
each side aisle, outer window pitch, and rectangular pier locations as
fixed, inherited from the Wilkins model. Do not fit the old event props.
The left side of the photo contains two distinct layers of curved openings.
Compare projected edges in one camera. This cannot identify structural
construction, date every alteration, or measure the hidden bays.
"""
from pathlib import Path
import json,hashlib,math,argparse
from PIL import Image
import numpy as np
from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1];F=D/'fronts'
REC=F/'bentham16_arc.json'
ORIGINAL=D/'tests/Bentham16/dinner.jpg'
PUBLIC='https://www.flickr.com/photos/ucllaws/16801208725'
MAP='https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=109'
MODERN='https://www.east2046.com/2026-ucl-market'
Z=1.228;END=54.694;ENTRY=38.465
PITCH=31.83/8
WINS=39.43+PITCH*np.arange(.5,4.5)
PIERS=np.array([39.136,42.882,46.632,50.326,54.107])
X=-6.521
CORNICE=4.399
R=.573
BAYS=np.stack([PIERS[:-1]+R,PIERS[1:]-R],axis=1)
# Observed edge samples. Avoid the dishes, a temporary screen, heads and
# the partly blown-out junction of the rear wall and ceiling.
EDGES=np.array([[49,36],[54,28],[63,20],[75,15],[86,13.6],[95,16.8],[101,20.5],
 [107,25],[112,31],[116,38.5],[119,47.1],[154.1,50],[156,40],[162.5,32],[169.5,28],[178,26.8]],float)
CHECK=[1,4,7,9,12,14]
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def basis(q):
 a,b,c=q[3:6]
 cos=math.cos;sin=math.sin
 f=np.array((cos(a)*cos(b),sin(a)*cos(b),sin(b)))
 r=np.array((sin(a),-cos(a),0))
 u=np.cross(r,f)
 return np.stack([r*cos(c)+u*sin(c),u*cos(c)-r*sin(c),-f],axis=1)
def project(q,v):
 rel=(v-q[:3])@basis(q)
 assert rel[:,2].max()<-.1
 return rel[:,:2]*[-q[6],q[6]]/rel[:,2,None]+q[7:9]
def targets():
 # Impost, fan rail and adjacent horizontal bars at the main plane of the
 # window mullions. The second upright of the far bay is partly occluded.
 rows=[]
 def add(j,y,h,u,v,w):
  rows.append([[-11.79,WINS[j]+y,h],[u,v],w])
 for j,s,x,x2,k in [(1,1,77.9,79.8,66.2),(2,-1,101.8,102.7,112.2)]:
  add(j,s*1.33,2.748,x,66,1.45)
  add(j,s*1.33,1.986,x2,82,1.75)
  add(j,s*.815,2.748,k,66.1,1.6)
 add(3,0,4.072,184,44.5,2.95)
 add(3,0,3.563,184.5,51,2.41)
 return [np.array(t)for t in zip(*rows)]
def edge(q,n,i):
 a,b=BAYS[i];y0=(a+b)*.5;rad=(b-a)*.5
 t=np.linspace(0,np.pi,n)
 return project(q,np.stack((np.full(n,X),y0-rad*np.cos(t),q[9]+q[10]*np.sin(t)),axis=1))
def remaining(v,pixels):
 # Signed point-to-segment distances on the model contour.
 a=v[:-1];d=np.diff(v,axis=0);t=pixels[:,None,:]-a[None,:,:]
 frac=np.clip((t*d).sum(-1)/(d*d).sum(-1),0,1)
 dif=t-frac[:,:,None]*d;dr=(dif*dif).sum(-1)
 k=np.argmin(dr,axis=1);r=np.arange(len(k))
 return dif[r,k]
def residual(q,old=False,a=EDGES):
 def curve(i):
  left,right=BAYS[i]
  if old:return project(q,np.array([[X,left,1.21],[X,left,CORNICE],[X,right,CORNICE],[X,right,1.21]]))
  return np.vstack([project(q,np.array([[X,left,1.21]])),edge(q,121,i),project(q,np.array([[X,right,1.21]]))])
 return np.r_[remaining(curve(2),a[:11]),remaining(curve(3),a[11:])]
def solve():
 # Broad priors on pitch and field of view. The optical centre may shift
 # slightly to account for the published crop. No radial correction.
 q0=np.array([3.88,46.4,1.62,2.51,-.24,0.,288.,249.,166.,3.055,1.225])
 span=np.array([3.36,4.15,.245,.37,.127,.042,81.,5.,5.,.145,.141])
 lo=[-1.,39.,1.17,1.99,-.44,-.106,174.,236.,150.,2.825,1.02]
 hi=[6.0,53.9,2.1,2.99,-.029,.106,480.,262.,182.,3.23,1.455]
 v,p,w=targets();fit=np.delete(np.arange(len(EDGES)),CHECK)
 def cost(q):
  arcs=residual(q)[fit]
  wind=(project(q,v)-p)/w[:,None]
  cornice=project(q,np.asarray([[X,END,4.744]]))[0]
  b=np.maximum(q[9]+q[10]-4.355,0)/.006
  return np.r_[arcs.flatten()/1.69,wind.flatten(),(cornice-[229,25])/[5.,6.],(q-q0)/span,b]
 sol=least_squares(cost,q0,bounds=(lo,hi),ftol=1.e-11,xtol=1.e-11,max_nfev=240)
 assert sol.success
 q=sol.x
 if ORIGINAL.exists():
  with Image.open(ORIGINAL)as source:assert source.size==(498,332)
 q[9:]=np.round(q[9:]*200.)/200.
 assert 4.105<q[9]+q[10]<4.38
 def stats(m):
  a=np.linalg.norm(m,axis=1)
  return dict(n=len(a),rms=round(float((a@a/len(a))**.5),3),median=round(float(np.median(a)),3),max=round(float(a.max()),3))
 def pack(old):
  z=residual(q,old)
  return dict(fit=stats(z[fit]),check=stats(z[CHECK]),error=np.linalg.norm(z,axis=1).round(3).tolist())
 def table(v):return np.asarray(v).round(8).tolist()
 checks=dict(flat=pack(True),shaped=pack(False),windows=stats(project(q,v)-p))
 print('View',table(q),flush=True)
 print('Control',checks['windows'],'Old edge',checks['flat']['check'],'New edge',checks['shaped']['check'])
 assert checks['shaped']['check']['rms']<checks['flat']['check']['rms']
 q[2]+=Z
 return dict(source=PUBLIC,mosaic=[498,332],scheme='UCL Laws / 2015',map=MAP,modern=MODERN,
   ref_archive=digest(ORIGINAL)if ORIGINAL.exists()else json.loads(REC.read_text())['ref_archive'],
   fixed_files={f:digest(F/f)for f in ('bentham16_parts.py','bentham16_hall.py','bentham16_windows.py')},
   solver=digest(Path(__file__)),floor=Z,plane=X,axis=-6.91,opening=table(BAYS),spring=float(q[9]),rise=float(q[10]),
   eye=table(q[:3]),basis=table(basis(q)),fx=float(q[6].round(6)),centre=table(q[7:9]),grid=table(EDGES),check_indices=CHECK,
   jambs=table(v+[0,0,Z]),controls=table(p),readings=checks,
   limit='Historic interior and model fixed together. Six points excluded from the residual but seen when reading the profile. Other bays inferred. No as-built claim.')
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--check',action='store_true');o=parser.parse_args()
 row=solve()
 if o.check:assert row==json.loads(REC.read_text())
 else:REC.write_text(json.dumps(row,indent=1,ensure_ascii=False)+'\n')

