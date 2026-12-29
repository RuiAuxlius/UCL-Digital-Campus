"""Measured roofline envelopes and the end of the Gower Street vista.
OSM ids exposed in survey/levels.json and original OSM source. All angles radians.
The DSM resolves the two different hospital volumes, not the detailed construction.
"""
from math import *
from pathlib import Path
from random import Random
import json,sys,geo
from geo import group,mesh,box,prism,cyl,beam,torus,label
from wings import Face
from campus_api import camera,CAMERAS
D=Path(__file__).resolve().parents[1]
levels={int(i):q for i,q in json.loads((D/'survey/levels.json').read_text()).items()}
W={i['id']:i for i in json.loads((D.parent/'19_Campus/geo/ways.json').read_text())}
EXCLUDE={4960726,5090292,310882263,5022282,440410279,701213014,192156426}
PALETTE=dict(uclhSnow='DEE0E1',uclhAl='B8C6CA',uclhRubber='263D47',uclhNight='40626A',uclhVitreous='628889',uclhLime='86B5B5',uclhIce='86ABAC',uclhGreen='568684',uclhAqua='78A2A8',uclhLamp='CCC4AC',uclhTop='86919C',uclhCore='9AA4A5',uclhLouv='41484E',uclhBlue='005A98',uclhDeep='324D5D',uclhMint='628893',gibSlab='464D4C',gibRail='80929A',gibWindow='516C6A',gibBronze='83755B',gibLight='BFBCA5',gibCap='545E60',btIvory='D0CCC7',btDove='A6A19B',btMarine='3C525F',btAlloy='B4BAB9',btLight='D83941',btScreen='243A50',btFace='697B88',btBand='9CA6AC')
R=Random(1965)
K='33 Skyline / '
tracked={}
def height(w,p):
 rec=levels.get(w['id'])
 if not rec or not rec['usable']:return None
 # The mixed-era survey can include building sites. Require a coherent plane.
 roof=rec['h50'];high=rec['h85'];low=rec['h25']
 if low<2.8 or roof<3.4 or high>4*max(low,6):return None
 if w.get('height'):
  try:
   known=float(str(w['height']).replace('m','').strip())
   if abs(known-roof)<max(2.,roof*.12):return None
   if roof<known*.50 and high<known*.66:return None
  except:pass
 # Trim aerials, allow dormers, and avoid excessively tall tree canopies.
 if high>1.56*roof:high=roof
 return round(max(2.7,min(127,.18*low+.69*roof+.13*high-.12)),2)
def prepare():
 import district
 district.wellcome=lambda:None
 district.PIECES=[row for row in district.PIECES if row[0]!=5090292]
 if 'bloomsbury' not in sys.modules:return
 import bloomsbury
 old=bloomsbury.foreground
 def measured(w,p,detail):
  H=height(w,p);q=w
  if H:
   q=dict(w,height=H)
   n=bloomsbury.num(w.get('building:levels'),0)
   if n and (n>H/2.55 or n<H/5.38):q.pop('building:levels',None)
  result=old(q,p,detail)
  if H:
   result[2]='EA composite DSM minus DTM · interpreted roof line'
   tracked[w['id']]=dict(h=H,n=result[0],p=round(p.area,2))
  return result
 bloomsbury.foreground=measured
def poly(i):return W[i]['xy']
def axes(a,b):
 x,y=a;u,v=b
 return Face((x+u)*.5,(y+v)*.5,atan2(v-y,u-x)),hypot(x-u,y-v)
def axesOut(a,b,c):
 f,w=axes(a,b)
 if (c[0]-f.x)*f.s-(c[1]-f.y)*f.c>0:f,w=axes(b,a)
 return f,w
def hospitalEdge(a,b,tower=True,corner=False,stair=False,depth=0):
 f,w=axesOut(a,b,(-132,-106)if tower else(-151,-178))
 n=16 if tower else 5
 pitch=4.15 if tower else 4.41
 count=max(1,round(w/1.63));bay=w/count
 h=n*pitch
 if w<.45:return
 for floor in range(n):
  z=pitch*floor
  f.b(0,.074,z+.163,w+.09,.27,.327,'uclhSnow','Enamelled sill')
  f.b(0,.066,z+.795,w+.045,.16,.88,'uclhAqua'if tower else'uclhLime','Opaque backpans')
  f.b(0,.12,z+1.253,w+.095,.313,.079,'uclhAl','Glazing shoe')
  f.b(0,.137,z+2.722,w+.089,.215,.077,'uclhAl','Framing rail')
  f.b(0,.124,z+3.512,w+.078,.16,.939,'uclhIce'if tower else'uclhGreen','Brise soleil')
  for j in range(count):
   u=(j+.5)*bay-w*.5
   m=R.choices(('uclhNight','uclhVitreous','uclhGreen','uclhAqua','uclhLamp','uclhDeep'),weights=(10,22,14,8,1,7))[0]
   if floor==n-1 and (stair or not tower):m='uclhLouv'
   f.b(u,.047,z+2.17,bay-.036,.101,1.916,m,'Vision zone')
   if floor<5 and R.random()<.28:f.b(u,.132,z+2.806,bay*.91,.041,.344,'uclhCore','Cassette')
  if not stair and w>2.5:
   for q in range(2 if tower else 3):
    f.b(0,.233,z+3.23+.26*q,w+.052,.355,.051,'uclhSnow','Horizontal sun control')
 for j in range(count+1):
  u=bay*j-w*.5
  f.b(u,.173,h*.5,.061,.085,h,'uclhAl','Curtain mullion')
 # White load-bearing fins on narrow returns. The glazing is continuous on the broad faces.
 if stair or not tower:
  m=max(1,round(w/(7.7 if tower else 9.42)))
  for j in range(m+1):
   x=(j/m-.5)*w
   f.b(x,.291,h*.5+(.47 if not tower else 1.27),.478 if tower else .456,.847,h+(2.54 if tower else .94),'uclhSnow','Projecting frame',.025)
   for k in range(n+1):f.b(x,.72,k*pitch+.08,.44,.018,.037,'uclhTop','Vertical joint')
  if stair:
   f.b(0,.171,h+1.156,w,.366,2.39,'uclhLouv','Service ventilation')
   for j in range(11):f.b(0,.418,h+.184+j*.208,w,.241,.06,'uclhTop','Vent blade')
 else:
  f.b(-w/2,.11,h*.5,.166,.42,h,'uclhSnow','Knuckle')
 f.b(0,.08,h-.089,w+.1,.36,.29,'uclhSnow','Main coping')
 if not tower:
  f.b(0,.12,h-.696,w,.582,1.36,'uclhSnow','Roof fascia')
  if w>4:
   f.b(0,1.18,4.164,w+.02,2.4,.071,'uclhVitreous','Glazed entrance canopy')
   f.b(0,2.356,4.141,w,.12,.182,'uclhSnow','Nose')
   for j in range(max(1,round(w/1.6))+1):
    u=(j/max(1,round(w/1.6))-.5)*w
    f.rod((u,.24,5.1),(u,2.34,4.13),.043,'uclhAl',6)
    f.b(u,1.23,4.12,.075,2.36,.14,'uclhAl','Canopy bracket')
 if corner:
  for s in (-1,1):
   for k in range(-15,15):
    u0=w*.5+k*2.32;u1=u0+s*12.15
    if max(u0,u1)<0 or min(u0,u1)>w:continue
    q0=min(w,max(0,u0));q1=min(w,max(0,u1))
    f.rod((q0-w/2,.56,4.4+abs(q0-u0)),(q1-w/2,.56,4.4+abs(q1-u0)),.057,'uclhSnow')
 return f,w
def plant(f,u,t,z,w,d):
 f.b(u,t,z+.94,w,d,1.89,'uclhTop','Services')
 f.b(u,t,z+1.975,w+.13,d+.13,.181,'uclhAl','Plantroom hood')
 for axis in (-1,1):
  for j in range(6):f.b(u,t+axis*d/2,z+.38+j*.224,w*.9,.157,.087,'uclhLouv','Acoustic louvre')
 n=max(1,int(w/d))
 for j in range(n):
  c=f.p(u+w*((j+.5)/n-.5),t,z+2.157);r=min(d*.384,w/n*.394)
  cyl('Fan ferrule',c,r,.237,'uclhLouv',20)
  torus('Fan collar',(c[0],c[1],c[2]+.114),r,.056,'uclhAl',20,5)
  for i in range(6):
   a=i*pi/3;box('Impeller',(c[0]+cos(a)*r*.5,c[1]+sin(a)*r*.5,c[2]+.128),(r*.72,.28,.042),'uclhTop',rot=a+.334)
def uch():
 group(K+'University College Hospital / Podium')
 p=poly(701213014);prism('Clinical podium',p,-.36,21.96,'uclhDeep');prism('Sedum and paving',p,21.96,22.12,'uclhCore')
 for j,(a,b)in enumerate(zip(p,p[1:]+p[:1])):
  if j in (13,14):continue
  hospitalEdge(a,b,False,corner=j in [1,2,3])
 f=Face(-151,-181,-.055)
 for i in range(4):plant(f,-6.65,-28+i*16.3,22.12,8.32,5.54)
 # A bank of profiled risers and a slightly bowed glass ward tower.
 group(K+'University College Hospital / Ward block')
 p=poly(440410279)
 # A continuous sequence of chords follows the mapped bow on the Gower Street side.
 prism('Ward floors',p,-.27,66.38,'uclhDeep')
 prism('Terrace deck',p,66.38,66.45,'uclhAl')
 for j,(a,b)in enumerate(zip(p,p[1:]+p[:1])):
  hospitalEdge(a,b,True,stair=j in (0,4,12,14,15))
 for x,y,w,d,h,a in [(-133.,-104.35,53.1,20.29,76.08,-.052),(-134.39,-120.19,11.38,17.54,76.74,-.073)]:
  f=Face(x,y,a);f.b(0,0,(66.4+h)/2,w,d,h-66.4,'uclhSnow','White upper screening',.043)
  f.b(0,0,h,w+.07,d+.1,.183,'uclhAl','Crown')
  for ang,L,r in [(0,w,d),(pi,w,d),(pi/2,d,w),(-pi/2,d,w)]:
   q=f.offset(r*.5*sin(ang),r*.5*cos(ang),ang)
   for i in range(round(L/1.651)+1):q.b(L*(i/round(L/1.651)-.5),.007,(66.4+h)/2,.022,.025,h-66.42,'uclhCore','Panel reveal')
   for i in range(4):q.b(0,.014,67.17+i*2.45,L,.019,.023,'uclhCore','Capping joint')
   if abs(ang)==pi/2:
    q.b(0,.071,h-4.78,L*.85,.148,7.94,'uclhLouv','Upper vents')
    for i in range(24):q.b(0,.166,h-1.05-i*.314,L*.85,.236,.08,'uclhTop','Raked screen')
    for i in range(4):q.b(L*(i/3-.5),.451,h-4.39,.401,.949,9.654,'uclhSnow','White blade')
 if True:
  f=Face(-132.3,-104.25,-.05)
  for k in range(4):plant(f,(k-1.5)*10.918,-.04,76.18,8.55,5.53)
  for s in (-1,1):
   for a in (-1,1):cyl('Roof beacon',f.p(s*24,a*7,76.66),.108,1.11,'btLight',10)
  for s in (-1,1):
   q=Face(-134.25,-125.43,-.07)
   q.b(s*3.884,0,38.38,2.32,7.31,76.78,'uclhSnow','Core blade')
   for j in range(24):q.b(s*3.884,3.673,3.11+j*3.09,2.32,.026,.038,'uclhTop','Core joint')
 # Euston entrance, a low glazed screen joins the podium.
 f=Face(-164.99,-151.7,-pi/2-.092)
 f.b(0,.675,5.024,22.83,1.417,1.32,'uclhSnow','Arrival canopy',.039)
 f.b(8.842,1.437,5.023,2.91,.047,1.092,'uclhBlue','Hospital blue')
 label('District sign','NHS',f.p(8.84,1.49,5.02),.93,'uclhSnow',(pi/2,0,f.a))
 label('Entrance legend','University College Hospital',f.p(-1.137,1.436,5.08),.672,'uclhBlue',(pi/2,0,f.a))
def bt():
 # Historic England 1350342, height reference. Broad shaft interrupted by a run
 # of open galleries. Most of the once-ubiquitous microwave dishes are gone.
 x,y=levels[5022282]['xy']
 group(K+'Fitzrovia / Cleveland Street')
 for i,h in [(331901548,16.37),(331901549,23.76),(331901546,24.95),(331904806,25.25),(331901553,7.65),(192156427,19.14)]:
  p=poly(i);prism('Telephone exchange',p,-.36,h,'btDove');prism('Bitumen',p,h,h+.23,'btFace')
  for a,b in zip(p,p[1:]+p[:1]):
   f,w=axesOut(a,b,(x,y-15))
   if w<4:continue
   for j in range(max(1,round(h/4.6))):
    f.b(0,.088,j*4.49+2.612,w*.936,.203,2.32,'btMarine','Steel windows')
   n=round(w/3.2)
   for k in range(n+1):f.b(w*(k/n-.5),.139,h*.5,.27,.45,h,'btIvory','Stone return')
 group(K+'Fitzrovia / BT Tower')
 def drum(z,Z,r,m,n=64,r2=None):cyl('Ring %.2f'%z,(x,y,(z+Z)/2),r,Z-z,m,n,r2)
 def spokes(n,r,phase=0):
  for j in range(n):
   a=j*tau/n+phase
   yield Face(x+r*sin(a),y-r*cos(a),a)
 def wall(a,b,r,n,ribs=44,deep=False):
  drum(a,b,r-.061,'btMarine')
  for j in range(n):
   z=a+(b-a)*j/n;dz=(b-a)/n
   drum(z,z+dz*.211,r+.029,'btBand')
   drum(z+dz*.267,z+dz*.346,r,'btFace')
   drum(z+dz-.161,z+dz,r+.071,'btAlloy')
   if deep:drum(z-.14,z+.16,r+.28,'btIvory')
  for f in spokes(ribs,r):
   f.b(0,0,(a+b)*.5,.123,.253,b-a,'btAlloy','Vertical glazing fins')
   if deep:f.b(0,.104,(a+b)*.5,.047,.146,b-a,'btIvory','Cover plate')
 drum(0,28.55,5.6,'btDove')
 drum(15.8,17.5,10.4,'btDove',64,8.84)
 wall(17.5,41.3,9.12,5)
 drum(40.63,42.49,9.419,'btIvory')
 wall(42.49,106.96,9.281,11,48,True)
 drum(106.97,108.63,9.418,'btIvory')
 drum(108.63,144.6,5.41,'btDove',48,4.28)
 for f in spokes(18,4.81):
  f.b(0,0,126.12,.124,1.36,36.4,'btIvory','Risers')
 for j in range(10):
  z=108.66+j*3.917
  drum(z,z+.21,8.151,'btAlloy')
  for iz in (z+.383,z+.802,z+1.144):torus('Open gallery rails',(x,y,iz),8.079,.038,'btAlloy',56,4)
  for f in spokes(24,8.076):
   f.b(0,0,z+.609,.066,.072,1.232,'btFace','Stanchion')
   f.rod((0,-2.87,z-.755),(0,-.321,z-.023),.062,'btIvory')
  for f in spokes(5,7.03,.4*j):
   f.b(0,0,z+1.262,.29,.279,2.11,'btFace','Equipment')
   if j%3==0:f.b(0,.312,z+1.486,.39,.23,1.462,'btIvory','Aerial blade')
 drum(143.67,145.57,6.011,'btAlloy',64,9.44)
 wall(145.57,155.98,9.432,3,44)
 wall(155.98,160.052,10.09,1,52)
 drum(160.05,163.704,9.911,'btScreen')
 drum(163.704,164.11,10.038,'btAlloy')
 wall(164.11,168.34,9.143,2)
 wall(168.34,174.01,7.83,3,36)
 drum(174.01,175.03,7.975,'btIvory')
 drum(175.04,176.95,5.9,'btMarine')
 for f in spokes(16,6.9):
  f.b(0,0,175.9,.166,.141,2.31,'btAlloy','Gantry')
  f.rod((-.84,-1.118,175),(.88,.05,177.15),.036,'btIvory')
 for f in spokes(4,1.104):
  f.rod((0,0,176),(0,-.793,188.81),.113,'btIvory',8,.065)
  for k in range(9):f.rod((0,-k*.081,176.6+k*1.336),(1.013-.077*k,-1.072,177.932+k*1.336),.044,'btBand')
 drum(185.06,189.62,.24,'btDove',12)
 drum(189.58,189.91,.156,'btLight',10)
def gibbs():
 group(K+'Wellcome / Gibbs · office bars')
 f=Face(-127.72,-11.841,-.09409)
 def screen(q,w,n,nt,facade=False,open_end=False):
  h=3.896*n;d=w/nt
  for i in range(n):
   if open_end and q.y<-46 and i==0 and 'euston'in sys.modules:continue
   z=i*3.896
   q.b(0,.092,z+.237,w+.018,.434,.445,'gibSlab','Exposed floor edge')
   q.b(0,.118,z+.526,w+.041,.298,.066,'gibRail','Transom')
   q.b(0,.109,z+3.26,w+.042,.194,.067,'gibRail','Spandrel')
   for j in range(nt):
    x=(j+.5)*d-w*.5
    q.b(x,.006,z+1.973,d-.028,.061,3.801,'clearPane' if open_end else R.choices(['gibWindow','uclhNight','uclhVitreous','gibLight'],weights=[21,4,3,2])[0],'Double skin')
    if (i+j)%6==0 and not open_end:q.b(x,.044,z+2.951,d*.977,.057,.442,'gibCap','Solar curtain')
    if facade and j%9==3:
     for sign in (-1,1):q.rod((x-d*.5*sign,.284,z+.449),(x+d*.5*sign,.284,z+3.924),.041,'gibRail')
  for k in range(nt+1):
   x=k*d-w*.5
   drop=3.896 if open_end and q.y<-46 and 'euston'in sys.modules else 0
   q.b(x,.111,(h+drop)/2,.074,.205,h-drop,'gibCap','Mullion')
   if k%4==0:q.b(x,.227,(h+drop)/2,.156,.421,h-drop,'gibRail','Support')
   if facade and k%9 in (3,4):q.b(x,.431,h/2,.27,.547,h,'gibSlab','Frame')
  q.b(0,.106,h,w+.433,.724,.34,'gibCap','Eaves')
 for sign,x,w,n in [(-1,-10.006,15.36,10),(1,12.137,11.041,6)]:
  h=n*3.896
  f.b(x,0,h*.5,w-.95,95.901,h,'gibSlab','Floor cores')
  f.b(x,0,h-.078,w+.03,96.7,.162,'gibCap','Flat roof')
  for s in [-1,1]:
   screen(f.offset(x+s*w*.5,0,s*pi/2),96.7,n,54,s==sign)
   screen(f.offset(x,48.35*s,0 if s>0 else pi),w,n,round(w/1.79))
  for i in range(n):
   for s in (-1,1):
    f.b(x,48.407*s,3.896*i+1.064,w,.234,.165,'gibRail','Exposed floor')
    for k in range(3):f.b(x+(k-1)*w*.3124,48.46*s,3.896*i+.998,.087,.137,1.108,'gibRail','Fixing')
 # Barrel vault over the laboratory offices flows into the asymmetrical glass atrium.
 group(K+'Wellcome / Gibbs · vaulted roof and atrium')
 cross=[(-18.46+i*1.042,36.19+6.086*sin(pi*(i+1)/17.911)**.787) for i in range(16)]+[(-1.7,36.99),(1.78,33.453),(5.61,30.512),(10.204,28.36),(13.88,26.339),(16.2,24.85),(17.44,23.383)]
 for i,((x,z),(X,Z))in enumerate(zip(cross,cross[1:])):
  mesh('Sloped laminated lights',[f.p(x,48.673,z),f.p(x,-48.67,z),f.p(X,-48.67,Z),f.p(X,48.673,Z)],[(0,3,2,1)],'gibWindow' if i<15 else 'clearPane')
  f.rod((x,48.774,z),(x,-48.75,z),.063,'gibRail')
  for j in range(36):
   t=-48.551+j*2.775
   f.rod((x,t,z),(X,t,Z),.121 if j%5==0 else .063,'gibCap',6)
   if i>14 and j%5==0:
    f.rod((x,t,z-.84),(X,t,Z-.84),.043,'gibRail')
    f.rod((x,t,z-.84),(X,t,Z),.052,'gibRail')
 for s in (-1,1):
  q=f.offset(2.156,48.331*s,0 if s>0 else pi)
  screen(q,8.91,7,5,False,True)
  q.poly([(-4.44*s,27.15),(4.49*s,27.15),(4.49*s,30.1),(-4.44*s,36.68)],-.044,.044,'clearPane','Gable')
  for i in range(7):
   if i==0 and s>0 and 'euston'in sys.modules:continue
   q.b(0,-1.53,i*3.896+.19,9.07,2.97,.314,'gibRail','Link bridge')
   q.b(0,-2.889,i*3.896+.979,8.93,.071,1.16,'clearPane','Glass guard')
 for u in [-16.944,16.04]:
  for t in [-30.,29.7]:
   h=41.3 if u<0 else 25.35;ctr=f.p(u,t,0)
   cyl('Scenic lift',(ctr[0],ctr[1],h/2),2.132,h,'uclhVitreous',32)
   for k in range(13):
    a=k*tau/13;cyl('Lift rails',f.p(u+2.133*cos(a),t+2.133*sin(a),h/2),.047,h,'gibRail',6)
   for k in range(int(h/3.896)+1):cyl('Lift landing',f.p(u,t,k*3.896),2.222,.195,'gibCap',32)
   cyl('Lift crown',f.p(u,t,h),2.35,.234,'gibSlab',36)
 # Flanking ranges, raised ionic order and lower rustication of the adjoining Wellcome Building.
 from district import skin,ring
 group(K+'Wellcome / Wellcome Collection')
 p=ring(poly(5090292));skin(p,7,29.904,'stone','banded')
 q,w=axesOut(poly(5090292)[0],poly(5090292)[1],(-116,67))
 for j in range(14):
  x=(j-6.5)*3.822
  for r,z,h in [(.556,7.44,.36),(.511,7.72,.176),(.463,7.935,.263),(.398,14.084,12.1),(.537,20.276,.324)]:
   cyl('Engaged colonnade',q.p(x,.61,z),r,h,'pale',18,.356 if h>7 else r)
  for s in (-1,1):
   a=q.p(x+s*.385,.761,20.576);b=q.p(x+s*.385,1.103,20.576)
   beam('Ionic roll',a,b,.214,'pale',14);beam('Ionic eye',b,q.p(x+s*.385,1.128,20.576),.125,'stone',10)
  q.b(x,.586,20.807,1.337,1.141,.18,'trim','Abacus')
 for z,d,h in [(6.74,.873,.358),(7.055,1.083,.217),(20.95,1.008,.26),(21.4,.89,.75),(21.87,1.193,.181),(22.224,1.44,.325),(23.7,.78,.241),(26.522,.627,.211)]:
  q.b(0,d*.44,z,w+.383,d,h,'pale','Entablature')
 for z in [1.421+j*.632 for j in range(9)]:q.b(0,.015,z,w,.058,.052,'granite','Rustication')
 for j in range(100):q.b((j-49.5)*(w-.34)/100,.949,22.01,.277,.379,.272,'trim','Dentils')
 label('Collection stonecut lettering','W E L L C O M E    C O L L E C T I O N',q.p(0,1.102,21.401),.587,'iron',(pi/2,0,q.a))
 for i in range(4):plant(q,(i-1.5)*9.687,-14.296,30.022,7.146,7.055)
def build():
 uch();gibbs();bt()
 for n,title,p,t,mm,s in [
 (190,'Gower Street · UCH and the Gibbs Building',(-36.5,-73.57,1.58),(-138,-77.51,8.931),25,.122),
 (191,'University College Hospital · bow and podium',(-234,-50.1,47.6),(-133,-117,36.512),26,.017),
 (192,'Gibbs and the Wellcome Collection',(-208.8,-99,13.16),(-134,4,15.1),31,.081),
 (193,'Along Euston Road',(-184,209,39.),(-151,-146,27.),58,.084),
 (194,'The dome and the BT Tower',(-15.1,161.32,45.748),(11.29,4.1,44.79),44,.061),
 (195,'Fitzrovia · the westward view',(263,-41.83,146),(32,-423,63.85),52,.104),
 (196,'The north wall of London',(-356,-180.63,192.86),(23,-6,20.91),42,0)]:
  camera(n,title,p,t,mm);CAMERAS[n]['shift']=s
def finalise(s,report):
 report['adjusted_context_heights']=len(tracked)
def apply_materials():
 import bpy
 for k in PALETTE:
  m=bpy.data.materials.get(k)
  if not m:continue
  b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  optic=k in ('uclhNight','uclhVitreous','uclhLime','uclhIce','uclhAqua','uclhGreen','uclhLamp','uclhDeep','uclhMint','gibLight','gibWindow','btMarine','btScreen','btFace')
  alloy=k in ('gibCap','gibRail','gibSlab','btAlloy','uclhAl','uclhTop','uclhSnow')
  b.inputs['Metallic'].default_value=.64 if optic else .41 if alloy else .14
  b.inputs['Roughness'].default_value=.103 if optic else .292 if alloy else .624
  if optic:
   b.inputs['Coat Weight'].default_value=.28
   b.inputs['Coat Roughness'].default_value=.139
  if k in ['uclhLamp','gibLight','btLight']:
   b.inputs['Emission Color'].default_value=(1.,.597,.352,1) if k!='btLight' else (1,.021,.007,1)
   b.inputs['Emission Strength'].default_value=.287 if k!='btLight' else 5.1
   m.cycles.emission_sampling='NONE'
