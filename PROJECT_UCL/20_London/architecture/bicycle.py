"""The Gower three. Original city bicycles in metric dimensions.
Local +Y points forward. Steering angle, lining, guards and drivetrains use
a common frame. Motion and ground sampling are in cyclesport.py.
"""
from math import *
from geo import mesh,cyl,beam,sphere,box
import numpy as np
from portico import path_tube,rings_mesh
R=.341
FRONT=.628
REAR=-.428
CH=(.018,.294)
CRANK=.17
SADDLE=(-.145,.857)
GRIP=(.262,.482,1.044)
PAINT=['vanEnamel','delftEnamel','plumEnamel']
PALETTE=dict(vanEnamel='4A7968',delftEnamel='293640',plumEnamel='9E432F',mica='454442',chromium='9B9F9F',inkAlloy='242223',blackwall='272628',ironGrey='4D5250',steelRod='70736F',foam='2A2623',saddleHide='693B23',sidewall='AC8066',rubberGrip='262320',stopCoral='F93022',lightPearl='F9EFD6',amberInlay='FF9224',nylonSatchel='3A434B',visor='DBD7C3',mossVisor='E19A27',thistle='34343C')
def path(name,pts,r,m,n=8):
 path_tube(name,pts,[r]*len(pts),m,n)
def hub(x,w,r,m,y=0,z=0,n=24):
 beam('Machined rim',(x-w/2,y,z),(x+w/2,y,z),r,m,n)
def ring(name,section,m,y=0,z=0,angle=tau,phase=0,n=52):
 # A section is a path through (axial, radial) pairs. A closed section makes
 # a clincher bead while an open, partial sweep forms the thin mudguards.
 vs=[];fs=[];k=len(section)
 for j in range(n+1):
  t=phase+angle*j/n
  for x,r in section:vs.append((x,y+r*sin(t),z+r*cos(t)))
  if not j:continue
  for i in range(k-1):
   h=j*k+i;fs.append((h-k,h-k+1,h+1,h))
 mesh(name,vs,fs,m,True)
def thin(x,r,t,m,y=0,z=0):
 ring('Drawn alloy',[(x+cos(tau*j/8)*t,r+sin(tau*j/8)*t)for j in range(9)],m,y,z)
def tyre(k):
 for r,w,m in [(.012,.137,'inkAlloy'),(.016,.074,'chromium'),(.022,.028,'inkAlloy')]:hub(0,w,r,m,n=14)
 for s in (-1,1):
  hub(s*.033,.009,.026,'chromium',n=20)
  hub(s*.066,.009,.012,'inkAlloy',n=8)
  # Two-cross lacing to opposing sides, each spoke is a real cylinder.
  for j in range(16):
   t=tau*(j/16+(.03125 if s>0 else 0))
   a=t+copysign(.767,j%2-.5)
   p=(s*.033,.021*sin(a),.021*cos(a))
   q=(s*.003,.284*sin(t),.284*cos(t))
   beam('Butted spoke',p,q,.00111,'steelRod',5)
   beam('Nipple',q,(s*.003,.302*sin(t),.302*cos(t)),.0022,'chromium',6)
  thin(.012*s,.311,.00189,'chromium')
  if k!=1:
   ring('Wall',[(s*.014,.308),(s*.017,.313),(s*.018,.318),(s*.015,.322)],'sidewall')
 ring('Clincher',[(.0182*cos(tau*i/12),R-.019+.019*sin(tau*i/12))for i in range(13)],'blackwall',n=74)
 ring('Deep V',[(-.014,.306),(-.009,.289),(-.002,.28),(.006,.283),(.014,.306),(.01,.315),(-.01,.315),(-.014,.306)],'inkAlloy' if k!=0 else 'ironGrey')
 for i in range(0,64,2):
  t=tau*i/64
  for s in (-1,1):
   u=t+.033*s
   beam('Sipe',(0,.341*sin(t),.341*cos(t)),(.011*s,.337*sin(u),.337*cos(u)),.00112,'ironGrey',4)
 beam('Valve',(0,0,-.291),(0,0,-.232),.0032,'chromium')
 beam('Valve cap',(0,0,-.248),(0,0,-.231),.004,'inkAlloy')
 sphere('Spoke reflector',(.001,.167,.006),(.0048,.052,.013),'amberInlay',10,6)
 # Floating brake rotor and carrier on the left side.
 ring('Rotor',[(-.048,.079),(-.048,.059),(-.045,.059),(-.045,.079),(-.048,.079)],'chromium',n=32)
 for j in range(6):
  a=tau*j/6
  beam('Rotor pin',(-.047,.021*sin(a),.021*cos(a)),(-.047,.062*sin(a+.427),.062*cos(a+.427)),.0041,'mica',6)
  for i in range(3):hub(-.049,.002,.0033,'inkAlloy',.073*sin(a+i*.298),.073*cos(a+i*.298),6)

def crank():
 # Local crank assembly, pedal bearings and the drive-side chainring.
 hub(0,.101,.024,'inkAlloy')
 for s in (-1,1):
  beam('Crank arm',(s*.068,0,0),(s*.089,0,CRANK*s),.0144,'chromium',10,.0106)
  hub(s*.09,.038,.011,'inkAlloy',0,CRANK*s,12)
  hub(s*.074,.009,.016,'inkAlloy',n=10)
  hub(s*.078,.004,.008,'chromium',n=6)
 for r,w in [(.084,.0037),(.069,.0035)]:
  ring('Sprocket',[(.057,r),(.057,r-.008),(.057+w,r-.008),(.057+w,r),(.057,r)],'inkAlloy')
  for j in range(42):
   t=tau*j/42
   beam('Chainring teeth',(.059,r*sin(t),r*cos(t)),(.059,(r+.0031)*sin(t),(r+.0031)*cos(t)),.0024,'steelRod',4)
 for j in range(5):
  t=tau*j/5;beam('Spider',(.058,.012*sin(t),.012*cos(t)),(.058,.082*sin(t),.082*cos(t)),.006,'steelRod',8)
def pedal():
 for s in (-1,1):
  box('Platform',(0.,s*.038,0),(.101,.012,.014),'inkAlloy')
  box('Reflective edge',(0,s*.046,0),(.06,.003,.011),'amberInlay')
  box('End cap',(s*.046,0.,0.),(.009,.084,.014),'inkAlloy')
  for j in range(4):box('Tooth',(-.036+j*.024,s*.036,.008),(.006,.007,.004),'chromium')
 hub(0,.099,.009,'ironGrey',n=10)
def drivechain():
 y,z=CH
 for i in range(6):hub(.043+.00234*i,.003,.047-.0035*i,'steelRod',REAR,R,17)
 q=[]
 for cy,cz,r,start in [(y,z,.087,0),(REAR,R,.036,pi)]:
  q.extend([(.06,cy+r*sin(start+t*pi/20),cz+r*cos(start+t*pi/20))for t in range(21)])
 q.append(q[0])
 path('Roller chain',q,.0048,'ironGrey',7)
 for v,w in zip(q,q[1:]):
  count=round(dist(v,w)/.0121)
  for h in range(count):
   a,b,c=tuple(p+h/count*(o-p)for p,o in zip(v,w))
   hub(a,.011,.0026,'chromium',b,c,5)
 beam('Cage',(.049,REAR,R),(.056,REAR-.04,R-.108),.009,'inkAlloy',6)
 hub(.057,.014,.022,'inkAlloy',REAR-.04,R-.106,9)
def rear(k):
 # Full rear guard, red lens, rack with a rolled-top pannier.
 r=R+.023
 ring('Guard',[(-.026,r-.006),(-.019,r),(.0,r+.003),(.019,r),(.026,r-.006)],'mica',REAR,R,pi*1.055,-2.148,32)
 for s in (-1,1):
  u=s*.048
  for p,q in [((u,REAR-.262,.746),(u,REAR+.134,.746)),((u,REAR-.251,.738),(s*.069,REAR,R)),((u,REAR+.075,.74),(s*.068,REAR,R)),((u,REAR+.124,.746),(.0,-.118,.748))]:beam('Rack',p,q,.005,'inkAlloy')
 for j in range(6):beam('Rack stay',(-.048,REAR-.26+.078*j,.745),(.048,REAR-.26+.078*j,.745),.005,'inkAlloy')
 box('Rear lamp',(0.,REAR-.268,.72),(.089,.034,.056),'inkAlloy')
 box('Reflector',(0.,REAR-.286,.722),(.072,.004,.041),'stopCoral')
 if k==1:return
 a=-.139
 rings=[]
 for z,r,b in [(.383,.037,.107),(.392,.066,.137),(.511,.083,.146),(.696,.083,.154),(.727,.079,.141),(.763,.057,.148),(.77,.024,.141)]:
  rings.append([(a+r*copysign(abs(cos(i*tau/20))**.66,cos(i*tau/20)),REAR-.051+b*copysign(abs(sin(i*tau/20))**.78,sin(i*tau/20))+.029*(z-.54),z+.0052*sin(i*.921))for i in range(20)])
 rings_mesh('Waterproof pannier',rings,'nylonSatchel'if k==0 else'mossVisor')
 for t in [-.131,.026]:
  path('Bag fastening',[(a,REAR+t,.777),(a-.073,REAR+t,.759),(a-.088,REAR+t,.714),(a-.081,REAR+t,.651)],.008,'foam',6)
  box('Clip',(a-.081,REAR+t,.648),(.012,.039,.027),'inkAlloy')
 box('Reflective label',(a-.086,REAR-.049,.487),(.005,.102,.026),'visor')

def frame(k):
 y,z=CH;rear(k);drivechain();paint=PAINT[k]
 h0=(0,.53,.723);h1=(0,.478,.879)
 post=(0,-.117,.716)
 beam('Down tube',h0,(0,y,z),.024,paint,14,.022)
 beam('Top tube',h1,post if k!=2 else (0,-.061,.502),.018,paint,14,.016)
 beam('Seat tube',(0,y,z),post,.019,paint,14,.018)
 beam('Polished rail',post,(0,-.151,.833),.014,'chromium',12)
 beam('Seat binder',post,(0,-.121,.734),.022,'inkAlloy',16)
 beam('Stem',h0,h1,.023,paint,16)
 for a,b in [(.859,.875),(.723,.737),(.879,.893),(.896,.906)]:
  u=.478-(a-.879)*.319
  beam('Head cups',(0,u,a),(0,u-.002,b),.025,'chromium',18)
 # Leather saddle, cantle, and chromed rails.
 sadd=[]
 for z0,f,w in [(.813,.074,.024),(.84,.104,.067),(.854,.12,.076),(.864,.113,.065),(.868,.08,.036),(.869,.012,.007)]:
  sadd.append([(w*cos(t)*(1-.43*sin(t)),-.127+f*sin(t),z0+.016*max(0.,-sin(t)))for t in [tau*i/20 for i in range(20)]])
 rings_mesh('Saddle',sadd,'saddleHide' if k==0 else 'inkAlloy')
 for s in (-1,1):
  beam('Chainstay',(s*.02,y,z),(s*.068,REAR,R),.013,paint,10,.008)
  beam('Seatstay',post,(s*.068,REAR,R),.01,paint,10,.008)
  path('Front fork',[(0.,.538,.708),(s*.04,.542,.686),(s*.058,.559,.653),(s*.058,.615,.386),(s*.058,.628,R)],.014,paint,10)
  beam('Blade tip',(s*.058,.638,.371),(s*.058,.63,.332),.009,'chromium',8)
  beam('Saddle rails',(s*.016,-.186,.829),(s*.016,-.068,.833),.004,'steelRod',6)
  for t in [-.34,-.89]:beam('Rear stay',(s*.058,REAR,R),(s*.019,REAR-.353*cos(t),R+.353*sin(t)),.0025,'steelRod',6)
 ring('Front guard',[(-.021,R+.015),(0,R+.021),(.021,R+.015)],'mica',FRONT,R,2.056,-1.487,39)
 for centre in [FRONT,REAR]:
  box('Caliper',(-.057,centre-.045,R+.048),(.026,.053,.036),'inkAlloy')
 for f in [.59,.619,.658,.731,.756]:
  u=(.53-.018)*f+.018;h=(.723-.294)*f+.294
  beam('Transfer',(0,u,h),(0,u+.006,h+.005),.0243,'visor',16)
 gx,gy,gz=GRIP
 beam('Quill',(0,.474,.886),(0,.442,1.001),.017,'inkAlloy',14)
 beam('Bar clamp',(0,.442,1.),(0,.536,1.022),.018,'inkAlloy',12,.013)
 for s in (-1,1):
  path('Flat bar',[(0,.536,1.022),(s*.093,.534,1.022),(s*.139,.52,1.036),(s*.199,gy+.016,gz),(s*.308,gy-.013,gz)],.012,'chromium')
  beam('Grips',(s*.205,gy+.017,gz),(s*.319,gy-.014,gz),.017,'rubberGrip',14)
  for i in range(8):
   u=.226+i*.012;v=gy+.011-i*.0032
   beam('Pattern',(s*u,v,gz),(s*(u+.003),v-.0009,gz),.0176,'ironGrey',9)
  beam('Lever clamp',(s*.172,gy+.025,gz),(s*.179,gy+.022,gz),.021,'inkAlloy',9)
  path('Brake lever',[(s*.178,.517,gz),(s*.185,.548,gz-.012),(s*.201,.558,gz-.019),(s*.283,.543,gz-.026)],.0046,'inkAlloy')
  path('Bowden cable',[(s*.181,.543,gz-.012),(s*.129,.574,.978),(s*.047,.58,.91),(-s*.044,.543,.85),(-s*.078,.521,.792),(-.061,.58,.379)]if s==1 else [(s*.184,.534,gz),(s*.133,.635,1.009),(s*.064,.659,.841),(-s*.037,.629,.792),(-s*.053,.537,.766),(.033,.426,.749),(0.,.074,.692),(-.023,-.156,.654),(-.068,REAR,.416)],.0027,'ironGrey')
 beam('Dynamo housing',(0,.541,.761),(0,.602,.769),.027,'inkAlloy',15,.037)
 beam('Front lamp',(0,.61,.769),(0,.619,.77),.032,'lightPearl',18,.024)
 cyl('Bell',(.146,.528,1.066),.025,.021,'chromium',14,.013)
 if k==2:
  # A small front rack with a woven basket and an inner rigid carrier.
  for y,z in [(.687,.733),(.867,.731)]:
   beam('Base cross',(-.153,y,z),(.153,y,z),.005,'ironGrey')
   for s in (-1,1):beam('Basket fork',(s*.071,FRONT,R),(s*.133,y,z),.004,'ironGrey',7)
  def hull(t,h):
   return (copysign(abs(cos(t))**.61,cos(t))*(.145+.04*h),.771+copysign(abs(sin(t))**.62,sin(t))*(.092+.025*h),.739+.226*h)
  for i in range(40):
   beam('Stave',hull(tau*i/40,0.),hull(tau*i/40,1.),.0035,'saddleHide',6)
  for i in range(16):
   path('Rattan',[hull(tau*j/32,i/15.)for j in range(33)],.0064,'sidewall',5)
def helmet(code,v,variant):
 h=float(v[:,2].max());high=v[v[:,2]>h-.074]
 x,y,_=np.mean(high,axis=0);z=h-.071
 m=['mossVisor','thistle','visor'][variant]
 # Vented shell with a lower rubber band. The vents are shadowed lips.
 rows=[]
 for a in (-.177,-.05,.116,.337,.59,.842,1.066,1.315,1.542):
  rows.append([(x+.118*cos(t)*cos(a),y+.146*sin(t)*cos(a)+.012,z+.117*sin(a)+.022*sin(t)*cos(a))for t in [tau*j/30 for j in range(30)]])
 rings_mesh('Helmet shell',rows,m)
 for i in range(9):
  t=tau*i/9
  path('Vent',[(x+.118*cos(t)*cos(a),y+.147*sin(t)*cos(a)+.012,z+.118*sin(a)+.022*sin(t)*cos(a))for a in np.linspace(.352,1.047,9)],.0087,'thistle' if variant!=1 else 'inkAlloy')
 path('Brow',rows[0]+[rows[0][0]],.005,'inkAlloy')
 for s in (-1,1):
  path('Webbing',[(x+s*.109,y-.043,z-.017),(x+s*.092,y+.022,z-.148),(x+s*.047,y+.059,z-.191),(x,y+.063,z-.189)],.006,'foam')
  beam('Fastener',(x+s*.092,y+.021,z-.146),(x+s*.112,y+.081,z),.0046,'foam')

