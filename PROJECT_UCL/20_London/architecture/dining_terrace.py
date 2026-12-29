"""Wilkins Terrace in section. Levitt Bernstein screen, ash benches, two passages.
White Portland stone is bonded against stock brick. All reveals, coping, lateral
walls and the perforated metal screen have depth in oblique views.
"""
from dining_land import *
from shapely.geometry.polygon import orient
def solid(n,p,z,Z1,m,b=.0):
 if p.is_empty or p.area<.00001:return
 if not p.geom_type=='Polygon':
  for q in p.geoms:solid(n,q,z,Z1,m,b)
  return
 if not p.is_valid or p.interiors:
  for q in shapely.constrained_delaunay_triangles(p.buffer(0)).geoms:solid(n,q,z,Z1,m,b)
  return
 O.poly(n,list(orient(p,sign=1).exterior.coords)[:-1],z,Z1,m,b)
def decking():
 g.group(PLAZA+'04 Setts, expansion joints and drainage')
 rng=Random(923)
 deck=Polygon(central.P[845163818]['xy']).buffer(0).difference(box(-23.462,29.017,-20.825,46.992))
 solid('Terrace slab',deck,U-.456,U-.061,'rfCoir')
 for j in range(32):
  y=22.398+j*1.046
  phase=.803*(j%2)
  for i in range(25):
   a=-50.492+i*1.642+phase
   rect=box(a+.003,y+.003,a+1.639,y+1.043)
   if not deck.intersects(rect):continue
   m=rng.choices(['rfSand1','rfSand2','rfLime','rfAlba'],[6,6,1,3])[0]
   if j%5==0 or i in(7,14):m='rfAlba'
   solid('Ashlar',deck.intersection(rect),U-.069,U,m,.003)
 for x in(-40.807,-34.261,-25.982):
  for j in range(23):
   O.b('Drain',x,28.95+j*1.12,U+.002,.027,1.11,.01,I)
   for i in(-1,1):O.b('Stainless lip',x+.012*i,28.957+j*1.12,U+.009,.009,1.11,.009,J)
 for i in range(23):
  for s in(-1,1):
   x=-28.753+2.326*s
   O.b('Paving inlay',x,30.98+i*1.014,U+.002,.268,.996,.008,'rfAlba')
 # Width and 90 mm threshold preserve the legacy alignment of both cloisters.
 O.slab('Lower forecourt',-47.793,-19.121,22.836,24.027,.598,U,'rfSand2')
 O.slab('Bedded step',PORT-1.384,PORT+1.384,22.562,23.659,.58,G+.019,'rfSand1')
 O.b('Nosing',PORT,22.862,U+.003,2.459,.054,.008,'rfBrass')
 # South bridge opening has an exposed reveal at its west end.
 for y in(30.011,34.028,38.017,41.901,45.831):
  O.b('Well-edge stone',-23.665,y,U+.069,.341,3.917,.166,'rfAlba',.01)
 # Three removable benches on the long open strip, and the retained edge at the planting.
 with g.prototype('Refectory • Ash slats'):seat(O,2.166)
 for i,(x,y,a)in enumerate([(-34.936,29.819,0),(-32.148,34.701,T),(-31.922,42.078,T),(-32.217,46.17,T),(-35.562,52.611,0)]):
  O.ins('Refectory • Ash slats',x,y,U,a)
 for y in(31.623,36.717,45.353,49.282):
  O.col('Drain cover',-31.938,y,U+.011,.117,.017,J,16)
  for i in range(-4,5):O.b('Slotted drain',-31.941,y+i*.022,U+.019,.173-.005*i*i,.009,.004,I)
def arbour():
 g.group(PLAZA+'05 Planted edge')
 rng=Random(18265)
 with g.prototype('Refectory • Herb flowers'):
  for i in range(76):
   a=i*2.398;r=rng.uniform(.027,.363);x=r*cos(a);y=r*sin(a)
   p=O.at(x,y,a)
   h=rng.uniform(.156,.428)
   p.rod('Spike',(0,0,.0),(.103,0,h),.005,'rfPine',4,.002)
   for j in(-1,1):
    v=[p.p(*q)for q in((0,0,.05),(.051,j*.067,.218),(.23,j*.07,h*.91),(.09,0,.153))]
    g.mesh('Blade',v,[(0,1,3),(3,1,2)],rng.choice(('leaf1','leaf2','leaf3','leaf4')))
   if i%3==0:
    for j in range(3):p.rod('Seed',(.091,0,h-.022),(.115,.021*(j-1),h+.043),.011,'rfPlum' if j else 'rfGrape',5,.001)
 with g.prototype('Refectory • Espalier'):
  for j in range(4):
   x=rng.uniform(-.123,.123);y=rng.uniform(-.106,.106)
   p=O.at(x,y,rng.random()*tau)
   p.rod('Stem',(0,0,.0),(.17,-.074,2.327),.028,'bark',7,.009)
   for i in range(21):
    q=p.at(.021*i*.31,-.067*i*.039,rng.random()*tau,.494+i*.084)
    h=rng.uniform(.201,.581);d=rng.uniform(.207,.681)
    q.rod('Spray',(0,0,0),(d,0,h),.006,'bark',5,.002)
    for m in range(9):
     a=q.at(d*(.366+.074*m),0,m*2.4,h*(.366+.074*m))
     r=rng.uniform(.039,.093)
     v=[a.p(*q)for q in ((0,0,0),(r,-r*.397,.041),(r*1.67,.037,.022),(r,r*.411,.037),(r,.004,.037))]
     g.mesh('Trained leaves',v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice(('leaf1','leaf2','leaf3','leaf4')))
 for i in range(6):
  y=31.111+i*3.746
  p=O.at(-39.174,y,T,U)
  p.b('Retaining stone',0,.1,.347,3.726,4.106,.691,'rfSand1',.007)
  p.b('Retaining lip',0,-1.921,.771,3.687,.179,.294,'rfAlba',.006)
  p.b('Coping',0,-1.948,.933,3.709,.313,.107,'rfAlba',.012)
  p.b('Soil',0,.227,.698,3.553,3.923,.016,D)
  p.b('Lower seat',0,-2.283,.238,3.672,.629,.464,'rfAlba',.008)
  for v in(-1,1):p.b('Division',v*1.777,-2.194,.437,.199,.941,.862,'rfAlba',.006)
  for j in range(3):
   p.b('Slatted seat',0,-2.106-.173*j,.487,3.225,.161,.057,B,.005)
  for j in range(12):
   p.ins('Refectory • Herb flowers',(j%4-1.5)*.863+.106*rng.random(),-.956+1.234*(j//4),.705,rng.random()*tau,rng.uniform(.726,1.102))
  p.ins('Refectory • Espalier',.117,.389,.713,rng.random()*tau,rng.uniform(.929,1.37))
  for j in(-1,1):
   p.col('Post',j*1.791,-.64,1.922,.041,2.818,I,7)
  for h in(2.846,3.152):
   p.b('Trellis',0,-.621,h,3.775,.051,.069,I)
   p.b('Wire',0,.281,h,3.775,.016,.014,I)
   p.b('Brace',1.798,-.163,h,.051,1.216,.064,I)
  p.b('Courtesy light',1.721,-2.689,.533,.186,.061,.089,I)
  p.b('Warm lens',1.721,-2.719,.533,.114,.027,.046,'rfHearth')
def screening():
 g.group(PLAZA+'06 Portland stone screen')
 p=O.at(0,55.369,0,U)
 # Model brick spandrels separately. Nothing closes the central through route.
 a=-42.081;b=-12.244;l=-30.222;r=-25.756
 top=13.374
 p.b('Left return',a+.114,3.105,top*.5,.229,6.068,top,'stock')
 p.b('Right return',b-.114,3.105,top*.5,.229,6.068,top,'stock')
 p.wall(a,b,.628,0,top,'stock',[(-27.989,4.466,6.706)],.436)
 for m,z,d,h in(('rfLime',.193,.59,.391),('rfAlba',5.966,.611,1.239),('rfAlba',10.582,.583,.501),('rfLime',13.166,.681,.423)):
  pairs=[(a,l),(r,b)]if z<6.26 else [(a,b)]
  for A0,A1 in pairs:
   p.b('Screen course',(A0+A1)*.5,.176,z,A1-A0,d,h,m)
   n=ceil((A1-A0)/.867)
   for j in range(1,n):
    x=A0+(A1-A0)*j/n
    p.b('Open perpend',x,.174-d*.5,z,.013,.007,h-.013,'rfCoir')
   if z>1:p.b('Chamfer',(A0+A1)*.5,.132-d*.5,z-h*.5,A1-A0,.091,.086,'rfAlba',.003)
 p.slab('Headstone',l,r,-.129,.683,6.603,10.496,'rfAlba')
 p.slab('Portal head',l,r,-.138,.711,6.627,6.878,'rfLime',.007)
 # Stacked ashlar piers in three independent rhythms.
 for lo,hi,n,w,z,h in((a,l,3,.683,0,5.422),(r,b,3,.684,0,5.422),(a,l,5,.573,6.408,3.979),(r,b,5,.563,6.408,3.979),(a,b,14,.617,10.77,2.246)):
  for j in range(n+1):
   x=lo+.5*w+(hi-lo-w)*j/n
   p.b('Portland pier',x,.134,z+h*.5,w,.577,h,'rfAlba',.007)
   for v in(-1,1):
    p.b('Ashlar corner',x+v*(w*.5-.016),-.147,z+h*.5,.03,.024,h,'rfLime',.004)
   nc=ceil(h/.516)
   for k in range(nc):
    zz=z+h*(k+.5)/nc
    p.b('Ashlar',x,-.164,zz,w,.023,h/nc-.01,('rfAlba','rfAlba','rfLime')[(j+k)%3],.003)
   if j==n:continue
   c=x+(hi-lo-w)/(n*2)
   if z>10:
    ww=(hi-lo-w)/n-w-.017
    screen(p,c,.32,z+.5*h,ww,h-.081,2,1,I,'darkglass',.059)
    p.b('Recessed planter',c,.207,z+.033,ww,.259,.144,'rfSand3')
    p.b('Sky return',c,.395,z+h*.772,ww,.011,h*.299,'glass')
   else:
    ww=(hi-lo-w)/n-w
    p.b('Recessed stock brick',c,.376,z+h*.5,ww,.098,h,'rfStock')
    p.b('Deflected arris',c,.076,z+.106,ww,.568,.212,'rfSand2',.005)
    # Deep bed joints on the garden side, headers in alternate courses.
    for k in range(round(h/.079)):
     p.b('Lime bedding',c,.324,z+.04+.079*k,ww,.01,.006,'rfHint')
 for j in range(8):
  for k in range(5):
   p.b('Inscribed module',l+(k+.5)*(r-l)/5,-.139,6.876+(j+.5)*.434,(r-l)/5-.008,.033,.429,'rfLime' if j%3 else 'rfAlba')
 # Side columns step around the roof of the Q garden cloakroom.
 for j in(-1,1):
  f=p.at(l if j<0 else r,0,-T*j)
  f.b('Portal reveal',-j*1.517,.041,3.333,3.024,.193,6.688,'rfAlba')
  f.b('Skirting',-j*1.517,.147,.151,3.033,.063,.302,'rfCoir')
 p.slab('Lip of the canopy',l,r,-.107,4.583,6.601,6.792,'rfAlba')
 p.slab('Roof',a,b,.201,6.108,13.355,13.545,'lead')
 # Behind a lancet screen the low arched service gallery bridges the Gordon link.
 p.slab('Link',-30.289,-24.121,3.431,12.712,4.428,9.247,'stock')
 p.slab('Plant enclosure',-38.989,-24.091,4.417,12.733,9.127,14.331,'stock')
 p.b('Coping',-31.543,8.641,14.368,15.14,8.19,.173,'lead')
 for i in range(19):
  p.b('Sun blade',-38.739+i*.784,4.393,13.984,.072,.317,2.636,J)
def passage():
 g.group(PLAZA+'07 Gordon Street passage')
 f=O.at(-27.987,55.379,0,U)
 f.slab('Portland paving',-2.242,2.242,-.087,7.991,-.203,.008,'rfSand2')
 f.slab('Threshold',-2.043,2.092,7.941,10.949,-.206,.008,'rfSand2')
 f.slab('Turn',1.958,5.797,7.826,10.948,-.206,.008,'rfSand2')
 for x in(-2.119,2.059):
  f.b('Return in stock',x,4.667,2.265,.286,6.302,4.577,'stock')
  f.b('Base',x,4.657,.116,.302,6.289,.242,I)
 f.slab('Back wall',-2.17,5.787,10.952,11.193,0,4.45,'stock')
 f.slab('Left wall',-2.201,-1.948,7.637,10.991,0,4.45,'stock')
 f.slab('Right return',1.928,5.787,7.552,7.816,0,4.45,'stock')
 f.slab('Soffit',-2.329,5.831,3.015,11.143,3.167,4.431,'rfAlabaster')
 f.slab('Return above portal',-2.297,2.294,2.93,3.361,3.171,6.793,'stock')
 # Metal mesh to the left of the double door. Open, slim enough to see detail through it.
 for j in range(4):
  a=f.at(-1.764,.871+j*1.108,T)
  frame(a,0,0,1.677,1.116,.069,3.247,.061,I,.001)
  for i in range(25):a.b('Perforated screen',-.502+i*.042,0,1.672,.009,.019,3.151,I)
  for i in range(53):a.b('Perforated screen',0,.009,.094+i*.06,1.083,.014,.009,I)
 a=f.at(0,5.084)
 for i in(-1,1):
  a.b('Fixed side',i*1.517,0,1.578,.983,.274,3.178,'stock')
  q=a.at(i*.982,.093,-1.48*i)
  frame(q,-i*.481,0,1.187,.957,.078,2.369,.077,I,.004,bottom=True)
  q.b('Glazing',-i*.481,0,1.178,.868,.021,2.279,'clearPane')
  for j in range(3):
   q.b('Frit',-i*.481,0,1.027+j*.072,.899,.031,.029,'rfHint')
  q.rod('Push',(-.839*i,-.091,1.008),(-.839*i,-.091,1.462),.017,J,9)
 frame(a,0,0,1.187,2.174,.269,2.536,.089,I,.003,bottom=False)
 a.b('Lintel',0,0,2.809,2.331,.197,.742,'stock')
 a.b('Sign',0,-.139,2.624,1.771,.104,.242,I,.004)
 a.txt('Gordon Street',0,-.196,2.621,.122,W)
 for i in range(4):
  x=-1.356+i*.92
  f.b('Battens',x,6.998,3.104,.06,7.814,.053,I)
 for x,y in ((0,4.056),(0,7.133),(.312,9.347),(4.116,9.347)):
  f.b('Opal',x,y,3.114,1.155,.154,.029,E)
  f.light('Wilkins | bridge',x,y,3.043,48.,1.233,.371)
 a=f.at(.316,10.816)
 a.b('Plinth',0,0,1.351,1.911,.062,.604,'rfPlum')
 a.txt('GORDON STREET   >',0,-.038,1.45,.107,W)
 a.txt('Wilkins Terrace',0,-.038,1.247,.087,W)
def build():
 decking();arbour();screening();passage()

