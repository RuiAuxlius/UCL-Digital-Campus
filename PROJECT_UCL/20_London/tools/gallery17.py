"""The circle, both lower slips and their four stepped handrails.
The lower method is intentionally bilateral. Each side uses its own
traced pivots and curved paths. Lighting fittings are separately editable.
"""
from math import sin,cos,acos,atan2,hypot,sqrt,tau,pi
from collections import Counter
import bpy,numpy as np
from mathutils import Vector
from forumjoinery16 import Run,collection
from chairs17 import spec
from refit16 import world,write,groups
import seating16 as room
from seating16 import CX,CY,U,E,yfront,deck,radial,TOPS
ROOT='201   /   The stepped circle'
OLD='H   /   02   Circle   •   '
MAIN='H   /   03   Circle   •   walnut and dimmed practicals'
def units(v):
 v=np.asarray(v,float);return v/np.linalg.norm(v)
def station(a,b,t):return (1.-t)*np.array(a,float)+t*np.array(b,float)
def wipe(col):
 a=bpy.data.collections[col];n=len(a.objects)
 for o in list(a.objects):bpy.data.objects.remove(o,do_unlink=True)
 return n
def fix_landing(s):
 n=wipe(OLD+'side seats');k=wipe(OLD+'radial treads')
 assert (n,k)==(24,8)
 return dict(replaced=k,side=n)
class Deck(Run):
 def quad(self,k,p,h,H,m):
  v=[(float(a),float(b))for a,b in p]
  assert H>h
  area=sum(a*d-b*c for (a,b),(c,d)in zip(v,v[1:]+v[:1]))
  if abs(area)<.00000015:return
  if area<0:v=v[::-1]
  n=len(v)
  pts=[(a,b,z)for z in (h,H)for a,b in v]
  poly=[list(range(n-1,-1,-1)),list(range(n,n+n))]
  poly.extend((i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n))
  self.add(k,pts,poly,m)
 def strip(self,k,a,b,t,T,h,H,m,norm=None,w0=0.,w1=0.):
  x,y=d=units(np.array(b)-a)
  if norm is None:norm=np.array([-y,x])
  a=np.array(a)-d*w0;b=np.array(b)+d*w1
  self.quad(k,[a+t*norm,b+t*norm,b+T*norm,a+T*norm],h,H,m)
 def rod(self,k,a,b,d,m,n=12):
  self.pipe(k,a,b,d,d,m,n)
 def finish(self):
  result=self.draw()
  for o in self.col.objects:
   o.location=(CX,CY,0.)
   if o.name.startswith(('M / Re-laid','M / Landing carpet','M / Gallery carpet')):o['Slips tread']=True
  return result


def panel(r,side,seg,low,index,face,edge,details):
 # + normal is toward the audience. Each slat is modelled, with a
 # shallow relief above an aligned timber back. The new nosing rolls
 # over the panel on the inside of the two returns.
 floor=low;foot=low-.281;top=low+.591;lip=low+.86
 l=np.asarray(face,float)
 lengths=np.linalg.norm(np.diff(l,axis=0),axis=1)
 sums=np.r_[0.,np.cumsum(lengths)]
 stations=np.linspace(.119,.894,4 if seg!=2 else 3)*sums[-1]
 rails=[]
 for j,(a,b)in enumerate(zip(l,l[1:])):
  d=b-a;w=lengths[j];D=d/w;norm=np.r_[-D[1],D[0]]*side
  r.strip('Walnut face',a,b,-.193,-.028,foot,top,'Dark',norm,.004,.004)
  r.strip('Rear lining',a,b,-.281,-.188,foot+.011,top+.007,'Rim',norm,.005,.005)
  r.strip('Bottom return',a,b,-.265,.007,foot-.014,foot+.014,'Veneer',norm)
  r.strip('Shadow line',a,b,-.218,.021,foot-.04,foot-.014,'Lacquer',norm)
  r.strip('Lip',a,b,-.284,.038,top-.009,top+.019,'Cedar',norm,.003,.003)
  r.strip('Brass edge',a,b,-.226,.051,top+.019,top+.028,'Gold',norm,.003,.003)
  r.strip('Hardwood edge',a,b,-.294,-.249,top-.054,top+.022,'Veneer',norm)
  rails.append((*tuple(a-.069*norm),lip))
  if j+2==len(l):rails.append((*tuple(b-.069*norm),lip))
  for p,t in [(a,j),(b if j+2==len(l)else None,j+1)]:
   if p is None:continue
   if t not in (0,3,6,len(l)-1):continue
   at=p-.069*norm
   r.cyl('Slip rail socket',*at,top+.022,top+.054,.032,'Brass',14)
   r.cyl('Rail stanchion',*at,top+.048,lip,.014,'Gold',12)
  n=max(3,round(w/.0433))
  for i in range(n):
   start=station(a,b,(i+.151)/n);end=station(a,b,(i+.849)/n)
   tone=['Heart','Bole','Alder','Chestnut','Cedar','Grain'][(j+7*i+seg*5+(j^i))%6]
   r.strip(('Fluted slip',.00115),start,end,-.032,-.0055,foot+.012,top-.011,tone,norm)
   r.strip('Reeded edge',start,start+.00167*D,-.0068,-.0048,foot+.013,top-.012,'Veneer',norm)
  for k in stations:
   if sums[j]<=k<sums[j+1]:
    p=a+D*(k-sums[j])
    for name,e0,e1,rad,mat in [('Recess',-.033,.001,.041,'Rack'),('Slim bezel',-.002,.003,.032,'Brass'),
              ('Diffusing collar',.002,.004,.026,'Pearl'),('Pearl lamp',.003,.006,.019,'Glow')]:
     r.rod(name,(*(p+e0*norm),floor-.001),(*(p+e1*norm),floor-.001),rad,mat,16)
    details['lamps']+=1
 # The set-back line does not share vertex indices with the facing.
 # Bridge the two paths by sampling each on relative arc length.
 def path(k,v):
  v=np.asarray(v)
  d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
  return np.array([np.interp(k*d[-1],d,x)for x in v.T])
 for k in range(25):
  a,b=k/25,(k+1)/25
  r.quad('Fascia foot',[path(a,l),path(b,l),path(b,edge),path(a,edge)],floor-.299,floor-.151,'Dark')
 for end in (0,-1):
  p=l[end];v=np.asarray(edge[end])
  r.strip('Slips end return',p,v,-.026,.023,foot-.021,top+.027,'Cedar')
  t=station(p,v,.66)
  r.cyl('End bead',*t,top-.007,top+.036,.018,'Brass')
 r.tube('Level handrail',rails,.0211,'Gold',18)
 details['rails']+=1
 details['slats']+=sum(max(3,round(w/.0433))for w in lengths)
def falling(c,m,side):
 g=spec('Slips')['negative_x'if side<0 else'positive_x']
 heights=spec('Drops')['recommended_platforms']
 desc='North'if side<0 else 'South'
 r=Deck(c,m,'02   /   '+desc+' slip and landing')
 fascia=Deck(c,m,'03   /   '+desc+' fascia')
 panels=Deck(c,m,'04   /   '+desc+' wall, rise and light')
 stairs=np.vstack([p['stairs']['outside_to_inside_xy']for p in g['platforms']])
 wall=np.array(g['wall']['xy'])
 details=Counter()
 levels=[h for group in heights for h in group['tread_z_after_each_step_m']]
 assert len(stairs)==9 and len(levels)==9
 # The steps run from the outside wall to the back of the curved parapet.
 # Break the last piece into smaller facets instead of cutting through the
 # wall or through an armchair near the turn.
 exact=[]
 def draw_tread(o,i,v,w,height,landing=False):
  k='Landing carpet'if landing else 'Re-laid tread'
  r.quad(k,[o,i,w,v],height-.112,height,'Pepper'if landing else 'Dust')
  r.quad('Carcass',[o,i,w,v],height-.281,height-.107,'Lacquer')
  r.quad('Stepped soffit',[o,i,w,v],height-.341,height-.279,'Plaster')
 def outline(a,b,poly,n):
  # Interpolate in Y, keeping the two picked end points fixed.
  poly=np.array(poly)
  if a[1]>b[1]-.015:return np.linspace(a,b,n+1)
  path=poly[(poly[:,1]>a[1]+.024)&(poly[:,1]<b[1]-.024)]
  path=np.vstack([a,path,b])
  y=np.linspace(a[1],b[1],n+1)
  return np.stack([np.interp(y,path[:,1],path[:,0]),y],1)
 pt=room.RIM[-1];edge=np.r_[side*pt[0],pt[1]]
 a,b=stairs[0]

 r.quad('Landing carpet',[b,edge,g['platforms'][0]['floor_return']['xy'][0]],U-.298,U,'Pepper')
 rail=[]
 for k,(outside,inside)in enumerate(stairs):
  j=k//3;idx=k%3;h=levels[k];parts=g['platforms'][j]
  if k<8:last,next_=stairs[k+1]
  else:last,next_=wall[-1],np.array(parts['floor_return']['xy'][-1])
  count=15 if idx==2 else 1
  arc=outline(outside,last,wall,count)
  chord=outline(inside,next_,parts['floor_return']['xy'],count)
  for t in range(count):
   draw_tread(arc[t],chord[t],arc[t+1],chord[t+1],h,idx==2)
  N=units(last-outside)
  w=units(inside-outside);s=outside+.024*w;e=inside-.032*w
  h0=h+.14
  r.strip('Stepped riser',s,e,-.028,.006,h-.116,h+.135,'Casing',N)
  r.strip('Slip nosing',s,e,-.053,.001,h0-.012,h0+.002,'Rail',N)
  r.strip('Grey edge',s,e,-.027,-.008,h0+.001,h0+.0025,'Pewter',N)
  mid=station(outside,inside,.51)
  r.strip('Tread light',mid-w*.131,mid+w*.131,.004,.021,h+.025,h+.113,'Lacquer',N)
  r.strip('Low lens',mid-w*.062,mid+w*.062,.021,.023,h+.048,h+.067,'Honey',N)
  details['treads']+=1;exact.append([round(float(x),6)for x in np.r_[mid,h]])
  # A wall-side handrail follows each successive cluster of risers,
  # tying into level pieces behind the seats.
  x1=outside+.132*w
  if idx==0:
   x2=x1-N*.204;rail.append((*x2,h0+.834))
  rail.append((*x1,h+.892))
  if idx==2:rail.append((*(x1+N*.225),h+.826))
  panels.rod('Wall saddle',(*outside,h+.805),(*x1,h+.805),.014,'Brass')
  panels.cyl('Riser bracket',*x1,h+.798,h+.897,.0128,'Gold')
  if idx==2:
   assert abs(h-heights[j]['nominal_z_m'])<1e-6
   panel(fascia,side,j,h,k,parts['fascia']['xy'],parts['floor_return']['xy'],details)
  for l in range(len(arc)-1):
   mid=station(arc[l],arc[l+1],.588)
   s=station(arc[l],chord[l],.896)
   if idx==2 and l in(4,10):
    r.cyl('Recessed spot',*s,h-.342,h-.318,.051,'Satin')
    r.cyl('Linen spot',*s,h-.344,h-.341,.027,'Opal')
 # Form the rectangular stage-end return below the final rail.
 a=np.asarray(g['platforms'][-1]['fascia']['xy'][-1])
 b=wall[-1]
 fascia.strip('End stop',a,b,-.056,.086,h-.294,h+.584,'Dark')
 fascia.strip('Top end stop',a,b,-.126,.114,h+.575,h+.616,'Brass')
 fascia.rod('Final rail',(*a,h+.861),(*b,h+.861),.022,'Gold',16)
 for p in (a,b):fascia.cyl('Final upright',*p,h+.593,h+.866,.016,'Brass')
 # Connect the rail round the final bend. The curves rise and fall
 # continuously, without a series of tiny disconnected cylinders.
 rail.append((*(wall[-1]-.152*side*np.r_[1.,0.]+[0,-.223]),levels[-1]+.832))
 panels.tube('Falling handrail',rail,.0195,'Gold',18)
 facets(panels,side,wall,stairs,levels)
 return dict(stats=dict(details),mark=exact,floor=r.finish(),front=fascia.finish(),wall=panels.finish())

def facets(r,side,wall,stairs,levels):
 # The side wall has horizontal joints through all bays at the height
 # of the gallery below the old white upper returns. Door and access
 # aisle remain behind this new backing, beyond the step line.
 z1=U+.78;z2=E+.491
 curve=wall[3:];y0=stairs[0][0][1]-.02
 curve=np.vstack([np.r_[np.interp(y0,wall[:,1],wall[:,0]),y0],curve[1:]])
 for j,(a,b)in enumerate(zip(curve,curve[1:])):
  D=units(b-a);N=side*np.r_[-D[1],D[0]]
  # Face on the audience side. Most of the wall has depth behind the
  # line visible on the plan. The deck touches the rough frame.
  lo=levels[max(0,int(np.searchsorted(stairs[:,0,1],b[1],side='right')-1))]-.373
  r.strip('Circle lining',a,b,-.155,-.012,lo,z2,'Rack',N,.004,.004)
  for n,(z,Z) in enumerate([(lo+.021,z1-.03),(z1+.02,z2-.016)]):
   m=['Lacquer','Rim','Rack','Casing','Rack','Rim','Lacquer'][(j*3+1)%7]
   if Z<z+.1:continue
   T=.005-.0007*sin(4*j+n*5)
   r.strip(('Pressed black panel',.0008),a,b,-.014,T,z,Z,m,N,-.002,-.002)
   r.strip('Splice',a,b,-.014,.006,Z-.006,Z+.005,'Rail',N)
   for dist in (.114,.858):
    p=station(a,b,dist)
    for h in (z+.125,Z-.119):
     r.rod('Panel bush',(*(p+(T-.003)*N),h),(*(p+(T+.003)*N),h),.015,'Black',14)
     r.rod('Sunk screw',(*(p+T*N),h),(*(p+(T+.004)*N),h),.006,'Rivet',8)
  r.strip('Gallery expansion joint',a,b,-.012,.014,z1-.029,z1+.014,'Rail',N)
  r.strip('Pressed cover',a,b,-.018,.036,z2-.022,z2+.012,'Baffle',N)
  r.strip('Faint edge',a,b,.032,.037,z2+.006,z2+.013,'Pewter',N)
  # Upper return continues into black timber battens. Keep the open
  # cross-aisle clear behind the lower section of the wall.
  if j<11:continue
  r.strip('High lining',a,b,-.277,-.059,z2,14.373,'Black',N,.009,.009)
  for i in range(4):
   q=station(a,b,(i+.18)/4);v=station(a,b,(i+.59)/4)
   if np.linalg.norm(q-v)<.005:continue
   r.strip('Fins over the slips',q,v,-.061,-.006,z2+.006,14.309,'Rack'if i!=1 else'Rim',N)
   r.strip('Black blade',q,v,-.019,.004,z2+.011,14.19,'Casing',N,0.,-.002)
def flutes():
 # Move each separate unit in the local frame of its own chord.
 pts=np.array([room.front((j-18)/18)for j in range(37)])
 centres=(pts[:-1]+pts[1:])*.5
 axis=np.diff(pts,axis=0);axis/=np.linalg.norm(axis,axis=1)[:,None]
 counts=Counter()
 for ob in bpy.data.collections[MAIN].objects:
  if ob.type!='MESH' or ob.get('Finish')not in {'bt16'+n for n in ('Alder','Bole','Cedar','Chestnut','Grain','Heart','Veneer','Glow','Pearl','Brass')}:continue
  a=world(ob);changed=False
  for ids in groups(ob):
   q=a[ids].copy();p=q.mean(0);loc=p[:2]-np.array([CX,CY])
   j=int(np.argmin(np.linalg.norm(centres-loc,axis=1)))
   d=axis[j];N=np.r_[-d[1],d[0]];t=float((loc-centres[j])@N)
   h=np.ptp(q[:,2])
   if .80<h<.83 and .113<t<.149 and ob.name.startswith('C8 • Timber flutes'):
    g=q[:,:2]-p[:2]
    q[:,:2]+=((g@d)*(.688/.485-1))[:,None]*d+((g@N)*(.018/.041-1)-.0054)[:,None]*N
    k='timber'
   elif .80<h<.83 and .133<t<.145 and 'Fillet'in ob.name:
    q[:,:2]+=.0038*d-.016*N;k='reed'
   elif abs(p[2]-U-.172)<.001 and .131<t<.169:
    q[:,:2]-=.018*N;k='fittings'
   else:continue
   a[ids]=q;counts[k]+=1;changed=True
  if changed:write(ob,a)
 print('Flutes',counts,flush=True)
 assert counts['reed']==counts['timber']>220
 return dict(counts)
def guard(c,m):
 r=Deck(c,m,'05   /   Centre guard')
 edge,bend,height=spec('CircleCamera')['central_guard']['proposed_m']
 b=U+height
 def returned(s):
  A=np.r_[s*edge,yfront(edge),U+.834]
  B=A+np.r_[0,bend,.0]
  C=B+np.r_[0,0,b-A[2]]
  D=C+np.r_[-s*.146,0,0]
  r.rod('Rail sleeve',*(np.r_[s*x,yfront(x),U+.835]for x in [edge-.058,edge+.058]),.0313,'Brass',24)
  def curve(A,B,C):
   a=B+.071*units(A-B);c=B+.071*units(C-B)
   return [(1-t)**2*a+2*t*(1-t)*B+t*t*c for t in np.linspace(0,1,9)]
  return [A,*curve(A,B,C),*curve(B,C,D)]
 path=returned(-1)+list(reversed(returned(1)))
 r.tube('Raised bent rail',path,.0196,'Gold',24)
 for x in (-.686,.686):
  r.rod('Low batten',(x,yfront(x),U+.834),(x,yfront(edge)+bend,U+.834),.0141,'Brass')
 return dict(stations=np.round(path,6).tolist(),**r.finish())
def build(s,c,m):
 old=fix_landing(s)
 return dict(old=old,negative=falling(c,m,-1),positive=falling(c,m,1),main=guard(c,m),flutes=flutes())
