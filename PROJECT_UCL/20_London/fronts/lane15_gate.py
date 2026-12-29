"""Torrington Place. Two open leaves and the smaller northern pavement wicket.
Photographic proportions are in lantern_fit.json. Pivot, ward and handling
details are an interpretation of the two publicly photographed elevations.
"""
from lane15_parts import *
import json
GATE=json.loads((F/'lantern_fit.json').read_text())
DIM=GATE['elevation_m']
TIE=[DIM['tie_low'],DIM['tie_high']]
HEAD=DIM['spike_foot']
APEX=DIM['spike_tip']
HALF=DIM['centres']/2
WAIST=DIM['table']
AXIS=1.746
FACE=Axis(*GATE['offset'])
# The map locates the western crossing across the street. Preserve its
# transverse coordinate even though the photographed gate line is skewed.
WEST=(-3.248-FACE.x+.115*FACE.s)/FACE.c
EAST=3.361
def align(previous,start):
 # Only the free-standing gate furniture rotates. The door instances
 # retain distinct hinge origins and both masonry facades stay in place.
 import numpy as np
 for key,(pos,idx,off,name) in g.DATA.items():
  if key in previous or key[0]is not None:continue
  v=np.frombuffer(pos,'f4').reshape(-1,3)
  v[:,:2]=v[:,:2]@[[FACE.c,FACE.s],[-FACE.s,FACE.c]]+[FACE.x,FACE.y]
 for j in range(start,len(g.REFS)):
  a,b,n,loc,rot,sz=g.REFS[j]
  assert a is None
  g.REFS[j]=(a,b,n,FACE.p(*loc),rot+FACE.a,sz)
def to_frame(x,y):
 return (x-FACE.x)*FACE.c+(y-FACE.y)*FACE.s,(y-FACE.y)*FACE.c-(x-FACE.x)*FACE.s
def tongue(x,y,z,kind=0):
 # Short collars, brass socket and die-forged arrow, with a square taper.
 turn('Gilt sleeve',x,y,z+.011,z+.113,.030,'Gilt',10,.033)
 turn('Ferrule',x,y,z+.104,z+.131,.034,'Ink',12,.038)
 loft('Pike wrought in four faces',[(.024,z+.122),(.036,z+.145),(.029,z+.174),
         (.052,z+.214),(.046,z+.247),(.032,z+.262),(.013,z+.321),(.004,APEX-.004*kind)],x,y,'Satin',5,pi/10)
def jaunt(x,y,z=3.46):
 turn('Gilt finial collar',x,y,z-.105,z-.024,.029,'Satin',12)
 turn('Gilt finial foot',x,y,z-.039,z-.018,.042,'Gilt',12)
 ball('Gilt ball',x,y,z,.052,'Gilt',14,8)
def side(f,w,bottom,stop,top,leaf=False,n=10,signed=False):
 # Cast knee and upper rail, square verticals with socketed finials.
 r=w*.5
 for dz,th,d in [(bottom,.041,.052),(.46,.024,.04),(TIE[0],.023,.032),(TIE[1],.026,.032),(top,.040,.048),(top+.189,.021,.034)]:
  f.b('Door   /   ties',0,0,dz,w,d,th,'Satin',.0024)
 if leaf:
  f.b('Clad heel',0,0,bottom+.078,w,.032,.191,'Ink',.005)
  f.b('Pressed drip',0,0,bottom+.166,w+.012,.056,.028,'Lead',.0025)
  f.b('Wear through the paint',0,-.018,bottom+.045,w-.007,.005,.012,'Ledge',.001)
 for s in (-1,1):
  f.b('Stile',r*s,0,(top+bottom)*.5+.091,.041,.045,top-bottom+.208,'Ink',.0028)
  u,v,_=f.p(r*s,0,0)
  for z in (.447,.942,1.099,top):
   f.b('Stile collar',r*s,0,z,.063,.064,.051,'Lead',.003)
   f.rod('Pin head',(r*s,-.036,z),(r*s,-.044,z),.008,'Pewter',8)
  jaunt(u,v,APEX-.084)
 for j in range(1,n+1):
  u=(j/(n+1)-.5)*w
  f.b('Square pale',u,0,(top+bottom)*.5+.021,.023,.023,top-bottom+.058,'Ink',.0017)
  f.b('Foot spacer',u,0,.461,.037,.036,.032,'Lead',.002)
  x,y,_=f.p(u,0,0);tongue(x,y,top,j%3)
  if leaf:
   f.b('Stud',u,-.024,bottom+.126,.015,.015,.015,'Gun',.003)
 if signed:
  f.b('Wicket   /   hand bar',0,0,2.132,w,.053,.050,'Satin',.003)
  for x in [-r+.055,r-.055]:
   f.rod('Ring hasp',(x,-.055,1.074),(x,-.055,1.373),.014,'Brushed')
   for z in [1.074,1.373]:f.rod('Return',(x,-.055,z),(x,0,z),.014,'Brushed')
def knees(x,y):
 for k in range(4):
  a=Axis(x,y,pi/4+k*pi/2.)
  # scrolls below the capping light
  q=[(.122,WAIST+.314),(.157,WAIST+.219),(.187,WAIST+.143),(.244,WAIST+.101),
     (.313,WAIST+.085),(.361,WAIST+.112),(.368,WAIST+.149),(.344,WAIST+.172),(.325,WAIST+.153)]
  a.pipe('Lantern   /   curled stay',[(u,0,z)for u,z in q],.018,'Satin',8)
  xx,yy,zz=a.p(.384,0,WAIST+.059)
  ball('Leaf gold',xx,yy,zz,.040,'Gilt',11,7)
def lantern(x,y):
 knees(x,y)
 # Neo-Georgian swept hood. The four hip lines carry round weather rolls.
 bottom=DIM['lantern_base'];top=DIM['eaves'];height=DIM['top']
 turn('Pendant foot',x,y,WAIST-.018,WAIST+.234,.117,'Ink',16,.089)
 loft('Bell   /   quarter-round foot',[(.092,bottom-.184),(.118,bottom-.128),(.188,bottom-.094),
      (.289,bottom-.044),(.289,bottom-.015),(.356,bottom+.009)],x,y,'Pitch',8,pi/8)
 for z,w,h,tone in [(bottom,.647,.067,'Ink'),(bottom+.039,.595,.023,'Lead'),(top-.064,.636,.051,'Pitch'),(top-.026,.697,.044,'Lead')]:
  cube('Frame   /   brass gasket',x,y,z,w,w,h,tone,.005)
 for i in range(4):
  f=Axis(x,y,pi*.5*i)
  f.b('Glazing   /   painted reveal',-.279,-.279,(top+bottom)*.5,.043,.043,top-bottom-.024,'Ink',.003)
  f.b('Glazing   /   near clear pane',0,-.271,(top+bottom)*.5,.524,.005,top-bottom-.102,'Crystal')
  f.b('Glazing   /   astragal',-.118,-.278,(top+bottom)*.5,.018,.022,top-bottom-.092,'Satin',.002)
  for j in range(5):
   f.b('Panel clips',(j-2)*.106,-.323,bottom+.013,.017,.007,.011,'Pewter')
 # White glass chimney and diffuser behind the clear panels.
 turn('Lamp holder',x,y,top-.172,top-.061,.054,'Bronze',10)
 turn('Ceramic burner',x,y,top-.224,top-.141,.067,'Cream',16)
 ball('Globe',x,y,top-.331,(.099,.099,.153),'Frost',16,10)
 loft('Lantern   /   ogee hood',[(.511,top-.017),(.521,top+.008),(.512,top+.026),
      (.414,top+.059),(.315,top+.113),(.246,top+.162),(.175,top+.237),
      (.146,top+.268),(.146,top+.282)],x,y,'Ink',4,pi/4)
 for k in range(4):
  a=Axis(x,y,pi/4+pi*.5*k)
  q=[(.511,.008),(.506,.028),(.414,.064),(.315,.116),(.246,.166),(.175,.241),(.146,.269)]
  a.pipe('Hood   /   standing seam',[(u,0,top+v)for u,v in q],.008,'Lead',7)
 turn('Air vent',x,y,top+.276,top+.302,.132,'Satin',16)
 turn('Fillet',x,y,top+.294,top+.322,.082,'Gun',16,.062)
 ball('Crown',x,y,height-.033,(.052,.052,.067),'Nickel',14,9)
def standard(x,y):
 # Eight-sided cage. The front is open behind the directory panel.
 for z0,z1,r,hue in [(0,.082,.488,'Base'),(.081,.151,.471,'Lead'),(.15,.186,.456,'Ink'),(.184,.213,.433,'Lead'),
                    (WAIST-.083,WAIST-.045,.414,'Satin'),(WAIST-.045,WAIST-.012,.448,'Lead'),(WAIST-.013,WAIST+.019,.464,'Pitch')]:
  loft('Plinth and cover',[(r*1.083,z0),(r*1.083,z1)],x,y,hue,8,pi/8,bev=.004)
 for j in range(4):
  q=Axis(x,y,j*pi/2)
  for u in (-.402,-.188,0,.188):
   a,b,h=q.p(u,-.401,0)
   w=.041 if u==-.402 else .027
   pole('Post   /   angle and intermediate bars',a,b,.17,WAIST-.043,w,'Ink',.002)
   for z in (.256,.427,TIE[0],TIE[1],HEAD,HEAD+.20,WAIST-.114):
    q.b('Post   /   fixed collar',u,-.401,z,w+.017,w+.019,.028,'Lead',.002)
   if abs(u)<.395:tongue(a,b,HEAD)
  for z,h in [(.236,.038),(.427,.024),(TIE[0],.025),(TIE[1],.024),(HEAD,.034),(HEAD+.197,.017),(WAIST-.116,.029)]:
   q.b('Post   /   rail',0,-.397,z,.821,.034,h,'Satin',.002)
  for u in (-.371,.371):
   xx,yy,z=q.p(u,-.391,WAIST+.044)
   ball('Globe foot',xx,yy,z,.033,'Gilt',10,7)
   for t in (TIE[0],HEAD):
    q.rod('Fixings',(u,-.409,t),(u,-.431,t),.013,'Pewter',8)
 # Double-sided signs of a non-date-specific edition.
 for j in range(2):
  q=Axis(x,y,j*pi)
  q.b('Campus identity   /   fascia',0,-.443,1.795,.464,.036,2.436,'Night',.007)
  q.b('Campus identity   /   reversed head',0,-.463,2.891,.464,.006,.236,'Paper')
  q.label('UCL',.058,-.467,2.771,.153,'Night',-.015,.003,.315)
  q.b('Portico   /   base',-.149,-.47,2.796,.048,.004,.004,'Night')
  for i in range(6):
   q.b('Portico   /   columns',-.166+i*.0066,-.47,2.810,.003,.004,.024,'Night')
  q.b('Portico   /   roof',-.149,-.47,2.827,.049,.004,.005,'Night')
  for i,line in enumerate(('Welcome','to UCL')):
   q.label(line,-.176,-.464,2.532-i*.094,.078,'White',.007,.003,.349,align=-1)
  q.b('Wayfinding   /   bold rule',0,-.465,.919,.376,.008,.298,'Cyan',.005)
  for i,line in enumerate(('Malet','Place')):
   q.label(line,-.154,-.472,.968-.076*i,.073,'Night',.008,.002,.306,align=-1)
  for t in (.634,1.186,2.704):
   for s in (-1,1):q.rod('Panel screw',(s*.198,-.462,t),(s*.198,-.469,t),.006,'Brushed',8)
 lantern(x,y)


def hinge(x,y,d,high):
 pole('Hinge mounting',x,y,.10,3.263,.088,'Satin',.004)
 jaunt(x,y,3.368)
 for z in (.331,1.024,3.048):
  xx=x-d*.051
  turn('Hinge   /   barrel',x,y,z-.082,z+.087,.057,'Ink',12)
  turn('Hinge   /   rim',x,y,z-.079,z-.047,.067,'Lead',12)
  turn('Hinge   /   pin',x,y,z+.076,z+.113,.026,'Pewter',12)
  cube('Hinge   /   plate',xx,y,z,.207,.062,.118,'Satin',.003)
  bar('Hinge   /   bolt',(xx,y-.035,z),(xx,y-.052,z),.012,'Nickel',8)
def wicket(x,y,w,leave_open=False):
 # Side gate head is a separate fixed grille above the short lifting leaf.
 f=Axis(x,y);width=w+.024
 for z in (2.127,HEAD,HEAD+.197):f.b('Header',0,0,z,width,.046,.038,'Ink',.002)
 for j in range(6):
  u=width*(j/5-.5)
  f.b('Wicket   /   header spike',u,0,(2.124+HEAD)*.5,.023,.026,HEAD-2.07,'Ink',.002)
  tongue(x+u,y,HEAD)
 f=Axis(x-.5*w,y,math.pi/2 if leave_open else 0)
 for j in range(6):
  u=w*j/5
  f.b('Wicket   /   bars',u,.015,1.084,.021,.024,1.983,'Satin',.002)
 for z in (.166,.399,.958,1.091,2.09):
  f.b('Wicket   /   strap',w*.5,.013,z,w+.015,.041,.033,'Satin',.002)
 f.b('Wicket   /   handle',w-.059,0,1.084,.026,.063,.264,'Pewter',.005)
 for h in (.344,1.888):
  turn('Wicket   /   pintle',x-.5*w-.01,y,h-.051,h+.078,.033,'Ink',10)
def pavement():
 # Small hard-wearing kerb and uninterrupted low entry on the west side.
 span('Gate   /   road stop',-1.622,1.627,-.058,.041,.007,.024,'Grate',.004)
 for x in (-1.412,-.873,-.407,.414,.911,1.474):
  cube('Gate   /   surface bolt',x,-.019,.026,.029,.025,.007,'Worn',.002)
 for side in (-1,1):
  cube('Gate   /   flush socket',side*.079,-.006,.026,.106,.147,.009,'Gun',.002)
  turn('Gate   /   drop bolt',side*.079,-.006,.027,.032,.017,'Ink',9)
def grate():
 # Light well grid against the engineering tile wall. Not a painted hatch.
 q=Axis(-3.773,-.608)
 q.b('Grate   /   darkness',0,0,.019,1.258,1.051,.006,'Pitch')
 for j in range(29):
  q.b('Grate   /   span',(j-14)*.043,0,.026,.018,1.047,.011,'Grate',.001)
 for j in range(7):
  q.b('Grate   /   cross',0,(j-3)*.171,.027,1.256,.012,.014,'Pewter',.001)
 for u in (-.629,0,.629):
  q.b('Grate   /   frame',u,0,.026,.025,1.086,.017,'Gun',.0015)
def street_plate():
 # The sign sits on the painted flank of No. 35, not on the iron gate leaf.
 p=Axis(4.902,-1.039,-pi*.5)
 p.b('Malet Place   /   white enamel',0,.0,3.324,1.056,.043,.198,'Cream',.006)
 p.label('MALET PLACE',-.017,-.024,3.284,.101,'Night',.064,.002,.942)
 for x in (-.485,.485):
  for z in (3.25,3.397):p.rod('Plate fixings',(x,-.02,z),(x,-.03,z),.007,'Lead',7)
def entry():
 previous=set(g.DATA);start=len(g.REFS)
 grp('01   /   Standards and lanterns')
 # Hinges and return railings sit inside a 9.47 m survey cross-section.
 # Braced octagonal plinths under the two open-work posts.
 for sign in (-1,1):
  y=.068 if sign<0 else .013
  standard(sign*HALF,y)
  rail('Gate tie',(sign*1.734,y),(sign*2.224,y),.176,.141,.168,'Pitch',.004)
  rail('Gate tie',(sign*1.734,y),(sign*2.224,y),.064,3.043,.063,'Lead',.003)
 grp('02   /   Malet Gates • open')
 # Each instance origin lies on a hinge. Positive local X along a leaf.
 leaf='Torrington   •   one iron leaf'
 with g.prototype(leaf):
  f=Axis(.866,0);side(f,1.724,.097,.461,HEAD,True,11)
  for z in (.978,1.11,2.916):
   f.b('Gate leaf   /   staple',.776,.034,z,.167,.062,.035,'Lead',.003)
  turn('Gate leaf   /   hanging bolt',1.676,.042,.075,1.321,.014,'Satin',10)
  f.rod('Gate leaf   /   bolt stop',(.807,.042,1.314),(.687,.042,1.314),.014,'Pewter')
  for h in (.323,1.045,2.978):
   turn('Gate leaf   /   barrel',0,0,h-.067,h+.071,.052,'Lead',12)
 for sign in (-1,1):
  x=sign*AXIS;y=.011 if sign>0 else .073
  hinge(x,y,-sign,True)
  g.instance(leaf,(x,y,0.),pi*.5-sign*.025)
 grp('03   /   Flanking gates')
 # X of the small pedestrian opening is fixed by way 865465672.
 wicket(WEST,.115,.85,True)
 wicket(EAST,.012,.893)
 for u,y in ((WEST-.462,.121),(WEST+.451,.109),(EAST-.481,.01),(EAST+.494,.01)):
  pole('Wicket   /   post',u,y,.027,3.207,.063,'Ink')
  jaunt(u,y,APEX-.084)
 # Short returns pick up the near corner of the tiles and the flank
 # wall of No.35. Additional open grille between the west wicket and pillar.
 runs=[[to_frame(-4.265,-1.774),(WEST-.49,.121)],[(WEST+.49,.109),(-HALF-.413,.068)],
       [(EAST+.521,.011),to_frame(4.951,-.706)]]
 for a,b in runs:
  f,w=between(a,b)
  f.b('Flanking grille   /   kerb',0,0,.077,w,.215,.135,'Base',.009)
  side(f,w-.022,.175,.46,HEAD,n=round(w/.141)-1)
 # Two low posts supporting the one-way drop kerb at No.35 are set back
 # from the through footway. All signs have a rear face and brackets.
 pavement()
 align(previous,start)
 grp('03b  /  Street enamel and lightwell')
 street_plate()
 grate()
def lights():
 return [('Lantern '+str(i+1),FACE.p(s*HALF,-.046,DIM['eaves']-.329),.48,.5,48.,(1.,.781,.588)) for i,s in enumerate((-1,1))]

