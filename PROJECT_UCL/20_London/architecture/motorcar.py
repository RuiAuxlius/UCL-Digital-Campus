"""Original traffic library for London. Local forward +X, driver's side -Y, Z up.
A continuous loft around real wheel openings, swept side windows and ruled screens.
The road contact plane is at zero. Axles and tyres are separate, keyable assemblies.
"""
from math import *
from random import Random
from geo import group,mesh,box,cyl,beam,sphere,torus,instance,prototype,label
from wings import Face
from pathlib import Path
from bisect import bisect_left
PALETTE=dict(coachJet='161C24',coachBerry='852632',coachPebble='8E928E',coachAzure='284C6C',coachBone='C8CDD0',coachLeaf='374740',coachBus='C72826',coachDusk='4E5361',coachGold='CD922F',rubberTyre='1B1A1D',tyreTrack='242528',mirrorBody='B8BEBD',brightMetal='D5D4C8',hubBright='B1B3AE',hubGun='494C4F',coachBlack='101318',coachGasket='24292D',coachGlass='435768',coachSolar='57707D',coachCell='41444A',coachCloth='625956',coachLeather='25272A',coachPlastic='2B2B2B',coachNet='0B0F14',coachStop='D3251A',coachRed='761A23',coachWhite='E5E7DB',coachAngel='F4F4E9',coachAmber='FAB54B',coachDecal='FCBA35',coachNumber='29292A',coachLamp='FFF7EB',coachCream='E8DDCE',coachRail='E09428',coachCap='62382A',coachSkin='C08260',coachHoody='474850',coachHair='392621',coachTweed='8E8370',coachTie='733A31')
def lerp(a,b,t):return a+(b-a)*t
def between(a,b,t):return tuple(lerp(i,j,t)for i,j in zip(a,b))
def parent(a,b):return tuple(i+j for i,j in zip(a,b))
def curve(rows,x):
 j=max(1,min(len(rows)-1,bisect_left([r[0]for r in rows],x)));l,r=rows[j-1],rows[j]
 t=max(0,min(1,(x-l[0])/(r[0]-l[0])))
 return tuple(lerp(a,b,t)for a,b in zip(l[1:],r[1:]))
def segments(p,q,N):return [lerp(p,q,i/N)for i in range(N+1)]
def grid(n,rows,m,flip=False,smooth=True,cyclic=False):
 if len(rows)<2:return
 cols=len(rows[0]);faces=[]
 for j in range(len(rows)-1):
  for i in range(cols-int(not cyclic)):
   a=j*cols+i;b=j*cols+(i+1)%cols
   faces.append((a,a+cols,b+cols,b) if not flip else (b,b+cols,a+cols,a))
 mesh(n,[v for row in rows for v in row],faces,m,smooth)
def tube(path,radius,m,n=8,title='Extruded trim',cyclic=False):
 # Rotation-minimising transport along a polygonal rail, connected rims.
 def dot(a,b):return sum(x*y for x,y in zip(a,b))
 def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
 def norm(a):
  d=max(1e-9,sqrt(dot(a,a)));return tuple(i/d for i in a)
 def sub(a,b):return tuple(i-j for i,j in zip(a,b))
 rows=[];U=None
 for i,p in enumerate(path):
  a=path[i-1]if i or cyclic else p;b=path[(i+1)%len(path)]if i<len(path)-1 or cyclic else p
  axis=norm(sub(b,a))
  if U is None or abs(dot(U,axis))>.996:U=norm(cross(axis,(0,0,1)if abs(axis[2])<.91 else (0,1,0)))
  V=norm(cross(axis,U));U=norm(cross(V,axis))
  r=radius[i] if isinstance(radius,(tuple,list))else radius
  rows.append([tuple(p[k]+r*(cos(tau*j/n)*U[k]+sin(tau*j/n)*V[k])for k in range(3))for j in range(n)])
 if cyclic:rows.append(rows[0])
 grid(title,rows,m,True,True,True)
def loop(p,axis,r,diam,m,n=32,n2=7):
 x,y,z=p
 if axis==1:ring=[(x+r*cos(a*tau/n),y,z+r*sin(a*tau/n))for a in range(n)]
 else:ring=[(x,y+r*cos(a*tau/n),z+r*sin(a*tau/n))for a in range(n)]
 tube(ring,diam,m,n2,cyclic=True)
def wheel():
 # A wheel of unit outside radius. The pair on each axle share this mesh.
 with prototype('Traffic · radial wheel'):
  profile=[(-.316,.595),(-.329,.686),(-.33,.796),(-.308,.928),(-.258,.987),(-.191,1.0),(.191,1.),(.258,.987),(.304,.923),(.326,.796),(.331,.695),(.317,.607),(.3,.563)]
  def lathe(points,m):
   grid('Sidewall',[[(rad*cos(a),u,rad*sin(a))for a in [i*tau/52 for i in range(52)]]for u,rad in points],m,False,True,True)
  lathe(profile,'rubberTyre')
  for u in (-.171,-.078,.078,.171):
   lathe([(u-.018,.998),(u-.014,1.006),(u+.014,1.006),(u+.018,.996)],'tyreTrack')
  for j in range(48):
   t=j*tau/48
   for s in (-1,1):
    p=[(.994*cos(t),s*.262,.994*sin(t)),(1.002*cos(t+.063),s*.127,1.002*sin(t+.063)),(1.002*cos(t+.049),s*.126,1.002*sin(t+.049)),(.993*cos(t-.018),s*.252,.993*sin(t-.018))]
    mesh('Siping',p,[(0,1,2,3)],'coachNet')
  for u,r,h,m in [(.314,.791,.009,'tyreTrack'),(.319,.868,.008,'rubberTyre'),(.308,.629,.026,'hubBright'),(.312,.575,.022,'hubGun'),(.237,.475,.017,'hubBright')]:
   loop((0,u,0),1,r,h,m,40,5)
  beam('Barrel',(0,-.301,0),(0,.176,0),.628,'hubGun',40)
  beam('Brake rotor',(0,.155,0),(0,.221,0),.455,'hubBright',40)
  beam('Centre',(0,.214,0),(0,.333,0),.154,'hubGun',24)
  beam('Hub',(0,.3,0),(0,.352,0),.105,'hubBright',20)
  for j in range(5):
   a=j*tau/5
   for t in (-1,1):
    A=a+t*.048;B=a+t*.315
    beam('Split spoke',(.115*cos(A),.287,.115*sin(A)),(.601*cos(B),.303,.601*sin(B)),.059,'hubBright',6,.034)
   u=.126*cos(a+.6);v=.126*sin(a+.6)
   beam('Wheel bolt',(u,.315,v),(u,.352,v),.034,'brightMetal',6)
   u=.348*cos(a+.56);v=.348*sin(a+.56)
   beam('Bolt circle',(u,.203,v),(u,.225,v),.022,'hubGun',8)
def cabin_person(x,y,z,suit='coachHoody',hair='coachHair',skin='coachSkin',driving=True,s=1.):
 def P(a,b,c):return(x+a*s,y+b*s,z+c*s)
 def E(n,c,r,m,seg=10):
  sphere(n,P(*c),tuple(t*s for t in r),m,seg,7)
 E('Shoulders',(-.05,0,.248),(.164,.23,.311),suit)
 E('Collar',(-.054,0,.484),(.106,.117,.082),'coachCream')
 E('Neck',(-.05,0,.548),(.064,.069,.111),skin)
 E('Head',(-.019,0,.675),(.102,.088,.146),skin,14)
 E('Face',(.024,0,.633),(.077,.078,.084),skin)
 E('Hair',(-.058,0,.735),(.105,.094,.102),hair,13)
 E('Nose',(.101,0,.654),(.018,.022,.031),skin)
 for sign in (-1,1):
  E('Ear',(-.029,.084*sign,.659),(.016,.018,.03),skin)
  E('Eye',(.08,.041*sign,.684),(.006,.011,.007),hair)
  tube([P(-.072,sign*.199,.43),P(.061,sign*.229,.166),P(.257,sign*.17,.277 if driving else .062)],[.069*s,.063*s,.047*s],suit,7,'Sleeve')
  E('Hands',(.267,.17*sign,.292 if driving else .078),(.049,.049,.061),skin)
 if driving:
  beam('Seat belt',P(-.077,-.232,.513),P(.112,.121,.039),.017*s,'coachGasket',5)
class Car:
 def __init__(self,kind,paint,plate,passenger=True):
  self.kind=kind;self.paint=paint;self.plate=plate;self.passenger=passenger
  self.cab=c=kind=='cab';self.van=v=kind=='van';self.estate=e=kind=='estate'
  if c:
   self.L,self.W,self.H,self.belt=2.4285,.937,1.826,1.056
   self.axles=[-1.4985,1.4875];self.track=.811;self.tyre=.353
   self.ra,self.RA,self.fa,self.FA=-2.237,-2.05,1.328,.746
   self.xposts=[-1.398,-.355];self.lightz=.795
  elif v:
   self.L,self.W,self.H,self.belt=2.681,1.002,2.364,1.106
   self.axles=[-1.542,1.603];self.track=.863;self.tyre=.366
   self.ra,self.RA,self.fa,self.FA=-2.552,-2.47,1.627,.887
   self.xposts=[-.181,.763];self.lightz=.727
  else:
   self.L,self.W,self.H,self.belt=(2.331,.921,1.526,.969) if e else (2.143,.901,1.491,.954)
   self.axles=[-1.376 if e else -1.286,1.331];self.track=.773;self.tyre=.331
   self.ra,self.RA,self.fa,self.FA=((-2.149,-1.728,1.278,.222)if e else(-2.016,-1.49,1.238,.309))
   self.xposts=[-1.378,-.478] if e else [-1.238,-.488];self.lightz=.741
  self.driver=.181 if c else .403 if v else .081
  self.sill=.164 if not v else .196
 def F(self,x):
  L=self.L;W=self.W;z=self.belt;dz=.121 if self.cab else .135 if self.van else .199
  return curve([(-L,W*.738,z-.069),(-L+.029,W*.837,z-.046),(-L+.105,W*.946,z-.013),(-L+.254,W*.992,z),(-L+.625,W,z+.009),(-1,W*.993,z+.007),(-.231,W*.989,z),(self.fa-.199,W*.987,z),(self.fa,W*.994,z-.012),(L-.656,W,z-dz*.284),(L-.361,W*.996,z-dz*.633),(L-.148,W*.969,z-dz*.822),(L-.061,W*.898,z-dz*.909),(L-.024,W*.817,z-dz*.973),(L,W*.688,z-dz)],x)
 def edge(self,x):
  z=self.sill
  for a in self.axles:
   dx=abs(a-x);r=self.tyre+.049
   if dx<=r+.0000003:z=max(z,self.tyre+sqrt(max(0.,r*r-dx*dx)))
  return z
 def lower(self):
  L=self.L;m=self.paint;S=self.sill;t=self.tyre
  xs=set(segments(-L,L,48)+[s*(L-d)for s in (-1,1)for d in (.024,.049,.092,.136,.215,.305,.414,.61,.749)])
  xs.add(self.fa);xs.add(self.ra)
  for x in self.axles:
   r=t+.049
   for j in range(27):xs.add(x+r*cos(pi*j/26))
   for d in (-r-.003,r+.003):xs.add(x+d)
  xs=sorted(xs)
  for s in (-1,1):
   rows=[];bows=[]
   for x in xs:
    w,z=self.F(x);d=self.edge(x)
    ring=[(.836,z-.023),(.895,z-.031),(.943,z-.046),(.974,z-.068),(.994,z-.116),(1.,lerp(z-.121,d,.146)),(.992,lerp(z-.11,d,.432)),(.984,lerp(z-.11,d,.535)),(.988,lerp(z-.11,d,.634)),(.987,lerp(z-.11,d,.813)),(.971,lerp(z-.11,d,.946)),(.954,d),(.692,d-.003)]
    rows.append([(x,s*w*factor,h)for factor,h in ring])
    bows.append([(x,0,z+.012),(x,s*w*.463,z+.009),(x,s*.733*w,z-.003),(x,s*.836*w,z-.023)])
   grid('Coachwork',rows,m,s<0);grid('Bonnet and rear shelf',bows,m,s<0)
   # Sill and bright waist rail
   tube([(x,self.F(x)[0]*s*.969,self.F(x)[1]-.067)for x in xs],.008,'brightMetal' if self.cab else 'coachGasket',5,'Waist rail')
   tube([(x,s*self.F(x)[0]*.977,S+.031)for x in segments(self.axles[0]+t+.053,self.axles[1]-t-.053,7)],.026,'coachGasket',7,'Rocker')
   tube([(x,s*self.F(x)[0]*.99,S+.087)for x in segments(self.axles[0]+t+.063,self.axles[1]-t-.061,7)],.011,'hubBright' if self.cab else m,5)
   for x in self.axles:
    r=t+.051
    path=[(x-r,.966*s*self.F(x-r)[0],S+.016)]
    path += [(x-r*cos(a),s*self.F(x-r*cos(a))[0]*.969,t+r*sin(a)) for a in segments(0,pi,29)]
    path += [(x+r,.966*s*self.F(x+r)[0],S+.016)]
    tube(path,.018,'coachGasket',7,'Wheel opening')
    tube([parent(p,(0,.006*s,.016))for p in path],.014,m,7,'Rolled fender')
    # Wheel-well lining lies inside the tyre, beyond the axle.
    beam('Wheel well',(x,s*self.W*.468,t),(x,s*self.W*.704,t),t+.042,'rubberTyre',30)
   for t0 in (-1,1):
    if s==1:
     wr,zr=self.F(t0*L)
     path=([(t0*L,0,zr+.012)]+list(bows[0 if t0<0 else -1][1:-1])+list(rows[0 if t0<0 else -1][:-1]))
     ring=path+[(x,-y,z)for x,y,z in reversed(path[1:])]
     mesh('Valance',ring,[tuple(range(len(ring)))[::(-t0)]],m)
  box('Floorpan',(0,0,S+.144),(L*1.86,self.W*1.338,.297),'coachPlastic')
  for a in self.axles:beam('Axle',(a,-self.track,t),(a,self.track,t),.078,'coachBlack',12)
 def cab_at(self,u,v,s):
  # Horizontal length fraction, glass height fraction, side.
  x=lerp(lerp(self.ra,self.RA,v),lerp(self.fa,self.FA,v),u)
  w=self.W*((.913-.112*v+.031*sin(v*pi)) if self.cab else (.912-.038*v+.023*sin(v*pi)) if self.van else (.916-.186*v+.042*sin(v*pi)))
  w*=1.-.071*abs(u*2-1)**5
  low=self.belt-.022+(.058*(1-u)**3 if not self.cab and not self.van else 0.)
  z=lerp(low,self.H-.076-.052*abs(2*u-1)**4,v)
  return x,s*w,z
 def windows(self):
  m=self.paint
  columns=[0]+[(x-self.ra)/(self.fa-self.ra)for x in self.xposts]+[1.]
  for sign in (-1,1):
   P=lambda a,b:self.cab_at(a,b,sign)
   for j,(l,h)in enumerate(zip(columns,columns[1:])):
    skip=self.van and j==0;u0=l+.021;u1=h-.017
    for a,b in [(l,u0),(u0,u1),(u1,h)]:
     if b<=a:continue
     mat=(m if skip else ('coachSolar' if j<2 else 'coachGlass')if a==u0 else m if l==0 and a==l or b==1. else 'coachBlack')
     rows=[[P(u,t)for t in [0,.04,.19,.366,.614,.805,.97,1]] for u in segments(a,b,7 if a==u0 else 2)]
     grid('Side door' if skip else 'Curved side light',rows,mat,sign>0)
    if not skip:
     for v in [0.,1.]:
      tube([P(i,v)for i in segments(u0,u1,9)],.019,'coachGasket',6,'Glazing rubber')
     for u in (u0,u1):tube([P(u,t)for t in segments(.021,.987,6)],.016,'coachGasket',6)
    if j>0:
     x=P(u0,0)[0]
     d=.107 if j==2 or not self.cab else .167
     x+=d
     if self.van and j==1:x=self.xposts[0]-.157
     z=self.belt-.161
     sphere('Handle recess',(x,sign*self.F(x)[0]*.991,z),(.111,.023,.036),'coachGasket',14,6)
     tube([(x+delta,sign*self.F(x)[0]*(.992+.041*sin(pi*n/4)),z+.011)for n,delta in enumerate(segments(-.093,.093,4))],.017,'brightMetal'if self.cab else m,8,'Door pull')
   for u in columns[1:]+[columns[1]+.039]:
    x=P(u,0)[0];lo=self.edge(x)+.016
    if x<self.axles[0]:continue
    top=P(u,0)[2]-.096
    path=[(x,sign*self.F(x)[0]*w,lerp(lo,top,v))for w,v in [( .968,.01),(.99,.16),(.992,.395),(.997,.633),(.997,.918),(.991,1)]]
    tube(path,.0041,'coachGasket',5,'Door shut line')
   # Deep painted sill under the side glazing.
   grid('Window base',[[P(u,0),(P(u,0)[0],sign*self.F(P(u,0)[0])[0]*.947,self.F(P(u,0)[0])[1]-.042)]for u in segments(0,1,27)],m,sign<0)
   tube([P(u,1)for u in segments(0,1,20)],.037,m,10,'Roof side')
   tube([P(u,0)for u in segments(0,1,26)],.023,m,8,'Waist moulding')
   if self.cab:tube([parent(P(u,.037),(0,sign*.014,0))for u in segments(.021,.976,22)],.009,'hubBright',5)
   for u in (0,1):
    tube([P(u,t)for t in segments(0,1,10)],.041,m,9,'Door pillar')
  for end in (0,1):
   def screen(v,t):
    x,w,z=self.cab_at(end,t,1)
    return(x+(-1 if end==0 else 1)*(.082+.028*sin(t*pi))*(1-v*v),w*v,z+.043*(1-v*v))
   grid('Laminated windscreen',[[screen(v,t)for t in segments(0,1,10)]for v in segments(-1,1,20)],self.paint if self.van and not end else 'coachGlass' if end else 'coachSolar',not end)
   for t in (0,1):tube([screen(v,t)for v in segments(-1,1,21)],.039 if t else .03,m,8,'Screen frame')
   if end:
    for a in (-.98,.014):
     b=a+.84
     tube([parent(screen(v,.062+.047*(v-a)),(.022,0,.013)) for v in segments(a,b,6)],.008,'coachBlack',6,'Wiper blade')
     tube([parent(screen(a+.832,0),(.03,0,0)),parent(screen(a+.635,.106),(.029,0,.009)),parent(screen(a+.417,.089),(.029,0,.011))],.009,'coachGasket',6,'Wiper arm')
   elif self.van:
    for i in (-1,1):box('Door seal',(-self.L-.003,.006*i,1.124),(.011,.009,1.756),'coachGasket')
  roof=[]
  for u in segments(0,1,21):
   x,w,z=self.cab_at(u,1,1)
   roof.append([(x+.082*(2*u-1)**5*(1.-v*v),v*w,z+(.075+.015*sin(u*pi))*(1-abs(v)**3.7))for v in segments(-1,1,16)])
  grid('Roof skin',roof,m)
  if self.cab:
   sphere('Fare light',(self.FA+.053,0,self.H-.007),(.128,.196,.069),'coachAmber',22,9)
   box('Roof board',(self.FA+.181,0,self.H+.001),(.043,.325,.092),'coachAmber',bevel=.013)
   label('Fare','T A X I',(self.FA+.204,0,self.H+.004),.072,'coachNumber',(pi/2,0,pi/2),extrude=.001,bevel=.00015)
  elif self.estate:
   for s in (-1,1):
    y=self.W*.65*s
    tube([(self.RA+.27,y,self.H-.039),(self.RA+.5,y,self.H+.062),(self.FA-.186,y,self.H+.054),(self.FA-.016,y,self.H-.012)],.028,'hubBright',7,'Roof rail')
 def interior(self):
  x=self.driver;floor=.241;h=.786 if self.van else .713 if self.cab else .556
  for j in range(2):
   if self.van and j:break
   xj=x-j*(1.218 if self.cab else 1.061)
   for side in (-1,1):
    y=side*self.W*.449
    sphere('Cushion',(xj-.028,y,h-.083),(.312,.256,.113),'coachLeather',14,7)
    sphere('Seat back',(xj-.198,y,h+.262),(.111,.24,.344),'coachCloth',12,8)
    for s in (-1,1):cyl('Headrest stem',(xj-.214,y+s*.072,h+.566),.009,.263,'hubBright',7)
    sphere('Head rest',(xj-.228,y,h+.686),(.096,.148,.119),'coachLeather')
    if side<0 and j==0:
     cabin_person(xj,y,h,suit='coachTweed' if self.cab else 'coachHoody',s=1.0 if self.cab else .938)
     loop((xj+.309,y,h+.269),0,.177,.017,'coachBlack')
     beam('Steering column',(xj+.41,y,h+.23),(xj+.301,y,h+.268),.029,'coachPlastic',8)
    if self.passenger and side==1 and j==1:
     cabin_person(xj,y,h,suit='coachHoody',skin='coachSkin',driving=False,s=.939)
  box('Dashboard',(self.fa-.233,0,self.belt-.111),(.432,self.W*1.716,.17),'coachPlastic',bevel=.067)
  hroof=self.H-.096
  beam('Mirror arm',(self.FA+.056,0,hroof),(self.FA+.054,0,hroof-.113),.012,'coachBlack')
  sphere('Rear view mirror',(self.FA+.052,0,hroof-.119),(.031,.136,.04),'coachLeather')
  for s in (-1,1):
   p=self.cab_at(.928,.116,s);q=(p[0]-.094,s*(self.W+.078),p[2]+.006)
   tube([p,between(p,q,.394),q],[.06,.037,.027],'coachPlastic',7,'Mirror arm')
   sphere('Side mirror',q,(.085,.099,.064 if not self.van else .114),self.paint,16,9)
   sphere('Mirror glass',(q[0]-.053,q[1],q[2]),(.033,.089,.052 if not self.van else .099),'mirrorBody',14,8)
 def ends(self):
  L=self.L;W=self.W
  front=Face(L,0,pi/2);rear=Face(-L,0,-pi/2)
  # Moulded bumpers with a recessed lower opening.
  for sign,f in [(-1,rear),(1,front)]:
   for z0,z1,depth,m in [(.156,.212,.018,'coachNet'),(.213,.257,.042,'coachGasket'),(.259,.411,.052,self.paint)]:
    vs=[]
    for t in segments(-1.,1.,28):
     a=abs(t)
     vs.append([f.p(t*W*.921,depth-.145*a**7-d,h)for d,h in ((.083,z0),(.009,z0+.004),(0,z0+.021),(-.002,z1-.018),(.006,z1),(.091,z1))])
    grid('Valance',vs,m)
   z=.376 if sign==1 else .486
   f.b(0,.051,z,.564,.041,.141,'coachBlack','Registration carrier',.008)
   f.b(0,.074,z,.531,.013,.112,'coachWhite' if sign>0 else 'coachDecal','Registration',.005)
   label('Fictional index',self.plate,f.p(0,.083,z+.002),.084,'coachNumber',(pi/2,0,f.a),extrude=.0017,bevel=.0001)
  # Intake stack. Chamfered brightwork wraps around the lower black radiator.
  gwidth=.372 if self.cab else .524 if self.van else .363
  gb=.486 if self.cab else .464;gt=.914 if self.cab else .874 if self.van else .654
  front.b(0,.009,(gt+gb)*.5,gwidth*2,.056,gt-gb,'coachNet','Intake',.028)
  path=[]
  for u,v,start in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)]:
   for a in segments(start,start+pi/2,5):
    w=(u*(gwidth-.063)+cos(a)*.071)*(1.012 if v==1 else .963)
    z=(gt-.064 if v==1 else gb+.064)+.067*sin(a)
    path.append(front.p(w,.064,z))
  tube(path,.019 if self.cab else .011,'brightMetal',8,'Polished surround',True)
  for j in range(10):
   u=(j/9-.5)*gwidth*1.786
   front.b(u,.047,(gt+gb)*.5,.009,.014,gt-gb-.052,'hubGun','Grille')
  for j in range(15 if self.cab else 7):
   z=gb+(j+1)*(gt-gb)/(16 if self.cab else 8)
   front.b(0,.049,z,2*gwidth-.069,.018,.008 if self.cab else .012,'coachGasket' if j%3 or self.cab else 'hubBright','Horizontal slot')
  for s in (-1,1):
   front.b(s*.489,.039,.272,.315,.05,.094,'coachNet','Side intake',.015)
   for j in range(3):front.b(s*.489,.066,.247+j*.024,.311,.01,.008,'coachGasket','Air intake')
   front.b(s*.492,.064,.312,.324,.012,.012,'hubBright','Light bezel')
   if self.cab:
    # Distinct circular LED signature inside a rounded rectangular lamp body.
    u=W*.641;zz=self.lightz
    sphere('Lamp nacelle',front.p(s*u,-.027,zz),(.117,.183,.172),self.paint,24,12)
    for q,d,m in [(.142,.051,'coachGasket'),(.132,.079,'hubBright'),(.122,.087,'coachSolar'),(.083,.095,'hubGun'),(.059,.108,'coachLamp')]:
     front.rod((s*u,d-.04,zz),(s*u,d,zz),q,m,32)
    loop(front.p(s*u,.095,zz),0,.107,.0093,'coachAngel',36,8)
    sphere('Lens',front.p(s*u,.101,zz),(.021,.049,.051),'coachWhite',16,8)
    front.rod((s*(u+.111),.035,zz-.118),(s*(u+.113),.051,zz-.12),.019,'coachAmber',14)
    front.b(s*.586,.048,.289,.221,.042,.018,'coachAngel','Daylight line')
    tube([(x,s*(.419+.043*sin(pi*j/19)),self.F(x)[1]+.009)for j,x in enumerate(segments(self.fa+.1,L-.027,19))],.008,'brightMetal',7,'Bonnet crease')
   else:
    bot=self.lightz-.072
    g=front.offset((.667 if self.van else .59)*s,-.066,s*(.38 if self.van else .524))
    if self.van:
     # Local point direction for +X front takes +Y as horizontal.
     g.poly([(-.176,bot-.031),(.191,bot-.047),(.153,bot+.167),(-.164,bot+.13)],.0,.053,'coachBlack','Bezel')
    else:
     # Tapered outer corner tracks the wing as the panel rolls away.
     rim=[(-.195,-.014),(-.171,-.044),(.163,-.011),(.243,.052),(.296,.124),(.221,.145),(-.049,.121),(-.167,.076)]
     g.poly([(s*u,bot+z)for u,z in rim],-.056,.086,'coachBlack','Tapered light')
     tube([g.p(s*u,.087,bot+z)for u,z in rim],.007,'hubBright',6,'Lens surround',True)
    for u in (-.09*s,.041*s):
     g.rod((u,.073,bot+.044),(u,.112,bot+.044),.045,'hubBright',20)
     g.rod((u,.11,bot+.044),(u,.119,bot+.044),.035,'coachLamp',16)
    g.b(.127*s,.086,bot+.057,.042,.018,.066,'coachAmber','Corner light')
    tube([g.p(u,.093,bot-.018+.037*max(.0,s*u*5)**2)for u in segments(-.15,.19,9)],.008,'coachAngel',6,'Day light')
    if not self.van:
     tube([g.p(.181*s,.094,bot+.016),g.p(.26*s,.094,bot+.099)],.008,'coachAngel',6)
     front.b(s*.444,.025,.51,.241,.027,.045,'hubGun','Chrome accent')
     front.b(s*.372,.049,.463,.061,.024,.136,self.paint,'Split grille')
    else:
     for j in (-1,1):front.b(j*.398,.071,.638,.146,.022,.108,'hubGun','Recess')
   # Tail lamps wrap around both quarters.
   u=W*(.775 if self.cab or self.van else .684)
   z=.837 if self.cab or self.van else .777
   w=.129 if self.cab or self.van else .326
   h=.44 if self.cab or self.van else .178
   t=rear.offset(s*u,-.033,s*.247)
   sphere('Tail housing',(-L+.013,-u*s,z),(.07,w*.639,h*.554),'coachRed',18,11)
   t.b(0,.071,z,w,.038,h,'coachRed','Tail moulding',.016)
   for j in range(3):
    t.b(0,.097,z+h*(j-1)*.213,.918*w,.013,.141*h,'coachWhite' if j==1 else 'coachStop','Stop bar',.012)
   t.b(0,.088,z-h*.421,w*.854,.025,.091*h,'coachAmber','Indicator')
   rear.b(s*.513,.065,.323,.206,.018,.036,'coachStop','Reflector')
  if self.van:
   for s in (-1,1):
    # Rub strip runs across the unglazed sliding delivery door.
    box('Sliding rail',(-1.369,s*.954,1.264),(1.957,.026,.041),'hubBright')
    box('Delivery cladding',(-.071,s*.986,.521),(2.13,.041,.116),'coachGasket')
    rear.b(.241*s,.037,1.169,.065,.076,.191,'coachBlack','Rear door pull')
   rear.b(0,.007,.458,.566,.091,.148,'coachGasket','Number bracket')
  front.b(0,.067,gt+.008,.121,.018,.023,'hubBright','Marque')
  rear.b(0,.018,.828,.187,.044,.027,'hubBright','Lift handle')
  rear.b(0,.043,.808,.116,.011,.022,'coachGasket','Release')
  if not self.cab and not self.van:
   box('Tail lip',(self.RA-.051,0,self.H-.063),(.185,self.W*1.25,.046),self.paint,bevel=.018)
 def make(self,id):
  name='Traffic · '+id
  with prototype(name):
   self.lower();self.windows();self.interior();self.ends()
  return dict(name=name,r=self.tyre,axles=self.axles,track=self.track,L=self.L)
def materials():
 import bpy,finishes
 for k in PALETTE:
  m=bpy.data.materials.get(k)
  if not m:continue
  b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  paint=k in ('coachJet','coachBerry','coachPebble','coachAzure','coachBone','coachLeaf','coachBus','coachDusk','coachGold')
  alloy=k in ('brightMetal','hubBright','hubGun','mirrorBody')
  optic=k in ('coachGlass','coachSolar')
  rubber=k in ('tyreTrack','rubberTyre','coachGasket','coachBlack')
  lamp=k in ('coachStop','coachLamp','coachAmber','coachAngel','coachRed')
  b.inputs['Metallic'].default_value=.476 if paint else .924 if alloy else .71 if optic else .028
  b.inputs['Roughness'].default_value=.217 if paint else .186 if alloy else .081 if optic else .118 if lamp else .516 if rubber else .643
  if paint or alloy or lamp:
   b.inputs['Coat Weight'].default_value=.94 if paint else .64 if lamp else .344
   b.inputs['Coat Roughness'].default_value=.104 if paint else .061
   b.inputs['Coat IOR'].default_value=1.492
  if lamp:
   b.inputs['Emission Color'].default_value=(1,.919,.786,1) if k in ('coachLamp','coachAngel') else finishes.colour(k)
   b.inputs['Emission Strength'].default_value={'coachLamp':2.97,'coachAngel':3.648,'coachAmber':1.934,'coachStop':1.507,'coachRed':.137}[k]
   m.cycles.emission_sampling='NONE'
  if optic:
   nt=m.node_tree;n=nt.nodes;l=nt.links;t=n.new('ShaderNodeBsdfTransparent');f=n.new('ShaderNodeFresnel');mix=n.new('ShaderNodeMixShader');fall=n.new('ShaderNodeMapRange')
   f.location=(193,-56);fall.location=(468,-57);mix.location=(1312,354);t.location=(967,527)
   t.inputs[0].default_value=(.745,.81,.833,1) if k=='coachGlass' else (.49,.574,.626,1)
   for j,v in enumerate((.0,.855,.207 if k=='coachGlass' else .337,.994),1):fall.inputs[j].default_value=v
   l.new(f.outputs[0],fall.inputs[0]);l.new(fall.outputs[0],mix.inputs[0]);l.new(t.outputs[0],mix.inputs[1]);l.new(b.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],n['Material Output'].inputs[0]);n['Material Output'].location=(1575,270)
