"""74 Huntley Street — historic entrance to the Nurses' Home.
Reconstruction informed by SoL 19, historic plan & street view and HE 1113060.
Only the public street face. Not an interior model or current access survey.
"""
from form import *
from random import Random
name='Huntley Street'
base='School • 74'
foot=[(48.573,-153.189),(70.438,-153.890)]
W=math.dist(*foot);ang=atan2(foot[1][1]-foot[0][1],foot[1][0]-foot[0][0])
M=11.217; por=2.975;outer=1.942;deep=1.861
# Stations read from the long edge of the 1906 plan, left to right from University St.
B1=3.745; B2=18.298; mids=[B1,B2]
side=[B1-1.226,B1+1.226,7.108,15.16,B2-1.226,B2+1.226]
cent=[M-1.05,M,M+1.05]
floors=[(4.112,6.295),(7.686,9.558),(10.47,12.221),(13.099,14.61),(15.992,17.29),(18.123,19.528)]
R=Random(19070402)
def stone():return R.choices(['limestone','limestone2','shell','ash'],weights=[58,21,18,3])[0]
def tint(i):return R.choice(['gl1','gl1','gl2','gl2','gl0','gl4'] if i<4 else ['gl3','gl4','gl1','gl5'])
def bevelled(l,r,b,a,d,m,n='Courses'):
 wall(l,r,.008,d,b+.0035,a-.0035,m,n,.003)
def lower():
 g.group('01 • Plinth / 01 • Channelled stone')
 # Saw against the true openings at every bed joint.
 apertures=[(x-2.563,x+2.563,0,3.814)for x in mids]
 for x in side:apertures.append((x-.51,x+.51,*floors[0]))
 apertures.extend([(M-outer-.123,M+outer+.123,0,6.343),(7.26,7.906,1.166,2.695)])
 for s in [0,1]:
  a=0 if not s else M+por
  b=M-por if not s else W
  run(a,b,.006,[(.268,.372,'ash'),(.071,.417,'limestone2'),(.099,.341,'limestone'),(.025,.396,'limestone2')],'Rusticated plinth')
 cuts=sorted(set([i*(6.824/19)for i in range(20)]+[v for _,_,a,b in apertures for v in (a,b)]))
 for z,q in zip(cuts,cuts[1:]):
  if q-z<.002:continue
  row=int((z+q)*9.5/6.824)
  for l,r in merge([(x,y)for x,y,h,j in apertures if h<(z+q)/2<j],0,W):
   if r<=l:continue
   wall(l,r,.004,.196,z,q,'ash','Back of channels')
   joints=[k*1.65+(.876 if row%2 else 0)for k in range(13)]
   js=[l]+[x for x in joints if l+.303<x<r-.333]+[r]
   for a,b in zip(js,js[1:]):
    wall(a+.002,b-.002,.188,.247+R.uniform(-.002,.003),z+.009,q-.009,stone(),'Rusticated limestone',.006)
 for l,r in [(0,M-por),(M+por,W)]:
  run(l,r,6.824,[(.041,.295,'limestone2'),(.071,.327,'shell'),(.027,.307,'drip'),(.067,.383,'limestone'),(.043,.404,'ash')],'Stringcourse')
 x=7.583;sash(x,1.166,2.695,.641,.109,'gl2','paint',True)
 plinth(x,1.166,2.695,.711,.288,'limestone2')
 g.group('01 • Plinth / 02 • Sash and keystone')
 for x in side:
  a,b=floors[0];sash(x,a,b,1.082,.096,tint(0))
  for d,w,v,m in ((.262,1.018,.046,'ash'),(.276,1.094,.067,'limestone'),(.294,1.208,.071,'shell'),(.257,1.343,.036,'limestone2')):
   for s in (-1,1):box(x+s*w*.5,(.067+d)*.5,(a+b)*.5,v,d-.067,b-a,m,'Cavetto reveal')
  for s in (-1,1):
   # A short carved tail below the projecting sill.
   box(x+s*.537,.276,a-.183,.142,.12,.271,'limestone2','Sill ear')
  wall(x-.693,x+.693,.072,.466,a-.126,a,'shell','Sill',.008)
  wall(x-.628,x+.628,.087,.39,a-.171,a-.126,'ash','Sill drip')
  for i in range(5):
   def p(j,r):return x+(j-2.5)*r/5
   extrude([(p(i,1.35),b),(p(i+1,1.35)-.009,b),(p(i+1,1.948)-.012,b+.352),(p(i,1.948),b+.352)],.01,.297 if i!=2 else .413,stone(),'Keyed lintel',.005)
  box(x,.288,b+.358,.413,.258,.061,'shell','Keystone cornice',.003)
def bow(x,image):
 g.group('01 • Plinth / 0'+str(3+image)+' • '+['Sitting-room bow','Dining-room bow'][image])
 # Three lights follow the same radius as the carved plinth. True circular arc.
 R=3.902;A=.728;C=x,.271-R*cos(A)
 bend(C,R,-A,A,.004,.327,.399,'ash','Granite foot')
 bend(C,R+.042,-A,A,.322,.064,.401,'limestone2')
 for j in range(8):
  a,b=-A+j*A*.25,-A+(j+1)*A*.25
  bend(C,R-.049,a+.0008,b-.0008,.393,.375,.272,stone(),'Curved podium',3)
 for f,t,h,m in [(0,.767,.091,'limestone'),(.066,.856,.058,'chalk'),(.027,.916,.038,'shadow')]:bend(C,R+f,-A,A,t,h,.44,m)
 # Base returns at walls. Round columns modelled as repeated linked geometry.
 for j in range(4):
  t=-A+j*2*A/3
  if j in (0,3):
   central(C,t,R-.13,2.04, .238,2.246,.312,'limestone','Curved return',.008)
  else:
   g.instance('NH • Volute',loc(C[0]+(R-.061)*sin(t),C[1]+(R-.061)*cos(t),.949),t)
 for j in range(3):
  l=-A+j*2*A/3;r=l+2*A/3
  curved(C,R-.251,l,r,2.021,2.212,.024,tint(0),'Faceted bow glazing',8)
  for m,h in [(0.969,.074),(2.481,.082),(3.09,.058)]:
   bend(C,R-.156,l,r,m,h,.107,'paint','Transom',8)
   bend(C,R-.147,l,r,m-.013,.012,.091,'bronze','Putty line',8)
  for i in range(5):
   t=l+(r-l)*i/4
   z0=.993 if i%2==0 else 2.559
   central(C,t,R-.184,(z0+3.1)/2,.055 if i%2==0 else .028,3.1-z0,.079,'paint','Box mullion')
  # Fine bronze security grille to low panes.
  bend(C,R-.098,l+.011,r-.011,1.41,.021,.028,'bronze','Interior bar',7)
  for i in range(8):
   t=l+(i+.5)*(r-l)/8;central(C,t,R-.097,1.182,.012,.475,.018,'graphite','Baluster')
 for f,t,h,m in [(.078,3.132,.088,'limestone'),(.137,3.222,.074,'shell'),(.052,3.294,.176,'limestone2'),(.106,3.468,.063,'limestone'),(.145,3.571,.079,'shell'),(.203,3.65,.129,'limestone'),(.216,3.779,.026,'lead')]:
  bend(C,R+f,-A,A,t,h,.52,m,'Curved corona')
 for j in range(28):
  t=-A+(j+.5)*2*A/28;central(C,t,R+.079,3.553,.126,.089,.129,'shell','Dentil')
 # Watertight top of the polygonal bow roof, returned well behind the wall.
 sweep=[loc(x+(R+.198)*sin(t),C[1]+(R+.198)*cos(t),0)[:2]for t in (i*A/18 for i in range(-18,19))]
 g.prism('Lead covering',sweep+[(x+2.54,-.029),(x-2.54,-.029)],3.746,3.79,'lead')
 for s in (-1,1):box(x+s*2.454,.17,1.956,.26,.331,3.702,'limestone','Bow closer')
def upper():
 g.group('02 • Stock brick / 01 • Flemish bond')
 # Coursed bricks are independent faces with a bed behind the joint. Interrupt each
 # header/stretcher at openings, not by pushing a pane onto the outside of a wall.
 holes=[]
 for k,(z,b)in enumerate(floors):
  if k==0:continue
  for i,x in enumerate(side):
   w=.671 if i in (2,3)and k<4 else 1.216 if k<4 else 1.075
   holes.append((x-w*.5,x+w*.5,z,b))
  if k<3:holes.append((M-1.53,M+1.53,z,b))
  else:
   for x in cent if k==3 else [M]:holes.append((x-.468,x+.468,z,b))
 for z,q in zip([7.024]+[e for zs in floors[1:]for e in zs],[e for zs in floors[1:]for e in zs]+[20.263]):
  for l,r in merge([(x,y)for x,y,h,j in holes if h<(z+q)/2<j],0,W):
   wall(l,r,.003,.132,z,q,'joint' if z in (14.61,17.29) else 'mortar','Bed joint')
 for k in range(161):
  a=7.072+k*.082;b=a+.072
  if b>20.20:break
  if 14.697<a<15.726 or 17.605<a<17.798 or 19.703<a:continue
  spans=[(l,r)for l,r,h,j in holes if a<j and h<b]
  if a<14.695:spans.extend([(0,1.139),(W-1.051,W)])
  for l,r in merge(spans,0,W):
   if r-l<.01:continue
   i=math.floor(l/.351)-1
   while (u:=i*.351+(k%2)*.1755)<r:
    for f,d in [(u,u+.234),(u+.234,u+.351)]:
     x=max(l,f+.004);v=min(r,d-.004)
     if x+.021<v:
      m=R.choice(['brick','brk2','brk3','brk4','blue','pink','brick','brick','brk2','brick'])
      wall(x,v,.121,.148+R.uniform(-.002,.002),a,b,m,'Burnt header' if d-f<.17 else 'Red stretcher')
    i+=1
 g.group('02 • Stock brick / 02 • Alternating stone quoins')
 for s in (0,1):
  for j in range(19):
   a=7.072+j*.403;w=1.147 if not s else 1.06
   l,r=(0,w)if not s else (W-w,W)
   bevelled(l,r,a,a+.402,.204 if j%2 else .167,stone()if j%2 else 'brk3','Stone band' if j%2 else 'Brick band')
 for j,x in enumerate(side):
  g.group('02 • Stock brick / 03 • Upper box sashes')
  for k,(a,b)in enumerate(floors[1:],1):
   w=.671 if j in (2,3)and k<4 else 1.216 if k<4 else 1.075
   reveal(x,a,b,w,k)
   sash(x,a,b,w+.006,.081,tint(k),'paint',span=bool(k%3==0))
def reveal(x,a,b,w,k):
 s=.153
 for t in (-1,1):
  wall(x+t*(w*.5+.009)-.04,x+t*(w*.5+.009)+.04,.041,s,a,b,'ash' if k>3 else 'glazed','Reveal')
 wall(x-w*.5-.129,x+w*.5+.129,.002,.317,a-.089,a,'shell' if k<4 else 'limestone2','Sill',.006)
 wall(x-w*.5-.108,x+w*.5+.108,.005,.253,a-.124,a-.088,'ash','Throating')
 for j in range(7):
  def p(i,q):return x+(i-3.5)*q/7
  s=w+.078;f=s+.276
  extrude([(p(j,s),b),(p(j+1,s)-.005,b),(p(j+1,f)-.007,b+.212),(p(j,f),b+.212)],.096,.179 if k<4 else .195,R.choice(['brk3','brk2','clay'])if k!=4 else stone(),'Gauged brick arch')
 if k>3:return
 z=b+min(.437,(15.-b)*.81)
 extrude([(x-.086,b-.025),(x+.086,b-.025),(x+.152,z),(x-.152,z)],.009,.295,'limestone','Raised keystone',.004)
 for t in (-1,1):
  u=x+t*(w*.5-.026)
  extrude([(u-.05,a-.103),(u+.067,a-.103),(u+.044,a-R.uniform(.149,.335))],.157,.158,'blue','Sill bleed')

def door():
 from titling import cast
 g.group('03 • Portico / 01 • Panelled doors and stone steps')
 steps(M-1.942,M+1.942,.009,.636,4,.008,.641,.309,'limestone2','Threshold')
 for i in range(4):
  z=.01+(1+i)*.15675
  box(M,.671+.309*(4-i),z-.024,3.834,.037,.049,'ash','Nosing',.005)
 # Behind the columns the double leaves, panels and sidelights are independent solids.
 wall(M-1.98,M+1.98,.005,.052,.638,3.724,'cut','Door reveal')
 wall(M-1.04,M+1.04,.047,.144,.652,3.324,'mahogany','Oak doors')
 for s in (-1,1):
  x=M+s*.529
  aperture(x,.668,3.285,1.032,.172,.108,'mahogany2','Stiles',.083)
  wall(x-.389,x+.389,.169,.185,.792,1.294,'cut','Fielded panel')
  aperture(x,.802,1.29,.793,.182,.034,'cedar','Raised moulding',.055)
  box(x,.188,1.046,.656,.046,.34,'mahogany','Panel',.008)
  wall(x-.409,x+.409,.152,.183,1.467,3.153,'gl2','Vision panel')
  aperture(x,1.458,3.174,.833,.195,.038,'cedar','Inner lip',.044)
  for j in range(2):box(x,.217,2.053+j*.514,.793,.031,.025,'mahogany2','Glazing bars')
  box(x,.216,2.322,.021,.029,1.658,'mahogany2','Vertical bar')
  box(x,.207,1.388,.841,.081,.101,'mahogany','Mid rail')
  box(x,.219,.725,.838,.02,.134,'bronze','Kick plate')
  for z in (1.303,1.916):
   dot(M+s*.158,.235,z,(.048,.016,.048),'bronze','Rosette')
   line((M+s*.158,.23,z),(M+s*.158,.32,z),.016,'gilt','Return')
  line((M+s*.158,.319,1.296),(M+s*.158,.319,1.925),.019,'bronze','Door pull',12)
  wall(M+s*1.468-.317,M+s*1.468+.317,.035,.095,.664,3.277,'gl1','Sidelight')
  aperture(M+s*1.468,.668,3.271,.819,.113,.094,'mahogany','Sidelight frame')
  for z in (1.396,2.034,2.574):box(M+s*1.47,.16,z,.663,.038,.038,'mahogany2','Sidelight mullion')
  box(M+s*1.47,.168,1.953,.043,.054,2.412,'mahogany','Stile')
  box(M+s*1.124,.192,1.934,.155,.192,2.625,'mahogany','Outer stile',.008)
  ionic(M+s*1.489,.614,.634,3.347,.183,22)
 x0=M-1.94;x1=M+1.94
 run(x0,x1,3.303,[(.074,.913,'limestone2'),(.054,.973,'shell'),(.253,.894,'limestone'),(.036,.903,'ash'),(.025,.967,'shell'),(.044,.99,'limestone2'),(.085,1.055,'shell'),(.045,1.089,'lead')],'Ionic entablature')
 cast(M,.895,3.427,'74',.232,.082,.006,'bronze')
 # Shallow barrel over the recessed oak doors. The radial joinery is in front of the fanlight.
 z=3.961;r=1.925
 for i in range(28):
  f=pi*i/28;a=pi*(i+1)/28
  extrude([(M,z-.002),(M+r*cos(f),z+r*sin(f)),(M+r*cos(a),z+r*sin(a))],.018,.106,'gl1' if i%7<3 else 'gl2','Fanlight')
 box(M,.098,3.891,3.853,.091,.164,'mahogany','Transom cill')
 for a in (r-.04,1.507,.708):arch(M,.218,z,a-.073,a,.132,'mahogany2',count=38)
 for k in range(21):
  u=pi*k/20;rad=.344 if k%2==0 else .701
  line((M+cos(u)*rad,.198,z+sin(u)*rad),(M+cos(u)*1.879,.198,z+sin(u)*1.879),.016 if k%2 else .024,'mahogany2','Radial rib')
 arch(M,.241,z,.0,.339,.162,'mahogany2',count=16)
 # Narrow lantern hanging from the ceiling, not a point source drawn on glass.
 line((M,1.306,5.935),(M,1.306,5.118),.014,'graphite','Chain')
 pier(M,1.306,5.053,5.177,.198,'iron',.051,'Lantern head',6)
 pier(M,1.306,4.718,5.051,.123,'lamp',.162,'Opaline lantern',6)
 pier(M,1.306,4.653,4.726,.056,'bronze',.164,'Lantern drip',6)
 for i in range(6):
  c=cos(tau*i/6);s=sin(tau*i/6)
  line((M+.13*c,1.306+.13*s,4.716),(M+.169*c,1.306+.169*s,5.063),.011,'iron')
def archway():
 from titling import cast
 g.group('03 • Portico / 02 • Channelled piers and voussoirs')
 z=3.961;r=outer;ro=2.432;L=M-por;U=M+por
 for s in (-1,1):
  a,b=sorted([M+s*r,M+s*por])
  wall(a+.013,b-.013,.001,deep-.058,.006,6.594,'ash','Arch backfill')
  for k in range(11):
   d=deep+.065 if k==0 else deep+.021 if k==1 else deep
   wall(a+.004,b-.004,.019,d,k*z/11+.008,(k+1)*z/11-.009,stone(),'Rusticated pier',.006)
   box((a+b)/2,d+.003,(k+1)*z/11-.021,b-a-.005,.009,.012,'limestone2','Raked joint')
  for k in range(7):
   u=z+k*.356;v=u+.356
   # Spandrel trimmed against outer arch, short straight segments.
   cl=stone()
   for j in range(4):
    l=u+j*.089;q=l+.089
    def edge(y):return M+s*sqrt(max(0,ro*ro-(y-z)**2))
    extrude([(edge(l),l+.008*(not j)),(M+s*por,l+.008*(not j)),(M+s*por,q-.008*(j==3)),(edge(q),q-.008*(j==3))],.005,deep,cl,'Haunch')
  for offset in (0,.116):
   wall(a-.032,b+.032,.02,deep+.061,z-.174+offset,z-.093+offset,'shell','Impost',.005)
  # Linear part of the torus, fillet and cavetto. Upper part returns continuously.
  for r1,r2,f,m in [(r-.066,r-.015,.129,'shell'),(r-.015,r+.012,.105,'limestone2'),(r+.011,r+.101,.08,'ash'),(r+.097,r+.126,.141,'shell')]:
   x,y=sorted([M+s*r1,M+s*r2]);wall(x,y,.066,deep+f,.02,z-.146,m,'Reveal moulding')
 # Intrados stones are extruded the entire depth.
 for j in range(19):
  a=j*pi/19;b=(j+1)*pi/19;key=j==9
  arch(M,deep+(.101 if key else .004),z,r,ro+(.076 if key else 0),deep-.075,stone(),a+.0021,b-.0021,4,'Crown key' if key else 'Voussoir')
 for r1,r2,f,m in [(r-.073,r-.014,.128,'shell'),(r-.014,r+.012,.108,'limestone2'),(r+.011,r+.041,.078,'ash'),(r+.041,r+.067,.068,'limestone2'),(r+.067,r+.097,.09,'limestone'),(r+.096,r+.126,.141,'shell')]:
  arch(M,deep+f,z,r1,r2,deep+f-.043,m,count=59)
 g.group('03 • Portico / 03 • Cornice and inscription')
 run(L,U,6.426,[(.083,deep+.036,'limestone2'),(.054,deep+.081,'shell'),(.088,deep+.107,'limestone'),(.277,deep+.058,'limestone'),(.052,deep+.104,'shell')],'Frieze')
 cast(M,deep+.058,6.711,'NURSES’ HOME',.231,.174,.009,'shadow')
 for i in range(21):box(L+(i+.5)*(U-L)/21,deep+.158,7.037,.158,.284,.158,'limestone','Dentil')
 for x in (L,U):
  for j in range(6):box(x,.421+j*.271,7.037,.389,.151,.151,'limestone','Dentil return')
 run(L-.144,U+.144,7.105,[(.051,deep+.281,'ash'),(.081,deep+.328,'shell'),(.077,deep+.357,'limestone2'),(.024,deep+.37,'lead')],'Crown')
 # Heritage sign and a quiet contemporary street number, editable labels.
 box(U-.463,deep+.036,1.717,.421,.071,.424,'ceramic','UCL door number',.008)
 cast(U-.463,deep+.074,1.661,'74',.185,.031,.007,'chalk',False)
def centre():
 g.group('02 • Stock brick / 05 • Central window bay')
 for a,b in [(7.686,9.558),(10.47,12.221)]:
  for i,x in enumerate(cent):
   sash(x,a,b,.971,.091,tint(1))
   for s in (-1,1):
    box(x+.516*s,.235,(a+b)/2,.119,.39,b-a,'limestone','Mullion')
    box(x+.475*s,.407,(a+b)/2,.044,.079,b-a,'shell','Fillet')
  for s in (-1,1):
   box(M+s*1.69,.168,(a+b)/2,.249,.351,b-a,'limestone','Jamb')
   box(M+s*1.81,.269,(a+b)/2,.063,.284,b-a,'shell','Architrave')
  run(M-1.857,M+1.857,a-.164,[(.065,.444,'ash'),(.098,.503,'shell')],'Apron')
  run(M-1.837,M+1.837,b,[(.077,.387,'limestone2'),(.081,.425,'shell'),(.055,.489,'limestone'),(.041,.506,'ash')],'Corona')
 wall(M-1.762,M+1.762,.054,.262,9.789,10.377,'limestone','Parapet')
 for s in (-1,1):
  wall(M+s*1.601-.14,M+s*1.601+.14,.174,.377,9.758,10.396,'shell','Spandrel return')
 box(M,.295,10.037,2.772,.146,.418,'shell','Panel')
 box(M,.371,10.037,2.546,.023,.269,'limestone2','Recess')
 for j in range(22):box(M+(j-10.5)*.163,.356,10.233,.093,.17,.122,'shell','Denticulation')
 # Segmental pediment above the higher triple light.
 span=2.034;r=5.313;A=math.asin(span/r);z=12.498-r*cos(A)
 for ri,ro,d,m in [(r-.308,r,.316,'limestone'),(r,r+.054,.468,'limestone2'),(r+.053,r+.121,.511,'shell'),(r+.12,r+.187,.576,'limestone'),(r+.179,r+.216,.606,'lead')]:
  arch(M,d,z,ri,ro,d-.028,m,pi/2-A,pi/2+A,32,'Segmental hood')
 # Central tympanum closes the slender crescent between the hood and its base.
 capz=12.456;cr=r-.127;sw=sqrt(cr*cr-(capz-z)**2)
 for i in range(21):
  l=-sw+2*sw*i/21;u=-sw+2*sw*(i+1)/21
  pp=[(M+l,capz),(M+u,capz)]
  if i<20:pp.append((M+u,z+sqrt(cr*cr-u*u)))
  if i>0:pp.append((M+l,z+sqrt(cr*cr-l*l)))
  extrude(pp,.104,.279,'limestone2','Tympanum')
 for k,x in enumerate(cent):
  a,b=13.222,14.61
  box(x,.116,13.141,1.048,.192,.107,'ash','Sill apron')
  sash(x,a,b,.923,.105,tint(3))
  plinth(x,a,b,.947,.268)
 for k in [4,5]:
  a,b=floors[k];sash(M,a,b,.927,.082,tint(k))
  reveal(M,a,b,.938,k)

def crown():
 g.group('02 • Stock brick / 04 • Dentils and modillions')
 def corn(z,d,h,m,over=.03,n='Cornice'):
  wall(-over,W+over,-.002,d,z,z+h,m,n)
 for z,d,h,m in [(14.701,.297,.091,'limestone'),(14.791,.336,.048,'shell'),(14.836,.364,.069,'limestone2'),(14.903,.302,.145,'limestone'),(15.046,.361,.069,'shell'),(15.23,.414,.118,'ash'),(15.342,.486,.044,'shell'),(15.382,.523,.128,'limestone'),(15.494,.65,.05,'ash'),(15.54,.699,.122,'shell'),(15.662,.74,.024,'lead'),(15.684,.307,.117,'brk3'),(15.795,.221,.094,'brick')]:
  corn(z,d,h,m)
 for j in range(64):
  x=(j+.5)*W/64
  box(x,.324,15.196,.163,.305,.226,'limestone2','Dentil')
  if j%2==0:
   box(x,.357,15.263,.227,.38,.175,'limestone','Modillion')
   box(x,.475,15.348,.247,.292,.09,'shell','Modillion cap')
   box(x,.521,15.148,.139,.086,.079,'shell','Gutta')
   line((x-.104,.527,15.231),(x+.104,.527,15.231),.071,'limestone','Scroll',10)
 for z,d,h,m in [(17.54,.258,.063,'limestone2'),(17.595,.292,.136,'limestone'),(17.731,.305,.032,'lead'),(19.651,.211,.077,'limestone2'),(19.728,.256,.364,'limestone'),(20.091,.328,.107,'shell'),(20.198,.355,.052,'lead')]:
  corn(z,d,h,m)
 for i in range(15):
  x=W*i/14
  box(x,-.178,20.701,.046,.046,1.119,'graphite','Guard upright')
  box(x,-.178,20.256,.158,.159,.067,'lead','Foot')
 for i in (20.69,21.194):box(W/2,-.178,i,W,.037,.042,'graphite','Roof rail')
 g.group('04 • Street / Rainwater goods')
 for x in [1.262,7.814,14.542,W-1.176]:
  runout=7.396 if 7<x<16 else .315
  line((x,.294,runout),(x,.294,14.729),.052,'graphite','Cast iron stack',12)
  for j in range(10):
   h=.72+j*1.477
   if h<runout:continue
   pier(x,.294,h-.061,h+.044,.068,'iron',.079,'Socket',12)
   box(x,.237,h,.209,.13,.052,'graphite','Saddle')
   for s in (-1,1):dot(x+s*.087,.308,h,.012,'bronze','Bolt',7,4)
  pier(x,.293,14.376,14.608,.066,'graphite',.167,'Hopper',8)
  box(x,.299,14.556,.361,.291,.163,'graphite','Collector')
  box(x,.306,14.638,.419,.291,.074,'lead','Flange')
  line((x,.294,runout),(x,.164,runout-.177),.05,'graphite','Return',12)
  if runout>2:continue
  # Square cover in the flagstones.
  box(x,.839,.024,.44,.38,.021,'iron','Rain grille')
  for i in range(9):box(x+(i-4)*.048,.839,.041,.019,.325,.016,'graphite','Grating')
def fence():
 g.group('04 • Street / Railings and stone curb')
 with g.prototype('NH • rail finial'):
  pier(0,0,1.091,1.142,.026,'iron',.021,'Collar',8)
  pier(0,0,1.142,1.206,.014,'iron',.043,'Spear ferrule',5)
  pier(0,0,1.206,1.338,.043,'iron',.002,'Pike',5)
 with g.prototype('NH • stanchion'):
  box(0,0,.843,.065,.061,1.381,'iron','End post')
  for z in (.241,1.303,1.381):box(0,0,z,.088,.087,.053,'graphite','Strap')
  dot(0,0,1.494,.067,'iron','Knop')
 d=1.631
 for l,r in ((.006,M-por-.024),(M+por+.024,W-.006)):
  wall(l,r,d-.18,d+.139,.009,.194,'ash','Rail plinth')
  wall(l,r,d-.224,d+.167,.196,.268,'limestone2','Coping',.006)
  count=round((r-l)/.149)
  for j in range(count):
   x=l+(j+.5)*(r-l)/count
   box(x,d,.791,.023,.025,1.066,'iron','Square stock')
   g.instance('NH • rail finial',loc(x,d,.158))
   if j%2:box(x,d,1.175,.046,.047,.041,'graphite','Collar')
  for z in (.412,1.167,1.299):box((l+r)/2,d,z,r-l,.055,.034,'iron','Handrail')
  for i in range(6):g.instance('NH • stanchion',loc(l+.021+(r-l-.042)*i/5,d,.0))
 for x in [.029,W-.042]:
  for z in (.412,1.167,1.299):box(x,d*.5,z,.055,d,.034,'iron','Handrail')
  for j in range(9):
   y=.211+j*.16;box(x,y,.791,.026,.026,1.049,'iron','Picket')
   g.instance('NH • rail finial',loc(x,y,.158))
  box(x,.894,.132,.164,1.578,.254,'ash','Wall curb')
def build():
 R.seed(19070402)
 with g.prototype('NH • Volute'):ionic(0,0,0,2.183,.129)
 lower();bow(B1,0);bow(B2,1);upper()
 door();archway();centre();crown();fence()
if __name__=='__main__':
 build();print('Faces / batches / instances',sum(len(p[2])for p in g.DATA.values()),len(g.DATA),len(g.REFS))

