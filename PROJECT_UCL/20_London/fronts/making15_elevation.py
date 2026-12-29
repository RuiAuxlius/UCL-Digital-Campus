"""East front on Malet Place.
Based on the Grimshaw elevation with roof profile checked against the EA DSM.
The narrow projecting rectangle in plan is interpreted as the raised approach.
"""
from making15_parts import *
MULLION=-10.976
APRON=-6.481
def fins(f,x,w,a,b,d=-.01,pitch=.075,key='Screen',name='Aluminium blade',lip=.012):
 # Folded sections. The dark line stays visible at grazing angles.
 f.b(name+' / recess',x,d-.091,(a+b)/2,w,.044,b-a,'Shadow')
 n=round((b-a)/pitch)
 t=(b-a)/n
 for j in range(n):
  z=a+(j+.5)*t
  shade=key if j%31 else 'Steel'
  f.b(name,x,d,z,w,.115,t*.43,shade)
  if lip:f.b(name+' / arris',x,d+.063,z+.133*t,w,.014,lip,'Aluminium')
 for s in (-1,1):
  f.b(name+' / reveal',x+s*(w-.025)*.5,d,(a+b)/2,.024,.168,b-a,'Zinc')
def ceramic(f,l,r,z,Z,n,k,d=.031,seed=0):
 # Floor breaks and local ceramic stack joints are different widths.
 f.extent('Membrane',l,r,d-.142,d-.056,z,Z,'Gasket')
 w=(r-l)/n;h=(Z-z)/k
 choices=('Buff','Buff2','Taupe','Peach','Peach','Buff','Buff','Buff','Buff2','Taupe')
 for j in range(k):
  for i in range(n):
   q=(i*227+j*869+seed*379+i*j*31)%139
   m=choices[q%len(choices)]
   if q==46:m='Toast'
   if q==109:m='Pale'
   f.b('Fired clay cassette',l+w*(i+.5),d-.051+.003*(q%3-1),z+h*(j+.5),w-.012,.1,h-.011,m)
def sky():
 # Tall very slender frame over the street. Roof plant remains set back.
 layer('01 • Malet Place / horizontal wings')
 for j in range(8):
  z=F1+j*H;v=z+H
  ceramic(face,MULLION+.087,APRON-.084,z+.064,v-.065,10,15,.058,j)
  box('Terracotta plate storey joint',(MULLION+APRON)/2,-.036,z,APRON-MULLION,.215,.103,'Graphite')
  face.extent('Insulated spandrel',APRON+.079,SOUTH-.087,-.112,.058,z+.077,v-.082,'Spandrel'+('','2','2','3')[j%4])
  face.b('Pressure plate',.5*(APRON+SOUTH),.092,z, SOUTH-APRON,.175,.135,'Dark')
  face.extent('Insulated backpan',APRON+.058,SOUTH-.073,-.218,-.123,z,v,'Graphite')
  # Eight windows in each of the east-facing strips, as drawn.
  l,r=NORTH+.084,WING-.073
  siz=(r-l)/8
  ceramic(face,l,r,z+.069,z+1.147,20,5,.061,3*j+1)
  ceramic(face,l,r,z+2.397,v-.069,20,5,.061,3*j+2)
  face.b('Storey drip',(l+r)/2,.031,z,r-l,.236,.094,'Ebony')
  for h,drip in [(1.172,.04),(2.381,-.015)]:
   face.b('Flash',(l+r)/2,drip,z+h,r-l,.203,.043,'Sill')
  for i in range(8):
   u=l+(i+.5)*siz
   fill=RNG.choice(('Tint','Skyroom','Tint2','Skyroom','Dusk','SteelMirror'))
   front=-(.087+RNG.random()*.018)
   face.b('Window recess',u,front-.076,z+1.767,siz-.008,.094,1.211,'Soot')
   face.b('Horizontal ribbon window',u,front,z+1.768,siz-.049,.056,1.144,fill)
   face.fr('Window beads',u,front+.071,z+1.768,siz-.003,.124,1.201,.042,'Rail')
   if (i+j*3)%7 in (0,2):
    face.b('Woven blind',u,front+.042,z+2.248,siz-.112,.022,.139,'SteelMirror')
    face.b('Blind edge',u,front+.056,z+2.179,siz-.112,.029,.01,'Slate')
   if i%4==0:face.b('Window restriction',u,front+.065,z+2.133,siz-.058,.064,.03,'Zinc')
 for x in (STAIR_LEFT,MULLION,APRON,SOUTH,NORTH,WING):
  face.b('Rolled column',x,.041,(TOP+G)*.5,.177,.246,TOP-G,'Dark'if x not in (SOUTH,NORTH,WING)else'Sash')
  face.b('Edge seal',x-.061,.171,(TOP+G)*.5,.018,.014,TOP-G,'Soot')
 for x in (SOUTH,NORTH):
  face.b('Spine return',x,.203,TOP*.5,.327,.407,TOP,'Sash')
  face.b('Edge flash',x+.025,.419,TOP*.5,.229,.032,TOP,'Rail')
  for i in range(1,9):
   face.b('Cover seam',x+.024,.439,F1+H*i,.211,.009,.021,'Lead')
 # Consistent chamfer behind horizontal bands and deep porcelain box.
 for side in (-1,1):
  f=Face(WING if side>0 else STAIR_LEFT,0.,side*pi/2)
  for j in range(8):
   z=F1+H*j
   for i in range(2):
    u=side*(1.306+2.409*i)
    f.b('Return glass',u,.008,z+H/2,2.399,.021,H-.146,'BlueGlass')
    f.b('Vertical silicon seam',u+side*1.196,.013,z+H/2,.016,.027,H-.119,'Ebony')
   f.b('Steel return',side*2.46,.041,z,4.94,.19,.156,'Graphite')
   f.b('Kick plate',side*2.46,-.105,z+.09,4.87,.038,.145,'BrightSteel')
  for u in (.076,4.9):
   f.b('Return corner plate',side*u,.01,(TOP+G)*.5,.19,.216,TOP-G,'Sash')
  if side>0:
   # A surface-mounted pipe with clipped horizontal returns.
   f.b('Valve housing',.923,.122,1.546,.341,.031,.213,'Dark')
   f.cover(.92,.157,1.55,.082,.099,'Cross',3)
   pts=[(.568,.144,2.377),(.326,.144,2.377),(.229,.144,2.46),(.229,.144,4.623),(.061,.144,4.73)]
   for a,b in zip(pts,pts[1:]):f.span('Surface conduit',a,b,.016,'Inox')
   for i in range(6): f.b('Conduit clip',.226,.135,2.583+i*.399,.069,.049,.024,'Aluminium')
   fins(f,2.48,4.72,G,4.675,-.107,.065,'Screen','End return louvres')
 layer('02 • East gallery / central bay')
 for j in range(8):
  z=F1+j*H
  for i in range(4):
   u=(i-1.5)*(NORTH-SOUTH-.382)/4
   face.b('Glazing',u,.087,z+H/2,(NORTH-SOUTH-.382)/4-.024,.025,H-.03,'LeafGlass')
   if i!=3:
    face.b('Vertical pressure gasket',u+(NORTH-SOUTH-.382)/8,.092,z+H/2,.025,.035,H-.018,'Ink')
   for y in (.042,.103):
    for s in (-1,1):face.disk('Patch fixing',u+s*.746,y,z+.155,.024,.019,'Inox',9)
  face.b('Horizontal seam',0,.086,z,NORTH-SOUTH-.376,.064,.032,'Ink')
  if j:
   block('Transfer slab',SOUTH,NORTH,.146,3.581,z-.189,z,'Screed')
  else:
   block('Top of stair landing',SOUTH,1.337,.146,5.068,z-.189,z,'Screed')
  block('Lower slab on north',NORTH,WING-.07,.16,4.983,z-.184,z,'Screed')
  # Glass stands slightly in front of each slab. Slab edge, girders and
  # opaque end enclosures are kept separate.
  box('Fascia',.0,.129,z-.091,NORTH-SOUTH-.388,.081,.164,'Zinc')
  box('Girder',.0,.386,z+H-.279,NORTH-SOUTH-.122,.12,.147,'Steel')
  if j:
   block('Gallery back wall',SOUTH,NORTH,3.404,3.522,z,z+H-.072,'Ivory')
   for a,b in ((SOUTH,SOUTH+.094),(NORTH-.099,NORTH)):block('Gallery return',a,b,.124,3.416,z,z+H,'White')
  # Concrete slab shades seen above actual eye level.
  for u in (-2.258,0.,2.258):
   box('Tray edge',u,1.764,z+H-.284,.071,2.873,.146,'Steel')
   if j:box('Linear light',u+.089,1.708,z+H-.327,.047,2.714,.032,'WhiteLite'if (j+int(u))%3 else'Greywall')
  if j:
   f=Face(0,3.379)
   f.b('Storey plaque',1.901,0.,z+1.882,.852,.046,.821,'Slate')
   f.sign(1.901,.026,z+1.669,str(j+1),.493,'Snow',.544,depth=.001)
   for s in range(4):
    x=-1.64+s*.558
    box('Waiting seat',x,2.859,z+.483,.505,.464,.059,'Inox',.018)
    box('Seat back',x,3.13,z+.641,.512,.069,.34,'PaleStone',.021)
   for x in (-1.39,-.163):
    box('Bench leg',x,2.881,z+.221,.074,.361,.454,'Dark')
   box('Bench bracket',-.81,2.905,z+.424,2.218,.132,.058,'Sill')
  # Corner glass physically clear; beyond it is a lit strip of workroom.
  box('Opaque reveal',(WING+NORTH)/2,4.526,z+H/2,9.644,.115,H,'Greywall')
  box('Strip',(WING+NORTH)/2,3.013,z+H-.343,9.412,.075,.038,'WhiteLite'if j in (0,3,5)else'Steel')
  box('Facade lining',(WING+NORTH)/2,.337,z+H/2,9.871,.123,H,'Ivory')
  for i in range(3):
   box('Plywood counter',12.121,1.029+.976*i,z+.797,2.097,.918,.048,'Ply')
   box('Pedestal',11.46,1.029+.976*i,z+.383,.463,.796,.738,'Greywall')
   box('Room screen',11.661,1.029+.976*i,z+1.205,.061,.533,.374,'Shadow')
 layer('03 • Darwin Walk / clay returns')
 # Low plant wall retained behind the Darwin Walk replacement louvres.
 block('Plant wall',13.541,14.329,5.066,33.554,-.063,F1,'Lead')
 # On the south side the glazed link is recessed under the external stair.
 block('South shell',STAIR_LEFT,-7.564,4.934,33.694,-.073,F1,'Cast')
 block('Hangar lining',-10.903,-5.935,.225,4.953,.005,F1,'Cement')
 block('Core and risers',-7.615,LEFT,7.441,33.521,-.053,F1,'Cast')
 block('Back of workshop',LEFT,13.63,25.455,33.623,-.074,F1,'Cast')
 block('Central services',-10.894,13.429,7.58,33.367,F1,TOP,'Cast')
 block('South service stack',-10.933,-3.743,.288,7.702,F1+H,TOP,'Stain')
 block('First floor return',-10.933,-5.898,.288,7.657,F1,F1+H,'Stain')
 block('First floor enclosure',-5.938,-3.743,.288,3.246,F1,F1+H,'Stain')
 block('Lab band',NORTH,13.529,4.921,7.638,F1,TOP,'Slab')
 block('South core',STAIR_LEFT,-10.841,5.241,33.577,F1,TOP,'Stain')
 # Room depth varies along the return. No glazing pasted across the stairs.
 for i,(f,l,r,zb) in enumerate(((Face(WING,0,pi/2),4.931,33.524,F1),
                              (Face(STAIR_LEFT,0,-pi/2),-33.524,-5.247,F1),
                              (Face(0,33.528,pi),-WING,-STAIR_LEFT,0.))):
  n=round((r-l)/1.383)
  f.extent('Rainscreen backing',l,r,-.406,-.068,zb,TOP,'Cement')
  if not zb:f.extent('Plant bay',l,r,-.071,.111,0.,F1,'Slate')
  for j in range(8):
   z=F1+j*H
   f.extent('Frieze',l,r,-.08,.094,z+.074,z+1.031,'Buff')
   f.extent('Head',l,r,-.08,.094,z+2.524,z+H-.064,'Taupe')
   for k in range(n):
    x=l+(k+.5)*(r-l)/n
    w=(r-l)/n
    f.b('Office window',x,-.034,z+1.77,w-.063,.047,1.51,RNG.choice(('Tint','Tint2','Skyroom','Dusk')))
    f.b('Jamb',x-w*.5,.036,z+1.77,.063,.214,1.561,'Lead')
    if k%2==0:f.b('Riser seam',x-w*.5,.101,z+H*.5,.019,.018,H,'Sill')
   for k in (1.013,2.53):f.b('Reveal',(l+r)*.5,.058,z+k,r-l,.259,.055,'Sill')
   f.b('Drip',(l+r)*.5,.021,z,r-l,.217,.143,'Graphite')
def roof():
 layer('04 • Roof / slatted screens and outriggers')
 block('Roof deck',STAIR_LEFT-.119,WING+.112,-.123,33.667,TOP-.197,TOP+.137,'Lead')
 # Glazed parapet panels in the east elevation, with a lucid central head.
 for i in range(16):
  x=STAIR_LEFT+(i+.5)*(WING-STAIR_LEFT)/16
  box('Crown panel',x,-.093,TOP+.678,(WING-STAIR_LEFT)/16-.04,.057,1.164,'Spandrel2')
  box('Stile',x-(WING-STAIR_LEFT)/32,-.108,TOP+.678,.044,.134,1.23,'BrightSteel')
  for y in (-.617,):
   tube('Outrigger',(x,y,TOP+1.368),(x,.921,TOP+1.368),.026,'Inox')
 for y in (-.529,.096):tube('Cornice rail',(STAIR_LEFT-.146,y,TOP+1.364),(WING+.134,y,TOP+1.364),.038,'Zinc')
 for x in (STAIR_LEFT,WING):
  for z in (TOP+.54,TOP+1.121):tube('Perimeter guard',(x,.113,z),(x,33.56,z),.032,'Zinc')
  for i in range(23):tube('Socket',(x,.437+i*1.48,TOP+.142),(x,.437+i*1.48,TOP+1.137),.032,'Steel')
 for j in (-1,1):
  x=j*7.79
  block('Roof plant',x-4.94,x+4.94,3.19,31.173,TOP+.097,TOP+2.559,'Sill')
  fins(Face(x,3.181),0,9.922,TOP+.147,TOP+2.618,.072,.117,'Inox','Screen blade',0.)
  for i in range(7):
   y=5.517+i*3.873
   box('Ridge stiffener',x,y,TOP+2.604,9.935,.153,.114,'Steel')
   for s in (-1,1):
    a=x+2.474*s
    cyl('Plenum',a,y,TOP+2.732,1.224,.292,'Zinc',16)
    cyl('Vent',a,y,TOP+2.889,1.122,.038,'Shadow',16)
    for t in range(9):
     h=(t-4)*.227
     box('Louvre',a,y+h,TOP+2.932,2*sqrt(1.113**2-h*h),.098,.074,'Steel')
 block('Core roof',-2.749,2.674,5.287,31.61,TOP+.004,TOP+3.207,'Greywall')
 for i in range(4):
  face.b('Clerestory',(i-1.5)*1.296,-5.247,TOP+2.398,1.224,.06,1.417,'LeafGlass')
  face.fr('Crown frame',(i-1.5)*1.296,-5.185,TOP+2.398,1.296,.106,1.517,.073,'GreyIron')
def escape():
 layer('05 • Roberts / stair lantern')
 # Return by the brick tower. Open risers and guard rods remain visible
 # through the south and east planes. The bridge sits back from both.
 x0,x1=STAIR_LEFT,MULLION
 width=x1-x0
 for x in (x0,x1):
  box('Stanchion',x,4.82,TOP*.5,.128,.133,TOP,'Dark')
 block('Stair plinth',x0,x1,.08,5.245,-.16,G,'Landing')
 for i in range(9):
  z=G if i==0 else F1+(i-1)*H
  h=F1-G if i==0 else H
  if i==0:
   face.b('Stair side light',x0+.712,.062,1.773,1.237,.025,3.438,'PaleGlass')
   face.b('Stair leaf',x0+1.815,.043,1.22,.947,.028,2.373,'LowIron')
   face.fr('Glazed door surround',x0+1.815,.084,1.219,1.009,.108,2.398,.052,'Zinc',.0,False)
   face.b('Stair side light',x0+2.677,.062,1.773,.728,.022,3.443,'PaleGlass')
   face.b('Header',x0+1.817,.045,2.909,.945,.032,1.021,'PaleGlass')
   face.b('Transom',x0+1.579,.051,3.488,3.049,.157,.124,'Dark')
   face.b('Glass above door',x0+1.593,.063,4.129,3.022,.023,1.166,'BlueGlass')
   face.span('Bail',(x0+2.213,.161,.923),(x0+2.213,.161,1.498),.016,'Inox')
   face.b('Strip',x0+1.809,.094,1.471,.481,.023,.117,'Ink')
   face.sign(x0+1.865,.113,1.449,'Exit',.073,'Vinyl',.365)
  else:
   face.b('Landing glass',x0+width*.5,.06,z+.5*h,width-.129,.024,h-.132,'BlueGlass')
  face.b('Storey plate',x0+width*.5,.078,z,width,.181,.162,'Dark')
  for s in (-1,1):
   depth=z+(0 if s==-1 else h/2)
   q=x0+width*.5+s*.726
   y=4.531 if s==-1 else .673
   box('Gallery',x0+.5*width,y,depth-.032,width-.207,1.011,.103,'Zinc')
   for u in (-.632,.632):downlight(q+u*.662,y,depth-.116,.092)
   if i==0 and s==-1:continue
   n=10 if i else 13
   y0=4.112 if s==-1 else 1.148
   for j in range(n):
    a=y0+s*(j+.5)*2.962/n;b=depth+(j+1)*h/(2*n)
    box('Open stair flight',q,a,b-.039,1.317,2.97/n,.067,'Steel')
    box('Tread edge',q,a-s*.148,b,.0+1.299,.029,.011,'Zinc')
   for t in (-1,1):
    a=q+t*.62
    for hs,key,r in ((.016,'Dark',.065),(.71,'Inox',.01),(1.101,'BrightSteel',.026)):
     tube('Stair guide',(a,y0,depth+hs),(a,y0+s*2.962,depth+h*.5+hs),r,key,7)
    for j in (0,.5,1):
     b=depth+j*h*.5
     box('Stair upright',a,y0+j*s*2.962,b+.566,.029,.031,1.067,'Inox')
  if i==0:
   for j in range(13):
    y=4.217-.224*j
    h0=G+(j+1)*(F1-G)/26
    box('First flight',x0+.78,y,h0-.04,1.377,.238,.058,'Inox')
   for x in (x0+.18,x0+1.331):tube('Stair guide',(x,4.319,1.036),(x,1.337,h/2+1.036),.027,'BrightSteel')
  if i==0:continue
  block('Link',-18.60,x0+.118,4.217,6.225,z-.29,z+.018,'Zinc')
  for y in (4.237,6.17):
   box('Sealed glass walkway',-16.366,y,z+1.419,4.439,.049,2.799,'BlueGlass')
   box('Upper channel',-16.366,y,z+2.821,4.445,.144,.135,'Steel')
   box('Handrail',-16.366,y-.078,z+1.112,4.416,.063,.064,'Inox')
   for s in (-1,1):box('Stile',-16.366+s*.735,y,z+1.418,.061,.091,2.796,'Zinc')
  block('Link ceiling',-18.60,x0,4.204,6.253,z+2.84,z+3.022,'Rail')
 # Full-height separation to the terracotta riser wall.
 block('Smoke enclosure',MULLION-.118,MULLION+.077,.09,5.224,G,TOP,'Greywall')
def build():
 sky();roof();escape()

