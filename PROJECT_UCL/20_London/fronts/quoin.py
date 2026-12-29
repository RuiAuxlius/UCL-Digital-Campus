"""Nos 16–25, Gordon Square. Cubitt's west-side row including the two back courts.
Coordinates in metres in the UCL Bloomsbury frame. Local y increases into the
houses, d out towards Gordon Square. The shed roofs are *not* five storeys up.
Source and limitations in Gordon.md, Gordon reference.json and Square/Trace.md.
"""
from form import *
import quoin_iron as cast
import quoin_door as joinery
import json
from random import Random
from math import hypot
name='Gordon Square'
base='Gordon • Cubitt'
foot=[(134.575,86.449),(63.484,87.70304524)]
ang=atan2(.01764,-1.)
survey=json.loads((F/'Gordon reference.json').read_text())
numbering=survey['buildings']
REPLACE=[str(i)+('.001'if i<=20 else'')for i in range(16,26)]
REPLACE_OSM=[875290549,875290550]
span=numbering[9]['front'][1]
# The lower court ends before the separate Medawar path. The two huts
# relate to that existing path elevation, not the bottom of the areas.
EXCAVATE=(.042,78.48,-3.218,20.947)
NORTH_LIMIT=-2.478
# The light wells contract towards the north. Medians of the inner and
# outer endpoint observations from w557825725–733. Nos 20–21 share a way.
FENCES=(3.121,3.08,3.011,2.918,2.789,2.789,2.549,2.449,2.532,2.378)
LO=1.163
STR=3.316
BAL=5.253
EAVE=16.938
r=Random(265413)
colors.update(lime1='c8bda8',lime2='b6ac99',lime3='bfb39f',limewash='d0c8ba',dapple='c4b8a5',drizzle='a49d90',
  limeGreen='bbb8a6',cement='aaa292',soot='635f5b',wet='6e655c',ashblond='c6b390',porc='e5dfd2',
  plaque='191e29',enamel='9fa9af',paper='d8d3cc',cream='d9d6cb',biscuit='c9c4b4',terrace='a49a8b',
  oakblood='55321e',oaklight='8d562f',oakdeep='2c1d15',oakgrain='74452a',ebony='110f15',bootblack='1c1720',
  doorcoat='2d2530',purpleBlack='221b23',kerb='948c7e',path='a29b8e',pave2='968f84',darkpave='78746b',
  greenSlab='8a8b79',pave3='aba598',canvas='a8987f',canvas2='beb6a4',shade='787365',linen='d3ccb7',
  glClear='5b6971',glOchre='987d58',glDusk='45545a',glReeded='90958d',dg='272323',hall='51483b',lampShade='9d794d',
  hot='dfb67f',wing='907d60',eff='887459',fired='a18564',earth='6a553e',lightstock='9f8a6b',oldstock='83725e',
  lemon='d7c168',ironRed='5b4339',greenOxide='435657',burnish='8a7055',
  dressing='cbbea3',slate1='514e50',slate2='606265',slate3='726e6d',slate4='484646',
  fibre='b3afa3',aluminium='848484',fillet='777369',timber='766858',field='394344',
  oxide='803c25',felt='353435',counter='43362d',coral='7d4637',cloth='786a61',sky='63787f',pitch='343333')
def profile(no):
 q=numbering[no-16]
 a,b=q['front']
 x=[a+(i+.5)*(b-a)/3+max(-.125,min(.125,survey['bay_shift'][no-16][i]*.886))for i in range(3)]
 depth=[.007,.479,.018,.702,.224][(no-16)//2]
 return a,b,-depth,x
def wallbands(a,b,lo,hi,d,t,holes,m,n='Party wall'):
 # Create real openings. Split on every sill, head and band.
 rows=sorted({lo,hi,*[z for x,w,u,v in holes for z in (u,v)if lo<z<hi]})
 for z,Z in zip(rows,rows[1:]):
  occupied=[(x-w*.5,x+w*.5)for x,w,u,v in holes if u<(z+Z)/2<v]
  for l,L in merge(occupied,a,b):wall(l,L,d-t,d,z,Z,m,n)
def ground(a,b,d,holes,no):
 # A continuous plinth, jointed level rustication and projecting keys over
 # the first course of the balcony. Alternate lengths reach the corners.
 wallbands(a,b,-2.612,.622,d-.008,.428,holes,'porc','Cellar wall')
 wallbands(a,b,.621,BAL,d-.047,.406,holes,'drizzle','Backing')
 for i in range(12):
  z=.64+(4.313-.64)*i/10
  Z=min(.64+(4.313-.64)*(i+1)/10,BAL-.084)
  if Z<z+.01:continue
  # Split where a slit or lower sash begins within a course.
  levels=sorted({z,Z,*[h for x,w,u,v in holes for h in (u,v) if z<h<Z]})
  for u,v in zip(levels,levels[1:]):
   for l,x in merge([(k-w*.5,k+w*.5)for k,w,p,q in holes if p<(u+v)*.5<q],a,b):
    if x-l<.009:continue
    n=max(1,round((x-l)/.946))
    if x-l>.513 and (i%2) and x-l<1.3:n=2
    for j in range(n):
     y=l+(x-l)*j/n;t=l+(x-l)*(j+1)/n
     m=r.choice(['lime1','lime3','dapple','lime3','lime2','lime1'])if i>0 else 'lime2'
     wall(y+.006,t-.006,d-.139,d+.019+r.random()*.008,u+(.011 if u==z else 0),v-(.011 if v==Z else 0),m,'Channelled course',.0042)
 for h,t,s,m in ((.539,.067,.027,'limewash'),(.608,.034,.071,'lime1')):
  for k,j in merge([(x-w*.5,x+w*.5)for x,w,u,v in holes if u<h<v],a,b):
   wall(k,j,d-.102,d+s,h,h+t,m,'Skirting')
def hood(x,d,w,z,storey,project):
 width=w+.463
 if storey>2:return
 p=x-width/2;q=x+width/2
 y=z+.187
 run(p+.118,q-.118,y,[(.067,d+.118,'lime2'),(.044,d+.179,'lime1'),(.081,d+.168,'cement')],'Architrave',d-.084)
 run(p+.08,q-.08,y+.183,[(.036,d+.208,'dapple'),(.031,d+.245,'lime3'),(.063,d+.297,'lime1')],'Top lift',d-.023)
 run(p,q,y+.312,[(.046,d+.34,'drip'),(.054,d+.366,'soot')],'Hood • weathering',d-.037)
 if project and storey==1:
  # Open triangular profile, raking weatherings and deeply set tympanum.
  bot=z+.585;top=bot+.346
  extrude([(p+.035,bot-.017),(x,top),(q-.035,bot-.017)],d-.042,d+.12,'drizzle','Pediment')
  extrude([(p+.159,bot-.006),(x,top-.062),(q-.159,bot-.006)],d+.112,d+.132,'soot','Sunken tympanum')
  for k in(-1,1):
   outer=x+k*.478*width
   for y0,v,t,h,m in ((.131,.091,.089,.0,'lime1'),(.214,.122,.071,.019,'lime2'),(.291,.128,.051,.082,'lime3'),(.347,.041,.046,.117,'soot')):
    joinery.slope((outer,d,bot+h),(x,d,top+h),t,v,y0,m)
  wall(p+.051,q-.051,d+.103,d+.334,bot-.01,bot+.027,'lime2','Bed moulding')
 elif storey==1:
  wall(p+.032,q-.032,d+.039,d+.363,z+.598,z+.62,'drip','Capping')
def stonecase(x,d,a,b,w,k,pro):
 if k<1:
  t=.305 if k==0 else .141
  wall(x-w*.5-.067,x+w*.5+.067,d-.215,d+t,a-.126,a,'porc','Sill',.005)
  if not k:wall(x-w*.5-.066,x+w*.5+.066,d+.197,d+t,a-.03,a+.012,'limewash','Nosing',.003)
  return
 for side in(-1,1):
  u=x+side*w/2
  for v,t,h,m in ((.021,.139,.042,'lime3'),(.071,.105,.082,'dapple'),(.126,.109,.109,'lime1'),(.159,.054,.077,'lime3')):
   box(u+side*v,d+h*.5-.029,(a+b+.096)/2,t,h+.068,b+.124-a,m,'Shouldered architrave',.0032 if v==.159 else 0)
  for z in (b-.114,b-.028):
   box(u+side*.139,d+.051,z,.098,.086,.028,'cement','Jamb return',.002)
 for dz,h,w2,ext,m in ((.0,.071,.168,.147,'lime2'),(.064,.073,.277,.087,'dapple'),(.133,.054,.394,.136,'lime1')):
  box(x,d+ext*.5-.032,b+dz+h*.5,w+w2,ext+.066,h,m,'Stepped head')
 if k==2:
  run(x-w/2-.177,x+w/2+.177,a-.194,[(.048,d+.186,'drizzle'),(.033,d+.212,'lime1'),(.057,d+.248,'lime2'),(.066,d+.263,'drip')],'Stone sill',d-.089)
  for side in (-1,1):
   u=x+side*(w/2+.036)
   run(u-.067,u+.067,a-.345,[(.024,d+.151,'cement'),(.095,d+.134,'lime3'),(.054,d+.167,'lime1')],'Cill block',d-.059)
 hood(x,d,w,b,k,pro)
def bars(x,d,a,b,w):
 for l in range(7):pier(x+(l-3)*(w-.04)/7,d+.031,a+.026,b-.016,.012,'porc',n='Lower ground • grille',N=6)
 for j in range(4):box(x,d+.041,a+(j+.523)*(b-a)/4,w+.089,.023,.022,'porc','Grille')
def interior(x,d,a,b,w,floor,seed,glow=False):
 # Interior returns and objects within 1.3 m of the plane of the pane.
 # A shallow lighting pocket, not a navigable room.
 rnd=Random(seed)
 wall(x-w/2-.194,x+w/2+.194,d-1.243,d-1.191,a-.255,b+.189,'lampShade' if glow else rnd.choice(['dark','hall','dg','counter']),'Recess • lining')
 for s in (-1,1):
  box(x+s*(w/2+.175),d-.824,(a+b)/2,.093,.832,b-a+.437,'hall'if not glow else'canvas','Recess • cheeks')
 for y in (a-.155,b+.064):box(x,d-.83,y,w+.356,.829,.119,'hall'if not glow else 'limewash','Recess • soffit')
 if floor<0:return
 choice=rnd.random()
 if glow:
  box(x,d-1.022,b-.412,.661,.101,.022,'lamp','Fluorescent fitting')
  for k in range(3):box(x+.343*(k-1),d-1.137,b-.71,.038,.057,1.091,'timber','Filing cabinet')
 if (floor==0 and seed//100==22)or choice<.145:
  for j in range(11):
   t=x+w*(j-5)*.098
   box(t,d-.32-rnd.uniform(.003,.032),(b+a)/2,w*.119,.028,b-a,rnd.choice(['linen','canvas2','canvas2']),'Pleated curtain')
   box(t+.032,d-.302,(a+b)/2,.019,.018,b-a,'linen','Curtain • fold')
 elif choice<.42 and floor>0:
  roll=(b-a)*rnd.uniform(.135,.571)
  box(x,d-.317,b-roll*.5,w-.042,.023,roll,rnd.choice(['linen','canvas','shade']),'Blind')
  line((x-w/2,d-.31,b-roll),(x+w/2,d-.31,b-roll),.015,'drizzle','Blind • weight',8)
 elif choice<.514 and floor>1:
  for i in range(rnd.randint(9,33)):g.box('Tilted louvre',loc(x,d-.358,b-.058-.038*i),(w-.018,.061,.0056),'canvas2',rot=(.443,0,0))
 if floor<2:
  # Blackboard backs, pale pages, a few objects on the window boards.
  box(x,d-.723,a+.004,w+.037,.772,.048,'timber','Inside sill')
  if choice>.541:
   for h in range(6):
    size=rnd.uniform(.143,.253)
    box(x-w*.357+.047*h,d-.551,a+.019+size/2,.046,.157,size,rnd.choice(['coral','counter','canvas2','paper','greenOxide','shade']),'Book spine')
   if seed%3==0:
    lat=cast.lathe
    lat(x+w*.263,d-.467,a+.021,[(0,.054),(.101,.078),(.114,.082),(.127,.081)],'oxide','Planter',11)
    for j in range(5):cast.frond(x+w*.263,d-.463,a+.108,(j-2)*.052,.179-.024*abs(j-2),.024,'greenOxide','Foliage')
def fenestrate(x,d,a,b,w,k,seed,pro,stock=False):
 glow=seed//100 in (19,22,23)and k==0
 interior(x,d,a,b,w,k,seed,glow)
 y=d-.145 if k>=0 else d-.128
 A=a+.047;B=b-.047;ww=w-.095
 box(x,y-.073,(a+b)/2,w-.017,.0129,b-a-.026,'glOchre'if glow else ('glClear' if seed%4 else 'glDusk'),'Cylinder glass')
 aperture(x,a,b,w,y-.011,.054,'cream','Box frame',.09)
 if k==1:
  mid=b-.744
  for side in (-1,1):
   u=x+side*ww*.25
   for lo,hi in ((A,mid),(mid,B)):
    aperture(u,lo,hi,ww*.5,y+.024,.052,'porc','French casement',.067)
   # Narrow glazing bars, hinged double lights and a pair of stop catches.
   for j in (1,2):box(u,y+.018,A+j*(mid-A)/3,ww*.5-.081,.031,.018,'biscuit','Lead')
   for t in(.32,1.49,2.124):
    pier(x+side*(ww*.5-.008),y+.07,a+t,a+t+.112,.009,'bronze',n='Butt hinge',N=7)
  box(x,y+.028,mid,w-.082,.101,.053,'cream','Transom')
  box(x,y+.058,A+1.135,.026,.022,.157,'bronze','Hasp')
  line((x,y+.081,A+1.137),(x+.083,y+.077,A+1.151),.008,'gilt','Latch',7)
 else:
  mid=(a+b)*.5
  n=2 if k<1 and not stock else 3
  if k<0:n=3
  for half,(lo,hi)in enumerate(((A,mid),(mid,B))):
   front=y+.019-half*.036
   aperture(x,lo,hi,ww,front,.036,'porc','Double hung sash',.054)
   for j in range(1,n):box(x+ww*(j/n-.5),front,(lo+hi)/2,.02,.036,hi-lo-.068,'porc','Astragal')
   box(x,front,(lo+hi)/2,ww-.064,.028,.017,'cream','Glazing bar')
  box(x,y+.022,mid,w-.052,.124,.057,'porc','Meeting rail')
  for j in (-1,1):
   u=x+j*ww*.301
   box(u,y+.04,A+.046,.091,.037,.019,'bronze','Sash lift')
  if k<0:bars(x,d,a,b,w)
 if not stock:stonecase(x,d,a,b,w,k,pro)

def brackets():
 with g.prototype('GS • modillion'):
  box(0,.052,-.023,.178,.168,.274,'lime2','Abacus seat')
  for s0 in (-.053,.053):
   def pp(i):return s0,.096+.283*(i/13)**1.6,-.183+.297*(1.-(1.-i/13)**2.66)
   for i in range(13):
    t=pp(i);u=pp(i+1)
    line(t,u,.0215,'lime1','Cornice scroll',7)
    box(s0,t[1],.069+.5*t[2],.081,u[1]-t[1]+.023,.147-t[2],'drizzle','Modillion')
  line((-.119,.336,.064),(.119,.336,.064),.065,'lime1','Roll',12)
  for k in (-1,1):
   line((.108*k,.342,.067),(.13*k,.342,.067),.041,'lime3','Bull’s-eye',11)
  box(0,.229,.156,.247,.441,.068,'lime1','Abacus')
  box(0,.091,-.219,.127,.242,.048,'lime3','Foot')
  box(0,.064,-.264,.102,.202,.041,'cement','Foot')
 with g.prototype('GS • yellow stock'):
  box(0,0,0,.695,1.503,1.978,'oldstock','Party stack')
  for j in range(24):
   for i in range(3):
    box(-.345+.1155+.23*i, .742,-.954+.08*j,.22,.042,.071,r.choice(['wing','lightstock','oldstock','eff']),'Fire cheek')
  box(0,0,.792,.751,1.579,.061,'earth','String')
  box(0,0,.902,.789,1.594,.092,'wing','String')
  box(0,0,1.014,.841,1.647,.142,'cement','Mortar flaunching')
  for i in range(4):
   d=(i-1.5)*.383
   cast.lathe(0,d,1.038,[(0,.128),(.087,.141),(.112,.134),(.145,.125),(.475,.104),(.518,.126),(.556,.121)],'clay','Fired pot',11)
   line((0,d,1.592),(0,d,1.604),.096,'soot','Flue',11)
def entablature(a,b,d,num):
 w=b-a
 section=[(.047,d+.113,'dapple'),(.058,d+.159,'lime2'),(.041,d+.12,'drip'),(.14,d+.083,'drizzle'),(.052,d+.156,'lime2'),(.062,d+.151,'lime3'),(.193,d+.32,'lime2'),(.077,d+.441,'dapple'),(.051,d+.473,'lime1'),(.096,d+.527,'soot')]
 end=run(a,b,EAVE-sum(t[0]for t in section),section,'Cornice',d-.174)
 n=round(w/.563)
 for j in range(n):
  x=a+w*(j+.5)/n
  g.instance('GS • modillion',loc(x,d,EAVE-.442))
  # Squared brackets descend past the narrow fascia.
  box(x,d+.098,EAVE-.807,.126,.143,.21,'lime3','Pendant',.004)
  box(x,d+.116,EAVE-.859,.156,.173,.069,'dapple','Pendant collar')
 run(a,b,13.251,[(.046,d+.074,'drizzle'),(.279,d+.088,'lime1'),(.071,d+.095,'dapple'),(.016,d+.126,'soot')],'Third-floor sill • band',d-.039)
 # Quoins occur on the outermost bay of each *pair*, not each party line.
 if num in(16,17,20,21,24,25):
  side=1 if num%2==0 else -1;x=a if side>0 else b
  if num==16:return
  for i in range(29):
   w=.549 if not i%2 else .311
   h=(EAVE-BAL-.697)/29
   y=d+.164-(.008 if i%3==2 else 0)
   z=BAL+.011+h*i
   box(x+side*(w/2-.037),y-.079,z+.493*h,w,.176,h-.03,'lime1'if i%4 else'lime3','Quoin • long and short',.008)
   box(x+side*.017,d-.162,z+.493*h,.114,.632,h-.029,'dapple','Quoin • return',.0033)
def wastepipe(x,d,high=True):
 pier(x,d,-2.12,4.931,.055,'iron',n='Soil pipe',N=10)
 line((x,d,-2.12),(x,d-.336,-2.263),.057,'iron','Bend',9)
 line((x,d,4.722),(x,d-.112,4.92),.061,'iron','Offset',9)
 if high:
  pier(x,d,5.143,EAVE-.49,.052,'iron',n='Down pipe',N=10)
  cast.lathe(x,d,EAVE-.574,[(0,.069),(.081,.072),(.216,.134),(.266,.147),(.284,.166)],'iron','Hopper',10)
  box(x,d,EAVE-.249,.297,.252,.123,'graphite','Rain head')
 for z in ([-1.53,.621,2.721,4.628,6.74,9.39,11.82,14.33,15.87]if high else[-1.53,.621,2.721,4.628]):
  cast.lathe(x,d,z,[(0,.055),(.009,.074),(.027,.074),(.033,.056)],'graphite','Ferrule',9)
  box(x,d-.139,z+.022,.043,.177,.032,'iron','Clamp')
  box(x,d-.204,z+.022,.201,.03,.058,'iron','Wall cleat')
def roofplane(x,X,y,Y,z,Z,thickness,m,n='Slate course'):
 h=.5*(z+Z)
 g.box(n,((x+X)/2,(y+Y)/2,h),(X-x,hypot(Y-y,Z-z),thickness),m,rot=(atan2(Z-z,Y-y),0.,0.))
def triangle(x,X,a,b,peak,bot,top,m):
 pts=[(u,y,z)for u in(x,X)for y,z in ((a,bot),(b,bot),(peak,top))]
 g.mesh('Gabled party wall',pts,g.ends(3),m)
def roofs(no,a,b,d,back,info):
 peak=6.244
 z=info['ridge_over_street']+.018;edge=16.077
 slab=.197
 q=-d
 triangle(a,b,q,back,peak,edge-.074,z-.036,'oldstock')
 # Thirty close slate courses on each plane. Staggered mitres and square
 # returns to lead flashing; the ridge remains a three-dimensional edge.
 for side in(-1,1):
  ey=q if side==-1 else back
  depth=abs(peak-ey);n=round(depth/.254)
  for j in range(n):
   u=peak+side*(j/n)*depth;v=peak+side*((j+1)/n)*depth
   y,Y=sorted((u-.015*side,v+.017*side))
   u=z-abs(peak-y)*(z-edge)/depth
   v=z-abs(peak-Y)*(z-edge)/depth
   roofplane(a,b,y,Y,u,v,.084,r.choice(['slate1','slate2','slate3','slate2','slate2']))
   for x in (a+.085,b-.085):roofplane(x-.093,x+.093,y,Y,u+.029,v+.029,.081,'lead','Party flashing')
  for x in(a+.079,b-.079):roofplane(x-.069,x+.069,min(ey,peak),max(ey,peak),edge+.133 if side==-1 else z+.133,z+.133 if side==-1 else edge+.133,.17,'wing','Party coping')
  if no==19 and side==1:
   # Raised return to the back pitch. Particularly broad over no.19.
   x=a+.61;w=b-a-1.232
   H=18.232
   end=back-.803
   t=(peak+end)/2
   box(x+w/2,-t,(H+16.379)/2,w,end-peak,H-16.379,'lead','Rear dormer')
   box(x+w/2,-t,H+.039,w+.098,end-peak+.071,.118,'slate','Lead cheeks')
   for k in range(3):
    p=x+w*(k+.5)/3
    box(p,-end-.015,H-.547,1.106,.035,.849,'gl1','Attic window')
    aperture(p,H-.953,H-.105,1.102,-end-.061,.051,'porc','Dormer frame')
    for s in (-1,1):box(p+s*.182,-end-.064,H-.54,.027,.038,.767,'cream','Dormer • bar')
 line((a,-peak,z+.087),(b,-peak,z+.087),.104,'slate','Ridge tile',10)
 for j in range(round((b-a)/.444)):
  x=a+j*.444;line((x,-peak,z+.087),(x+.029,-peak,z+.087),.119,'lead','Cover',9)
 for x in [a+(.439 if no==16 else .137)]+([b-.439]if no==25 else []):
  g.instance('GS • yellow stock',(x,3.515,18.392+r.uniform(-.02,.11)))
  if no%3!=1:g.instance('GS • yellow stock',(x,9.381,18.093+r.uniform(-.12,.15)),scale=(.917,1.024,.94))
 # A low parapet conceals the feet of the slates and a lead gutter.
 wall(a,b,d-.164,d,15.837,16.814,'drizzle','Parapet')
 wall(a,b,d-.311,d+.312,16.811,16.879,'cement','Parapet coping')
 box(.5*(a+b),d-.673,16.367,b-a,.316,.029,'lead','Lead gutter')
def returns_and_piers(a,b,d,back,num):
 # End cheeks and party walls. Core stop isolates the relief cavities behind
 # the glazed leaves. Rear elevations share the street's true lower-ground level.
 y0=-d
 for x in (a+.091,b-.091):
  box(x,-.5*(back+y0),6.891,.182,back-y0,18.917,'wing','Party wall')
 box(.5*(a+b),-(back+y0)/2,6.86,b-a,(back-y0)-2.739,18.75,'oldstock','Unsampled interior • core')
 for z in (-2.33,.978,4.927,9.259,12.979,15.891):
  wall(a,b,-back+.343,d-.378,z-.17,z,'oldstock','Floor edge')
def drive():
 cast.pattern();joinery.prepare();brackets()
 for num in range(16,26):
  a,b,d,xx=profile(num)
  dep=(12.452,12.845,12.861,13.01,11.81,11.81,12.412,12.383,12.369,13.91)[num-16]
  group='176   /   Gordon Square   /   '+str(num)+'   /   '
  door=0 if num<=20 else 2
  lightw=min(1.299,(b-a)/5.26)
  pro=num in (16,17,20,21,24,25)
  g.group(group+'01   /   Stucco and reveals')
  holes=[];lower=[];draw=[]
  for j,x in enumerate(xx):
   n=100*num+j*10
   if j==door:lower.append((x,1.50 if num==16 else 1.514,LO-.014,4.313))
   else:
    lower+=[(x,lightw,1.903,4.313),(x,lightw-.053,-1.924,.396)]
    draw.extend([(x,d,1.903,4.313,lightw,0,n,pro),(x,d,-1.924,.396,lightw-.053,-1,n+3,pro)])
   for k,(z,Z,w)in enumerate(((5.346,8.387,lightw),(10.022,12.323,lightw-.073),(13.656,15.623,lightw-.125)),1):
    holes.append((x,w,z,Z));draw.append((x,d,z,Z,w,k,n+k,pro))
  wallbands(a,b,BAL-.26,16.155,d,.422,holes,'lime3'if num in(16,21,24)else'lime1','Gordon stucco')
  ground(a,b,d,lower,num)
  entablature(a,b,d,num)
  returns_and_piers(a,b,d,dep,num)
  g.group(group+'02   /   French doors and upper sashes')
  for u in draw:fenestrate(*u)
  g.group(group+'03   /   '+('Carved timber'if num==16 else'Transoms and door furniture'))
  joinery.entrance(num,xx[door],d,LO,4.313)
  g.group(group+'04   /   Ironwork and area')
  returnbal=cast.balcony(a,b,d,BAL,xx)
  if pro:
   if num in (17,20,21,24):
    u=a if num in (20,24)else b
    returnbal(d+.433,d+.903,u,True)
   elif num==25:returnbal(d+.014,d+.913,b-.021,True)
  fence=FENCES[num-16]
  cast.bridge(a,b,d,xx[door],LO,fence,num)
  # Transition from the varied iron line to the straight row of flags.
  wall(a,b,fence+.046,STR+.189,-.26,.028,'wet','Paving bed')
  n=round((b-a)/.879)
  for j in range(n):
   u=a+(b-a)*j/n;v=a+(b-a)*(j+1)/n
   start=fence+.109;end=STR+.137
   rows=max(1,round((end-start)/.483))
   for i in range(rows):
    p=start+(end-start)*i/rows
    wall(u+.003,v-.003,p,p+(end-start)/rows-.005,.006,.063,['pave2','pave3','path','kerb'][(num+2*i+3*j)%4],'Return flags',.0025)
  if num>16:
   y0,y1=sorted((fence,FENCES[num-17]))
   wall(a-.06,a+.06,y0-.075,y1+.026,-2.538,.078,'lime3','Party wall • street offset')
  if num in(17,19,21,23):
   wastepipe(b+(.094 if num in (17,21)else-.094),d+(.067 if num in (17,21)else .473))
  g.group(group+'05   /   Slate and terracotta')
  roofs(num,a,b,d,dep,survey['section_ODN'][num-16])
  g.group(group+'06   /   Rear range')
  yield num,a,b,d,xx,dep

def pavement():
 # Road edge runs almost parallel to the terrace in the local street frame.
 # The return and recessed area at 26 receive a separate run of flags.
 g.group('176   /   Gordon Square   /   Paving')
 width=6.115
 wall(0,span,STR-.088,width,-.205,.016,'wet','Substrate')
 for i in range(5):
  x=0.;right=span
  while x<right-.012:
   b=x+r.uniform(.881,1.208)
   if i%2 and x==0:b*=.446
   if b>right-.274:b=right
   d=STR+.141+i*.473
   wall(x+.0034,b-.0034,d,d+.468,-.061,.063+r.uniform(-.0006,.0009),r.choice(['path','pave2','kerb','pave2','pave3','greenSlab']),'York flags',.003)
   x=b
 for n in range(61):
  a=n*span/61;b=a+span/61
  wall(a+.002,b-.002,width-.316,width,-.072,.074,'kerb','Kerb • face',.006)
 for x in (9.453,46.52,65.848):
  box(x,4.128,.069,.492,.58,.019,'iron','Access cover',.004)
  box(x,4.128,.08,.448,.536,.018,'graphite','Access cover')
  for k in range(9):box(x-.187+.047*k,4.128,.091,.013,.446,.007,'iron','Tread')
 for x in (4.372,20.235,31.441,53.52):
  dx=r.uniform(-.28,.28)
  # Brass pavement studs.
  for k in range(3):pier(x+dx+k*.068,3.626,.063,.069,.014,'bronze',n='Stud',N=9)
 # End closures against the basement excavations.
 for x,t in ((.073,FENCES[0]),(span-.073,FENCES[-1])):wall(x-.072,x+.072,.0,t,-2.595,.039,'lime3','Boundary wall')
def build():
 import quoin_yard as yard
 colors.update(deepRear='25272b',darkred='503e33')
 r.seed(265413);yard.r.seed(12946);yard.prepare()
 for num,a,b,d,lights,depth in drive():
  yard.ret(num,a,b,d,lights,depth,survey)
 g.group('177   /   Medawar   /   Lower court')
 yard.yard(span)
 pavement()
 import brunswick26
 brunswick26.build(sys.modules[__name__],yard)
def cameras():
 return [
 (2180,'Along Gordon Square',(2.779,-15.668,1.652),(24.643,-.461,7.998),30.3),
 (2181,'Nos 20 and 21',(17.98,-14.796,1.675),(28.405,-.31,6.371),28.3),
 (2182,'Broken pediment at 16',(1.511,-4.069,2.209),(1.674,.197,2.687),22.96),
 (2183,'The doorcase',(1.796,-1.767,3.754),(1.337,.192,3.889),39.05),
 (2184,'Across the area',(46.692,-5.248,1.89),(48.248,.578,2.472),33.31),
 (2185,'Balcony iron',(29.077,-2.557,6.042),(30.391,-.868,5.748),43.9),
 (2186,'Quoin and entablature',(54.941,-5.612,9.631),(56.411,.101,9.417),33.6),
 (2187,'Sunken light wells',(37.579,-3.376,1.892),(37.71,-.818,-.526),25.364),
 (2188,'The upper storey',(31.703,-6.518,15.638),(28.899,.07,15.391),34.94),
 (2189,'Stock brick behind the stucco',(16.084,28.331,12.971),(24.921,14.315,4.018),26.28),
 (2190,'Rear of 21',(32.46,17.791,5.704),(37.917,24.146,3.862),29.32),
 (2191,'Hut 34 in the court',(29.169,18.997,4.644),(21.248,24.463,1.723),28.56),
 (2194,'The earlier terrace',(67.187,-16.117,1.723),(74.74,.617,6.792),29.4),
 (2195,'The street plate',(75.491,-4.783,5.689),(73.751,.409,6.213),45.18),
 (2196,'Five risers',(74.096,-4.418,1.71),(77.156,.23,1.88),28.38)]
def extra():
 return [(2192,'Orthographic elevation',(39.454,-75.,9.207),(39.454,.0,9.207),45.),
  (2193,'The five pairs',(90.647,-46.29,30.216),(37.116,5.211,6.743),31.48)]
if __name__=='__main__':
 build()
 print('Groups',len(g.DATA),'references',len(g.REFS),'polygons',sum(len(v[2]) for v in g.DATA.values()))
 assert set(k[2]for k in g.DATA)<=set(colors)
 assert min(min(v[0][1::3])for k,v in g.DATA.items()if not k[0])>-6.14
 print('Frontage',span,'deepest',min(min(v[0][2::3])for v in g.DATA.values()))

