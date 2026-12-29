"""The two foreground steps, bench hoops, rear corner and planted return."""
import math
from math import cos,sin,pi,tau
from random import Random
from pathlib import Path
import json
import bpy,numpy as np
from shapely import box,Polygon,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from forumjoinery16 import Run,collection
from refit16 import groups,world,write
from finishes16 import solid,bs,flat,color,surface
from terrace17 import D,G,install
LEFT=-36.186;RIGHT=-23.86;BASE=24.028;TOP=30.033
def relaid(s,c,m):
 rng=Random(2243)
 deck=bpy.data.collections['04 Setts, expansion joints and drainage']
 for o in list(deck.objects):
  if o.name.startswith(('Ashlar •','Terrace slab','Paving inlay','Drain •','Stainless lip','Refectory • Ash slats')):bpy.data.objects.remove(o,do_unlink=True)
 # Keep both stair cores open as in the original. Only the panel of
 # steps is lowered. The strip by the rail stays continuous throughout.
 boundary=json.loads((D.parent/'02_GIS/campus_context.json').read_text())
 xy=next(i['xy']for i in boundary['routes']if i['id']==845163818)
 p=Polygon(xy).buffer(0).difference(box(-23.462,29.017,-20.825,46.992))
 hall=box(LEFT,BASE,RIGHT,TOP)
 p=p.difference(hall)
 bed=Run(c,m,'04   /   New setting out along the service court')
 r=Run(c,m,'05   /   Two steps, combed stone and black steel')
 def add(q,name,g,b,t,mat):
  if g.is_empty or g.area<.000005:return
  if g.geom_type!='Polygon':
   for h in g.geoms:add(q,name,h,b,t,mat)
  elif g.interiors:
   add(q,name,constrained_delaunay_triangles(g),b,t,mat)
  else:
   pts=list(orient(g,sign=1.).exterior.coords)[:-1];n=len(pts)
   v=[(x,y,z)for z in (b,t)for x,y in pts]
   f=[list(range(n-1,-1,-1)),list(range(n,2*n))]
   f.extend((i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n))
   q.add(name,v,f,mat)
 # Continuous backing and 5 mm expansion joints. Keep masonry set out
 # on the screen and the two sides of the threshold.
 add(bed,'Grout bed',p,.337,G-.025,'bedding')
 mods=['p0','p1','p2','p3','p4','p5','p6']
 for j in range(-10,31):
  y=TOP+j*.906
  for i in range(-20,17):
   x=RIGHT+(i+.5*(j%2))*1.462
   a=box(x+.0024,y+.0024,x+1.4596,y+.9036)
   if not a.intersects(p):continue
   stone=rng.choice(mods)
   if (j+1)%6==0:stone='p5'
   add(bed,'Honed paving',a.intersection(p),G-.033,G,stone)
 for x in (-40.966,-34.621,-24.969):
  for j in range(21):
   y=TOP+.062+1.121*j
   bed.slab('Cross slot',x-.009,x+.009,y,y+1.117,G-.011,G+.0008,'lead')
   for v in (-1,1):
    u=x+.009*v
    bed.slab('Drain lip',u-.0024,u+.0024,y,y+1.117,G,G+.0014,'rfInox')
 # Two shallow risers close to the camera. A gently falling approach
 # meets the existing threshold at the cloister end of the rectangle.
 h=G-.284;mid=G-.142;front=TOP-.824
 r.slab('Step foundations',LEFT,RIGHT,BASE,TOP,.327,h-.032,'grout')
 r.slab('First support',LEFT,RIGHT,front+.029,TOP+.001,h-.038,mid-.074,'grout')
 n=9
 for j in range(6):
  y=BASE+(front+.031-BASE)*j/6;Y=BASE+(front+.031-BASE)*(j+1)/6
  a,b=[h+.284*max(0.,min(1.,(28.761-v)/(28.761-BASE)))for v in (y,Y)]
  for i in range(n):
   x=LEFT+(RIGHT-LEFT)*i/n;X=LEFT+(RIGHT-LEFT)*(i+1)/n
   r.outline('Raking approach',x+.0018,X-.0018,[(y+.002,h-.034),(Y-.002,h-.034),(Y-.002,b),(y+.002,a)],rng.choice(mods))
  r.slab('Bedding shadow',LEFT,RIGHT,y-.003,y+.003,h-.058,a-.002,'bedding')
 for k in range(2):
  y=front if k==0 else TOP
  z=mid if k==0 else G
  for i in range(n+1):
   x=LEFT+(RIGHT-LEFT)*max(0,i-k*.5)/n;X=LEFT+(RIGHT-LEFT)*min(n,i+1-k*.5)/n
   if X-x<.03:continue
   if not k:
    r.slab(('Cantilever step',.0026),x+.002,X-.002,y,TOP,z-.087,z,rng.choice(mods))
   else:
    r.slab(('Top nosing',.0026),x+.002,X-.002,y-.032,y+.002,z-.095,z,'p1')
   r.slab('Recess below lip',x+.002,X-.002,y+.027,y+.044,z-.145,z-.064,'p4')
   for b in (.032,.063):
    r.slab('Twin saw cuts',x+.003,X-.003,y-.0321*k-.0007,y-.0321*k+.005,z-b-.002,z-b+.002,'grout')
 # Corduroy field and longitudinal guidance grooves.
 for j in range(14):
  y=TOP+.201+j*.029
  for a,b in ((-36.16,-29.121),(-28.55,-24.643)):
   r.slab('Combed edge',a,b,y,y+.012,G-.001,G+.0031,'lime')
 for j in range(8):
  x=-24.973+.031*j
  for k in range(15):
   y=TOP+.61+k*1.443
   r.slab('Fluted band',x,x+.014,y,y+1.429,G-.001,G+.0028,'p0')
 # Two-piece rectangular steel handrail and its socket plates.
 for x in (-34.352,-29.386):
  p0=front-.116;p1=TOP+.203
  for y,z,Z in [(p0,h,h+1.081),(p1,G,G+1.018)]:
   r.slab(('Baseplate',.0026),x-.075,x+.075,y-.075,y+.075,z,z+.013,'steel')
   for u in (-1,1):
    for v in (-1,1):r.cyl('Countersunk bolt',x+.052*u,y+.052*v,z+.012,z+.016,.006,'rfInox',8)
   r.slab(('Flat uprights',.003),x-.022,x+.022,y-.031,y+.031,z+.01,Z,'rail')
  z=h+1.078;Z=G+1.016
  r.outline(('Chamfered grip',.003),x-.035,x+.035,[(p0-.127,z-.003),(p0+.03,z-.003),(p1-.031,Z-.009),(p1+.13,Z-.009),
     (p1+.13,Z+.047),(p1-.038,Z+.047),(p0+.017,z+.053),(p0-.127,z+.053)],'rail')
  for y,H in ((p0-.127,z),(p1+.086,Z)):
   r.slab(('Grip turn',.003),x-.035,x+.035,y,y+.044,H-.17,H+.027,'rail')
 # Keep the original finger boards. Slide the west one to the side of
 # the flight, out of the middle of the stair. Move label and stem too.
 for o in list(bpy.data.collections['08 Transitions'].objects):
  if o.name=='Refectory.002':
   o.location.x+=1.618;continue
  if o.type!='MESH' or not o.name.startswith(('Handrail •','Wayfinding •')):continue
  v=world(o)
  for ids in groups(o):
   q=v[ids,:];x,y,z=q.mean(0)
   if y<28.02 and abs(x+24.1)<1.12:v[ids,0]+=1.618
  write(o,v)
 return dict(stone=install(bed),flight=install(r),risers=2,going=.824,rise=.142)

PLACES=[(-30.963,36.093,.528,.77,1.486),(-30.852,38.126,.769,.851,1.104),(-31.04,39.714,.483,.689,1.413),
         (-30.887,42.529,.487,.701,1.702),(-30.931,44.614,.779,.819,1.307),(-30.852,46.27,.485,.712,1.65),
         (-30.756,48.124,.493,.714,1.58),(-30.825,50.525,.776,.811,1.461)]
def furniture(c,m):
 r=Run(c,m,'06   /   Loose seats and tables • powder coated hoops')
 rng=Random(2513)
 # The top and the waterfall end return continue from the same strip
 # of timber. Open bottoms and an independent frame to each unit.
 def make(x,y,h,w,d):
  lo=x-w*.5;hi=x+w*.5;Y=y+d
  for u in (lo-.027,hi-.011):
   for q in (y,y+d-.04):
    r.slab(('Square legs',.003),u,u+.038,q,q+.04,G+.032,G+h,'shoe')
    r.slab('Resilient foot',u-.003,u+.041,q-.004,q+.044,G+.004,G+.036,'rail')
    r.cyl('Leveller',u+.019,q+.021,G,G+.006,.021,'steel')
   for z in (G+.058,G+h-.039):
    r.slab(('Square legs',.003),u,u+.038,y,Y,z,z+.038,'shoe')
  for q in (y+.042,y+d-.079):
   for z in (G+.071,G+h-.082):
    r.slab(('Apron bolts',.0021),lo,hi,q,q+.037,z,z+.027,'rail')
  n=round((w-.026)/.058);step=(w-.027)/n
  for j in range(n):
   a=lo+.016+j*step;b=a+step-.006
   k='oak'+str(rng.randrange(6))
   r.slab(('Seat slats',.0024),a,b,y+.028,Y-.028,G+h-.036,G+h-.003,k)
   for v in (y+.036,Y-.073):
    if h<.6:
     r.slab(('Ash falls',.0024),a,b,v,v+.037,G+.107,G+h-.037,k)
    for q in (a+.012,b-.012):r.cyl('Stainless plugs',q,v+.014,G+h-.005,G+h-.002,.0024,'steel',7)
  r.slab(('Back steel',.003),lo+.012,hi-.012,y+.093,Y-.093,G+h-.081,G+h-.048,'felt')
 places=PLACES
 for args in places:make(*args)
 return dict(**install(r),units=places)
def return_wall(c,m):
 r=Run(c,m,'07   /   Corner lantern beside the stair')
 # Estimate the depth from its obscured side line. Leave the full
 # approach to the JBR exit and the tactile stair landing clear.
 x=-15.464;X=-12.101;y=51.085;Y=54.885;H=7.733
 rng=Random(3597)
 def stone(a,b,v,w,h,t):
  r.slab('Lime bed',a,b,v,w,h,t,'lime')
  n=round((b-a)/.82);k=round((t-h)/.391)
  for j in range(k):
   for i in range(n+j%2):
    A=max(a,a+(b-a)*(i-(j%2)*.5)/n)
    B=min(b,a+(b-a)*(i+1-(j%2)*.5)/n)
    r.slab(('Shell stone',.0024),A+.0022,B-.0022,v-.042,v+.013,h+.002+(t-h)*j/k,h-.002+(t-h)*(j+1)/k,'p'+str(rng.randrange(7)))
 stone(x,X,y,y+.38,G,H)
 stone(x,X,Y-.324,Y,G,H)
 r.slab('Crown',x-.008,X+.007,y-.05,Y,H-.449,H,'p5')
 r.slab('Parapet metal',x-.019,X+.016,y-.065,Y+.034,H,H+.042,'flash')
 r.slab('Hollow inner lining',X-.231,X,y+.38,Y-.324,G,H,'p1')
 for end in (y+.309,Y-.501):
  r.slab('Lantern side return',x,x+.638,end,end+.178,G,H-.431,'p1')
 r.slab('Lift shaft',x+.357,X-.146,y+.461,Y-.483,G,H-.333,'felt')
 for j in range(2):
  u=y+.47+(Y-y-.967)*j/2
  v=u+(Y-y-.967)/2
  for k in range(3):
   a=G+(H-.443-G)*k/3;b=a+(H-.443-G)/3
   r.slab('Matt glazing',x+.167,x+.291,u,v,a,b,'pane' if k%2 else 'tinted')
   r.slab('Edge gasket',x+.127,x+.189,u-.031,u+.031,a,b,'rail')
   r.slab('Transom',x+.098,x+.192,u,v,a,a+.057,'steel')
 # Rail height follows the landing. A chain of individual balusters
 # catches the south light rather than a panel of dark glass.
 for j in range(22):
  X1=-18.56+j*.074
  r.cyl('Landing return',X1,47.245,G,G+1.079,.0105,'rail',10)
 r.slab(('Top rail',.006),-18.598,-17.031,47.221,47.272,G+1.044,G+1.088,'rail')
 return dict(**install(r),limits=[x,X,y,Y,G,H])
def garden(c,m):
 # Keep the original planting undergrowth. Replace the soft shrub line
 # with pleached standards and lower the trellis to the reference.
 src=bpy.data.collections['05 Planted edge']
 for o in list(src.objects):
  if o.name.startswith('Refectory • Espalier'):bpy.data.objects.remove(o,do_unlink=True)
  elif o.name.startswith('Post •'):
   w=world(o)
   w[:,2]=1.293+(w[:,2]-1.293)*.623
   write(o,w)
  elif o.name.startswith('Slatted seat •'):bpy.data.objects.remove(o,do_unlink=True)
 r=Run(c,m,'08   /   Trained trees and stone seat divisions')
 m['shoot']=bpy.data.materials['VF / Fresh cut']
 for j in range(7):m['l'+str(j)]=bpy.data.materials['VF / Leaves '+str(j)]
 rng=Random(21758)
 for j in range(6):
  x=-38.296;y=31.161+j*3.746
  r.slab(('Honed seat',.008),-37.207,-36.58,y-1.826,y+1.752,1.252,1.304,'p5')
  u=y-1.818
  r.slab(('Stone divider',.012),-37.29,-36.467,u-.101,u+.101,1.207,1.735,'p1')
  r.slab('Recessed square light',-36.491,-36.463,u-.073,u+.073,1.475,1.631,'steel')
  r.slab('Lamp',-36.465,-36.462,u-.059,u+.059,1.494,1.51,'rfHearth')
  r.cyl('Squared planter posts',-37.358,u,1.68,3.046,.026,'rail',8)
  for h in (2.63,3.013):
   r.slab('Trellis',-37.39,-37.328,u,min(51.80,u+3.747),h,h+.048,'rail')
  h=rng.uniform(3.518,3.862)
  r.pipe('Tree', (x,y,1.47),(x+.034,y+.017,h),.049,.027,'shoot',9)
  for v in (-1,1):
   r.cyl('Lateral supports',x,y+v*.214,1.494,3.103,.018,'flash',9)
   r.pipe('Tree ties',(x,y+v*.376,1.55),(x+.024,y+.018,h-.448),.0042,.0041,'lime',7)
  for k in range(41):
   a=k*2.399+.3;z=h-.571+.0379*k
   vx=rng.uniform(.254,.538)*cos(a);vy=rng.uniform(.247,.638)*sin(a)
   p=np.array((x+.031,y,z-.198));tip=p+np.array((vx,vy,rng.uniform(.247,.429)))
   r.pipe('Branch',p,tip,.012,.002,'shoot',6)
   for i in range(7):
    direction=a+i*2.724
    q=tip+(p-tip)*(.72-.107*i)
    w=q+np.array((cos(direction)*.22,sin(direction)*.22,rng.uniform(.114,.296)))
    r.pipe('Twig',q,w,.004,.0018,'shoot',4)
    for l in range(8):
     b=direction+l*2.41
     u=q+(w-q)*(.28+.109*l)
     d=rng.uniform(.069,.166)
     f=np.array((cos(b)*d,sin(b)*d,rng.uniform(-.063,.083)))
     side=np.array((-.34*d*sin(b),.34*d*cos(b),rng.uniform(-.013,.037)))
     v=u+f*.524
     leaf=[u,v+side,u+f,v-side,v+np.array((0,0,.012))]
     r.add('Folded leaves',leaf,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'l'+str(rng.randrange(7)))
 return dict(**install(r),trees=6)
def build(s,c,m):
 return dict(planting=garden(c,m),paving=relaid(s,c,m),benches=furniture(c,m),lantern=return_wall(c,m))
