"""Wilkins detail at the two different scales visible from the 2026 roof view.
The wells, opal lights, raised seams, crest walk and dressed courses are geometry.
No image projection. Inferred depths and profiles, not construction dimensions.
"""
from math import *
from random import Random
import portico,geo,ashlar
from geo import box,beam,cyl
from campus_api import camera,CAMERAS
W=ashlar.WEST[:-3]
P='02 Wilkins / 04 Pediment and entablature'
D='02 Wilkins / 11 Recesses and sky lights / '
H=portico.SOFFIT+2.03
slope=2.50/12.52
PALETTE={
 'honedBed':'E5DCCA','pointingMud':'BDB29D','oldLip':'766B59','tarnishPB':'6C645A','flashClip':'958A7F',
 'roofWalk':'66675E','roofFix':'463F34','leadedWhite':'D3D5CF','prismDust':'B9B9AD','prismSteel':'A7AEAB',
 'prismDark':'433E39','lintelMortar':'897E70','vaultBuff':'9F9380','vaultGrey':'746D5E','rustOx':'815F40',
 'streakL':'D3CBB6','saltsL':'DAD0BD','streakD':'73664F','pedWall':'C3BCA9','pedReturn':'837968',
 'copperNE':'97AE91','copperNW':'A2B697','copperS':'A9BB9E','copperJ':'769380','verdigris':'5D7969',
}
def omit(g,n,m,c,d):
 if g==W:
  if n in ('Return podium','Plinth offset','Return capping','Upper platform'):return True
  # The support below the outer three treads is now arched.
  if n=='Ashlar' and d[0]>24.29 and c[1]<-.73 and d[2]>4.57:return True
  # Segmented upper course, above the tablet.
  if n=='Ashlar' and abs(c[0])<.01 and 11.818<d[0]<12.02 and -8.601<c[1]<-8.04 and 2.751<c[2]<3.48:return True
 if g==P and n in ('Rolled lead seam','Lead roof','Raking dentil'):return True
 return False
def rail_front(a,b,z,count):
 # The 2026 Neilcott and Brown photographs show ten clear spans and
 # a single tie rail, running just above the upper boss of each stem.
 y=a[1];h=z+.732
 for i in range(count+1):
  x=a[0]+i*(b[0]-a[0])/count
  ed=i in (0,count)
  base=3.631 if ed else z
  p=[(.079,base),(.079,base+.038),(.069,base+.047),(.067,base+.094),(.056,base+.108),(.047,base+.131),
     (.046,base+.158),(.038,base+.168),(.034,base+.183),(.026,z+.386),(.034,z+.422),(.033,z+.444),
     (.028,z+.454),(.026,z+.686),(.037,z+.701),(.037,z+.754),(.028,z+.771),(.028,z+.805),(.035,z+.817),
     (.039,z+.842),(.067,z+.887),(.091,z+.919),(.114,z+.939),(.116,z+.957),(.107,z+.962),(.104,z+.973),
     (.095,z+.973),(.092,z+.963),(.074,z+.955),(.046,z+.944),(.008,z+.939)]
  portico.revolve('Return stair • cast standard',x,y,p,'iron',28)
  for r,H,m in [(.067,base+.048,'soot'),(.032,z+.438,'iron'),(.036,z+.705,'iron'),(.114,z+.947,'iron')]:
   geo.torus('Casting rim',(x,y,H),r,.0038,m,25,6)
  beam('Rivet',(x,y-.033,h),(x,y-.048,h),.016,'iron',8)
  for k in range(4):
   ang=(k+.5)*pi/2
   cyl('Anchor',(x+.068*cos(ang),y+.068*sin(ang),base+.046),.008,.017,'iron',6)
 for t in (z+.727,):
  beam('Rail • single bar',(a[0]-.163,y,t),(b[0]+.163,y,t),.0179,'iron',12)
  for k in (-1,1):
   for x in (5.875,5.91):
    beam('Terminal ferrule',(k*x,y,t),(k*(x+.019),y,t),.032,'iron',13)
   geo.sphere('Terminal',(k*5.93,y,t),(.026,.024,.024),'iron',14,8)
def prepare():
 oldRail=portico.rail
 def corrected(a,b,z,count):
  if a==(-5.75,-8.12)and b==(5.75,-8.12):return rail_front(a,b,z,count)
  return oldRail(a,b,z,count)
 portico.rail=corrected
 old=portico.triangle
 def rear(n,w,fy,by,z,h,m):
  if n=='Tympanum':fy=-.295;m='pedWall'
  old(n,w,fy,by,z,h,m)
 portico.triangle=rear
 # The two scales are intentionally distinguished in the shader. Bed edges
 # use an interpolated local distance on each individual stone.
 oldSlab=ashlar.slab
 def coursed(x,y,z,w,d,h,m,n='Ashlar',b=.0037):
  if n in ('Face stone','Large ashlar','Through stone','Bond stone','Back wall','Base ashlar','Plinth','Capping stone','Cheek facing') and m.startswith('caen'):
   block(x,y,z,w,d,h,m,n,b)
  else:oldSlab(x,y,z,w,d,h,m,n,b)
 ashlar.slab=coursed
def prism(name,x,X,y,Y,z,Z,m,b=0):
 assert min(abs(X-x),abs(Y-y),Z-z)>.00001,(name,x,X,y,Y,z,Z)
 box(name,((x+X)/2,(y+Y)/2,(z+Z)/2),(abs(X-x),abs(Y-y),Z-z),m,bevel=b)
LIME={};FIRST={}
def block(x,y,z,w,d,h,m,n,b=.003):
 # Separate batches for these stones. Generate 3 rings on each wall for
 # the edge/lime field. A geometrical arris and bedding do the rest.
 q='bed'+m[4:]
 verts=[];faces=[];distances=[]
 hw=w*.5;hd=d*.5;cz=z+h*.5
 corners=[(-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd)]
 cut=min(.0045,.213*d,.165*h,.09*w)
 a=min(.114,h*.344)
 for j,((x0,y0),(x1,y1)) in enumerate(zip(corners,corners[1:]+corners[:1])):
  length=dist((x0,y0),(x1,y1))
  ex,ey=(x1-x0)/length,(y1-y0)/length
  gap=min(a,(length-2*cut)*.378)
  # A recessed linear chamfer around all exposed edges.
  for ee,zz in [(cut,z),(0,z+cut),(0,z+a),(0,z+h-a),(0,z+h-cut),(cut,z+h)]:
   base=len(verts)
   for i,t in enumerate((cut,cut+gap,length-gap-cut,length-cut)):
    verts.append((x+x0+t*ex-ey*ee,y+y0+t*ey+ex*ee,zz))
    distances.append((min(t,length-t),min(zz-z,z+h-zz),z+h-zz))
   if zz>z:faces.extend((base+i-4,base+i-3,base+i+1,base+i)for i in range(3))
 # Closures are made by connecting the long edges to their neighbours.
 for j in range(4):
  i=j*24+3;k=((j+1)%4)*24
  for l in range(5):
   if l==0:faces.append((i,k+4,i+4))
   elif l==4:faces.append((i+16,k+16,i+20))
   else:faces.append((i+4*l,k+4*l,k+4*l+4,i+4*l+4))
 # Weld the ring ends. Including all intermediate points of the top and
 # bottom rings keeps the interior coplanar faces closed on export.
 for l in [0,20]:
  row=[j*24+l+i for j in range(4) for i in range(3)]
  faces.append(tuple(row[::-1]if l==0 else row))
 weld={};index=[];v=[];fields=[]
 for pt,d0 in zip(verts,distances):
  addr=tuple(round(a,8) for a in pt)
  if addr not in weld:weld[addr]=len(v);v.append(pt);fields.append(d0)
  index.append(weld[addr])
 faces=[tuple(index[a]for a in face)for face in faces]
 verts=v;distances=fields
 key=(geo.PROTO,geo.GROUP,q,False,0)
 table=LIME.setdefault(key,[])
 FIRST.setdefault(key,verts[0])
 table.extend(distances)
 geo.mesh(n,verts,faces,q)
for i,c in enumerate(['ADA597','B2ACA0','B3AC9E','B0A89B','B7AD9B'],1):PALETTE['bed0'+str(i)]=c
def layer(s,p,q,y,Y,z,Z,m,n='Reveal',b=0.):
 prism(n,p*s,q*s,y,Y,z,Z,m,b)
def end_walls(s):
 # Clear aperture. The bronze feet bear on the thick inboard cheeks.
 geo.group(D+('North'if s<0 else'South')+' / Stone')
 L=6.966;R=13.174
 walls=[(5.79,L,-5.24,-1.64),(R,13.87,-5.24,-1.39),(L,R,-5.24,-4.625)]
 for i,(a,b,y,Y) in enumerate(walls):
  layer(s,a,b,y,Y,-.019,4.621,'dado_stone','Cheek')
  for l,h,dy,dY,z,Z,mat,name,bevel in [
    (.042,.081,.059,.046,4.612,4.704,'dado_soot','Water table',.009),
    (.105,.128,.117,.091,4.704,4.782,'limestoneMould','Ovolo',.011),
    (.086,.115,.105,.080,4.766,4.879,'dado_trim','Top bed',.004)]:
   if i==2:
    # Between returns. Do not let two coplanar front faces overlap.
    layer(s,a+h+.001,b-l-.001,y-dy,Y+dY,z,Z,mat,name,bevel)
    layer(s,a,b,y-dy+.014,Y-.041,z+.003,Z-.004,'lintelMortar','Joint backer')
   else:layer(s,a-l,b+h,y-dy,Y+dY,z,Z,mat,name,bevel)
 rng=Random(971+s)
 for a,b,y,Y,k in [(5.661,L+.103,-5.37,-1.539,3),(R-.109,13.996,-5.37,-1.377,3),(L+.103,R-.109,-5.37,-4.553,4)]:
  for j in range(k):
   x0,x1,lo,hi=(a,b,y+(Y-y)*j/k,y+(Y-y)*(j+1)/k)if k==3 else(a+(b-a)*j/k,a+(b-a)*(j+1)/k,y,Y)
   layer(s,x0+.002,x1-.002,lo+.002,hi-.002,4.875,4.8915,ashlar.randmat(rng),'Coping',.004)
 # The last course runs across the head of the arches.
 layer(s,5.786,13.188,-1.639,-.748,4.614,4.88,'dado_stone','Spandrel fascia',.0035)
 layer(s,5.789,6.992,-1.662,-.749,-.012,4.619,'dado_stone','End bed')
 layer(s,12.957,13.888,-1.662,-.751,-.012,4.619,'dado_stone','End bed')
 # Shadow coursing in the well.
 for i in range(5):
  z=1.487+i*.624
  layer(s,L,R,-4.629,-4.603,z,z+.012,'lintelMortar','Well bed')
  for x in (L,R):layer(s,x-.012,x+.012,-4.628,-1.647,z,z+.012,'lintelMortar','Return joint')
 layer(s,L,R,-4.621,-.738,.125,1.568,'vaultGrey','Recessed deck')
 for t in (-1,1):
  x=s*10.083+t*1.792
  beam('Tie bar',(x,-4.646,3.749),(x,-1.624,3.749),.023,'flashClip',9)
  for y,sg in [(-4.605,1),(-1.673,-1)]:beam('Wall nut',(x,y,3.749),(x,y+sg*.061,3.749),.055,'roofFix',6)
 for x in [6.966,13.174]:
  beam('Rain head',(s*x,-3.881,1.575),(s*x,-3.881,4.517),.073,'roofWalk',14)
  for z in [2.48,3.966,4.38]:cyl('Downpipe collar',(s*x,-3.881,z),.082,.055,'flashClip',14)
  beam('Collar bend',(s*x,-3.881,4.517),(s*x,-4.644,4.572),.057,'roofWalk',14)

def loggia(s):
 # Two unequal round-headed reveals in the shadow of the projecting stair.
 geo.group(D+('North'if s<0 else'South')+' / Undercroft')
 for i,(x,w) in enumerate([(8.424,1.212),(11.383,1.051)]):
  z=3.199;Y=-1.635
  layer(s,x-w,x+w,-.848,-.75,1.56,z+w,'prismDark','Rear shadow')
  for j in range(-2,3):
   u=j*w*.361
   layer(s,x+u-.024,x+u+.024,-.915,-.83,1.59,z+sqrt(w*w-u*u),'vaultGrey','Louvre frame')
  for zz in [1.994,2.377,2.805,3.23,3.623,3.976]:
   r=w if zz<z else sqrt(w*w-(zz-z)**2)
   layer(s,x-r,x+r,-.918,-.887,zz,zz+.027,'roofWalk','Glazing bar')
  for j in range(20):
   def pt(phi,r,u=0):return (s*(x+cos(phi)*r),z+sin(phi)*r+u)
   def piece(aa,bb,y,depth,m):
    points=aa+bb[::-1]
    if s>0:points=points[::-1] # order this face in the xz elevation
    # The front faces the west (negative local Y).
    area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))
    if area>0:points=points[::-1]
    vs=[(xx,yy,zz)for yy in (y,y+depth)for xx,zz in points]
    geo.mesh('Vault', vs,geo.ends(4),m)
   a=pi*j/20;b=pi*(j+1)/20
   p=[pt(a,w),pt(b,w)]
   piece(p,[(u,4.641)for u,v in p],Y,.898,'vaultBuff')
   piece([pt(a+.002,w-.012),pt(b-.002,w-.012)],[pt(a+.002,w+.181),pt(b-.002,w+.181)],Y-.104,.112,'vaultBuff'if j%5 else'caen04')
  for k in [-1,1]:
   xx=x+k*w
   layer(s,xx-.09,xx+.09,Y-.082,Y+.212,1.57,z,'vaultBuff','Reveal')
   layer(s,xx-.128,xx+.128,Y-.116,Y+.175,z-.14,z+.028,'dado_trim','Impost',.008)
 for xx,X in [(6.951,7.212),(9.636,10.332),(12.434,13.026)]:
  layer(s,xx,X,-1.636,-.743,1.57,4.64,'dado_stone','Vault pier')
 # Reinstate back, central and edge bearings of the three broad treads.
 for j in range(3):
  a,b=12.79-j*.29,(-1.60+j*.28)
  z=portico.R2+(14+j)*portico.RISER-.055
  layer(s,.0,a,b,-.74,4.821+j*portico.RISER,z,'dado_step','Upper riser')
def ridge_light(s):
 # The visible surface is a pitched, translucent cover on a recessed iron
 # kerb. The back leaf slopes opposite the one visible from Gower Street.
 geo.group(D+('North'if s<0 else'South')+' / Patent glazing')
 y=-3.089;w=.831;h=.526;z=3.656
 a,b=7.264,12.786
 layer(s,a,b,y-w,y+w,1.551,z-.155,'vaultGrey','Deep curb')
 layer(s,a-.047,b+.047,y-w-.029,y+w+.029,z-.209,z-.107,'vaultBuff','Gutter course',.016)
 layer(s,a,b,y-w,y+w,z-.113,z,'prismDark','Cast kerb',.007)
 for u in [a,b]:
  vs=[(s*u,y-w,z),(s*u,y+w,z),(s*u,y,z+h)]
  geo.mesh('Frosted gable',vs,[(0,1,2)if(u==a)==(s<0)else(2,1,0)],'prismDust')
  for j in [-.5,0,.5]:
   beam('Glazing stay',(s*u,y+j*w,z-.012),(s*u,y+j*w,z+h*(1-abs(j))),.018,'prismSteel',6)
 beam('Raised cap',(s*(a-.026),y,z+h),(s*(b+.026),y,z+h),.042,'prismSteel',9)
 for k in [-1,1]:
  v=y+w*k
  layer(s,a-.042,b+.042,v-.045,v+.045,z-.043,z+.026,'prismSteel','Gutter')
  layer(s,a-.051,b+.051,v+.032*k,v+.041*k,z,z+.059,'roofWalk','Upstand')
  for i in range(10):
   x=s*(a+(b-a)*i/9)
   beam('T section',(x,y,z+h+.012),(x,v,z+.009),.022,'prismSteel',7)
   beam('Purlin',(x,y,z+h-.041),(x,v,z-.037),.029,'roofWalk',6)
   for t in (.045,.946):cyl('Screw',(x,y+k*t*w,z+(1-t)*h+.03),.014,.02,'flashClip',7)
   if i==9:continue
   a0=(b-a)/9.
   box('Opal glazing',(x+s*a0/2,y+k*w/2,z+h/2),(a0-.019,hypot(w,h)-.014,.018),'leadedWhite'if (i+2*k)%7 else'prismDust',(-k*atan2(h,w),0,0))
  for x in [a+.159,b-.159]:
   beam('Return drain',(s*x,v,3.647),(s*x,v,1.572),.05,'roofWalk',11)
def tablet():
 geo.group(W+' / Dressed steps of the parapet')
 # Course breaks in the tablet and the capping are staggered.
 rng=Random(6221)
 xlist=[-6,-5.08,-3.52,-1.961,-.391,.811,2.361,3.911,5.22,6]
 for i,(w,y,Y,z,Z)in enumerate([(5.95,-9.25,-7.915,2.715,2.80),(6.,-9.30,-7.87,2.8,2.99),
  (5.93,-8.90,-7.82,2.99,3.25),(5.93,-8.60,-7.82,3.25,3.50)]):
  breaks=xlist[:] if i==1 else [-w]+[-5.657+.117*i+j*(1.304+.052*i)+rng.uniform(-.137,.137) for j in range(8)]+[w]
  if i==1:breaks=breaks[:]
  prism('Open joint',-w+.02,w-.02,y+.011,Y-.014,z+.004,Z-.004,'lintelMortar')
  for a,b in zip(breaks,breaks[1:]):
   block(.5*(a+b),.5*(Y+y),z+.003,b-a-.008,Y-y,Z-z-.006,ashlar.randmat(rng),'Pressed coping')
  prism('Pointing',-w+.005,w-.005,y+.005,Y-.012,z-.004,z+.004,'oldLip'if i==0 else 'honedBed')
 # The exposed edge of the top tier was retained behind the rail.
 for j in range(1,11):
  xx=-5.91+j*11.82/11
  prism('Upper seam',xx-.004,xx+.004,-8.322,-8.316,3.501,3.66,'lintelMortar')
  prism('Upper joint',xx-.005,xx+.005,-8.314,-7.839,3.662,3.6658,'pointingMud')
def rail(a,b,h=.937):
 dx,dy=b[0]-a[0],b[1]-a[1]
 n=ceil(hypot(dx,dy)/1.381)
 def p(t,z):return(a[0]+t*dx,a[1]+t*dy,a[2]+z+(b[2]-a[2])*t)
 for j in range(n+1):
  beam('Toe plate',p(j/n,-.062),p(j/n,.04),.061,'roofFix',8)
  beam('Stanchion',p(j/n,0),p(j/n,h+.014),.017,'roofWalk',9)
  for zz in (.45,h):geo.sphere('Coupling',p(j/n,zz),.028,'tarnishPB',7,5)
 for zz in (.45,h):beam('Pipe',p(0,zz),p(1.,zz),.0182,'roofWalk',9)
LINING_RADIUS=6.076
def drum_lining(s):
 """Sloping deck on each side of the ridge, stopped against the outer drum.

 The copper panels already stop at the valley. Use the same pitched sheet,
 thickness, outer edges and eaves as before, but scallop the hidden backing
 *in plan* at the drum. Following the original sheet normal preserves its
 outer upper and lower planes. This cut is independent of gallery visibility.
 """
 front=-.683;rear=17.577;yc=portico.DOME_Y
 radius=LINING_RADIUS
 a0=-pi/2;a1=asin((rear-yc)/radius)
 rows=[(.0,front)]
 for i in range(65):
  a=a0+(a1-a0)*i/64
  rows.append((radius*cos(a)if i else .0,yc+radius*sin(a)))
 tilt=atan(slope)
 def pt(x,y,d):
  return s*(x+d*sin(tilt)),y,H+2.5-slope*x+.076+d*cos(tilt)
 v=[];faces=[]
 for x,y in rows:
  i=len(v)
  v.extend((pt(x,y,-.065),pt(12.439,y,-.065),pt(12.439,y,.065),pt(x,y,.065)))
  if i:
   for k in range(4):
    a=i+k;b=i+(k+1)%4
    faces.append((a-4,a,b,b-4))
 faces.extend(((0,1,2,3),(i+3,i+2,i+1,i)))
 if s<0:faces=[q[::-1]for q in faces]
 geo.mesh('Dark lining',v,faces,'pedReturn')
def copper():
 rng=Random(813)
 # Patinated sheet laid parallel to the slope. The longitudinal laps are
 # staggered. Short sheets wrap into the lead valley around the drum.
 geo.group(P+' / Ridge and gable')
 for s in [-1,1]:
  def height(x):return H+2.5-slope*abs(x)
  def sheet(name,a,b,y,Y,offset,t,mat):
   mid=.5*(a+b)
   box(name,(s*mid,.5*(y+Y),height(mid)+offset),((b-a)*hypot(1,slope),Y-y,t),mat,(0,s*atan(slope),0))
  drum_lining(s)
  n=29;step=18.25/n
  for j in range(n):
   y=-.688+j*step
   drop=6.607
   if y<15.5:drop=sqrt(max(0,6.607**2-(15.5-y)**2))
   a=max(.133,drop-.31)
   t=a
   while t<11.943:
    e=min(11.949,t+(3.859 if t>a else 2.943+.878*(j%2)))
    if e>11.62:e=11.949
    mat=rng.choice(('copperNE','copperNW','copperS','copperS','copperNW'))
    sheet('Patinated sheet',t,e,y+.0035,y+step-.0035,.183,.066,mat)
    if t>a:sheet('Fold',t-.013,t+.013,y,y+step,.217,.011,'copperJ')
    t=e
   sheet('Standing seam',a,11.914,y-.01,y+.01,.223,.043,'copperJ')
   sheet('Flat return',a,11.89,y-.016,y+.016,.245,.009,'copperNE')
  sheet('Gutter',11.89,12.474,-.637,17.526,.167,.054,'roofWalk')
  for j in range(19):
   y=-.597+.953*j
   sheet('Kerne wall',11.655,12.518,y,y+.953,.248,.193,'oldLip')
   sheet('Weathered parapet',11.612,12.563,y+.003,y+.95,.354,.075,rng.choice(('tarnishPB','caen01','caen04','flashClip')))
   if not j%4:sheet('Parapet clamp',11.628,12.59,y+.139,y+.161,.397,.01,'roofFix')
  sheet('Long edge roll',11.631,11.682,-.632,17.511,.376,.047,'verdigris')
  # Shaded return between the front fillets and the plain tympanum.
  sheet('Recessed raking bed',.014,12.431,-.814,-.269,-.089,.123,'pedReturn')
  sheet('Raking cyma',0,12.498,-.9,-.263,-.143,.091,'carving_trim')
  sheet('Raking throat',0,12.432,-.83,-.307,-.198,.039,'pedReturn')
  sheet('Soft shadow',0,12.491,-.993,-.675,-.064,.037,'oldLip')
  # Descriptions of this profile occasionally call the upper edge a
  # dentil too. The front photos show a continuous raking edge here.
  for j in range(12):
   x=.368+j*1.005
   sheet('Construction seam',x-.005,x+.005,-1.148,-.69,.318,.106,'tarnishPB')
  for a,z,Z,w in [(.051,0,.112,.242),(.019,.112,.164,.132),(.013,.164,.212,.161)]:
   layer(s,11.162-a,12.49+a,-1.139-w*.5,-.168+w*.5,17.295+z,17.295+Z,'caen04','Acroterial base',.011)
  sheet('Splayed acroterion',11.008,12.561,-1.298,-.252,.417,.242,'carving_stone')
  # Flashings and welded walkway ascending from the back to the ridge.
  sheet('Ridge return',0,.483,-.684,9.119,.245,.131,'roofWalk')
  rail((s*.521,-.13,19.321),(s*.521,8.928,19.321))
  rail((s*.503,8.773,19.314),(s*3.438,8.768,18.704))
  rail((s*3.438,8.768,18.704),(s*3.459,10.316,18.698))
  sheet('Step board',.459,3.538,8.652,9.481,.28,.12,'tarnishPB')
  sheet('Flashing foot',.151,11.83,-.796,-.625,.267,.115,'copperJ')
  beam('Downturned drip',(s*.02,-1.332,19.449),(s*12.512,-1.332,16.953),.022,'brushedLead',9)
 for i in range(17):
  y=-.341+.547*i
  prism('Gantry plate',-.553,.553,y,y+.539,19.37,19.467,'flashClip',.008)
  for s in (-1,1):cyl('Rivet',(s*.414,y+.103,19.482),.028,.031,'roofWalk',7)
 prism('Capping plinth',-.793,.793,-1.288,-.337,19.359,19.563,'caen01',.009)
 prism('Tab',-.884,.884,-1.349,-.361,19.54,19.616,'caen03',.012)
 cyl('Mast socket',(0,.04,19.533),.168,.161,'roofWalk',16)
 cyl('Staff ferrule',(0,.04,19.733),.095,.288,'tarnishPB',16,.065)
 for x in [-.077,.077]:
  beam('Pawl',(x,.037,19.771),(x*.48,.037,20.491),.022,'roofFix',9)
 for j in range(2):
  z=19.767+j*.43
  cyl('Reinforcement band',(0,.04,z),.086-j*.021,.029,'flashClip',14)
 # Back bevels catch a line of light above the horizontal cornice.
 prism('Pediment gutter',-12.067,12.067,-1.112,-.281,H-.004,H+.035,'tarnishPB',.005)
 prism('Drip roll',-12.261,12.261,-1.135,-1.083,H+.015,H+.064,'carving_trim',.01)
 for i in range(-8,9):
  x=1.355*i
  v=height(x)-.407
  if v>H+.054:prism('Vertical joint',x-.004,x+.004,-.2967,-.291,H+.033,v,'lintelMortar')
def build():
 for s in [-1,1]:
  end_walls(s);loggia(s);ridge_light(s)
 copper();tablet()
 for i,k,p,q,mm in (
  (1890,'Under the north stair',(-13.008,-7.861,9.156),(-9.652,-2.993,3.311),32),
  (1891,'Undercroft seen through glass',(11.515,-4.276,5.916),(8.869,-2.093,3.76),34),
  (1892,'From the south parapet',(17.69,2.565,21.064),(-1.023,6.461,19.977),28.6),
  (1893,'Raking cornice',(-13.89,-6.715,16.296),(-7.009,-.617,17.028),42.1),
  (1894,'Drip and plaque',(-1.177,-12.458,2.542),(.015,-9.177,2.251),33.1),
  (1895,'Stone and rail',(1.427,-19.731,1.403),(.09,-8.828,2.547),24.9),
  (1896,'Frieze and parapet',(0,-32.187,9.71),(0.,-.49,15.773),38.0),
  (1897,'Vestiges',(6.263,-11.174,2.819),(7.114,-9.985,2.61),36),
  (1898,'Copper and lead',(-14.023,-4.447,28.007),(0,7.639,18.164),26.4),
  (1899,'The two wells',(-5.053,-13.636,16.162),(0.,-3.086,4.594),15.48)):
  camera(i,k,p,q,mm);CAMERAS[i].update(focus=dist(p,q),aperture=8.42)

def set_field():
 import bpy,numpy as np
 # compile_scene keeps position order, but Blender assigns unique names to
 # all objects. Match the absolute vertex and vertex count in preference to
 # an object suffix, which is sensitive to the list of enabled districts.
 expected=list(LIME)
 for ob in bpy.data.objects:
  k=ob.get('finish','')
  if k not in ('bed01','bed02','bed03','bed04','bed05'):continue
  me=ob.data
  key,=[v for v in expected if k==v[2]and len(me.vertices)==len(LIME[v])and dist(FIRST[v],me.vertices[0].co)<1.e-4]
  v=me.attributes.new('Open bedding','FLOAT_VECTOR','POINT')
  v.data.foreach_set('vector',np.array(LIME[key],np.float32).ravel())
  expected.remove(key)
 assert not expected,expected
def limestone(mat,k):
 from stonework import mineral
 f=mineral(mat,'dado_stone')
 col=f.bsdf.inputs['Base Color'].links[0].from_socket
 n=f.bsdf.inputs['Normal'].links[0].from_socket
 att=f.n('Attribute',-2933,-3013,'Distance to joint · m');att.attribute_name='Open bedding'
 x,y,z=f.xyz(att.outputs['Vector'],-2727,-3022)
 edge=f.calc('MINIMUM',x,y,-2533,-3011,'Nearest edge')
 pos=f.vector(f.p,(1.041,1.094,.711),-2916,-4314,'Course')
 offset=int(k[4])
 p=f.vector(pos,(.311*offset,.218*offset,.671*offset),-2588,-4303,'Bed index','ADD')
 fall=f.noise(p,7.062,6.425,-2217,-4311,'Dirt wash',.648)
 grain=f.noise(p,37.93,4.863,-2211,-5091,'Granular binder',.637)
 crest=f.map(fall,.267,.708,-.015,.028,-1893,-4213,'Lime leaching')
 neck=f.map(grain,.326,.67,-.012,.014,-1885,-4876,'Fractured edge')
 gap=f.calc('ADD',edge,neck,-1391,-4533,'Chips')
 stripe=f.calc('ADD',gap,crest,-1127,-3731,'Pale margins')
 lime=f.map(stripe, .003,.025,.532,.0,-938,-3672,'Washed arris',True)
 ledge=f.map(z,.001,.237,.844,.066,-2218,-3066,'Projection')
 runoff=f.map(fall,.278,.562,.881,0.,-1619,-3116,'Pollution',True)
 patina=f.calc('MULTIPLY',ledge,runoff,-1417,-3217,'Smoke below the cap')
 var=f.map(fall,.26,.74,.66,1.228,-1142,-2844,'Decaying limestone',True)
 salt=f.map(grain,.264,.695,.746,1.202,-867,-3248,'Spar')
 uv=f.vector(f.p,(.493,.493,.381),-2758,-5927,'Bed orientation')
 uv=f.vector(uv,(offset*.481,offset*.259,offset*.163),-2511,-5921,'Scab index','ADD')
 erosion=f.tex('worn_mossy_plasterwall_Diffuse',uv,-2261,-5881,False,True)
 shade=f.map(erosion,.099,.324,.546,1.312,-1793,-5882,'Mineral bloom')
 col=f.mix(.3,col,var,71,-2738,'Rough stones','MULTIPLY')
 col=f.mix(.396,col,salt,312,-2747,'Salt and damp','MULTIPLY')
 col=f.mix(.524,col,shade,575,-2745,'Discolouration','MULTIPLY')
 col=f.mix(patina,col,(.301,.326,.288,1),805,-2781,'Sheltered','MULTIPLY')
 # Cap courses are much less eroded. Vary the remaining margin at each joint.
 level=f.xyz(f.p,-2401,-6504)[2]
 reserve=f.map(level,2.691,2.761,1.,.226,-1977,-6559,'Upper beds',True)
 density=f.map(fall,.209,.707,.26,.725,-1714,-4437,'Hollows')
 raw=f.calc('MULTIPLY',reserve,lime,-253,-3372,'Edge')
 shift=f.map(fall,.323,.589,.937,1.182,-1621,-3613,'Salt')
 eff=f.calc('MULTIPLY',raw,shift,366,-3843,'Margin',True)
 # Pale, irregular streaks drain from a short run beneath the cornice.
 fluid=f.vector(f.p,(1.11,.966,.096),-2577,-7211,'Water paths')
 trail=f.noise(fluid,24.136,4.33,-2241,-7119,'Watering',.673)
 erosion=f.map(trail,.376,.521,.674,0.,-1587,-7224,'Variation',True)
 patch=f.calc('MULTIPLY',density,erosion,-1268,-6959,'Lime streaks')
 # A drip has a source. Restrict long vertical tracks to the places
 # beneath the coping where the bed is broken and leeched.
 channels=f.vector(f.p,(2.37,2.11,.115),-2783,-7873,'Flow below the upper drip')
 pool=f.noise(channels,1.562,4.338,-2493,-7911,'Overflow',.59)
 feed=f.map(pool,.32,.598,.911,.081,-2055,-7900,'Rain at the stone lip',True)
 origin=f.calc('MULTIPLY',patch,feed,-887,-7371,'Concentrated drip')
 power=f.calc('MULTIPLY',origin,reserve,128,-6662,'Over washes')
 col=f.mix(power,col,(.588,.545,.423,1),1019,-3221,'White wash')
 col=f.mix(eff,col,(.715,.668,.555,1),1084,-2728,'Lime washed over the joint')
 mid=f.map(edge,.002,.009,.214,0.,-49,-3727,'Worn edges')
 col=f.mix(mid,col,(.947,.865,.709,1),1351,-2678,'Sand grains')
 n=f.bump(shade,.198,.0024,87,-5861,'Crystals',n)
 n=f.bump(grain,.211,.0021,434,-5037,'Sea shells',n)
 n=f.bump(eff,.151,.0034,964,-4219,'Lime edge',n)
 # A thin, uneven veil of carbonated lime reduces the harshest runs.
 skin=f.map(fall,.341,.656,.186,.065,-913,-8229,'Recarbonated surfaces')
 col=f.mix(skin,col,(.407,.378,.334,1.),1645,-2753,'Faded limestone')
 f.set(Base_Color=col,Normal=n)
def apply_materials():
 import bpy
 from masonry import Surface
 from stonework import mineral
 set_field()
 for key in PALETTE:
  mat=bpy.data.materials.get(key)
  if not mat:continue
  if key.startswith('bed0'):limestone(mat,key)
  elif key in ('pedReturn','pedWall','vaultBuff','vaultGrey'):mineral(mat,'dado_stone')
  elif key in ('prismSteel','roofWalk','roofFix','flashClip','tarnishPB'):
   f=Surface(mat);n=f.noise(f.p,24.,4.761,-700,-464,'Hammered plate')
   f.set(Base_Color=f.c,Roughness=f.map(n,.265,.669,.249,.617,-499,-176,'Metal fatigue'),Metallic=.79,Normal=f.bump(n,.211,.0016,334,-71,'Blebs'))
  elif key.startswith('copper')or key=='verdigris':
   f=Surface(mat)
   v=f.vector(f.p,(.638,.657,.384),-1741,1014,'Flat seams')
   wash=f.noise(v,2.772,6.514,-1529,1318,'Atmospheric oxide',.669)
   patches=f.noise(v,21.63,4.174,-1529,782,'Sulfation',.617)
   n=f.mix(.393,wash,patches,-954,1204,'Corrosion')
   p=f.map(n,.262,.719,.62,1.18,-657,1262,'Toning')
   col=f.mix(.888,f.c,p,8,1273,'Age','MULTIPLY')
   r=f.map(wash,.22,.78,.314,.628,-138,361,'Exposed sheet')
   f.set(Base_Color=col,Normal=f.bump(patches,.166,.0026,815,-233,'Pits'),Roughness=r,Metallic=.303)
  elif key in ('leadedWhite','prismDust'):
   f=Surface(mat)
   rain=f.noise(f.p,33.556,3.914,-751,758,'Sandblasted')
   rough=f.map(rain,.255,.69,.19,.361,-230,619,'Rough glass')
   f.set(Base_Color=f.c,Transmission_Weight=.222,IOR=1.517,Coat_Weight=.442,Coat_Roughness=.101,
     Roughness=rough,Metallic=.099,Emission_Color=(.839,.814,.698,1),Emission_Strength=.112)
def finalise(scene,report):
 report['stonework']={'ashlar_edges':sum(len(q)//88 for q in LIME.values()),'wells':2,'pitch':slope}

