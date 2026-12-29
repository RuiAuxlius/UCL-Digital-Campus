"""Bloomsbury cases. Four illuminated registers of timber, fourteen bays,
a second glazed bank of small phials, ladder and movable drawer units."""
from making15_parts import *
YMIN,YMAX=.497,9.309
BAY=(YMAX-YMIN)/14
COLLECTION=11.281
finish('paint',Lining='f5efdf',PhialBack='e9e5de',LidPearl='eaece6')
finish('light',FrostedCove='ffecd0',OpalPlane='fff7ea')
SHELVES=Face(COLLECTION,YMAX,-pi/2)
JARS=Face(6.678,.977,pi/2)
DRESSING=('JarBlue','BottleGreen','Steel','Turquoise','Honey','Olive','Pitch','Cherry','White','Rag','Tea','Azure',
          'Kayak','Brass','PaleStone','Ink','Earth','Cast','Gold','Taupe','Copper')
MAT=('Bronze','Ink','Ply','PaleStone','Copper','Lead','Shell','Bottle','Gold','GreyIron','Chalk','Greywall')
def bottle_prototypes():
 for i,key in enumerate(DRESSING):
  with proto('phial %02d'%i):
   r=(.029,.031,.037,.034)[i%4];h=.082+.014*((3*i)%5)
   # Octagonal body tapering to a smaller neck. The coloured volume is
   # separate from the shell; stoppered and metal-capped specimens alternate.
   shell='Flint' if i%4 else 'SmokeGlass'
   N=12
   levels=[(0.,r*.9),(.009,r),(h-.013,r),(h+.002,.64*r),(h+.019,.64*r)]
   pts=[(d*cos(tau*k/N),d*sin(tau*k/N),z) for z,d in levels for k in range(N)]
   faces=[]
   for j in range(4):
    for k in range(N):
     l=(k+1)%N
     faces.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
   faces.extend((tuple(reversed(range(N))),tuple(range(4*N,5*N))))
   poly('Specimen bottle',pts,faces,shell)
   fill=h*(.53+.046*(i%7))
   cyl('Sample',0.,0.,fill/2+.008,r*.878,fill,key,10)
   cyl('Lip',0.,0.,h+.012,r*.686,.008,'BrightSteel',12)
   cyl('Cap',0.,0.,h+.024,r*.742,.022,('Inox','LidPearl','Sap','Graphite')[i%4],12)
   cyl('Cap top',0.,0.,h+.036,r*.671,.003,'Inox'if i%3 else'LidPearl',12)
   if i%3!=0:
    box('Tag',0.,-r+.001,.043,.031,.002,.027,'Vinyl')
    box('Tag rule',0.,-r-.0005,.045,.023,.002,.004,'Rule')
def body(name,x,y,z,profile,key,n=12):
 pts=[];faces=[]
 for j,(h,r)in enumerate(profile):
  s=j*n
  for i in range(n):
   t=tau*i/n
   pts.append((x+r*cos(t),y+r*sin(t),z+h))
   if j:
    k=(i+1)%n
    faces.append((s-n+i,s-n+k,s+k,s+i))
 faces.extend([tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))])
 g.mesh(name,pts,faces,m(key),True)
def specimens():
 # Scale and colour studies; no material identity or accession numbers
 # are attributed to the individual, illustrative objects.
 for i in range(28):
  q=Random(8317+i)
  with proto('sample %02d'%i):
   k=MAT[(i*5)%len(MAT)]
   if i%14==0:
    body('Jug',0.,.028,.0,[(0.,.054),(.027,.066),(.148,.096),(.198,.082),(.268,.058),(.299,.069),(.326,.07),(.327,.054),(.275,.042)],k)
    ring('Handle',(-.087,.031,.213),1,.054,.011,k,12)
   if i%14==1:
    for j in range(5):
     x=.049*cos(tau*j/5);y=.054*sin(tau*j/5);h=q.uniform(.157,.309)
     cyl('Prism',x,y,.023+h/2,.045,h,k,6)
     cyl('Tip',x,y,h+.058,.045,.07,'Float'if i<14 else'Copper',6,.003)
    box('Plinth',0.,0.,.012,.211,.187,.024,'Board')
   if i%14==2:
    for j in range(5):
     a=j*.181
     box('Sample stack',0.,0.,.018+j*.033,.187,.159,.031,k if j%3 else'PaleStone',.002,a)
   if i%14==3:
    # A spiral coil, handed, its diameter changing along the winding.
    box('Stand',0.,0.,.012,.209,.133,.024,'Soot')
    pts=[]
    for j in range(37):
     t=j*.858;r=.093-.026*sin(t/4)
     pts.append((r*cos(t),r*sin(t),.053+j*.0074))
    path('Raked coil',pts,.013,k,6)
    cyl('Armature',0.,0.,.046,.019,.053,'Inox')
   if i%14==4:
    pts=[];faces=[]
    for j,r in enumerate((.073,.128,.091,.064,.044)):
     for u in range(8):
      t=tau*u/8+j*.197
      pts.append((cos(t)*r*q.uniform(.74,1.24)+.006*j,sin(t)*r*q.uniform(.64,1.12),.066*j+(.0 if not j else q.uniform(.0,.037))))
      if j:
       a=(j-1)*8+u;b=(j-1)*8+(u+1)%8
       faces.extend(((a,b,a+8),(b,b+8,a+8)))
    faces.extend([tuple(reversed(range(8))),tuple(range(32,40))])
    poly('Mineral',pts,faces,k)
   if i%14==5:
    box('Display base',0.,0.,.012,.248,.167,.024,'GreyIron')
    ring('Hoop',(0.,0.,.158),1,.126,.011,k,19)
    for j in range(7):
     x=(j-3)*.033;z=sqrt(.126**2-x**2)
     tube('Fine thread',(x,0.,.158-z),(x,0.,.158+z),.004,'Gold',5)
   if i%14==6:
    for j in range(3):
     x=(j-1)*.079
     h=.118+((j+i)%3)*.081
     cyl('Sample core',x,.035*(j%2),h/2,.036,h,k,9)
     for z in (.009,h-.008):cyl('Bobbin',x,.035*(j%2),z,.041,.016,'Chalk',9)
     cyl('Centre hole',x,.035*(j%2),h+.001,.021,.004,'Dark',8)
   if i%14==7:
    box('Soft box',0.,0.,.117,.226,.153,.234,k,.006)
    box('Label inset',0.,-.079,.122,.138,.013,.071,'Soot')
    box('Tag',0.,-.086,.122,.121,.002,.047,'Snow')
    box('Line',0.,-.088,.121,.044,.003,.004,'Graphite')
   if i%14==8:
    # Fan of colour samples, each strip carries the same low pin.
    for j in range(9):
     a=j*.094-.333
     box('Splayed swatch',.143*sin(a),.015*j-.061,.032+.143*cos(a),.032,.018,.286,DRESSING[(i+j*2)%len(DRESSING)],0,(0,a,0))
    tube('Fan pin',(0.,-.112,.034),(0.,.112,.034),.018,'BrightSteel',8)
   if i%14==9:
    body('Bowl',0.,0.,0.,[(0.,.061),(.016,.062),(.069,.093),(.117,.14),(.126,.136),(.075,.083),(.018,.031)],k,12)
    for j in range(3):
     ball('Loose piece',q.uniform(-.053,.055),q.uniform(-.049,.049),.122,q.uniform(.028,.041),MAT[(i+3*j)%len(MAT)])
   if i%14==10:
    # Stacked concave pucks and a silver-coloured standing sleeve.
    cyl('Tube',.079,.017,.194,.046,.388,k,10)
    cyl('Inner lip',.079,.017,.391,.035,.007,'Shadow',10)
    for j in range(5):
     cyl('Disc',-.064,-.02,.02+.039*j,.073,.036,'Cement' if j%2 else k,9,.055)
   if i%14==11:
    for j in range(3):
     x=(j-1)*.086
     for t in range(4):
      p=(x,.0,.029+t*.085)
      ball('Lattice node',*p,.021,k,6,4)
      if t!=3:tube('Strut',p,(x,0.,p[-1]+.085),.005,'Inox',5)
      if j!=2:tube('Strut',p,(x+.086,.0,p[-1]),.005,'Inox',5)
    box('Foot',0.,0.,.013,.243,.091,.026,'Lip')
   if i%14==12:
    box('Slab',0.,-.033,.054,.247,.142,.108,'Ply',.001)
    for j in range(9):
     x=(j-4)*.023
     tube('Bristle',(x,-.046,.116),(x*1.123,.017,.282+.071*q.random()),.007,k,6)
   if i%14==13:
    # Stopped copper rings seated in a thin trough.
    box('Trough',.0,.0,.026,.243,.165,.052,'Rim')
    for j in range(4):ring('Nested hoop',(.0,(j-1.5)*.031,.151),1,.1-.008*j,.009,'Bronze'if j%2 else'Copper',15)
def jar(f,x,d,z,i,s=1.):
 tag='phial %02d'%(i%len(DRESSING))
 instance(tag,*f.p(x,d,z),f.a+RNG.uniform(-.22,.22),s)
def sample(f,x,d,z,i,s=1.):
 tag='sample %02d'%(i%28)
 instance(tag,*f.p(x,d,z),f.a+RNG.uniform(-.18,.18),s)
from making15_cases import joinery,upper
import making15_cabinet as stilllife
def boots(f,x,d,z):
 for s in (-1,1):
  u=x+.083*s
  cyl('Yellow boot',*f.p(u,d,z+.226),.048,.356,'Safety',12,.065)
  cyl('Yellow boot cuff',*f.p(u,d,z+.401),.068,.021,'Safety',12)
  cyl('Lining',*f.p(u,d,z+.412),.055,.004,'Graphite',12)
  ball('Toe',*f.p(u,d+.078,z+.056),(.124,.053,.048),'Safety',10,5)
  f.b('Boot sole',u,d+.061,z+.017,.114,.249,.026,'Cover',.006)
def bank():
 layer('14 • Materials Library / oak bays')
 f=SHELVES
 W=BAY
 rail=8*W;end=14*W
 f.b('Plinth',end/2,-.29,.0714,end,.604,.087,'Zinc')
 f.b('Cabinet back',end/2,-.576,1.728,end,.062,3.273,'Lining')
 f.b('Head beam',end/2,-.254,3.482,end,.627,.128,'Board')
 # Concealed valances divide the cabinet into four warm registers.
 for i in range(14):
  x=(i+.5)*W
  for z in (.122,.951,1.562,2.169,2.789,3.407):
   if z<.94 or (z<2.155 and i>7):continue
   f.b('Oak shelf',x,-.247,z,W-.003,.628,.044,'Oak',.002)
   f.b('Shelf lining',x,-.235,z+.022,W-.015,.556,.008,'Ivory')
   f.b('Reflector',x,-.246,z-.026,W-.016,.48,.015,'Ivory')
   f.b('LED undercut',x,-.185,z-.038,W-.074,.022,.015,'FrostedCove')
   f.b('Liner wash',x,-.472,z-.043,W-.048,.118,.018,'FrostedCove',.002)
   f.b('Trim return',x,-.396,z-.035,W-.032,.011,.038,'Ivory')
   if z>2.14 or i<8:
    f.b('Oak arris',x,.062,z-.012,W-.002,.027,.061,'Lip',.002)
  if i<8:
   f.b('Cupboard return',x,-.238,.531,W-.01,.613,.829,'Board')
   for s in (() if joinery(f,i,x,W) else (-1,1)):
    u=x+.25*W*s
    f.b('Lower oak door',u,.069,.52,W*.5-.005,.039,.813,('Oak','Walnut','Cherry','Oak')[i%4],.002)
    f.disk('Brass face',u-s*.117,.093,.854,.015,.011,'Latten')
    f.disk('Coffee latch',u-s*.117,.108,.854,.009,.016,'Bronze',10)
  else:
   for j,z in enumerate((.107,.361,.622,.918,1.229,1.547,1.853)):
    f.b('Thin glass shelf',x,-.253,z,W-.044,.512,.016,'Flint')
    for s in (-1,1):f.b('Shelf lug',x+s*(W/2-.038),-.212,z-.017,.047,.157,.014,'Inox')
    for k in range(2 if j%2 else 3):
     u=x+(k-(.5 if j%2 else 1.))*(.189)
     idx=RNG.choice((1,2,3,4,5,6,7,8,9,11,12,13,14,16,17,21,24,25))
     sample(f,u,-.245,z+.014,idx,RNG.uniform(.424,.568))
   f.b('Heel reflector',x,-.251,.108,W-.073,.439,.01,'Lining')
   for offset in (-.177,.177):
    f.b('Recessed up-light',x+offset,-.236,.116,.071,.081,.012,'OpalPlane')
   f.b('Case doors',x,.019,1.127,W-.033,.018,1.981,'LowIron')
   f.fr('Case frame',x,.036,1.126,W-.006,.069,2.05,.062,'Lip')
   f.disk('Lock',x-W/2+.048,.076,.952,.013,.014,'Latten')
  for z in (2.197,2.819):
   if 4<=i<8 and z<2.5:continue
   if upper(f,i,x,z):continue
   if i==11 and z<2.3:
    boots(f,x,-.328,z);continue
   if z>2.7 and i==0:
    for s in (-1,1):
     f.b('Archival cases',x+.085*s,-.365,3.048,.157,.138,.457,'Ink',.021)
    ring('Handle',f.p(x,-.327,3.309),0,.083,.009,'Latten',15)
    continue
   if z>2.7 and i%4==1:
    for a in (-1,1):sample(f,x+.131*a,-.229,z,(5*i+a)%28,.77)
   else:sample(f,x,-.266,z,(i*5+int(z*11))%28,RNG.uniform(.96,1.29))
  for z in (.981,1.591,2.197,2.823):
   if z<2.18 and i>7:continue
   downlight(*f.p(x,-.193,z+.511),.053)
  if i>=8:continue
  if 4<=i<8:continue
  sample(f,x-.097,-.296,.982,(i+12)%28,1.14)
  sample(f,x+.163,-.298,.982,(i+5)%28,.652)
  for k in range(4):
   u=x+.133*(k-1.5)
   if (i+k)%3==0:jar(f,u,-.045,.979,(i*3+k+4),.737)
   else:sample(f,u,-.057,.98,(3*i+7*k)%28,.375)
   f.b('Specimen label',u,.051,.991,.071,.041,.025,'Vinyl',.0)
   f.b('Index',u,.074,.993,.039,.003,.005,'Rule')
  if i==3:
   sample(f,x,-.275,1.593,25,1.249)
  else:
   f.b('Half shelf',x,-.246,1.854,W-.038,.511,.012,'Flint')
   for z in (1.594,1.865):
    for k in (-1,0,1):sample(f,x+k*.185,-.242,z,RNG.randrange(28),RNG.uniform(.44,.672))
 for j in range(15):
  x=j*W
  t=.033 if j in (0,4,8,14) else .022
  z0=.088 if j in (0,8,14) else 1.539 if j%4 else .894
  if j==7:z0=2.145
  # Deep uninterrupted bays in the Materials Library. A full board every
  # 630 mm blocked the light and erased all specimens in an oblique view.
  # Set solid gables at the two ends, narrow stiles supporting continuous
  # shelf edges between them, and a partial-height return by the tall doors.
  if j in (0,14):
   f.b('Case end',x,-.246,(3.389+z0)*.5,t,.59,3.389-z0,'Board',.002)
   continue
  f.b('Upright',x,.0364,(3.389+z0)*.5,t+.003,.048,3.389-z0,'Oak'if j%3 else'Lip',.002)
  f.b('Recessed stud',x,-.526,(3.389+z0)*.5,t,.038,3.389-z0,'Ivory',.002)
  if j==8:
   f.b('Case return',x,-.263,1.114,.024,.545,2.052,'Lining')
  if j in (2,5,8,10,12):
   for base in (2.193,2.813):
    f.b('Crystal cheek',x,-.249,base+.265,.010,.491,.526,'Float')
  for z in (2.164,2.785,3.388):
   f.disk('Shelf stud',x,.063,z-.053,.005,.006,'Latten',9)
 stilllife.bays(f.shift(4*W),W)
 layer('14 • Materials Library / oak bays')
 # Mobile shelving ladder: brushed stiles, tiny head wheels and rubber shoes.
 u=8.465*W
 f.span('Guide runner',(.088,.144,2.801),(end-.088,.144,2.801),.013,'Steel')
 for side in (-1,1):
  x=u+.228*side
  f.span('Rolling ladder',(x,.631,G+.062),(x,.144,2.815),.016,'BrightSteel',10)
  f.span('Shoe',(x,.631,G+.023),(x,.619,G+.098),.027,'Cover',10)
  cyl('Rubber foot',*f.p(x,.631,G+.022),.042,.034,'Cover',9)
  f.disk('Axle',x,.159,2.802,.037,.039,'BrightSteel')
 for j in range(11):
  t=.046+j*.087
  f.span('Ladder tread',(u-.229,.631-.487*t,G+.079+t*2.734),(u+.229,.631-.487*t,G+.079+t*2.734),.014,'Steel',9)
def glass_bank():
 layer('15 • Materials Library / glass bottles')
 f=JARS
 W=1.317
 for i in range(4):
  u=(i+.5)*W
  if i!=3:f.b('Warm back',u,-.398,1.616,W,.027,3.161,'PhialBack')
  else:f.b('Translucent rear',u,-.412,1.616,W,.024,3.167,'Float')
  f.b('Bottom box',u,-.138,.118,W,.573,.139,'Steel')
  f.b('Display head',u,-.128,3.066,W,.558,.182,'Steel')
  f.b('Light reveal',u,-.117,2.965,W-.045,.317,.018,'WhiteLite')
  f.b('Bright sill',u,-.109,.196,W-.051,.361,.014,'Ivory')
  for a in (-.489,-.162,.162,.489):
   cyl('Sill socket',*f.p(u+a,-.123,.203),.047,.013,'BrightSteel',12)
   cyl('Uplight lens',*f.p(u+a,-.123,.211),.039,.007,'OpalPlane',12)
  for side in(-1,1):
   f.b('Inside reflector',u+side*.603,-.353,1.582,.022,.033,2.742,'OpalPlane')
  for a in [-.302,.302]:
   f.b('Seal',u+a,.124,1.578,.005,.012,2.702,'Inox')
  f.b('Case plate',u,.119,1.569,W-.019,.015,2.849,'PaleGlass')
  for k in range(10):
   z=.276+k*.256
   f.b('Glass display shelf',u,-.112,z,W-.029,.446,.014,'Float')
   f.b('Glazed edge',u,.119,z,W-.094,.012,.009,'Inox')
   n=10 if (k%3) else 9
   for t in range(n):
    if RNG.random()<.129:continue
    p=u+((t+.5)/n-.5)*(W-.092)+RNG.uniform(-.017,.017)
    q=RNG.randrange(len(DRESSING))
    s=RNG.uniform(.789,1.288) if q%5!=3 else RNG.uniform(.681,1.235)
    jar(f,p,-.061+RNG.uniform(-.071,.079),z+.008,q,s)
   # Shallow and deep samples pick up distinct highlights. Use separate
   # deterministic placement to preserve the exhibits around the room.
   gen=Random(1187+173*i+k)
   for a in range(7):
    if gen.random()<.22:continue
    q=gen.randrange(len(DRESSING));scale=gen.uniform(.78,1.24)
    p=u+((a+.5)/7.-.5)*1.177+gen.uniform(-.022,.022)
    instance('phial %02d'%q,*f.p(p,-.269+gen.uniform(-.014,.028),z+.008),f.a+gen.uniform(-.17,.17),scale)
   for s in (-1,1):f.b('Silver bracket',u+s*.625,-.264,z-.021,.074,.19,.021,'Zinc')
 for j in range(5):
  f.b('Bright mullion',j*W,.137,1.586,.068,.091,3.119,'Inox',.003)
  f.b('Rear post',j*W,-.375,1.586,.061,.093,3.119,'Inox')
  if j in (0,4):f.b('Return',j*W,-.133,1.582,.024,.51,3.065,'Float')
 for s in (.38,2.666):f.b('Fascia',2*W,.149,s,.022,.019,.231,'Steel')
 # Shallow returns and the open view through the internal glazed door.
 block('Opening over glass case',6.032,6.781,.098,7.689,3.151,3.469,'Chalk')
 block('Side panel',4.217,6.606,6.283,7.699,G,3.317,'White')
 block('Access recess',4.105,6.383,.062,4.882,G,3.288,'Greywall')
 block('Panel',5.864,6.284,4.873,6.277,.009,.088,'Greywall')
 block('Glazing base',3.769,6.286,4.881,6.31,-.036,.091,'Screed')
 f.extent('Panel tongue',5.283,6.691,-.661,.038,.082,3.196,'White')
 for i in range(6):
  y=6.446+.181*i
  box('Side floating shelf',6.86,y,.942+i*.297,.314,.193,.024,'White')
  sample(f,y-.978,.225,.962+i*.297,(i+18)%28,.497)
def library_room():
 layer('13 • Materials Library / entrance gallery')
 block('Floor',LEFT,RIGHT,-.012,DOWN,-.21,G,'Studio')
 block('Polished reveal',LEFT+.024,RIGHT-.006,.047,.387,G-.013,G+.001,'Poured')
 block('Raised side',11.875,RIGHT,.101,FRONT,G,3.723,'Oak')
 block('External wall',RIGHT-.032,WING,.03,25.484,LOW-.26,F1,'Greywall')
 block('End pier',11.69,RIGHT,FRONT,FRONT+.111,G,3.464,'White')
 block('Front return',3.808,6.91,.008,.972,G,3.552,'Cool')
 block('Upper reveal',LEFT+.019,RIGHT,.169,FRONT,3.47,3.572,'Ivory')
 block('Loading bay roof',LEFT+.012,RIGHT,.077,FRONT+.013,F1-.197,F1,'Cement')
 for j in range(6):
  y=.911+j*1.481
  box('Ceiling joint',8.813,y,3.465,5.745,.009,.008,'Stone')
  for x in (7.344,10.725):downlight(x,y+.123,3.458,.091)
 for j in range(4):
  x=7.41+j*1.152
  box('Crowding line',x,4.812,3.467,.008,9.182,.006,'Stone')
 f=Face(9.856,8.651)
 for i in range(4):
  x=(i-1.5)*.687
  f.b('Rolling plywood module',x,.0,.603,.679,.86,.917,'Board')
  for s in (-1,1):
   for t in (-1,1):
    u=x+s*.294
    f.span('Trolley wheel',(u,.366*t-.016,.101),(u,.366*t+.018,.101),.073,'Cover',10)
    f.span('Trolley axle',(u,.366*t-.027,.101),(u,.366*t+.031,.101),.033,'Inox',10)
    f.b('Bracket',u,.366*t,.138,.087,.066,.071,'BrightSteel')
  for j in range(2):
   z=.394+.452*j
   f.b('Mobile drawer',x,.444,z,.673,.028,.443,'Ivory',.003)
   f.disk('Circular inset',x-.231,.464,z+.146,.022,.012,'Dark')
   f.disk('Recess',x-.231,.468,z+.146,.014,.008,'GreyIron')
   f.b('Small code',x+.138,.466,z+.139,.119,.014,.029,'Stone')
  f.b('Birch worktop',x,.0,1.093,.686,.892,.079,'Natural',.003)
 # Hatched tape remnant at the public side of the gallery.
 for x,y in ((8.361,1.222),(9.608,4.849)):
  for j in range(10):
   box('Tape',x+.038*j,y,G+.002,.037,.049,.004,'Safety'if j%2 else'Soot',0.,.167)
def build():
 bottle_prototypes();specimens();library_room();bank();glass_bank()

