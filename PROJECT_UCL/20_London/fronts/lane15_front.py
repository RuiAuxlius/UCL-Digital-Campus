"""The return of the Engineering Front Building and the edge of the old
Roberts tower. Use retained automatic door pairs, canopy, louvres and lobby.
"""
from lane15_parts import *
from lane15_ground import T,bricks,fit,plate,line
R=random.Random(235)
def facing(x,y):return Axis(*local(x,y,0)[:2],pi/2)
def veneer(f,l,r,z,h,n,k):
 f.b('Clay   /   cassette',(l+r)/2,.137,z+h/2,r-l,.201,h,'Ledge')
 for i in range(n):
  for j in range(k):
   f.b('Clay   /   rainscreen',l+(i+.5)*(r-l)/n,-.014,z+h*(j+.5)/k,(r-l)/n-.012,.111,h/k-.011,
     R.choices(['Efb1','Efb2','Efb3','Efb4','Efb5'],[41,27,12,14,6])[0],.003)
def wayfinding(f,x,z,w,h,lines,colour='Night',stripe=None):
 q=f.offset(x,0.)
 q.b('Aluminium laminate',0,0,z,w,.044,h,colour,.006)
 if stripe:q.b('Base of sign',0,-.023,z-h/2+.028,w,.007,.057,stripe)
 for text,y,s in lines:q.label(text,-.425*w,-.024,z+y,s,'Paper',.01,.002,.851*w,align=-1)
def poster(f,x,z,w,h,i=0):
 bg,title,tint,extra,desc=[
 ('Deep','Making','Cyan','+ drawing','UCL ENGINEERING'),
 ('White','OPEN','Red','STUDIOS','BLOOMSBURY'),
 ('Signal','CREATE','IvorySign','together','ENGINEERING'),
 ('Moss','A WORLD','Lemon','of things','UCL COLLECTIONS'),
 ('White','Library','Teal','WORKSHOPS','UCL LIBRARY SERVICES'),
 ('Teal','UCL','Paper','VOLUNTEERING','STUDENTS  UNION')][i%6]
 q=f.offset(x,0)
 q.b('Portrait flyer',0,0,z,w,.005,h,bg)
 ink='Night'if bg=='White'else'White'
 q.label(desc,-.445*w,-.004,z+h*.39,w*.044,ink,limit=w*.84,align=-1)
 q.label(title,-.441*w,-.004,z+h*.183,.175*w,ink,limit=w*.889,align=-1)
 q.label(extra,-.438*w,-.004,z+h*.029,.13*w,ink,limit=w*.88,align=-1)
 for j in range(3):
  y=z-.318*h+.080*h*j
  surface('Graphic   /   half tone',[q.p(u*w,-.004,y+v*h)for u,v in [(-.416,-.084),(.392,.017),(.392,.067),(-.416,-.039)]],tint if j!=1 else ink)
 q.b('Flyer   /   imprint',-.145*w,-.005,z-.439*h,.543*w,.002,.017*h,ink)
def board(f,x,z,w,h,i=0):
 q=f.offset(x,0)
 q.b('Glazed noticeboard   /   back',0,-.055,z,w,.114,h,'Ink',.009)
 for side in (-1,1):
  q.b('Glazed noticeboard   /   jamb',side*(w-.055)/2,-.123,z,.051,.064,h-.019,'Pillar',.004)
  q.b('Glazed noticeboard   /   stile',0,-.122,z+side*(h-.066)/2,w-.033,.068,.063,'Pillar',.003)
  for p in (-1,1):q.rod('Security screw',(side*(w/2-.032),-.146,z+p*(h/2-.07)),(side*(w/2-.032),-.161,z+p*(h/2-.07)),.009,'Nickel',7)
 poster(q.offset(0,-.115),0,z,w-.154,h-.163,i)
 q.b('Glazed noticeboard   /   lens',0,-.138,z,w-.117,.004,h-.111,'Door')
def sandwich(f,label='OPEN',pic=None):
 for s in (-1,1):
  q=f.offset(0,-s*.136,pi if s==-1 else 0)
  # The inward rake of each side is carried by battens between both legs.
  for edge in (-1,1):
   a=q.p(edge*.267,-.117,.026)
   b=q.p(edge*.267,.117,.956)
   q.rod('A board   /   frame',(edge*.268,-.117,.026),(edge*.268,.116,.956),.026,'Bench',6)
   q.b('A board   /   heel',edge*.268,-.113,.042,.062,.068,.037,'Coal',.002)
  g.box('A board   /   chalk',q.p(0,.009,.523),(.511,.023,.784),m('Blackboard'),rot=(-.244,0,q.a))
  for j in range(2):
   q.b('A board   /   hardwood',0,.009+(j-.5)*.194,.147+j*.754,.566,.051,.048,'Bench',.003)
  if pic is not None:
   for u,z,w,h,tone in [(0,.524,.464,.701,'Paper'),(0,.608,.396,.362,'Stock3'),(-.021,.589,.146,.319,'ClayDark'),(.09,.53,.056,.211,'Stock2')]:
    g.box('Poster   /   paper',q.p(u,(z-.524)*.25-(.016 if tone=='Paper'else .021 if tone=='Stock3'else .025),z),(w,.005,h),m(tone),rot=(-.244,0,q.a))
   q.label('PETRIE',0,.056,.791,.062,'Night',limit=.396)
   q.label('MUSEUM',0,-.089,.247,.058,'Night',limit=.396)
  else:
   q.label(label,0,.017,.638,.102,'Paper',limit=.424)
   for j,w in enumerate((.269,.322,.186,.256)):
    q.b('Chalk   /   menu',0,-.013-.0122*j,.528-.05*j,w,.006,.011,'Cotton')
 f.rod('A board   /   hinge',(-.303,0,.948),(.303,0,.948),.021,'Worn')
def efb():
 R.seed(235)
 grp('10   /   Warm clay return')
 # Dark horizontal reveals divide the larger panels at the slab levels.
 # South face toward Torrington, then a 90-degree return inside the gate.
 x=-4.243
 end=Axis(x,-1.779)
 inward=Axis(x,-1.825,pi/2)
 for k in range(4):
  h=3.96
  z=.027+k*h
  veneer(inward,0,3.665,z,h-.12,6,12)
  # Tall, narrow light. The previous building has a continuous curtain wall.
  if k>0:
   inward.b('Stair slot',4.309,-.051,z+1.886,1.288,.196,3.824,'Smoke',.004)
   inward.b('Stair slot   /   bed',4.31,-.164,z+1.72,1.24,.071,.083,'Ink')
  for u in (3.711,4.904):
   inward.b('Stair slot   /   fins',u,-.099,z+h/2,.121,.19,h,'Ink',.004)
  veneer(inward,4.962,7.562,z,h-.12,4,12)
  inward.b('Movement joint',3.781,-.023,z+h-.06,7.59,.13,.145,'Pitch',.003)
  if k==0:veneer(end,-3.583,-.017,z,h-.12,6,12)
 for u in (-.034,-3.618):
  end.b('Pressed edge',u,-.027,2.026,.075,.112,3.978,'Ink',.003)
 end.b('Double seam',-1.825,-.091,2.993,3.607,.111,.065,'Ink')
 inward.b('Double seam',1.847,-.087,2.993,3.708,.11,.066,'Ink')
 board(end.offset(0,-.077),-2.438,1.628,1.211,1.407,2)
 for i in range(2):
  # Translucent screen graphics in the retained south lights.
  f=end.offset(-5.712-2.117*i,.108)
  x=.406 if i else -.406
  triangle('Decal   /   Engineering',f.p(-x,-.09,2.851),f.p(x,-.09,2.193),f.p(-x,-.09,1.572),'Safety' if i else'Tangerine')
  f.label(('COLLABORATE','DESIGN')[i],0,-.108,1.076,.161,'Paper',limit=1.72)
  f.b('Windows   /   printed border',0,-.106,.973,1.74,.012,.027,'Paper')
 # The perpendicular return of brise-soleil wraps around the gate corner.
 for i,h in enumerate([.026,.204,.389,.589,.801,1.043,1.359,1.734,2.139,2.546,2.908,3.193,3.423,3.628,3.807]):
  for j in (0,1,2):
   z=4.092+j*3.96+h
   for a,b in [(-.69,.063),(.106,1.351)]:
    inward.b('Return   /   baguette',(a+b)/2,-.432,z,b-a,.183,.104,'Efb4' if i%3 else'Efb5',.007)
    inward.b('Return   /   socket',b-.108,-.349,z,.082,.111,.096,'Lead')
 for u in (.034,1.242):
  inward.b('Return   /   frame',u,-.545,10.012,.085,.09,12.07,'Ink')
  for i in range(4):inward.b('Return   /   rail',u,-.214,4.062+3.965*i,.076,.797,.127,'Ink')
 grp('11   /   Entrance pull handles and notice cases')
 q=facing(225.685,-12.146)
 # Recessed grilles and a worn threshold align with the centre opening.
 bricks(fit(-3.33,9.551,1.784,6.14),.598,.452,('Fawn','Flag','Grit','Tint','Fawn'),.034,'Threshold')
 q.b('Threshold   /   grille',0,-.524,.035,5.599,.098,.003,'Pitch')
 for j in range(135):q.b('Threshold   /   tine',(j-67)*.0413,-.524,.038,.018,.092,.003,'Pewter')
 for dx in (-1.792,1.792):
  for edge in (-1,1):
   u=dx+.126*edge
   q.pipe('Handle   /   automatic',[(u,.109,.834),(u,-.019,.834),(u,-.019,1.323),(u,.109,1.323)],.017,'Brushed',9)
   q.b('Button   /   blue',dx+.375*edge,.081,1.514,.157,.023,.161,'Traffic')
   q.b('Button   /   open',dx+.375*edge,.067,1.513,.101,.011,.017,'White')
 q.b('Engineering   /   lightbox',.042,-.258,2.735,3.033,.311,.353,'Lead',.007)
 q.b('Entrance   /   yellow',.026,-.414,2.593,3.012,.01,.027,'Safety')
 q.label('Main Entrance',0,-.416,2.673,.166,'Paper')
 q.label('UCL',-1.144,-.416,2.68,.14,'Paper')
 sandwich(q.offset(2.628,-1.751,-.496),'OPEN')
 f=facing(218.669,-11.95)
 for i in range(4):board(f,-1.609+i*1.045,1.629,.963,1.332,i)
 # A shallow plinth and the threshold to the adjacent Roberts side entrance.
 f.b('Notice   /   capping',-.046,-.107,.337,4.177,.348,.146,'Base',.007)
 f.b('Notice   /   plinth',-.046,-.076,.163,4.128,.323,.29,'Grit',.006)

def disk(f,x,v,z,r,shade,n=30):
 surface('Enamel',[f.p(x+cos(tau*i/n)*r,v,z+sin(tau*i/n)*r)for i in range(n)],shade)
def restriction():
 # The enamel parking sign and its two-piece saddle clip, beside Engineering.
 f=Axis(-4.841,-3.908,0)
 loft('Post   /   outside',[(.073,.028),(.073,.108),(.05,.154),(.039,.689),(.034,2.905)],f.x,f.y,'Ink',14)
 turn('Post   /   cap',f.x,f.y,2.906,2.932,.047,'Grate',12,.026)
 q=f.offset(0,-.078)
 q.b('Restricted zone   /   plate',0,0,2.514,.505,.034,.914,'Ink',.009)
 q.b('Restricted zone   /   white',0,-.018,2.514,.487,.011,.892,'Paper',.008)
 q.label('Restricted',0,-.026,2.819,.086,'Night',limit=.443)
 q.label('ZONE',0,-.026,2.712,.09,'Night',limit=.357)
 disk(q,0,-.026,2.515,.151,'Signal')
 disk(q,0,-.027,2.515,.112,'Traffic')
 g.box('Restricted zone   /   bar',q.p(0,-.031,2.515),(.278,.004,.028),m('Signal'),rot=(0,.808,0))
 q.label('No loading',0,-.027,2.241,.076,'Night',limit=.434)
 q.b('Restriction',0,-.026,2.197,.452,.004,.008,'Night')
 q.label('Except in',0,-.027,2.134,.051,'Night',limit=.426)
 q.label('signed bays',0,-.027,2.081,.053,'Night',limit=.423)
 for h in (2.249,2.735):f.b('Post   /   clamp',0,-.013,h,.103,.132,.036,'Pewter',.003)
 for i in range(3):turn('Cycle sticker',f.x,f.y,1.114+.173*i,1.177+.173*i,.041,'White' if i%2 else'Traffic',10)
def fingerpost():
 # Direction panels are mounted above the pedestrian sight line.
 f=Axis(2.561,-4.15,.032)
 turn('Cycle marker   /   standard',f.x,f.y,.024,2.921,.044,'BlueGate')
 turn('Cycle marker   /   finial',f.x,f.y,2.921,2.987,.051,'Gun',12,.024)
 for h in (1.24,1.411):turn('Cycle marker   /   sleeve',f.x,f.y,h,h+.116,.047,'Safety',12)
 for z,w,h,lines in [(2.798,1.02,.316,['Kings Cross     ¾','Finsbury        1½','Camden Town   1½']),
                (2.526,1.02,.176,['West End        1','Waterloo        2¼']),
                (2.329,.613,.158,['Euston']),(2.156,.613,.15,['Camden Town'])]:
  f.b('Cycling   /   tray',.097,-.061,z,w,.019,h,'Paper',.005)
  f.b('Cycling   /   field',.097,-.073,z,w-.018,.007,h-.017,'Traffic',.003)
  for i,label in enumerate(lines):
   label=label.replace('¾','3/4').replace('½',' 1/2').replace('¼',' 1/4')
   f.label(label,.119-w*.349,-.078,z-h*(i+.838)/len(lines)+.5*h,.071,'White',.012,.002,w*.705,align=-1)
  u=-w*.386+.071
  f.b('Cycling   /   arrow',u,-.08,z,.009,.005,.083,'White')
  for side in (-1,1):f.rod('Cycling   /   arrow',(u,-.081,z+.045),(u+.034*side,-.081,z+.011),.0054,'White',5)
def arched(q):
 # Rounded Sheffield stand, with two flat shoes at the back of the kerb.
 v=[(-.399,0,.034),(-.399,0,.659)]
 for j in range(7):
  t=pi-j*pi/12;v.append((-.274+.125*cos(t),0,.664+.125*sin(t)))
 for j in range(7):
  t=pi/2-j*pi/12;v.append((.274+.125*cos(t),0,.664+.125*sin(t)))
 v.append((.399,0,.034))
 for a,b in zip(v,v[1:]):q.rod('Cycle stand   /   tube',a,b,.027,'Ink',8)
 for s in (-1,1):
  x,y,z=q.p(.399*s,0,.028)
  turn('Cycle stand   /   foot',x,y,z,.056,.077,'Lead',9)
  turn('Cycle stand   /   reflector',x,y,.528,.583,.0278,'Putty',9)
def bike(q,finish='Teal'):
 def wheel(u,v,z,r,r2,tone,n):
  a=[q.p(u+r*cos(tau*i/n),v,z+r*sin(tau*i/n))for i in range(n)]
  for x,y in zip(a,[*a[1:],a[0]]):bar('Cycle   /   rim',x,y,r2,tone,6)
 for side in (-1,1):
  u=.527*side
  wheel(u,0,.397,.334,.022,'Tyre',32)
  wheel(u,0,.397,.313,.011,'Pewter',28)
  for i in range(18):
   t=i*tau/18
   q.rod('Cycle   /   spoke',(u,.046*(i%2-.5),.397),(u+.309*cos(t),0,.397+.309*sin(t)),.0017,'Nickel',3)
  q.rod('Cycle   /   hub',(u,-.078,.397),(u,.078,.397),.021,'Lead',8)
  for a,b in [((-.527,.397),(-.039,.365)),((-.527,.397),(-.184,.828)),((.527,.397),(.346,.749))]:
   q.rod('Cycle   /   fork',(a[0],side*.055,a[1]),(b[0],side*.024,b[1]),.01,finish)
  u=-.031+.142*side
  q.rod('Cycle   /   crank',(-.029,.081*side,.37),(u,side*.096,.371+.076*side),.014,'Gun')
  q.b('Cycle   /   pedal',u,.134*side,.371+.076*side,.082,.092,.027,'Ink')
 for a,b in [((-.182,.828),(.315,.832)),((-.039,.365),(.342,.748)),((-.039,.365),(-.244,.978)),((.36,.697),(.252,1.05))]:
  q.rod('Cycle   /   frame',(a[0],0,a[1]),(b[0],0,b[1]),.024,finish,9)
 q.b('Cycle   /   saddle',-.226,0,.982,.226,.122,.056,'Tyre',.012)
 q.pipe('Cycle   /   bars',[(.194,-.293,1.08),(.322,-.145,1.044),(.252,0,1.05),(.322,.145,1.044),(.194,.293,1.08)],.017,'Pewter',6)
 wheel(-.039,.057,.365,.1,.013,'Gun',14)
 for z in (.277,.446):q.rod('Cycle   /   chain',(-.527,.055,.397),(-.038,.055,z),.007,'Gun',5)
 q.pipe('D lock',[(-.132,.142,.678),(-.125,.172,.882),(.027,.149,.889),(.064,-.076,.775),(-.083,-.076,.614),(-.132,.142,.678)],.013,'Signal',7)
def furniture():
 grp('14   /   Cycle stands and signs')
 restriction();fingerpost()
 for i,u in enumerate((-6.188,-7.723,-9.258,-10.793)):
  f=Axis(u,-3.803,pi/2)
  arched(f)
  if i in (0,2):bike(f.offset(-.059,-.174,.029))

