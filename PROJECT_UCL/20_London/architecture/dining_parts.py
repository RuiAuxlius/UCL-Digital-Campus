"""Loose fittings, rolled upholstery, moulded seats and crockery for Wilkins.
All positions are metric. Frame headings are CCW from a chair looking along +Y.
"""
import geo as g
from teaching_parts import Room,frame,screen,O,T,edge
import campus_api as cap
from random import Random
from math import pi,tau,sin,cos,hypot,atan2
Z=-3.474
P=Room(z=Z)
W='rfPorcelain';I='rfCoal';J='rfInox';V='rfOxblood';D='rfEspresso';B='rfBirch';K='rfMilk';E='rfGlow'
ZONE='80 Lower Refectory / '
PALETTE=dict(rfPorcelain='efece6',rfCoal='29292d',rfInox='a8a29a',rfOxblood='69353c',rfEspresso='40312b',
 rfBirch='c5986d',rfMilk='f4f1ea',rfGlow='fff1de',rfAlabaster='e8e1d8',rfOak1='61473c',rfOak2='493933',
 rfOak3='574237',rfCoir='988673',rfLimestone='c8b89e',rfPlum='592635',rfMoss='838775',rfCayenne='ac513c',
 rfOlive='937f42',rfLeaf='619741',rfBasil='2f622d',rfCider='dc8634',rfBerry='ac3830',rfSpinach='458044',
 rfBread='c38a4c',rfCrumb='e0b778',rfGrape='684951',rfCoffee='60341c',rfStock='b48962',rfHint='d8cbbd',
 rfHearth='f3c095',rfSand1='c7bba8',rfSand2='cec2b0',rfSand3='bcb19e',rfAlba='e0d6c2',rfLime='dad4be',
 rfBrass='957652',rfAsh='54413a',rfPine='5a6047',rfPumpkin='bd662b',rfKitchen='555254',rfMint='7ba99b')
def join(n,v,faces,m,b=.0,smooth=False):
 g.mesh(n,v,faces,m,smooth,b)
def turned(f,n,x,y,z,profile,m,nv=26):
 vs=[f.p(x+cos(i*tau/nv)*r,y+sin(i*tau/nv)*r,z+u)for r,u in profile for i in range(nv)]
 fs=[]
 for j in range(len(profile)-1):
  for i in range(nv):
   u=j*nv+i;l=j*nv+(i+1)%nv;fs.append((u,l,l+nv,u+nv))
 join(n,vs,fs,m,0,True)
def curveseat(m):
 # Sweep a thin, continuous double shell round a radiused seat / back transition.
 track=[(.236,.420,.177),(.222,.451,.205),(.185,.458,.213),(.066,.443,.226),
        (-.095,.442,.221),(-.153,.452,.214),(-.188,.476,.208),(-.202,.51,.202),
        (-.209,.578,.194),(-.24,.728,.178),(-.25,.789,.17),(-.255,.804,.151)]
 vs=[];fs=[];nx=11;ny=len(track);N=nx*ny
 for side in range(2):
  for j,(y,z,w)in enumerate(track):
   a,b,_=track[max(j-1,0)];c,d,_=track[min(ny-1,j+1)]
   h=hypot(a-c,b-d);u=(d-b)/h;v=(a-c)/h
   for i in range(nx):
    t=i/(nx-1)*2-1
    s=(.014+.026*max(0,(j-5)/7))*t*t-.014*side
    vs.append((t*w,y+u*s,z+v*s))
   if j:
    for i in range(nx-1):
     k=side*N+(j-1)*nx+i
     ids=(k,k+nx,k+nx+1,k+1)
     fs.append(ids[::-1] if side else ids)
 edge_loop=[j*nx for j in range(ny)]+[(ny-1)*nx+i for i in range(1,nx)]+[(j+1)*nx-1 for j in range(ny-2,-1,-1)]+list(range(nx-2,0,-1))
 for i,j in zip(edge_loop,edge_loop[1:]+edge_loop[:1]):fs.append((j,i,i+N,j+N))
 join('Moulded back',vs,fs,m,0,True)
 O.b('Seat pan',0,-.014,.426,.318,.307,.022,I,.005)
 for v in (-1,1):
  for u in(-1,1):
   O.rod('Splayed leg',(.188*u,.201*v,.018),(.136*u,.131*v,.425),.011,I,8,.014)
   O.col('Glide',u*.188,v*.201,.009,.014,.018,I,8)
  O.rod('Brace',(-.147,.155*v,.28),(.147,.155*v,.28),.008,I,6)
def table(f,w,d,wood=False):
 f.b('Laminate',0,0,.731,w,d,.044,W if not wood else B,.007)
 f.b('Chamfered undercut',0,0,.703,w-.036,d-.036,.019,'rfHint'if not wood else D,.004)
 f.b('Apron',0,0,.665,w-.139,d-.131,.072,I)
 for s in (-1,1)if w>=1.11 else(0,):
  x=s*w*.326
  f.b('Foot',x,0,.018,.431,.483,.036,I,.006)
  f.b('Square pedestal',x,0,.352,.061,.061,.651,I,.005)
  f.b('Spreader',x,0,.653,.331,.317,.015,I,.002)
def tab(f,w,d):
 table(f,w,d)
 for s in(-1,1):
  f.b('Inlay',0,s*(d*.5-.016),.731,w-.041,.004,.04,'rfHint')
def booth(f,w=5.443,end=False,rows=6):
 f.b('Under seat',0,0,.189,w,1.571,.312,I,.011)
 f.b('Recessed foot',0,0,.032,w-.19,1.36,.087,'rfKitchen')
 f.b('Spine',0,0,.155+.111*rows,w,.207,.324+.223*rows,'rfPlum')
 for j in range(rows):
  for s in (-1,1):
   f.b('Channelled back',0,(.125+.004*(rows-j))*s,.53+j*.205,w-.013,.153,.204,V,.032)
   f.rod('Rolled piping',(-w*.499,.198*s,.625+j*.205),(w*.499,.198*s,.625+j*.205),.005,'rfCayenne',6)
 for i in(-1,1):
  for j in range(4):
   f.b('Seat pad',w*(j-1.5)*.25,.494*i,.403,w*.25-.005,.618,.119,V,.029)
  f.b('Edge',0,.798*i,.389,w-.022,.015,.021,'rfPlum',.006)
  if end:
   f.b('Return',w*.477*i,.0,.547,.244,1.61,1.013,'rfPlum',.028)
def stripbench(f,w):
 f.b('Alcove',0,.064,.187,w,.646,.374,I,.007)
 f.b('Alcove',0,.07,.403,w-.011,.635,.114,V,.03)
 for j in range(3):f.b('Wing back',0,.349,.555+j*.176,w,.161,.177,V,.026)
 for s in(-1,1):
  f.b('Return',s*(w*.5-.335),-.304,.169,.653,1.304,.317,I,.014)
  f.b('Return cushion',s*(w*.5-.335),-.48,.391,.646,.671,.126,V,.032)
  f.b('End',s*(w*.5-.08),-.32,.559,.16,1.27,.834,I,.008)
def lunchtray(colour,seed):
 rng=Random(554+seed)
 O.b('Tray',0,0,.012,.418,.299,.022,colour,.007)
 for s in (-1,1):
  O.b('Grip',s*.204,0,.023,.011,.288,.021,colour,.005)
  O.b('Lip',0,s*.144,.023,.409,.01,.021,colour,.004)
 turned(O,'Stoneware',-.038,.001,.02,[(.002,.003),(.077,.003),(.117,.024),(.124,.037),(.126,.04),(.12,.04),(.092,.023),(.077,.015),(.002,.015)],K)
 O.col('Interior',-.038,0,.032,.08,.01,K,24)
 for j in range(24):
  a=j*2.4;r=.08*((j+1)/24)**.52
  x,y=-.038+r*cos(a),r*sin(a)
  if j%3==0:
   O.ball('Tomato',x,y,.066-r*.233,(.016,.016,.015),'rfBerry'if j%6 else'rfCider',8,4)
  else:
   O.b('Salad',x,y,.081-r*.295,.03,.021,.017,rng.choice(['rfBasil','rfLeaf','rfSpinach','rfCrumb']),.004,rng.uniform(0,pi))
 O.b('Napkin',-.177,0,.025,.056,.162,.009,'rfAlabaster')
 for s in(-1,1):
  O.rod('Cutlery',(-.178+s*.012,-.087,.036),(-.178+s*.012,.05,.037),.004,J,7)
  O.b('Steel',-.178+s*.012,.062,.038,.012,.046,.004,J,.001)
 turned(O,'Cup',.141,.058,.021,[(.001,0),(.029,.0),(.038,.087),(.038,.096),(.034,.096),(.032,.03),(.001,.03)],W,18)
 O.col('Tea',.141,.058,.107,.034,.002,'rfCoffee',18)
 O.ball('Bread',.141,-.066,.051,(.042,.053,.031),'rfBread',10,6)
 for i in(-1,0,1):O.b('Score',.141,-.064+i*.02,.082-.006*abs(i),.041,.005,.002,'rfCrumb',0,.31)
def ringlamp(f,r,h,d=.093,ceiling=4.246):
 turned(f,'Spun pendant',0,0,h,[(r-d*.5,-.081),(r+d*.5,-.081),(r+d*.5,.081),(r-d*.5,.081),(r-d*.5,-.081)],I,64)
 turned(f,'Ribbon',0,0,h,[(r-.393*d,-.078),(r-.393*d,-.09),(r+.393*d,-.09),(r+.393*d,-.078)],E,64)
 for i in range(4):
  a=tau*(i+.5)/4
  f.col('Suspension',r*cos(a),r*sin(a),(h+ceiling)*.5,.007,ceiling-h,J,6)
def backlight(f,y,z,c='rfGlow',w=2.6,h=.069):
 f.b('Cove',0,y,z,w,.08,h*1.48,'rfAlabaster')
 f.b('Concealed LED',0,y,z-.036,w-.058,.082,h,c)
def library():
 for i,m in enumerate([W,'rfMoss','rfCayenne',I]):
  with g.prototype('Refectory • Shell %d'%i):
   curveseat(m)
 for i,m in enumerate(['rfCoal','rfGrape','rfOlive']):
  with g.prototype('Refectory • Lunch %d'%i):
   lunchtray(m,i)
 for i,r in enumerate((1.079,3.147,.838)):
  with g.prototype('Refectory • Halo %d'%i):
   ringlamp(O,r,3.229 if i!=1 else 3.495,.117 if i==1 else .091)
 with g.prototype('Refectory • Banquette'):
  booth(O)
 with g.prototype('Refectory • Booth'):
  stripbench(O,5.072)
 with g.prototype('Refectory • Slatted ash'):
  table(O,.836,.836,True)
 with g.prototype('Refectory • Two places'):
  tab(O,1.231,.746)
 with g.prototype('Refectory • Single place'):
  tab(O,.861,.864)
 with g.prototype('Refectory • Carafe'):
  turned(O,'Carafe',0,0,0,[(0,.01),(.045,.01),(.049,.16),(.027,.211),(.027,.257),(.03,.264),(.026,.27),(.025,.269),(.025,.21),(.046,.16),(.042,.012),(0,.012)],'clearPane',14)
  O.col('Water',0,0,.069,.044,.12,'clearPane',16)
def chair(f,x,y,a,rng,jog=False):
 colour=rng.choices((0,1,2,3),weights=(38,29,22,11))[0]
 f.ins('Refectory • Shell %d'%colour,x+rng.uniform(-.028,.028),y+rng.uniform(-.028,.028),.002,a+rng.uniform(-.21 if jog else -.069,.21 if jog else .069))
def tray(f,x,y,a,rng):
 f.ins('Refectory • Lunch %d'%rng.randrange(3),x,y,.754,a+rng.uniform(-.089,.089))
def quad(f,rng,served=False):
 f.ins('Refectory • Single place',0,0)
 for j in range(4):
  t=j*T
  chair(f,.683*sin(t),-.683*cos(t),t,rng,True)
 if served:tray(f,-.102,-.176,0,rng)
def spot(i,name,p,q,lens=23,ev=.29,z=Z,focus=0,stop=4.5,shift=0):
 api=cap
 api.camera(i,name,(p[0],p[1],p[2]+z),(q[0],q[1],q[2]+z),lens)
 api.CAMERAS[i].update(ev=ev,shift=shift)
 if focus:api.CAMERAS[i].update(focus=focus,aperture=stop)
