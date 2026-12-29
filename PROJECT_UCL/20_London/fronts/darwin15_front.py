"""Corfiato's 21 bays. The two-century Gower Street frontage is retained
as a closed vestibule between two exhibit cases, not a through passage.
Measurements and the bay index are interpretations of historical photographs.
"""
from darwin15_parts import *
F0=(120.554,-65.678)
F1=(195.811,-66.074)
MIDDLE=171.096
N=21
# Read window spacings independently on the two sides of the portal.
# The original host had placed the centre on the joint of two upper bays.
FACADE,LENGTH=wall(F0,F1)
OFFSET=(MIDDLE-F0[0])/FACADE.c
PORTAL=FACADE.at(OFFSET-LENGTH/2)
# Near the entrance the true visual centre falls between the older axes.
# Keep seven regular bays at the photographed pitch and reconcile the less
# certain ends to the two fixed corners instead of moving either neighbour.
PITCH=3.571
LOW_CENTRE=3.905
FIRST=7.632
PITCH_Z=3.773
PORCH_W=8.924
OPEN_W=5.411
PIER_W=(PORCH_W-OPEN_W)/2
PIER_X=(PORCH_W+OPEN_W)/4
CORNER_LEFT=(OFFSET-.275-3*PITCH)/11.5
CORNER_RIGHT=(LENGTH-OFFSET-.365-3*PITCH)/3.5
def axis(i):
 k=i-14
 if k< -3:return OFFSET-3*PITCH+(k+3)*CORNER_LEFT
 if k> 3:return OFFSET+3*PITCH+(k-3)*CORNER_RIGHT
 return OFFSET+k*PITCH
def girth(i):return (axis(i-1)+axis(i))*.5 if i>0 else 0.
def envelope():
 # Repair the shell as individual prismatic segments. A fan from the
 # first vertex of the original concave plan crossed the three recesses
 # above the side entrance. Each quad now has only its own diagonals.
 group('01 Upper shell and retained wings')
 for left,right,y1,y2 in [
    (120.632,133.395,-49.622,-49.678),(133.395,166.128,-52.739,-52.925),
    (166.128,171.636,-53.872,-53.894),(171.636,172.754,-51.858,-51.865),
    (172.754,203.668,-50.24,-50.386),(203.668,220.658,-54.378,-54.46),
    (220.658,233.933,-51.612,-51.675)]:
  poly=[(left,-65.23),(right,-65.23),(right,y2),(left,y1)]
  plate(poly,5.008,18.154,'Warm','Upper labs')
  plate(poly,18.154,18.238,'Lead','Roof deck')
 # Surface behind the retained Roberts fascias, north end and shared
 # laboratory plinth. Keep below-ground B40 and both its stair returns.
 for l,r,p,q,b,h in [(120.651,164.733,-65.215,-52.908,.748,5.014),
 (121.508,133.399,-52.911,-49.678,.127,5.032),
 (176.226,203.671,-65.515,-50.344,.143,5.026),
 (203.664,233.865,-65.699,-54.261,-.105,5.039),
 (220.665,233.899,-54.268,-51.629,-.109,5.038)]:
  box6(l,r,p,q,b,h,'Lime','Laboratory')
 box6(120.557,120.737,-65.699,-49.31,-.066,18.28,'Lime','Anatomy abutment')
 box6(120.634,121.621,-53.006,-49.307,-.05,5.026,'Warm','Stone return')
 box6(133.179,133.513,-52.625,-49.27,.002,18.209,'Stock','Rear pier')
 box6(172.377,176.31,-65.235,-56.814,1.067,5.021,'Linen','Stair return')
 # The Roberts corner shares the western retaining wall but has its own
 # steel sash kits. Keep the original corner by ending this run at F1.
 # Retain the three actual pipe assemblies in the old Roberts collection.
def lampskin():
 # Build the high and low lights only once, then instance four patterns
 # of internal shades per window size. Real jambs stay separate from sashes.
 for level in (0,1):
  for idx,c in enumerate(('Cold','Day','Blue','GreySky','Dormant','Sky','Twilight','Sun')):
   with kit('Casement %d %d'%(level,idx)):
    f=Face(X0,Y0)
    H=2.02 if level else 1.60
    W=2.015 if level else 1.982
    f.fill(-W/2,W/2,-.308,-.275,-H/2,H/2,c,'Grey plate glass')
    frame='Aluminium' if idx%3 else 'Steel'
    f.frame(0,-.219,0,W+.036,H+.058,.114,.062,frame,'Metal subframe')
    f.frame(0,-.162,0,W+.052,H+.071,.013,.027,'Gasket','Perimeter mastic')
    z=-H*.5+.29
    f.box(0,-.196,z,W-.069,.097,.043,frame,'Ventilator rail')
    for s in (-1,1):
     f.box(W*s/6,-.209,.122,.037,.059,H-.297,frame,'Steel mullion')
     f.box(W*s/6-.021,-.188,.117,.012,.031,H-.316,'Graphite','Glazing bead')
    if level or idx in (1,3,4):
     f.box(0,-.223,z-.135,W-.113,.047,.206,'GreyTin','Spandrel')
     for s in (-1,1):f.box(s*W/6,-.186,z-.136,.031,.039,.208,frame,'Joint')
    if idx in (1,2,4,6):
     count={1:7,2:13,4:4,6:19}[idx]
     for k in range(count):
      f.box(.0,-.266,H*.5-.107-k*.082,W-.125,.011,.012,'GreyTin' if idx!=1 else 'Enamel','Blind')
     for k in (-1,1):
      f.box(k*.775,-.262,H*.5-.068-.041*count,.007,.008,.082*count,'Mouse','Blind cord')
    if idx in (3,5,7):
     for i in range(3):
      f.box((i-1)*W/3,-.25,H/2-.139,.454,.011,.041,'LightGloss' if idx!=7 else 'Cream','Sash transom')
    if not level:
     for s in (-1,1):
      f.box(.62*s,-.105,z+.024,.158,.113,.028,'Black','Casement handle')
      f.box(.62*s,-.147,z+.021,.053,.073,.057,'Bronze','Turn catch')
 with kit('Low light'):
  f=Face(X0,Y0)
  f.box(0,-.24,.938,1.91,.047,.683,'Night','Lightwell')
  for j in range(8):f.box(0,-.149,.656+.077*j,1.911,.055,.026,'Graphite','Ventilator grille')
  f.frame(0,-.153,.909,1.975,.691,.132,.051,'Bronze','Low light frame')
  for j in (-1,0,1):f.box(j*.503,-.115,.922,.027,.071,.588,'Lead','Vertical bar')
def drip(f,u,d,z,h,w,k):
 # Uneven, restrained runoff at projecting arrises and weathered plinths.
 # Two tapered closed shapes; each casting is geometry throughout.
 f.shape([(u-.5*w,z),(u+.5*w,z),(u+.267*w,z-.48*h),(u+.061*w,z-h),(u-.149*w,z-.668*h)],d,d+.0016,k,'Weathering')
def arrange(i,z,level):
 x=axis(i)
 a=girth(i)-x;b=(girth(i+1) if i<20 else LENGTH)-x
 q=FACADE.at(x-LENGTH/2)
 c=['Portland','Lime','Ashlar','Portland','Ashlar','Portland'][i%6]
 w=1.99 if not level else 2.064
 v=2.023 if level else 1.603
 q.use('Casement %d %d'%(level,(7*i+i//3+int(z*17)+int(z)*i)%8),0,0,z)
 # Solid reveals, with a slim raised architrave only at the upper floors.
 for side in (-1,1):
  q.box((w*.5+.024)*side,-.153,z,.064,.339,v+.113,'Cill' if not level else 'Lime','Jambs')
  q.box(0,-.151,z+side*(v*.5+.023),w,.306,.064,'Cill','Head and sill')
 if level:
  q.frame(0,.052,z,w+.159,v+.152,.103,.073,'Portland','Raised architrave',.002)
  q.box(0,.061,z-v*.5-.052,w+.198,.271,.055,'Cill','Sub-sill',.005)
  q.box(0,.119,z-v*.5-.084,w+.136,.049,.012,'Crease','Drip groove')
  for s in (-1,1):
   if (i+int(z*7)+s)%3:drip(q,s*.931,.023,z-v*.5-.095,.089+(i%6)*.027,.032,'Grey')
  return
 q.box(0,.016,z-v*.5-.03,w+.028,.227,.039,'Stain','Low sill')
 q.use('Low light',0,0,.116)
def skin():
 group('02 Gower Street / twenty-one bays')
 lampskin()
 width=PORCH_W
 for i in range(N):
  x=axis(i);a=girth(i)-x;b=(girth(i+1) if i<20 else LENGTH)-x
  q=FACADE.at(x-LENGTH/2)
  q.box((a+b)/2,-.464,9.069,b-a,.14,18.27,'Stain','Inner leaf')
  # Higher storeys never project beyond the street face. A single porch
  # breaks the ground course underneath the three full bays above.
  z=5.469
  for j in range(3):
   mid=FIRST+PITCH_Z*j
   for lo,hi in [(a,-1.008),(1.008,b)]:
    q.fill(lo,hi,-.382,.021,z,mid+PITCH_Z/2,'Portland','Ashlar pier')
   for lo,hi in ((z,mid-1.031),(mid+1.031,mid+PITCH_Z/2)):
    q.fill(-1.008,1.008,-.382,.021,lo,hi,'Portland','Ashlar spandrel')
   arrange(i,mid,1)
   z=mid+PITCH_Z/2
  if i%2==0 and i:
   q.box(a,.025,11.619,.021,.014,13.424,'Grey','Movement joint')
   q.box(a+.003,.032,11.621,.006,.01,13.43,'Cill','Joint sealant')
  q.fill(a,b,-.377,.02,z-.001,18.248,'Portland','Parapet')
  q.fill(a,b,-.411,.094,18.248,18.313,'Lime','Coping',.004)
  q.fill(a,b,-.39,.064,18.271,18.323,'Grey','Lead edge')
  # Recessed band set back behind the parapet.
  q.fill(a,b,-1.343,-1.236,18.24,20.315,'Twilight','Penthouse glazing')
  for j in range(4):
   u=a+(j+.5)*(b-a)*.25
   q.box(u,-1.219,19.226,.037,.067,1.947,'Aluminium','Penthouse lights')
  q.box((a+b)*.5,-1.197,18.832,b-a,.076,.041,'Aluminium','Transom')
  q.box(a+.258,-.618,19.249,.524,1.291,2.018,'Lime','Column')
  q.fill(a,b,-1.612,.353,20.231,20.396,'Portland','Attic canopy')
  q.fill(a,b,.318,.398,20.259,20.406,'Verdigris','Patinated edge',.003)
  for s in (-1,1):q.box(s*(b-a)*.246,-.231,20.957,.026,.047,1.139,'Steel','Edge restraint')
  for z in (20.773,21.446):q.box((a+b)*.5,-.231,z,b-a,.035,.034,'Steel','Roof guard')
  if i==14:continue
  l=a if i!=15 else width/2+OFFSET-x
  r=b if i!=13 else -width/2+OFFSET-x
  if i not in (13,15):arrange(i,LOW_CENTRE,0)
  for j in range(12):
   z=.046+j*.428
   cap=min(z+.409,5.164)
   if i in (13,15) or j in (0,3,4,5,6):spans=((l,r),)
   else:spans=((l,-.994),(.994,r))
   for u,v in spans:
    if v-u<.005:continue
    m=RNG.choice(('Ashlar','Lime','Portland','Warm','Portland','Ashlar','Portland','Lime'))
    q.fill(u+.003,v-.003,-.338,.047,z,cap,m,'Rusticated ashlar',.0036)
    q.fill(u,v,-.377,.011,z-.029,z+.032,'Stain','Rustication joint')
    if j in (4,7,10) and v-u>.7:
     q.box((u+v)*.5,.047,z+.187,.006,.004,.357,'Grey','Stone joint')
  q.fill(l,r,-.342,.078,5.161,5.478,'Portland','Belt')
  for h,d,t,m in [(4.716,.136,.091,'Stain'),(4.777,.169,.06,'Lime'),(4.864,.195,.131,'Portland'),(4.948,.207,.043,'Cill'),(4.987,.158,.042,'Grey')]:
   q.box((l+r)*.5,d*.5,h+.412,r-l,d,t,m,'Belt course',.004)
  if i in (10,11,12,16,17,18):
   q.box(l+.19,.114,2.034,.506,.165,.637,'Lime','Replacement facing',.006)
  for j in range(2):
   x0=RNG.uniform(l+.065,r-.063)
   drip(q,x0,.046,5.09,RNG.uniform(.087,.38),RNG.uniform(.019,.094),'Grey')
 # Narrow stone plinth shields the lightwell on either side of the entrance.
 group('02 Gower Street / basement lights')
 for a,b in ((-OFFSET+.091,-width*.5), (width*.5,LENGTH-OFFSET-.004)):
  f=PORTAL.at((a+b)*.5);w=b-a;n=round(w/1.177)
  f.box(0,.454,.052,w,.697,.084,'Black','Channel')
  f.box(0,.814,.17,w,.326,.336,'Graphite','Dark plinth')
  f.box(0,.81,.615,w,.341,.69,'Warm','Retaining wall')
  for j in range(n):
   x=((j+.5)/n-.5)*w
   f.box(x,.817,1.005,w/n-.012,.431,.108,'Lime','Coping',.004)
   f.box(x,.955,.615,w/n-.006,.055,.677,'Ashlar'if j%3 else'Warm','Honed face')
   for k in range(1+j%4):
    drip(f,x+(RNG.random()-.5)*.864,.983,.865,RNG.uniform(.063,.378),RNG.uniform(.023,.174),RNG.choice(('Cill','Stain','Grey')))
 # Dated plaque centre snapped to the nearest pier to the HMdb observation.
 blue(FACADE.at(girth(8)-LENGTH*.5))
def blue(f):
 z=3.686
 f.dot(0,.101,z,.289,.083,'Graphite','Roundel bed',40)
 f.dot(0,.119,z,.28,.027,'BluePlaque','Glazed ceramic plaque',48)
 for i in range(32):
  a=tau*i/32;b=tau*(i+1)/32
  f.tube((.265*cos(a),.12,z+.265*sin(a)),(.265*cos(b),.12,z+.265*sin(b)),.0038,'IvoryInk','Ceramic rim',5)
 for t,y,h in [('CHARLES',.137,.052),('DARWIN',.075,.067),('1809 - 1882',.02,.036),('Naturalist',-.023,.037),('lived in a house',-.063,.034),('on this site',-.101,.033),('1838 - 1842',-.151,.036)]:
  f.label(t,0,.121,z+y,h,'IvoryInk','Plaque lettering',width=.37,roman=True,depth=.0007)

def crest(f,x):
 # At Gower Street the old bronze mark is a small dome and a name tablet.
 # Keep the stepped architrave, curved hood, lantern and close-set bronze
 # lettering, including the narrow shadow gap under the bottom moulding.
 q=f.at(x);z=3.463
 q.box(0,1.278,z,.443,.058,.289,'Aged','Applied bronze panel',.003)
 q.frame(0,1.308,z,.441,.264,.021,.013,'Brass','Rim')
 q.label('UCL',0,1.312,z-.024,.196,'BrassLight','Raised letters',.019,.017,.376,True)
 for t,w,h,c in ((-.162,.464,.022,'Aged'),(-.142,.474,.019,'Brass'),(-.123,.449,.014,'Aged'),(.142,.46,.024,'Aged'),(.158,.477,.015,'Brass')):
  q.box(0,1.298,z+t,w,.078,h,c,'Bronze moulding',.002)
 q.shape([(-.233,z+.172),(.233,z+.172),(0,z+.236)],1.259,1.321,'Aged','Crown')
 q.shape([(-.173,z+.175),(.173,z+.175),(0,z+.219)],1.322,1.329,'Brass','Crown facing')
 post(*q.p(0,1.277,z+.235),.123,.048,'Brass','Circular drum',20,.116)
 # Ribbed, tapered cupola, shallow enough to engage in the ashlar.
 heights=[(.253,.121),(.279,.114),(.318,.089),(.361,.046),(.383,.023)]
 for (a,r),(b,t) in zip(heights,heights[1:]):
  post(*q.p(0,1.277,z+.5*(a+b)),r,b-a,'Bronze','Cupola',20,t)
  for j in range(7):
   k=j*pi/6
   q.tube((r*cos(k),1.277+r*sin(k),z+a),(t*cos(k),1.277+t*sin(k),z+b),.003,'BrassLight','Rib',5)
 post(*q.p(0,1.277,z+.402),.019,.048,'Brass','Lantern',10)
 dome(q.p(0,1.277,z+.434),.017,'BrassLight','Finial',8,4)
 for t,Z1 in [('DARWIN',3.072),('BUILDING',2.903)]:
  q.label(t,0,1.251,Z1,.163,'Aged','Bronze capitals',.073,.022,.841,True)
def exhibit(f,s):
 x=s*2.303
 f.box(x,-.193,1.64,.594,.062,2.793,'Porcelain' if s==1 else 'Dormant','Alcove')
 f.box(x,-.061,.174,.591,.586,.321,'Aged','Case foot')
 for z in (.359,2.972,3.13):f.box(x,.046,z,.627,.551,.048,'DarkWood','Case frame')
 for u in (x-.303,x+.303):f.box(u,.031,1.712,.021,.512,2.67,'Mahogany','Return')
 f.box(x,.282,1.679,.608,.018,2.58,'Clear','Exhibition glazing')
 f.frame(x,.285,1.677,.624,2.669,.035,.037,'Bronze','Glazing frame',.003)
 f.box(x,.093,2.938,.417,.159,.014,'Opal','Cabinet light')
 f.box(x,-.031,4.001,.699,.031,1.742,'Twilight','High light')
 f.frame(x,.046,4.015,.741,1.796,.105,.051,'DarkWood','Transom')
 for side in (-1,1):
  f.box(x+side*.343,.068,1.669,.065,.469,2.971,'DarkWood','Display fin')
 f.box(x,.026,.978,.533,.391,1.172,'Linen','Exhibit plinth')
 for j in range(7):
  f.box(x,.224,1.227-j*.05,.339+.041*(j%3),.006,.008,'Mouse','Interpretive text')
 f.box(x,.036,1.596,.562,.416,.052,'Porcelain','Stone cap',.003)
 # Non-portrait architectural maquette of a cast. The likeness, label and
 # other reproductions in the old vestibule are intentionally not copied.
 if s==1:
  post(*f.p(x,.031,1.67),.125,.101,'Ivory','Cast base',20,.108)
  post(*f.p(x,.031,1.761),.108,.098,'Linen','Turned plinth',18,.08)
  rings=[(1.798,.101,.089,0),(1.87,.183,.081,0),(1.974,.248,.094,0),(2.063,.225,.086,0),
         (2.117,.084,.076,0),(2.164,.087,.082,.009),(2.216,.104,.105,.005),
         (2.302,.096,.101,-.001),(2.357,.088,.094,-.018),(2.409,.041,.052,-.018)]
  n=12
  pts=[f.p(x+w*cos(j*tau/n),.047+shift+h*sin(j*tau/n),z)for z,w,h,shift in rings for j in range(n)]
  faces=[]
  for k in range(len(rings)-1):
   for j in range(n):
    a=k*n+j;b=k*n+(j+1)%n
    faces.append((a,a+n,b+n,b))
  faces+=[tuple(range(n)),tuple(range(len(pts)-1,len(pts)-n-1,-1))]
  shell('Cast study',pts,faces,'Plaster')
  for j in (-1,1):
   f.shape([(x+j*.184,1.996),(x+j*.083,2.102),(x+j*.034,1.851)],.116,.14,'Cloud','Sculpted fold')
 else:
  f.box(x,.039,2.242,.445,.042,.951,'Walnut','Historical case')
  flyer(f,x,.065,2.269,.415,.731,'Brown','Cream')
def folio(f,i):
 # Two small printed panels. Keep these graphic studies anonymous and avoid
 # introducing photographic textures or invented historical labels.
 paper='Cream' if i==1 else 'Arctic'
 ink='Brown' if i==1 else 'Indigo'
 f.box(0,.259,1.997,.476,.014,.672,paper,'Exhibition sheet')
 f.box(0,.271,2.042,.419,.011,.501,ink,'Tonal print')
 # Fine engraved linework on the display, a seed head and fern-like frond.
 f.frame(0,.28,2.037,.416,.486,.002,.004,paper,'Print keyline')
 f.tube((-.061,.28,1.824),(.043,.28,2.158),.003,paper,'Stem',5)
 if i==1:
  for k in range(15):
   a=k*tau/15
   x=.044+.091*cos(a);z=2.153+.094*sin(a)
   f.tube((.043,.281,2.158),(x,.281,z),.0014,paper,'Ray',4)
   f.dot(x,.283,z,.006,.003,paper,'Pollen',6)
  for s in (-1,1):
   f.shape([(-.031,1.918),(.074*s-.023,1.925),(.13*s,2.007),(.042*s,1.984)],.281,.283,paper,'Leaf')
 else:
  for j in range(10):
   x=-.047+.01*j;z=1.864+.033*j
   for s in (-1,1):
    t=(1-.075*j)*s
    f.shape([(x,z),(x+t*.121,z+.062),(x+t*.054,z+.043),(x,z+.013)],.281,.283,paper,'Leaf')
 for j in range(4):
  f.box(-.026+.019*(j%2),.272,1.757-.02*j,.322-.14*(j==3),.005,.006,ink,'Caption')
def old_door():
 group('02 Gower Street / deep porch and doors')
 f=PORTAL
 # Closed, four-leaf timber screen with the brass pushing plates. It is the
 # external historic doorway, quite separate from the entrance on Darwin Walk.
 for s in (-1,1):
  x=s*PIER_X
  f.box(x,.268,2.443,PIER_W-.012,1.923,5.009,'Stain','Bonding core')
  for k in range(11):
   z=k*.4545-.056
   d=1.245+(k%4)*.002
   m=RNG.choice(('Ashlar','Ashlar','Lime','Warm','Portland'))
   # Through course with a single outer arris on both faces of the pier.
   f.box(x,(d-.128)/2,z+.22,PIER_W,d+.128,.431,m,'Worked stone',.006)
   for j in range(2 if k<10 else 9):
    drip(f,x+RNG.uniform(-.781,.781),d+.0002,z+.418,RNG.uniform(.071,.361),RNG.uniform(.016,.094),'Stain'if k<10 else'Cill')
   # Repeat elongated rain streaks across bed joints below the drip line.
   if k in (1,2,3,8,9,10):
    for u0 in (-.747,-.533,-.161,.509,.778):
     x1=x+u0+.019*sin(k+x*1.9+23*u0)
     h=.337 if k in (2,3,9,10) else .083+.23*(.5+.5*sin(4*x+9*u0))
     drip(f,x1,d+.0002,z+.431,h,.059+.032*cos(4*u0+k+x),'Grey')
     drip(f,x1-.039,d+.0019,z+.434,h*.894,.021,'Cill')
   f.box(x,d-.01,z+.008,PIER_W-.014,.019,.013,'Grey','Weathered lower arris')
  crest(f,x)
  f.box(s*1.763,.162,2.517,.358,.388,4.808,'Portland','Inner jamb')
  for h in range(7):f.box(s*1.763,.361,.492+h*.686,.353,.012,.007,'Grey','Jamb joint')
  f.box(s*2.679,.427,2.461,.079,1.582,4.922,'Portland','Inner return')
  exhibit(f,s)
 f.box(0,.389,5.207,8.932,1.746,.592,'Ashlar','Projecting beam',.008)
 for x in range(8):
  for j in range(2):
   u=(x-3.5)*.662;d=.246+j*.602
   f.box(u,d,4.895,.633,.579,.064,'Cill','Coffered lintel')
   f.box(u,d,4.863,.551,.48,.017,'Lime','Coffer')
   if j and x in (1,3,5,7):tie(f.p(u,d,4.847),f.p(u,d,4.868),.051,'Graphite','Ceiling spot',19)
 f.box(0,.649,5.522,9.084,1.551,.162,'Lime','Drip course',.005)
 f.box(0,.637,5.637,9.13,1.568,.08,'Cill','Coping',.003)
 f.box(0,1.369,5.581,9.158,.123,.052,'Stain','Coping lip',.003)
 f.box(0,1.25,4.989,8.949,.126,.085,'Grey','Lintel return')
 for j in range(64):
  drip(f,RNG.uniform(-4.391,4.371),1.262,5.433,RNG.uniform(.034,.369),RNG.uniform(.016,.078),RNG.choice(('Cill','Grey','Stain')))
 f.box(0,.442,.021,5.419,1.674,.162,'Grey','Inset threshold')
 f.box(0,.406,.111,5.383,1.686,.027,'Cill','Porch floor')
 for k in (-1,0,1):f.box(k*1.306,.424,.127,.008,1.654,.004,'Crease','Sill joint')
 f.box(0,1.295,.069,5.428,.146,.084,'Portland','Honed step',.004)
 f.box(0,.266,2.873,3.161,.147,.429,'DarkWood','Door header',.005)
 f.label('UNIVERSITY COLLEGE LONDON',0,.344,2.935,.166,'Cream','Raised metal title',.117,.011,2.939,True)
 f.label('BIOLOGICAL SCIENCES',0,.345,2.749,.174,'Cream','Raised metal title',.119,.011,2.738,True)
 f.box(0,.21,3.987,3.163,.062,1.804,'Dormant','High light')
 f.frame(0,.272,3.995,3.183,1.836,.122,.068,'DarkWood','High light frame')
 for i in (-1,1):
  f.box(i*.762,.18,3.99,1.45,.231,1.736,'BlackGlass','Inset')
  f.box(i*.762,.306,3.989,1.478,.014,1.726,'Tint','High light glazing')
 f.box(0,.319,3.336,.715,.028,.196,'Yellow','Inset notice',.0026)
 for j in (0,1):f.box(.129,.337,3.309+.044*j,.354,.014,.016,'Dark','Notice detail')
 f.box(-.133,.337,3.321,.014,.014,.162,'Dark','Notice rule')
 for i in (-1,0,1):f.box(-.239+i*.053,.34,3.33,.033,.011,.092,'Black','Notice detail')
 for i in range(4):
  x=(i-1.5)*.791
  q=f.at(x)
  q.box(0,-.263,1.38,.787,.088,2.529,'BlackGlass','Closed lobby')
  q.frame(0,.204,1.389,.786,2.529,.144,.076,'DarkWood','Glazed leaf',.006)
  q.box(0,.17,1.393,.648,.033,2.395,'Smoke' if i==2 else'Dormant','Door light')
  q.box(0,.209,1.391,.631,.013,2.392,'Clear','Door glazing')
  q.box(0,.29,1.324,.763,.072,.308,'Brass','Push plate',.008)
  q.box((.142 if i%2==0 else -.142),.328,1.324,.466,.015,.299,'Aged','Brass patina',.007)
  q.box(0,.295,.245,.761,.066,.226,'Aged','Kick plate')
  q.box(0,.303,.136,.768,.084,.026,'Brass','Threshold')
  if i in (1,2):
   q.box(0,.278,.906,.449,.013,.332,'Paper','Notice')
   q.label('ENTRANCE VIA',0,.286,1.013,.036,'Dark','Direction',tracking=.049,depth=0,roman=True)
   q.label('MALET',0,.286,.969,.044,'Dark','Direction',tracking=.049,depth=0,roman=True)
   q.label('PLACE',0,.286,.922,.044,'Dark','Direction',tracking=.049,depth=0,roman=True)
   arrow(q,0,.29,.822,.239,'BlackInk',1)
   for d in (.198,.256):q.dot(.281*(3-2*i),d,1.568,.022,.035,'BrassLight','Turn stop',12)
   q.box(.246*(3-2*i),.318,1.522,.089,.038,.172,'BrassLight','Latch plate',.004)
  if i in (1,2):folio(q,i)
  elif i==0:flyer(q,0,.266,1.979,.442,.686,'Cyan','Paper')
  else:flyer(q,0,.276,1.692,.244,.396,'BluePlaque')
  for k in range(5):
   q.box(.0,.192,.398+.081*k,.528,.013,.028,('Bronze','GreyTin','GreyTin','Aged','Bronze')[k],'Lobby grille')
  for s in (-1,1):q.box(.121*s,.192,.62,.009,.015,.727,'Plane','Grille stile')
  for s in (-1,1):q.box(s*.297,.275,2.517,.034,.049,.126,'Aged','Hinge')
 # Tinted steel frame and brass underside on the return, as in the porch photo.
 for side in (-1,1):
  f.box(side*2.636,.994,2.482,.036,.047,4.769,'Verdigris','Opening trim')
 f.box(0,.994,4.843,5.282,.047,.037,'Verdigris','Trim')
 # The location and two-line inscription follow the historic access plaque.
 # This plaque is part of the facade and not functional wayfinding.
 q=f.at(PIER_X)
 panel(q,0,1.274,1.096,.904,.229,'Plane','Information','Aged')
 q.label('Wheelchair access via rear door',.039,1.303,1.121,.039,'Paper','Porch plaque',width=.713,depth=0)
 q.label('Press button for assistance',.039,1.303,1.066,.037,'Paper','Porch plaque',width=.676,depth=0)
 q.dot(-.374,1.305,1.151,.011,.009,'Paper','Pictogram',9)
 for j in range(10):
  a=j*pi/8+1.1;b=a+pi/8
  q.tube((-.372+.032*cos(a),1.303,1.079+.032*sin(a)),(-.372+.032*cos(b),1.303,1.079+.032*sin(b)),.003,'Paper','Pictogram',5)
 q.tube((-.373,1.304,1.134),(-.364,1.304,1.082),.004,'Paper','Pictogram',5)
 q.tube((-.366,1.304,1.082),(-.329,1.304,1.082),.004,'Paper','Pictogram',5)
 q.tube((-.329,1.304,1.082),(-.316,1.304,1.054),.004,'Paper','Pictogram',5)
def build():
 envelope()
 skin()
 old_door()

