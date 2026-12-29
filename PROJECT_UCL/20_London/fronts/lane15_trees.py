"""Rootballs and hand-welded corten planters along the sheltered street.
No crossed billboards. Veins, shoots, clipped twigs and individual leaves
share one of two small silhouettes, oriented separately for each instance.
"""
from lane15_parts import *
from lane15_ground import T
R=random.Random(58092)
def plus(o,x,y,z):return o[0]+x,o[1]+y,o[2]+z
def sprout(p,a,h,r,length,wood='Bark'):
 m=plus(p,r*cos(a),r*sin(a),h)
 bar('Acer   /   stem',p,m,length,wood,6,length*.552)
 return m
def leaf(p,a,s,h,tone):
 c,d=cos(a),sin(a)
 pt=lambda u,v,w:plus(p,(c*u-d*v)*s,(d*u+c*v)*s,w*s+h*u)
 # Folded, with a little notch at each lateral point.
 verts=[p,pt(.39,.43,.082),pt(1.,0,-.158),pt(.398,-.372,-.009),pt(.462,0,.154)]
 g.mesh('Acer   /   blade',verts,[(0,4,1),(4,2,1),(0,3,4),(4,3,2)],m(tone))
def crown(j):
 # Air at the centre of the stems matters more than a perfectly round top.
 x,y=R.uniform(-.077,.055),R.uniform(-.038,.063)
 stems=[(0,0,0.),(x*.41,y,.483),(x,y+.024,.892),(x+.041,y-.016,1.344)]
 for i,(p,q)in enumerate(zip(stems,stems[1:])):
  bar('Acer   /   trunk',p,q,.041-i*.008,'BarkShade',8,.034-i*.008)
 for i in range(11):
  a=i*2.399+.351*j+R.uniform(-.277,.277)
  q=stems[1+i//5]
  h=.288+R.uniform(-.137,.132)
  st=sprout(q,a,h,R.uniform(.07,.27),R.uniform(.012,.021))
  length=R.uniform(.156,.343)*(1 if i<8 else .79)
  st2=sprout(st,a+.065,R.uniform(.08,.334),length,.0114,'BarkShade')
  for b in range(5):
   u=a+(b-2)*.85+R.uniform(-.805,.805)
   branch=sprout(st2 if b else st,u,R.uniform(.111,.311),R.uniform(.112,.277),.0068,'Bark')
   for k in range(3):
    t=u+2.256*k+R.uniform(-.723,.526)
    v=sprout(branch,t,R.uniform(.057,.303),R.uniform(.046,.203),.0034,'WoodLight')
    for i1 in range(11):
     scale=i1/10.
     p=tuple(z+(w-z)*scale for z,w in zip(branch,v))
     a1=t+.56+i1*2.37+R.uniform(-.841,.841)
     tone=R.choices((['Leaf0','Leaf1','Leaf2','Leaf3','Leaf6','Leaf5']if j==0 else['Mature','Wine','Leaf6','Leaf4','Leaf2','Leaf0']),
             [13,14,9 if v[2]<1.5 else 17,9,8,13])[0]
     leaf(p,a1,R.uniform(.062,.132),R.uniform(-.075,.096),tone)
def box_tree(x,y,w,d,i,a,scale=1):
 q=Axis(*local(x,y,0)[:2],a)
 q.b('Planter   /   feet',0,0,.063,w-.104,d-.111,.076,'Pitch',.009)
 q.b('Planter   /   soil',0,0,.381,w-.03,d-.028,.584,'Mould')
 for a1,dx,dy in [(0,w,d),(pi/2,d,w),(pi,w,d),(-pi/2,d,w)]:
  u=q.offset(0,0,a1).offset(0,-dy/2)
  u.b('Planter   /   steel',0,0,.409,dx,.035,.654,R.choice(['Corten','Ore','RedOx']),.005)
  u.b('Planter   /   rolled edge',0,.019,.725,dx,.062,.034,'RedOx',.004)
  for s in (-1,1):
   for z in (.185,.612):u.rod('Planter   /   bolt',(s*(dx/2-.069),-.017,z),(s*(dx/2-.069),-.025,z),.01,'Lead',6)
  for j in range(14):
   h=R.uniform(.036,.561)
   u.b('Planter   /   streak',R.uniform(-.44,.44)*dx,-.0183,.706-h*.5,R.uniform(.0031,.023),.0016,h,'Ore'if j%4 else'Rust')
 for j in range(73):
  x0,y0=R.uniform(.077-w/2,w/2-.077),R.uniform(.081-d/2,d/2-.081)
  pt=q.p(x0,y0,.677)
  patch('Coarse chips',*pt,(R.uniform(.013,.054),R.uniform(.019,.035)),R.choice(['Bark','BarkShade','Pebble']),5,.28,R)
  if j%5==2:
   for n in range(6):leaf(pt,n+R.random(),R.uniform(.033,.107),R.uniform(.044,.163),R.choice(['Leaf1','Leaf5','Leaf3']))
 g.instance('Malet   /   sapling '+str(i%2),q.p(0,0,.664),R.random()*tau,(scale,scale,scale))
def litter():
 grp('13   /   Late leaves')
 for i in range(42):
  y=R.uniform(1.78,119.131)
  x=R.choice([-2.804,3.939])+.008*y
  if 45.<y<66. and x<0:continue
  for j in range(R.randint(3,13)):
   p=(x+R.uniform(-.367,.359),y+R.uniform(-.658,.662),T+.008)
   a=R.random()*tau
   leaf(p,a,R.uniform(.031,.091),R.uniform(.001,.011),R.choice(['Autumn','Leaf4','Mature','Leaf6','Bark']))
def planting():
 R.seed(58092)
 grp('12   /   Small trees in corten')
 for i in range(2):
  with g.prototype('Malet   /   sapling '+str(i)):crown(i)
 # The east edge already carries the planting boxes of the former factory.
 for i,(x,y,l,s)in enumerate(((220.911,-10.925,1.58,.957),(213.704,-11.02,1.709,1.18),(205.272,-10.802,1.571,.976),
      (160.52,-3.618,1.623,1.074),(142.276,-10.468,1.577,.91))):
  box_tree(x,y,.899,l,i,-.01,s)
 litter()

