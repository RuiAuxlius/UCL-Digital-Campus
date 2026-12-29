"""Panel doors, thresholds, lettering and the distinct carved surround at No 16.
A partly broken pediment and a foliated frieze let the two lights above it read
through to the entrance return. All lettering uses real raised contours.
"""
from form import *
from quoin_iron import lathe,frond,flourish
import titling
def prepare():
 with g.prototype('GS • address'):
  box(0,0,0,.502,.026,.159,'plaque','Enamelled address',.003)
  box(0,.014,-.067,.499,.008,.019,'porc','Ruling')
  titling.cast(-.079,.0133,.021,'Gordon Square',.0267,.008,.00068,'enamel',False)
  titling.cast(-.071,.0133,-.003,'Entrance at rear of Building',.0141,.009,.00068,'enamel',False)
  titling.cast(.168,.0133,-.062,'UCL',.0657,-.018,.0047,'porc',False)
  for s in (-1,1):
   line((.234*s,.012,.057),(.234*s,.016,.057),.003,'graphite','Stud',8)
 with g.prototype('GS • pull'):
  # Pivot, backplate, rose and turned brass button.
  for i,j,r,t,m in ((.0,.014,.063,.064,'bronze'),(.014,.021,.059,.052,'gilt'),(.018,.044,.031,.018,'bronze'),(.041,.063,.017,.029,'gilt'),(.055,.086,.037,.049,'gilt'),(.086,.102,.049,.041,'bronze'),(.102,.112,.042,.03,'gilt'),(.112,.115,.03,.026,'gilt')):
   line((0,i,0),(0,j,0),r,m,'Turned door furniture',20,t)
  for s in (-1,1):line((0,.011,.053*s),(0,.018,.053*s),.003,'graphite','Fixing',6)
 with g.prototype('GS • square catch'):
  box(0,0,0,.048,.022,.108,'graphite','Escutcheon',.003)
  box(0,.015,0,.033,.013,.08,'bronze','Escutcheon',.002)
  line((0,.022,.011),(0,.025,.011),.009,'iron','Keyhole',13)
  box(0,.024,-.004,.01,.006,.02,'iron','Keyhole')
 with g.prototype('GS • rosette'):
  for i in range(9):
   a=i*tau/9
   frond(0.,0.,0.,.049*sin(a),.049*cos(a),.013,'oaklight','Rosette')
  dot(0,.022,0,(.014,.009,.013),'oakblood','Punch',9,5)
 with g.prototype('GS • leaf bead'):
  frond(.0,.0,-.012,.0,.025,.0065,'oaklight','Lamb’s tongue')
  for h in (-1,1):frond(.0,.0,-.008,.014*h,.016,.004,'oakgrain','Acanthus',curl=-.002*h)
 with g.prototype('GS • button'):
  dot(0.,0.,0.,(.0054,.0046,.0068),'oakgrain','Bead',7,4)
def rectangle(x,d,z,w,h,gauge,t,m,n,bev=.0):
 for k in (-1,1):
  box(x+k*.5*(w-gauge),d,z,gauge,t,h,m,n,bev)
  box(x,d,z+k*.5*(h-gauge),w-2*gauge,t,gauge,m,n,bev)
def panel(x,y,z,w,h,wood=False):
 # The middle field sits proud, the bead runs around an actual reveal.
 m0,m1,m2,m3,m4=('oakgrain','oaklight','oakdeep','oakblood','oakgrain')if wood else('bootblack','doorcoat','ebony','doorcoat','purpleBlack')
 box(x,y-.004,z,w,.016,h,m2,'Hollow field')
 inset=0.
 for width,rise,m in ((.016,.021,m3),(.007,.028,m1),(.019,.013,m2),(.008,.015,m0),(.016,.023,m3)):
  rectangle(x,y+rise-.006,z,w-inset*2,h-inset*2,width,.025,m,'Ogee field',.0017 if wood else .0)
  inset+=width
 box(x,y+.018,z,w-2*inset,.018,h-2*inset,m4,'Floating panel',.0022 if wood else .0)
 if wood:
  for k in (-1,1):
   for i in range(1,round(h/.0184)):
    g.instance('GS • button',loc(x+k*(w*.5-.009),y+.035,z-h*.5+h*i/round(h/.0184)))
   for i in range(1,round(w/.0184)):
    g.instance('GS • button',loc(x-w*.5+w*i/round(w/.0184),y+.035,z+k*(h*.5-.009)))
def slope(u,v,rise,t,depth,m,n='Raking moulding'):
 length=math.dist(u,v);theta=atan2(v[2]-u[2],v[0]-u[0])
 g.box(n,loc(.5*(u[0]+v[0]),.5*(u[1]+v[1])+depth,.5*(u[2]+v[2])),(length,t,rise),m,rot=(0.,-theta,0.))
def carved(x,d,h):
 # Hard wood portal of No 16. Clear opening ~1.025 m in a deeper stone recess.
 for k in (-1,1):
  i=x+k*.608
  box(i,d-.026,h+1.303,.218,.202,2.606,'oakdeep','Walnut doorcase',.006)
  box(i,d+.043,h+.109,.224,.103,.213,'oakblood','Splayed foot',.003)
  for e,t,v,m in ((.051,.035,.073,'oakgrain'),(.014,.059,.049,'oakblood'),(.088,.019,.061,'oaklight'),(-.076,.069,.051,'oakgrain'),(-.098,.024,.067,'oaklight')):
   box(i+e*k,d+v,h+1.382,t,.061,2.338,m,'Reeded jamb',.002)
  for j in range(89):g.instance('GS • leaf bead',loc(i+k*.019,d+.093,h+.244+j*.02582))
  for j in range(123):g.instance('GS • button',loc(i-k*.067,d+.102,h+.239+j*.01872))
  box(i+k*.015,d+.011,h+2.447,.269,.162,.296,'oakblood','Shoulder',.006)
  box(i+k*.134,d+.092,h+2.433,.024,.032,.278,'oaklight','Bolection',.002)
 run(x-.736,x+.736,h+2.366,[
  (.014,d+.127,'oaklight'),(.042,d+.099,'oakgrain'),(.026,d+.079,'oakdeep'),(.008,d+.095,'oaklight'),
  (.057,d+.081,'oakgrain'),(.013,d+.122,'oakblood'),(.019,d+.132,'oaklight'),(.013,d+.111,'oakdeep'),
  (.126,d+.093,'oakdeep'),(.02,d+.131,'oakgrain'),(.021,d+.089,'oakdeep'),(.011,d+.163,'oaklight'),
  (.049,d+.121,'oakdeep'),(.02,d+.146,'oakgrain'),(.031,d+.179,'oakblood'),(.013,d+.187,'oaklight')],'No 16 • carved frieze',d-.093)
 for j in range(57):
  box(x-.721+j*.02575,d+.136,h+2.754,.014,.037,.028,'oaklight','Dentil')
  g.instance('GS • leaf bead',loc(x-.723+j*.02578,d+.108,h+2.433))
 for j in range(-3,4):
  px=x+.196*j
  if abs(j)in(1,3):
   g.instance('GS • rosette',loc(px,d+.13,h+2.625))
   for s in(-1,1):frond(px+s*.014,d+.103,h+2.573,s*.094,.049,.014,'oakgrain','Leaf',-.013*s)
  else:
   for k in (-1,1):
    flourish(px+.068*k,d+.124,h+2.613,.041,k,'oakgrain','Vine scroll',15,-pi*.63,1.349,.0087)
    for p in range(3):
     frond(px,d+.118,h+2.57,(p+.65)*k*.024,.109-p*.004,.0148,'oaklight' if p==1 else 'oakblood','Low relief',-.005*k)
  dot(px,d+.146,h+2.597,(.008,.007,.014),'oakblood','Drop',8,5)
 for k in (-1,1):
  # Broken pediment exposes the central transom.
  outer=(x+k*.747,d,h+2.851);inner=(x+k*.171,d,h+3.083)
  extrude([(outer[0],h+2.847),(inner[0],h+2.847),(inner[0],h+3.067)],d+.016,d+.098,'oakdeep','Broken raking panel')
  for th,y,t,q,m in ((.026,.169,.049,.0,'oaklight'),(.029,.154,.058,-.028,'oakblood'),(.019,.138,.045,-.051,'oakgrain'),(.012,.161,.036,.019,'oakblood')):
   a,b=[(u,v,z+q)for u,v,z in (outer,inner)]
   slope(a,b,th,t,y,m)
  for j in range(17):
   t=(j+.5)/17
   g.box('Raked dentil',loc(x+k*(.698-.532*t),d+.134,h+2.803+t*.218),(.017,.036,.025),'oakgrain',rot=(0.,.378*k,0.))
  box(x+.174*k,d+.083,h+2.955,.036,.106,.212,'oakblood','Return')
 lathe(x,d+.085,h+2.843,[(0,.068),(.016,.062),(.026,.039),(.054,.038),(.067,.059),(.078,.056)],'oakgrain','Finial base',10)
def entrance(num,x,d,z,head):
 warm=num in(19,22,23)
 wood=num==16
 w=1.50 if wood else 1.514
 panelw=1.013 if wood else .987
 depth=d-(.298 if wood else .224)
 aft=depth-.084
 # The lower sill spans the full square throat.
 wall(x-w/2-.02,x+w/2+.02,depth-.167,d+.144,z-.119,z-.014,'kerb','Threshold',.007)
 wall(x-w/2-.04,x+w/2+.04,depth-.082,d+.139,z-.043,z+.008,'porc','Threshold • nosing',.004)
 wall(x-w/2-.022,x+w/2+.022,d-.685,d-.642,z,head,'lamp'if warm else'dark','Hall behind transom')
 case='oakdeep'if wood else 'porc'
 outline='oakblood'if wood else 'cream'
 aperture(x,z,head,w,depth-.037,.068,case,'Splayed lining',.174)
 box(x,aft-.067,(z+head)*.5,w,.022,head-z,'glOchre'if warm else'glClear','Glazed transom and side lights')
 doorH=2.384 if wood else 2.298
 box(x,depth-.053,z+doorH/2,panelw,.088,doorH,'oakgrain' if wood else'bootblack','Front door',.0045)
 outlineH=z+doorH
 for k in (-1,1):
  t=x+k*(panelw/2+.036)
  box(t,depth-.023,z+doorH*.5,.076,.161,doorH,case,'Door post')
  box(t,depth+.058,z+doorH*.5,.043,.032,doorH,outline,'Stop bead',.004)
  nx=x+k*(panelw/2+.119)
  box(nx,depth-.017,z+.509,.177,.137,1.017,outline,'Sidelight dado')
  if not wood:
   box(t,depth-.067,(head+outlineH)*.5,.063,.12,head-outlineH,case,'Fanlight architrave')
   box(nx,depth+.009,z+1.047,.184,.214,.076,'porc','Sidelight • shelf')
   box(nx,depth+.017,z+.996,.156,.192,.028,'drizzle','Sidelight • shelf')
 for k in (-1,1):
  for a,b in ((.103,.357),(.461,.807),(.849,.952))if wood else((.103,.358),(.443,.904)):
   panel(x+k*panelw*.213,depth-.012,z+(a+b)*.5*doorH,panelw*.341,doorH*(b-a),wood)
 if wood:carved(x,depth,z)
 else:
  ar=outlineH+.004
  run(x-w/2,x+w/2,ar,[(.023,depth+.074,'porc'),(.094,depth+.063,'cream'),(.032,depth+.106,'porc'),(.02,depth+.071,'drizzle')],'Transom',depth-.121)
  titling.cast(x,aft-.0545,outlineH+.366,str(num),.211,.007,.004,'porc' if not warm else'bootblack',False)
  # A notice hangs inside a contrasting protective sleeve on three of the doors.
  if num in (17,19,22):
   box(x,depth+.046,z+1.374,.236,.005,.305,'paper','Notice • sleeve')
   for j in range(9):
    box(x-((.006*j)%.019)+.01,depth+.049,z+1.441-j*.018,.175 if j not in (2,6)else .111,.0007,.0024,'ash','Notice • rules')
 g.instance('GS • pull',loc(x,depth+.004,z+.954))
 g.instance('GS • square catch',loc(x+panelw*.396,depth+.009,z+1.123))
 for h in (.887,1.35):
  line((x+panelw*.39,depth+.003,z+h),(x+panelw*.39,depth+.028,z+h),.021,'gilt','Rose',12)
 plaque=1.131 if num<21 else -1.111
 g.instance('GS • address',loc(x+plaque,d+.052,z+1.589))
 titling.cast(x+plaque-.181,d+.0653,z+1.61,str(num),.0267,.008,.0007,'enamel',False)
 if num in(16,17,19,20,24):
  k=1 if num<21 else -1
  box(x+.734*k,d-.12,z+1.469,.057,.132,.217,'graphite','Call button',.003)
  box(x+.735*k,d-.041,z+1.469,.049,.031,.194,'enamel','Speaker grille')
  for q in range(5):box(x+.732*k,d-.024,z+1.549-.015*q,.031,.008,.006,'iron','Speaker slot')
  line((x+.733*k,d-.04,z+1.398),(x+.733*k,d-.02,z+1.398),.014,'gilt','Bell',9)

