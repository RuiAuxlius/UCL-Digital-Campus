"""Bloomsbury mezzanine, printers in glazed cabinets and work stations."""
from making15_parts import *
from making15_fine import circuit,printer
from making15_shop import MEZZ,MST,LEFTW,RIGHTW
from making15_machines import rack,stool
def tools(f,z,u=0.,j=1):
 # The white boards stand off the door surface. Fit the brass hooks and
 # wooden racks separately so they also cast shadows from the side.
 f.b('Plywood tool board',u,.091,z,1.021,.042,1.022,'Ivory',.006)
 f.fr('Fine border',u,.109,z,1.017,.018,1.018,.011,'Lead')
 for i in range(7):
  a=u-.381+i*.127
  if j%4==1:
   h=.493-.031*i
   f.b('Hanger',a,.151,z+.133,.053,.073,.05,'Beech')
   f.span('Wrench',(a,.189,z+.278-h),(a,.189,z+.287),.019,'BrightSteel')
   ring('Ring',f.p(a,.193,z+.283-h),1,.032,.011,'Inox',10,5)
   for side in (-1,1):f.span('Open',(a,.189,z+.281),(a+.047*side,.189,z+.345),.022,'Steel',6)
  elif j%4==2 and i<5:
   h=.299+i*.032
   f.span('Handle',(a,.17,z+.222-h),(a,.17,z+.249),.021,'Oak')
   f.span('Grip',(a,.17,z+.222-h),(a,.17,z+.433-h),.032,'Black' if i%2 else'Honey')
   f.b('Head',a,.177,z+.278,.108,.087,.085,'Steel')
   f.b('Hanger',a,.149,z+.174,.069,.079,.049,'Pine')
  elif j%4==3:
   f.span('Handle',(a,.176,z+.298),(a,.176,z+.452),.032,'Oak',8,.025)
   f.b('File',a,.163,z+.089,.038,.039,.366,'Brushed')
   f.b('Hook',a,.15,z+.291,.089,.097,.066,'Pine')
  elif i<3:
   f.b('Ruler',a,.168,z+.114,.041,.03,.57,'Beech'if i else'Inox')
   f.b('Hook',a,.157,z+.363,.082,.106,.041,'Pine')
   for t in range(8):f.b('Tick',a-.007,.184,z+.093+t*.031,.015,.002,.004,'Ink')
  else:
   x=u+.328
   f.span('Mallet handle',(x,.164,z-.149),(x,.164,z+.327),.026,'Beech',10)
   f.b('Mallet head',x,.171,z+.299,.143,.102,.147,'Oak',.008)
   f.b('Hook',x,.162,z+.192,.079,.116,.049,'Pine')
   break
 f.b('Rail',u,.158,z-.314,.86,.102,.068,'Pine')
 for i in range(9):
  q=u+(i-4)*.091
  f.b('Screwdriver',q,.154,z-.361,.012,.011,.217,'BrightSteel')
  f.span('Grip',(q,.164,z-.28),(q,.164,z-.161),.026,'Ink' if i%2 else 'Oak',8,.031)
def back():
 layer('23 • Rear workroom / door tool boards')
 f=Face(LEFTW,BACK-.098);z=LOW
 for i in range(5):
  u=3.371+i*1.287
  f.b('Return',u,.012,z+1.148,1.289,.041,2.309,'Rule')
  f.b('Workshop door',u,.042,z+1.137,1.264,.054,2.246,'White',.005)
  f.disk('Boss',u-.492,.104,z+.968,.052,.046,'Steel')
  f.span('Pull',(u-.493,.138,z+.956),(u-.348,.138,z+.956),.017,'Steel')
  f.b('Plate',u+.582,.084,z+1.073,.019,.024,.318,'Steel')
  tools(f,z+1.61,u,i)
 f.disk('Clock',4.089,.09,z+2.351,.127,.051,'Cross',20)
 f.disk('Face',4.089,.101,z+2.351,.116,.022,'Snow',20)
 for i in range(12):
  t=i*tau/12
  f.disk('Pip',4.089+.105*cos(t),.111,z+2.351+.105*sin(t),.006,.013,'Ink',5)
 for t in (.821,2.691):f.span('Hand',(4.089,.114,z+2.351),(4.089+.086*cos(t),.114,z+2.351+.083*sin(t)),.006,'Ink',5)
 # Heated working corner, stainless table and two shelves.
 f=Face(LEFTW,21.968,pi/2)
 for j in range(4):
  f.b('Shelf',.381,.196,z+1.374+j*.298,3.503,.394,.044,'Beech')
  for i in range(4):
   x=-.919+i*.832
   f.b('Box',x,.237,z+1.523+j*.298,.613,.333,.199,'Ply' if (i+j)%2 else'Float',.009)
   f.b('Tab',x,.411,z+1.523+j*.298,.112,.018,.067,'Ivory')
  f.b('End',-.786+j*.859,.213,z+1.781,.021,.421,1.102,'Oak')
 rack(f,.668,4.332,z,.834,6,'Ivory','Steel')
 for i in range(3):
  t=.083*i
  f.span('Air line',(-1.338+t,.136,z+1.183),(-1.338+t,.136,z+2.439),.014,'Blue'if i==0 else'Copper')
 for i in range(6):
  u=-.688+i*.614
  f.b('Outlet',u,.048,z+1.151,.207,.071,.121,'Silver')
  f.disk('Plug',u,.097,z+1.149,.039,.026,'Soot')
 f.b('Torch box',1.467,.381,z+1.139,.629,.458,.437,'Azure',.009)
 f.b('Base',1.464,.529,z+.973,.711,.597,.079,'Inox')
 f.b('Controls',1.483,.621,z+1.217,.413,.043,.189,'Greywall')
 for i in range(3):f.disk('Button',1.372+.116*i,.669,z+1.201,.04,.044,('Read','Ink','Signal')[i])
 f=Face(8.124,22.134)
 rack(f,.0,3.399,z,1.086,5,'Honey','Steel')
 for s in (-1,1):f.b('Side',s*1.673,.393,z+.814,.105,1.556,.171,'GreyIron')
 for j in range(26):
  f.b('Edge warning',-1.623+j*.129,1.117,z+.889,.131,.013,.073,'Ink' if j%2 else'Safety')
 f.b('Bench centre',.0,.576,z+.927,2.744,.672,.008,'Inox')
 # Small hot-work vice and removable shielding on a steel base.
 for side in (-1,1):
  u=side*1.229
  f.b('Vice',u,.617,z+.997,.293,.258,.148,'Blue',.011)
  f.disk('Screw',u,.886,z+1.021,.031,.153,'Inox')
  f.b('Jaw',u,.504,z+1.081,.291,.051,.109,'Steel',.003)
 f.b('Guard',.0,.131,z+1.231,1.587,.017,.573,'Float')
 for u in (-.793,.793):f.b('Post',u,.131,z+1.232,.034,.052,.616,'Steel')
 # Twin covered cutters next to the stairs.
 f=Face(RIGHTW,22.572,-pi/2)
 for u in (-.937,.668):
  f.b('Laser enclosure',u,.513,z+.472,1.418,.982,.884,'Coat',.031)
  f.b('Lid',u,.529,z+1.014,1.439,.993,.241,'Blue',.031)
  f.b('Window',u,.557,z+1.133,1.308,.806,.025,'Tint')
  f.b('Tray',u,1.037,z+.577,1.206,.109,.514,'Ink',.016)
  f.b('Handle',u,1.114,z+.729,.629,.062,.051,'Lead')
  f.disk('Button',u+.469,1.071,z+1.011,.032,.062,'Signal')
  f.b('Display',u+.226,1.07,z+1.012,.155,.077,.073,'LCD')
  f.span('Extract',(u,.164,z+1.028),(u,.168,z+2.451),.077,'Zinc',10)
def printers():
 layer('24 • Mezzanine / enclosed printers')
 z=MEZ+.023
 f=Face(8.717,BACK-.094)
 rack(f,0.,8.826,z,.866,13,'White','Stone')
 for i in range(4):
  a=-3.758+i*2.411
  f.b('Cabinet',a,.245,z+1.869,1.433,.483,.813,'GreyIron')
  for j in (-1,1):
   f.b('Locker',a+.357*j,.496,z+1.872,.704,.027,.813,'White',.003)
   f.b('Pull',a+.051*j,.524,z+1.833,.017,.031,.223,'Steel')
  f.b('Down strip',a,.461,z+1.459,1.341,.144,.038,'Cold')
  f.b('Power strip',a,.029,z+1.114,1.431,.055,.104,'White')
  for j in range(3):f.disk('Socket',a-.391+j*.411,.083,z+1.111,.036,.042,'Ink')
 # Printer cabinet with two tiers, white gantries and cool lower bay.
 f=Face(LEFTW,21.983,pi/2)
 f.b('Plinth',0.,.488,z+.204,2.553,.891,.372,'Shadow')
 f.b('Rear',0.,.034,z+1.273,2.524,.082,2.144,'White')
 for j in range(2):
  h=z+.383+j*.879
  f.b('Shelf',0.,.459,h,2.429,.82,.041,'White')
  for i in (-1,0,1):
   u=i*.798
   printer(f,u,h,i,j)
 for t in range(4):f.b('Stile',-1.183+.791*t,.903,z+1.252,.041,.073,1.803,'Steel')
 f.b('Cap',0.,.442,z+2.158,2.443,.919,.051,'Inox')
 f.b('Latch',-.351,.971,z+1.254,.063,.063,.211,'Black')
 f.b('Alarm box',1.423,.156,z+1.691,.243,.262,.316,'Signal',.021)
 f.b('First aid',1.432,.194,z+1.282,.252,.331,.268,'Exit')
 f.b('Medical',1.432,.374,z+1.283,.171,.016,.05,'White')
 f.b('Medical',1.432,.374,z+1.283,.05,.016,.171,'White')
 stool(6.041,23.874,z);stool(9.255,23.684,z)
def electronics():
 layer('25 • Mezzanine / electronics and magnifiers')
 z=MEZ+.023
 f=Face(8.011,22.128)
 rack(f,.0,4.099,z,1.121,6,'Ivory','Ivory')
 for i in (-1,1):
  a=.973*i
  f.b('Board',a,.071,z+1.313,1.898,.044,.811,'White',.004)
  for k in range(4):
   u=a+.537*(k-1.5)
   f.b('Rack',u,.147,z+1.338,.244,.159,.049,'Beech')
   for j in range(4):
    x=u-.083+j*.051
    f.span('Driver',(x,.174,z+1.221),(x,.173,z+1.459),.009,'Steel',7)
    f.span('End',(x,.174,z+1.372),(x,.175,z+1.514),.018,('Crimson','Blue','Olive','Ink')[j],7)
   f.disk('Spool',u,.185,z+1.114,.071,.092,('Azure','Tea','Soot','GreyIron')[k])
   f.disk('Hub',u,.196,z+1.112,.021,.018,'Ivory')
  # Two-bar angle lamp with a lensed magnifier, hose, and a bench supply.
  q=a-.727
  f.b('Clamp',q,.813,z+.96,.131,.13,.091,'Lead')
  p=[(q,.817,z+1.009),(q-.09,.811,z+1.506),(q+.217,.787,z+1.931),(q+.682,.797,z+1.861),(q+.764,.803,z+1.761)]
  for b,c in zip(p,p[1:]):
   f.span('Arm',b,c,.024,'White',8)
   f.span('Return',(b[0]-.037,b[1],b[2]+.023),(c[0]-.037,c[1],c[2]+.023),.012,'Silver',7)
   f.disk('Hinge',b[0],b[1]+.049,b[2],.034,.091,'Steel')
  ring('Magnifier',f.p(q+.774,.803,z+1.607),1,.148,.033,'White',21)
  f.disk('Lens',q+.775,.817,z+1.607,.126,.023,'LowIron',21)
  f.disk('Rim',q+.784,.849,z+1.747,.029,.031,'Greywall')
  a0=a+.59
  f.b('Supply',a0,.437,z+1.04,.325,.398,.237,'GreyIron',.011)
  f.b('Display',a0,.649,z+1.083,.225,.031,.081,'LCD')
  for j,k in enumerate(('Red','Black','Greywall')):f.disk('Jack',a0-.078+j*.078,.673,z+.99,.023,.031,k,9)
  t=[f.p(a0+.191+.198*cos(j*.236),.476+.286*sin(j*.236),z+.913+.417*sin(j*.127))for j in range(13)]
  path('Fume arm',t,.029,'Soot',8)
  for h in (0.,.012,.024,.036,.048):
   t=[f.p(a-.097+.095*cos(j*.628),.657+.104*sin(j*.628),z+.935+h)for j in range(11)]
   path('Cable',t,.008,'Blue' if i==-1 else'Signal',5)
  circuit(f,a,z,i)
  stool(8.011+a,20.484,z)
 f=Face(RIGHTW,22.846,-pi/2)
 rack(f,-.135,2.728,z,.812,5,'Ply','Stone')
 f.b('Hood',-.17,.464,z+1.228,1.414,.709,.6,'Silver',.021)
 f.b('Window',-.187,.834,z+1.28,1.189,.032,.303,'Tint')
 f.b('Strip',-.175,.857,z+1.203,.953,.021,.029,'Blue')
 for i in range(4):f.disk('Button',-.632+.118*i,.868,z+1.032,.032,.047,('Safety','Azure','Ink','Red')[i])
def build():
 back();printers();electronics()

