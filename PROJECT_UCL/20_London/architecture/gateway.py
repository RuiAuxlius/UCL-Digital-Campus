"""Front Lodges, Gower Street. Replaces the early solid envelopes.
The width of the common structural bay, street eave and effective camera
are fitted to a published elevation photograph and footprint priors.
The portal arrangement and interior dressing remain interpretive.
"""
import json,random
from pathlib import Path
from math import sin,cos,pi,sqrt,atan2,hypot
import geo as g
from wings import Face,circle
from campus_api import camera,CAMERAS,area,route
import lodges as old
P=json.loads((Path(__file__).resolve().parents[1]/'survey/gates.json').read_text())['estimate']
R=random.Random(1895)
COLS='836953 715c50 654d3e 73574c 63534a 664b39 877565 5c4942 725b4c 59483c'.split()
PALETTE={'gateStock%02d'%j:c for j,c in enumerate(COLS)}
PALETTE.update(gateBed='958675',gateCornice='47423f',gatePot='a6885d',gatePorcelain='ebe9e2',gateCream='e2ddd1',
 gateSlateA='4e5258',gateSlateB='47484c',gateSlateC='55565a',gateApron='56575e',
 gateBeam='747572',gateClock='f6f1e6',gatePrint='33271c',gateUmbra='242427',gateRoad='3a3635',gateBoard='301f12',
 gateShine='d3b98c',gatePartition='e4dac2',gateCeiling='efece7',gateCast='242327',gateCasing='342e2a',gateWall='625649')
Z=P['soffit'];X=P['axisX'];Y=P['centreY'];W=P['width'];D=P['depth']
LEVEL=.016
def prepare():
 import streets
 old.lodges=pavilions;old.gates=principal
 post=streets.signpost
 def bracket(x,y,east=True):
  if east and abs(x-3)<.11:return
  post(x,y,east)
 streets.signpost=bracket
def mat():return 'gateStock%02d'%R.choices(range(len(COLS)),(1,12,6,6,8,5,1,6,12,4))[0]
def vous(f,r0,r1,z,t,back,n,m=None,stagger=0):
 for j in range(n):
  a=(j+stagger)*pi/n;b=(j+1-stagger)*pi/n
  f.poly([(r*cos(u),z+r*sin(u)) for u,r in ((a,r0),(a,r1),(b,r1),(b,r0))],back,t,m or mat(),'Arched header' if not m else 'Half-round')
def courses(f,w,r,z,d=.31,door=False,sill=0):
 # Inner load-bearing leaf and deeply exposed arched soffit.
 for s in (-1,1):
  f.l(s*(w/4+r/2),-(d+.007)/2,-.02,Z,w/2-r,d-.007,'gateBed','Recessed lime bed')
 if z>0:
  for i in range(24):
   a=i*pi/24;b=a+pi/24
   f.poly([(r*cos(a),z+r*sin(a)),(r*cos(b),z+r*sin(b)),(r*cos(b),Z),(r*cos(a),Z)],-d,-.009,'gateBed','Spandrel')
 else:f.b(0,-d/2,(Z+2.295)/2,2*r,d-.019,Z-2.295,'gateBed','Lintel')
 if sill:f.b(0,-d/2,sill/2,2*r,d-.013,sill,'gateBed','Apron')
 # Mixed headers and stretchers. Short cuts at every second quoin.
 po=.07548
 for j in range(41):
  mid=.014+(j+.5)*po
  half=r
  if z:
   if mid>=z:half=sqrt(max(0.,(r+.226)**2-max(0.,mid-z)**2))
   elif mid<sill:half=0
  elif mid>2.29:half=0
  for s in (-1,1):
   t=w/2;u=.218*(.505 if j%2 else 1)
   while t>half+.013:
    q=min(u,t-half)
    if q<.013:break
    dep=R.uniform(.061,.071)
    f.b(s*(t-q/2),-.0245,mid+R.uniform(-.0019,.0019),q-.0067,dep,po-R.uniform(.006,.010),mat(),'Handmade stock')
    t-=q;u=.214 if R.random()>.14 else .107
 if z:vous(f,r,r+.226,z,.022,-.20,38,None,.024)
 if not z:
  for j in range(17):
   f.b((j-8)*r*.117647,-.061,2.398,2*r/17-.008,.176,.206,mat(),'Gauged lintel')
def sash(f,w,back=False):
 r=.752;z=1.813
 courses(f,w,r,z)
 # A broad plastered reveal and a separate chamfered inner rim.
 for q in ((r-.064,r+.006,-.107,-.198,'gateCream'),(r-.095,r-.059,-.119,-.159,'gatePorcelain'),(r-.031,r+.013,-.096,-.121,'gatePorcelain')):
  a,b,u,v,m=q
  vous(f,a,b,z,u,v,34,m)
  for s in (-1,1):f.l((a+b)*s*.5,(u+v)*.5,.053,z,b-a,u-v,m,'Moulded stile')
 ar=[((r-.079)*cos(i*pi/32),z+(r-.079)*sin(i*pi/32)) for i in range(33)]
 f.poly([(-r+.079,.209),(r-.079,.209)]+ar,-.171,-.161,'clearPane','Cylinder glass')
 for i in range(-1,2):
  root=.335*i;head=z+sqrt((r-.08)**2-root**2)
  f.l(root,-.138,.177,head,.074 if i==0 else .039,.056,'gatePorcelain','Mullion')
  f.l(root,-.108,.177,head,.041 if i==0 else .015,.014,'gateCream','Astragal')
 for k,h in enumerate((.263,.783,1.298,1.808)):
  f.b(0,-.139,h,1.382,.045,.048,'gateCream','Sash rail')
  f.b(0,-.112,h+.018,1.369,.042,.017,'gatePorcelain','Sash bead')
 f.b(0,-.156,.161,1.388,.092,.173,'gatePorcelain','Sill joinery')
 for bot,top,dep,drip,m in ((-.01,.062,.352,.069,'granite'),(.063,.092,.268,.044,'trim'),(.092,.118,.226,.041,'gateCream')):
  f.l(0,drip-dep/2,bot,top,1.521,dep,m,'Splayed sill')
 for s in (-1,1):
  for height in (.327,1.57,2.121):
   f.b(.047*s,-.211,height,.031,.022,.085,'brass','Sash turn')
def reveal(f,w):
 # Opening toward the gate, low counter, shallow side cupboard and a leaf.
 for s in (-1,1):
  q=f.offset(s*w/4);r=.644 if s<0 else .597;z=2.292
  courses(q,w/2,r,0,.286,True,.822 if s<0 else 0.)
  for side in (-1,1):
   q.l(side*(r-.036),-.069,.039,z,.076,.098,'gateCasing','Porter jamb')
   q.l(side*(r-.019),-.004,.035,z,.039,.045,'gatePorcelain','Thin outer lining')
  q.b(0,-.071,z-.051,2*r,.118,.113,'gateCream','Head')
  base=.876 if s<0 else .511
  for top in (base,1.94):
   q.b(0,-.104,top,2*r-.128,.086,.061,'gateCream','Meeting rail')
  q.b(0,-.127,(base+2.25)/2,2*r-.149,.009,2.244-base,'clearPane','Glazed leaf')
  q.l(-.031,-.128,base,2.245,.048,.049,'gateCream','Vertical parting bead')
  if s<0:
   q.b(0,-.215,.856,2*r+.177,.577,.055,'oakDark','Enquiries shelf',.012)
   q.b(0,.063,.677,.472,.062,.168,'navy','Front Lodge')
   old.lin(q,0,.098,.673,'Enquiries',.071,'sash','Visitors')
  else:
   q.l(0,-.124,.027,.489,1.114,.074,'gateCream','Door apron')
   for i in (-1,1):
    q.b(.249*i,-.077,.263,.418,.033,.321,'gatePorcelain','Fielded panel')
   q.rod((.421,-.011,.939),(.421,-.011,1.325),.018,'brass',10)
   for h in (.969,1.304):q.rod((.421,-.118,h),(.421,-.008,h),.016,'brass',10)
def plaque(f):
 f.b(0,.044,1.655,1.129,.061,.469,'gateBoard','Enamel and gold leaf',.012)
 f.b(0,.081,1.446,1.126,.015,.046,'gateShine','Inlaid band')
 old.lin(f,-.076,.081,1.748,'University College London',.077,'gateCream','Signwriting',.0015)
 old.lin(f,.373,.082,1.525,'UCL',.132,'gateCream','College logotype',.002)
 old.crest(f,.184,.088,1.524,.105)
 for s in (-1,1):
  for h in (1.496,1.86):f.rod((s*.528,.075,h),(s*.528,.086,h),.008,'brass',8)
def cornice(f,w):
 e=P['eaves']
 f.b(0,(e-.187)*.5,Z-.016,w+1.967*e,e+.187,.108,'gateCornice','Overhanging eave')
 f.b(0,e-.059,Z+.036,w+2*e,.094,.117,'gateCornice','Fascia')
 for j in range(13):
  u=(j-6)*(w-.205)/12
  f.b(u,e/2,Z-.085,.081,e-.044,.091,'gateCasing','Rafter')
  f.b(u,e-.109,Z-.079,.082,.169,.098,'gateCornice','Rafter toe')
 for s in (-1,0,1):
  f.b(s*(w/2+.101),e*.887,Z-.113,.309,.206,.136,'gateBeam','Box light',.016)
  f.b(s*(w/2+.101),e*.888,Z-.185,.253,.163,.012,'wDaylight','Opal cover')
 f.rod((-w/2-e,e+.012,Z+.052),(w/2+e,e+.012,Z+.052),.047,'lead',12)
 for j in range(8):f.rod((-w/2-e+.14+j*(w+2*e-.28)/7,e+.012,Z+.052),(-w/2-e+.095+j*(w+2*e-.28)/7,e+.012,Z+.052),.055,'gateCornice',12)

finale=None
def roof(x,y):
 e=P['eaves'];z0=Z+.09;head=P['louvre']*.5;cap=P['cap'];h=P['ridge']
 a,b=W/2+e,D/2+e
 for j in range(4):
  f=Face(x,y,j*pi/2)
  if j:a,b=b,a
  def p(u,v,dz=0):return f.p(u*(a+(head-a)*v),b+(head-b)*v,z0+(h-z0)*v+dz)
  if finale:
   # A solid underside is visible at the very low Gower Street camera.
   vs=[p(u,v,z)for z in (-.047,0.) for u,v in ((-1,0),(1,0),(1,1),(-1,1))]
   g.mesh('Sarking',vs,g.CUBE,'gateSlateB')
  else:g.mesh('Sarking',[p(-1,0),p(1,0),p(1,1),p(-1,1)],[(0,1,2,3)],'gateSlateB')
  for k in range(14):
   lo=k/14;hi=lo+1/14
   n=round((2*a+(head-a)*(hi+lo))/.272)
   joints=[-1]+[-1+2*(i+.47*(k%2))/n for i in range(1,n)]+[1]
   for l,r in zip(joints,joints[1:]):
    l+=.0015;r-=.0015;dz=R.uniform(.017,.025)
    pts=[p(l,lo,dz),p(r,lo,dz),p(r,hi,.004),p(l,hi,.004),p(l,lo,.001),p(r,lo,.001)]
    if finale:
     pts1=[p(l,lo,.001),p(r,lo,.001),p(r,hi,.00032),p(l,hi,.00032)]+pts[:4]
     g.mesh('Slate and leading lip',pts1,g.CUBE,'gateSlate'+R.choice('AABBC'))
    else:g.mesh('Slate and leading lip',pts,[(0,1,2,3),(4,5,1,0),(0,3,4),(1,5,2)],'gateSlate'+R.choice('AABBC'))
  g.beam('Capped hip',p(-1,0,.038),p(-1,1,.034),.041,'gateApron',12)
  for s in (-1,1):
   if finale:
    for k in range(6):
     lo=k/6.-(.008 if k else 0);hi=(k+1)/6.
     def lip(v,t):
      w=.108/(a+(head-a)*v)
      return [p(s,v,t+.044),p(s*(1-w),v,t+.032)][::int(-s)]
     vs=[]
     for t in (-.0042,.0):vs+=lip(lo,t+.007)+lip(hi,t)[::-1]
     g.mesh('Lap-jointed hip flashing',vs,g.CUBE,'gateApron')
     u=s*(1-.092/(a+(head-a)*(lo+.008)))
     g.beam('Head of nail',p(u,lo+.008,.039),p(u,lo+.008,.042),.005,'timeLead',8)
   else:g.mesh('Hip flashing',[p(s,0,.044),p(.968*s,0,.036),p(.84*s,1,.036),p(s,1,.044)],[(0,1,2,3)],'gateApron')
 if finale:return finale(x,y,h,cap,head)
 g.box('Bell cupola',(x,y,(cap+h)*.5),(2*head,2*head,cap-h-.203),'gateCream')
 for v,t,dep,m in [(h,.137,.062,'gateApron'),(h+.09,.036,.03,'gatePorcelain'),(cap-.21,.121,.029,'gatePorcelain'),(cap-.143,.049,.123,'gatePorcelain'),(cap-.108,.021,.154,'gateBeam'),(cap-.081,.045,.166,'lead'),(cap-.035,.086,.023,'gateApron')]:
  g.box('Vented crown',(x,y,v),(2*(head+dep),2*(head+dep),t),m,bevel=.005)
 for j in range(4):
  f=Face(x,y,j*pi/2).offset(0,head)
  for side in (-1,1):f.l(side*(head-.048),.016,h+.084,cap-.214,.093,.048,'gatePorcelain','Corner post')
  z=(cap+h)*.5-.049
  if j%2==0:
   f.b(0,.014,z,.854,.044,.779,'gateUmbra','Vent')
   for s in (-1,1):f.b(s*.427,.048,z,.043,.092,.837,'gateCream','Louvre')
   for i in range(7):
    dz=(i-3)*.118
    f.poly([(-.409,z+dz-.022),(.409,z+dz-.022),(.409,z+dz+.022),(-.409,z+dz+.022)],.048,.113,'gatePorcelain','Louvre blade')
    g.mesh('Louvre slope',[f.p(u,t,z+dz+w) for u,t,w in ((-.41,.11,.022),(.41,.11,.022),(.41,.024,.078),(-.41,.024,.078))],[(0,1,2,3)],'gateCream')
  else:
   f.rod((0,.003,z),(0,.042,z),.425,'gateClock',56)
   for r,d,m in ((.423,.012,'gateBeam'),(.39,.004,'brass'),(.345,.004,'gatePrint')):circle(f,0,.052,z,r,d,m,56)
   for k in range(60):
    a=k*pi/30;c=sin(a);s=cos(a)
    if k%5==0:old.lin(f,.297*c,.053,z+.297*s,('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')[k//5],.079,'gatePrint','Enamel numerals',.002)
    r=.342 if k%5==0 else .364
    f.rod((.387*c,.052,z+.387*s),(r*c,.052,z+r*s),.007 if k%5==0 else .003,'gatePrint',4)
   # Local summer time, 16:56. Film clock agrees with the 15.93 UTC sky.
   for an,lh,r in (((4+56/60)*pi/6,.207,.021),(56*pi/30,.322,.013)):
    f.rod((-.068*sin(an),.062,z-.068*cos(an)),(lh*sin(an),.062,z+lh*cos(an)),r,'gatePrint',8,.008)
    u=sin(an);v=cos(an)
    f.poly([(lh*u*.48+.81*r*v,z+lh*v*.48-.81*r*u),(lh*u*.718+1.32*r*v,z+lh*v*.718-1.32*r*u),(lh*u,z+lh*v),(lh*u*.718-1.32*r*v,z+lh*v*.718+1.32*r*u),(lh*u*.48-.81*r*v,z+lh*v*.48+.81*r*u)],.058,.067,'gatePrint','Cut hand')
    circle(f,-.056*u,.059,z-.056*v,.026,.006,'gateBeam',14)
   f.rod((0,.045,z),(0,.085,z),.026,'brass',12)
def office(x,y,s):
 g.box('Porter floor',(x,y,.006),(W-.094,D-.148,.038),'oakMid')
 g.box('Clipped ceiling',(x,y,2.851),(W-.19,D-.17,.138),'gateCeiling')
 f=Face(x,y,-s*pi/2)
 f.b(0,-1.223,1.067,D-.511,.101,2.138,'gatePartition','Archive partition')
 f.b(0,-1.163,.107,D-.511,.062,.144,'oakDark','Skirting')
 for i in range(5):
  u=.876+i*.206
  f.b(u,-.918,.885,.201,.514,1.62,'oakDark','High cupboard')
  for j in range(4):
   f.b(u,-.657,.302+.357*j,.172,.048,.322,'oakMid','Card file',.004)
   f.b(u,-.617,.392+.357*j,.093,.027,.026,'brass','Pocket pull')
 f.b(.207,.821,.75,2.523,.792,.083,'oakDark','Counter top',.012)
 f.b(.207,1.113,.371,2.484,.109,.723,'oakMid','Counter front')
 for i in (-1,1):
  f.b(.201+1.105*i,.824,.373,.096,.566,.747,'oakDark','Pedestal')
  f.b(.201+.61*i,.504,1.091,.578,.058,.379,'gateCast','Display')
  f.b(.201+.61*i,.47,1.091,.527,.016,.339,'screenBlue','Panel')
  f.l(.201+.61*i,.504,.792,.956,.048,.037,'brushedMetal','Display arm')
  f.b(.201+.61*i,.524,.797,.244,.131,.017,'brushedMetal','Display base')
  f.b(.331+.557*i,.621,.806,.185,.274,.026,'gateCream','Visitor pad')
 f.b(0,-.682,1.811,1.528,.036,.792,'gateCasing','Notice board')
 for j in range(6):
  f.b(-.59+.232*j,-.655,1.827+.094*sin(j),.198,.022,.276,'gateCream' if j%3 else 'gatePot','Notice')
 for q in (-.993,.993):
  f.b(q,.105,2.734,1.108,.324,.087,'gateBeam','Ceiling light')
  f.b(q,.105,2.684,1.036,.287,.019,'opalWarm','Prismatic glass')
  area('Gate / warm',f.p(q,.095,2.638),31,1.02,.26,color=(1.,.755,.513))
def pavilions():
 for s in (-1,1):
  x=X+s*P['centres']/2;y=Y+s*P['skew']
  label=('North' if s<0 else 'South')+' Front Lodge'
  g.group('08 Gower Street / '+label+' / Flemish bond')
  for j in range(4):
   w,d=(W,D) if j%2==0 else (D,W);f=Face(x,y,pi/2*j).offset(0,d/2)
   if (j==1 and s<0)or(j==3 and s>0):reveal(f,w)
   elif j%2==0:
    sash(f,w,j==2);plaque(f.offset((-s if not j else s)*1.743))
   else:
    # Closed service elevation faces the railings.
    courses(f,w,.591,0.,sill=2.312)
    f.b(0,-.021,1.143,1.147,.106,2.261,'gateCasing','Service leaf')
    for k in range(2):
     f.b(0,.046,.519+1.061*k,.964,.039,.778,'gateCornice','Raised panel')
   cornice(f,w)
   if j%2==0:
    u=(1 if j==0 else -1)*s*(w/2-.104)
    f.rod((u,.071,.075),(u,.071,Z-.247),.044,'gateCast',12)
    f.rod((u,.071,Z-.247),(u,.518,Z+.019),.043,'gateCast',12)
    for h in (.19,.237,1.41,1.451,2.736):f.rod((u,.071,h),(u,.071,h+.026),.053,'iron',12)
  g.group('08 Gower Street / '+label+' / Clock and hip')
  roof(x,y)
  g.group('08 Gower Street / '+label+' / Enquiries')
  office(x,y,s)

def principal():
 g.group('08 Gower Street / Cast iron · new returns')
 for s,t in ((-1,[(-9.56,-66.218),(-10.605,-66.912),(-11.766,-67.232),(-83.2,-66.4)]),(1,[(8.577,-66.708),(9.243,-67.145),(10.711,-67.32),(76.5,-67.5)])):
  x=X+s*P['centres']/2;y=Y+s*P['skew']
  p=[(x+s*(W/2-.145),y-D/2-.02),(x+s*(W/2+.164),y-D/2-.587)]+t
  for a,b in zip(p,p[1:]):old.fence(a,b,1.602,False,True)
  old.lamp(t[0][0],t[0][1],3.519)
 # Folded pairs return against each other at opposite gateposts.
 for s in (-1,1):
  x=X+s*1.802;y=-64.347
  for side in (-1,1):
   u=x+side*.167
   g.box('Gate post',(u,y,.798),(.061,.073,1.595),'gateCast',bevel=.004)
   for z,w in ((.08,.103),(.18,.088),(.329,.085),(1.451,.083),(1.587,.098)):
    g.box('Collar',(u,y,z),(w,w,.047),'gateCast',bevel=.004)
   g.cyl('Spear',(u,y,1.655),.054,.111,'gateCast',8,.019)
   g.sphere('Pineapple',(u,y,1.72),(.049,.049,.092),'gateCast',8,6)
   old.fence((u,y),(u+s*.081,y+1.784),1.594,True)
  f=Face(x,y)
  for z in (.109,.287,1.417,1.548):
   f.b(0,-.002,z,.407,.083,.049,'gateCast','Strap')
   for t in (-1,1):f.rod((t*.129,.038,z),(t*.129,.061,z),.015,'gateBeam',8)
  for z in (.457,.755,1.046,1.316,1.638):
   circle(f,0,0,z,.089,.012,'gateCast',16)
   for b in (-1,1):
    f.rod((0,0,z+.087*b),(b*.14,0,z+.107*b),.012,'gateCast')
    f.rod((0,0,z+.097*b),(-b*.14,0,z+.138*b),.011,'gateCast')
  for dx in (-.062,.062):f.l(dx,0,.131,1.692,.013,.014,'gateCast','Cross bar')
  # Low sockets for the leaves
  g.cyl('Receiver',(x+s*.668,-62.561,.009),.078,.016,'lead',16)
  g.cyl('Gate pin',(x+s*.668,-62.561,.016),.033,.006,'gateCast',12)
 # Cast lamp on the east pavement. Kept independent of the current crossing.
 import streets
 x=-7.115;y=streets.centre(x)+6.826
 g.cyl('Shaft',(x,y,3.728),.077,7.456,'gateCast',18,.044)
 g.cyl('Pedestal',(x,y,.716),.137,1.432,'gateCast',18,.099)
 for z,r,h in ((.062,.183,.147),(.185,.158,.059),(.251,.131,.052),(.989,.123,.046),(1.413,.162,.055),(1.517,.132,.144),(1.65,.09,.058),(2.099,.081,.04),(5.944,.128,.104),(6.092,.162,.172)):
  g.cyl('Cast collar',(x,y,z),r,h,'gateCast',16)
 for i in range(12):
  a=i*pi/6
  g.cyl('Fluting',(x+.116*sin(a),y+.116*cos(a),.649),.014,.641,'gateCast',6,.008)
 for j in range(8):
  p=lambda t:(x,y-.421*(1-cos(t*pi/16)),7.44+.421*sin(t*pi/16))
  g.beam('Curved neck',p(j),p(j+1),.045,'gateCast',10)
 g.beam('Arm',p(8),(x,y-1.387,7.861),.042,'gateCast',10)
 g.sphere('Road lantern',(x,y-1.424,7.827),(.168,.404,.073),'gateCast',16,8)
 g.sphere('Reflector',(x,y-1.462,7.79),(.159,.361,.044),'glow',16,8)
def apply_materials():
 import bpy,finishes
 for k,h in PALETTE.items():
  m=bpy.data.materials.get(k)
  if not m or not m.node_tree:continue
  tree=m.node_tree;bs=tree.nodes.get('Principled BSDF')
  if not bs or tree.nodes.get('Gower / metres'):continue
  def n(t,x,y,title):
   q=tree.nodes.new('ShaderNode'+t);q.name=q.label=title;q.location=x,y;return q
  link=tree.links.new
  v=n('NewGeometry',-1289,96,'Gower / metres')
  brick='Stock' in k or k=='gateBed'
  bs.inputs['Roughness'].default_value=.73 if brick else .47
  if k in ('gateCast','gateBeam','gatePot','gateApron','gateShine'):
   bs.inputs['Metallic'].default_value=.68
   bs.inputs['Roughness'].default_value=.308
  if brick:
   a=n('TexNoise',-1024,210,'Uneven firing');a.inputs['Scale'].default_value=2.51;a.inputs['Detail'].default_value=5.3
   link(v.outputs['Position'],a.inputs['Vector'])
   ramp=n('ValToRGB',-789,155,'Weathering')
   for t,value,scale in zip(ramp.color_ramp.elements,(.272,.737),(.446,1.57)):
    t.position=value;t.color=tuple(vv*scale for vv in finishes.rgb(h)[:3])+(1.,)
   link(a.outputs['Fac'],ramp.inputs['Fac']);link(ramp.outputs[0],bs.inputs['Base Color'])
  b=n('TexNoise',-771,-228,'Pores' if brick else 'Micrograin')
  link(v.outputs['Position'],b.inputs['Vector'])
  b.inputs['Scale'].default_value=128.3 if brick else 206.6;b.inputs['Detail'].default_value=3.1
  c=n('Bump',-503,-184,'Fired clay' if brick else 'Paint')
  c.inputs['Distance'].default_value=.0049 if brick else .00089;c.inputs['Strength'].default_value=.388 if brick else .177
  link(b.outputs['Fac'],c.inputs['Height']);link(c.outputs[0],bs.inputs['Normal'])
def build():
 # Effective rectified camera for a 1534 × 654 detail.
 x,y,z,t=P['eyeX'],P['eyeY'],P['eyeZ'],P['yaw']
 camera(980,'Survey • principal gate',(x,y,z),(x+18*sin(t),y+18*cos(t),z),36*P['pixelF']/1534)
 CAMERAS[980].update(shift=(P['horizon']-327.)/1534)
 for k,name,p,q,l,sy in ((981,'Gower • new forecourt',(-2.3,-81.054,1.534),(.021,-59.11,1.563),31,.106),
     (982,'In the shadow of the clock',(-.683,-63.157,1.703),(-5.637,-62.789,4.195),25,.124),
     (983,'Gower • fanlight and brasswork',(1.754,-67.391,1.714),(4.604,-64.797,1.811),39,.027),
     (984,'Gower • folded iron',(.259,-67.258,1.387),(-2.505,-64.375,1.036),45,.001),
     (985,'The reverse • exit to Cruciform',(-.354,-49.918,1.622),(-1.426,-66.281,1.976),24,.142)):
  camera(k,name,p,q,l);CAMERAS[k].update(shift=sy)

