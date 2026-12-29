"""Staircase joinery, floor trims, high lights and six original studies.
Motifs on paper are illustrative. They are generated curves, not photographs.
"""
from darwin15_parts import *
def study(f,index):
 rng=random.Random(975+index)
 m=('Pine','Navy','Rust','Lake','Aged','Indigo')[index]
 # Original frames stayed in place. The new plates cover old pictograms.
 f.box(.0,.253,3.211,.991,.015,.707,'Linen','Linen mount')
 f.frame(.0,.259,3.211,.995,.64,.012,.015,'Sand','Bevel mount')
 f.box(.0,.261,3.223,.878,.013,.548,'Paper','Cream rag paper')
 def ln(x,z,a,b,r=.002,c=m):
  f.tube((x,.269,3.243+z),(a,.269,3.243+b),r,c,'Line engraving',5)
 def path(points,r=.0015,c=m):
  for s,t in zip(points,points[1:]):ln(*s,*t,r,c)
 def spot(x,z,r,c=m):
  f.dot(x,.271,3.243+z,r,.003,c,'Detail',9)
 def leaf(x,z,u,v,w):
  dx=u-x;dy=v-z
  l=max(.001,hypot(dx,dy));nx=-dy/l;ny=dx/l
  a=(x,z);b=(x+dx*.52+nx*w,z+dy*.52+ny*w);c=(u,v);d=(x+dx*.48-nx*w,z+dy*.48-ny*w)
  f.shape([(j,3.243+k)for j,k in (a,b,c,d)],.268,.2687,m,'Botanical leaf')
  ln(*a,*c,.0007,'Mint')
 titles=['Filices','Coniferae','Helix','Umbelliferae','Inflorescence','Diatomeae']
 f.label(titles[index],.0,.27,3.002,.022,'Brown','Caption',.04,.001,.447,True)
 f.label('PL. %02d'%(index+1),.351,.27,3.439,.017,'Mouse','Folio',.044,.001,.09,True)
 ln(-.291,-.229,-.12,-.229,.0009,'Sand'); ln(.119,-.229,.284,-.229,.0009,'Sand')
 if index in (0,3):
  root=(-.009,-.172)
  for j in range(7 if index==0 else 5):
   a=pi*(.151+j*(.698/(6 if index==0 else 4)))
   dx=.345*cos(a);dy=.377*sin(a)
   mid=(root[0]+dx*.21,root[1]+dy*.49)
   path([root,mid,(root[0]+dx,root[1]+dy)],.0028)
   if index==3:
    for k in range(-5,6):
     t=a+k*.254;u=dx+.055*cos(t);v=root[1]+dy+.043*sin(t)
     ln(dx,root[1]+dy,u,v,.0013)
     for l in range(4):spot(u+.007*cos(l*1.571),v+.007*sin(l*1.571),.0036)
   else:
    for k in range(11):
     t=.18+.069*k
     x=root[0]+dx*(.42*t+max(0,t-.5)*1.16);y=root[1]+dy*t
     for s in (-1,1):
      w=.6+.4*sin(pi*t)
      leaf(x,y,x+.053*w*cos(a+s*.98),y+.039*w*sin(a+s*.98),.013*w)
 elif index in (1,4):
  for j in range(4):
   x=(j-1.5)*.179;h=.344-rng.random()*.05
   stem=[(x+.022*sin(i/9+j),-.178+i*h/23)for i in range(24)]
   path(stem,.003)
   for k,(a,b) in enumerate(stem[2:]):
    s=(-1)**k
    if index==1:
     w=.083*(1-.66*k/22)
     leaf(a,b,a+s*w,b+.047,.012)
    elif k<8:leaf(a,b,a+s*.061,b+.056,.024)
    else:
     for y in range(3):
      w=.056*(1-.46*k/22)
      spot(a+s*rng.uniform(.0,w),b+rng.uniform(-.008,.018),rng.uniform(.004,.011))
 else:
  for j in range(3):
   u=(j-1)*.248
   if index==2:
    a=[(.113*cos(t*.101+j)*t/198+u,.149*sin(t*.101+j)*t/198+.007)for t in range(1,199)]
    path(a,.0027)
    for k in range(82,197,4):ln(*a[k],*a[k-58],.0012,'Mouse')
   else:
    for s in (1.,.881,.743,.212):
     path([(u+.096*s*cos(i*pi/24),.136*s*sin(i*pi/24))for i in range(49)],.0017)
    for i in range(1,25):
     a=pi*i/12
     ln(u+.021*cos(a),.028*sin(a),u+.082*cos(a),.109*sin(a),.00135)
     spot(u+.09*cos(a),.128*sin(a),.003)
def trims():
 group('27 Terrazzo edge and contrasting nosings')
 for s in (-1,1):
  x=X0+s*2.145
  # Narrow metal channels and textured inserts. The raised caps keep the
  # original stair surfaces intact, including the going at the top landing.
  for i in range(11):
   y=S-i*.279; h=Z+(i+1)*.155
   P(x,y+.009,h-.014,1.639,.021,.063,'Aged','Riser lip',b=.002)
   P(x,y-.027,h+.017,1.638,.078,.009,'Nickel','Channel',b=.002)
   for j in range(3):P(x,y-.018*j-.005,h+.023,1.622,.012,.005,'Grip','Anti-slip inlay')
   P(x,y+.005,h-.088,1.616,.014,.085,'Bedding','Terrazzo riser')
   P(x,y-.161,h+.017,1.615,.192,.005,('Tile2','Tile3','Tile2','Tile')[i%4],'Stone tread')
   x1=x+.808*s
   P(x1,y-.139,h+.072,.043,.277,.117,'Base','Skirting')
   P(x1,y-.026,h,.043,.049,.204,'Base','Skirting return')
   post(x-s*.743,y-.139,h+.074,.035,.141,'Aged','Brass toe',10)
  tie((X0+s*1.401,S,Z+.343),(X0+s*1.401,S-3.064,Z+2.048),.011,'Bronze','Balustrade stay')
  f=Face(X0+s*3.021,-59.006,-s*pi/2)
  for i in range(3):study(f.at((i-1)*1.521),i+(0 if s==1 else 3))
 # Move dirt from the doorway into the corners of the entry mat.
 for x in (168.441,171.603):
  P(x,-55.376,Z+.009,.024,1.807,.011,'Inox','Mat trim')
def glass():
 group('28 Ground glass and catches')
 f=Face(X0,-61.458,pi)
 for i in range(6):
  x=(i-2.5)*.561
  # Two superimposed sashes and a protected opening light.
  for h in (3.422,4.482):
   f.box(x,.179,h,.506,.053,.027,'Aged','Meeting rail')
   f.box(x,.215,h+.014,.46,.021,.014,'Nickel','Drip')
  f.box(x,.171,4.041,.023,.025,.864,'Bronze','Fine bead')
  for s in (-1,1):f.box(x+s*.169,.213,4.439,.027,.031,.096,'Brass','Hinge')
  f.box(x,.224,4.432,.059,.032,.026,'Aged','Fastener')
 for x in (-1.394,1.394):
  f.box(x,.061,2.63,.249,.201,.113,'Walnut','Sill bracket')
def build():
 trims()
 glass()
