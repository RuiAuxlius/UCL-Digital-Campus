"""Wilkins order III. Local metres measured from the stylobate.

A constructive interpretation of the Wilkins order, not a scan. The frontal
study is orangeaurochs, from the portico of the Wilkins Building, 2011. See
research/Order.md. New carved pieces are closed meshes with real sight holes.
All 12 shafts share exactly one Blender collection. Rotations in the carving
functions below are around the shaft axis, with a=0 facing X, +pi/2 facing Y.
"""
import math,geo,portico
from math import cos,sin,pi,tau,sqrt,exp,hypot
from geo import box,beam,sphere,torus
from portico import COLS,PITCH,BASE,SIDE,SOFFIT,revolve,rings_mesh
NAME='W01 · Corinthian order / 1825 elevation'
ROS='W01 · Double anthemion / architrave'
EGG='W01 · Ovolo moulding / dart'
def P(a,r,y,h):
 c=cos(a);s=sin(a)
 return c*r-s*y,s*r+c*y,h
def phase(t):return t*t*(3.-2.*t)
def smooth(a,b,t):return phase(min(1,max(0,(t-a)/(b-a))))
def lerp(a,b,t):return a+(b-a)*t
def spline(st,t):
 t=min(1.,max(0.,t))*(len(st)-1);i=min(int(t),len(st)-2)
 a,b,c,d=st[max(i-1,0)],st[i],st[i+1],st[min(i+2,len(st)-1)]
 t-=i
 return tuple(y+.5*t*(z-x+t*(2*x-5*y+4*z-w+t*(-x+3*y-3*z+w)))for x,y,z,w in zip(a,b,c,d))
def make(vs,faces,m,title,smooth=True):
 # Remove unused samples inside each drilled eye.
 if not faces:return
 used=set()
 for f in faces:used.update(f)
 if len(used)<len(vs):
  ids=sorted(used);off={j:i for i,j in enumerate(ids)}
  vs=[vs[i]for i in ids]
  faces=[tuple(off[j] for j in f) for f in faces]
 geo.mesh(title,vs,faces,m,smooth)
def patch(n,nu,nv,skin,m,skip=None,flip=False):
 """A two-sheet carved stone with continuous returns at every open boundary."""
 size=(nu+1)*(nv+1);perim=set();fs=[];vs=[]
 for b in (0,1):
  for j in range(nv+1):
   for i in range(nu+1):vs.append(skin(i,j,b))
 for j in range(nv):
  for i in range(nu):
   if skip and skip(i,j):continue
   a=j*(nu+1)+i;k=(a,a+1,a+nu+2,a+nu+1)
   fs.append(k);fs.append(tuple(z+size for z in reversed(k)))
   for b,c in zip(k,k[1:]+k[:1]):
    if (c,b)in perim:perim.remove((c,b))
    else:perim.add((b,c))
 for b,c in sorted(perim):fs.append((c,b,b+size,c+size))
 if flip:fs=[p[::-1]for p in fs]
 make(vs,fs,m,n)
def rough(a,u,t,k):
 # The worn arris never follows a mathematically straight edge.
 return .00071*sin(47*u+5.3*a+15*t)*sin(17.3*t-2*k)+.00041*cos(123*t+13*a+11*u)
def bud(a,r0,y0,h0,nx,ny,depth,w,height,m='trim',k=12):
 # A small axially oriented knop. nx and ny tilt the vertical axis.
 ca=cos(a);sa=sin(a)
 rows=[]
 for j in range(1,8):
  th=pi*j/8.;z=-cos(th);l=sin(th)
  rows.append([P(a,r0+depth*l*cos(i*tau/k)+nx*z,y0+w*l*sin(i*tau/k)+ny*z,h0+height*z)for i in range(k)])
 rings_mesh('Seed',rows,m)
def plinth():
 box('Scamillus',(0,0,.071),(1.335,1.335,.142),'trim',bevel=.008)
 box('Plinth',(0,0,.164),(1.286,1.286,.053),'stone',bevel=.006)
 revolve('Double torus & scotia',0,0,[(.622,.184),(.62,.216),(.647,.233),(.659,.256),(.658,.28),(.646,.306),(.607,.321),(.598,.329),(.595,.35),(.57,.357),(.552,.374),(.543,.401),(.55,.416),(.57,.431),(.579,.438),(.579,.454),(.608,.467),(.61,.493),(.595,.508),(.563,.526),(.547,.531),(.547,.547),(.518,.553),(.505,.585),(.498,.638)],'trim',112)
 for z,r in ((.206,.622),(.349,.595),(.449,.583),(.527,.55)):torus('Astragal',(0,0,z),r,.008,'pale',96,8)
 for j in range(8):
  a=tau*j/8;x=.675*cos(a);y=.675*sin(a)
  box('Column washer',(x,y,.58),(.19,.09,.119),'iron',rot=a+pi/2,bevel=.005)
  box('Washer diffuser',(x,y,.644),(.159,.079,.011),'glow',rot=a+pi/2)
  beam('Lamp shoe',(x,y,.527),(.579*cos(a),.579*sin(a),.305),.017,'iron')
 torus('Uplight band',(0,0,.508),.631,.019,'iron',72,8)
def shaft():
 """Turned barrel cut by 24 end mills, ending in a half-dome at each end."""
 H=7.437;stops=[(0,0),(.002,0),(.006,0),(.011,0),(.021,0),(.033,0),(.043,0),(.051,0),(.059,0),(.069,0),(.088,0)]
 depths=list(stops)
 for i in range(1,9):
  z=H*i/9
  depths.extend([(z-.012,0),(z-.003,.0004),(z-.0013,.0023),(z,.0034),(z+.0016,.0018),(z+.004,.0002),(z+.011,0)])
 depths.extend((H-z,b)for z,b in reversed(stops))
 channels=(-.5,-.456,-.422,-.414,-.402,-.379,-.333,-.26,-.18,-.091,0,.091,.18,.26,.333,.379,.402,.414,.422,.456)
 rows=[]
 for z,cut in depths:
  t=z/H;barrel=.497-.087*t+.0185*sin(pi*t)
  row=[];term=max(0,1-min(H-z,z)/(.108*barrel))**2
  for k in range(24):
   for u in channels:
    a=(u+k)*tau/24.;ellipsoid=max(0,1-(u/.417)**2-term)
    d=barrel*.079*sqrt(ellipsoid)
    r=barrel-d-cut+.00036*sin(15.*a+7.*z)*(.25+.75*abs(u))
    row.append((r*cos(a),r*sin(a),z+.577))
  rows.append(row)
 rings_mesh('Quarter round stopped flutes · nine beds',rows,'stone')
 revolve('Neck and bell',0,0,[(.409,8.012),(.436,8.018),(.438,8.027),(.431,8.032),(.448,8.042),(.458,8.061),(.457,8.074),(.448,8.088),(.432,8.094),(.431,8.105),(.408,8.108),(.409,8.229),(.413,8.322),(.433,8.493),(.444,8.604),(.463,8.745),(.503,8.876),(.525,8.917),(.551,8.938),(.562,8.957),(.57,9.013)],'stone',96)
 for z,r,w in ((8.029,.434,.005),(8.102,.433,.0061),(8.113,.427,.0052),(8.926,.55,.012)):torus('Neck beads',(0,0,z),r,w,'trim',96,8)

def crest(a,lower):
 # A broad central rib, with the curl actually folded over. The back skin
 # follows the bend in the end rather than cutting through the top face.
 z0=8.109;r0=.436
 if lower:
  pr=[(.439,z0,.023),(.453,8.231,.025),(.471,8.303,.032),(.521,8.366,.037),(.581,8.407,.055),(.609,8.415,.079),(.631,8.411,.085),(.645,8.391,.082),(.644,8.363,.058)]
 else:
  pr=[(.429,z0,.022),(.44,8.265,.021),(.457,8.439,.037),(.503,8.581,.042),(.551,8.645,.061),(.6,8.68,.084),(.637,8.679,.101),(.663,8.65,.087),(.671,8.611,.063)]
 n=32;v=28
 def sheet(i,j,b):
  t=j/v;u=i/n*2-1.;f=abs(u);tooth=cos(5*pi*u)
  t2=t-smooth(.539,1,t)*(.052*f*f+.021*(1.-tooth))
  x,z,w=spline(pr,t2)
  x0,z0,_=spline(pr,t2-.007);x1,z1,_=spline(pr,t2+.007)
  norm=max(.0001,hypot(x1-x0,z1-z0))
  dl=(.008+.004*cos(pi*u)+(.0017+.005*smooth(.06,.68,t2))*tooth)*(.81+.19*sin(t2*pi))
  dl+=rough(a,u,t2,b)-b*(.029-.019*smooth(.46,.86,t2))
  return P(a,x+dl*(z1-z0)/norm,u*w,z-dl*(x1-x0)/norm)
 patch('Crown leaf · overturned tip',n,v,sheet,'pale')

def lamina(a,k,sign,lower):
 """Half of a leaf. Each blade grows away from the narrow rachis, then
 separates into three or four curling cusps. The split in the lamina opens
 gradually, like the narrow neck of a drill cut."""
 if lower:
  # radial and longitudinal position, then offsets from the blade's spine
  lobe=[
   [(.439,8.107,.014,.077),(.445,8.152,.023,.082),(.452,8.207,.041,.106),(.463,8.253,.073,.117),(.472,8.261,.119,.136)],
   [(.444,8.138,.012,.043),(.456,8.217,.018,.072),(.481,8.274,.036,.106),(.498,8.319,.072,.124),(.516,8.323,.105,.14)],
   [(.467,8.242,.009,.041),(.492,8.323,.022,.071),(.534,8.37,.038,.096),(.566,8.386,.063,.119),(.589,8.371,.101,.126)]][k]
 else:
  lobe=[
   [(.426,8.106,.012,.067),(.435,8.21,.018,.099),(.444,8.287,.034,.111),(.463,8.335,.067,.131),(.481,8.334,.113,.146)],
   [(.437,8.191,.013,.046),(.452,8.335,.018,.084),(.467,8.416,.044,.114),(.491,8.463,.063,.136),(.501,8.467,.114,.15)],
   [(.448,8.309,.014,.044),(.464,8.441,.02,.085),(.492,8.529,.043,.116),(.516,8.565,.075,.128),(.545,8.558,.096,.138)],
   [(.462,8.408,.011,.046),(.493,8.54,.021,.077),(.549,8.611,.047,.108),(.599,8.642,.063,.136),(.642,8.624,.09,.149)]][k]
 nu=19;nv=17;dent=4
 v1=6;v2=12;iu=12
 def sheet(i,j,b):
  t=j/nv
  u=i/nu
  if v1<=j<=v2:
   v=(j-v1)/(v2-v1)
   d=.078*sin(pi*(v**.69))**.63*(1.26-.88*v)
   if i<=iu-1:u=(i/(iu-1))*(.625-.011-d)
   if i>=iu+1:u=1.-(nu-i)/(nu-iu-1)*(.375-.011-d)
  tooth=cos((u*dent-.5)*tau)
  s=.903-.081*(1-u)**2-.036*(1.-tooth)
  tt=t-(1.-s)*smooth(.47,1.,t)
  r,z,lo,hi=spline(lobe,tt)
  x=lerp(lo,hi,u)
  bend=smooth(.32,.93,tt)
  r0,z0,_,_=spline(lobe,tt-.052);r1,z1,_,_=spline(lobe,tt+.052)
  norm=max(.000001,hypot(z1-z0,r1-r0))
  # Local coordinates of the rib section. Offset the back of the carving in
  # the Frenet frame, so the thickness survives a fully overturned terminal.
  dl=.0025+.002*sin(pi*u)+.0027*(1.06+.25*bend)*tooth+rough(a,t,u,k+sign)*.82
  dl-=((.013-.0083*smooth(.24,.69,tt))*b)
  r-=(.015 if k==0 else (.029 if k==1 else .043))*(1.-smooth(.01,.47,tt))
  r+=.0071*smooth(.0,.37,tt)
  return P(a+sign*x/r,r+dl*(z1-z0)/norm,0,z-dl*(r1-r0)/norm)
 patch('Drilled lancet leaf',nu,nv,sheet,'trim' if lower else 'stone',lambda i,j:v1<=j<v2 and iu-1<=i<iu+1,sign<0)

def stalk(a):
 # The narrow rolled cauliculus emerges *behind* the first crown, with
 # a scalloped, projecting collar, eight fillets and separate pendant tips.
 rows=[]
 st=[(.452,8.30,.019),(.48,8.39,.029),(.539,8.412,.05),(.56,8.432,.056),(.566,8.459,.059),(.568,8.462,.069),(.566,8.469,.069),(.567,8.475,.054),(.562,8.486,.046),(.565,8.515,.043),(.573,8.552,.048),(.578,8.559,.058),(.58,8.567,.059),(.58,8.575,.05)]
 for r,h,d in st:
  row=[]
  for j in range(56):
   b=j*tau/56;rad=d+.0029*cos(b*14)
   row.append(P(a,r+cos(b)*rad,sin(b)*rad,h+.003*cos(14*b)))
  rows.append(row)
 rings_mesh('Fluted cauliculus',rows,'pale')
 for j in range(9):
  b=(j-4)*.296
  bud(a,.567+.067*cos(b),.065*sin(b),8.449,-.011*cos(b),-.013*sin(b),.011,.0101,.024,'trim',7)
def calyx(a,side):
 # Fans of calyx leaves pointing to the inner and outer scroll. Carved on
 # the diagonal to open four deep spandrels under the soffit.
 nu=27;nv=18
 def fan(i,j,b):
  t=j/nv;u=i/nu
  tooth=.5+.5*cos((u*6.5)*tau)
  v=t-(.103*tooth+.048*cos(pi*u*5)+.173*(u-.42)**2+.041)*smooth(.446,1.,t)
  w=lerp(.029,.192,v**1.17)
  off=w*(u-.099)+.043*v*v
  st=[(.578,8.549),(.609,8.61),(.641,8.685),(.655,8.748),(.69,8.797),(.726,8.762)]
  r,z=spline(st,v)
  r0,z0=spline(st,v-.047);r1,z1=spline(st,v+.047)
  norm=max(1.e-6,hypot(r1-r0,z1-z0))
  # Fluting cuts catch light down the full length of the fan.
  dl=(.0042+.0048*v)*(1.-2.*tooth)+.0032*cos(6*pi*u)
  dl-=(.019-.009*smooth(.36,.79,v))*b
  z+=.018*cos(pi*u)*v+.012*u*sin(pi*v)+rough(a,v,u,side)
  return P(a,r+dl*(z1-z0)/norm,off*side,z-dl*(r1-r0)/norm)
 def eye(i,j):return i in (9,10,18,19) and 6<=j<12
 patch('Calyx spreading into the volute',nu,nv,fan,'pale',eye,side<0)

def scroll(a,sign,small):
 # The projecting front of the angular volute is a hollowed scroll. In the
 # stone it reads as a broad, continuous band, with both edges eased.
 if small:
  st=[(.445,.214,8.523,.03),(.524,.194,8.702,.032),(.573,.219,8.804,.042),(.584,.175,8.884,.038),(.592,.112,8.915,.037)]
  y0,z0=.079,8.847;radius=.076;base=.589;q=-1.;nth=35
 else:
  st=[(.478,.211,8.536,.034),(.491,.253,8.676,.027),(.542,.351,8.828,.029),(.602,.431,8.906,.027),(.635,.502,8.948,.033)]
  y0,z0=.552,8.845;radius=.113;base=.638;q=1.;nth=43
 c=[spline(st,j/12)for j in range(12)]
 for j in range(nth+1):
  t=j/nth;th=pi*.5+q*(.452-tau*1.19*t);r=radius*(1.-.854*t)**1.51
  y=y0+cos(th)*r;z=z0+sin(th)*r
  # In plan the apices are chamfered, allowing the back of one scroll
  # to meet the next one around the corner.
  x=base+(.018 if small else .037)*sin(pi*t*.77)-.069*max(y-.545,0.)+.007*sin(th)
  c.append((x,y,z,(.041 if small else .036)*(.95-.763*t)))
 # Clockwise contour viewed along each advancing section.
 sections=[(-1.0,-.19),(-.94,.13),(-.791,.276),(-.699,.286),(-.607,.269),(-.555,.14),(-.422,.031),(0.,-.018),(.426,.07),(.644,.137),(.729,.254),(.838,.278),(.939,.15),(1.,-.21),(.96,-1.66),(.84,-2.11),(-.83,-2.11),(-.96,-1.9)]
 rows=[]
 for j,(x,y,z,w)in enumerate(c):
  _,py,pz,_=c[max(0,j-1)];_,ny,nz,_=c[min(j+1,len(c)-1)]
  d=max(1.e-6,hypot(nz-pz,ny-py));dy=(nz-pz)/d;dz=(py-ny)/d
  row=[P(a,x+w*b,sign*(y+dy*w*r),z+dz*w*r)for r,b in sections]
  # N = Y x Z = X, so the outward local surface rotates X -> dY.
  rows.append(row if sign>0 else row[::-1])
 rings_mesh('Indented helix' if small else 'Angular volute · two arrises',rows,'trim')
 bud(a,base+.014 if small else base+.022,sign*y0,z0,0.,0.,.012,.012 if small else .018,.013 if small else .018,'pale',14)

def blossom(a):
 # Side view of the flower of the abacus, a button with layered petals on
 # the face and a folded support under it between the helices.
 bud(a,.563,0.,9.019,.004,0.,.057,.063,.093,'stone')
 for j in range(9):
  theta=tau*j/9+pi*.5;ct=cos(theta);st=sin(theta)
  def skin(i,k,b):
   u=i/5-1.;t=k/9
   r=.016+.084*t-.018*(u*u)*t**3
   offset=lerp(.008,.036,sin(pi*t*.614))*u
   x=.613+.023*sin(pi*t)-.026*t+.008*cos(u*pi*1.94)
   return P(a,x-b*.024,r*ct-offset*st,9.057+r*st+offset*ct)
  patch('Floral margin',10,9,skin,'pale',flip=True)
 for j in range(7):
  th=tau*j/7
  bud(a,.637,.026*cos(th),9.057+.025*sin(th),0,0,.012,.012,.012,'trim',8)
 bud(a,.652,0,9.057,0.,0.,.017,.017,.017,'pale')
 bud(a,.618,0,8.971,-.004,0,.031,.043,.039,'trim')
 for s in (-1,1):
  bud(a,.589,s*.05,8.998,-.015,-s*.015,.034,.039,.014,'stone')
def abacus():
 rr=[]
 for z,r in [(8.936,.589),(8.954,.619),(8.958,.634),(8.967,.647),(8.987,.648),(8.991,.645),(8.996,.635),(9.019,.632),(9.044,.638),(9.083,.665),(9.091,.669),(9.096,.66),(9.106,.669),(9.117,.686),(9.144,.688),(9.151,.679)]:
  row=[]
  for k in range(4):
   for j in range(25):
    a=k*pi/2;v=j/12.-1
    x=r-.107*(1.-v*v)-.014*(1.-v**4)
    row.append(P(a,x,v*(r-.044),z))
  rr.append(row)
 count=len(rr[0]);vs=[p for row in rr for p in row]
 fs=[]
 for i in range(len(rr)-1):
  for j in range(count):
   a=i*count+j;b=i*count+(j+1)%count
   fs.append((a,b,b+count,a+count))
 for j in [0,len(rr)-1]:
  base=j*count
  tri=[(len(vs),base+i,base+(i+1)%count)for i in range(count)]
  vs.append((0.,0.,rr[j][0][2]));fs.extend(tri if j else [t[::-1]for t in tri])
 geo.mesh('Abacus · hollowed face and cut corners',vs,fs,'trim',False)
 # Round the leading edges with secondary stone fillets.
 for a in [0,pi/2,pi,3*pi/2]:
  for r,z in ((.655,9.092),(.634,8.991)):
   vs=[P(a,r-.106*(1.-v*v)-.014*(1.-v**4),v*(r-.044),z)for v in (i/16-1 for i in range(33))]
   portico.path_tube('Fillet',vs,[.006]*len(vs),'pale',7)
def order():
 with geo.prototype(NAME):
  plinth();shaft()
  geo.group('W01 · Carving / 01 Double crown')
  for k in range(8):
   a=k*pi/4
   for lower in (True,False):
    th=a+pi/8 if lower else a
    crest(th,lower)
    for s in (-1,1):
     for j in range(3 if lower else 4):lamina(th,j,s,lower)
   stalk(a+pi/8)
   for s in (-1,1):calyx(a+pi/8,s)
   if k%2==1:rib_support(a)
   else:tie(a)
  geo.group('W01 · Carving / 02 Volutes and helices')
  for k in range(4):
   a=k*pi/2
   for s in (-1,1):
    for small in (False,True):scroll(a,s,small)
  geo.group('W01 · Carving / 03 Abacus and flowers')
  abacus()
  for k in range(4):blossom(k*pi/2)
 for x,y in COLS:geo.instance(NAME,(x,y,BASE))

def rosette():
 # The spacing of the discs is three per bay. Each is in two ranks, with a
 # deep anchoring hole for the iron pin visible in the centre.
 with geo.prototype(ROS):
  rows=[]
  for x,r in [(.005,.095),(-.011,.096),(-.022,.089),(-.025,.063),(-.03,.061),(-.039,.026),(-.046,.02),(-.046,.012),(-.042,.008),(-.02,.007),(.001,.005)]:
   rows.append([(cos(a)*r,x,sin(a)*r)for a in (j*pi/32 for j in range(64))])
  rings_mesh('Circular mouldings · iron pin recess',rows,'stone')
  geo.beam('Plug',(0,-.035,0),(0,-.0491,0),.0067,'brushedLead',12)
  for j in range(12):
   for layer in (0,1):
    a=tau*(j+.5*layer)/12
    def petal(i,j,b):
     t=j/6.;u=i/3-1
     d=.084 if layer==0 else .043
     r=.014+d*t-.006*u*u*t
     th=a+(.216+.054*t)*u
     y=-.022-.011*sin(pi*t)-.004*cos(2*pi*u)+.012*b-.007*layer
     return (r*cos(th),y,r*sin(th))
    patch('Wheel of flowers',6,6,petal,'pale'if layer else 'trim',flip=True)
def ovolo():
 with geo.prototype(EGG):
  bud(-pi/2,.028,0,-.002,.026,0,.03,.041,.05,'pale',17)
  for dx,r in ((.043,.0073),(.052,.005)):
   path=[(dx*cos(b),-.031-.018*sin(b),.002+(.054+(dx-.043))*sin(b))for b in (tau*k/27 for k in range(28))]
   portico.path_tube('Egg and darts',path,[r]*28,'trim',7)
  def dart(i,j,b):
   u=i/3.-1;t=j/7.;d=.005+.017*t**3
   return (.066+u*d,-.0291-.03*t-.01*(1.-abs(u))+.014*b,t*.114-.053)
  patch('Tongue',6,7,dart,'stone')
def ornament():
 rosette();ovolo()
 geo.group('02 Wilkins / 04 Pediment and entablature / 01 Anthemia')
 for j in range(28):
  x=(j-13.5)*PITCH/3.
  geo.instance(ROS,(x,-.628,SOFFIT+.512))
 for side in (-1,1):
  for j in range(21):
   y=j*PITCH/3.
   geo.instance(ROS,((SIDE+.628)*side,y,SOFFIT+.512),side*pi/2)
 geo.group('02 Wilkins / 04 Pediment and entablature / 02 Ovolo')
 for j in range(186):
  geo.instance(EGG,((j-92.5)*.132,-.831,SOFFIT+1.368))
 for side in (-1,1):
  for j in range(139):
   geo.instance(EGG,(12.261*side,j*.132-.692,SOFFIT+1.368),side*pi/2)
def prepare():
 portico.order=order
 old=portico.entablature
 def cornice(draft=False):
  # Retain the coffers, dentils and raking cornice in the base elevation.
  sp,bm=portico.sphere,portico.beam
  def noBoss(title,*v,**kw):
   if title not in ('Boss','Petal'):sp(title,*v,**kw)
  def noDisc(title,*v,**kw):
   if title!='Rosette':bm(title,*v,**kw)
  try:
   portico.sphere=noBoss;portico.beam=noDisc
   old(draft)
  finally:portico.sphere=sp;portico.beam=bm
  if not draft:ornament()
 portico.entablature=cornice
def build():
 from campus_api import camera
 for i,n,p,q,lens in (
  (1710,'Order · front',(3.81,-5.062,13.768),(3.81,-.05,14.031),86),
  (1711,'Order · silhouette',(-2.088,-3.241,12.944),(-3.763,-.178,14.028),56),
  (1712,'Order · across the portico',(10.512,-1.299,13.713),(-.31,-.2,14.013),55),
  (1713,'Order · bed and sheath',(-1.39,-1.72,13.493),(-1.294,-.344,13.649),66),
  (1714,'Order · coffer and cornice',(9.31,-2.115,14.429),(9.1,-.649,14.982),68)):
  camera(i,n,p,q,lens)

def rib_support(a):
 # A third rank in profile backs the diagonal volute. It is hidden from
 # directly in front except for the tip and two small flanking lobes.
 st=[(.451,8.452,.053),(.481,8.561,.068),(.542,8.672,.079),(.64,8.714,.087),(.736,8.761,.101),(.798,8.773,.078),(.828,8.741,.049)]
 def shape(i,j,b):
  u=(i-15)/15.;t=j/18.
  v=t-(.04*(1.-cos(u*5*pi))+.144*u*u)*smooth(.33,.95,t)
  r,z,w=spline(st,v);rr,zz,_=spline(st,v+.033);pr,pz,_=spline(st,v-.033)
  k=max(1.e-6,hypot(rr-pr,zz-pz))
  d=(.0085*cos(5*pi*u)+.004*cos(u*3*pi)-b*(.039-.024*v))
  return P(a,r+d*(zz-pz)/k,u*w,z-d*(rr-pr)/k)
 patch('Corner water leaf',30,18,shape,'stone')
def tie(a):
 # The ascending flower stem runs behind the pair of helices.
 rows=[]
 for t in range(18):
  r,w,z=spline([(.482,.051,8.551),(.513,.032,8.674),(.551,.017,8.806),(.557,.027,8.901),(.576,.053,8.963)],t/17.)
  rows.append([P(a,r+w*cos(k*pi/12),w*sin(k*pi/12),z) for k in range(24)])
 rings_mesh('Flower stem',rows,'trim')
 for s in (-1,1):
  bud(a,.55,s*.031,8.764,.026,s*.025,.039,.026,.062,'pale')

